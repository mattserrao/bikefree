#!/usr/bin/env python3
"""[toolbox review, 1 Jan 2027] Finds street things that stand in a wall, under or over the ground, or in the ridden lane, on any route with scene "street" or "roadKit" (Pittsburgh's own: tools/pghoakland/check_things.py).
  node tools/polish/street_dump.mjs kyoto dump.json && python3 tools/polish/street_check.py kyoto dump.json [--skip name,name] [--walls name,name]      exit code 1 when something is found
dump.json: from the running scene: { things: [[asset, x, y, z, rot, scale, s, lat, avenue's height or -999, land's height]], b: [{ p: [[x, z], …] }] }   (s -1: not by the road)
--skip: beginnings of names that are not judged: what hangs, floats, is a hill or a whole building. Left out without being named: the plant on roofs (unless street.roofs is false) and the escort's motorbike (street.escort).
--walls: beginnings of names that may stand deep in the ground (without it: ok_wall, stonewall); what "lie" in a roadKit names leans with the ground and counts as one."""
import base64, json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def points(lods):      # a model's corners, of its simpler level; a kit keeps them whole ("p") or as steps, x then y then z ("q")
    L = lods[min(1, len(lods) - 1)]
    if 'p' in L: return np.frombuffer(base64.b64decode(L['p']), np.int16).reshape(-1, 4)[:, :3] / L['s']
    return np.cumsum(np.frombuffer(base64.b64decode(L['q']), np.int16).reshape(3, L['n']).T.astype(np.int64), 0).astype(np.int16) / L['s']


def inside(q, p):      # points q (n, 2) in polygon p
    r = np.zeros(len(q), bool)
    for (x1, z1), (x2, z2) in zip(p, np.roll(p, 1, 0)): m = (z1 > q[:, 1]) != (z2 > q[:, 1]); r ^= m & (q[:, 0] < (x2 - x1) * (q[:, 1] - z1) / ((z2 - z1) or 1e-9) + x1)
    return r


def check(scene, d, skip=(), walls=('ok_wall', 'stonewall')):
    sets = [scene[k] for k in ('street', 'roadKit') if scene.get(k)]; A, V, G, out = {}, {}, {}, []; skip, walls = tuple(skip), tuple(walls)
    for T in sets:
        for f in [T.get('kit') or 'models/nippon/tokyo-street.json', *T.get('kits', [])]: A.update(json.load(open(os.path.join(ROOT, f)))['assets'])
        walls += tuple(T.get('lie') or ())
    st = scene.get('street')
    if st and st.get('roofs') is not False: skip += ('shitsugaiki', 'suiso', 'watertank', 'antena')
    if st and st.get('escort'): skip += ('motobike',)
    for b in d['b']:
        p = np.array(b['p']); lo, hi = p.min(0), p.max(0)
        for i in range(int(lo[0] // 20), int(hi[0] // 20) + 1):
            for j in range(int(lo[1] // 20), int(hi[1] // 20) + 1): G.setdefault((i, j), []).append(p)
    for a, x, y, z, rot, k, s, lat, av, land, *_ in d['things']:
        if (skip and a.startswith(skip)) or a not in A: continue
        if a not in V: V[a] = points(A[a])
        v = V[a] * k; t = np.radians(rot); low = v[:, 1] < 2.6; g = av if av > -900 else land; foot = y + v[:, 1].min()
        q = np.stack([x + v[:, 0] * np.cos(t) + v[:, 2] * np.sin(t), z + v[:, 2] * np.cos(t) - v[:, 0] * np.sin(t)], 1)[low]
        w = max([float(inside(q, p).mean()) for p in G.get((int(x // 20), int(z // 20)), [])] if len(q) else [0], default=0)
        if w > .12: out.append(('in a wall', a, s, lat, f'{w:.0%}'))
        if foot - g > .3: out.append(('in the air', a, s, lat, f'{foot - g:.2f}'))
        if g - y > .45 and not (walls and a.startswith(walls)): out.append(('sunk', a, s, lat, f'{g - y:.2f}'))
        if s >= 0 and abs(lat) < 3.6 and v[low].size and abs(lat) - np.abs(v[low][:, [0, 2]]).max() * .8 < 2.6: out.append(('in the lane', a, s, lat, ''))
    return sorted(out, key=lambda o: (o[0], o[2]))


def main():
    a = sys.argv[1:]; o = {}
    for k in ('--skip', '--walls'):
        if k in a: i = a.index(k); o[k[2:]] = [n for n in a[i + 1].split(',') if n]; del a[i:i + 2]
    if len(a) != 2: print(__doc__); return 2
    S = json.load(open(os.path.join(ROOT, f'routes/scenes/{a[0]}.json'))); d = json.load(open(a[1]))
    if not S.get('street') and not S.get('roadKit'): print(f'{a[0]}: no street kit'); return 0
    out = check(S, d, **o)
    for q in out: print(*q)
    print(len(out), 'of', len(d['things'])); return 1 if out else 0


if __name__ == '__main__': sys.exit(main())
