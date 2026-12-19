"""Old Somei-Yoshino cherries in full flower, and the sheet of blossom they wear. [tokyo's park, 19 Dec 2026]
(owner: "the pink flowering trees are not high quality", then "Focus on the portion riding through the park")

    python3.11 tools/blender/nippon/tokyo_sakura.py sheet     → models/nippon/sakura-bloom.webp (1024², four sprays modelled flower by flower and path-traced, with alpha)
    python3.11 tools/blender/nippon/tokyo_sakura.py           → models/nippon/sakura.json (three trees, three levels of detail each)

A tree: a short leaning trunk, black and ringed; four to six great limbs going out low and nearly level, higher over the road (+X) and drooping on the other side (−X), each
branching three times; along all the thin wood, cards of blossom. Axes are three.js's (Y up). Drawn by js/world/toolbox/vegetation/sakura-grove.js.
"""
import base64, json, math, os, random, struct, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); tau = math.tau
add = lambda a, b, k=1: [a[i] + b[i] * k for i in range(3)]; sub = lambda a, b: [a[i] - b[i] for i in range(3)]; dot = lambda a, b: sum(x * y for x, y in zip(a, b)); cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def unit(a): l = math.sqrt(dot(a, a)) or 1; return [x / l for x in a]


# ------------------------------------------------------------------------------------------------ the tree
def grow(seed, reach, low, lean):
    """→ limbs [(level, [points], [radii])], blossom spots [(point, outward, level)]"""
    R = random.Random(seed); limbs, spots = [], []; H0 = R.uniform(1.5, 1.9)
    def limb(p, d, L, r, lv, side=0):
        n = max(3, int(L / (.5 if lv < 2 else .32))); pts, rad = [p], [r]; q, v = p, unit(d); w = R.uniform(0, tau)
        for i in range(n):
            t = (i + 1) / n; roadward = max(0, q[0]) / reach
            want = 3.6 + 3.2 * min(1, roadward * 1.9) if q[0] > 0 else low + 1.5      # (over the road the crown keeps its height, over the bank it may hang)
            g = [0, (-.16 if lv else -.02) * t + ((.34 if q[0] > 1.5 else .16) if q[1] < want else -.07), 0] if lv else [0, .0, 0]
            kink = .2 if lv else .12; v = unit([v[0] + R.uniform(-kink, kink) + .05 * math.cos(w + i), v[1] + g[1] + R.uniform(-kink, kink) * .6, v[2] + R.uniform(-kink, kink) + .05 * math.sin(w + i)]); q = add(q, v, L / n); pts.append(q); rad.append(r * (1 - .72 * t) if lv else r * (1 - .25 * t))
        limbs.append((lv, pts, rad))
        if lv >= 2: spots.extend((add(pts[i], [R.uniform(-.1, .1) for _ in range(3)]), v, lv) for i in range(1, len(pts)))
        elif lv == 1: spots.extend((pts[i], v, lv) for i in range(int(len(pts) * .45), len(pts)))
        if lv == 3: return
        kids = {0: 0, 1: max(5, int(L / .62)), 2: max(3, int(L / .42))}[lv]
        for k in range(kids):
            t = (.24 if lv == 1 else .16) + (.76 if lv == 1 else .8) * (k + R.random() * .7) / kids; i = min(len(pts) - 2, int(t * (len(pts) - 1))); a = unit(sub(pts[i + 1], pts[i])); s = unit(cross(a, [0, 1, 0])); u = cross(s, a); ph = (1 if (k % 2) else -1) * R.uniform(.75, 1.25); up = R.uniform(-.35, .85)
            limb(pts[i], add(add([x * math.cos(ph) for x in a], s, math.sin(ph)), u, up * .5), L * (1 - .55 * t) * R.uniform(.42, .62) if lv == 1 else R.uniform(.5, 1.05), rad[i] * R.uniform(.42, .6), lv + 1)
    trunk = [0, 0, 0]; limb(trunk, [lean, 1, R.uniform(-.1, .1)], H0, .34, 0); top, rt = limbs[0][1][-1], limbs[0][2][-1]; n = R.choice((5, 6)); a0 = R.uniform(-.25, .25)
    for k in range(n):
        a = a0 + k / n * tau + R.uniform(-.2, .2); c = math.cos(a); L = reach * (.94 if c > .3 else .9) * R.uniform(.86, 1.04); limb(add(top, [0, -R.uniform(0, .3), 0]), [c, R.uniform(1.0, 1.35) if c > .3 else R.uniform(.5, .85), math.sin(a)], L, rt * R.uniform(.52, .72), 1)
    limb(top, [lean * .6, 1.5, 0], 3.6, rt * .5, 1)
    # the road's own room: nothing hangs into it, nor into the faces on the pavement
    clear = lambda p: p[1] > (5.5 if p[0] > 3.4 else 3.3 if p[0] > 1.2 else 1.5)
    cut = []
    for lv, pts, rad in limbs:
        n = next((i for i, p in enumerate(pts) if lv and i and not (clear(p) or p[0] <= 3.4 and p[1] > 1.9)), len(pts))
        if n > 1: cut.append((lv, pts[:n], rad[:n]))
    return cut, [s for s in spots if clear(s[0])]


