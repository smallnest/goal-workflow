import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_workflow_scripts import ROOT, git, init_repo

PLAN = ROOT / 'skills/graph/scripts/plan_waves.py'
CHECK = ROOT / 'skills/loop-it/scripts/check_integration.py'


class WaveTests(unittest.TestCase):
    def plan(self, nodes):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / 'graph.json'
            path.write_text(json.dumps({'version': 2, 'nodes': nodes}))
            return json.loads(subprocess.check_output([sys.executable, PLAN, path, '--limit', '2']))

    def test_cycle_and_missing_dependency_leave_unrelated_work_ready(self):
        deps = {'a': ['b'], 'b': ['a'], 'c': ['missing'], 'd': ['c'], 'ok': []}
        result = self.plan({k: {'status': 'pending', 'hard_deps': v} for k, v in deps.items()})
        self.assertEqual(result['waves'], [['ok']])
        self.assertEqual(set(result['cycles'][0]), {'a', 'b'})
        self.assertEqual(result['blocked'], {k: v for k, v in deps.items() if k != 'ok'})

    def test_resume_preserves_namespaces_and_blocks_failed_wave(self):
        nodes = {'login/01': {'status': 'integrated'}, 'cart/01': {'status': 'failed'},
                 'login/02': {'status': 'pending', 'hard_deps': ['login/01']},
                 'cart/02': {'status': 'pending', 'hard_deps': ['cart/01']},
                 'working': {'status': 'in_progress'}}
        result = self.plan(nodes)
        self.assertEqual(result['waves'], [['login/02']])
        self.assertEqual(result['blocked'], {'cart/02': ['cart/01']})

    def test_soft_cycle_cannot_block_and_concurrency_is_bounded(self):
        nodes = {k: {'status': 'pending', 'hard_deps': [], 'soft_order': [v]}
                 for k, v in [('a', 'b'), ('b', 'c'), ('c', 'a')]}
        self.assertEqual(self.plan(nodes)['waves'], [['a', 'b'], ['c']])


class BranchTests(unittest.TestCase):
    def test_dependency_visible_without_delivery_and_resume_guards(self):
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td) / 'repo'
            repo.mkdir()
            init_repo(repo)
            base = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo, text=True).strip()
            git(repo, 'checkout', '-qb', 'feat/login')
            git(repo, 'checkout', '-qb', 'issue-a')
            (repo / 'provider').write_text('available')
            git(repo, 'add', 'provider')
            git(repo, 'commit', '-qm', 'A')
            tip = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo, text=True).strip()
            state = {'version': 2, 'integration': {'branch': 'feat/login', 'head_sha': base},
                     'issues': {'a': {'status': 'integrated', 'integrated_sha': tip},
                                'b': {'status': 'pending', 'hard_deps': ['a']}}}
            path = Path(td) / 'state.json'

            def check():
                path.write_text(json.dumps(state))
                return subprocess.run([sys.executable, CHECK, path, 'b'], cwd=repo,
                                      capture_output=True, text=True)

            self.assertIn('missing from', check().stderr)
            git(repo, 'checkout', '-q', 'feat/login')
            git(repo, 'merge', '--ff-only', 'issue-a')
            self.assertIn('tip changed', check().stderr)
            state['integration']['head_sha'] = tip
            result = check()
            self.assertEqual(result.returncode, 0, result.stderr)
            git(repo, 'checkout', '-qb', 'issue-b', result.stdout.strip())
            self.assertEqual((repo / 'provider').read_text(), 'available')
            state['issues']['b']['status'] = 'in_progress'
            self.assertIn('only pending', check().stderr)
