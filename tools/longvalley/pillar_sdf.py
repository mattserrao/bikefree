#!/usr/bin/env python3
"""Long Valley's hero sandstone pillars (user, 4 Dec 2026, pass 2: "new Blender hero pillar meshes — Zhangjiajie outline: overhangs,
vertical joints, ragged/broken tops, pine ledges, proper LODs and impostors"). Replaces the turned (lathe) columns of pass 1.

Eight archetypes (four heroes, four common), each a signed-distance field modelled in numpy and meshed with marching cubes:
  columns       a bundle of 1-4 rounded-square columns fused at the foot, the lower ones ending in ledges up the side
  beds          layers of hard and soft sandstone: a hard bed stands out (its foot an overhang, the sharp lip), a soft one recedes
                (its top sloping off gently) — the radius profile of each column, wandering with the place
  joints        vertical clefts cut into the outer shell, narrow at the foot, open at the top; some run the whole height
  niches        a sector of the face set back above a ledge for 20-60 m, a roof over it (a flat floor: where the pines stand)
  tops          broken: a sloped cut plane, a ragged skyline, a column's top lower than its neighbour's
  foot          a flared skirt of debris down into the ground
The marching-cubes mesh is decimated in Blender (tools/blender/longvalley/pillars.py: 3 LODs each), then shaded here: the
vertex colour (bed tone, grey streaks down the joints, moss on the flats, damp at the foot) with the field's ambient occlusion
baked into it (the clefts and the undersides of the overhangs go dark), and the flat spots listed as pine sockets.
Writes models/longvalley/pillars.json (format bikefree-pillars-1: indexed, int16 positions x 50, int8 normals, RGB bytes) and
textures/src/lv-pillar-imp.png (the impostors: a ring of views of each archetype's coarse mesh — albedo + alpha, and normals).

    python3 tools/longvalley/pillar_sdf.py            (BLENDER_PY: the bpy interpreter for the decimation)
"""
import base64, json, math, os, struct, subprocess, sys
import numpy as np
from scipy import ndimage
from skimage import measure

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CACHE = os.path.join(ROOT, 'tools', '.cache', 'longvalley', 'pillars')
DX = 1.7
SMOOTH = lambda e0, e1, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - e0) / (e1 - e0), 0, 1))

# name, base radius, height, columns, hero, seed, LOD0 triangles
ARCH = [
    ('pA', 44, 500, 3, True, 11, 15000), ('pB', 38, 500, 4, True, 23, 15000), ('pC', 34, 480, 2, True, 37, 14000), ('pD', 40, 500, 3, True, 41, 15000),
    ('pE', 30, 480, 2, False, 53, 8000), ('pF', 24, 470, 2, False, 67, 7000), ('pG', 19, 460, 1, False, 71, 6000), ('pH', 15, 450, 1, False, 83, 5000),
]
LOD_RATIO = (1.0, .22, .055)


def lat_noise(shape, cell, rng, order=3):
    """Smooth random field on a (nx, ny, nz) grid with ~cell metres between lattice points, in [0, 1]."""
    cells = cell if isinstance(cell, (tuple, list)) else (cell,) * 3
    c = [max(2, int(math.ceil(n * DX / cells[i])) + 3) for i, n in enumerate(shape)]
    a = rng.random(c).astype(np.float32)
    z = ndimage.zoom(a, [shape[i] / (c[i] - 2.0) for i in range(3)], order=order, mode='reflect')
    z = z[:shape[0], :shape[1], :shape[2]]
    pad = [(0, shape[i] - z.shape[i]) for i in range(3)]
    return np.pad(z, pad, mode='edge')


