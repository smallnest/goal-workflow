"""Verify a worker result from the assigned worktree before accepting PASS."""
import argparse
import json
import os
import subprocess
from pathlib import Path


def git(*args):
    return subprocess.check_output(['git', *args])


def validate(record, branch, base, required):
    if type(record['version']) is not int or record['version'] != 1 or record['result'] != 'PASS':
        raise ValueError('expected v1 PASS')
    if record['blocker'] is not None or record['baseline_failures'] != []:
        raise ValueError('unresolved failure')
    for field in ('changed', 'new_work'):
        if not isinstance(record[field], list) or not all(isinstance(s, str) and s.strip() for s in record[field]):
            raise ValueError(f'invalid {field}')
    if git('branch', '--show-current').decode().strip() != branch or record['branch'] != branch:
        raise ValueError('wrong branch')
    head = git('rev-parse', 'HEAD').decode().strip()
    if record['head_sha'] != head or git('status', '--porcelain=v1', '--untracked-files=all'):
        raise ValueError('stale head or dirty worktree')
    if base == head or git('merge-base', base, head).decode().strip() != base:
        raise ValueError('wrong worker base or empty branch')
    files = git('diff', '--no-renames', '--name-only', '-z', base, head).split(b'\0')
    if sorted(record['changed']) != sorted(os.fsdecode(p) for p in files if p):
        raise ValueError('changed paths differ')
    commands = set()
    if not isinstance(record['checks'], list) or not record['checks']:
        raise ValueError('missing checks')
    for check in record['checks']:
        if (type(check['exit_code']) is not int or check['exit_code'] != 0 or
                not all(isinstance(check[k], str) and check[k].strip() for k in ('command', 'observed'))):
            raise ValueError('failed or invalid worker check')
        commands.add(check['command'])
    if set(required) - commands:
        raise ValueError('missing required command')
    return {'ok': True, 'head_sha': head, 'branch': branch}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record', type=Path)
    parser.add_argument('--branch', required=True)
    parser.add_argument('--base', required=True)
    parser.add_argument('--require', action='append', required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(validate(json.loads(args.record.read_text()), args.branch, args.base, args.require)))
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
