#!/usr/bin/env python3
"""Out West — the landforms the rides are named for, made to read from the road (11 Dec 2026, the map review: US 89's
"canyon" climb reads as open rolling sand hills with no walls; Butte Valley's horizon is a flat pale band with no
Vermilion Cliffs; the Coral Pink dunes are flat sand). Writes the 'ow_landforms' landmark into
routes/cities/outwest-heroes.json (replacing any earlier one); built by js/world/toolbox/landmarks/outwest-landforms.js.

  cliffs   cliff bands (RockBuilder.cliffBand: talus, a sheer banded wall, the rim, a mesa top running back): Kanab Creek
           canyon's walls both sides of US 89 north of town, the Vermilion Cliffs along the north side of US 89 east —
           each set where the ground starts to rise off the road (the foot of the DEM's rounded slope), clear of every way
           and the heroes, the rim level along the band
  dunes    the Coral Pink Sand Dunes: barchanoid dune ridges across the wind (their slip faces to the north-east) in the
           map's sandAreas, clear of the tracks
  spouts   sand blowing off the dunes' crests nearest the tracks; devils: dust devils over the open flats

    python3 tools/outwest/landforms.py      (a build step after tools/outwest/country.py: tools/city/outwest.json)
"""
import json, math, os, sys
import numpy as np
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
from ground import Ground

MAP = 'outwest'
STEP = 24.


def h(n):
    x = math.sin(n * 127.1 + 311.7) * 43758.5453
    return x - math.floor(x)