def beds_profile(rng, ys, H, amp, hero):
    """Radial offset by height (m): hard beds stand out with a sharp lower lip, soft beds recede and their tops slope off. A few
    dramatic ones (a hard cap over a deeply cut soft bed: the overhangs). Also the hardness 0..1 by height, for the tone."""
    n = len(ys); hard = np.zeros(n); target = np.zeros(n)
    y = -30.0
    while y < H + 40:
        t = float(np.exp(rng.uniform(math.log(5), math.log(28)))); h = rng.random() ** .8
        drama = rng.random() < (.16 if hero else .1)
        i0, i1 = int((y + 30) / DX), int((y + t + 30) / DX) + 1
        if drama:
            # a hard cap: the soft bed under it (the stretch just below) is cut back
            hard[i0:i1] = .95; target[i0:i1] = amp * .9
            j0 = max(0, i0 - int(rng.uniform(8, 20) / DX)); target[j0:i0] = np.minimum(target[j0:i0], -amp * rng.uniform(.9, 1.5)); hard[j0:i0] = .05
        else:
            hard[i0:i1] = h; target[i0:i1] = amp * (h - .5) * .75
        y += t
    out = np.zeros(n); out[0] = target[0]
    for i in range(1, n):
        up = target[i]
        if up > out[i - 1]: out[i] = min(up, out[i - 1] + 3.5 * DX)         # outward: abrupt (an overhang over the soft bed below)
        else: out[i] = max(up, out[i - 1] - .45 * DX)                        # inward: a gentle slope off the hard bed's top
    out = ndimage.gaussian_filter1d(out, .5)
    return out, ndimage.gaussian_filter1d(hard, .6)


class Column:
    def __init__(s, rng, cx, cz, r, top, hero, ys, H, main):
        s.cx, s.cz, s.r, s.top = cx, cz, r, top
        s.yaw = rng.uniform(0, math.pi); s.n = rng.uniform(2.6, 4.2)
        s.ro, s.hard = beds_profile(rng, ys, H, r * (.12 if hero else .095), hero)
        s.tilt = np.tan(np.radians(rng.uniform(8, 26))); s.ta = rng.uniform(0, 2 * math.pi)
        s.cut = rng.uniform(.0, .06) * H
        s.joints = []
        for _ in range(int(rng.integers(3, 6 if hero else 5)) + (1 if main else 0)):
            full = rng.random() < (.3 if hero else .2)
            y0 = -20 if full else rng.uniform(.0, .75) * top
            s.joints.append(dict(a=rng.uniform(0, 2 * math.pi), w=rng.uniform(2.4, 6.0 if hero else 4.2) * (r / 30) ** .5, depth=rng.uniform(.45, .8), y0=y0, y1=top + 10, open=rng.uniform(.5, 1.6)))
        s.ledges = []
        for _ in range(int(rng.integers(2, 5)) + (1 if hero else 0)):
            s.ledges.append(dict(y=rng.uniform(.18, .86) * top, a=rng.uniform(0, 2 * math.pi), half=rng.uniform(.5, 1.25), sb=rng.uniform(6, 14) * (r / 30) ** .6, h=rng.uniform(22, 70)))
        s.wf = (rng.uniform(.8, 1.4), rng.uniform(0, 100))


