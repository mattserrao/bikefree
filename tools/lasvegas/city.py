"""Where everything stands, and the city's neon set down with it. [lasvegas, 28 Dec 2026]"""
import json, math, os, random
import numpy as np
from . import forms, plan, rd
from .rd import END, at, find, height, off, right, way
_J = lambda n: json.load(open(os.path.join(plan.ROOT, 'tools/lasvegas', n)))
ITEMS, STROKES, POOLS = [], [], []; R = random.Random(1955); LOW = float(rd.Y.min()); COL = []
colour = lambda c: COL.index(c) if c in COL else (COL.append(c), len(COL) - 1)[1]
NEON = _J('neon.json'); PIECE = _J('pieces.json')


def put(asset, p, f=(0, 1), y=None, on=0, scale=1, **o):
    """asset at the map place p, its front looking along f (east, north), its foot y over the sea; on: the ride's metre (over all laps) from which its neon is lit"""
    m = find(*p); y = height(m) + .10 if y is None else y; yaw = math.atan2(-f[0], f[1]); X, Z = rd.xz(*p); c, n = math.cos(yaw), math.sin(yaw)
    ITEMS.append({'asset': asset, 'atM': round(m, 1), 'side': 'right', 'lat': 30, 'r': .3, 'xz': [round(X, 2), round(Z, 2)], 'yaw': round(math.degrees(yaw), 1), 'y': round(y, 2), 'foot': False, **({'scale': round(scale, 3)} if scale != 1 else {}), **o}); ph = R.random()
    for kind, col, prog, p0, pm, w, gap, pw, P in NEON.get(asset, ()): STROKES.append((kind, colour(col), prog, p0 + (ph if prog == 4 else 0), pm, on, w * scale, gap, pw, [(X + scale * (x * c + z * n), y + scale * h, Z + scale * (-x * n + z * c)) for x, h, z in P]))
def beside(asset, m, d, face='road', **o):
    u = way(m); r = right(m); f = {'road': -r * np.sign(d or 1), 'away': r * np.sign(d or 1), 'along': u, 'back': -u}[face]; put(asset, off(m, d), f, o.pop('y', height(m) + .16), **o)
def pool(p, r, col, k): la, lo = plan.ll(*p); POOLS.append({'lat': round(float(la), 7), 'lon': round(float(lo), 7), 'r': r, 'color': col, 'p': k})      # (by its place on the map: x and z are not read)


def lay():
    if ITEMS: return
    for n, p in PIECE['at'].items(): put(n, p, (0, 1), 0)
    for kind, col, prog, p0, pm, w, gap, pw, P, m in PIECE['neon']: STROKES.append((kind, colour(col), prog, p0, pm, 0, w, gap, pw, [(*(q := rd.xz(x, y))[:1], h, q[1]) for x, y, h in P]))
    beside('lv_jukebox', 3420, 34, y=height(3420) + .1); beside('lv_glasshouse', 3580, -31, y=height(3580) + .1); beside('sg_jukebox', 3352, 12.4, 'back', y=height(3352) + .1); beside('sg_glasshouse', 3512, -12.4, 'back', y=height(3512) + .1)
    for m, sd, c, c2 in ((3420, 1, '#ff6aa8', '#ffb060'), (3580, -1, '#a8ff9a', '#ff9ac8')):
        for e in (-44, -22, 0, 22, 44): pool(off(m + e, sd * 24), 19, c if e in (-44, 0, 44) else c2, 1.0)
    from .ways import chapter
    for m in np.arange(3216, 3714, 22): pool(off(m, 5 if int(m / 22) % 2 else -5), 15, chapter(m)[4], .34)
    for i, m in enumerate(np.arange(3228, 3710, 31)):
        for sd in (-1, 1): beside('st_lamp', m + (8 if sd > 0 else 0), sd * 8.9, 'along')
    for sd in (-1, 1):
        m = 3222
        while m < 3706:
            if (sd > 0 and 3330 < m < 3356 or 3395 < m < 3445 and sd > 0) or sd < 0 and (3490 < m < 3516 or 3555 < m < 3606): beside('gd_cactus', m, sd * 10.6, y=height(m) + .1); m += 9; continue      # (nothing tall before a sign or a front)
            k = R.choice(['tr_fan', 'tr_fan', 'tr_date', 'gd_cactus', 'tr_date']); beside(k, m, sd * R.uniform(10.2, 11.6), y=height(m) + .1, scale=R.uniform(.86, 1.14)); m += R.choice([6, 9, 13, 19])


def lights():
    """the city's neon -> models/lasvegas/lights.json (js/world/toolbox/city/show-lights.js)"""
    P = np.array([p for s in STROKES for p in s[9]]); o = [round(float(v)) for v in (P.min(0) + P.max(0)) / 2]; S = 50
    out = [[k, c, g, round(a % 1, 3), round(b, 4), on, round(w, 3), gap, pw, [int(round((v - o[i % 3]) * S)) for q in pts for i, v in enumerate(q)]] for k, c, g, a, b, on, w, gap, pw, pts in STROKES]
    f = os.path.join(plan.ROOT, 'models/lasvegas/lights.json'); json.dump({'format': 'bikefree-show-lights-1', 'note': "Las Vegas's neon: tools/lasvegas/city.py", 'o': o, 's': S, 'colors': COL, 'strokes': out}, open(f, 'w'), separators=(',', ':'))
    import gzip; print('  neon strokes', len(out), 'zipped KB', len(gzip.compress(open(f, 'rb').read(), mtime=0)) // 1024)


def apply(S, api):
    lay(); lights(); S['street'] = {'name': 'City houses', 'shadow': {}, 'kit': 'models/lasvegas/city.json', 'kits': ['models/lasvegas/ways.json'], 'fade': .35, 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'every': [], 'fences': [], 'cars': [], 'movers': [], 'items': ITEMS}
    S['showLights'] = {'file': 'models/lasvegas/lights.json', 'leadM': 140, 'moveM': [8200, 13200], 'off': .07, 'power': 1}
    S['cityBlocks'].update(dayGlass=True, lightSpots=POOLS); print('  things', len(ITEMS))
