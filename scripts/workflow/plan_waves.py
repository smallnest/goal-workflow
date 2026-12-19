#!/usr/bin/env python3
"""Plan remaining waves from a normalized v2 graph. Never modify the checkpoint."""
import argparse
import json
import subprocess
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

from state import DONE, nodes_of, verify


def plan(state, limit):
    if limit < 1:
        raise ValueError('expected positive concurrency')
    verify(state, planning=True)
    nodes = nodes_of(state)
    done = set()
    waiting = {}
    for key, node in nodes.items():
        status = node['status']
        if status in DONE:
            done.add(key)
        elif status in ('pending', 'blocked'):
            waiting[key] = set(node['hard_deps'])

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
        wave = (sorted(preferred) + sorted(ready.difference(preferred)))[:limit]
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
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
