"""Roof check: can a rider see into a building through a gap at its roof? [route QC, 20 Dec 2026]

    python3 tools/qc/roof_check.py                      every model in models/homes and models/town
    python3 tools/qc/roof_check.py models/homes/homes-st.json [names…] [--lod 0] [--pic out.jpg] [--json out.json]

For each model and level of detail, rays come in from outside, from the height of a rider's eye up to the roof, on 16 bearings
and 6 slopes (from 35 degrees down, as from a road above, to 40 degrees up). A ray whose first hit is the inside of a wall or roof (its normal faces away) has gone
through a hole in the shell: under the eaves, at a gable, at a hip, where the ridge doesn't meet. Rays below the eaves through open
verandas, arcades and porches see the inside of the roof on purpose; a slit along the ridge
(each slope's top stops short of the other's) shows from above, so only rays that cross a wall's top line count (a ray
that passes the building's footprint at a height between the top of the walls and the roof).

Prints one line a model: share of such rays at each level, and where (front / back / sides / ridge). --pic draws the worst ones
with the leaks marked red. Exit status 1 when any model is over the limit (0.4 % of its rays)."""
import base64, ctypes, glob, json, math, os, subprocess, sys, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); SO = os.path.join(tempfile.gettempdir(), 'qc_rays.so')   # (the system's temp folder, not a hard-coded /tmp: test/tools-pipeline P10)
if not os.path.exists(SO) or os.path.getmtime(SO) < os.path.getmtime(os.path.join(HERE, 'rays.c')):
    subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', os.path.join(HERE, 'rays.c'), '-o', SO])
LIB = ctypes.CDLL(SO); F = ctypes.POINTER(ctypes.c_float)
LIMIT = .004

def mesh(lod):
    """triangles (n, 3, 3) with y up as in the game, and each triangle's normal from its stored vertex normals"""
    s = lod['s']; p = np.frombuffer(base64.b64decode(lod['p']), np.int16).reshape(-1, 4)[:, :3] / s
    nm = np.frombuffer(base64.b64decode(lod['m']), np.int8).reshape(-1, 4)[:, :3] / 127
    i = np.frombuffer(base64.b64decode(lod['i']), np.uint16).reshape(-1, 3)
    return p[i].astype(np.float32), nm[i].mean(1)

def mesh_kit(a, S):
    """the same from a route kit's model (models/<region>/<kit>.json: position, normal, index?)"""
    p = np.frombuffer(base64.b64decode(a['position']), np.int16).reshape(-1, 3) / S
    nm = np.frombuffer(base64.b64decode(a['normal']), np.int8).reshape(-1, 3) / 127 if a.get('normal') else None
    if a.get('index'):
        raw = base64.b64decode(a['index']); i = np.frombuffer(raw, np.uint32 if len(raw) == a['triangles'] * 12 else np.uint16).reshape(-1, 3)
    else: i = np.arange(len(p)).reshape(-1, 3)
    T = p[i].astype(np.float32)
    if nm is None: g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); return T, g / (np.linalg.norm(g, axis=1)[:, None] + 1e-9)
    return T, nm[i].mean(1)

def levels(d, n):
    """[(level, triangles, normals)] of one model in either kind of file"""
    A = d['assets']
    if isinstance(A[n], list): return [(l, *mesh(x)) for l, x in enumerate(A[n])]  # bikefree-street-1: the asset is its lods
    if 'lods' in A[n]: return [(l, *mesh(x)) for l, x in enumerate(A[n]['lods'])]
    S = d.get('positionScale', 1); return [(l, *mesh_kit(A[k], S)) for l, k in enumerate([n, n + '-lod1', n + '-lod2']) if k in A]

def buildingish(d, n):
    """a model a rider sees as a building (walls and a roof over them); kits carry no class, so: tall and wide enough, with walls"""
    m = d['assets'][n]
    if isinstance(m, list): m = {'lods': m}
    if 'lods' in m and not n.endswith('-glow') and not __import__('re').search(r'(lamp|bench|sign|tree|fence|rail|bin|hydrant|pole|flag)', n, 2): return m.get('cls') not in ('yard', 'farm')
    if 'lods' in m: return False
    if False: return m.get('cls') not in ('yard', 'farm')
    if n.endswith(('-lod1', '-lod2', '-lod3', '-glow')): return False
    import re
    if re.search(r'(auto|coche|car|camion|bus|moto|truck|taxi|vaca|cabra|oveja|horse|caballo|perro|dog|cow|sheep|goat|tree|arbol|palm|flag|bandera|sign|cartel|letrero|lamp|poste|pole|bench|banco|fuente|statue|cross|cruz|rock|roca|pena|outcrop|crag|boulder|stone|muro|wall|tapia|fence|cerca|valla|reja|boat|barco|bici|bike|kiosk|muelle|pier|dock|jetty|quai|bridge|puente|gate)', n, re.I): return False
    T, N = levels(d, n)[0][1:]; P = T.reshape(-1, 3); s = np.ptp(P, 0)
    return s[1] > 2.4 and min(s[0], s[2]) > 2.5 and walls_top(T, N) is not None

