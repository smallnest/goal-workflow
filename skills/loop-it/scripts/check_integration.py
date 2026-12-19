#!/usr/bin/env python3
"""Print the verified integration tip for a new Issue branch. Read-only."""
import argparse
import json
import subprocess
from pathlib import Path


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


def check(state, issue):
    if state['version'] != 2 or git('status', '--porcelain=v1'):
        raise ValueError('expected a v2 checkpoint and clean worktree')
    integration = state['integration']
    tip = git('rev-parse', '--verify', 'refs/heads/' + integration['branch'] + '^{commit}')
    if tip != integration['head_sha']:
        raise ValueError('integration tip changed, reconcile before resuming')
    issues = state['issues']
    current = issues[issue]
    if current['status'] != 'pending':
        raise ValueError('only pending Issues may start a new branch')
    deps = current['hard_deps']
    if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
        raise ValueError('hard_deps must be a list of string IDs')
    for key in deps:
        dep = issues[key]
        if dep['status'] not in ('integrated', 'shipped'):
            raise ValueError(f'{key} is not integrated')
        sha = dep['integrated_sha']
        if git('rev-parse', '--verify', '--end-of-options', sha + '^{commit}') != sha:
            raise ValueError(f'{key} needs a full commit SHA')
        if git('merge-base', sha, tip) != sha:
            raise ValueError(f'{key} is missing from the integration branch')
    return tip


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('state', type=Path)
    parser.add_argument('issue')
    args = parser.parse_args()
    try:
        print(check(json.loads(args.state.read_text(encoding='utf-8')), args.issue))
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
