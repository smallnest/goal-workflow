"""Check a v2 loop or graph checkpoint against Git without modifying refs."""
import argparse
import json
import subprocess
from graphlib import TopologicalSorter
from pathlib import Path

TRANSITIONS = {
    'pending': {'blocked', 'in_progress', 'skipped'},
    'blocked': {'pending', 'skipped'},
    'in_progress': {'approved', 'failed'},
    'approved': {'in_progress', 'integrated', 'failed'},
    'failed': {'pending', 'skipped'},
    'integrated': {'shipped'},
    'shipped': set(),
    'skipped': set(),
}
DONE = {'integrated', 'shipped'}


def git(*args, cwd='.'):
    return subprocess.check_output(['git', *args], cwd=cwd, text=True).strip()


def ancestor(sha, tip):
    if git('rev-parse', '--verify', '--end-of-options', sha + '^{commit}') != sha:
        raise ValueError('expected full commit SHA')
    return subprocess.run(['git', 'merge-base', '--is-ancestor', sha, tip]).returncode == 0


def qualified(key):
    return '/' in key and all(part not in ('', '.', '..') for part in key.split('/'))


def nodes_of(state):
    if type(state['version']) is not int or state['version'] != 2 or ('nodes' in state) == ('issues' in state):
        raise ValueError('expected v2 with either nodes or issues')
    nodes = state.get('nodes', state.get('issues'))
    tracker = state.get('tracker')
    local = (tracker.get('type') if isinstance(tracker, dict) else tracker) == 'local'
    for key, node in nodes.items():
        if not key.strip() or node['status'] not in TRANSITIONS:
            raise ValueError(f'{key}: invalid ID or status')
        if local and not qualified(key):
            raise ValueError(f'{key}: expected namespaced Local ID')
        for field in ('hard_deps', 'soft_order'):
            edges = node.get(field, [])
            if not isinstance(edges, list) or not all(isinstance(d, str) and d for d in edges):
                raise ValueError(f'{key}: invalid {field}')
            if local and any(not qualified(d) for d in edges):
                raise ValueError(f'{key}: unqualified Local dependency')
    return nodes


def transition(previous, current):
    nodes = nodes_of(current)
    if any(current['integration'][k] != previous['integration'][k] for k in ('branch', 'base_sha')):
        raise ValueError('integration branch changed')
    prior = nodes_of(previous)
    for key in nodes.keys() - prior.keys():
        if nodes[key]['status'] not in ('pending', 'blocked'):
            raise ValueError(f'{key}: new work must start pending or blocked')
    for key, old in prior.items():
        new = nodes[key]
        if new['status'] != old['status'] and new['status'] not in TRANSITIONS[old['status']]:
            raise ValueError(f'{key}: illegal transition')
        if old['status'] in DONE and any(old[k] != new[k] for k in ('integrated_sha', 'head_sha', 'hard_deps')):
            raise ValueError(f'{key}: integrated SHA changed')


def verify_delivery(state, node):
    target = git('rev-parse', '--verify', 'refs/heads/' + state['default_branch'])
    delivered = node['delivery_sha']
    if not ancestor(delivered, target):
        raise ValueError('delivery missing from target branch')
    if not ancestor(node['integrated_sha'], delivered):
        source = node['squash_source_sha']
        if (not ancestor(node['integrated_sha'], source) or
                not ancestor(source, state['integration']['head_sha']) or
                git('rev-parse', source + '^{tree}') != git('rev-parse', delivered + '^{tree}')):
            raise ValueError('cannot verify squash delivery')