def cast(T, O, D):
    n = len(O); tri = np.empty(n, np.int32); back = np.empty(n, np.uint8); t = np.empty(n, np.float32)
    T = np.ascontiguousarray(T, np.float32); O = np.ascontiguousarray(O, np.float32); D = np.ascontiguousarray(D, np.float32)
    LIB.cast(T.ctypes.data_as(F), len(T), O.ctypes.data_as(F), D.ctypes.data_as(F), n, tri.ctypes.data_as(ctypes.POINTER(ctypes.c_int)), back.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte)), t.ctypes.data_as(F))
    cast.back = back.astype(bool); return tri, t

def walls_top(T, N):
    """height of the walls' top: the highest point of large vertical faces, and the plan as a box (x0, x1, z0, z1)"""
    up = np.abs(N[:, 1]) < .25; A = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2
    v = up & (A > .4)
    if not v.any(): return None
    P = T[v].reshape(-1, 3); top = np.percentile(T[v][:, :, 1].max(1), 90)
    return top, (np.percentile(P[:, 0], 2), np.percentile(P[:, 0], 98), np.percentile(P[:, 2], 2), np.percentile(P[:, 2], 98))

def check(T, N, step=.18):
    """share of rays that see inside through a gap; their hit points"""
    w = walls_top(T, N)
    if w is None: return 0, 0, np.zeros((0, 3))
    top, (x0, x1, z0, z1) = w; lo = T[:, :, 1].min(); hi = T[:, :, 1].max()
    if hi - top < .25: return 0, 0, np.zeros((0, 3))       # a flat top: nothing to look under
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; R = math.hypot(x1 - x0, z1 - z0) / 2 + 3
    hits, total = [], 0
    for b in range(16):
        a = b * math.pi / 8; d0 = np.array([math.sin(a), 0, math.cos(a)]); side = np.array([d0[2], 0, -d0[0]])
        for el in (-35, -15, 0, 12, 25, 40):
            e = math.radians(el); d = d0 * math.cos(e) + np.array([0, math.sin(e), 0])
            # aim points: a grid on the vertical plane through the centre, between the wall top less 0.6 m and the roof
            u = np.arange(-R, R, step); y = np.arange(max(lo, top - .6), hi + .05, step); U, Y = np.meshgrid(u, y)
            Pm = np.stack([cx + U.ravel() * side[0], Y.ravel(), cz + U.ravel() * side[2]], 1)
            O = Pm - d * (R + 2)
            if el > 0:      # (a rider is on the ground: rising rays start where they leave it, and none inside the plan)
                g0 = (0. if lo < .5 else lo) + .08; k = (g0 - O[:, 1]) / d[1]; O = O + d * k[:, None]
                O = O[~((O[:, 0] > x0 - .3) & (O[:, 0] < x1 + .3) & (O[:, 2] > z0 - .3) & (O[:, 2] < z1 + .3))]
                if not len(O): continue
            tri, t = cast(T, O, np.tile(d, (len(O), 1)))
            ok = tri >= 0; total += ok.sum()
            if not ok.any(): continue
            H = O[ok] + d * t[ok, None]; back = cast.back[ok]
            # only gaps above the walls' line, inside the plan (verandas, arcades and porches are open below it on purpose)
            inside = (H[:, 0] > x0 + .15) & (H[:, 0] < x1 - .15) & (H[:, 2] > z0 + .15) & (H[:, 2] < z1 - .15)
            seen = back & inside & (H[:, 1] > top - .35)
            hits.append(H[seen])
    H = np.vstack(hits) if hits else np.zeros((0, 3))
    return len(H) / max(total, 1), total, H

def where(H, T):
    if not len(H): return ''
    x0, x1 = T[:, :, 0].min(), T[:, :, 0].max(); z0, z1 = T[:, :, 2].min(), T[:, :, 2].max(); y1 = T[:, :, 1].max()
    lab = []
    for h in H:
        fx, fz = (h[0] - x0) / (x1 - x0 + 1e-6), (h[2] - z0) / (z1 - z0 + 1e-6)
        lab.append('ridge' if h[1] > y1 - .6 else 'front' if fz > .8 else 'back' if fz < .2 else 'left' if fx < .2 else 'right' if fx > .8 else 'middle')
    k, c = np.unique(lab, return_counts=True); return ' '.join(f'{a}:{b}' for a, b in sorted(zip(k, c), key=lambda q: -q[1]))

