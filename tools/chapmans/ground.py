#!/usr/bin/env python3
"""[chapmans treatment, 24 Dec 2026] The land shaped by hand (the owner: a third taller, and Table Mountain behind the finish). Chapman's Peak rises to 790 m in level sandstone bands, its slope beside the road as it was; past the finish, where the real
harbour lies, a Table Mountain of its own stands square across the end of the street, Devil's Peak left of it, a lion's head right.
Run once, on the built grid and the far land (it refuses a second time):      python3 tools/chapmans/ground.py"""
import base64, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from sea_slope import Way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/chapmans/ground.py'
R = 6378137 * math.pi / 180
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
PEAK = (-34.088575, 18.359747); FINISH = (-33.905642, 18.401935); AHEAD = 76.6      # (the road's own bearing under the arch)
W = Way('chapmans')


def local(la, lo, o): return (lo - o[1]) * R * math.cos(math.radians(o[0])), (la - o[0]) * R      # east, north


def bands(h, lo, step, k):
    """level beds: each step a cliff and a ledge, from `lo` up"""
    q = np.maximum(h - lo, 0) / step; n = np.floor(q); t = q - n; f = np.where(t < .52, t * .42, .2184 + (t - .52) * 1.6283); return np.where(h > lo, h + (lo + (n + f) * step - h) * k, h)


def peak(h, la, lo):
    """Chapman's Peak a third higher over 150 m, in beds        pure"""
    e, n = local(la, lo, PEAK); r = np.hypot(e, n); w = 1 - S(700, 1700, r)
    if not (w > 0).any(): return h
    off = W.near(la, lo)[0].reshape(np.shape(h)); w = w * S(45, 190, off); up = h + np.maximum(h - 150, 0) * .36 * w; return up + (bands(up, 250, 62, .8) - up) * w


def harbour(h, la, lo):
    """Hout Bay's water brought up to 40 m from the road, where the ride looks back over it at the peak        pure"""
    from chapmans import lap
    A = lap().spot(10615); e, n = local(la, lo, A); pe, pn = local(*PEAK, A); u = math.hypot(pe, pn); f = (e * pe + n * pn) / u; s = (e * pn - n * pe) / u; d = np.hypot(e, n)
    if not ((d < 900) & (f > 0)).any(): return h
    off = W.near(la, lo)[0].reshape(np.shape(h)); edge = 38 + 9 * np.sin(s / 31 + 1) + 6 * np.sin(f / 23); k = S(0, 26, off - edge) * S(0, 40, .72 * f + 16 - np.abs(s - 14 * np.sin(f / 70))) * S(900, 760, d); return np.where(h < 22, np.minimum(h, h + (-3.4 - .012 * np.maximum(d - 60, 0) - h) * k), h)


def table(h, la, lo):
    e, n = local(la, lo, FINISH); a = math.radians(AHEAD); v = e * math.sin(a) + n * math.cos(a); u = e * math.cos(a) - n * math.sin(a)      # v ahead, u to the right
    if not ((v > 2300) & (v < 8200) & (np.abs(u) < 5200)).any(): return h
    rough = 70 * np.sin(u / 128) + 46 * np.sin(u / 57 + 1.1) + 28 * np.sin(u / 26 + 2); gorge = 460 * np.exp(-((u - 210) / 62) ** 2) + 200 * np.exp(-((u + 720) / 50) ** 2) + 150 * np.exp(-((u - 980) / 44) ** 2)
    d = np.minimum(np.minimum(v - (4750 + rough + gorge), 6700 - v), 1540 - np.abs(u + 20) + .5 * rough)      # metres in from the rim
    top = 902 + 8 * np.sin(u / 340 + .6) + 5 * np.sin(u / 90); o = np.maximum(-d, 0)
    cliff = np.interp(o, [0, 26, 60, 84, 128, 230], [0, 150, 172, 330, 352, 430]); foot = 472 * np.clip(1 - (o - 230) / 2050, 0, 1) ** 1.75
    m = np.where(d >= 0, top, np.where(o < 230, top - cliff * (top - 472) / 430, foot))
    def cone(cu, cv, H, k, p, lean=0): r = np.hypot(u - cu, v - cv) * (1 + .10 * np.sin(np.arctan2(v - cv, u - cu) * 5 + 1)) + lean * (u - cu); return bands(H * np.exp(-(np.maximum(r, 0) / k) ** p), H * .55, 60, .6)
    m = np.maximum(m, cone(-2560, 5050, 868, 760, 1.15)); m = np.maximum(m, cone(2650, 4300, 610, 470, 1.25)); m = np.maximum(m, cone(2650, 4300, 330, 1150, 1.6)); m = np.maximum(m, cone(-1700, 5200, 640, 620, 1.7))
    m = m * S(2350, 3100, v); return np.where(m > 14, np.maximum(h, m), h)


