"""Alpha 11E.6c: paired shaft grip and controlled dig/scoop/lift action."""
import sys
from build_pilot_axe_action import build, OUT

# Seconds, camera-space pitch/yaw/roll degrees, translation metres.
KEYS = [
    (0.00, (0, 0, 0), (0, 0, 0)),
    (0.24, (13, -3, -3), (.015, -.055, .025)),
    (0.50, (-28, 3, 12), (.025, -.15, -.10)),
    (0.72, (-30, 4, 8), (.015, -.15, -.14)),
    (0.99, (8, -3, -5), (.025, -.11, -.05)),
    (1.20, (14, -5, -7), (.025, -.095, .005)),
    (1.52, (0, 0, 0), (0, 0, 0)),
]
IMPACT=KEYS[2][0]

if __name__=='__main__':
    variants=sys.argv[1:] or ['man','woman']
    for variant in variants:
        if variant not in ('man','woman'):
            raise SystemExit('Expected man or woman')
        build(f'{variant}-shovel','dig',KEYS,IMPACT,OUT/'shovel'/variant,'11E.6c-candidate')
