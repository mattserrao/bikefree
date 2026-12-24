#!/usr/bin/env python3
"""Shapes the land once, after tools/build_terrain_grid.py glockner and tools/far_terrain_route.py glockner: the Grossglockner itself, raised and brought a little nearer so that it stands over the ridge that hides it;
that ridge let down where the eye goes over it; level ground at Ferleiten and at the bends.
  python3 tools/glockner/ground.py      (refuses to do it twice: git checkout the grid, the far file and the places first)"""
import base64, json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import way
import importlib.util as _u
_q = _u.spec_from_file_location('gk', os.path.join(HERE, '__init__.py')); _m = _u.module_from_spec(_q); _q.loader.exec_module(_m); FARMS = _m.FARMS
from citylib.grid_edit import Grid
ROOT = way.ROOT; NOTE = 'tools/glockner/ground.py'; K = way.K
PEAK = (47.0812, 12.7105, 5760)      # really 47.0742 N 12.6939 E, 3,798 m: a kilometre and a half nearer, and as high as it has to be to be seen
KX = K * math.cos(math.radians(PEAK[0])); EYE = way.at(19540)

ease = lambda u: (lambda k: k * k * (3 - 2 * k))(np.clip(u, 0, 1))
# level ground beside the road: (from, to, right edge from, to, m over the road, how wide its slope back to the land)
PADS = [(7000, 7152, -24, 26, -.10, 22)] + [(m - w, m + w, *((3, d) if o == 'right' else (-d, -3)), -.06, 13) for m, o, w, d in ((9405, 'right', 18, 21), (9802, 'left', 16, 14), (10162, 'right', 20, 27), (10685, 'left', 12, 11), (13318, 'right', 14, 16), (13565, 'left', 15, 13), (14905, 'right', 14, 18), (15085, 'left', 13, 12), (16410, 'left', 20, 19), (16852, 'right', 20, 20), (17292, 'left', 17, 15), (19015, 'right', 12, 8), (19168, 'left', 27, 21), (19540, 'left', 20, 14))]      # Ferleiten, and the stage behind each bend
PADS += [(21015, 21070, -9, 13, -.10, 46), (3606, 3648, -25, -6, .1, 9)]      # the summit's level top beyond the line; the sawmill's yard
PADS += [(m - 9, m + 9, *((l - 8, l + 8) if sd == 'right' else (-l - 8, -l + 8)), float(np.clip(way.beside(m, l if sd == 'right' else -l), -2.2, 2.4)), 9) for _, m, sd, l in FARMS]


def noise(x, y, w, seed):
    r = np.random.default_rng(seed); o = 0
    for k in range(5): a = r.uniform(0, 6.28); o = o + np.sin((x * math.cos(a) + y * math.sin(a)) * 6.283 / (w / (1 + .7 * k)) + r.uniform(0, 6.28)) / (1 + .6 * k)
    return o / 2.4


def mountain(h, lat, lon):
    x, y = (lon - PEAK[1]) * KX, (lat - PEAK[0]) * K; r = np.hypot(x, y); a = np.arctan2(x, y); out = h.copy()
    # three sharp ridges: to the north-west (the Glocknerkamp), the south-east (over the little Glockner), the south-west; faces between them that hang in
    d = 9
    for q in (math.radians(318), math.radians(128), math.radians(232)): t = np.abs((a - q + math.pi) % (2 * math.pi) - math.pi); d = np.minimum(d, t)
    face = np.sin(np.clip(d / 1.05, 0, 1) * math.pi / 2); q = np.minimum(r, 480); H = PEAK[2] - (1.12 + .62 * face) * q - (.60 + .40 * face) * (r - q) + 30 * noise(x, y, 900, 3) * np.clip(r / 500, 0, 1) + np.clip((r - 60) / 700, 0, 1) * (44 * np.sin(a * 7 + 1.9 * np.sin(a * 3 + 1) + r / 900) * (.6 + .4 * np.sin(a * 2 + .7)) + 24 * np.sin(a * 17 + 2.6 * np.sin(a * 5) - r / 420) + 14 * noise(x, y, 420, 7))      # a steep tip on broad white shoulders, gullies and ribs that run down from it
    lx, ly = x - 175 * math.sin(math.radians(128)), y - 175 * math.cos(math.radians(128)); r2 = np.hypot(lx, ly); H = np.maximum(H, PEAK[2] - 165 - 1.45 * r2)      # the little Glockner, a notch between the two
    k = 60.; m = H - h; up = np.where(m > k, m, np.where(m > -k, (m + k) ** 2 / (4 * k), 0)); return out + up


