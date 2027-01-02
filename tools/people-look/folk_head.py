"""The spectators' heads: modelled here as smooth forms (distance fields made into a mesh), so that every face is clean and the same place on each: js/engine/fans.js paints eyes, brows, cheeks and mouth on it by that place.
  python3 folk_head.py sheet.png     all of them from the front, the side and behind
  python3 folk_head.py heads         heads for the figures built in code → js/world/toolbox/life/figures/head-data.js
Metres from the head's own middle, O (y up, z ahead); chin −.136, crown +.128. Skin, hair, beard and spectacles are pieces of their own."""
import numpy as np, sys
from lib import S, unit, normals, noise3, smooth, tidy
O = np.array([0, 1.668, .004])
EYE, MOUTH = (.0355, .002), -.070      # (fans.js FACE paints there)

def ell(p, c, r): q = p - np.array(c); r = np.array(r); a = np.linalg.norm(q / r, axis=-1); b = np.linalg.norm(q / r ** 2, axis=-1); return a * (a - 1) / np.maximum(b, 1e-6)
def cap(p, a, b, r0, r1=None): a, b = np.array(a), np.array(b); r1 = r0 if r1 is None else r1; d = b - a; t = np.clip(((p - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(p - a - t[..., None] * d, axis=-1) - (r0 + (r1 - r0) * t)
def both(a, b, k=.01): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def less(a, b, k=.01): return -both(-a, b, k)
def within(a, b, k=.008): return -both(-a, -b, k)
mir = lambda p: np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1)

def skull(p, o, ears=True):
    """wide, jaw, chin, nose, cheek, brow: about 1; the woman's softer, the child's rounder."""
    w, jw, ch, no, ck, br = (o.get(k, 1.) for k in ('wide', 'jaw', 'chin', 'nose', 'cheek', 'brow')); m = mir(p)
    d = ell(p, (0, .034, -.010), (.088 * w, .094, .104)); d = both(d, ell(p, (0, -.040, .020), (.079 * w * jw, .094, .082)), .055); d = both(d, np.linalg.norm(m - [.010 * ch, -.112 - .004 * (ch - 1), .062], axis=-1) - .024 * ch, .040)
    d = both(d, np.linalg.norm(m - [.042 * w, -.038, .062], axis=-1) - .026 * ck, .040); d = less(d, np.linalg.norm(m - [.036, .004, .126], axis=-1) - .024, .022); d = both(d, ell(p, (0, .030, .083), (.052, .010, .012)), .020 * br) if br > 1 else d
    d = both(d, cap(p, (0, .004, .096), (0, -.030, .104 + .006 * no), .0070, .0110 * no ** .6), .016); d = both(d, np.linalg.norm(m - [.0095 * no, -.034, .099], axis=-1) - .0070 * no, .009); d = both(d, ell(p, (0, -.070, .088), (.026, .011, .010)), .014)
    if ears: q = m - [.089 * w, -.006, -.006]; q = np.stack([q[..., 0] * .92 - q[..., 2] * .39 * -1 * 0 - q[..., 2] * .30, q[..., 1], q[..., 2]], -1); e = ell(q, (0, 0, 0), (.0085, .030, .019)); e = less(e, np.linalg.norm(m - [.104 * w, -.002, .000], axis=-1) - .0115, .006); d = both(d, e, .008)
    return d
def neck(p, o): n = o.get('neck', 1.); return both(cap(p, (0, -.08, -.018), (0, -.29, -.026), .048 * n, .051 * n), ell(p, (0, -.250, -.016), (.104, .050, .066)), .036)      # (down into the collar, wide enough to close it)

def az(p): return np.degrees(np.abs(np.arctan2(p[..., 0], p[..., 2])))
def line(a, top=.072, side=-.020, nape=-.082, fringe=0.):
    """How low the hair reaches at each side of the head (a: degrees from straight ahead)."""
    return np.interp(a, [0, 24, 46, 60, 74, 82, 88, 106, 116, 130, 180], [top + .008 - fringe * 1.1, top + .006 - fringe * 1.05, top - .008 - fringe * .7, .034 - fringe * .2, side, side - .006, .030, .032, -.030, nape, nape])
def strands(p, n=17, amp=.0016): a = np.arctan2(p[..., 0], p[..., 2] + .01); return amp * np.sin(a * n + p[..., 1] * 26 + 2.2 * np.sin(p[..., 1] * 31 + a * 3))

def crop(p, o, t0=.006, top=.010, front=.0, low={}, bald=False, noise=0., nf=60, ears=False):
    base = skull(p, o, False); up = S(.02, .12, p[..., 1]); ah = S(.0, .08, p[..., 2]); t = t0 + top * up + front * up * ah + strands(p)
    if noise: t = t + noise * (noise3(p * nf, 3) * .7 + noise3(p * nf * 1.9, 5) * .4)
    a = az(p); L = line(a, **low); edge = S(-.004, .036 if not low.get('fringe') else .010, p[..., 1] - L); t = .0022 + (t - .0022) * np.maximum(edge, S(95, 120, a) * .45); d = base - t; d = within(d, (L - p[..., 1]) * .80, .005)
    if bald: d = within(d, p[..., 1] - .048 + .030 * S(120, 60, a), .012)
    return d
def curtain(p, o, low, start, t=.012, flare=0., inn=.0):
    """Hair falling from the head's widest: straight down round the sides and back, from `start` degrees on."""
    y = p[..., 1]; q = p.copy(); q[..., 1] = np.maximum(y, .012); down = np.clip((.012 - y) / .2, 0, 1); k = 1 - flare * down + inn * down ** 2; q[..., 0] *= k; q[..., 2] = (q[..., 2] + .01) * k - .01; d = skull(q, o, False) - t - strands(p, 19, .0022); d = np.maximum(d, -(d + .030)); a = az(p); e = low + .010 * np.cos(np.radians(a) * 3); d = within(d, e - y, .014); d = within(d, (start + 26 * S(.02, .075, y) * -1 - a) * .0016, .012); return within(d, y - .10, .02)
def tail(p, pts, rs, k=.012):
    d = 9.
    for a, b, r, s in zip(pts[:-1], pts[1:], rs[:-1], rs[1:]): d = both(d, cap(p, a, b, r, s), k)
    return d + .0016 * np.sin(np.arctan2(p[..., 0], p[..., 2] + .13) * 9 + p[..., 1] * 40)

HAIR = {
    'short': lambda p, o: crop(p, o, .006, .011, .010, dict(top=.076)),
    'side': lambda p, o: both(crop(p, o, .006, .010, .004, dict(top=.074)), within(ell(p, (.012, .088, .034), (.076, .040, .074)), (.052 + .25 * (p[..., 0] + .07) - p[..., 1]) * .9, .010), .016),
    'buzz': lambda p, o: crop(p, o, .0035, .002, 0, dict(top=.078)),
    'curls': lambda p, o: crop(p, o, .012, .016, .006, dict(top=.066, side=-.012), noise=.0095, nf=48),
    'afro': lambda p, o: crop(p, o, .034, .020, 0, dict(top=.066, side=.0, nape=-.060), noise=.0045, nf=60),
    'bald': lambda p, o: crop(p, o, .006, .0, 0, dict(top=.2, side=-.012), bald=True),
    'bob': lambda p, o: both(crop(p, o, .010, .010, 0, dict(top=.070, fringe=.034)), curtain(p, o, -.112, 62, .013, .10, .10), .012),
    'long': lambda p, o: both(crop(p, o, .009, .010, .004, dict(top=.072)), curtain(p, o, -.225, 66, .012, .02, .0), .012),
    'pony': lambda p, o: both(crop(p, o, .006, .006, .0, dict(top=.072, side=-.006, nape=-.070)), tail(p, [(0, .052, -.112), (0, .058, -.142), (0, .010, -.172), (0, -.070, -.172), (0, -.135, -.158)], [.012, .021, .029, .024, .006]), .006),
    'bun': lambda p, o: both(crop(p, o, .007, .007, .0, dict(top=.072, side=-.004, nape=-.072)), ell(p, (0, .100, -.088), (.040, .036, .038)) - .0020 * np.sin(np.arctan2(p[..., 1] - .1, p[..., 0]) * 5 + p[..., 2] * 90), .006),
    'perm': lambda p, o: crop(p, o, .018, .012, .004, dict(top=.070, side=-.040, nape=-.090), noise=.0070, nf=42),
    'bunches': lambda p, o: both(both(crop(p, o, .007, .007, .0, dict(top=.072, fringe=.020, nape=-.070)), tail(mir(p), [(.090, .024, -.044), (.120, .010, -.056), (.128, -.050, -.050), (.116, -.100, -.040)], [.010, .024, .024, .006]), .006), 9 + p[..., 0] * 0, .001),
}
BEARD = {
    'full': lambda p, o: within(within(skull(p, o, False) - .010 - strands(p, 23, .0016), (np.interp(az(p), [0, 24, 40, 62, 84, 96], [-.094, -.086, -.060, -.036, -.006, .004]) - p[..., 1]) * -.85, .008), (az(p) - 88) * .0016, .006),
    'tache': lambda p, o: within(ell(mir(p), (.015, -.0565, .096), (.022, .0075, .0120)), skull(p, o, False) - .012, .004),
}

def mesh(fn, lo=(-.16, -.30, -.22), hi=(.16, .19, .15), h=.0036):
    from skimage.measure import marching_cubes
    ax = [np.arange(a, b, h) for a, b in zip(lo, hi)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1); d = fn(P.reshape(-1, 3)).reshape(P.shape[:3]); v, f, _, _ = marching_cubes(d, 0); v = v * h + np.array(lo); n = normals(v, f); c = v[f].mean(1); k = np.random.default_rng(1).integers(0, len(f), 300)
    e = fn(v[f[k]].mean(1) + n[f[k, 0]] * .002) ; f = f if np.mean(e) > 0 else f[:, ::-1]; return v, f

def head(o):
    """→ { skin, hair?, beard? }: (v, f) each about the head's middle; the neck runs down into the collar."""
    out = {}; v, f = mesh(lambda p: both(skull(p, o), neck(p, o), .030)); k = v[f].mean(1)[:, 1] > -.262; out['skin'] = (v, f[k]); inside = lambda v: both(skull(v, o), neck(v, o), .030)
    for key, T in (('hair', HAIR), ('beard', BEARD)):
        if not o.get(key): continue
        v, f = mesh(lambda p: T[o[key]](p, o)); d = inside(v)[f]; k = d.max(1) > -.0025; out[key] = (v, f[k])
    return out

def feast():
    import base64, os; from lib import decimate; ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); out = []; bare = lambda p: skull(p, dict(jaw=.95, chin=.95, nose=.45, cheek=1.1)); own = dict(jaw=.98, chin=.95, nose=.92)
    for name, fn, n in (('NEAR', bare, 420), ('FAR', bare, 90), ('FACE_NEAR', lambda p: skull(p, own), 420), ('FACE_FAR', lambda p: skull(p, own), 110), ('HAIR_NEAR', lambda p: HAIR['short'](p, own), 260), ('HAIR_FAR', lambda p: HAIR['short'](p, own), 70), ('LONG_NEAR', lambda p: HAIR['long'](p, own), 300), ('LONG_FAR', lambda p: HAIR['long'](p, own), 80)):
        v, f = mesh(fn, h=.0042); f = f if 'FACE' in name or len(name) < 5 else f[skull(v, own)[f].max(1) > -.0025]; f = tidy(dict(v=v, f=f)); v, f = f['v'], f['f']; m = decimate(dict(v=v, f=f, c_uv=np.zeros((len(f), 3, 2))), n); q = np.round(np.concatenate([m['v'], normals(m['v'], m['f']) * .2], 1) * 20000).astype('<i2'); out.append(f"export const {name} = ['{base64.b64encode(q.tobytes()).decode()}', '{base64.b64encode(m['f'].astype('<u2').tobytes()).decode()}'];"); print(name, len(m['f']))
    open(f'{ROOT}/js/world/toolbox/life/figures/head-data.js', 'w').write("""// GENERATED by tools/people-look/folk_head.py heads: heads for the figures built in code (feast.js, velodrome/crowd.js): [corners: place, way × .2, all × 20000 (int16)], [triangles]; metres from the head's middle.
const raw = (t) => (typeof atob === 'function' ? Uint8Array.from(atob(t), (c) => c.charCodeAt(0)) : new Uint8Array(Buffer.from(t, 'base64')));
/** → { p: Float32Array places, n: ways (unit), i: triangles } */
export function headOf([v, f]) { const V = new Int16Array(raw(v).buffer.slice(0)), i = new Uint16Array(raw(f).buffer.slice(0)), c = V.length / 6, p = new Float32Array(c * 3), n = new Float32Array(c * 3); for (let k = 0; k < c; k++) { const l = Math.hypot(V[k * 6 + 3], V[k * 6 + 4], V[k * 6 + 5]) || 1; for (let j = 0; j < 3; j++) { p[k * 3 + j] = V[k * 6 + j] / 20000; n[k * 3 + j] = V[k * 6 + 3 + j] / l; } } return { p, n, i }; }
""" + '\n'.join(out) + '\n')

if __name__ == '__main__' and sys.argv[1] == 'heads': feast()
elif __name__ == '__main__':
    import quick
    from folk_build import HEADS
    V = []
    for key, o in HEADS.items():
        q = head(o); vs, ns, cs, fs, at = [], [], [], [], 0
        for k, c in (('skin', (.85, .62, .5)), ('hair', (.32, .2, .13)), ('beard', (.32, .2, .13))):
            if k in q: v, f = q[k]; t = tidy(dict(v=v, f=f)); vs.append(t['v']); ns.append(normals(t['v'], t['f'])); cs.append(np.tile(c, (len(t['v']), 1))); fs.append(t['f'] + at); at += len(t['v'])
        v, n, c, f = map(np.concatenate, (vs, ns, cs, fs)); V += [quick.view(v, n, f, a, 3, (0, -.03, 0), .40, 230, 250, c=c) for a in (15, 85, 190)]; print(key, {k: len(x[1]) for k, x in q.items()})
    quick.sheet(V, 9, sys.argv[1])
