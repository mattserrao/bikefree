"""The old way up: a stair of stone that goes straight through the bends, as walkers have always climbed it, with a pair of posts and somebody out of breath at every crossing.
Its heights are the ground's as the game draws it (stair.json, exported by tools/machupicchu/stair.sh after the land has changed)."""
import json, math, os
import numpy as np
from . import land, way
from .town import item
BEARING, HEAD = 30., (540., -100.); _a = math.radians(BEARING); FE, FN = math.sin(_a), math.cos(_a); FILE = os.path.join(way.ROOT, 'tools/machupicchu/stair.json')
E, N = way.X - land.CX, land.CZ - way.Z; _s, _u = (E - HEAD[0]) * FE + (N - HEAD[1]) * FN, (E - HEAD[0]) * FN - (N - HEAD[1]) * FE
CROSS = sorted((round(float(_s[i]), 1), round(float(way.Y[i]), 2), int(way.M[i])) for i in range(3100, 8420) if _u[i - 1] * _u[i] <= 0)      # from the top down
place = lambda s, u=0.: (HEAD[0] + FE * s + FN * u, HEAD[1] + FN * s - FE * u)


def model(k, far):
    """flights between two crossings: k counts groups of three"""
    from pittsburgh_kit import M; m = M(200 + k); d = json.load(open(FILE)); S, Hh = np.array(d['s']), np.array(d['h']); g = np.random.default_rng(k); C = ('#8b8578', '#969082', '#7f796d', '#8f897b'); ang = -math.atan2(-FN, FE) - math.pi / 2; o = origin(k)
    for a, b in list(zip(CROSS, CROSS[1:]))[k * 3:k * 3 + 3]:
        s0, s1 = a[0] + 5.4, b[0] - 5.4; q = np.linspace(s0, s1, 60); h = np.minimum.accumulate(np.interp(q, S, Hh)); drop = h[0] - h[-1]; n = max(4, int(drop / (.24, .5, 1.6)[far]))
        for i in range(n):
            t0, t1 = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; y = float(np.interp(t0, q, h)) + .16; e, nn = place((t0 + t1) / 2); m.box(e - o[0], y - 1.7 - o[2], -(nn - o[1]), 2.3 + .25 * g.random(), 1.7, (t1 - t0) * 1.08, C[int(g.integers(4))], -_a)
            if far < 2 and i % (3 if far == 0 else 4) == 0:
                for e_ in (-1, 1): x, z = place((t0 + t1) / 2, e_ * 1.45); m.box(x - o[0], y - 1.3 - o[2], -(z - o[1]), .5, 1.3 + .22 + .15 * g.random(), .55, C[int(g.integers(4))], g.random() * .6)
    return m


GROUPS = (len(CROSS) - 1 + 2) // 3
def origin(k): a = CROSS[min(len(CROSS) - 1, k * 3 + 1)]; e, n = place(a[0]); return e, n, a[1]


def apply(S, api):
    if not os.path.exists(FILE): return
    it = item(S)
    for k in range(GROUPS): e, n, y = origin(k); la, lo = land.latlon(e, n); S['place'].append({'asset': f'mp_escalera{k}_cutstack', 'lat': la, 'lon': lo, 'rot': 0, 'pinned': True, 'overRoad': True, 'keep': True, 'yAbs': y, 'clearM': 0})
    S['placeReachM'] = {**S.get('placeReachM', {}), **{f'mp_escalera{k}_cutstack': 700 for k in range(GROUPS)}}; S['ledgeRock']['gaps'] += [[m - 4, m + 4] for _, _, m in CROSS]
    pts = [place(s) for a, b in zip(CROSS, CROSS[1:]) for s in np.arange(a[0] + 4, b[0] - 3, 7)]; S['viewLanes'] = S.get('viewLanes', []) + [{'lat': land.latlon(*p)[0], 'lon': land.latlon(*p)[1], 'widthM': 6} for p in pts]
    S['roadsidePeople'] = S.get('roadsidePeople', []); hike = {'shorts': .3, 'packs': .9, 'caps': .6, 'kids': 0}
    for i, (s, y, m) in enumerate(CROSS):
        for sd in ('left', 'right'): it('hito', m - 1.9, sd, 5.3, face='road')
        if i % 2 == 0: S['roadsidePeople'].append({'atM': m + 6, 'side': 'left' if i % 4 else 'right', 'lat': [4.7, 5.9], 'alongM': 3, 'count': 3, 'pose': 'mixed', 'face': 'road', 'kids': 0, 'look': hike}); it('mochilas', m + 9.5, 'left' if i % 4 else 'right', 5.6, face='road')
