"""Bare gneiss where the road is cut into the hill, in place of the pattern on the slope; the walls of the fjord and of the pass as beds of rock; blocks the ice left on the bare ground."""
import math, random
from . import way

KEEP = [(900, 1080), (3250, 3560), (15420, 15900), (9930, 10100)]      # people, houses or a view stand there


def runs():
    """[(from, to, side)]: where the land rises steeply close beside the road"""
    out = []
    for sd, s in (('left', -1), ('right', 1)):
        on = None
        for m in range(480, 17000, 10):
            a = way.beside(m, s * 12); bend = abs((way.head(m + 14) - way.head(m - 14) + 180) % 360 - 180); turn = (way.head(m + 14) - way.head(m - 14) + 180) % 360 - 180; ok = a > 3.2 and way.beside(m, s * 8) > 1.0 and not any(p < m < q for p, q in KEEP) and not (bend > 34 and turn * s > 0)
            if ok and on is None: on = m
            if not ok and on is not None:
                if m - on > 70: out.append((on, m, sd))
                on = None
    joined = []
    for a, b, sd in sorted(out, key=lambda q: (q[2], q[0])):
        if joined and joined[-1][2] == sd and a - joined[-1][1] < 40 and not any(p < a and q > joined[-1][1] for p, q in KEEP): joined[-1] = (joined[-1][0], b, sd)
        else: joined.append((a, b, sd))
    return sorted(joined)


def pieces():
    """of every long run only a part is blasted rock; before and after it the hillside comes down to the road as the ice left it"""
    R = random.Random(9); out = []
    for a, b, sd in runs():
        while b - a > 0:
            n = min(b - a, R.randint(110, 230)); n = b - a if b - a - n < 90 else n
            if n > 60: out.append((a, a + n, sd))
            a += n + R.randint(150, 330)
    return out


WEEP = [(4470, 4640, 'left')]      # meltwater comes over the wall: wet and dark, no white strips


def apply(S, api):
    P = S['place']; R = random.Random(77); P[:] = [q for q in P if q['asset'] not in ('no_tind', 'no_varde')]
    S['rockCuts'] = [dict(fromM=a, toM=b, side=sd, color='#3a4043' if a < 9000 else '#43484a', color2='#5b6163' if a < 9000 else '#666b6d', deepM=(1.5, 1.1, 1.9)[i % 3], bedM=(1.0, 2.6, 1.7)[i % 3], jointM=(5.5, 9, 7)[i % 3], footM=(7.2, 7.8, 7.4)[i % 3], backM=(9, 13, 11)[i % 3], maxM=(5.0, 9.5, 7.0)[i % 3], minM=1.6, wet=.95 if a == 4470 else .45 if a < 11000 else .25, seed=i, phone=.6, **({'plain': True} if not i else {})) for i, (a, b, sd) in enumerate(sorted([q for q in pieces() if not any(q[0] < y + 40 and q[1] > x - 40 for x, y, _ in WEEP + [(7350, 7560, 'left')])] + WEEP))]
    S['groundMesh']['easeM'] = [7, 18]
    for m in range(11350, 17000, 64):      # what the ice left behind
        for _ in range(2):
            sd = R.choice((-1, 1)); lat = R.uniform(12, 44); q = m + R.uniform(-28, 28)
            if 15450 < q < 15900 or (sd < 0 and 12240 < q < 14990 and 9 < lat < 25): continue
            if abs(way.beside(q, sd * (lat + 4)) - way.beside(q, sd * (lat - 4))) > 6: continue
            P.append({'asset': f'db_blokk{R.choice("abc")}_wornrock', 'atM': round(q, 1), 'side': 'right' if sd > 0 else 'left', 'lateralM': round(lat, 1), 'rot': R.randrange(360), 'scale': round(R.choice((.4, .55, .7, 1.0, 1.5)), 2), 'y': round(-.45 - .1 * R.random(), 2), 'clearM': 0, 'keep': True})
