import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_workflow_scripts import ROOT, REVIEW_SCOPE, UNDERSTAND, git, init_repo

SHIP = ROOT / 'skills/ship-it/scripts'


class GateTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = Path(folder.name)
        self.repo = self.out / 'repo'
        self.repo.mkdir()
        init_repo(self.repo)
        self.app = self.repo / 'app.txt'

    def cli(self, script, *args, ok=True):
        result = subprocess.run([sys.executable, script, *args], cwd=self.repo,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr + result.stdout)
        if not ok:
            self.assertNotIn('Traceback', result.stderr)
            return result.stderr
        return result.stdout.strip() if '--ship' in args else json.loads(result.stdout)

    def write(self, record):
        path = self.out / 'record.json'
        path.write_text(json.dumps(record))
        return path

    def rev(self, ref='HEAD'):
        return subprocess.check_output(['git', 'rev-parse', ref], cwd=self.repo, text=True).strip()

    def test_cancelled_layers(self):
        self.app.write_text('staged')
        git(self.repo, 'add', 'app.txt')
        self.app.write_text('base\n')
        scan = self.cli(UNDERSTAND, 'scan', '--out', self.out)
        data = json.loads(Path(scan['data']).read_text())
        self.assertEqual([f['layer'] for f in data['files']], ['staged', 'unstaged'])
        self.assertEqual(data['scope']['snapshotHash'], self.cli(REVIEW_SCOPE)['snapshot_hash'])
        git(self.repo, 'add', 'app.txt')
        self.assertTrue(self.cli(UNDERSTAND, 'render', '--out', self.out)['warnings'])

    def test_mode_change(self):
        file = self.repo / 'new'
        file.write_text('same')
        path = self.write(self.cli(REVIEW_SCOPE))
        file.chmod(0o755)
        self.cli(REVIEW_SCOPE, '--check', path, ok=False)

    def test_partial_staging_and_hook(self):
        for hook in (False, True):
            self.app.write_text('selected' + str(hook))
            git(self.repo, 'add', 'app.txt')
            self.app.write_text('unfinished')
            path = self.write(self.cli(SHIP / 'review_scope.py'))
            if hook:
                script = self.repo / '.git/hooks/pre-commit'
                script.write_text('#!/bin/sh\ngit add app.txt\n')
                script.chmod(0o755)
            git(self.repo, 'commit', '-qm', 'selected')
            self.cli(SHIP / 'review_scope.py', '--check-commit', path, ok=not hook)
            self.assertEqual(self.app.read_text(), 'unfinished')

    def test_evidence_consistency_and_staleness(self):
        check = dict(id='test', requirement='AC-1', kind='command', command='pytest',
                     status='passed', exit_code=0, observed='3 passed')
        record = dict(version=1, app='demo', target='42', generated_at='2026-12-01T00:00:00Z',
                      source=dict(head_sha=self.rev(), worktree='clean'), status='passed',
                      checks=[check], unverified=[])

        def verify(data, ok=False):
            self.cli(SHIP / 'evidence.py', self.write(data), '--require', 'test', ok=ok)

        verify(record, True)
        for changes in [dict(exit_code=1), dict(exit_code=False), dict(status='failed'),
                        dict(artifact='missing.log'), dict(id='other'), dict(observed='')]:
            verify(dict(record, checks=[dict(check, **changes)]))
        verify(dict(record, checks=[check, check]))
        verify(dict(record, unverified=['login']))
        verify(dict(record, status='failed'))
        self.app.write_text('changed')
        verify(record)
        git(self.repo, 'commit', '-qam', 'change')
        verify(record)

    def test_handoff_matches_checkout_and_commands(self):
        base = self.rev()
        git(self.repo, 'checkout', '-qb', 'worker')
        self.app.write_text('new')
        git(self.repo, 'commit', '-qam', 'work')
        record = dict(version=1, result='PASS', branch='worker', head_sha=self.rev(),
                      changed=['app.txt'], checks=[dict(command='pytest', exit_code=0, observed='OK')],
                      baseline_failures=[], new_work=[], blocker=None)

        def validate(data, ok=False):
            self.cli(ROOT / 'skills/graph/scripts/handoff.py', self.write(data), '--base', base,
                     '--branch', 'worker', '--require', 'pytest', ok=ok)

        validate(record, True)
        for delta in [dict(branch='other'), dict(result='FAIL'), dict(head_sha=base), dict(changed=[]),
                      dict(checks=[dict(record['checks'][0], exit_code=1)]), dict(checks=[])]:
            validate(dict(record, **delta))
        self.app.write_text('dirty')
        validate(record)

    def test_resume_preserves_namespaces_and_blocks_failed_wave(self):
        base = self.rev()
        git(self.repo, 'branch', 'target')
        git(self.repo, 'checkout', '-qb', 'feature')
        self.app.write_text('provider')
        git(self.repo, 'commit', '-qam', 'provider')
        head = self.rev()
        integration = dict(branch='feature', base_sha=base, head_sha=head, reviewed_sha=head,
                           checks='passed', review_verdict='CLEAN', independent=True)
        first = dict(status='integrated', head_sha=head, integrated_sha=head, hard_deps=[])
        nodes = {'login/01': first, 'cart/01': {'status': 'failed', 'error_class': 'integration_failure'},
                 'login/02': dict(status='pending', hard_deps=['login/01']),
                 'cart/02': dict(status='pending', hard_deps=['cart/01'])}
        state = dict(version=2, tracker={'type': 'local'}, integration=integration, nodes=nodes,
                     default_branch='target')

        def plan(ok=True):
            return self.cli(ROOT / 'skills/graph/scripts/plan_waves.py', self.write(state), '--limit', '2', ok=ok)

        for _ in range(2):
            result = plan()
            self.assertEqual(result['waves'], [['login/02']])
            self.assertEqual(result['blocked'], {'cart/02': ['cart/01']})
            self.assertEqual(self.rev('target'), base)
        for key, value in [('checks', 'failed'), ('independent', False), ('reviewed_sha', base)]:
            old = integration[key]
            integration[key] = value
            plan(False)
            integration[key] = old
        for key in ('login/02', 'cart/01', 'cart/02'):
            nodes[key]['status'] = 'skipped'
        self.assertEqual(self.cli(ROOT / 'skills/graph/scripts/state.py', self.write(state), '--ship'), head)
        first.update(status='shipped', delivery_sha=head)
        plan(False)
        git(self.repo, 'branch', '-f', 'target', head)
        plan()
        nodes['login/02']['hard_deps'] = ['01']
        plan(False)

    def test_interrupted_merge_and_dirty_worker(self):
        base = self.rev()
        git(self.repo, 'checkout', '-qb', 'feature')
        worker = self.out / 'worker'
        git(self.repo, 'worktree', 'add', '-b', 'issue', str(worker))
        file = worker / 'app.txt'
        file.write_text('provider')
        git(worker, 'commit', '-qam', 'provider')
        head = self.rev('issue')
        active = dict(status='approved', phase='integrate', reviewed_sha=head, review_verdict='CLEAN',
                      worktree=str(worker), branch='issue', head_sha=head, base_sha=base)
        state = dict(version=2, integration=dict(branch='feature', base_sha=base, head_sha=base),
                     nodes={'a': active})
        script = ROOT / 'skills/graph/scripts/state.py'
        path = self.write(state)
        git(self.repo, 'merge', '--ff-only', 'issue')
        self.assertIn('do not merge again', self.cli(script, path, ok=False))
        file.write_text('unfinished')
        self.assertIn('dirty worktree', self.cli(script, path, ok=False))
        self.assertEqual(file.read_text(), 'unfinished')
        self.assertEqual(self.rev(), head)
        previous = self.out / 'previous.json'
        previous.write_text(path.read_text())
        active['status'] = 'shipped'
        self.assertIn('illegal transition', self.cli(script, self.write(state), '--previous', previous, ok=False))

    def test_contract_and_issue_inputs(self):
        helper = ROOT / 'skills/graph/scripts/inputs.py'
        data = dict(version=1, tracker={'type': 'github'}, repository={'default_branch': 'main'},
                    execution=dict(concurrency=2, max_retries=0), checks=dict(test='pytest'),
                    review=dict(independent=True, max_rounds=2), delivery=dict(auto_merge=False, auto_close=False))
        self.assertEqual(self.cli(helper, 'contract', self.write(data)), data)
        data['delivery']['auto_merge'] = 'false'
        self.cli(helper, 'contract', self.write(data), ok=False)
        entries = [dict(id=3, blockedBy=[1], body='Blocked by: #2, #1\nSoft order: #4, #2')]
        node = self.cli(helper, 'github', self.write(entries))['3']
        self.assertEqual(node['hard_deps'], ['1', '2'])
        self.assertEqual(node['soft_order'], ['4'])
        local = [dict(id='login/01'), dict(id='cart/01')]
        self.assertEqual(set(self.cli(helper, 'local', self.write(local))), {'login/01', 'cart/01'})
        self.cli(helper, 'local', self.write(local * 2), ok=False)
        self.cli(helper, 'local', self.write([dict(id='01')]), ok=False)

    def test_failed_integration_preserves_recovery_and_blocks_dependents(self):
        base = self.rev()
        git(self.repo, 'checkout', '-qb', 'feature')
        for name in ('a', 'b'):
            git(self.repo, 'checkout', '-qb', name, base)
            (self.repo / name).write_text('present')
            git(self.repo, 'add', name)
            git(self.repo, 'commit', '-qm', name)
        git(self.repo, 'checkout', '-q', 'feature')
        for name in ('a', 'b'):
            git(self.repo, 'merge', '--no-edit', name)
        bad = self.rev()
        result = subprocess.run([sys.executable, '-c',
                                 "from pathlib import Path; exit(int(Path('a').exists() and Path('b').exists()))"],
                                cwd=self.repo)
        self.assertEqual(result.returncode, 1)
        git(self.repo, 'branch', 'recovery', bad)
        git(self.repo, 'reset', '--keep', base)
        state = dict(version=2, integration=dict(branch='feature', base_sha=base, head_sha=base),
                     nodes={'a': dict(status='failed'), 'b': dict(status='failed'),
                            'c': dict(status='pending', hard_deps=['a'])})
        path = self.write(state)
        graph = ROOT / 'skills/graph/scripts'
        self.assertEqual(self.cli(graph / 'plan_waves.py', path, '--limit', '2')['blocked'], {'c': ['a']})
        self.cli(graph / 'state.py', path, '--ship', ok=False)
        report = self.cli(ROOT / 'skills/goal/scripts/state.py', path, '--status')
        self.assertEqual(report['verified_tip'], base)
        self.assertEqual(self.rev('recovery'), bad)
        self.assertEqual(self.rev(), base)

    def test_layer_annotations_and_untracked_symlink(self):
        self.app.write_text('index')
        git(self.repo, 'add', 'app.txt')
        self.app.write_text('working')
        (self.repo / 'link').symlink_to('app.txt')
        scan = self.cli(UNDERSTAND, 'scan')
        ann = self.repo / scan['annotations']
        data = json.loads(ann.read_text())
        for file in data['files']:
            file['summary'] = file['layer']
        ann.write_text(json.dumps(data))
        self.cli(UNDERSTAND, 'scan')
        self.assertEqual(json.loads(ann.read_text()), data)
        self.assertEqual([f['summary'] for f in data['files']], ['staged', 'unstaged', 'untracked'])
        self.assertFalse(self.cli(UNDERSTAND, 'render')['warnings'])
        self.assertEqual(self.cli(REVIEW_SCOPE)['untracked'][-1]['type'], 'symlink')