def saddle(h, lat, lon):      # the ridge between: no higher than 9.1° from bend 14 in the 13° round the peak's bearing
    la, lo = EYE; x, y = (lon - lo) * KX, (lat - la) * K; r = np.hypot(x, y); b = np.degrees(np.arctan2(x, y)) % 360; c = math.degrees(math.atan2((PEAK[1] - lo) * KX, (PEAK[0] - la) * K)) % 360; w = ease(1.6 - np.abs((b - c + 180) % 360 - 180) / 8.5) * ease((r - 3300) / 700) * ease((math.hypot((PEAK[1] - lo) * KX, (PEAK[0] - la) * K) - 1500 - r) / 500)
    top = way.h(19540) + r * math.tan(math.radians(9.1)); over = np.maximum(h - top, 0); return h - over * w * .92


def pads(h, lat, lon):
    out = h
    for a, b, r0, r1, up, slope in PADS:
        la, lo = way.at((a + b) / 2); near = np.hypot((lat - la) * K, (lon - lo) * way.KX) < (b - a) / 2 + max(-r0, r1) + slope + 20
        if not near.any(): continue
        out = out.copy(); S = np.arange(a - 40, b + 41, 2.); P = np.array([way.at(s) for s in S]); X = np.c_[(P[:, 1] - lo) * way.KX, (P[:, 0] - la) * K]; Hs = np.array([way.h(s) for s in S]); from_ = np.c_[(lon[near] - lo) * way.KX, (lat[near] - la) * K]
        i = np.argmin(((from_[:, None] - X[None]) ** 2).sum(-1), 1); d = X[np.minimum(i + 1, len(X) - 1)] - X[np.maximum(i - 1, 0)]; d /= np.linalg.norm(d, axis=1)[:, None]; v = from_ - X[i]; right = v[:, 0] * d[:, 1] - v[:, 1] * d[:, 0]
        off = np.hypot(np.maximum(np.maximum(r0 - right, right - r1), 0), np.maximum(np.maximum(a - S[i], S[i] - b), 0)); k = 1 - ease(off / slope); out[near] = out[near] * (1 - k) + (Hs[i] + up) * k
    return out


def shape(h, lat, lon): return pads(mountain(saddle(h, lat, lon), lat, lon), lat, lon)


def meadows():      # what the land cover calls built, up the valley from Fusch, is grass with houses on it: the engine lays plots there with a trodden line round each
    from far_cover import read, write
    p = os.path.join(ROOT, 'routes/scenes/glockner-places.bin.gz'); magic, H, body = read(p); L = H['landcover']
    if NOTE in H.get('provenance', {}).get('edits', []): return
    a = np.frombuffer(body, np.uint8, L['nx'] * L['ny']).reshape(L['ny'], L['nx']).copy(); J, I = np.nonzero(a == 10); lat, lon = L['north'] - (J + .5) * L['cellM'] / L['mlat'], L['west'] + (I + .5) * L['cellM'] / L['mlon']; la, lo = way.at(860); k = lat < la; a[J[k], I[k]] = 4; write(p, magic, H, a.tobytes(), NOTE); print(int(k.sum()), 'of', len(k), 'built cells to grass')


if __name__ == '__main__':
    meadows()
    p = os.path.join(ROOT, 'routes/scenes/glockner-far.json'); F = json.load(open(p)); G = Grid(os.path.join(ROOT, 'routes/scenes/glockner-terrain.grid.bin.gz')); done = G.H.get('provenance', {}).get('edits', []); assert NOTE not in F.get('edits', []) and NOTE not in done, 'already shaped: git checkout both files first'
    n, c = F['n'], F['cellM']; a = np.frombuffer(base64.b64decode(F['h']), '<i2').reshape(n, n).astype(float) + F['base']; J, I = np.mgrid[0:n, 0:n]; la0, lo0 = F['center']; lat = la0 - (J - n // 2) * c / K; lon = lo0 + (I - n // 2) * c / (K * math.cos(math.radians(la0)))
    b = mountain(saddle(a, lat, lon), lat, lon); F['h'] = base64.b64encode(np.round(b - F['base']).astype('<i2').tobytes()).decode(); F['crag'] = 1; F['sunK'] = .42; F['snow'] = [2050., 2500.]; F['edits'] = [*F.get('edits', []), NOTE]; json.dump(F, open(p, 'w'), separators=(',', ':')); print('far land', a.max(), '→', b.max())
    G.each(shape); G.save(NOTE)
