"""11E.6b: a controlled, shorter construction strike using the shared action exporter."""
from build_pilot_axe_action import build, OUT

# Seconds, camera-space pitch/yaw/roll degrees, translation metres.
KEYS = [
    (0.00, (0, 0, 0), (0, 0, 0)),
    (0.18, (22, -4, -5), (.01, .035, .045)),
    (0.28, (30, -6, -8), (.02, .045, .06)),
    (0.43, (-33, 6, 18), (.018, -.13, -.10)),
    (0.49, (-27, 5, 16), (.02, -.105, -.075)),
    (0.76, (0, 0, 0), (0, 0, 0)),
]
IMPACT = KEYS[3][0]

if __name__ == '__main__':
    build('man-hammer', 'build_strike', KEYS, IMPACT, OUT/'hammer', '11E.6b-candidate')
