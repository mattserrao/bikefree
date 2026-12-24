"""Do the placed models stand where they should? In the road, in the air, buried, in one another, in a map house; and a map from above. [route polish, 18 Dec 2026]
   python3 tools/polish/place_check.py santorini                         the faults, sorted by kilometre (about 10 s)
   python3 tools/polish/place_check.py santorini --map 8400 9500 m.png   from above: grey = map houses, red = placed models, brown lines = 10 m of height
Deliberate cases (a quay, a bridge, a gate over the road) show too: judge them."""
import json, math, os, subprocess, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from models import Kit
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); rid = sys.argv[1]
tmp = os.path.join(tempfile.mkdtemp(), 'w.json'); print(subprocess.run(['node', os.path.join(ROOT, 'tools/polish/world.mjs'), rid, tmp], check=True, capture_output=True, text=True).stdout.strip().split('\n')[-1])
W = json.load(open(tmp)); H = np.fromfile(tmp.replace('.json', '.bin'), np.float32).reshape(W['nz'], W['nx']); P = np.array(W['pts']); D = np.array(W['dist'])
SALT = ((json.load(open(os.path.join(ROOT, 'routes', 'scenes', f'{rid}.json'))).get('effects') or {}).get('saltFlat') or {}).get('levelM', -1e9)      # ([uyuni treatment] a salt flat: its crust is what things stand on, not the ground under it)
def h(x, z): return max(ground(x, z), SALT)
def ground(x, z):
    u, v = (x - W['x0']) / W['c'], (z - W['z0']) / W['c']; i, j = int(u), int(v)
    if not (0 <= i < W['nx'] - 1 and 0 <= j < W['nz'] - 1): return math.nan
    a, b = u - i, v - j; return float((H[j, i] * (1 - a) + H[j, i + 1] * a) * (1 - b) + (H[j + 1, i] * (1 - a) + H[j + 1, i + 1] * a) * b)
def metre(x, z): d = np.hypot(P[:, 0] - x, P[:, 1] - z); k = int(d.argmin()); return int(D[k]), float(d[k])

