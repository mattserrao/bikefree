"""Drystone walls for scene "roadKit", laid 4 m at a time on the road's own line so that they close in bends, or over the fell from point to point. The kit is models/britain/fellroad.json (kit.py).
  from britain import walls
  walls.kit(S)                                                    the kit joined to the scene, its long things leaning with the ground
  walls.beside(items, way, a, b, 'left', 4.6, kinds=…, gates=[m, …], gaps=[(m0, m1), …], ruin=True)      along the road from metre a to b
  walls.over(items, way, [(x, z), …], kinds=…)                   over open land (way.py's plan: metres east and south)
way: a route's way module with plan(m, right), latlon(x, z), near(x, z) (tools/hardknott/way.py is the pattern)."""
import math, random
import numpy as np
KIT = 'models/britain/fellroad.json'; L = 4.0
LIE = {**{k: 4 for k in ('br_walla', 'br_wallb', 'br_mosswalla', 'br_mosswallb', 'br_limewalla', 'br_limewallb', 'br_gritwalla', 'br_gritwallb', 'br_wallend', 'br_kerbwall', 'br_gate', 'br_retain')}, 'br_hurdle': 2.4}
DRY, MOSSY, LIME, GRIT, KERB = ('br_walla', 'br_wallb'), ('br_mosswalla', 'br_mosswallb'), ('br_limewalla', 'br_limewallb'), ('br_gritwalla', 'br_gritwallb'), ('br_kerbwall',)


def kit(S):
    K = S.setdefault('roadKit', {'kit': KIT, 'lie': {}, 'items': []}); K['lie'].update(LIE); return K['items']


def yaw(tx, tz): return round(math.degrees(math.atan2(-tz, tx)), 1)      # three's y: a model's x axis along (tx, tz)


def _held(way, c, t, asset, y, top):      # at the road's own height beside it, leaning as the road climbs
    u = t / np.hypot(*t) * (L / 2); lo, hi = (float(way.near(*(c + s * u))[3]) for s in (-1, 1)); return {'y': round((lo + hi) / 2 + top, 2), 'leanDeg': round(math.degrees(math.atan2(hi - lo, L)), 1)}


def lay(items, way, P, kinds, seed=1, gates=(), ruin=False, turn=1, up=0., clear=0., top=None):
    """a line of plan points → lengths of wall end to end; gates: distances along it; turn −1: the other face forward; top: its foot so far over (under: minus) the road beside it, not on the ground"""
    P = np.array(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; R = random.Random(seed); n = max(1, round(d[-1] / L)); s = np.linspace(0, d[-1], n + 1); Q = np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])]; shut = {int(g / d[-1] * n) for g in gates}
    for i, (a, b) in enumerate(zip(Q, Q[1:])):
        t = (b - a) * turn; c = (a + b) / 2
        if clear and way.near(*c)[0] < clear: continue
        asset = 'br_gate' if i in shut else 'br_wallend' if ruin and i in (0, n - 1) else kinds[R.random() < .5 if len(kinds) > 1 else 0]
        y = yaw(*t) if not (asset == 'br_wallend' and (i == 0) != (turn < 0)) else yaw(*-t); la, lo = way.latlon(*c); items.append({'asset': asset, 'll': [round(la, 7), round(lo, 7)], 'yaw': y, 'foot': False, **({'scale': round(float(np.hypot(*(b - a))) / L, 3)} if abs(np.hypot(*(b - a)) / L - 1) > .02 else {}), **({'up': up} if up else {}), **(_held(way, c, t, asset, y, top) if top is not None else {})})


def beside(items, way, a, b, side, lat, kinds=DRY, gates=(), gaps=(), ruin=True, seed=None, lats=None, top=None):
    """lats: (from, to) when the wall draws nearer or further along the way"""
    sd = -1 if side == 'left' else 1; cuts = sorted([(max(a, p), min(b, q)) for p, q in gaps if q > a and p < b]); runs, m = [], a
    for p, q in cuts:
        if p - m > 6: runs.append((m, p))
        m = max(m, q)
    if b - m > 6: runs.append((m, b))
    for p, q in runs:
        M = np.arange(p, q + .1, 2.); w = (lambda m: lat if lats is None else lats[0] + (lats[1] - lats[0]) * (m - a) / (b - a)); P = np.array([way.plan(m, sd * w(m)) for m in M]); keep = [0]
        for i in range(1, len(P)):      # (on the inside of a tight bend the offset line folds back: leave those points out)
            if np.hypot(*(P[i] - P[keep[-1]])) > 1.1 and np.dot(P[i] - P[keep[-1]], [way.FX[way.idx(M[i])], way.FZ[way.idx(M[i])]]) > 0: keep.append(i)
        if len(keep) < 3: continue
        G = P[keep]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(G, axis=0).T))]; g = [float(np.interp(k, M[keep], d)) for k in gates if p + 8 < k < q - 8]; lay(items, way, G, kinds, seed or int(p) + (sd > 0), g, ruin, turn=1 if sd < 0 else -1, top=top)


def over(items, way, P, kinds=DRY, gates=(), seed=3, ruin=False, clear=5.):
    Q = [P[0]]
    for p, q in zip(P, P[1:]): n = max(1, int(math.hypot(q[0] - p[0], q[1] - p[1]) / 6)); Q += [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(1, n + 1)]
    lay(items, way, Q, kinds, seed, gates, ruin, clear=clear)