def build_sdf(spec):
    name, r0, H0, ncol, hero, seed, _ = spec
    rng = np.random.default_rng(seed)
    L = r0 * (1.0 + (1.2 if ncol > 1 else 0) + .3) + 26
    nx = int(2 * L / DX); ny = int((H0 + 80) / DX)
    xs = (np.arange(nx) - nx / 2 + .5) * DX; ys = -30 + np.arange(ny) * DX; zs = xs.copy()
    X = xs[:, None, None].astype(np.float32); Y = ys[None, :, None].astype(np.float32); Z = zs[None, None, :].astype(np.float32)
    shape = (nx, ny, nz := len(zs))
    n1 = lat_noise(shape, 16, rng); n2 = lat_noise(shape, 6.5, rng); n3 = lat_noise(shape, (7, 120, 7), rng)
    warp = ((n1 - .5) * 4.2 + (n2 - .5) * 1.5 + (n3 - .5) * 4.5 * (r0 / 30) ** .5).astype(np.float32)   # (n3: vertical ribs and flutes, long in y)
    cols = [Column(rng, 0, 0, r0, H0, hero, ys, H0, True)]
    for k in range(1, ncol):
        a = rng.uniform(0, 2 * math.pi) + k * 2.1; d = r0 * rng.uniform(.95, 1.2)
        cols.append(Column(rng, d * math.cos(a), d * math.sin(a), r0 * rng.uniform(.5, .75), H0 * rng.uniform(.35, .82), hero, ys, H0, False))
    S = np.full(shape, 1e3, np.float32)
    shift = ((lat_noise((nx, 1, nz), 45, rng) - .5) * 14).astype(np.float32)
    for c in cols:
        x = X - c.cx; z = Z - c.cz
        ca, sa = math.cos(c.yaw), math.sin(c.yaw)
        u = x * ca + z * sa; v = -x * sa + z * ca
        d2 = (np.abs(u) ** c.n + np.abs(v) ** c.n) ** (1 / c.n)
        ys_s = (Y + shift)                                                    # beds wander with the place
        ro = np.interp(ys_s.ravel(), ys, c.ro).reshape(ys_s.shape).astype(np.float32)
        flare = (3.5 + .13 * c.r) * np.exp(-np.maximum(Y, 0) / 20.0) * (c is cols[0] or 1)
        rad = c.r + ro + flare + warp * c.wf[0]
        # niches: a sector set back above its ledge, a roof over it
        th = np.arctan2(z, x)
        for lg in c.ledges:
            da = np.abs((th - lg['a'] + math.pi) % (2 * math.pi) - math.pi)
            sec = SMOOTH(lg['half'], lg['half'] * .45, da)
            vert = SMOOTH(lg['y'] - .8, lg['y'] + .8, Y) * (1 - SMOOTH(lg['y'] + lg['h'] - 1.2, lg['y'] + lg['h'] + 1.2, Y))
            rad = rad - lg['sb'] * sec * vert
        s = d2 - rad
        # the top: a sloped cut, a ragged skyline (tilted plane + noise), one side lower
        ox = (X - c.cx) * math.cos(c.ta) + (Z - c.cz) * math.sin(c.ta)
        topy = c.top + ox * c.tilt - c.cut * (ox > 0)   # (a sloped cut and a step down on one side)
        rag = ((lat_noise((nx, 1, nz), 9, rng) - .5) * 16).astype(np.float32)
        topy = topy + rag + ((lat_noise((nx, 1, nz), 30, rng) - .5) * 22).astype(np.float32)
        s = np.maximum(s, (Y - topy) * .8)
        s = np.maximum(s, -(Y + 24))
        # vertical joints: clefts through the outer shell
        for j in c.joints:
            tj = np.array([math.cos(j['a']), math.sin(j['a'])]); nj = np.array([-tj[1], tj[0]])
            uu = x * tj[0] + z * tj[1]; vv = x * nj[0] + z * nj[1]
            open_ = (.5 + .5 * SMOOTH(j['y0'], j['y0'] + .6 * (c.top - j['y0'] + 1), Y)) * j['open'] + .35
            w = j['w'] * open_
            wob = (n1 - .5) * 2.4
            cl = np.maximum(np.abs(vv + wob) - w * .5, c.r * j['depth'] - uu)
            cl = np.maximum(cl, np.maximum(j['y0'] - Y, Y - j['y1']) + 0)
            s = np.maximum(s, -cl)
        S = np.minimum(S, s)
    S = S + ((n2 - .5) * .7).astype(np.float32)
    S[0, :, :] = S[-1, :, :] = S[:, :, 0] = S[:, :, -1] = 1e3
    S[:, 0, :] = np.maximum(S[:, 0, :], 1.0)
    np.save(os.path.join(CACHE, f'{name}-hard.npy'), np.stack([cols[0].hard, cols[0].ro]))
    return S, (xs, ys, zs), cols, rng


def mesh_sdf(S, ax):
    xs, ys, zs = ax
    v, f, n, _ = measure.marching_cubes(S, 0.0, spacing=(DX, DX, DX), allow_degenerate=False)
    v = v + np.array([xs[0], ys[0], zs[0]])
    return v.astype(np.float32), f.astype(np.int32)