def tube(out, pts, rad, seg, col):
    b = len(out['p']); f = None
    for i, (p, r) in enumerate(zip(pts, rad)):
        a = unit(sub(pts[min(i + 1, len(pts) - 1)], pts[max(i - 1, 0)])); s = unit(cross(a, f or ([0, 0, 1] if abs(a[2]) < .9 else [1, 0, 0]))); f = cross(s, a) if f else cross(s, a); u = cross(a, s)
        for j in range(seg): t = j / seg * tau; n = add([x * math.cos(t) for x in s], u, math.sin(t)); flare = 1 + (.55 * max(0, 1 - i / 1.5) * (.7 + .3 * math.cos(3 * t)) if pts[0] == [0, 0, 0] and i < 2 else 0); out['p'].append(add(p, n, r * flare)); out['n'].append(n); out['c'].append(col(p)); out['u'].append((j / seg, i * .3)); out['k'].append(0)
    for i in range(len(pts) - 1):
        for j in range(seg): A, B, C, D = b + i * seg + j, b + i * seg + (j + 1) % seg, b + (i + 1) * seg + (j + 1) % seg, b + (i + 1) * seg + j; out['i'] += [A, B, C, A, C, D] if dot(cross(sub(out['p'][B], out['p'][A]), sub(out['p'][C], out['p'][A])), out['n'][A]) > 0 else [A, C, B, A, D, C]


