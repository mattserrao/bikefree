"""The broken ground beside the road over the passes: ribs of rock that come out of the bracken, boulders under them, thorns and rowans that hold on beside them. So that no kilometre of the open fell is empty."""
import random
from britain import walls
from . import way


def apply(S, api):
    T = walls.kit(S); R = random.Random(77)
    # crags on the side where the hill rises: metre, side, how far off, which
    C = [(10150, 'right', 17, 1), (10420, 'left', 15, 3), (10540, 'right', 14, 0), (10700, 'right', 20, 2), (10910, 'right', 13, 1), (11060, 'left', 14, 3), (11190, 'right', 15, 0), (11330, 'right', 12, 3), (11520, 'right', 15, 2), (11680, 'right', 12, 1), (11830, 'right', 16, 0), (11990, 'left', 13, 1), (12140, 'right', 17, 2), (12310, 'left', 14, 0), (12560, 'left', 15, 1), (12720, 'right', 20, 2), (12900, 'left', 13, 3), (13110, 'left', 15, 0), (13350, 'right', 24, 1), (13620, 'left', 17, 2), (13980, 'right', 22, 0), (14330, 'left', 20, 1), (14760, 'left', 18, 0), (15120, 'right', 30, 2),
         (16230, 'left', 16, 1), (16480, 'right', 18, 0), (16640, 'right', 12, 3), (17500, 'right', 15, 1), (17640, 'left', 14, 0), (17760, 'right', 16, 2), (17900, 'left', 13, 1), (18060, 'right', 14, 0), (18180, 'left', 15, 3), (19120, 'right', 15, 1), (19230, 'left', 17, 0), (19620, 'left', 16, 2), (19780, 'right', 13, 1), (19920, 'right', 14, 0), (20060, 'left', 15, 3), (20620, 'left', 24, 1), (21460, 'right', 28, 2), (22060, 'right', 30, 0)]
    for m, sd, l, k in C: T.append({'asset': f'br_crag{k}', 'atM': m, 'side': sd, 'lat': l, 'rot': R.uniform(-16, 16), 'scale': round(R.uniform(.9, 1.25), 2), 'up': -.3})
    for m, sd, l, k in C:
        for _ in range(R.randrange(2, 5)): T.append({'asset': f'br_boulder{R.randrange(3)}', 'atM': round(m + R.uniform(-16, 16), 1), 'side': sd, 'lat': round(max(5.6, l - R.uniform(3, 9)), 1), 'rot': R.randrange(360), 'scale': round(R.uniform(.45, 1.2), 2), 'up': -.25})
