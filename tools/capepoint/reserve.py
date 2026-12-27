"""Inside the gate, larger than life: the rock garden, protea banks, dark water with flamingos, the cross on its knoll, the white farm; and the lighthouse, which stands in three sizes so that it grows all the way."""
import math
from . import plan as P, way as W
from .rocks import SKIN

LAMP = ((16500, 20000, 8.4), (20000, 21720, 7.2), (21720, 26000, 3.4))      # from metre, to metre, how large: it changes only where the land hides it


def apply(S, api):
    t, R = api['tool'], api['R']; x, y = map(float, W.xy(*P.LIGHT)); g = float(W.ground(x, y))
    for a, b, k in LAMP: t.pin('kp_vuurtoring', x, y, 205, g - .6 * k, scale=k, rideM=[a, b], clearM=70)
    S['afloat'].append({'kind': 'lamp', 'lat': P.LIGHT[0], 'lon': P.LIGHT[1], 'y': round(g + 25.4 * 3.1, 1), 'everyS': 7, 'sizeM': 16, 'color': '#fff3cf'})
    t.big('kp_hek', P.GATE, 'right', 0, facing='along', rot=0, roadYM=-.05, clearM=16, unlessBuilt=0)
    [t.take(P.GATE, s, 11, 9) for s in ('left', 'right')]
    # rocks; the wind pumps keep their ground
    [t.take(m, s, l, 8) for m, s, l in P.PUMPS]
    side = lambda v: 'right' if v > 0 else 'left'
    for i, (m, l, k, s) in enumerate(P.TOWERS):
        half = {'a': 7, 'b': 6.5, 'c': 9.5, 'd': 13, 'e': 4, 'arch': 15}[s] * k; lat = max(abs(l), 7.0 + 3.4 * k)
        t.big(f"kp_klip{s}{SKIN.get(s, '_erratic')}", m, side(l), lat, r=half * .75, rot=R.randrange(-14, 15), scale=k, y=-.25, clearM=round(half), unlessBuilt=0)
        for j in range(2): c = 'ebda'[(i * 2 + j) % 4]; t.big(f"kp_klip{c}{SKIN.get(c, '_erratic')}", m + (-1) ** j * (half + 2.5 + 2 * j), side(l), max(9.5, lat - 3 + 2 * j), rot=R.randrange(360), scale=round(R.uniform(.28, .5) * (1 if c == 'e' else .45), 2), y=-.2, clearM=2, unlessBuilt=0)
    # proteas in banks of one kind, open heath between them
    def bank(a, b, kinds, share, near=6.2, deep=8, sides=('left', 'right')):
        for m in range(a, b, 5):
            for s in sides:
                if R.random() < share * 1.7:
                    l = near + R.random() ** 1.5 * deep; q = m + R.uniform(-2.5, 2.5)
                    if t.free(q, s, l, .9, 5.3): t.it(kinds[R.randrange(len(kinds))], q, s, l, r=.5, scale=round(R.uniform(.85, 1.35), 2), rot=R.randrange(360))
    PINK, ROSE, GOLD = ('protea0', 'protea0', 'protea1'), ('protea1',), ('protea2',)
    for a, b, kinds, share in ((11820, 11980, GOLD, .5), (12720, 12960, PINK, .5), (13500, 13700, GOLD, .55), (14540, 14700, ROSE, .5), (15060, 15260, PINK, .5), (15560, 15740, GOLD, .5), (16220, 16420, PINK, .55), (10560, 10720, GOLD, .5), (11060, 11240, PINK, .5), (11380, 11560, ROSE, .5), (17800, 17960, ROSE, .5), (19240, 19440, GOLD, .5), (20480, 20700, PINK, .55), (21040, 21160, ROSE, .5), (22260, 22460, GOLD, .5), (23180, 23420, PINK, .5)): bank(a, b, kinds, share, sides=('left',) if a > 23000 else ('left', 'right'))
    bank(12000, 22600, ('protea0', 'protea2', 'protea1'), .07, 6.6, 12)
    # silver trees in a loose grove, a few at the farm, bent by the wind
    a, b = P.GROVE
    for i in range(120):
        m = a + (b - a) * ((i * .618034) % 1); s = ('left', 'right')[i % 2]; l = 8.6 + 22 * R.random() ** 1.4
        if t.free(m, s, l, 2.2, 5.6): t.it(f'silwer{i % 3}', m, s, l, r=1.6, scale=round(R.uniform(.8, 1.25), 2), rot=R.randrange(360))
    for i, (m, l) in enumerate(((18676, 18), (18684, 24), (18692, 17), (18804, 15), (18812, 21), (18822, 27), (18790, 48), (18700, 46))): t.it(f'silwer{i % 3}', m, 'right', l, r=1.6, scale=1.25, rot=R.randrange(360))
    # the old gun battery
    m, l = P.BATTERY; [t.big(q, m, 'right', l, rot=180, scale=1.5, y=.15, clearM=14 if i == 0 else 0, unlessBuilt=0) for i, q in enumerate(('cp_kransbattery_wornrock', 'cp_guns'))]; t.take(m, 'right', l, 16); t.big('cp_kransruin_wornrock', m + 44, 'right', 15, scale=1.3, r=8, face='road', y=.2, clearM=9, unlessBuilt=0); t.folk(m - 20, 'right', [8, 11], 4, 6, 'talk', 'away')
    # the old gate, the farm, the cross
    m, l = P.OLDGATE; t.it('ruine', m, 'left', -l, r=7, y=round(W.ele(m) + .1, 2)); m, l = P.FARM; t.it('opstal', m, 'right', l, r=13); t.it('skuur', m + 30, 'right', l + 5, r=8, rot=-18)
    for q in range(m - 34, m + 50, 4): abs(q - m) > 3 and t.it('muur', q, 'right', 13.5, foot=False)
    cx, cy = W.pos(*P.CROSS); t.pin('kp_kruis', cx, cy, W.head(P.CROSS[0] - 300) + 180, float(W.ground(cx, cy)) - .1, scale=2.0, clearM=16); t.take(P.CROSS[0], 'right', P.CROSS[1], 9)
    # wind pumps: a wheel that turns over a round tank, and what comes to drink
    for i, (m, s, l) in enumerate(P.PUMPS): t.it('windpomp', m, s, l, r=5, face='along', scale=1.3, rot=(18, -22)[s == 'right']); t.it('windwiel', m, s, l, face='along', scale=1.3, rot=(18, -22)[s == 'right'], spin={'rpm': 9 + 2 * i, 'up': 12.6})
    # dark water: reeds round it, flamingos standing in it, lilies by the road
    v = P.VLEI; from .ground import LEVEL
    for i in range(150):
        a = i * 2.39996; k = 1.0 + .16 * R.random(); m, l = v['m'] + v['along'] * k * math.cos(a), v['r'] + v['out'] * k * math.sin(a)
        if l > 11 and t.free(m, 'right', l, .5): t.it('riet', m, 'right', l, scale=round(R.uniform(.8, 1.25), 2), rot=R.randrange(360), up=-.1)
    for i in range(26): a = i * 2.39996; k = .84 * math.sqrt((i + .5) / 26); m, l = v['m'] + v['along'] * .8 * k * math.cos(a), v['r'] - 8 + v['out'] * .75 * k * math.sin(a); t.it(f'flamink{i % 3}', m, 'right', l, y=round(LEVEL - .18, 2), scale=1.5, rot=R.randrange(360), foot=False)
    for m in range(21580, 21950, 13): t.free(m, 'right', 9, .5) and t.it('aronskelk', m, 'right', 7.5 + 4 * R.random(), scale=1.2, rot=R.randrange(360))
    for m in range(19480, 19640, 11): t.it('aronskelk', m, 'left', 7 + 4 * R.random(), scale=1.15, rot=R.randrange(360))
    # the wreck on its beach
    x, y = W.pos(*P.WRECK); t.pin('kp_wrak', x, y, W.head(22800) + 28, float(W.ground(x, y)) + .5, scale=2.1, clearM=40)
