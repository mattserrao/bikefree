"""Backs for the faces a rider can see from behind. [route QC, 20 Dec 2026]

The game draws buildings and placed models one-sided (kit-place.js, old-town.js, homes.js). Where a model has a slot, an open
sheet or an overhang without an underside, the rider looks at the back of a face, which isn't drawn: the sky or the land shows
through. Seen at Chicamocha: the town houses' roofs sat 0.3 m over their walls with nothing between, and a fruit stand's awning
vanished from below. This finds those faces and gives each a back (the same triangle turned round, its normal reversed, in the
shade a little darker), so a slot shows the dark inside of a roof and an awning has an underside.

Which faces: rays come at the model from 16 bearings and 7 slopes (60 degrees down to 60 degrees up), 15 cm apart, starting
on the ground outside the model's plan (no ray starts inside the house or under the ground). A face that those rays meet first,
from behind, at least twice, gets a back. Faces nobody can see from behind stay as they are.

    python3 tools/qc/two_sided.py models/colombia/chicamocha.json [names…] [--dry]     a route kit (bikefree-scenery-1)
    python3 tools/qc/two_sided.py models/town/town-co.json [--dry]                      a town or homes kit (bikefree-town-1: lods)
The writers call it on every model they write (town.write, homelib.write, kitlib.export), so a rebuilt kit keeps its backs;
running it on a kit that has them already adds nothing (a face with its back is no longer seen from behind)."""
import base64, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roof_check as R

SHADE, STEP, LEAST = .72, .15, 2
import re
# (rocks, plants, animals and vehicles: closed or half sunk, nobody sees into them; a rock's open foot under the ground would only cost triangles)
SKIP = re.compile(r'(rock|roca|pena|stone|boulder|cliff|tree|arbol|palm|cactus|bush|shrub|grass|flower|fern|leaf|crown|vaca|cow|cabra|goat|oveja|sheep|horse|caballo|burro|dog|perro|bird|llama|alpaca|cattle|yak|camel|auto|coche|car|camion|camioneta|truck|bus|chiva|moto|taxi|van|jeep|bakkie|ute|kombi|tractor|renault)', re.I)

def seen_behind(T, N, step=STEP, least=LEAST):
    """which triangles (n, 3, 3; y up) rays from outside meet first from behind, at least `least` times"""
    if not len(T): return np.zeros(0, bool)
    P = T.reshape(-1, 3); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; r = float(np.linalg.norm(hi - lo)) / 2 + .5
    g0 = (0. if lo[1] < .5 else float(lo[1])) + .08
    w = R.walls_top(T, N); x0, x1, z0, z1 = w[1] if w else (lo[0], hi[0], lo[2], hi[2])
    step = max(step, 2 * r / 500)      # (a big model: at most 500 x 500 rays a direction)
    hits = np.zeros(len(T), np.int32); g = np.arange(-r, r, step); U, V = np.meshgrid(g, g); U, V = U.ravel(), V.ravel()
    for el in (-60, -35, -15, 0, 15, 35, 60):
        for b in range(16):
            a = b * math.pi / 8 + .07; e = math.radians(el); d = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
            sd = np.array([d[2], 0, -d[0]]); sd /= np.linalg.norm(sd); up = np.cross(sd, d)
            O = c + U[:, None] * sd + V[:, None] * up - d * (r + 2)
            if el > 0:      # rising rays start where they leave the ground; none from inside the plan
                k = (g0 - O[:, 1]) / d[1]; O = O + d * k[:, None]
                O = O[~((O[:, 0] > x0 - .3) & (O[:, 0] < x1 + .3) & (O[:, 2] > z0 - .3) & (O[:, 2] < z1 + .3))]
            elif el == 0: O = O[O[:, 1] > g0]
            if not len(O): continue
            tri, t = R.cast(T, O, np.tile(d, (len(O), 1))); ok = tri >= 0
            if el < 0: ok &= (O[:, 1] + d[1] * t) > g0 - .02      # (a falling ray ends at the ground)
            bk = tri[ok][R.cast.back[ok]]; np.add.at(hits, bk, 1)
    return hits >= least

