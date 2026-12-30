#!/usr/bin/env python3
"""[route polish, 18 Dec 2026] Tokyo's moats, dug into the baked ground (routes/scenes/tokyo-terrain.grid.bin.gz).

Japan's survey has no height for water, and the holes had been filled from the ramparts round them: every moat of the palace was a flat hill, two to six
metres over the road beside it. This takes the moats' mapped outlines (tools/sources/moats-tokyo.json), puts water in them at its level, brings the near
bank to the road's side (18 m from its middle, where the map has it within 48 m), levels the land between, and raises the palace's bank to its wall's top.
It sets heights outright, so running it again on its own result changes nothing.

    python3 tools/japan_ground.py            (after tools/build_terrain_grid.py tokyo; --sources takes the outlines again from the map extract)
    walls()                                  the far banks' wall line for tools/japan_scenes.py
"""
import gzip, json, math, os, struct, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GRID, SRC = os.path.join(ROOT, 'routes/scenes/tokyo-terrain.grid.bin.gz'), os.path.join(ROOT, 'tools/sources/moats-tokyo.json')
# water's height (m above the sea), the palace wall's top above it (0: a grass bank, its own ground), by name; '濠' the rest
MOATS = {'和田倉濠': (1.0, 4.6), '馬場先濠': (1.0, 4.6), '日比谷濠': (.1, 5.0), '凱旋濠': (.6, 5.2), '桔梗濠': (1.2, 8), '大手濠': (.9, 7.2), '平川濠': (1.1, 8.6), '清水濠': (1.6, 8.6), '千鳥ヶ淵': (19.4, 0), '牛ヶ淵': (3.6, 0),
         '半蔵濠': (20.4, 2.6), '桜田濠': (3.4, 4.2), '乾濠': (9.0, 10.5), '二重橋濠': (3.0, 8), '蛤濠': (2.2, 8), '蓮池濠': (2.6, 0), '天神濠': (3., 0), '白鳥濠': (6., 0), '花見池': (15.0, 0), '桜雲池': (22.2, 0)}      # (the last two are garden ponds of its own: tools/tokyo/ponds.py)
NEAR, REACH = 18., 48.
PONDS = os.path.join(ROOT, 'tools/data/tokyo-ponds.json')


def merc(): return json.load(open(SRC)) + json.load(open(PONDS))


def take():
    """The whole outlines, put together from the map tiles' ways (the extract's own areas are cut at the tiles' edges and closed with a straight line)."""
    import glob, xml.etree.ElementTree as ET
    N, W, R = {}, {}, {}; tags = lambda e: {t.get('k'): t.get('v') for t in e.findall('tag')}
    for f in sorted(glob.glob(os.path.join(ROOT, 'tools/.cache/osm-tokyo/t_*.osm'))):
        for e in ET.parse(f).getroot():
            i = e.get('id')
            if e.tag == 'node': N[i] = [round(float(e.get('lat')), 6), round(float(e.get('lon')), 6)]
            elif e.tag == 'way': W[i] = ([n.get('ref') for n in e.findall('nd')], tags(e))
            elif e.tag == 'relation': R[i] = ([m.get('ref') for m in e.findall('member') if m.get('type') == 'way' and m.get('role') != 'inner'], tags(e))
    out = []; wet = lambda t: t.get('name') in MOATS and t.get('natural') == 'water'
    for ways, t in [([i], t) for i, (_, t) in W.items() if wet(t)] + [(m, t) for m, t in R.values() if wet(t)]:
        ws = [W[r][0][:] for r in ways if r in W]
        while ws:
            a = ws.pop(0); on = True
            while a[0] != a[-1] and on:
                on = False
                for k, b in enumerate(ws):
                    c = a + b[1:] if b[0] == a[-1] else a + b[::-1][1:] if b[-1] == a[-1] else b + a[1:] if b[-1] == a[0] else b[::-1] + a[1:] if b[0] == a[0] else None
                    if c: a = c; ws.pop(k); on = True; break
            out.append({'name': t['name'], 'ring': [N[r] for r in a]})
    open(SRC, 'w').write('[' + ',\n'.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in out) + ']\n'); print(len(out), 'outlines')