if '--map' in sys.argv:
    from PIL import Image, ImageDraw
    m0, m1, out = float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]; s = 3; pad = 150; Q = P[(D >= m0) & (D <= m1)]; a, b, c, e = Q[:, 0].min() - pad, Q[:, 0].max() + pad, Q[:, 1].min() - pad, Q[:, 1].max() + pad
    while (b - a) * s > 2400 or (e - c) * s > 2400: s *= .8
    w, hh = int((b - a) * s), int((e - c) * s); q = 4; im = np.zeros((hh // q + 1, w // q + 1, 3), 'uint8')
    for j in range(im.shape[0]):
        for i in range(im.shape[1]):
            x, z = a + i * q / s, c + j * q / s; y = h(x, z)
            if y != y: continue
            v = max(40, min(235, 150 - (h(x + 6, z + 6) - h(x - 6, z - 6)) * 7)); im[j, i] = (110, 80, 60) if int(y / 10) != int(h(x + q / s, z) / 10 if h(x + q / s, z) == h(x + q / s, z) else y / 10) else (v, max(0, v - 8), max(0, v - 25))
    im = Image.fromarray(im).resize((w, hh), 0); d = ImageDraw.Draw(im); T = lambda x, z: ((x - a) * s, (z - c) * s)
    for B in W['B']:
        if a < B['x'] < b and c < B['z'] < e and B.get('pts'): d.polygon([T(*(p if isinstance(p, list) else (p['x'], p['z']))) for p in B['pts']], outline='white', fill=(225, 225, 225))
    d.line([T(p[0], p[1]) for p in P], fill='black', width=max(2, int(7 * s)))
    for k in range(int(m0) // 100 * 100, int(m1) + 100, 100): i = int(np.abs(D - k).argmin()); d.text(T(P[i, 0], P[i, 1]), str(k), fill='yellow')
    for g in W['PL']:
        if a < g['x'] < b and c < g['z'] < e: t = T(g['x'], g['z']); d.ellipse([t[0] - 3, t[1] - 3, t[0] + 3, t[1] + 3], fill='red'); d.text((t[0] + 5, t[1] - 5), g['asset'].split('_', 1)[-1], fill='red')
    im.save(out); print(out, im.size); sys.exit()

K = [Kit(os.path.join(ROOT, f)) for f in W['assets'] if os.path.exists(os.path.join(ROOT, f)) and 'positionScale' in open(os.path.join(ROOT, f)).read(400000)]; seen, rows, boxes = {}, [], []
def shape(a):
    if a not in seen:
        k = next((k for k in K if a in k.A), None); seen[a] = None
        if k: p, _ = k.load(a, False); low = p[(p[:, 1] < p[:, 1].min() + 3)]; seen[a] = (p.min(0), p.max(0), low[:: max(1, len(low) // 200)])
    return seen[a]
for g in W['PL']:
    S = shape(g['asset'])
    if not S or 'x' not in g: continue      # ([route QC] a model the world did not place: off the map)
    lo, hi, low = S; s = g.get('scale') or 1; s = s if isinstance(s, (int, float)) else max(s); t = math.radians(g.get('rot') or 0); m, off = metre(g['x'], g['z'])
    turn = lambda u, v: (g['x'] + s * (u * math.cos(t) + v * math.sin(t)), g['z'] + s * (-u * math.sin(t) + v * math.cos(t)))
    xy = np.array([turn(u, v) for u, _, v in low]); near = np.hypot(P[:, 0][:, None] - xy[:, 0], P[:, 1][:, None] - xy[:, 1]).min()
    if near < 4.5: rows.append((m, 'IN THE ROAD', g['asset'], f'{near:.1f} m from the middle'))
    y = g['yAbs'] if g.get('yAbs') is not None else g['ground'] + (g.get('y') or 0); size = max(hi[0] - lo[0], hi[2] - lo[2]) * s; C = [h(*turn(u, v)) - y - lo[1] * s for u in (lo[0], hi[0]) for v in (lo[2], hi[2])]
    if size > 1.5 and all(q == q for q in C):
        if min(C) < -.35: rows.append((m, 'IN THE AIR', g['asset'], f'a corner {-min(C):.1f} m above the ground'))
        if max(C) > .55 * (hi[1] - lo[1]) * s and max(C) > 1.2: rows.append((m, 'BURIED', g['asset'], f'the ground {max(C):.1f} m up a {(hi[1] - lo[1]) * s:.1f} m model'))
    if size > 3: boxes.append((g['asset'], g['x'], g['z'], size / 2, m))
for i, u in enumerate(boxes):
    for v in boxes[i + 1:]:
        d = math.hypot(u[1] - v[1], u[2] - v[2])
        if d < (min(u[3], v[3]) * .9 + max(u[3], v[3]) * .35) * (.45 if u[0] == v[0] else 1) and d > .01: rows.append((u[4], 'IN EACH OTHER?', u[0], f'{v[0]}, {d:.0f} m apart'))
    for B in W['B']:
        if math.hypot(u[1] - B['x'], u[2] - B['z']) < u[3] * .5 + (B.get('r') or 4) * .5: rows.append((u[4], 'IN A MAP HOUSE?', u[0], f"a house of {B.get('r') or 0:.0f} m radius (clearM on the model removes it)"))
last = {}
for r in sorted(rows):
    k = (r[1], r[2]); last[k] = last.get(k, 0) + 1
    if last[k] <= 6: print(f'km {r[0] / 1000:6.2f}  {r[1]:16} {r[2]:22} {r[3]}')
for k, n in last.items():
    if n > 6: print(f'            {k[0]:16} {k[1]:22} … {n - 6} more')
print(f'{len(rows)} to look at')