def verify(state, *, planning=False):
    nodes = nodes_of(state)
    if planning and 'integration' not in state and all(
            n['status'] in ('pending', 'blocked', 'skipped') for n in nodes.values()):
        return None
    integration = state['integration']
    branch = integration['branch']
    if branch == state.get('default_branch'):
        raise ValueError('integration cannot use default branch')
    tip = git('rev-parse', '--verify', 'refs/heads/' + branch + '^{commit}')
    if git('status', '--porcelain=v1', '--untracked-files=all'):
        raise ValueError('dirty worktree, preserve and reconcile')
    active = {}
    completed = {}
    for key, node in nodes.items():
        status = node['status']
        if status in DONE:
            completed[key] = node['hard_deps']
            sha = node['integrated_sha']
            if not ancestor(sha, tip) or not ancestor(node['head_sha'], sha):
                raise ValueError(f'{key} is missing from the integration branch')
            if any(nodes[d]['status'] not in DONE for d in node['hard_deps']):
                raise ValueError(f'{key}: unfinished dependency')
            if status == 'shipped':
                verify_delivery(state, node)
        elif status in ('in_progress', 'approved'):
            phase = node['phase']
            if phase not in ('prepare', 'implement', 'review', 'integrate', 'verify'):
                raise ValueError(f'{key}: invalid resume phase')
            if status == 'approved' and (node['reviewed_sha'] != node['head_sha'] or node['review_verdict'] != 'CLEAN'):
                raise ValueError(f'{key}: stale approval')
            if phase == 'prepare' and status != 'in_progress':
                raise ValueError(f'{key}: invalid approved phase')
            if phase != 'prepare':
                path = Path(node['worktree']).resolve()
                if (Path(git('rev-parse', '--show-toplevel', cwd=path)).resolve() != path or
                        git('rev-parse', '--path-format=absolute', '--git-common-dir', cwd=path) !=
                        git('rev-parse', '--path-format=absolute', '--git-common-dir') or
                        git('branch', '--show-current', cwd=path) != node['branch'] or
                        git('status', '--porcelain=v1', cwd=path)):
                    raise ValueError(f'{key}: wrong or dirty worktree')
                head = git('rev-parse', 'HEAD', cwd=path)
                if head != node['head_sha'] or not ancestor(node['base_sha'], head):
                    raise ValueError(f'{key}: worker tip changed')
                if head != node['base_sha'] and ancestor(head, tip):
                    phase = 'verify'
                elif phase == 'verify':
                    raise ValueError(f'{key}: expected merge missing, reconcile before verification')
            active[key] = phase
    TopologicalSorter(completed).prepare()
    if tip != integration['head_sha']:
        if 'verify' in active.values():
            raise ValueError('tip changed after merge, reconcile and verify before resuming, do not merge again')
        raise ValueError('integration tip changed, reconcile before resuming')
    if git('branch', '--show-current') != branch:
        raise ValueError('check from integration checkout')
    if not ancestor(integration['base_sha'], tip):
        raise ValueError('integration base is missing')
    if active:
        raise ValueError('resume unfinished phases before scheduling: ' + json.dumps(active))
    if completed or tip != integration['base_sha'] or integration.get('reviewed_sha'):
        if (integration.get('reviewed_sha') != tip or integration.get('checks') != 'passed' or
                integration.get('review_verdict') != 'CLEAN' or integration.get('independent') is not True):
            raise ValueError('stale review or failed integration checks')
    return tip


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('state', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--previous', type=Path)
    mode.add_argument('--ship', action='store_true')
    mode.add_argument('--status', action='store_true')
    args = parser.parse_args()
    try:
        state = json.loads(args.state.read_text())
        if args.previous:
            transition(json.loads(args.previous.read_text()), state)
        elif args.status:
            nodes = nodes_of(state)
            result = {'integration': state['integration'], 'tasks': {
                key: {field: node[field] for field in ('status', 'phase', 'error_class', 'hard_deps') if field in node}
                for key, node in nodes.items()}}
            try:
                result['verified_tip'] = verify(state)
            except (KeyError, ValueError, TypeError, OSError, subprocess.CalledProcessError) as error:
                result['reconcile'] = str(error)
            print(json.dumps(result, indent=2))
        else:
            tip = verify(state)
            if args.ship:
                statuses = {node['status'] for node in nodes_of(state).values()}
                if 'integrated' not in statuses or statuses - DONE - {'skipped'}:
                    raise ValueError('no deliverable batch or incomplete tasks')
            print(tip)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