def fix_lod(lod):
    """a town / homes level ({'s','n','p','m','c','k','i'}): backs added in place; returns how many"""
    s, nv = lod['s'], lod['n']; dec = lambda k, t, w: np.frombuffer(base64.b64decode(lod[k]), t).reshape(-1, w)
    p, m, c, k = dec('p', np.int16, 4), dec('m', np.int8, 4), dec('c', np.uint8, 4), dec('k', np.uint8, 4); I = dec('i', np.uint16, 3)
    T = (p[:, :3] / s)[I].astype(np.float32); N = (m[:, :3] / 127)[I].mean(1); pick = seen_behind(T, N)
    if not pick.any(): return 0
    vv = I[pick].ravel(); nn = len(vv)
    if nv + nn >= 65536: return 0
    p2, m2, c2, k2 = p[vv].copy(), -m[vv], c[vv].copy(), k[vv].copy(); m2[:, 3] = 0; c2[:, :3] = (c2[:, :3] * SHADE).astype(np.uint8)
    I2 = (nv + np.arange(nn)).reshape(-1, 3)[:, [0, 2, 1]]
    enc = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
    lod['p'], lod['m'], lod['c'], lod['k'] = enc(np.vstack([p, p2])), enc(np.vstack([m, m2])), enc(np.vstack([c, c2])), enc(np.vstack([k, k2]))
    lod['i'] = enc(np.vstack([I, I2]).astype(np.uint16)); lod['n'] = nv + nn; return int(pick.sum())

def _arrays(a, nv):
    out = {}
    for k, v in a.items():
        if not isinstance(v, str) or k == 'index': continue
        try: raw = base64.b64decode(v, validate=True)
        except Exception: continue
        if nv and len(raw) % nv == 0 and len(raw) // nv in (1, 2, 3, 4, 6, 8): out[k] = (len(raw) // nv, raw)
    return out

def fix_asset(a, scale):
    """a route kit's model (non-indexed position / normal / color / trim / uv …): backs added in place"""
    nv = len(base64.b64decode(a['position'])) // 6
    if a.get('index') or not nv or not a.get('normal'): return 0
    F = _arrays(a, nv); T = (np.frombuffer(F['position'][1], np.int16).reshape(-1, 3, 3) / scale).astype(np.float32)
    N = np.frombuffer(F['normal'][1], np.int8).reshape(-1, 3, 3).mean(1) / 127; pick = seen_behind(T, N)
    if not pick.any(): return 0
    corners = (np.nonzero(pick)[0][:, None] * 3 + np.array([0, 2, 1])).ravel()
    for k, (w, raw) in F.items():
        A = np.frombuffer(raw, np.uint8).reshape(nv, w); add = A[corners].copy()
        if k == 'normal': add = (-add.view(np.int8)).view(np.uint8)
        if k == 'color': add[:, :3] = (add[:, :3] * SHADE).astype(np.uint8)
        a[k] = base64.b64encode(np.vstack([A, add]).tobytes()).decode()
    a['triangles'] = (nv + len(corners)) // 3; return int(pick.sum())

def fix_kit(d, names=()):
    done = {}
    for n, a in d['assets'].items():
        if names and n.split('-lod')[0] not in names: continue
        if 'lods' in a:
            if a.get('cls') == 'farm': continue
            k = [fix_lod(l) for l in a['lods']]
            if any(k): a['triangles'] = [len(base64.b64decode(x['i'])) // 6 for x in a['lods']]; done[n] = sum(k)
        elif 'position' in a and not n.endswith('-glow') and not SKIP.search(n.split('-lod')[0].split('_', 1)[-1]):
            k = fix_asset(a, d.get('positionScale', 1))
            if k: done[n] = k
    return done

if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]; f, names = args[0], args[1:]; d = json.load(open(f)); done = fix_kit(d, names)
    for n, k in done.items(): print(f'{n:28s} +{k} backs')
    print(f'{f}: {len(done)} models, {sum(done.values())} faces given a back')
    if '--dry' not in sys.argv and done: json.dump(d, open(f, 'w'), separators=(',', ':'))
