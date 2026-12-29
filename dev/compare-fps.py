"""Compare two completed check-city.py --fps runs, weighting each view equally by frame count."""
import json
import statistics
import sys
from pathlib import Path


def load(folder):
    run = json.loads((Path(__file__).resolve().parents[1] / 'outputs' / folder / 'city.json').read_text())
    if run['errors']:
        raise ValueError(run['errors'])
    return run['views']


before, after = map(load, sys.argv[1:])
samples = []
for name in ('centrum', 'ulice', 'mistek', 'slalom'):
    left, right = before[name], after[name]
    a, b = left['bench'], right['bench']
    for key in ('hash', 'quality', 'canvas', 'scale'):
        if a[key] != b[key]:
            raise ValueError(f'{name} has different {key}')
    if left['position'] != right['position'] or left['adaptive'] or right['adaptive']:
        raise ValueError(f'Camera or automatic resolution changed in {name}')
    if set(left['stream']['active']) != set(right['stream']['active']):
        raise ValueError(f'Different active models in {name}')
    x, y = a['fpsMean'], b['fpsMean']
    print(f"{name:9} {x:.3f} -> {y:.3f} FPS ({y/x-1:+.1%}), frames {a['frames']}/{b['frames']}")
    if min(a['frames'], b['frames']) < 30:
        print('  Short sample. Repeat on a physical GPU before drawing gameplay conclusions.')
    samples.append((x, y))

# Average the time to render one frame in each view before converting back to FPS.
x, y = map(statistics.harmonic_mean, zip(*samples))
print(f'Combined {x:.3f} -> {y:.3f} FPS ({y/x-1:+.1%})')
