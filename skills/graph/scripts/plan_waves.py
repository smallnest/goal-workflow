#!/usr/bin/env python3
"""Plan remaining waves from a normalized v2 graph. Never modify the checkpoint."""
import argparse
import json
from graphlib import CycleError, TopologicalSorter
from pathlib import Path


def plan(state, limit):
    if state.get('version') != 2 or limit < 1:
        raise ValueError('expected version 2 and positive concurrency')
    nodes = state['nodes']
    done = set()
    waiting = {}
    for key, node in nodes.items():
        status = node['status']
        if status in ('integrated', 'shipped'):
            done.add(key)
        elif status in ('pending', 'blocked'):
            deps = node['hard_deps']
            if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
                raise ValueError(f'{key}: hard_deps must be a list of string IDs')
            hints = node.get('soft_order', [])
            if not isinstance(hints, list) or not all(isinstance(d, str) for d in hints):
                raise ValueError(f'{key}: soft_order must be a list of string IDs')
            waiting[key] = set(deps)
        elif status not in ('failed', 'skipped', 'in_progress', 'approved'):
            raise ValueError(f'{key}: unknown status {status}')

    cycles = []
    graph = waiting.copy()
    while graph:
        try:
            TopologicalSorter(graph).prepare()
            break
        except CycleError as error:
            cycle = error.args[1]
            cycles.append(cycle)
            for key in cycle[:-1]:
                del graph[key]

    waves = []
    while waiting:
        ready = {key for key, deps in waiting.items() if deps <= done}
        if not ready:
            break
        preferred = [key for key in ready if ready.isdisjoint(nodes[key].get('soft_order', []))]
        wave = sorted(preferred or ready)[:limit]
        waves.append(wave)
        done.update(wave)
        for key in wave:
            del waiting[key]
    blocked = {key: sorted(deps - done) for key, deps in waiting.items()}
    return {'waves': waves, 'cycles': cycles, 'blocked': blocked}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('state', type=Path)
    parser.add_argument('--limit', required=True, type=int)
    args = parser.parse_args()
    try:
        print(json.dumps(plan(json.loads(args.state.read_text(encoding='utf-8')), args.limit), indent=2))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