def field(north, west, mlat, mlon, nx, ny, fm, k=5):
    """On a raster k times finer than the ground's 10 m: which moat (1…), the road's distance, the road's height there; only round the ride."""
    import numpy as np
    from PIL import Image, ImageDraw
    from scipy import ndimage
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    from japan_scenes import line
    c = fm / k; W, H = (nx - 1) * k + 1, (ny - 1) * k + 1; img = Image.new('I', (W, H), 0); d = ImageDraw.Draw(img); names = list(MOATS)
    px = lambda la, lo: ((lo - west) * mlon / c, (north - la) * mlat / c)
    for a in merc(): d.polygon([px(*p) for p in a['ring']], fill=names.index(a['name']) + 1, outline=names.index(a['name']) + 1)
    M = np.asarray(img).copy(); L = line('tokyo'); E = Image.new('L', (W, H), 0); ImageDraw.Draw(E).line([px(a, b) for a, b, _ in L], fill=1, width=1)
    ds, (jy, jx) = ndimage.distance_transform_edt(np.asarray(E) == 0, return_indices=True); ds *= c
    ele = np.zeros((H, W), np.float32)
    for (a, b, e), (a2, b2, e2) in zip(L, L[1:]):
        for t in np.linspace(0, 1, 12): x, y = px(a + (a2 - a) * t, b + (b2 - b) * t); x, y = int(round(x)), int(round(y)); ele[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = e + (e2 - e) * t
    road = ele[jy, jx]
    return M, ds, road, c, names


def dig(M, ds, c):
    """The moats brought to the road's side: a cell between a moat and the road, straight in front of the moat."""
    import numpy as np
    from scipy import ndimage
    dm, (iy, ix) = ndimage.distance_transform_edt(M == 0, return_indices=True); dm *= c; of = M[iy, ix]; back = ds[iy, ix] - ds
    add = (M == 0) & (ds >= NEAR) & (ds < REACH) & (dm < REACH - NEAR) & (back > .86 * dm) 
    add = ndimage.binary_opening(ndimage.binary_closing(add | (M > 0), iterations=2), iterations=4) & add   # (no slivers)
    M = np.where(add, of, M); M = np.where((M > 0) & (ds < NEAR - 1), 0, M)
    return M


def town(M, ds, c, north, west, mlat, mlon):
    """The town's side of the moats: what the ride's outer side can be walked to from, the moats' gaps (gates, causeways) shut."""
    import numpy as np
    from scipy import ndimage
    from japan_scenes import spot
    wet = ndimage.distance_transform_edt(M == 0) * c < 45; shut = ~(ndimage.distance_transform_edt(wet) * c > 45) & ~(M > 0); P = [spot('tokyo', m, 0)[:2] for m in range(2960, 4560, 5)]
    for a, b in P: y, x = int((north - a) * mlat / c), int((b - west) * mlon / c); shut[y - 3:y + 4, x - 3:x + 4] = False
    lab, _ = ndimage.label(shut); keep = {lab[int((north - a) * mlat / c), int((b - west) * mlon / c)] for m, l in ((1550, -30), (1900, -30), (2150, -14), (2400, 30), (2800, 12), (5000, 30), (6200, 40), (6800, 30)) for a, b in (spot('tokyo', m, l)[:2],)}
    return np.isin(lab, [k for k in keep if k])


def open_grid():
    import numpy as np
    b = gzip.open(GRID).read(); n = struct.unpack('<I', b[4:8])[0]; G = json.loads(b[8:8 + n]); at = 8 + n + (4 - (8 + n) % 4) % 4
    for k in ('coarse', 'fine'): o, l = G[k]['h']['$bin']; G[k]['h'] = np.frombuffer(b[at + o:at + o + l], '<u2')
    C, F = G['coarse'], G['fine']; B = F['block'] + 1
    C['h'] = np.cumsum(C['h'].reshape(C['ny'], C['nx']), axis=-1, dtype=np.uint16) * G['scale'] + G['base']; F['h'] = np.cumsum(F['h'].reshape(len(F['blocks']), B, B), axis=-1, dtype=np.uint16) * G['scale'] + G['base']
    return G


def main():
    import numpy as np
    from scipy import ndimage
    if '--sources' in sys.argv: take()
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    from build_terrain_grid import pack, pack_terrain_grid
    G = open_grid(); F, C = G['fine'], G['coarse']; nx, ny, fm, B = F['nx'], F['ny'], F['cellM'], F['block']; mlat = (ny - 1) * fm / (G['north'] - G['south']); mlon = (nx - 1) * fm / (G['east'] - G['west'])
    M, ds, road, c, names = field(G['north'], G['west'], mlat, mlon, nx, ny, fm); M = dig(M, ds, c); k = int(fm / c)
    H = np.full((ny, nx), np.nan)
    for q, b in zip(F['h'], F['blocks']): j, i = b // F['bnx'] * B, b % F['bnx'] * B; h, w = min(B + 1, ny - j), min(B + 1, nx - i); H[j:j + h, i:i + w] = q[:h, :w]
    dm, (iy, ix) = ndimage.distance_transform_edt(M == 0, return_indices=True); dm *= c; of = M[iy, ix]; nearer = town(M, ds, c, G['north'], G['west'], mlat, mlon) | (ds < 30); din = ndimage.distance_transform_edt(M > 0) * c
    lv = np.array([0] + [MOATS[n][0] for n in names])[of]; wh = np.array([0] + [MOATS[n][1] for n in names])[of]
    s = (slice(None, None, k), slice(None, None, k)); m, dm, of, nearer, ds, road, lv, wh = (x[s] for x in (M, dm, of, nearer, ds, road, lv, wh)); ok = ~np.isnan(H) & (dm < 60); m_ = m
    # palace side: under the wall's 8 m the bed goes on, then its top, then the ground as surveyed; a grass bank (no wall) climbs to it
    ease = np.clip((dm - 34) / 26, 0, 1); old = np.where(np.isnan(H), 0, H)
    top = np.where(wh > 0, np.clip(old, lv + wh - .3, lv + wh + .2 + np.maximum(0, dm - 10) * .6), np.maximum(np.minimum(old, lv + 1.2 + dm * .62), lv + 1.2)); far = np.where((dm < 7) & (wh > 0), lv - .6, top * (1 - ease) + old * ease)
    # road side: level with the road to the water's edge
    e2 = np.clip((ds - 46) / 30, 0, 1); near = np.where(ds < 30, np.maximum(road - .6, lv + .7), np.clip(old, np.maximum(road - 1.5, lv + .7), np.maximum(road, lv + .7) + .6)) * (1 - e2) + np.maximum(old, lv + .7) * e2
    new = np.where(m > 0, lv - 1.5, np.where(nearer & (ds < 80), near, far)); H2 = np.where(ok, new, H)
    # the streets: level with the road out to 45 m, so that no hump comes up through their paving
    sys.path.insert(0, os.path.join(ROOT, 'tools')); from japan_scenes import line
    L = line('tokyo'); S = np.zeros((ny, nx), bool)
    for m in list(range(0, 2240, 10)) + list(range(6500, 7470, 10)): S[int(round((G['north'] - L[m // 10][0]) * mlat / fm)), int(round((L[m // 10][1] - G['west']) * mlon / fm))] = True
    dd = ndimage.distance_transform_edt(~S) * fm; k2 = np.clip((75 - dd) / 30, 0, 1); H2 = np.where((m_ == 0) & (dd < 75) & ~np.isnan(H2) & ~((dm < 60) & ~nearer), H2 * (1 - k2) + (road - .62) * k2, H2)
    for q, b in zip(range(len(F['blocks'])), F['blocks']):
        j, i = b // F['bnx'] * B, b % F['bnx'] * B; h, w = min(B + 1, ny - j), min(B + 1, nx - i); F['h'][q][:h, :w] = H2[j:j + h, i:i + w]
    m = m_; st = C['step']; cs = H2[::st, ::st][:C['ny'], :C['nx']]; C['h'] = np.where(np.isnan(cs), C['h'], cs)
    ids = np.where((m > 0) | (ok & ~nearer & (dm < 8) & (wh > 0)), of, 0); L = G['lakes']; keep = np.zeros((ny, nx), bool)
    flat = ids.ravel(); ed = np.flatnonzero(np.diff(flat)) + 1; st0 = np.concatenate([[0], ed]); run = np.diff(np.concatenate([st0, [len(flat)]]))
    G['lakes'] = {'cellM': fm, 'nx': nx, 'ny': ny, 'rle': [int(x) for p in zip(flat[st0], run) for x in p], 'list': []}
    for n, name in enumerate(names):
        y, x = np.nonzero(ids == n + 1)
        if len(y): G['lakes']['list'].append({'id': n + 1, 'level': MOATS[name][0], 'areaHa': round(len(y) * fm * fm / 1e4, 1), 'lat': round(G['north'] - y.mean() * fm / mlat, 5), 'lon': round(G['west'] + x.mean() * fm / mlon, 5), 'name': name}); print(name, G['lakes']['list'][-1]['areaHa'], 'ha')
    for q in (C, F): q['h'] = pack(q['h'], G['floorM'])
    open(GRID, 'wb').write(pack_terrain_grid(G)); print('wrote', os.path.relpath(GRID, ROOT), int((np.abs(np.nan_to_num(H2 - H)) > .3).sum()), 'cells changed')


def walls(step=7.4):
    """Where the palace's walls stand: [lat, lon, the way they face (degrees, 0 north), the water's height, their top over it, the moat's name], along the far banks within 130 m of the road."""
    import numpy as np
    from scipy import ndimage
    from japan_scenes import line
    L = line('tokyo'); la0, lo0 = min(p[0] for p in L) - .003, min(p[1] for p in L) - .003; mlat = 111320.; mlon = mlat * math.cos(math.radians(la0)); north = max(p[0] for p in L) + .003; east = max(p[1] for p in L) + .003
    nx, ny = int((east - lo0) * mlon / 10) + 1, int((north - la0) * mlat / 10) + 1; M, ds, road, c, names = field(north, lo0, mlat, mlon, nx, ny, 10); M = dig(M, ds, c)
    wet = ndimage.binary_closing(M > 0, iterations=2); s = ndimage.gaussian_filter(wet.astype(float), 2.2); gy, gx = np.gradient(s); edge = wet & ~ndimage.binary_erosion(wet); dr = ndimage.gaussian_filter(ds, 2); ry, rx = np.gradient(dr)
    dmm, (iy, ix) = ndimage.distance_transform_edt(M == 0, return_indices=True); of = M[iy, ix]; Y, X = np.nonzero(edge & (ds < np.where(of == names.index('桔梗濠') + 1, 290, 180)) & (ds > 34)); out, seen = [], {}; W = {i + 1: MOATS[n] for i, n in enumerate(names)}
    P = []
    for y, x in zip(Y, X):
        l, h = W[int(M[iy[y, x], ix[y, x]])]; g = math.hypot(gx[y, x], gy[y, x])
        if not h or g < 1e-4: continue
        nxx, nyy = gx[y, x] / g, gy[y, x] / g                                        # into the water
        if nxx * rx[y, x] + nyy * ry[y, x] > -.25: continue                          # (the bank on the road's side, and the causeways' flanks that run away from it)
        P.append((x, y, nxx, nyy, l, h, names[int(of[y, x]) - 1]))
    todo = {(p[0], p[1]): p for p in P}; order = []                                    # walk the edge, a wall each `step`
    while todo:
        p = min(todo.values(), key=lambda q: (q[0], q[1])); last = None
        while p:
            todo.pop((p[0], p[1]), None)
            if (last is None or math.hypot(p[0] - last[0], p[1] - last[1]) * c >= step) and not any(math.hypot(p[0] - q[0], p[1] - q[1]) * c < step * .72 for q in order): order.append(p); last = p
            n = [q for q in ((p[0] + a, p[1] + b) for a in (-1, 0, 1, -2, 2) for b in (-1, 0, 1, -2, 2)) if q in todo]
            p = todo[min(n, key=lambda q: abs(q[0] - p[0]) + abs(q[1] - p[1]))] if n else None
    return [[round(float(north - y * c / mlat), 6), round(float(lo0 + x * c / mlon), 6), round(math.degrees(math.atan2(a, -b)) % 360, 1), l, h, nm] for x, y, a, b, l, h, nm in order]


if __name__ == '__main__': main()