def vnoise(p, scale, seed=1):
    """Smooth 3D noise at points p (n,3) in [0,1] (a wrapped 48^3 lattice, trilinear)."""
    rng = np.random.default_rng(seed); lat = rng.random((48, 48, 48)).astype(np.float32)
    q = (p / scale).T % 48
    return ndimage.map_coordinates(lat, q, order=1, mode='wrap')


def shade(v, nrm, S, ax, hard_y, H0, seed):
    """Vertex colours (sRGB 0..1) with the SDF's ambient occlusion baked in."""
    xs, ys, zs = ax
    to_idx = lambda p: np.stack([(p[:, 0] - xs[0]) / DX, (p[:, 1] - ys[0]) / DX, (p[:, 2] - zs[0]) / DX])
    ao = np.zeros(len(v))
    for k, (step, wgt) in enumerate(((2.5, .5), (6., .3), (14., .2))):
        q = v + nrm * step
        d = ndimage.map_coordinates(S, to_idx(q), order=1, mode='nearest')
        ao += wgt * np.clip(d / step, 0, 1)
    ao = np.clip(ao, 0, 1) ** 1.3
    SAND = np.array([.725, .54, .385]); GRANITE = np.array([.604, .584, .549]); PALE = np.array([.83, .68, .53]); DARK = np.array([.56, .4, .28])
    MOSS = np.array([.33, .38, .25]); CANOPY = np.array([.18, .29, .2]); GREY = np.array([.49, .47, .44])
    y = v[:, 1]; yr = np.clip(y / H0, 0, 1.1)
    # hardness at the vertex: the first column's (the bundle shares nothing finer: the tone is a wash)
    hard = np.interp(y + 6 * vnoise(v, 40, seed + 1), ys, hard_y)
    base = SAND * (1 - .42) + GRANITE * .42
    col = base + (PALE - base) * (hard[:, None] * .75) + (DARK - base) * ((1 - hard[:, None]) * .35)
    col = col * (.93 + .14 * vnoise(v, 4.0, seed + 2))[:, None]
    # grey streaks down the joints (stretched in y)
    st = vnoise(v * np.array([1, .09, 1]), 5.0, seed + 3)
    col = col + (GREY - col) * (np.clip((st - .6) * 3.5, 0, .55) * (1 - np.abs(nrm[:, 1])))[:, None]
    # moss on the flats and the upper faces; the canopy on the tops; damp at the foot
    flat = np.clip((nrm[:, 1] - .55) * 3, 0, 1)
    col = col + (MOSS - col) * (np.clip(vnoise(v, 7, seed + 4) - .62, 0, 1) * 2.4 * (.25 + yr * .9) * (1 - np.abs(nrm[:, 1]) * .5))[:, None]
    col = col + (MOSS - col) * (flat * .6)[:, None]
    col = col + (CANOPY - col) * (np.clip((nrm[:, 1] - .8) * 5, 0, 1) * np.clip((y - H0 * .08) / 8, 0, 1) * .55)[:, None]
    foot = np.clip(1 - y / (.3 * H0), 0, 1)
    col = col + (DARK * .8 - col) * (foot * .5)[:, None]
    col = col + (MOSS - col) * (np.clip(.12 - y / H0, 0, .12) * 5)[:, None]
    under = np.clip(-nrm[:, 1] * 1.2, 0, 1)
    col = col * (1 - .35 * under)[:, None]
    col = col * (.22 + .78 * ao)[:, None]
    return np.clip(col, 0, 1), ao


def normals(v, f):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    n = np.zeros_like(v)
    for k in range(3): np.add.at(n, f[:, k], fn)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def sockets(v, f, H0, rng, count=110):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); area = np.linalg.norm(fn, axis=1) / 2
    nn = fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
    c = (v[f[:, 0]] + v[f[:, 1]] + v[f[:, 2]]) / 3
    ok = (nn[:, 1] > .88) & (c[:, 1] > 25)
    idx = np.where(ok)[0]
    if not len(idx): return []
    w = area[idx] / area[idx].sum(); out = []
    for i in rng.choice(idx, size=min(len(idx), count * 6), p=w, replace=True):
        p = c[i]
        if all(np.linalg.norm(p - q[:3]) > 5.5 for q in out): out.append(np.array([p[0], p[1], p[2], 1.0 if p[1] > .86 * H0 else 0.0]))
        if len(out) >= count: break
    return out


