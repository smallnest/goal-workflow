"""Validate a v1 verification record for reuse at the current clean checkout."""
import argparse
import json
import subprocess
from datetime import datetime
from pathlib import Path


def text(value):
    return isinstance(value, str) and bool(value.strip())


def validate(record, required):
    if type(record['version']) is not int or record['version'] != 1:
        raise ValueError('expected evidence version 1')
    if not all(text(record[k]) for k in ('target', 'app', 'generated_at')):
        raise ValueError('missing evidence metadata')
    datetime.fromisoformat(record['generated_at'])
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    if record['source'] != {'head_sha': head, 'worktree': 'clean'}:
        raise ValueError('stale or dirty evidence')
    if subprocess.check_output(['git', 'status', '--porcelain=v1', '--untracked-files=all']):
        raise ValueError('dirty checkout')
    if not isinstance(record['checks'], list) or not record['checks']:
        raise ValueError('expected nonempty checks')
    ids = set()
    for check in record['checks']:
        if not all(text(check[k]) for k in ('id', 'requirement', 'observed')):
            raise ValueError('missing check metadata')
        key = check['id']
        if key in ids:
            raise ValueError(f'duplicate check {key}')
        ids.add(key)
        if check['kind'] not in ('command', 'browser', 'api', 'terminal', 'manual', 'analysis'):
            raise ValueError(f'{key}: unknown kind')
        if check['status'] != 'passed':
            raise ValueError(f'{key}: did not pass')
        code = check['exit_code']
        manual = check['kind'] in ('manual', 'analysis') and check['command'] is None
        if not (manual and code is None) and not (text(check['command']) and type(code) is int and code == 0):
            raise ValueError(f'{key}: invalid command or exit code')
        artifact = check.get('artifact')
        if artifact is not None and (not text(artifact) or not Path(artifact).is_file()):
            raise ValueError(f'{key}: missing artifact')
    missing = set(required) - ids
    if missing:
        raise ValueError(f'missing checks: {sorted(missing)}')
    if record['status'] != 'passed' or record['unverified'] != []:
        raise ValueError('aggregate must pass without unverified claims')
    return {'ok': True, 'head_sha': head, 'checks': sorted(ids)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record', type=Path)
    parser.add_argument('--require', action='append', required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(validate(json.loads(args.record.read_text()), args.require)))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
