#!/usr/bin/env python3
"""Take the peg people out of the placed models and write down where they stood, so the game's own figures stand there. [people v2, 19 Dec 2026] (owner: "People built into scenery", every map)

    python3.11 tools/people/lift_people.py [--dry]         models/<kit>/*.json: their triangles gone, `people` added to the asset: [x, y, z, degrees, 's' standing | 'c' a seat] (three.js axes, metres)

The builders still call person(): each is run here with that call watched, which gives the very corners a peg is made of; only triangles made wholly of such corners go. Run it after a kit is built
again (a model that has its `people` already is left alone; js/world/toolbox/life/scene-people.js draws them). Needs bpy (Blender's Python), as the builders do.
"""
import base64, glob, importlib, inspect, json, math, os, re, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); B = os.path.join(ROOT, 'tools/blender'); DRY = '--dry' in sys.argv; sys.argv = sys.argv[:1]
MODULES = {'alpen': ['alpen/alpen'], 'andes': ['andes/salar'], 'aotearoa': ['aotearoa/aotearoa'], 'austral': ['austral/austral'], 'colombia': ['colombia/colombia'], 'ellada': ['ellada/attiki'], 'icone': ['icone/icone', 'alpen/alpen'], 'kaap': ['kaap/chapdrive', 'kaap/kaap'], 'maghreb': ['maghreb/maghreb'], 'nippon': ['nippon/nippon'], 'southern': ['southern/southern']}
GATHER = {'asado', 'picnic', 'hanami', 'fotos', 'mercado', 'salineros', 'campamento', 'speelplek', 'deck', 'fin', 'correo', 'cerveceria'}; VIEW = {'mirador', 'boardwalk', 'catamaran'}
RIDE = {'kutsche': 0, 'coche': 90, 'willys': 90, 'caballos': 0, 'trem': 90, 'donkiekar': 90, 'caleche': 90, 'jinrikisha': 180, 'yakata': 180, 'speelplek': None}      # who sits, and which way they look (degrees, three.js yaw)
LEAVE = {'alphorn'}                                                                     # (it is blown by its peg: the horn would float)
for d in sorted(glob.glob(os.path.join(B, '*'))) + [B]: sys.path.append(d)
LOG = None
def verts(M): return [tuple(map(float, v)) for v in (M.v if hasattr(M, 'v') else M.P)]
def watch(mod):
    f = mod.person
    if getattr(f, 'seen', 0): return
    sig = inspect.signature(f)
    def g(*a, **k):
        global LOG
        M = a[0]; n = len(M.v if hasattr(M, 'v') else M.P); deep, LOG_ = LOG, LOG; r = f(*a, **k); b = sig.bind(*a, **k); b.apply_defaults(); q = b.arguments
        if LOG is not None and not any(x[0] <= n and x[1] >= n + 1 and x[2] is M for x in LOG): LOG.append((n, len(M.v if hasattr(M, 'v') else M.P), M, float(q['x']), float(q['y']), float(q.get('z', 0) or 0), q.get('a'), q.get('sit'), q.get('pose')))
        return r
    g.seen = 1; g.__signature__ = sig; mod.person = g
def run(fn, lod):
    global LOG
    LOG = []
    try: M = fn(lod)
    except TypeError: LOG = []; M = fn(lod, *[None] * 0)
    if isinstance(M, tuple): M = M[0]
    L, LOG = LOG, None; V = verts(M); return V, [x for x in L if x[2] is M and x[1] <= len(V)], L