def b64(a): return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()


def main():
    os.makedirs(CACHE, exist_ok=True)
    only = [a for a in sys.argv[1:] if not a.startswith('-')]
    for spec in ARCH:
        if only and spec[0] not in only: continue
        name, r0, H0, ncol, hero, seed, lod0 = spec
        raw = os.path.join(CACHE, f'{name}-raw.npz')
        S, ax, cols, rng = build_sdf(spec)
        v, f = mesh_sdf(S, ax)
        print(f'{name}: sdf {S.shape}, marching cubes {len(f)} tris', flush=True)
        np.savez(raw, v=v, f=f)
        np.save(os.path.join(CACHE, f'{name}-sdf.npy'), S.astype(np.float16))
        json.dump({'ax': [ax[0][0], ax[1][0], ax[2][0]], 'dx': DX}, open(os.path.join(CACHE, f'{name}-sdf.json'), 'w'))
        want = [max(300, int(lod0 * r)) for r in LOD_RATIO]
        py = os.environ.get('BLENDER_PY', 'python3')
        subprocess.check_call([py, os.path.join(ROOT, 'tools', 'blender', 'longvalley', 'pillars.py'), raw, CACHE, name, *map(str, want)])
    # (second pass: shade, pack)
    out = {'format': 'bikefree-pillars-1', 'positionScale': 50, 'note': 'Long Valley hero pillars (tools/longvalley/pillar_sdf.py, tools/blender/longvalley/pillars.py)', 'assets': {}}
    path = os.path.join(ROOT, 'models', 'longvalley', 'pillars.json')
    if only and os.path.exists(path): out = json.load(open(path))
    for spec in ARCH:
        name, r0, H0, ncol, hero, seed, lod0 = spec
        if only and name not in only: continue
        S = np.load(os.path.join(CACHE, f'{name}-sdf.npy')).astype(np.float32); meta = json.load(open(os.path.join(CACHE, f'{name}-sdf.json')))
        ax = ([meta['ax'][0] + i * DX for i in range(S.shape[0])], [meta['ax'][1] + i * DX for i in range(S.shape[1])], [meta['ax'][2] + i * DX for i in range(S.shape[2])])
        ax = tuple(np.array(a) for a in ax)
        hard = np.load(os.path.join(CACHE, f'{name}-hard.npy'))[0]
        asset = {'r': r0, 'h': H0, 'hero': hero, 'lods': []}
        for k in range(3):
            d = np.load(os.path.join(CACHE, f'{name}-lod{k}.npz')); v, f = d['v'], d['f']
            nrm = normals(v, f)
            col, ao = shade(v, nrm, S, ax, hard, H0, seed)
            lim = 32767 / 50
            assert np.abs(v).max() < lim, f'{name} past ±{lim:.0f} m'
            asset['lods'].append({'tris': int(len(f)), 'position': b64(np.round(v * 50).astype(np.int16)), 'normal': b64(np.round(nrm * 127).astype(np.int8)),
                                  'color': b64(np.round(col * 255).astype(np.uint8)), 'index': b64(f.astype(np.uint16 if len(v) < 65536 else np.uint32)), 'index32': bool(len(v) >= 65536)})
            if k == 0:
                sk = sockets(v, f, H0, np.random.default_rng(seed + 5))
                asset['sockets'] = b64(np.round(np.array([[s[0], s[1], s[2]] for s in sk]) * 50).astype(np.int16)) if sk else ''
                asset['socketKind'] = b64(np.array([int(s[3]) for s in sk], np.uint8)) if sk else ''
                asset['nSockets'] = len(sk)
            print(f'  {name} lod{k}: {len(f)} tris, {len(v)} verts')
        out['assets'][name] = asset
    json.dump(out, open(path, 'w'), separators=(',', ':'))
    print('wrote', path, f'{os.path.getsize(path) / 1e6:.2f} MB')


if __name__ == '__main__':
    main()