def kits(args):
    if args: return args
    return sorted(glob.glob(os.path.join(ROOT, 'models/homes/homes-*.json')) + glob.glob(os.path.join(ROOT, 'models/town/town-*.json')))

def main():
    a = sys.argv[1:]; opt = {}
    for k in ('--lod', '--pic', '--json'):
        if k in a: i = a.index(k); opt[k] = a[i + 1]; del a[i:i + 2]
    files = [x for x in a if x.endswith('.json')]; names = [x for x in a if not x.endswith('.json')]
    lods = [int(opt['--lod'])] if '--lod' in opt else [0, 1, 2]
    report, bad, worst = {}, 0, []
    for f in kits(files):
        d = json.load(open(f)); A = d.get('assets', {})
        for n, m in A.items():
            if names and n not in names: continue
            if not names and not buildingish(d, n): continue
            row = []
            for l, T, N in levels(d, n):
                if l not in lods: continue
                s, tot, H = check(T, N, .25 if l < 2 else .35)
                row.append((l, s, len(H), where(H, T))); s > LIMIT and worst.append((s, f, n, l, H))
            over = any(r[1] > LIMIT for r in row); bad += over
            report[f'{os.path.basename(f)}:{n}'] = [{'lod': l, 'share': round(float(s), 5), 'rays': k, 'where': w} for l, s, k, w in row]
            print(f"{'LEAK' if over else 'ok  '} {os.path.basename(f):18s} {n:22s} " + '  '.join(f'L{l} {s * 100:5.2f}% {w}' for l, s, k, w in row), flush=True)
    print(f'\n{bad} of {len(report)} models over {LIMIT * 100:.1f}% of rays seeing inside through a gap')
    if '--json' in opt: json.dump(report, open(opt['--json'], 'w'), indent=1)
    if '--pic' in opt and worst: picture(sorted(worst, key=lambda q: -q[0])[:12], opt['--pic'])
    sys.exit(1 if bad else 0)

def picture(W, out):
    from PIL import Image, ImageDraw
    sys.path.insert(0, os.path.join(ROOT, 'tools/polish')); import models as MP
    sheet = Image.new('RGB', (1800, 400 * -(-len(W) // 3)))
    for j, (s, f, n, l, H) in enumerate(W):
        T, N = [x[1:] for x in levels(json.load(open(f)), n) if x[0] == l][0]; p = T.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, 1]
        P = T.reshape(-1, 3); c = np.tile([.85, .82, .78], (len(P), 1))
        # mark leaks: small red triangles at each hit point
        k = H[::max(1, len(H) // 400)]; q = np.concatenate([np.stack([h + [-.15, 0, 0], h + [.15, 0, 0], h + [0, .3, 0]]) for h in k]) if len(k) else np.zeros((0, 3))
        P2 = np.vstack([P, q, q[:, :] [::-1] if len(q) else q]); C2 = np.vstack([c, np.tile([1, 0, 0], (2 * len(q), 1))])
        az = math.degrees(math.atan2(H[:, 0].mean(), H[:, 2].mean())) if len(H) else 35
        im = Image.fromarray(MP.picture(P2, C2, az + 180, 18)); ImageDraw.Draw(im).text((6, 5), f'{n} L{l} {s * 100:.2f}%', fill=(0, 0, 0)); sheet.paste(im, (j % 3 * 600, j // 3 * 400))
    sheet.save(out, quality=88); print('picture:', out)

if __name__ == '__main__': main()

def culprits(T, N, k=6):
    """the triangles most often seen from behind, for --why"""
    import collections
    w = walls_top(T, N); top = w[0] if w else T[:, :, 1].min(); c = T.reshape(-1, 3).mean(0); C = collections.Counter()
    for el in (-35, -15, 0, 12, 25, 40):
        for b in range(16):
            a = b * math.pi / 8; e = math.radians(el); d = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
            sd = np.array([d[2], 0, -d[0]]); sd /= np.linalg.norm(sd); up = np.cross(sd, d); g = np.arange(-12, 12, .2); U, V = np.meshgrid(g, g)
            O = c + U.ravel()[:, None] * sd + V.ravel()[:, None] * up - d * 40; tri, t = cast(T, O, np.tile(d, (len(O), 1))); ok = tri >= 0
            H = O[ok] + d * t[ok, None]; b_ = cast.back[ok] & (H[:, 1] > top - .35); C.update(tri[ok][b_].tolist())
    return [(n, T[t].round(2).tolist(), N[t].round(2).tolist()) for t, n in C.most_common(k)]
