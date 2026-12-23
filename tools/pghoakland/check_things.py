#!/usr/bin/env python3
"""[pittsburgh, third polish, 23 Dec 2026] Finds street things that stand in a wall, under or over the ground, or in the ridden lane.  python3 tools/pghoakland/check_things.py dump.json
dump.json: from the running scene: { things: [[asset, x, y, z, rot, scale, s, lat, avenue's height or -999, land's height]], b: [{ p: [[x, z], …] }] }"""
import base64, json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
c = json.load(open(os.path.join(ROOT, 'routes/scenes/pghoakland.json')))['street']; V = {}
for f in [c['kit']] + c['kits']:
    for n, L in json.load(open(os.path.join(ROOT, f)))['assets'].items(): V[n] = np.frombuffer(base64.b64decode(L[1]['p']), np.int16).reshape(-1, 4)[:, :3] / L[1]['s']
d = json.load(open(sys.argv[1])); G = {}
for b in d['b']:
    p = np.array(b['p']); lo, hi = p.min(0), p.max(0)
    for i in range(int(lo[0] // 20), int(hi[0] // 20) + 1):
        for j in range(int(lo[1] // 20), int(hi[1] // 20) + 1): G.setdefault((i, j), []).append((p, lo, hi))
def inside(q, p):      # points q (n, 2) in polygon p
    r = np.zeros(len(q), bool); a, b = p, np.roll(p, 1, 0)
    for (x1, z1), (x2, z2) in zip(a, b): m = (z1 > q[:, 1]) != (z2 > q[:, 1]); r ^= m & (q[:, 0] < (x2 - x1) * (q[:, 1] - z1) / ((z2 - z1) or 1e-9) + x1)
    return r
SKIP = ('hill', 'cl_', 'cm_', 'cv_', 'ch_', 'hc_', 'sis_', 'smi_', 'bk_', 'bp_', 'mill_', 'ffa', 'track', 'stack', 'gantry', 'mural', 'church', 'nave', 'ss_', 'dt_spire', 'shitsugaiki', 'suiso', 'watertank', 'antena', 'gate-', 'ov_', 'lightarch', 'xarch', 'mk_gate', 'mk_canopy', 'motobike', 'pickle', 'ln_mill', 'incline', 'abut', 'pylon', 'br_pier', 'bronze'); out = []
for a, x, y, z, rot, k, s, lat, av, land, *_ in d['things']:
    if a.startswith(SKIP) or a not in V: continue
    v = V[a] * k; t = np.radians(rot); X, Z = x + v[:, 0] * np.cos(t) + v[:, 2] * np.sin(t), z + v[:, 2] * np.cos(t) - v[:, 0] * np.sin(t); low = v[:, 1] < 2.6; q = np.stack([X, Z], 1)[low]; w = 0
    for p, lo, hi in G.get((int(x // 20), int(z // 20)), []): w = max(w, float(inside(q, p).mean()) if len(q) else 0)
    g = av if av > -900 else land
    if w > .12: out.append(('in a wall', a, s, lat, f'{w:.0%}'))
    foot = y + v[:, 1].min()
    if foot - g > .3: out.append(('in the air', a, s, lat, f'{foot - g:.2f}'))
    if g - y > .45 and not a.startswith(('ok_wall', 'stonewall')): out.append(('sunk', a, s, lat, f'{g - y:.2f}'))
    if s >= 0 and abs(lat) < 3.6 and v[low].size and abs(lat) - np.abs(v[low][:, [0, 2]]).max() * .8 < 2.6: out.append(('in the lane', a, s, lat, ''))
if '--fix' in sys.argv:      # what stands in a wall comes out towards the kerb, or goes: street_fix.json, read by street.py
    S = json.load(open(os.path.join(ROOT, 'routes/scenes/pghoakland.json'))); fr = {q[0]: q for q in d['fr']}; old = os.path.join(ROOT, 'tools/pghoakland/street_fix.json'); fix = json.load(open(old)) if os.path.exists(old) else []; st = sorted(fr)
    for kind, a, s, lat, w in out:
        if kind != 'in a wall' or a.startswith(('chalet', 'mk_hut')): continue
        q = next((q for q in S['street']['items'] if q['asset'] == a and abs(q['atM'] - s) < .8 and (q['side'] == 'left') == (lat < 0) and not q.get('xz')), None)
        if not q: print('(not an item)', a, s, lat); continue
        t = next(t for t in d['things'] if t[0] == a and t[6] == s and t[7] == lat); f = fr[min(st, key=lambda u: abs(u - s))]; h = f[6] if lat > 0 else f[5]; v = V[a] * t[5]; r = np.radians(t[4]); v = v[v[:, 1] < 2.6]; X, Z = v[:, 0] * np.cos(r) + v[:, 2] * np.sin(r), v[:, 2] * np.cos(r) - v[:, 0] * np.sin(r); sg = np.sign(lat); new = None
        for m in np.arange(.1, 8 if a == 'ok_carousel' else 3.6, .1):
            if abs(lat) - m < h + .75: break
            x, z = t[1] + f[4] * sg * m, t[3] - f[3] * sg * m; pts = np.stack([x + X, z + Z], 1)
            if max([float(inside(pts, p).mean()) for p, lo, hi in G.get((int(x // 20), int(z // 20)), [])] or [0]) < .03: new = round(q['lat'] - m - .1, 2); break
        fix.append([a, q['atM'], q['side'], new])
    json.dump(fix, open(old, 'w'), separators=(',', ':')); print(len(fix), 'in', old)
for o in sorted(out, key=lambda o: (o[0], o[2])): print(*o)
print(len(out), 'of', len(d['things']))