def town(h, la, lo):
    """Beach Road's landward side: no raw bank beside the pavement, the hill begins behind the first houses        pure"""
    r, m, side, road = (q.reshape(np.shape(h)) for q in W.near(la, lo)); k = S(27930, 27990, m) * S(29900, 29860, m) * (side == 1) * (r > 8) * S(66, 40, r); cap = road + .4 + np.maximum(r - 22, 0) * .14; return np.where(h > cap, h + (cap - h) * k, h)


EASE = ((1150, 1690), (6230, 6860), (7440, 7980), (8540, 9560), (14780, 16240), (16290, 17300), (19140, 20700), (21400, 21600), (25360, 26840))


def ease(h, la, lo):
    """The inner bank outside the cliff no steeper than a grassy slope: from 40 degrees on the engine shades the ground in flat facets, like crumpled paper        pure"""
    r, m, side, road = (q.reshape(np.shape(h)) for q in W.near(la, lo)); k = sum(S(a - 40, a + 30, m) * S(b + 40, b - 30, m) for a, b in EASE); k = np.minimum(k, 1) * (side == 1) * (r > 6) * S(120, 62, r); cap = road + np.maximum(r - 7.5, 0) * .74 + .3
    return np.where(h > cap, h + (cap - h) * k, h)


def dry(H):
    """The ponds round the finish filled in: at dusk they shone like lamps beside the arch."""
    L = H['lakes']; out = [q for q in L['list'] if math.hypot((q['lat'] - FINISH[0]) * 111320, (q['lon'] - FINISH[1]) * 92400) < 9000]; ids = {q['id'] for q in out}; L['rle'] = [0 if i % 2 == 0 and v in ids else v for i, v in enumerate(L['rle'])]; L['list'] = [q for q in L['list'] if q['id'] not in ids]; return out


def filled(h, la, lo, ponds):
    for q in ponds: d = np.hypot((la - q['lat']) * 111320, (lo - q['lon']) * 92400); h = np.where((d < 60 + 75 * math.sqrt(q['areaHa'])) & (h < q['level'] + .6) & (h > -8) & (q['areaHa'] < 6), q['level'] + .6, h)
    return h


shape = lambda h, la, lo: ease(town(table(harbour(peak(np.array(h, float), *(np.broadcast_to(q, np.shape(h)) for q in (la, lo))), *(np.broadcast_to(q, np.shape(h)) for q in (la, lo))), *(np.broadcast_to(q, np.shape(h)) for q in (la, lo))), *(np.broadcast_to(q, np.shape(h)) for q in (la, lo))), *(np.broadcast_to(q, np.shape(h)) for q in (la, lo)))

if __name__ == '__main__':
    p = os.path.join(ROOT, 'routes/scenes/chapmans-far.json'); F = json.load(open(p)); G = Grid(os.path.join(ROOT, 'routes/scenes/chapmans-terrain.grid.bin.gz'))
    assert NOTE not in F.get('edits', []) and NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid and the far land first'
    n, c = F['n'], F['cellM']; H = np.frombuffer(base64.b64decode(F['h']), '<i2').reshape(n, n).astype(float) + F['base']; J, I = np.mgrid[0:n, 0:n]
    H = shape(H, F['center'][0] + ((n - 1) / 2 - J) * c / 110540, F['center'][1] + (I - (n - 1) / 2) * c / (111320 * math.cos(math.radians(F['center'][0])))); F['h'] = base64.b64encode(np.clip(np.round(H - F['base']), 0, 32767).astype('<i2').tobytes()).decode(); F['edits'] = [NOTE]
    json.dump(F, open(p, 'w'), separators=(',', ':')); G.each(shape); P = dry(G.H); G.each(lambda h, la, lo: filled(h, la, lo, P)); print([q['id'] for q in P]); G.save(NOTE); print('highest', G.coarse.max().round(), G.fine.max().round())