def card(out, R, p, size, centre, rr):
    """a spray of blossom: a square of the sheet, turned any way but edge-on to the crown's outside; lit as part of a round crown"""
    o = unit([p[0] - centre[0], (p[1] - centre[1]) * 1.5, p[2] - centre[2]]); d = unit([o[0] + R.uniform(-.9, .9), o[1] + R.uniform(-.9, .9), o[2] + R.uniform(-.9, .9)]); s = unit(cross(d, [R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)])); u = cross(s, d); c = R.randrange(4); fx = R.random() < .5
    depth = min(1, math.sqrt(sum(((p[i] - centre[i]) / rr[i]) ** 2 for i in range(3)))); sh = .62 + .38 * depth ** 1.5; warm = R.uniform(-1, 1); col = (min(1, .985 + .015 * warm), min(1, .93 + .04 * warm - .03 * (1 - depth)), min(1, .945 + .025 * warm)); b = len(out['p']); n = unit([o[0], o[1] + .25, o[2]])
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): out['p'].append(add(add(p, s, i * size / 2), u, j * size / 2)); out['n'].append(n); out['c'].append([x * sh for x in col]); U = (i + 1) / 2; U = 1 - U if fx else U; out['u'].append(((c % 2 + .015 + .97 * U) / 2, (c // 2 + .015 + .97 * (1 - (j + 1) / 2)) / 2)); out['k'].append(1)
    out['i'] += [b, b + 1, b + 2, b, b + 2, b + 3]


BARK = [(.2, .165, .155), (.245, .2, .185), (.165, .14, .135)]
def lods(seed, reach, low, lean):
    limbs, spots = grow(seed, reach, low, lean); R = random.Random(seed * 7 + 1); xs = [s[0] for s in spots]; lo, hi = [min(p[i] for p in xs) for i in range(3)], [max(p[i] for p in xs) for i in range(3)]; ce = [(a + b) / 2 for a, b in zip(lo, hi)]; ce[1] = lo[1] + (hi[1] - lo[1]) * .35; rr = [(b - a) / 2 for a, b in zip(lo, hi)]; out = []
    for L, (n, size, segs) in enumerate(((2700, .74, (10, 7, 4, 3)), (640, 1.5, (6, 4, 3, 0)), (96, 3.5, (4, 3, 0, 0)))):
        m = {k: [] for k in 'pncuki'}
        for lv, pts, rad in limbs:
            if not segs[lv]: continue
            st = (1, 2, 4)[L] if lv else 1; q = pts[::st] + ([pts[-1]] if (len(pts) - 1) % st else []); r = rad[::st] + ([rad[-1]] if (len(pts) - 1) % st else []); tube(m, q, r, segs[lv], lambda p, c=BARK[R.randrange(3)]: c)
        # spread: pick spots far apart first, so the crown is even
        S = spots[:]; R.shuffle(S); got, cell = [], {}; g = (.2, .62, 1.75)[L]
        for tight in (1.0, .7, .45, .25, 0):
            for s in S:
                if len(got) >= n: break
                p = s[0]; k = tuple(int(math.floor(x / g)) for x in p); near = any(math.dist(p, q) < g * tight for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) for q in cell.get((k[0] + a, k[1] + b, k[2] + c), ())) if tight else False
                if not near: cell.setdefault(k, []).append(p); got.append(add(p, [R.uniform(-.16, .16) * size, R.uniform(-.2, .1) * size, R.uniform(-.16, .16) * size]))
        for p in got: card(m, R, p, size * R.uniform(.78, 1.2), ce, rr)
        out.append(m)
    return out, lo, hi


def pack(m):
    S = 1000 if max(abs(c) for p in m['p'] for c in p) < 32 else 400; b = lambda f, xs: base64.b64encode(struct.pack(f'<{len(xs)}{f}', *xs)).decode()
    return {'s': S, 'n': len(m['p']), 'p': b('h', [round(c * S) for p in m['p'] for c in (*p, 0)]), 'm': b('b', [round(c * 127) for p in m['n'] for c in (*p, 0)]), 'c': b('B', [max(0, min(255, round(c * 255))) for p, k in zip(m['c'], m['k']) for c in (*p, k)]), 'u': b('H', [max(0, min(65535, round(c * 65535))) for p, k in zip(m['u'], m['k']) for c in ((p[0], p[1]) if k else (p[0], p[1] / 8))]), 'i': b('H', m['i'])}


def trees():
    out = {}
    for name, a in (('a', (11, 8.8, .9, .16)), ('b', (23, 8.4, 1.0, -.12)), ('c', (42, 8.8, .8, .24))):
        ls, lo, hi = lods(*a); assert all(len(m['p']) < 65536 for m in ls); out[name] = [pack(m) for m in ls]; print(name, [len(m['i']) // 3 for m in ls], 'tris', [round(h - l, 1) for l, h in zip(lo, hi)], 'm, lowest flower', round(lo[1], 1))
    F = os.path.join(ROOT, 'models/nippon/sakura.json'); json.dump({'format': 'bikefree-sakura-1', 'note': 'tools/blender/nippon/tokyo_sakura.py', 'sheet': 'models/nippon/sakura-bloom.webp', 'trees': out}, open(F, 'w'), separators=(',', ':')); print(os.path.getsize(F) // 1024, 'KB')


# ------------------------------------------------------------------------------------------------ the sheet
def sheet():
    import bpy, numpy as np, cv2
    from mathutils import Vector, Matrix
    TMP = os.path.join(tempfile.gettempdir(), 'sakura'); os.makedirs(TMP, exist_ok=True); cells = []
    lin = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)
    for c in range(4):
        bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; R = random.Random(50 + c)
        def mat(col, emit=0, trans=0):
            m = bpy.data.materials.new('m'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = .65; b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = emit
            return m
        PET = [mat(h, .16) for h in ('#fbe3ea', '#f9d7e2', '#fdeef2', '#f6c8d8')]; RED, YEL, TWIG, BUD = mat('#b23a5c'), mat('#f0d070', .2), mat('#4a3430'), mat('#e0668f')
        def obj(V, F, m, M): me = bpy.data.meshes.new('x'); me.from_pydata(V, [], F); me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new('x', me); o.matrix_world = M; s.collection.objects.link(o)
        # one petal: notched, cupped
        P, F = [], []; nu, nv = 5, 6
        for j in range(nv + 1):
            v = j / nv; w = .46 * math.sin(math.pi * min(1, v * .92 + .04)) ** .7
            for i in range(nu + 1): u = i / nu * 2 - 1; y = v - (.13 * (1 - abs(u)) if j == nv else 0); P.append((u * w, y, .22 * v * v + .12 * u * u * v))
        F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        ball = [(math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b)) for b in [k / 5 * math.pi for k in range(6)] for a in [q / 7 * tau for q in range(7)]]; BF = [(k * 7 + q, k * 7 + (q + 1) % 7, (k + 1) * 7 + (q + 1) % 7, (k + 1) * 7 + q) for k in range(5) for q in range(7)]
        def flower(p, d, r):
            Q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); A = Matrix.Translation(p) @ Q @ Matrix.Rotation(R.uniform(0, tau), 4, 'Z'); m = R.choice(PET)
            for k in range(5): obj(P, F, m, A @ Matrix.Rotation(k / 5 * tau, 4, 'Z') @ Matrix.Rotation(R.uniform(-.1, .18), 4, 'X') @ Matrix.Scale(r, 4))
            obj(ball, BF, RED, A @ Matrix.Translation((0, 0, .02 * r)) @ Matrix.Scale(r * .13, 4))
            for k in range(9): a = k / 9 * tau + .3; l = R.uniform(.25, .42) * r; obj(ball, BF, YEL, A @ Matrix.Translation((math.cos(a) * l * .8, math.sin(a) * l * .8, l * .85)) @ Matrix.Scale(r * .045, 4))
        # two or three twigs crossing the square, umbels along them; the corners stay clear
        for t in range(6):
            a = R.uniform(0, .5) + t * .55; off = R.uniform(-.34, .34); pts = [Vector((math.cos(a) * q - math.sin(a) * (off + .1 * math.sin(q * 4)), math.sin(a) * q + math.cos(a) * (off + .1 * math.sin(q * 4)), -.12 + .05 * t)) for q in [i / 12 * 1.5 - .75 for i in range(13)]]
            for p, q in zip(pts, pts[1:]): d = q - p; obj([(x * .011, y * .011, z * d.length) for z in (0, 1) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))], [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], TWIG, Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())
            for p in pts[1:-1]:
                for _ in range(R.randint(5, 8)):
                    d = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(.1, 1.5))).normalized(); q = p + d * R.uniform(.08, .2)
                    if q.x ** 2 + q.y ** 2 > .72: continue
                    flower(q, (d + Vector((0, 0, .7))).normalized(), R.uniform(.062, .082))
                for _ in range(1): d = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(.2, 1))).normalized(); q = p + d * .14; obj(ball, BF, BUD, Matrix.Translation(q) @ Matrix.Scale(.022, 4))
        cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 1.72; o = bpy.data.objects.new('c', cd); o.location = (0, 0, 4); s.collection.objects.link(o); s.camera = o
        w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, .97, .98, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
        l = bpy.data.lights.new('l', 'SUN'); l.energy = 1.6; l.angle = .5; o = bpy.data.objects.new('l', l); o.rotation_euler = (.5, .35, 0); s.collection.objects.link(o)
        s.render.engine = 'CYCLES'; s.cycles.samples = 48; s.cycles.use_denoising = True; s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = 512; s.view_settings.view_transform = 'Standard'; s.view_settings.exposure = -.35; s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = f'{TMP}/s{c}.png'; bpy.ops.render.render(write_still=True); cells.append(cv2.imread(f'{TMP}/s{c}.png', -1)); print('spray', c, flush=True)
    im = np.zeros((1024, 1024, 4), np.uint8)
    for c, q in enumerate(cells): im[c // 2 * 512:c // 2 * 512 + 512, c % 2 * 512:c % 2 * 512 + 512] = q
    # the colour runs on under the clear parts, so no dark rim comes in with the smaller copies
    a = im[..., 3:].astype(np.float32) / 255; rgb = im[..., :3].astype(np.float32) * a; fill, wt = rgb.copy(), a.copy()
    for k in (5, 15, 41, 121): b, v = cv2.blur(rgb, (k, k)), cv2.blur(a, (k, k))[..., None]; take = wt[..., 0] < .5; ok = take & (v[..., 0] > .002); fill[ok] = (b / np.maximum(v, 1e-4))[ok]; wt[ok] = 1
    im[..., :3] = np.where(a > .5, im[..., :3], np.clip(fill, 0, 255)).astype(np.uint8)
    cv2.imwrite(os.path.join(ROOT, 'models/nippon/sakura-bloom.webp'), im, [cv2.IMWRITE_WEBP_QUALITY, 88]); print('cover', round(float((im[..., 3] > 128).mean()), 2))


if __name__ == '__main__': sheet() if 'sheet' in sys.argv else trees()