total = [0, 0]; seen = {}
for kit, mods in MODULES.items():
    ms, HAS = [], {}
    for m in mods: M_ = importlib.import_module(os.path.basename(m)); ms.append(M_)
    for M_ in list(sys.modules.values()):
        if getattr(M_, '__file__', None) and B in str(M_.__file__) and callable(getattr(M_, 'person', None)): watch(M_)
    for F in sorted(glob.glob(os.path.join(ROOT, f'models/{kit}/*.json'))):
        try: d = json.load(open(F))
        except ValueError: continue
        A = d.get('assets') or {}; changed = 0
        for key in list(A):
            m = re.match(r'^([a-z]+)_([a-z0-9]+)(?:-lod(\d))?$', key)
            if not m or 'people' in A.get(f'{m[1]}_{m[2]}', {}) and not m[3] and 0: continue
            name, lod = m[2], int(m[3] or 0); fn = next((getattr(M_, name) for M_ in ms if callable(getattr(M_, name, None))), None)
            if not fn or name in LEAVE or f'{m[1]}_{name}' in d.get('lifted', []): continue
            if (name, 0) not in HAS:                                                                             # (does this builder, or one it leans on, put a person in?)
                try: HAS[name, 0] = bool(run(fn, 0)[1])
                except Exception as e: HAS[name, 0] = False; print('! not run:', os.path.basename(F), key, type(e).__name__, str(e)[:80])
            if not HAS[name, 0]: continue
            g = A[key]; n = g['triangles']; S = d.get('positionScale', 50); P = np.frombuffer(base64.b64decode(g['position']), '<i2').reshape(n, 3, 3); best = None
            for lv in [lod] + [x for x in (2, 1, 0) if x != lod and lod]:                                        # (a kit's second level is another kit's third)
                try: V, L, every = run(fn, lv)
                except Exception as e: print('!', os.path.basename(F), key, type(e).__name__, e); continue
                corner, foot = set(), set()
                for a, b, *_ in L:
                    for x, y, z in V[a:b]:
                        q = (x * S, z * S, -y * S); corner |= {(i, j, k) for i in {math.floor(q[0] + .01), math.ceil(q[0] - .01)} for j in {math.floor(q[1] + .01), math.ceil(q[1] - .01)} for k in {math.floor(q[2] + .01), math.ceil(q[2] - .01)}}
                        if z < .02: foot |= {(i, k) for i in {math.floor(q[0] + .01), math.ceil(q[0] - .01)} for k in {math.floor(q[2] + .01), math.ceil(q[2] - .01)}}   # (the builders draw what stands on the ground down into it)
                gone = np.array([all(tuple(int(c) for c in v) in corner or v[1] <= 0 and (int(v[0]), int(v[2])) in foot for v in t) for t in P])
                if L and (best is None or gone.sum() > best[0].sum()): best = (gone, L)
                if best and best[0].any(): break
            if not best: continue
            gone, L = best
            if name == 'jinrikisha': Q = P / S; gone |= ((np.hypot(Q[..., 0], Q[..., 2] + 2) < .42) & (Q[..., 1] > 1.9) & (Q[..., 1] < 2.2)).all(1)   # (the runner's hat, built beside him)
            if lod and gone.sum() < 4 * len(L):                                                                  # (thinned out by the kit's own tool: whatever stands wholly in a peg's place)
                Q = P / S; gone = np.zeros(n, bool)
                for x in L: px, pz, py = x[3], -x[4], x[5]; gone |= ((np.hypot(Q[..., 0] - px, Q[..., 2] - pz) < .36) & (Q[..., 1] > py - .06) & (Q[..., 1] < py + 2.05)).all(1)
                print('  by place:', os.path.basename(F), key, int(gone.sum()))
            if not lod:
                base = re.sub(r'(?<=.{4})[bcd]$', '', name); names = [(x[3], x[4]) for x in L]; cx, cy = sum(p[0] for p in names) / len(names), sum(p[1] for p in names) / len(names); out = []
                for a, b, M, x, y, z, ang, sit, pose in L:
                    if pose == 'lie': continue
                    if ang is not None: yaw = math.degrees(float(ang)) - 180                                                   # (salar.py: v is forward: heading a turns +Y)
                    elif base in RIDE and RIDE[base] is not None: yaw = RIDE[base]
                    elif name in GATHER and len(L) > 1: yaw = math.degrees(math.atan2(cx - x, -(cy - y)))
                    elif name in VIEW: yaw = 180 if y > 0 else 0
                    elif name == 'chaya': yaw = 180
                    else: yaw = 0 if y > 1.2 else 180                                                                        # a stall's front is +Y (three: −z): its keeper looks out, its customers in
                    seat = sit or z < -.2 or base in RIDE and name != 'caballos' and z > .1; h = 0 if z < -.2 else z - .4 if name == 'hanami' else z - .25 if name.startswith('willys') else z   # (a figure sits 45 cm over its own foot: on the ground that is 40 too high)
                    out.append([round(x, 2), round(h, 2), round(-y, 2), round(yaw % 360), 'c' if seat else 's'])
                g['people'] = out; seen[f'{m[1]}_{name}'] = len(out); total[0] += len(out)
            for k, v in list(g.items()):
                if isinstance(v, str) and k != 'people':
                    raw = np.frombuffer(base64.b64decode(v), np.uint8)
                    if len(raw) % n == 0: g[k] = base64.b64encode(raw.reshape(n, -1)[~gone].tobytes()).decode()
            g['triangles'] = int((~gone).sum()); total[1] += int(gone.sum()); changed += 1; d.setdefault('_l', set()).add(f'{m[1]}_{name}'); print(f'{os.path.basename(F):18s} {key:22s} {len(L)} people, {int(gone.sum())} of {n} triangles')
        if changed:
            d['lifted'] = sorted(set(d.get('lifted', [])) | d.pop('_l'))
            if not DRY: json.dump(d, open(F, 'w'), separators=(',', ':'), ensure_ascii=False)
print(total, seen)
