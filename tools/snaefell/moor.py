"""The open moor: ribs of slate out of the heather, boulders, stacks of cut turf, the shooting hut, the ram on his rock, the hooded giant in the cloud."""
import random
from britain import walls
from . import way

BOX = [54.3720, 54.1180, -4.5240, -4.3040]      # (paint.py)


def apply(S, api):
    S['landPaint'] = {'file': 'textures/land/snaefell.webp', 'box': BOX}; P = S['place']; T = walls.kit(S); R = random.Random(78); put = lambda a, m, sd, l, rot, sc: P.append({'asset': a, 'atM': m, 'side': sd, 'lateralM': l, 'facing': 'road', 'turn': rot, 'scale': sc, 'clearM': 0, 'pinned': True}); it = lambda asset, m, sd, lat, **o: T.append({'asset': asset, 'atM': m, 'side': sd, 'lat': lat, **o})
    TRAM = lambda m, sd, l: sd == 'left' and 9200 < m < 11560 and l < 22
    C = [(3560, 'left', 15, 1), (4060, 'left', 17, 0), (5330, 'left', 14, 2), (5760, 'left', 15, 3), (6330, 'left', 13, 1), (6960, 'left', 15, 2), (7600, 'left', 16, 1), (8330, 'left', 15, 3), (8700, 'left', 18, 0), (9190, 'right', 15, 1), (9560, 'right', 16, 2), (10080, 'right', 15, 0), (10600, 'right', 24, 3), (10860, 'right', 16, 3), (11780, 'left', 16, 0), (12210, 'left', 15, 2), (13010, 'left', 19, 2), (13480, 'left', 17, 0), (14280, 'left', 14, 3), (14460, 'left', 13, 1), (14780, 'left', 16, 2), (15010, 'left', 14, 0), (15640, 'left', 16, 1), (15960, 'left', 17, 2), (16240, 'left', 15, 3)]
    for m, sd, l, k in C:
        j = (0, 1, 3, 2)[k]; put('br_crag' + 'abcd'[j], m, sd, max(l, (10., 13., 8., 16.)[j]) + 2.5, round(R.uniform(-14, 14), 1), round(R.uniform(1.0, 1.3), 2))
        for _ in range(R.randrange(2, 5)): s = R.uniform(.5, 1.15); q = round(max(5.6 + 1.9 * s, l - R.uniform(2, 9)), 1); put('br_rock' + 'abc'[R.randrange(3)], round(m + R.uniform(-18, 18), 1), sd, q, R.randrange(360), round(s, 2))
    for m in range(3100, 16300, 92):
        for sd in ('left', 'right'):
            s, l = R.uniform(.45, 1.25), R.uniform(8, 40)
            if R.random() < .42 and not TRAM(m, sd, l) and not 11250 < m < 11600: put('br_rock' + 'abc'[R.randrange(3)], round(m + R.uniform(-36, 36), 1), sd, round(l, 1), R.randrange(360), round(s, 2))
    # turf cut for winter, in rows
    for m, sd, l in ((6860, 'right', 9), (6872, 'right', 13), (6884, 'right', 9.5), (6900, 'right', 14), (7120, 'left', 10), (7134, 'left', 13.5), (7150, 'left', 10.5), (7700, 'right', 10), (7716, 'right', 13), (12110, 'right', 10), (12126, 'right', 13)): it('sn_peat', m, sd, l, rot=R.randrange(-20, 20), scale=1.25)
    it('sn_farma', 3700, 'left', 21, rot=6); it('sn_byre', 3726, 'left', 26, rot=50); it('sn_tholtan', 4330, 'right', 17, rot=-12, scale=1.1); it('sn_thatchb', 5420, 'left', 19, rot=8, scale=1.15)
    it('sn_tholtan', 7190, 'left', 17.5, rot=14, scale=1.1); it('sn_tholtan', 15320, 'right', 17.5, rot=-8, scale=1.1); it('br_shepherd', 6892, 'right', 11.4, rot=60, scale=1.1); it('br_quad', 6914, 'right', 10, rot=30)
    it('sn_hut', 8055, 'left', 20, rot=-14); it('sn_table', 8040, 'left', 13, rot=80)
    it('sn_ramrock', 6206, 'left', 25, rot=60, scale=1.35); it('sn_giant', 8905, 'left', 27, rot=38, up=-.6)
    it('sn_ramrock', 13196, 'left', 13, rot=-60, scale=1.05)