def main():
    G = json.load(open(os.path.join(ROOT, f'routes/cities/{MAP}.json')))
    cfg = json.load(open(os.path.join(ROOT, f'tools/city/{MAP}.json')))
    Hp = os.path.join(ROOT, G['heroes']); H = json.load(open(Hp))
    g = Ground()
    lat0, lon0 = G['origin']['lat'], G['origin']['lon']
    kx, ky = 111320 * math.cos(math.radians(lat0)), 110540
    xy = lambda la, lo: ((lo - lon0) * kx, (la - lat0) * ky)
    ll = lambda x, y: [round(lat0 + y / ky, 7), round(lon0 + x / kx, 7)]
    gnd = lambda x, y: float(g.at(lat0 + y / ky, lon0 + x / kx))
    kl, ke = G['unit']['latlon'], G['unit']['ele']
    E = {}
    allpts = []
    for e in G['edges']:
        la, lo = np.cumsum(e['lat']) * kl, np.cumsum(e['lon']) * kl
        x, y = xy(la, lo); E[e['id']] = (e, x, y, np.cumsum(e['ele']) * ke)
        # (the way densified to ~5 m: the clearance checks)
        for i in range(len(x) - 1):
            n = max(1, int(math.hypot(x[i + 1] - x[i], y[i + 1] - y[i]) / 5))
            for k in range(n): allpts.append((x[i] + (x[i + 1] - x[i]) * k / n, y[i] + (y[i + 1] - y[i]) * k / n))
    roads = cKDTree(np.array(allpts))
    hero_pts = []
    for l in H['landmarks']:
        if l['model'] in ('ow_country', 'ow_landforms', 'ow_adobe'): continue
        if l['model'] == 'ow_buttes':   # (each butte, by its own size: the valley between them stays open)
            for b in l.get('buttes', []): hero_pts.append((*xy(*b['center']), b['R'] * 2.6 + 150))
            continue
        if l['model'] == 'ow_arches':
            for b in l.get('arches', []): hero_pts.append((*xy(*b['center']), 260))
            continue
        c = l.get('center')
        if c: hero_pts.append((*xy(c[0], c[1]), {'ow_hoodoos': 700, 'ow_tunnel': 500, 'ow_frontier': 300}.get(l['model'], 300)))
    town = xy(*H['villages'][0]['center'])
    # (the range country's pieces: no dune over a windmill or a wreck)
    ci = [it['p'][0] for l in H['landmarks'] if l['model'] == 'ow_country' for it in l['items']]
    pieces = cKDTree(np.array([xy(a_, o_) for a_, o_ in ci])) if ci else None

    def chain(names, box):
        """The edges named, inside box (lat0, lat1, lon0, lon1), joined end to end into one polyline (x, y)."""
        segs = [(e, x, y) for e, x, y, _ in E.values() if e['name'] in names and
                box[0] <= min(np.r_[y]) / ky + lat0 and max(np.r_[y]) / ky + lat0 <= box[1] and box[2] <= min(x) / kx + lon0 and max(x) / kx + lon0 <= box[3]]
        if not segs: return None
        # (greedy: start from the southernmost end, append the edge whose end is nearest)
        segs = [(list(x), list(y)) for _, x, y in segs]
        cur = min(segs, key=lambda s: min(s[1][0], s[1][-1])); segs.remove(cur)
        X, Y = (cur[0], cur[1]) if cur[1][0] <= cur[1][-1] else (cur[0][::-1], cur[1][::-1])
        while segs:
            best = None
            for s in segs:
                for rev in (False, True):
                    sx, sy = (s[0][::-1], s[1][::-1]) if rev else (s[0], s[1])
                    d = math.hypot(sx[0] - X[-1], sy[0] - Y[-1])
                    if best is None or d < best[0]: best = (d, s, sx, sy)
            if best[0] > 60: break
            segs.remove(best[1]); X += best[2][1:]; Y += best[3][1:]
        X, Y = np.array(X), np.array(Y)
        s = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(Y)))]
        t = np.arange(0, s[-1], STEP)
        return np.interp(t, s, X), np.interp(t, s, Y)

    def band(path, side, Hm, off0, off1, depth, seed, rise=12., pal='chelly', minlen=500):
        """Cliff bands along a road (side +1: right of its direction), their foot where the ground first rises `rise` m
        above the road between off0 and off1 m out (else at off1 * .8)."""
        X, Y = path
        tx, ty = np.gradient(X), np.gradient(Y); L = np.hypot(tx, ty) + 1e-9; tx, ty = tx / L, ty / L
        nx, ny = ty * side, -tx * side
        foot = []
        for i in range(len(X)):
            r0 = gnd(X[i], Y[i]); o = None
            for d in np.arange(off0, off1, 20.):
                if gnd(X[i] + nx[i] * d, Y[i] + ny[i] * d) - r0 > rise: o = d; break
            foot.append(o if o is not None else off1 * .8)
        foot = np.convolve(np.pad(foot, 8, mode='edge'), np.ones(17) / 17, mode='valid')
        FX, FY = X + nx * foot, Y + ny * foot
        base = np.array([gnd(a, b) for a, b in zip(FX, FY)])
        base = np.convolve(np.pad(base, 10, mode='edge'), np.ones(21) / 21, mode='valid')
        ok = []
        for i in range(len(X)):
            good = True
            for d in (-Hm * .55, -Hm * .3, 0, depth * .5, depth):
                px, py = FX[i] + nx[i] * d, FY[i] + ny[i] * d
                if roads.query((px, py))[0] < 35 or math.hypot(px - town[0], py - town[1]) < 1500: good = False; break
                if any(math.hypot(px - hx, py - hy) < hr for hx, hy, hr in hero_pts): good = False; break
            ok.append(good)
        out, run = [], []
        for i in range(len(X) + 1):
            if i < len(X) and ok[i]: run.append(i); continue
            if len(run) * STEP >= minlen:
                pts = run
                out.append({'H': Hm, 'depth': depth, 'seed': seed + len(out), 'pal': pal,
                            'path': [ll(FX[k], FY[k]) for k in pts], 'back': [[round(float(nx[k]), 4), round(float(ny[k]), 4)] for k in pts],
                            'base': [round(float(base[k]), 1) for k in pts]})
            run = []
        return out

    cliffs = []
    # Kanab Creek canyon: US 89 north of town, both sides (the warped map's canyon: 37.07–37.20)
    p = chain({'US 89'}, (37.066, 37.2, -112.64, -112.53))
    if p is not None:
        cliffs += band(p, 1, 70, 160, 700, 180, 101, rise=10)
        cliffs += band(p, -1, 60, 160, 700, 160, 151, rise=10)
    # the Vermilion Cliffs: north of US 89 east (the road runs east-west: its north is the left going east)
    p = chain({'US 89'}, (37.025, 37.06, -112.47, -112.37))
    if p is not None:
        X, Y = p
        side = -1 if X[-1] > X[0] else 1   # (the north side, whichever way the chain runs: right of travel is south going east)
        cliffs += band(p, side, 130, 450, 1400, 260, 201, rise=20, minlen=800)
    # (and along the Johnson Canyon road's east side: the canyon's own wall)
    p = chain({'Johnson Canyon Road'}, (37.04, 37.2, -112.45, -112.3))
    if p is not None:
        cliffs += band(p, 1, 55, 140, 600, 140, 251, rise=10)

    # ---- the Coral Pink dunes
    dunes, spouts = [], []
    wind = math.radians(cfg.get('dunesWindDeg', 225))   # (the wind from the south-west: the slip faces to the north-east)
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    from citylib import warp as _warp
    WP = _warp.load(MAP)   # (the sandAreas are in the real world's coordinates: each spot moved with its piece of the warped map)
    # (the sandAreas — real coordinates, warped — and the dune tracks' own field on the warped map: the loop's BLM 32B, 33A
    #  and 32K run through the dunes' west end)
    fields = [(37.030, -112.694, 1400, False)] + [(a_, o_, r_, True) for a_, o_, r_ in cfg.get('sandAreas', [])]
    for a_, o_, r_, warped in fields:
        cx, cy = xy(a_, o_)
        k = 0
        for gx in np.arange(cx - r_, cx + r_, 120.):
            for gy in np.arange(cy - r_, cy + r_, 105.):
                k += 1
                x, y = gx + (h(k * 1.7 + gx) - .5) * 60, gy + (h(k * 3.1 + gy) - .5) * 50
                if math.hypot(x - cx, y - cy) > r_ * .92: continue
                if WP and warped:
                    q = WP.fwd(lat0 + y / ky, lon0 + x / kx)
                    if not q: continue
                    x, y = xy(*q)
                ln, wd = 90 + 110 * h(k * 2.3), 50 + 30 * h(k * 4.1)
                rd = roads.query((x, y))[0]
                if rd < max(ln, wd) * .55 + 22 or rd > 600: continue
                if any(math.hypot(x - d['x'], y - d['y']) < 100 for d in dunes): continue
                if pieces is not None and pieces.query((x, y))[0] < max(ln, wd) * .6 + 15: continue
                if len(dunes) >= 320: continue
                # ([11 Dec] open items: "the dunes don't read from the road") taller, steeper ridges — 8–22 m, still lower near the
                #  tracks so none walls the road in — and the slip faces' shadow then shows against the backlight
                hh = min(wd * .32, (8 + 14 * h(k * 5.9)) * min(1, .5 + rd / 220))
                dunes.append({'x': x, 'y': y, 'len': ln, 'wid': wd, 'h': hh})
                if rd < 300 and h(k * 7.3) < .4 and len(spouts) < 48: spouts.append(ll(x, y))
    # (the crests run across the wind: yaw is the crest's bearing from north, the slip face down-wind)
    dl = [{'c': ll(d['x'], d['y']), 'len': round(d['len']), 'wid': round(d['wid']), 'h': round(d['h'], 1), 'windDeg': round(math.degrees(wind) + (h(d['x']) - .5) * 24, 1)} for d in dunes]
    # ---- dust devils over the open flats: Butte Valley, the dunes' flats, the bench by Hancock Road
    devils = [ll(*xy(37.032, -112.445)), ll(*xy(37.05, -112.69)), ll(*xy(37.085, -112.62)), ll(*xy(37.04, -112.40))]
    # (no 'center': not a sight to ride to — tools/segments' achievements take the landmarks with one)
    L = {'label': 'Out West landforms', 'model': 'ow_landforms', 'cliffs': cliffs, 'dunes': dl, 'spouts': spouts, 'devils': devils,
         'windDeg': round(math.degrees(wind)), 'note': "the canyon's walls and the Vermilion Cliffs as cliff bands, the Coral Pink dunes, blowing sand, dust devils (tools/outwest/landforms.py)"}
    H['landmarks'] = [l for l in H['landmarks'] if l.get('model') != 'ow_landforms'] + [L]
    json.dump(H, open(Hp, 'w'), separators=(',', ':'))
    km = sum(len(c['path']) * STEP for c in cliffs) / 1000
    print(f'wrote {os.path.relpath(Hp, ROOT)}: ow_landforms — {len(cliffs)} cliff bands ({km:.1f} km), {len(dl)} dunes, {len(spouts)} sand plumes, {len(devils)} dust devils')


if __name__ == '__main__':
    main()
