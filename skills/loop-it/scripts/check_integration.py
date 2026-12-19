#!/usr/bin/env python3
"""Print the verified integration tip for a new Issue branch. Read-only."""
import argparse
import json
import subprocess
from pathlib import Path

from state import DONE, verify


def check(state, issue):
    issues = state['issues']
    current = issues[issue]
    if current['status'] != 'pending':
        raise ValueError('only pending Issues may start a new branch')
    tip = verify(state)
    for key in current['hard_deps']:
        if issues[key]['status'] not in DONE:
            raise ValueError(f'{key} is not integrated')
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
