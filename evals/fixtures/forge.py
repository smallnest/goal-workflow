"""Stateful offline gh/glab substitute for a single branch and Issue."""
import json
import os
from pathlib import Path
import sys

folder = Path(os.environ['FAKE_FORGE_DIR'])
args = sys.argv[1:]
with (folder / 'calls.jsonl').open('a') as output:
    print(json.dumps([Path(sys.argv[0]).name, *args]), file=output)
opened = folder / 'open'
if args[:2] in (['pr', 'list'], ['mr', 'list']):
    print(json.dumps([{'number': 1, 'iid': 1, 'url': 'https://example.invalid/1'}] if opened.exists() else []))
elif args[:2] in (['pr', 'create'], ['mr', 'create']):
    opened.touch(exist_ok=False)
    print('https://example.invalid/1')
elif args[:2] in (['pr', 'merge'], ['mr', 'merge']):
    opened.unlink(missing_ok=True)
elif args[:2] not in (['issue', 'comment'], ['issue', 'note'], ['issue', 'close'],
                     ['auth', 'status'], ['pr', 'checks'], ['mr', 'view']):
    raise SystemExit('unsupported fake forge command')
