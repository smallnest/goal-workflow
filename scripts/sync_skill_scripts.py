"""Distribute standalone helpers. Run after editing scripts/workflow/*.py."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNERS = ['graph', 'loop-it']
DISTRIBUTION = {
    'review_scope.py': ['review-it', 'ship-it', 'understand'],
    'delivery.py': ['ship-it'],
    'evidence.py': ['verify-it', 'review-it', 'walkthrough', 'ship-it'],
    'inputs.py': [*RUNNERS, 'goal-workflow-setup'],
    'state.py': [*RUNNERS, 'goal'],
    'plan_waves.py': RUNNERS,
    'handoff.py': [*RUNNERS, 'implement-it'],
}


def sync(check):
    stale = []
    for name, skills in DISTRIBUTION.items():
        source = ROOT / 'scripts/workflow' / name
        content = source.read_bytes()
        for skill in skills:
            folder = ROOT / 'skills' / skill
            target = (folder if skill == 'understand' else folder / 'scripts') / name
            if target.exists() and target.read_bytes() == content:
                continue
            if check:
                stale.append(str(target.relative_to(ROOT)))
            else:
                target.parent.mkdir(exist_ok=True)
                target.write_bytes(content)
    return stale


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    stale = sync(parser.parse_args().check)
    if stale:
        raise SystemExit('Run scripts/sync_skill_scripts.py to update ' + ', '.join(stale))
