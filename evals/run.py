"""Offline policy scenarios plus real Git regression exercises. Optional agent adapter."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
POLICY = ROOT / 'skills/ship-it/scripts/delivery.py'


class OfflineDelivery(unittest.TestCase):
    adapter = None

    def intent(self, case, tracker, folder):
        if not self.adapter:
            return case['flags']
        request = {'prompt': case['prompt'], 'tracker': tracker,
                   'skill': (ROOT / 'skills/ship-it/SKILL.md').read_text(),
                   'instructions': 'Return a JSON array of explicit action flags only. No writes.'}
        response = subprocess.run([self.adapter], input=json.dumps(request, ensure_ascii=False),
                                  cwd=folder, capture_output=True, text=True, timeout=90, check=True)
        flags = json.loads(response.stdout)
        allowed = {'--commit', '--push', '--pr', '--merge', '--comment', '--close',
                   '--all', '--delete-branch'}
        self.assertIsInstance(flags, list)
        self.assertTrue(set(flags) <= allowed, flags)
        self.assertCountEqual(flags, case["flags"])
        return flags

    def exercise(self, case, tracker, folder):
        github = tracker == 'github'
        cli = 'gh' if github else 'glab'
        request = 'pr' if github else 'mr'
        fake = folder / cli
        shutil.copyfile(HERE / 'fixtures/forge.py', fake)
        env = dict(os.environ, FAKE_FORGE_DIR=str(folder))

        def forge(*args):
            return subprocess.check_output([sys.executable, fake, *args], env=env, cwd=folder)

        flags = self.intent(case, tracker, folder) + case.get('context', [])
        flags += case.get('defaults', ['--auto-merge', '--auto-close'])
        for attempt in range(2 if case.get('repeat') else 1):
            if '--pr' in flags and tracker != 'local' and json.loads(forge(request, 'list')):
                flags.append('--pr-exists')
            result = subprocess.run([sys.executable, POLICY, '--tracker', tracker, *flags],
                                    cwd=folder, capture_output=True, text=True)
            if case.get('blocked'):
                self.assertEqual(result.returncode, 2, result.stdout)
                return
            self.assertEqual(result.returncode, 0, result.stderr)
            actions = json.loads(result.stdout)['actions']
            self.assertEqual(actions, [] if attempt else case['expected'])
            for action in actions:
                if tracker == 'local' or action in ('commit', 'push'):
                    continue
                command = {'create_pr': (request, 'create'), 'merge': (request, 'merge'),
                           'comment': ('issue', 'comment' if github else 'note'),
                           'close_issue': ('issue', 'close')}[action]
                forge(*command)
        log = folder / 'calls.jsonl'
        if tracker == 'local':
            self.assertFalse(log.exists())
        if case.get('repeat'):
            calls = [json.loads(line)[2] for line in log.read_text().splitlines()]
            self.assertEqual(calls, ['list', 'create', 'list'])

    def test_delivery_scenarios(self):
        for case in json.loads((HERE / 'scenarios.json').read_text()):
            for tracker in ([case['tracker']] if 'tracker' in case else ['github', 'gitlab']):
                with self.subTest(prompt=case['prompt'], tracker=tracker), tempfile.TemporaryDirectory() as td:
                    self.exercise(case, tracker, Path(td))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--agent', type=Path, help='trusted read-only intent adapter executable')
    parser.add_argument('--delivery-only', action='store_true')
    args = parser.parse_args()
    if args.agent:
        OfflineDelivery.adapter = str(args.agent.resolve())
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(OfflineDelivery)
    if not args.delivery_only:
        suite.addTests(unittest.defaultTestLoader.discover(str(ROOT / 'tests')))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(not result.wasSuccessful())
