"""Normalize decoded tracker and contract JSON without executing any commands."""
import argparse
import json
from pathlib import Path
import re


def contract(data):
    if type(data['version']) is not int or data['version'] != 1:
        raise ValueError('expected a v1 contract')
    for field in ('auto_merge', 'auto_close'):
        if type(data['delivery'][field]) is not bool:
            raise ValueError(f'{field} must be boolean')
    for section, field, minimum in [('execution', 'concurrency', 1), ('execution', 'max_retries', 0),
                                    ('review', 'max_rounds', 1)]:
        value = data[section][field]
        if type(value) is not int or value < minimum:
            raise ValueError(f'invalid {section}.{field}')
    if data['review']['independent'] is not True:
        raise ValueError('independent review required')
    if not all(isinstance(value, str) and value.strip() for value in
               [data['repository']['default_branch'], data['tracker']['type'], *data['checks'].values()]):
        raise ValueError('invalid branch, tracker or check command')
    return data


def issue_id(value, local):
    if type(value) not in (str, int):
        raise ValueError('invalid issue ID')
    key = str(value).strip()
    if local:
        if '/' not in key or any(part in ('', '.', '..') for part in key.split('/')):
            raise ValueError(f'expected namespaced Local ID: {key}')
        return key
    if not re.fullmatch(r'#?[1-9]\d*', key):
        raise ValueError(f'expected repository issue number: {key}')
    return key.removeprefix('#')


def issues(records, local):
    nodes = {}
    for record in records:
        key = issue_id(record['id'], local)
        if key in nodes:
            raise ValueError(f'duplicate ID: {key}')
        status = record.get('status', 'open')
        if status not in ('open', 'pending', 'blocked'):
            raise ValueError(f'{key}: reconcile existing work against checkpoint first')
        if 'hard_deps' in record or 'deps' in record:
            raise ValueError(f'{key}: use raw tracker fields or keep this normalized node in the checkpoint')
        hard = record.get('depends_on' if local else 'blockedBy', [])
        soft = record.get('soft_order', [])
        if not isinstance(hard, list) or not isinstance(soft, list):
            raise ValueError('expected dependency arrays')
        hard = {issue_id(d, local) for d in hard}
        soft = {issue_id(d, local) for d in soft}
        if not local:
            for line in record.get('body', '').splitlines():
                match = re.match(r'^\s*(Blocked by|Soft order):\s*(.*)$', line, re.I)
                if match and match[2].lower().strip() not in ('none', 'n/a'):
                    target = hard if match[1].lower() == 'blocked by' else soft
                    target.update(issue_id(d, False) for d in match[2].split(','))
        nodes[key] = dict(record, id=key, status='pending' if status == 'open' else status,
                          hard_deps=sorted(hard), soft_order=sorted(soft - hard))
    return nodes


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kind', choices=('contract', 'local', 'github', 'gitlab'))
    parser.add_argument('file', type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.file.read_text())
        result = contract(data) if args.kind == 'contract' else issues(data, args.kind == 'local')
        print(json.dumps(result, indent=2))
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
        parser.error(str(error))
