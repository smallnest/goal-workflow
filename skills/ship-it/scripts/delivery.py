"""Resolve authorized actions without running Git or forge commands."""
import argparse
import json

ACTIONS = ('commit', 'push', 'create_pr', 'merge', 'comment', 'close_issue', 'delete_branch')


def resolve(args):
    actions = {name for name in ACTIONS if getattr(args, name)}
    if args.all:
        actions.update(ACTIONS[:-1])
    if not actions:
        if args.auto_merge:
            actions.add('merge')
        if args.auto_close:
            actions.add('close_issue')
    if args.tracker == 'local':
        if args.push or args.create_pr:
            raise ValueError('Local tracker cannot push or create PRs')
        actions.difference_update(('push', 'create_pr'))
    if args.one_way and not args.confirmed and actions.intersection(('merge', 'comment')):
        raise ValueError('One-way change needs explicit confirmation for merge or comment')
    if args.pr_exists:
        actions.discard('create_pr')
    return [name for name in ACTIONS if name in actions]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--tracker', required=True, choices=('github', 'gitlab', 'local'))
    for name in (*ACTIONS, 'all', 'auto_merge', 'auto_close', 'one_way', 'confirmed', 'pr_exists'):
        flag = {'create_pr': 'pr', 'close_issue': 'close'}.get(name, name.replace('_', '-'))
        parser.add_argument('--' + flag, dest=name, action='store_true')
    try:
        print(json.dumps({'actions': resolve(parser.parse_args())}))
    except ValueError as error:
        parser.error(str(error))
