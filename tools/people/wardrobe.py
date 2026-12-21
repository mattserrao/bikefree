#!/usr/bin/env python3
"""The people of every map: a body and a wardrobe, modelled as smooth solids and written out at three levels of detail. [people v2, 19 Dec 2026]
(owner: "work on the people … balance triangles and draw difficulty … universal"; his choice: natural, slightly stylised; clothes by region and weather)

    python3 tools/people/wardrobe.py            → js/world/toolbox/life/figures/wardrobe-data.js   (every piece's corners, three levels)
                                                  models/people/wardrobe-n.webp, wardrobe-m.webp    (folds, faces, buttons: normal + shade; which cloth is where)
Needs numpy, scipy, pillow.

How it works. Every piece (TOP, LEGS, HEAD …) has ONE net of triangles a level, shared by all its cuts (a tee, a suit, a coat): a cut is only other places for the same
corners. So one instanced draw holds a whole crowd, each person picking a cut a piece, and a piece that isn't worn folds away to nothing. The places come from a solid
(a signed distance: round cones and ellipsoids melted together, as a body is), hit by rays from inside; so shoulders and hips are joined and round. The same solid with its
folds, quilting, seams and buttons is then baked into the sheet. Bones, rest pose: figures/rig.js (metres, Y up, the figure faces +Z, its left is +X).
"""
import base64, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PELVIS, CHEST, HEAD, LU, LF, RU, RF, LT, LS, LO, RT, RS, RO = range(1, 14)
A = lambda *v: np.array(v, float)
norm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
bell = lambda x, c, w: np.exp(-((x - c) / w) ** 2)

# ---------------------------------------------------------------------------------------------------------------- solids
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def ell(p, c, r): q = (p - A(*c)) / A(*r); l = np.linalg.norm(q, axis=-1); g = np.linalg.norm((p - A(*c)) / A(*r) ** 2, axis=-1); return l * (l - 1) / np.maximum(g, 1e-9)
def cone(p, a, b, ra, rb): a, b = A(*a), A(*b); d = b - a; t = np.clip(((p - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(p - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
def blend(ds, k): r = ds[0]
def melt(k, *ds):
    r = ds[0]
    for d in ds[1:]: r = smin(r, d, k)
    return r
_H = np.random.RandomState(5).rand(64, 64, 64)
def noise(p):
    i = np.floor(p).astype(int); f = p - i; f = f * f * (3 - 2 * f); i &= 63; j = (i + 1) & 63; r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + _H[(j if a else i)[..., 0], (j if b else i)[..., 1], (j if c else i)[..., 2]] * (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
    return r
ridge = lambda p: 1 - np.abs(2 * noise(p) - 1)          # sharp crests, soft valleys: how cloth folds

MIR = lambda p: np.stack([np.sqrt(p[..., 0] ** 2 + 6e-5), p[..., 1], p[..., 2]], -1)
def torso(p, fem=0, belly=0):
    q = MIR(p)
    d = melt(.06, ell(p, (0, 1.275, .004), (.150 - .012 * fem, .185, .104 - .008 * fem)), ell(p, (0, 1.09, .002), (.124 - .012 * fem + .02 * belly, .17, .088 + .03 * belly)), ell(p, (0, .955, -.006), (.146 + .006 * fem, .125, .100)), ell(q, (.066, .9, -.042), (.082, .084, .078)))
    d = melt(.05, d, cone(q, (.02, 1.388, -.008), (.150 - .010 * fem, 1.382, -.006), .058, .046), cone(q, (0, 1.498, -.018), (.125, 1.418, -.012), .046, .026))
    return melt(.035, d, ell(q, (.066, 1.275, .076), (.06, .06, .046))) if fem else melt(.04, d, ell(q, (.07, 1.31, .062), (.075, .055, .045)))
def arm(p): q = MIR(p); return melt(.03, cone(q, (.180, 1.368, -.004), (.2, 1.26, 0), .050, .045), cone(q, (.2, 1.28, 0), (.205, 1.13, -.004), .044, .035), cone(q, (.205, 1.13, -.004), (.209, 1.06, .004), .035, .038), cone(q, (.209, 1.06, .004), (.215, .895, .004), .037, .024))
def legs(p): q = MIR(p); return melt(.035, cone(q, (.086, .9, -.004), (.097, .52, .004), .087, .053), ell(q, (.097, .505, .012), (.052, .06, .052)), ell(q, (.1, .375, -.016), (.05, .14, .054)), cone(q, (.1, .4, -.004), (.1, .1, -.006), .046, .033))
# [vehicles and people plan, P1/P3, 21 Dec 2026] (owner: "people still are awkward and a bit strange"; his choice: softer, simpler faces) every head cut its own shape:
#   sk the skull's size, fw / fl the face's width and length, jaw, chin (out and down), ck the cheeks, ns the nose, br the brow, ea the ears, fy the face's height on the skull
HEAD_SHAPE = {
    'man':     dict(),
    'stubble': dict(jaw=1.03),
    'beard':   dict(jaw=1.06, chin=1.05),
    'man_b':   dict(fw=1.1, jaw=1.16, ck=1.22, fl=.95, ns=1.08),
    'woman':   dict(fw=.96, jaw=.88, chin=.84, ck=1.06, ns=.84, br=.6, ea=.92),
    'woman_b': dict(fw=1.04, jaw=1.0, chin=.9, ck=1.2, ns=.9, br=.6, fl=.96),
    'elder':   dict(ck=.78, ns=1.16, ea=1.2, br=1.1, jaw=.96, fl=1.03),
    'elder_w': dict(fw=.96, jaw=.88, chin=.86, ck=.84, ns=1.06, br=.7, ea=1.1),
    'teen':    dict(fw=.95, jaw=.88, chin=.86, ns=.84, br=.7, fl=.95, fy=.004),
    'child':   dict(fw=.88, fl=.84, jaw=.8, chin=.72, ck=1.12, ns=.64, br=.45, ea=.92, fy=.012),
}
def head_of(cut='man'):
    g = {'sk': 1, 'fw': 1, 'fl': 1, 'jaw': 1, 'chin': 1, 'ck': 1, 'ns': 1, 'br': 1, 'ea': 1, 'fy': 0, **HEAD_SHAPE.get(cut, {})}
    sk, fw, fl, jaw, chin, ck, ns, br, ea, fy = (g[k] for k in ('sk', 'fw', 'fl', 'jaw', 'chin', 'ck', 'ns', 'br', 'ea', 'fy'))
    F = lambda y: 1.64 + (y - 1.64) * fl + fy          # a face feature's height, the face lengthened or shortened about the eyes
    def f(p):
        q = MIR(p)
        d = melt(.035, ell(p, (0, 1.668, -.012), (.0765 * sk, .093 * sk, .098 * sk)), ell(p, (0, F(1.603), .02), (.056 * fw * jaw, .062 * fl, .068)), ell(p, (0, F(1.556) - .004 * (chin - 1), .056 + .01 * (chin - 1)), (.026 * jaw * chin, .022 * chin, .026 * chin)), ell(q, (.042 * fw, F(1.618), .05), (.026 * ck, .026 * ck, .03 * ck)))
        d = melt(.012, d, ell(q, (.03 * fw, F(1.671), .081), (.026, .006 * br, .009 * br)))                                                    # the brow, softer
        d = -smin(-d, ell(q, (.0325 * fw, F(1.649), .112), (.017, .010, .016)), .014)   # shallow sockets: no eyeballs (their bulge caught the sky as a white ring)
        d = melt(.012, d, cone(p, (0, F(1.66), .088), (0, F(1.626) - .002 * (ns - 1), .102 + .006 * ns), .0068 * ns, .0108 * ns), ell(q, (.0105 * ns, F(1.62), .095), (.0082 * ns, .0072 * ns, .0095 * ns)))                     # the nose
        d = melt(.008, d, ell(p, (0, F(1.5915), .0815), (.022 * jaw ** .5, .005, .011)), ell(p, (0, F(1.582), .080), (.018 * jaw ** .5, .0055, .011)))                                     # the lips
        d = melt(.008, d, ell(q, (.079 * fw ** .5, 1.638, -.006), (.011 * ea, .031 * ea, .019 * ea)))                                                   # ears
        return melt(.03, d, cone(p, (0, 1.42, -.014), (0, 1.57, -.016), .053, .047))
    return f
head = head_of('man')
def hand(p): q = MIR(p); return melt(.014, ell(q, (.2165, .842, .006), (.0155, .042, .036)), cone(q, (.217, .815, .006), (.211, .772, .020), .0165, .013), cone(q, (.2165, .815, -.014), (.212, .780, -.002), .0145, .0125), cone(q, (.211, .852, .028), (.204, .815, .046), .0115, .0095), cone(q, (.215, .9, .004), (.216, .85, .004), .023, .022))

# ---------------------------------------------------------------------------------------------------------------- the wardrobe
# tops: body (inside), th cloth's thickness, at thickness on the arm, slv where the sleeve ends (y), hem, flare, fold (m), kind of front
TOPS = {
    'tee':     dict(th=.010, at=.013, slv=1.185, hem=.885, fold=.0045, collar='crew'),
    'teef':    dict(th=.007, at=.009, slv=1.235, hem=.90, fold=.0035, collar='scoop', fem=1),
    'knit':    dict(th=.017, at=.014, slv=.895, hem=.885, fold=.0075, collar='crew', knit=1),
    'shirt':   dict(th=.011, at=.012, slv=.89, hem=.955, tuck=1, fold=.0065, collar='shirt', buttons=1),
    'blouse':  dict(th=.010, at=.013, slv=.895, hem=.955, tuck=1, fold=.006, collar='vee', fem=1),
    'hoodie':  dict(th=.024, at=.021, slv=.885, hem=.88, fold=.0095, collar='hood', pocket=1),
    'puffer':  dict(th=.040, at=.030, slv=.885, hem=.87, fold=.003, collar='stand', quilt=1, zip=1),
    'suit':    dict(th=.018, at=.013, slv=.885, hem=.80, fold=.0045, collar='suit', flare=.012, lapel=1, tie=1),
    'blazer':  dict(th=.014, at=.011, slv=.885, hem=.845, fold=.0045, collar='suit', flare=.012, lapel=1, fem=1),
    'coat':    dict(th=.030, at=.022, slv=.88, hem=.86, fold=.007, collar='lapel', flare=.008, belt=1, buttons=2),
    'rain':    dict(th=.028, at=.024, slv=.88, hem=.82, fold=.009, collar='stand', flare=.02, zip=1),
    'kimono':  dict(tuck=1, th=.016, at=.02, slv=1.0, hem=.95, fold=.004, collar='kimono', wide=.075, obi=1),
    'vest':    dict(th=.024, at=.016, slv=.89, hem=.86, fold=.005, collar='vest', hivis=1),
    'polo':    dict(th=.011, at=.014, slv=1.19, hem=.955, tuck=1, fold=.005, collar='shirt', placket=1),
    'tank':    dict(th=.007, at=.004, slv=1.36, hem=.895, fold=.0035, collar='tank', fem=1),
    'shawl':   dict(tuck=1, th=.032, at=.026, slv=1.06, hem=.93, fold=.012, collar='stand', weave=1, fem=1),
}
LEGS = {
    'chinos':  dict(th=.012, end=.075, hemr=.018, fold=.006, crease=1),
    'jeans':   dict(th=.008, end=.07, hemr=.012, fold=.006, denim=1),
    'shorts':  dict(th=.016, end=.53, hemr=.028, fold=.006),
    'slim':    dict(th=.003, end=.10, hemr=.004, fold=.0025),
    'bare':    dict(th=.000, end=.80, hemr=0, fold=0),
    'tights':  dict(th=.001, end=.06, hemr=0, fold=0),
    'wide':    dict(th=.018, end=.085, hemr=.052, fold=.009),
    'hiking':  dict(th=.016, end=.075, hemr=.022, fold=.009, cargo=1),
}
# what hangs from the waist (and what a coat or a robe goes on with): rings (y, half width, half depth, z), of the top's cloth or the skirt's own
TAILS = {
    'skirt':   dict(of='pants', rings=[(1.0, .139, .100, -.004), (.93, .162, .124, -.008), (.82, .178, .146, -.006), (.70, .192, .165, 0), (.57, .207, .186, 0)], fold=.008, n=9),
    'pleats':  dict(of='pants', rings=[(1.0, .139, .100, -.004), (.93, .163, .125, -.008), (.82, .184, .152, -.004), (.70, .203, .178, 0), (.56, .222, .2, 0)], fold=.010, n=20),
    'pencil':  dict(of='pants', rings=[(1.0, .139, .100, -.004), (.93, .16, .122, -.010), (.82, .168, .132, -.010), (.68, .166, .126, -.004), (.52, .158, .115, 0)], fold=.002, n=5),
    'long':    dict(of='pants', rings=[(1.0, .139, .100, -.004), (.90, .166, .130, -.008), (.68, .186, .158, -.002), (.42, .206, .184, 0), (.17, .228, .21, 0)], fold=.011, n=11),
    'dress':   dict(of='shirt', rings=[(1.02, .136, .102, 0), (.93, .163, .127, -.008), (.80, .182, .152, -.004), (.66, .2, .176, 0), (.50, .218, .198, 0)], fold=.009, n=10),
    'coat':    dict(of='shirt', rings=[(1.02, .158, .126, 0), (.92, .182, .145, -.006), (.80, .192, .158, -.004), (.66, .2, .17, 0), (.50, .208, .18, 0)], fold=.006, n=6, split=1),
    'robe':    dict(of='shirt', rings=[(1.02, .152, .12, 0), (.90, .178, .142, -.006), (.66, .186, .154, 0), (.38, .196, .17, 0), (.12, .21, .19, 0)], fold=.007, n=7),
    'pollera': dict(of='pants', rings=[(1.02, .142, .105, 0), (.93, .205, .168, -.008), (.80, .258, .228, -.004), (.64, .282, .258, 0), (.47, .294, .272, 0)], fold=.014, n=16),
}
HEADS = ['man', 'woman', 'beard', 'elder', 'child', 'stubble', 'man_b', 'woman_b', 'elder_w', 'teen']
HAIRS = ['short', 'side', 'bob', 'long', 'tail', 'bun', 'curly', 'afro', 'buzz', 'bald']
HATS = {   # rings from the brim's edge (or the rim) up: (radius x, radius z, y, z), bill = how far the front goes out
    'cap':     dict(r=[(.089, .108, 1.668, -.006), (.093, .112, 1.690, -.006), (.089, .107, 1.728, -.008), (.07, .085, 1.765, -.012), (.035, .045, 1.783, -.014)], bill=.075),
    'beanie':  dict(r=[(.092, .112, 1.655, -.012), (.095, .115, 1.692, -.012), (.088, .106, 1.74, -.014), (.066, .08, 1.782, -.016), (.03, .035, 1.803, -.018)], knit=1),
    'sun':     dict(r=[(.178, .192, 1.672, -.004), (.092, .112, 1.688, -.008), (.088, .107, 1.735, -.01), (.07, .085, 1.772, -.012), (.03, .04, 1.785, -.012)], band=1),
    'bowler':  dict(r=[(.126, .144, 1.712, -.006), (.084, .102, 1.712, -.008), (.083, .099, 1.758, -.01), (.066, .08, 1.797, -.012), (.03, .035, 1.814, -.012)], band=1),
    'scarf':   dict(r=[(.078, .082, 1.535, -.022), (.091, .104, 1.615, -.026), (.093, .111, 1.70, -.016), (.07, .086, 1.757, -.014), (.03, .04, 1.779, -.014)], face=1),
    'hood':    dict(r=[(.088, .094, 1.505, -.03), (.108, .122, 1.61, -.03), (.108, .13, 1.715, -.018), (.08, .1, 1.778, -.018), (.033, .045, 1.805, -.018)], face=1, loose=1),
    'chullo':  dict(r=[(.092, .104, 1.635, -.014), (.095, .115, 1.692, -.012), (.085, .102, 1.745, -.014), (.055, .066, 1.795, -.016), (.02, .022, 1.832, -.018)], flaps=.075, weave=1),
    'flat':    dict(r=[(.092, .118, 1.69, .004), (.105, .128, 1.712, .002), (.1, .12, 1.742, -.002), (.075, .09, 1.765, -.008), (.03, .04, 1.773, -.01)], bill=.035),
}
BAGS = ['pack', 'tote']

# the sheet, 2048 square: a tile a cut
T = {}
for k, n in enumerate(TOPS): T['TOP', n] = (k % 6 * 340, k // 6 * 320, 340, 320)
for k, n in enumerate(LEGS): T['LEGS', n] = (k * 256, 960, 256, 320)
for k, n in enumerate(HEADS): T['HEAD', n] = (k * 192, 1280, 192, 256) if k < 8 else (1360 + (k - 8) * 192, 640, 192, 256)   # ([P1] ten heads: eight on their row, two in the tops' spare corner)
for k, n in enumerate(TAILS): T['TAIL', n] = (k * 256, 1536, 256, 192)
for k, n in enumerate(HATS): T['HAT', n] = (k * 256, 1728, 256, 128)
for k, n in enumerate(HAIRS): T['HAIR', n] = (k % 10 * 192, 1856, 192, 128)
T['HAND', 'hand'] = (1536, 1280, 128, 128); T['SHOE', 'trainer'] = (1664, 1280, 128, 128); T['SHOE', 'shoe'] = (1792, 1280, 128, 128); T['SHOE', 'boot'] = (1920, 1280, 128, 128)
T['BAG', 'pack'] = (1536, 1408, 192, 128); T['BAG', 'tote'] = (1728, 1408, 192, 128); T['PHONE', 'phone'] = (1920, 1408, 64, 64); T['PHONE', 'rod'] = (1984, 1408, 64, 64)
CUTS = {}
for p, n in T: CUTS.setdefault(p, []).append(n)
PIECES = list(CUTS)

def cast(f, o, d, far=.6):
    """from inside, out along d, to where the solid ends"""
    o = np.broadcast_to(o, d.shape); t = np.zeros(len(d)); done = np.zeros(len(d), bool)
    for _ in range(160):
        v = f(o + d * t[:, None]); done |= v > -2e-5; t = np.where(done, t, t + np.maximum(-v * .8, 2e-4))
        if done.all() or t.max() > far: break
    return o + d * t[:, None]

# ---- cloth ------------------------------------------------------------------------------------------------------ what a cut adds to the body under it
def top_solid(c):
    fem = c.get('fem', 0)
    def tor(p):
        d = torso(p, fem) - c['th']; y = p[..., 1]
        if c.get('flare'): d = d - c['flare'] * ss(1.06, .84, y)
        if c.get('wide'): d = d - .006
        if not c.get('tuck'): d = smin(d, melt(.05, ell(p, (0, .955, -.006), (.15, .125, .104)), ell(MIR(p), (.066, .9, -.042), (.084, .086, .08)), ell(p, (0, 1.06, 0), (.125, .12, .088))) - .020 - .5 * c['th'], .03)
        return d - .012 * ss(1.12, .9, y) * (c['th'] > .015)
    def ar(p):
        d = arm(p); y = p[..., 1]; on = ss(c['slv'] - .004, c['slv'] + .004, y); d = d - c['at'] * on - (.006 * bell(y, c['slv'] + .02, .03) * on if c['slv'] > 1.1 else .004 * ss(1.0, .93, y) * on)
        if c.get('wide'): d = np.minimum(d, ell(MIR(p), (.213, 1.07, -.012), (.04, .15, .035 + c['wide'])))
        if c.get('weave'): d = d - .05 * ss(1.36, 1.08, y) * on
        return d
    return tor, ar
def leg_solid(c):
    def hip(p): return melt(.05, ell(p, (0, .955, -.006), (.15, .125, .104)), ell(MIR(p), (.066, .9, -.042), (.084, .086, .08)), legs(p), ell(p, (0, 1.06, 0), (.125, .12, .088))) - c['th']
    def leg(p):
        y = p[..., 1]; on = ss(c['end'] - .004, c['end'] + .004, y) if c['end'] > .3 else 1.; k = ss(.62, .1, y) if c['end'] < .3 else ss(.85, .53, y)
        return legs(p) - (c['th'] + c['hemr'] * k) * on
    return hip, leg
def folds_top(c, p, part):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; s = np.sign(x); ax = np.abs(x); F = c['fold']; r = 0.
    if part == 'arm':
        g = ridge(np.stack([z * 22 + y * 14, y * 30 + z * 8, x * 18 + 5 + s * 9], -1)); r = F * (g - .5) * (.45 + 1.1 * bell(y, 1.13, .09) + .9 * bell(y, c['slv'] + .04, .06))
        if c.get('quilt'): r = r + .012 * (np.abs(np.sin(y * math.pi / .058)) ** .6 - .6)
        if c.get('knit') or part == 'arm' and c['collar'] == 'hood': r = r - .004 * bell(y, c['slv'] + .045, .006)
    else:
        a = ridge(np.stack([ax * 10 + y * 11 + s * 3, y * 7 - ax * 9, z * 9 + 3], -1)); b = ridge(np.stack([x * 8, y * 21 + ax * 10, z * 8 + 7], -1))
        r = F * ((a - .5) * (.5 + 1.0 * bell(y, 1.28, .12) * ss(.04, .14, ax)) + (b - .5) * (.35 + 1.1 * ss(1.1, .93, y)))
        if c.get('quilt'): r = r + .013 * (np.abs(np.sin(y * math.pi / .062)) ** .6 - .6)
        if c.get('zip') or c.get('buttons') or c.get('tie') or c.get('lapel'): r = r * (1 - .5 * bell(x, 0, .03))
        if c.get('belt') or c.get('obi'): w = .022 if c.get('belt') else .075; r = np.where(np.abs(y - (1.03 if c.get('belt') else 1.1)) < w, .005, r - .004 * bell(np.abs(y - 1.05), w + .015, .02))
        if c.get('knit') or c['collar'] == 'hood': r = r - .004 * bell(y, c['hem'] + .05, .007)
        if c.get('pocket'): r = r + .004 * (np.maximum(np.abs(x) / .11, np.abs(y - 1.0) / .06) < 1) * (z > 0)
    if c.get('knit'): r = r + .0007 * np.sin(x * 900) * (1 if part != 'arm' else 0) + .0007 * np.sin(z * 900)
    return r
def mat_top(c, p, part):
    """which cloth is where: P its own colour, S the second colour, K skin, L fixed (0 black … 1 white); and a seam's depth"""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; ax = np.abs(x); n = len(x); P, S, K, L, dent = np.ones(n), np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n); front = z > .0
    def put(m, *v):
        nonlocal P, S, K, L
        P, S, K, L = [np.where(m, a, b) for a, b in zip(v, (P, S, K, L))]
    if part == 'arm':
        put(y < c['slv'], 0, 0, 1, 0); dent += bell(y, c['slv'] + .022, .0025) * .6
        if c.get('hivis'): put((y > c['slv']) & (np.abs(y - 1.19) < .02), 0, 0, 0, .85); put((y > c['slv']) & (np.abs(y - 1.0) < .02), 0, 0, 0, .85)
        if c['collar'] == 'suit': put((y > c['slv'] - .012) & (y < c['slv'] + .001), 0, 0, 0, .8)
        if c.get('weave'): put((np.sin(y * 190) > .55) & (y > c['slv']), 0, 1, 0, 0)
        return P, S, K, L, dent
    C = c['collar']; dn = np.hypot(x / 1.0, np.maximum(0, 1.475 - y))
    if C == 'scoop': put(front & (np.hypot(x / .085, (y - 1.475) / .085) < 1), 0, 0, 1, 0)
    if C == 'crew': dent += bell(np.hypot(x, (y - 1.478) * 1.0), .088, .003) * front * .8
    if C == 'vee': put(front & (y > 1.34 + ax * 1.75), 0, 0, 1, 0)
    if C == 'tank': put((ax > .118 + .05 * ss(1.4, 1.2, y)) & (y > 1.28) | (np.hypot(x / .085, (y - 1.475) / (.11 if 1 else 1)) < 1), 0, 0, 1, 0)
    if C == 'suit':
        v = front & (y > 1.13 + ax * 3.3) & (ax < .085); put(v, 0, 0, 0, .86)
        if c.get('tie'): put(v & (ax < .012 + .012 * ss(1.44, 1.2, y)), 0, 1, 0, 0)
        elif c.get('fem'): put(v & (y > 1.38), 0, 0, 1, 0)
        edge = y - (1.13 + ax * 3.3); dent += front * (bell(edge, -.0, .012) + bell(edge + ax * .9 + .05, 0, .012) * (ax > .03) * (y > 1.22)); dent += front * bell(x, .012, .003) * (y < 1.14) * 1.0
        for by in (1.1, 1.0): put(front & (np.hypot(x + .014, y - by) < .008), 0, 0, 0, .06)
    if C == 'lapel': e = y - (1.25 + ax * 2.2); put(front & (e > 0) & (ax < .07), 0, 0, 0, .75); dent += front * (bell(e, 0, .014) + bell(e + ax * .8 + .06, 0, .012) * (ax > .03) * (y > 1.27))
    if C == 'kimono':
        w = np.where(x > 0, 1, 1); e = (y - 1.16) - (x + .02) * 2.6; f = (y - 1.16) + (x - .02) * 2.6; put(front & (e > 0) & (f > 0) & (y > 1.3), 0, 0, 1, 0); put(front & ((np.abs(f - .03) < .045) | (np.abs(e - .03) < .045) & (f > .0)) & (y > 1.16), 0, 0, 0, .9); put(np.abs(y - 1.1) < .075, 0, 1, 0, 0)
        pat = noise(np.stack([x * 24, y * 24, z * 24], -1)); put((pat > .74) & (P > .5), 0, 0, 0, .85)
    if C == 'shirt': put(front & (y > 1.425 + ax * 1.2), 0, 0, 1, 0); e = y - (1.40 + ax * .55); dent += front * bell(e, 0, .006) * (ax < .07) * 1.2
    if c.get('buttons') or c.get('placket'):
        dent += front * bell(x, .016, .0025) * .9 * (y < 1.42) * (1 if c.get('buttons') else (y > 1.27))
        for k in range(8): by = 1.385 - k * .075; on = front & (by > (1.27 if c.get('placket') else .86)) & (np.hypot((ax - .045) if c.get('buttons') == 2 else x, y - by) < (.0095 if c.get('buttons') == 2 else .006)) & (y < (1.25 if c.get('buttons') == 2 else 2)); put(on, 0, 0, 0, .1 if c.get('buttons') == 2 else .8)
    if c.get('zip'): dent += front * bell(ax, .012, .003) * .8; put(front & (ax < .0035), 0, 0, 0, .6)
    if c.get('belt'): put(front & (ax < .028) & (np.abs(y - 1.03) < .024) & (ax > .016), 0, 0, 0, .25)
    if c.get('hivis'):
        for by in (1.22, 1.04): put(np.abs(y - by) < .022, 0, 0, 0, .85)
        put((np.abs(ax - .095) < .02) & (y > 1.22), 0, 0, 0, .85); put(front & (ax < .004), 0, 0, 0, .3)
    if c.get('weave'): put(np.sin(y * 190) > .55, 0, 1, 0, 0); put(np.abs(y - 1.1) < .025, 0, 0, 0, .75)
    if C == 'hood': dent += front * (bell(y, 1.44 - .5 * ax, .01) * (ax < .09)); put(front & (np.abs(ax - .028) < .0035) & (y < 1.4) & (y > 1.28), 0, 0, 0, .85)
    dent += bell(y, c['hem'] + .02, .0025) * .6
    return P, S, K, L, dent
def folds_legs(c, p, part):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; s = np.sign(x); ax = np.abs(x); F = c['fold']
    g = ridge(np.stack([x * 16 + s * 4, y * 24 + z * 12 * s, z * 16 + 2], -1)); h = ridge(np.stack([ax * 9 + y * 10, y * 10 - ax * 9, z * 8 + 11], -1)); r = F * ((g - .5) * (.3 + .9 * bell(y, .5, .08) + 1.5 * ss(.3, .1, y)) + (h - .5) * (.3 + 1.2 * bell(y, .82, .1)))
    if c.get('crease'): r = r + .004 * bell(ax - .098, 0, .008) * (y < .75)
    if c.get('cargo'): r = r + .006 * ((np.abs(y - .62) < .065) & (np.abs(z) < .05) & (ax > .12))
    return r
def mat_legs(c, p, part):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; ax = np.abs(x); n = len(x); P, S, K, L, dent = np.ones(n), np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    if c['end'] > .3: m = y < c['end']; P, K = np.where(m, 0, P), np.where(m, 1., 0)
    if c is LEGS['tights']: P[:] = 0; L[:] = .035; K[:] = .12
    if c['th'] > .006: m = np.abs(y - .985) < .018; P, L = np.where(m, .0, P), np.where(m, .05, L); m = m & (ax < .02) & (z > 0); L = np.where(m, .5, L); dent += bell(np.abs(p[..., 2]), .0, .003) * (ax > .05) * .6 + (bell(x, 0, .003) * (z > 0) * (y > .84) + bell(y - .93 + (ax - .09) * .5, 0, .004) * (z > 0) * (ax > .06) * (ax < .14)) * .8
    if c.get('denim'): L = L + .05 * P * bell(z, .05, .04) * bell(y, .7, .14); dent += (noise(p * 420) - .5) * .12
    return P, S, K, L, dent
def hair_solid(n):
    cap = lambda p, g: ell(p, (0, 1.672, -.019), (.083 + g, .097 + g, .102 + g))
    # where it must not grow: the face
    face = lambda p, lo=1.695, w=.066: np.minimum(np.minimum(p[..., 2] - .018, lo + .012 - .9 * np.maximum(0, np.abs(p[..., 0]) - .02) - p[..., 1]), 9)
    def f(p):
        q = MIR(p); x, y, z = p[..., 0], p[..., 1], p[..., 2]
        if n == 'bald': return cap(p, -.03)
        if n == 'buzz': d = cap(p, .0005)
        elif n == 'afro': d = ell(p, (0, 1.69, -.022), (.128, .125, .13))
        elif n == 'curly': d = ell(p, (0, 1.684, -.022), (.104, .108, .116)) - .008 * (noise(p * 46) - .5)
        else: d = cap(p, .007)
        if n not in ('buzz', 'curly', 'afro'): d = d - .0026 * (noise(p * 30) - .5) - .0012 * (noise(p * 75) - .5)   # ([P3] clumps: the outline isn't a helmet's)
        if n == 'side': d = melt(.02, d, ell(p, (.022, 1.736, .03), (.062, .02, .062)))
        if n == 'short': d = melt(.02, d, ell(p, (0, 1.735, .03), (.06, .018, .058)))   # ([P3] a lower quiff: the old one rose into a crest)
        if n == 'bob': d = melt(.03, d, ell(p, (0, 1.625, -.034), (.098, .088, .088)))
        if n == 'long': d = melt(.03, d, ell(p, (0, 1.62, -.04), (.096, .1, .084)), cone(p, (0, 1.6, -.07), (0, 1.42, -.112), .075, .055), ell(q, (.07, 1.55, -.03), (.028, .09, .04)))
        if n == 'tail': d = melt(.02, d, cone(p, (0, 1.70, -.115), (0, 1.63, -.152), .02, .026), cone(p, (0, 1.63, -.152), (0, 1.5, -.15), .026, .012))
        if n == 'bun': d = melt(.012, d, ell(p, (0, 1.735, -.112), (.038, .036, .034)))
        # the hairline: over the brow, round the ears, the nape
        line = 1.708 - .9 * np.maximum(0, np.abs(x) - .035) if n not in ('bob', 'long') else 1.712 - .5 * np.maximum(0, np.abs(x) - .045)
        cutf = np.minimum(z - (.028 if n in ('bob', 'long', 'curly', 'afro') else .012), line - y); nape = (1.585 if n in ('short', 'side', 'buzz', 'tail', 'bun') else 1.52 if n == 'bob' else 1.40 if n == 'long' else 1.6) - y
        if n in ('tail',): nape = np.where(z < -.11, -1, nape)
        return np.maximum(d, np.minimum(np.maximum(cutf, nape), 9) * 1.0 if n != 'bald' else d)
    return f

# ---------------------------------------------------------------------------------------------------------------- nets
class Net:
    """One piece's net: corners as recipes (how to find the place for a cut), shared triangles, a place on the tile, bones."""
    def __init__(s): s.uv, s.skin, s.tri, s.how = [], [], [], []
    def v(s, uv, skin, how): s.uv.append(uv); s.skin.append(skin); s.how.append(how); return len(s.uv) - 1
    def again(s, i, uv): return s.v(uv, None, s.how[i])                                                       # the same corner with another place on the tile
    def quad(s, a, b, c, d): s.tri += [(a, b, c), (a, c, d)]
    def strip(s, lo, hi):                                                                                        # lo, hi: rows going the figure's way round (front → its left → back), hi above
        for i in range(len(lo) - 1): s.quad(lo[i], lo[i + 1], hi[i + 1], hi[i])
LV = {   # front/back, side, arm outside, arm inside | half hips, leg inside | rows
    0: dict(F=6, S=3, AO=6, AI=3, H=8, LI=3, ty=6, fan=5, ay=10, hy=4, ly=10, hd=(22, 15), hr=(16, 10), ht=16, tl=18, hn=(10, 7), sh=(10, 6), bg=(10, 6)),
    1: dict(F=4, S=2, AO=4, AI=2, H=5, LI=2, ty=3, fan=3, ay=5, hy=2, ly=5, hd=(12, 8), hr=(10, 6), ht=10, tl=10, hn=(5, 3), sh=(6, 4), bg=(6, 3)),
    3: dict(F=2, S=1, AO=2, AI=1, H=2, LI=1, ty=1, fan=1, ay=1, hy=1, ly=1, hd=(5, 3), hr=(4, 3), ht=3, tl=5, hn=(3, 2), sh=(3, 2), bg=(3, 2)),
    2: dict(F=2, S=1, AO=2, AI=1, H=3, LI=1, ty=1, fan=2, ay=2, hy=1, ly=2, hd=(6, 4), hr=(5, 3), ht=6, tl=6, hn=(3, 2), sh=(4, 2), bg=(4, 2)),
}
ARMPIT, CROTCH, DEG = 1.30, .795, math.pi / 180
az = lambda a: np.array([math.sin(a), 0, math.cos(a)])
def pick(rows, k):                                                                                               # keep k+1 of the rows, the first and last always
    return [rows[round(i * (len(rows) - 1) / k)] for i in range(k + 1)]
def net_top(L):
    N, q = Net(), LV[L]; F, Sd, AO, AI = q['F'], q['S'], q['AO'], q['AI']
    front = [(-52 + 104 * i / (F - 1)) * DEG for i in range(F)]; back = [(128 + 104 * i / (F - 1)) * DEG for i in range(F)]
    sideL = [(52 + 76 * (i + 1) / (Sd + 1)) * DEG for i in range(Sd)]; sideR = [a + math.pi for a in sideL]
    ring = front + sideL + back + sideR; nT = len(ring)
    ws = lambda y: (CHEST, PELVIS, float(ss(.94, 1.16, y)))
    rows = []
    for r in range(q['ty'] + 1):                                                                                  # hem → armpit
        t = r / q['ty']; row = []
        for i in range(nT + 1): a = ring[i % nT] + (2 * math.pi if i == nT else 0); row.append(N.v((.60 * ((a / DEG + 52) / 360), .01 + .50 * t), None, ('tor', a, t)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]): N.strip(a, b)
    # the ring at the armpit: the front, round the left arm, the back, round the right arm
    out = [(-12 + 204 * i / (AO - 1)) * DEG for i in range(AO)]; inn = [(192 + 156 * (i + 1) / (AI + 1)) * DEG for i in range(AI)]   # angles round the left arm
    M = [('tor', a, 1.) for a in front] + [('arm', 1, a, 0.) for a in out] + [('tor', a, 1.) for a in back] + [('arm', -1, a + math.pi, 0.) for a in out]; nM = len(M); fan = []
    for r in range(q['fan'] + 1):
        e = r / q['fan']; fan.append([N.v((.60 * (i / nM), .53 + .40 * e), None, ('fan', M[i % nM], e)) for i in range(nM + 1)])
    for a, b in zip(fan, fan[1:]): N.strip(a, b)
    col = [[N.v((.60 * (i / nM), .94 + .055 * e), (CHEST, CHEST, 1.), ('col', M[i % nM], e)) for i in range(nM + 1)] for e in ((0., 1.) if L < 2 else (1.,))] if L < 3 else []
    for a, b in zip([fan[-1]] + col, col): N.strip(a, b)
    for k, s in enumerate((1, -1)):
        al = (out + inn) if s > 0 else ([a + math.pi for a in out] + [a + math.pi for a in inn]); al = al + [al[0] + 2 * math.pi]; u0 = .62 + .195 * k; rs = []
        for r in range(q['ay'] + 1): t = 1 - r / q['ay']; rs.append([N.v((u0 + .18 * i / (len(al) - 1), .01 + .98 * (1 - t)), None, ('arm', s, a, t)) for i, a in enumerate(al)])
        for a, b in zip(rs, rs[1:]): N.strip(a, b)
        # under the arm: the body's side to the arm's inside
        top, body = rs[-1], rows[-1]; i0 = F - 1 if s > 0 else F + Sd + F - 1; B = body[i0:i0 + Sd + 2]; G = [top[0] if 0 else top[len(al) - 1]] + top[AO:AO + AI][::-1] + [top[AO - 1]]
        n = max(len(B), len(G))
        B = [N.again(j, (.603, .02 + .5 * k + .4 * i / (len(B) - 1))) for i, j in enumerate(B)]; G = [N.again(j, (.614, .02 + .5 * k + .4 * i / (len(G) - 1))) for i, j in enumerate(G)]
        for i in range(len(B) - 1): N.quad(B[i], B[i + 1], G[min(i + 1, len(G) - 1)], G[min(i, len(G) - 1)])
    N.kind = 'TOP'; return N
def place_top(N, c):
    tor, ar = top_solid(c); both = lambda p: smin(tor(p), ar(p), .035); P = np.zeros((len(N.how), 3)); skin = [None] * len(N.how); hem = c['hem']
    def spot(h):
        if h[0] == 'tor': y = hem + (ARMPIT - hem) * h[2] ** .9; return tor, A(0, y, 0), az(h[1]), (CHEST, PELVIS, float(ss(.94, 1.16, y)))
        s, a, t = h[1], h[2], h[3]; y = ARMPIT - (ARMPIT - .885) * t; e = c['slv']
        if e > .95 and t > 0: y0 = ARMPIT; n = round(1 / max(1e-6, LV_AY)); y = y
        up, fo = (LU, LF) if s > 0 else (RU, RF); w = float(ss(1.06, 1.2, y)); return ar, A(s * float(np.interp(y, [.885, 1.13, 1.28, 1.4], [.2155, .205, .2, .184])), y, 0), az(a), ((up, CHEST, .55 + .45 * float(ss(1.3, 1.22, y))) if y > 1.22 else (up, fo, w))
    todo = {}
    def add(i, f, o, d): todo.setdefault(f, []).append((i, o, d))
    fanbase = {}
    for i, h in enumerate(N.how):
        if h[0] in ('tor', 'arm'): f, o, d, sk = spot(h); add(i, f, o, d); skin[i] = sk
    for f, l in todo.items(): ids = [x[0] for x in l]; P[ids] = cast(f, np.array([x[1] for x in l]), norm(np.array([x[2] for x in l])))
    # the shoulders: a fan from inside the chest, from the armpit's ring up to the neck
    O = A(0, 1.31, 0); fans = [(i, h) for i, h in enumerate(N.how) if h[0] == 'fan']; base = {}
    for i, h in fans:
        if h[1] not in base: f, o, d, sk = spot(h[1]); base[h[1]] = cast(f, o[None], norm(d[None]))[0]
    dirs = []
    for i, h in fans:
        b = base[h[1]] - A(0, ARMPIT, 0); hz = norm(A(b[0], 0, b[2])); nk = norm(A(b[0] * .5, 0, b[2])) * A(.078, 0, .068); tip = A(nk[0], 1.462 - 1.31, nk[2] - .012); e = h[2]; e0 = math.atan2(ARMPIT - 1.31, np.hypot(b[0], b[2])); e1 = math.atan2(tip[1], np.hypot(tip[0], tip[2])); hh = norm(hz * (1 - e) + norm(A(tip[0], 0, tip[2])) * e); el = e0 + (e1 - e0) * e ** .85; dirs.append(hh * math.cos(el) + A(0, math.sin(el), 0))
    P[[i for i, _ in fans]] = cast(both, np.repeat(O[None], len(fans), 0), np.array(dirs))
    for (i, h) in fans:
        if h[2] == 0: P[i] = base[h[1]]; skin[i] = spot(h[1])[3]; continue
        x = P[i][0]; w = float(ss(.125, .205, abs(x))) * (1 - .75 * float(ss(1.36, 1.45, P[i][1])) * float(ss(.2, .12, abs(x)))); skin[i] = ((LU if x > 0 else RU), CHEST, max(.02, w * .9))
    hi = {'stand': (.062, .058, 1.535), 'hood': (.07, .066, 1.515), 'shirt': (.0595, .0565, 1.508), 'suit': (.0595, .0565, 1.505), 'lapel': (.063, .06, 1.512), 'kimono': (.061, .058, 1.492), 'vest': (.06, .057, 1.49)}.get(c['collar'], (.062, .058, 1.486))
    for i, h in enumerate(N.how):
        if h[0] != 'col': continue
        b = base[h[1]]; u = norm(A(b[0] * .55, 0, b[2])); wide = c['collar'] in ('scoop', 'tank', 'vee'); r = [(.074, .066, 1.468), hi][int(h[2])]
        if wide: r = [(.07, .064, 1.464), (.052, .05, 1.462)][int(h[2])]
        P[i] = A(u[0] * r[0], r[2] + (-.02 * max(0, u[2]) if c['collar'] not in ('stand',) else 0), u[2] * r[1] - .014); skin[i] = (CHEST, CHEST, 1.)
        if c['collar'] == 'hood' and h[2] == 1 and u[2] < .2: P[i] += A(u[0] * .03, -.03, -.035 + u[2] * .02)
    N.sk = skin; return P
LV_AY = 1
def net_legs(L):
    N, q = Net(), LV[L]; H, LI = q['H'], q['LI']; half = [(180 / H * (i + .5)) * DEG for i in range(H)]; ring = half + [a + math.pi for a in half]; n = len(ring); rows = []
    for r in range(q['hy'] + 1): t = r / q['hy']; rows.append([N.v((.5 * 0 + .98 * i / n + .01, .78 + .21 * t), None, ('hip', ring[i % n] + (2 * math.pi if i == n else 0), t)) for i in range(n + 1)])
    for a, b in zip(rows, rows[1:]): N.strip(a, b)
    ends = []
    for k, s in enumerate((1, -1)):
        o = half if s > 0 else [a + math.pi for a in half]; g0, g1 = o[-1], o[0] + 2 * math.pi; inn = [g0 + (g1 - g0) * (i + 1) / (LI + 1) for i in range(LI)]; al = o + inn + [o[0] + 2 * math.pi]; rs = []
        for r in range(q['ly'] + 1): t = r / q['ly']; rs.append([N.v((.01 + .5 * k + .48 * i / (len(al) - 1), .76 * t + .005), None, ('leg', s, a, t)) for i, a in enumerate(al)])
        for a, b in zip(rs, rs[1:]): N.strip(a, b)
        ends.append(rs[-1])
    Lg, Rg = ends; a = [Lg[H - 1]] + Lg[H:H + LI] + [Lg[-1]]; b = [Rg[-1]] + Rg[H:H + LI][::-1] + [Rg[H - 1]]   # the crotch
    a = [N.again(j, (.02 + .9 * i / (len(a) - 1), .766)) for i, j in enumerate(a)]; b = [N.again(j, (.02 + .9 * i / (len(b) - 1), .776)) for i, j in enumerate(b)]
    for i in range(len(a) - 1): N.quad(a[i], a[i + 1], b[i + 1], b[i])
    N.kind = 'LEGS'; return N
def place_legs(N, c):
    hip, leg = leg_solid(c); P = np.zeros((len(N.how), 3)); skin = []; G = {hip: [], leg: []}; end = c['end']
    for i, h in enumerate(N.how):
        if h[0] == 'hip':
            y = CROTCH + (1.0 - CROTCH) * h[2]
            if h[2] == 0: s = 1 if math.sin(h[1]) > 0 else -1; G[leg].append((i, A(s * .089, y, 0), az(h[1])))
            else: G[hip].append((i, A(0, y, -.006), az(h[1])))
            x = math.sin(h[1]); skin.append(((LT if x > 0 else RT), PELVIS, float(.62 * ss(1.0, .8, y))))
        else:
            s, a, t = h[1], h[2], h[3]; lo = .07; y = lo + (CROTCH - lo) * t; th, sn, ft = (LT, LS, LO) if s > 0 else (RT, RS, RO); x = float(np.interp(y, [.07, .5, .8], [.1, .0975, .089]))
            if end > .3 and end < .7 and abs(y - end) < .5 * (CROTCH - lo) / max(1, N.q['ly']): y = end + .004
            G[leg].append((i, A(s * x, y, -.002), az(a))); skin.append((th, PELVIS, .62 + .38 * float(ss(.8, .7, y))) if y > .62 else (th, sn, float(ss(.42, .58, y))) if y > .16 else (sn, ft, float(.5 + .5 * ss(.07, .14, y))))
    for f, l in G.items():
        if l: P[[x[0] for x in l]] = cast(f, np.array([x[1] for x in l]), np.array([x[2] for x in l]))
    # the two legs never cross the middle
    for i, h in enumerate(N.how):
        if h[0] == 'leg': P[i, 0] = max(P[i, 0], .002) if h[1] > 0 else min(P[i, 0], -.002)
    N.sk = skin; return P
def net_fan(L, key, kind, warp=None, lo=-84, hi=90):
    N, (nx, ny) = Net(), LV[L][key]; rows = []
    for r in range(ny + 1):
        e = (lo + (hi - lo) * r / ny) * DEG; row = []
        for i in range(nx + 1): a = -math.pi + 2 * math.pi * i / nx; a = a - (warp or 0) * math.sin(a); row.append(N.v((.01 + .98 * i / nx, .01 + .98 * r / ny), None, ('fan', a, e)))
        rows.append(row)
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(nx):
            if k > 0 or lo > -89: N.tri.append((a[i], a[i + 1], b[i + 1]))
            if k < ny - 1 or hi < 89: N.tri.append((a[i], b[i + 1], b[i]))
    N.kind = kind; return N
fan_dir = lambda h: A(math.sin(h[1]) * math.cos(h[2]), math.sin(h[2]), math.cos(h[1]) * math.cos(h[2]))
def place_fan(N, f, c, skin, squash=None):
    d = norm(np.array([fan_dir(h) * (A(1, 1, 1) if squash is None else squash) for h in N.how])); P = cast(f, np.repeat(A(*c)[None], len(d), 0), d); N.sk = [skin(p) if callable(skin) else skin for p in P]; return P
HC = (0, 1.64, -.004)
head_skin = lambda p: (HEAD, CHEST, float(ss(1.455, 1.56, p[1])))
def net_rings(L, key, kind, rows, close=False):
    N, n = Net(), LV[L][key]; R = []
    for r in range(rows + 1): R.append([N.v((.01 + .98 * i / n, .01 + .98 * r / rows), None, ('ring', -math.pi + 2 * math.pi * i / n, r / rows)) for i in range(n + 1)])
    for a, b in zip(R, R[1:]): N.strip(a, b)
    if close:
        c = N.v((.5, .995), None, ('tip', 0, 1)); [N.tri.append((R[-1][i], R[-1][i + 1], c)) for i in range(n)]
    N.kind = kind; return N
def rings_at(tab, t): xs = np.linspace(0, 1, len(tab)); return [float(np.interp(t, xs, [r[k] for r in tab])) for k in range(4)]
def place_tail(N, c):
    P, skin = [], []; tab = [(r[0], r[1], r[2], r[3]) for r in c['rings'][::-1]]
    for h in N.how:
        y, rx, rz, z = rings_at(tab, h[2]); a = h[1]; k = 1 + c['fold'] / .2 * math.sin(a * c['n']) * (1 - h[2]) ** .8 * .9; p = A(math.sin(a) * rx * k, y, math.cos(a) * rz * k + z); P.append(p)
        s = ss(-.1, .1, p[0]); w = float(abs(2 * s - 1) * .72 * ss(1.0, .74, y)); skin.append(((LT if p[0] >= 0 else RT), PELVIS, w))
    N.sk = skin; return np.array(P)
def place_hat(N, c):
    P = []
    for h in N.how:
        if h[0] == 'tip': r = c['r'][-1]; P.append(A(0, r[2] + .006, r[3])); continue
        rx, rz, y, z = rings_at(c['r'], h[2]); a = h[1]; p = A(math.sin(a) * rx, y, math.cos(a) * rz + z); f = max(0, math.cos(a))
        if c.get('bill') and h[2] < .12: k = ss(.55, .95, f); p += A(math.sin(a) * .01 * k, -.012 * k, c['bill'] * k) * (1 - h[2] / .12)
        if c.get('face'): k = float(ss(.35, .75, math.cos(a))) * float(ss(.86, .45, h[2])); up = 1.712 - y; p = A(p[0] * (1 - .0 * k), p[1] + k * max(0, up), p[2] - k * max(0, up) * .18 + (.012 if c.get('loose') else 0) * k)
        if c.get('flaps') and h[2] < .2: p[1] -= c['flaps'] * float(ss(.8, 1., abs(math.sin(a)))) * (1 - h[2] / .2)
        P.append(p)
    N.sk = [(HEAD, CHEST, 1.)] * len(P); return np.array(P)
def shoe_solid(n):
    h = {'trainer': .0, 'shoe': -.004, 'boot': .002}[n]
    def f(p): q = MIR(p); d = melt(.03, ell(q, (.1, .045, -.022), (.037 + h, .05, .052)), ell(q, (.102, .034, .085), (.044 + h, .034 + h, .075)), cone(q, (.1, .05, -.01), (.1, .105 if n != 'boot' else .2, -.008), .038 + h, .036 + h)); return np.maximum(d, .002 - p[..., 1])
    return f
def net_pair(L, key, kind):
    N = Net(); one = net_fan(L, key, kind, lo=-90)
    for s in (1, -1):
        k = len(N.uv); N.uv += one.uv; N.skin += one.skin; N.how += [(s,) + h for h in one.how]; N.tri += [(a + k, b + k, c + k) for a, b, c in one.tri]
    N.kind = kind; return N
def place_pair(N, f, c, squash, bones):
    d = norm(np.array([fan_dir(h[1:]) * squash for h in N.how])); o = np.array([A(h[0] * c[0], c[1], c[2]) for h in N.how]); P = cast(f, o, d); N.sk = [(bones(h[0], p)) for h, p in zip(N.how, P)]; return P

def nets(L):
    ns = {'TOP': net_top(L), 'LEGS': net_legs(L), 'HEAD': net_fan(L, 'hd', 'HEAD', warp=.42), 'TAIL': net_rings(L, 'tl', 'TAIL', (5, 3, 1, 1)[L]), 'HAT': net_rings(L, 'ht', 'HAT', (6, 4, 2, 1)[L], True), 'HAIR': net_fan(L, 'hr', 'HAIR', lo=-78), 'HAND': net_pair(L, 'hn', 'HAND'), 'SHOE': net_pair(L, 'sh', 'SHOE'), 'BAG': net_fan(L, 'bg', 'BAG', lo=-90)}
    b = Net(); W = [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1), (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1)]
    for q in ((0, 1, 2, 3), (5, 4, 7, 6), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7), (4, 5, 1, 0)) if L < 2 else ((0, 1, 2, 3),): v = [b.v((.1 + .8 * u, .1 + .8 * w), None, W[i]) for i, (u, w) in zip(q, ((0, 0), (1, 0), (1, 1), (0, 1)))]; b.quad(*v)
    b.kind = 'PHONE'; ns['PHONE'] = b
    if L == 3: ns = {k: (v if k in ('TOP', 'LEGS', 'HEAD', 'TAIL', 'HAIR') else None) for k, v in ns.items()}
    for n in ns.values():
        if n: n.q = LV[L]; n.L = L
    return ns
bag_solid = {'pack': lambda p: ell(p, (0, 1.22, -.165), (.16, .215, .085)) * .6 + .4 * (np.max(np.abs(p - A(0, 1.22, -.165)) / A(.125, .18, .062), -1) - 1) * .06, 'tote': lambda p: (np.max(np.abs(p - A(.262, .86, .0)) / A(.035, .14, .13), -1) - 1) * .035}
def place(N, cut):
    k = N.kind
    if k == 'TOP': return place_top(N, TOPS[cut])
    if k == 'LEGS': return place_legs(N, LEGS[cut])
    if k == 'HEAD': return place_fan(N, head_of(cut), HC, head_skin)
    if k == 'HAIR': return place_hair(N, cut)
    if k == 'TAIL': return place_tail(N, TAILS[cut])
    if k == 'HAT': return place_hat(N, HATS[cut])
    if k == 'HAND': return place_pair(N, hand, (.2145, .838, .008), A(.45, 1, .75), lambda s, p: (LF if s > 0 else RF,) * 2 + (1.,))
    if k == 'SHOE': return place_pair(N, shoe_solid(cut), (.1, .04, .03), A(.5, .5, 1), lambda s, p: ((LO if s > 0 else RO), (LS if s > 0 else RS), float(1 - .6 * ss(.1, .2, p[1]))))
    if k == 'BAG': return place_fan(N, bag_solid[cut], (0, 1.22, -.165) if cut == 'pack' else (.262, .86, 0), (CHEST, CHEST, 1.), A(1, 1.3, .5) if cut == 'pack' else A(.3, 1, 1))
    w = np.array(N.how, float); FH = A(0, .96, .30)   # (figures/rig.js FISH_HAND is the rod's grip: see PHONE in wardrobe.js)
    if cut == 'phone': N.sk = [(RF, RF, 1.)] * len(w); return w * A(.035, .068, .005) + A(-.214, .80, .05)
    N.sk = [(CHEST, CHEST, 1.)] * len(w); t = (w[:, 1] + 1) / 2; return np.stack([w[:, 0] * (.012 - .008 * t), t * 1.2, w[:, 2] * (.012 - .008 * t) + t * 2.4 - .3], -1)
def place_hair(N, cut):
    f = hair_solid(cut); d = norm(np.array([fan_dir(h) for h in N.how])); o = np.repeat(A(0, 1.655, -.03)[None], len(d), 0); P = cast(f, o, d)
    # where no hair grows the shell dips under the skin
    inside = head(P) < .0012; P = np.where(inside[:, None], o + (P - o) * .86, P); N.sk = [(HEAD, CHEST, float(ss(1.36, 1.56, p[1]))) for p in P]; return P

PAD = lambda uv, w, h: np.array([4 / w, 4 / h]) + np.array(uv) * (1 - 8 / np.array([w, h]))
def normals(P, tri):
    """smooth, welded where two corners share a place"""
    t = np.array(tri); n = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]); key = {}; ids = np.array([key.setdefault(tuple(np.round(p * 2500).astype(int)), len(key)) for p in P]); G = np.zeros((len(key), 3)); [np.add.at(G, ids[t[:, k]], n) for k in range(3)]; return norm(G[ids])
def all_solid(c):
    tor, ar = top_solid(c); hip, leg = leg_solid(LEGS['chinos']); return lambda p: np.minimum.reduce([tor(p), ar(p), hip(p), leg(p), head(p)])
WORLD = all_solid(TOPS['tee'])
def occl(p, n, f=WORLD):
    o = np.zeros(len(p)); w = 0
    for h, k in ((.012, .8), (.03, 1.), (.07, .9), (.15, .6)): o += k * np.clip((h - f(p + n * (h + .012)) ) / h, 0, 1); w += k
    return np.clip(1 - .85 * o / w, .25, 1) * (.86 + .14 * ss(0, 1.5, p[:, 1])) * (1 - .13 * ss(.2, -1, n[:, 1]))

# ---------------------------------------------------------------------------------------------------------------- what a piece is made of, at a place: solid with its folds, cloth, shade
def detail(piece, cut, how0):
    if piece == 'TOP':
        c = TOPS[cut]; tor, ar = top_solid(c); both = lambda p: smin(tor(p), ar(p), .035)
        def solid(p, reg): m = mat_top(c, p, 'arm' if reg == 'arm' else 'tor'); f = folds_top(c, p, 'arm') if reg == 'arm' else folds_top(c, p, 'tor') * 1.0 if reg == 'tor' else np.where(np.abs(p[:, 0]) > .17, folds_top(c, p, 'arm'), folds_top(c, p, 'tor')); cloth = 1 - m[2]; return (ar if reg == 'arm' else tor if reg == 'tor' else both)(p) - f * cloth + .0022 * m[4]
        return solid, lambda p, reg: mat_top(c, p, 'arm' if reg == 'arm' else 'tor')
    if piece == 'LEGS': c = LEGS[cut]; hip, leg = leg_solid(c); return (lambda p, reg: (hip if reg == 'hip' else leg)(p) - folds_legs(c, p, reg) * (1 - mat_legs(c, p, reg)[2]) + .002 * mat_legs(c, p, reg)[4]), lambda p, reg: mat_legs(c, p, reg)
    return None, None
def paint_head(cut, p, n):
    """[P1, 21 Dec] softer, simpler faces (owner): small dark eyes with no whites, irises or glints, light brows, the mouth at rest, a touch of colour on the cheeks"""
    g = {'fw': 1, 'fl': 1, 'fy': 0, 'br': 1, **HEAD_SHAPE.get(cut, {})}; fw, fl, fy = g['fw'], g['fl'], g['fy']; F = lambda y: 1.64 + (y - 1.64) * fl + fy
    x, y, z = p[:, 0], p[:, 1], p[:, 2]; ax = np.abs(x); front = z > .02; m = len(x); P = np.zeros(m); S = np.zeros(m); K = np.ones(m); L = np.zeros(m); sh = np.ones(m)
    fem = cut in ('woman', 'woman_b', 'elder_w'); kid = cut in ('child', 'teen'); old = cut in ('elder', 'elder_w')
    ex, ey = (ax - .0318 * fw) / (.0094 if not kid else .0098), (y - F(1.6472)) / (.0066 if not fem else .007)
    e = ex ** 2 + ey ** 2; eye = front & (e < 1)
    sh = sh * (1 - .86 * front * ss(1.05, .55, np.sqrt(e)))                                               # the eye: one soft dark oval, the skin itself darkened (no white, no ring)
    sh = np.where(front & (e >= 1) & (e < 2.6) & (ey > 0), sh * (1 - .16 * (1 - (e - 1) / 1.6)), sh)       # the lid's shadow above it
    if fem: sh = sh * (1 - .4 * front * (np.abs(np.sqrt(e) - 1.08) < .2) * (ey > .15))   # a lash line
    by = F(1.6705) + .035 * np.minimum(ax - .012, .02) - .22 * np.maximum(0, ax - .04)   # a gentle arch (the old slope down to the middle read as a frown)
    b = front & (np.abs(y - by) < (.0019 if fem else .0024 if not kid else .0018) * (1 - .5 * ss(.03, .052, ax))) & (ax > .013) & (ax < .05); S = np.where(b, .42 if not old else .25, S); K = np.where(b, .58, K)
    my = y - 2.0 * np.minimum(ax, .02) ** 2
    P += front * np.clip(1.3 - np.hypot(x / (.021 if not kid else .017), (my - F(1.5856)) / .0085), 0, 1) * (.75 if fem else .35)                 # the lips: a little colour, no line of a smirk
    sh *= 1 - .32 * front * bell(my - F(1.5862), 0, .0011) * (ax < .019)                                                                        # where they meet
    P += .26 * bell(np.hypot(ax - .045 * fw, y - F(1.612)), 0, .02) * front * (1.3 if kid else 1) + .16 * front * bell(np.hypot(x, y - F(1.623)), 0, .015) + .3 * (ax > .078) * bell(y, 1.64, .03)
    sh *= 1 - .38 * front * bell(np.hypot(ax - .0085, (y - F(1.6165)) * 1.5), 0, .0036)                                                          # under the nose
    line = 1.712 - .9 * np.maximum(0, ax - .035); hairy = ss(-.006, .010, np.maximum(y - line, np.minimum(-z - .004 + .0 * y, y - 1.575))); S = np.maximum(S, hairy * .92); K = K * (1 - hairy * .92)
    if cut in ('beard', 'stubble'):
        bz = front * 1.0 * ss(1.623, 1.607, y) * ss(1.522, 1.535, y) + (ax > .05) * ss(1.65, 1.63, y) * (z > -.005) * ss(1.53, 1.545, y) * (z <= .02); mouth = np.hypot(x / .025, (y - 1.586) / .0095) < 1; bz = np.clip(bz, 0, 1) * (~mouth) * (1 - (np.hypot(x / .03, (y - 1.622) / .012) < 1)); k = .88 if cut == 'beard' else .28; S = np.maximum(S, bz * k); K = K * (1 - bz * k)
    if old: sh *= 1 - .13 * (noise(np.stack([x * 60, y * 240, z * 60], -1)) > .62) * (front) * (np.abs(y - F(1.70)) < .02) - .18 * front * bell(np.abs(ax - .028 - (F(1.62) - y) * .45), 0, .003) * (y < F(1.625)) * (y > F(1.585)) - .16 * front * bell(np.hypot(ax - .05, y - F(1.645)), .012, .003) * (ax > .05)
    return P, S, K, L, sh

def region(how):
    if isinstance(how[0], str): return {'fan': 'fan', 'col': 'fan'}.get(how[0], how[0])
    return 'x'
def bake(sheet_n, sheet_m):
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    Ns = nets(0)
    for (piece, cut), (tx, ty, tw, th) in T.items():
        N = Ns[piece]; P = place(N, cut); nr = normals(P, N.tri); t = np.array(N.tri); uv = PAD(N.uv, tw, th) * [tw, th]; W = [[np.zeros((th, tw, 3)) for _ in range(2)], np.zeros((th, tw, 3)), np.zeros((th, tw)), np.zeros((th, tw), int), np.zeros((th, tw, 3))]; hit = np.zeros((th, tw), bool); regs = ['tor', 'arm', 'fan', 'hip', 'leg', 'x', 'ring', 'tip']
        for a, b, c in t:
            A2, B2, C2 = uv[a], uv[b], uv[c]; lo = np.floor(np.minimum.reduce([A2, B2, C2]) - .5).astype(int).clip(0); hi = np.ceil(np.maximum.reduce([A2, B2, C2]) + .5).astype(int); X, Y = np.meshgrid(np.arange(lo[0], min(hi[0], tw)), np.arange(lo[1], min(hi[1], th)))
            d = (B2[0] - A2[0]) * (C2[1] - A2[1]) - (C2[0] - A2[0]) * (B2[1] - A2[1])
            if abs(d) < 1e-9 or not X.size: continue
            px, py = X + .5, Y + .5; w1 = ((px - A2[0]) * (C2[1] - A2[1]) - (C2[0] - A2[0]) * (py - A2[1])) / d; w2 = ((B2[0] - A2[0]) * (py - A2[1]) - (px - A2[0]) * (B2[1] - A2[1])) / d; w0 = 1 - w1 - w2; m = (w0 > -.02) & (w1 > -.02) & (w2 > -.02)
            if not m.any(): continue
            yy, xx = Y[m], X[m]; w = np.stack([w0[m], w1[m], w2[m]], -1); hit[yy, xx] = True; W[0][0][yy, xx] = w @ P[[a, b, c]]; W[0][1][yy, xx] = norm(w @ nr[[a, b, c]])
            e1, e2 = P[b] - P[a], P[c] - P[a]; du1, dv1 = B2 - A2; du2, dv2 = C2 - A2; W[1][yy, xx] = (e1 * dv2 - e2 * dv1) / d; W[4][yy, xx] = (e2 * du1 - e1 * du2) / d; W[3][yy, xx] = regs.index(region(N.how[a]))
        I = np.argwhere(hit); p = W[0][0][hit]; n = W[0][1][hit]; R = W[3][hit]; tu = W[1][hit]; tv = W[4][hit]; shade = np.ones(len(p)); cP, cS, cK, cL = np.ones(len(p)), np.zeros(len(p)), np.zeros(len(p)), np.zeros(len(p)); hn = n.copy()
        solid, mat = detail(piece, cut, None)
        def grad(f, q, e=.0012): return norm(np.stack([f(q + A(*[e * (k == j) for j in range(3)])) - f(q - A(*[e * (k == j) for j in range(3)])) for k in range(3)], -1))
        def onto(f, q, nn, lim=.03):
            q = q + 0.
            for _ in range(10): q = q - nn * np.clip(f(q), -.01, .01)[:, None] * .8
            return q
        if solid:
            for r in np.unique(R):
                m = R == r; reg = regs[r]; f = lambda q: solid(q, reg); q = onto(f, p[m], n[m]); far = np.linalg.norm(q - p[m], axis=1) > .035; q[far] = p[m][far]; g = grad(f, q, .0016); bad = (g * n[m]).sum(1) < .25; g[bad] = n[m][bad]; hn[m] = g; M = mat(q, reg); cP[m], cS[m], cK[m], cL[m] = M[:4]
                s0 = (lambda a: a(q))(lambda a: solid(a, reg)); smooth = 0
                e = .010; hollow = np.clip((f(q + g * e) - e) / e, -1, 0); shade[m] = np.clip(1 + .9 * hollow - .35 * np.clip(M[4], 0, 1), .35, 1.05)
        elif piece == 'HEAD':
            H_ = head_of(cut); q = onto(H_, p, n); g = grad(H_, q, .0012); bad = (g * n).sum(1) < .2; g[bad] = n[bad]; hn = g; cP, cS, cK, cL, shade = paint_head(cut, q, g); e = .012; shade = shade * np.clip(1 + .8 * np.clip((H_(q + g * e) - e) / e, -1, 0), .4, 1)
        elif piece == 'HAND': q = onto(hand, p, n); hn = grad(hand, q, .0012); cP[:] = 0; cK[:] = 1; v = MIR(q); shade = 1 - .45 * np.maximum.reduce([bell(v[:, 2] - k - (.8 - v[:, 1]) * .25, 0, .0022) for k in (-.008, .006, .02)]) * (v[:, 1] < .815)
        elif piece == 'HAIR':
            if cut not in ('curly', 'afro'): a = np.arctan2(p[:, 0], -p[:, 2] + .02); st = noise(np.stack([a * 26, p[:, 1] * 9, p[:, 1] * 0 + 1], -1)) * .6 + noise(np.stack([a * 60, p[:, 1] * 14, p[:, 1] * 0 + 4], -1)) * .4
            else: st = noise(p * 95) * .6 + noise(p * 200) * .4
            shade = .62 + .62 * st; hn = norm(n + .55 * (st - .5)[:, None] * norm(np.cross(n, A(0, 1, 0)) + 1e-6))
        elif piece == 'TAIL':
            c = TAILS[cut]; a = np.arctan2(p[:, 0], p[:, 2]); low = ss(1.0, .7, p[:, 1]); ph = a * c['n'] + 1.2 * noise(np.stack([a * 2, p[:, 1] * 5, a * 0], -1)); k = np.cos(ph) * c['fold'] * c['n'] * 3.2 * low; sd = norm(np.cross(A(0, 1, 0), n)); hn = norm(n - sd * k[:, None] * .9); shade = 1 - .34 * low * (.5 - .5 * np.sin(ph)); shade *= 1 - .3 * bell(p[:, 1], c['rings'][-1][0] + .012, .003)
            if c.get('split'): shade *= 1 - .6 * bell(a, .1, .012); m = (np.abs(p[:, 1] - 1.03) < .02); shade[m] = .7
            if cut == 'pollera':
                for b in (.55, .60): m = np.abs(p[:, 1] - b) < .009; cP[m], cL[m] = 0, .7
        elif piece == 'HAT':
            c = HATS[cut]; y = p[:, 1]; a = np.arctan2(p[:, 0], p[:, 2])
            if c.get('knit'): shade = .84 + .16 * np.sin(a * 60) ** 2; shade *= 1 - .3 * bell(y, c['r'][0][2] + .035, .003)
            if c.get('band'): m = np.abs(y - c['r'][1][2] - .012) < .013; cP[m], cL[m] = 0, .06
            if c.get('weave'): b = np.sin(y * 260) > .3; cP[b], cS[b] = 0, 1; b = np.abs(y - 1.69) < .006; cP[b], cS[b], cL[b] = 0, 0, .85
            if c.get('bill'): shade *= 1 - .25 * np.maximum.reduce([bell(np.abs(np.sin(a * 3)), 0, .02)]) * (y > 1.69)
            if c.get('face'): f2 = ridge(np.stack([p[:, 0] * 22, y * 16, p[:, 2] * 22], -1)); shade *= .78 + .3 * f2
        elif piece == 'SHOE':
            y = p[:, 1]; cP[:] = 1; lace = (p[:, 2] > .03) & (p[:, 2] < .09) & (np.abs(np.abs(p[:, 0]) - .1) < .014) & (n[:, 1] > .5)
            if cut == 'trainer': m = y < .024; cP[m], cL[m] = 0, .82; m = lace & (np.sin(p[:, 2] * 520) > .1); cP[m], cL[m] = 0, .85
            else: m = y < .016; cP[m], cL[m] = 0, .03; m = lace & (np.sin(p[:, 2] * 520) > .4); cP[m], cL[m] = .3, .02
        elif piece == 'BAG':
            q = p; shade = .9 + .0 * q[:, 0]
            if cut == 'pack': shade *= 1 - .45 * bell(q[:, 1], 1.25, .004) - .45 * bell(np.maximum(np.abs(q[:, 0]) / .09, np.abs(q[:, 1] - 1.14) / .075), 1, .05); m = (np.abs(np.abs(q[:, 0]) - .09) < .016) & (q[:, 2] > -.11); cP[m], cL[m] = 0, .04
        elif piece == 'PHONE': cP[:] = 0; cL[:] = .03 if cut == 'phone' else .05
        ao = occl(p, n) if piece in ('TOP', 'LEGS', 'HEAD', 'HAND') else 1   # (a corner's own shade is in the data: here only what is finer)
        tn = norm(tu); bn = tv - 0 * tv; tn = norm(tn - n * (tn * n).sum(1, keepdims=True)); bn = norm(bn - n * (bn * n).sum(1, keepdims=True)); nx = (hn * tn).sum(1); ny = (hn * bn).sum(1); nz = np.maximum((hn * n).sum(1), .2); l = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
        tile_n = np.zeros((th, tw, 4)); tile_m = np.zeros((th, tw, 4)); tile_n[hit] = np.stack([nx / l * .5 + .5, ny / l * .5 + .5, np.clip(shade * (np.clip(cP + cS + cK, 0, 1) + cL), 0, 1.2) / 1.2, np.ones(len(p))], -1); tile_m[hit] = np.stack([cP, cS, cK, cL], -1)
        idx = distance_transform_edt(~hit, return_distances=False, return_indices=True); tile_n = tile_n[idx[0], idx[1]]; tile_m = tile_m[idx[0], idx[1]]
        sheet_n[ty:ty + th, tx:tx + tw] = tile_n; sheet_m[ty:ty + th, tx:tx + tw] = tile_m; print(piece, cut, f'{hit.mean():.2f}', flush=True)

def sample(m, u, v): h, w = m.shape[:2]; x = np.clip((u * w).astype(int), 0, w - 1); y = np.clip((v * h).astype(int), 0, h - 1); return m[y, x]
def main():
    from PIL import Image
    Sn, Sm = np.zeros((2048, 2048, 4)), np.zeros((2048, 2048, 4)); cache = '/'.join([__import__('tempfile').gettempdir(), 'bf-wardrobe.npz'])
    if 'mesh' in sys.argv and os.path.exists(cache): z = np.load(cache); Sn, Sm = z['n'], z['m']
    else: bake(Sn, Sm); np.savez_compressed(cache, n=Sn.astype(np.float32), m=Sm.astype(np.float32))
    OUT = os.path.join(ROOT, 'models/people'); os.makedirs(OUT, exist_ok=True)
    u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    # (lossless: the pictures are numbers, and a lossy one smears them sideways. The bend keeps 6 bits, the shade 6)
    q = np.concatenate([np.round(np.clip(Sn[..., :2], 0, 1) * 40) / 40, np.round(np.clip(Sn[..., 2:3], 0, 1) * 40) / 40], -1); Image.fromarray(u8(q)).save(os.path.join(OUT, 'wardrobe-n.webp'), lossless=True, quality=100, method=6)
    # (what is left over of the three amounts is a fixed grey, written in the shade)
    Image.fromarray(u8(np.round(Sm[..., :3] * 15) / 15)).save(os.path.join(OUT, 'wardrobe-m.webp'), lossless=True, quality=100, method=6)
    from scipy.ndimage import gaussian_filter
    blob, index, uvs, tris, counts = b'', {}, [], [], []
    for L in range(4):
        Ns = nets(L); base = 0; lv = {'pieces': {}, 'uv': [], 'tri': []}; n_t = 0
        for pi, piece in enumerate(PIECES):
            N = Ns[piece]
            if not N: continue
            n = len(N.uv); lv['uv'] += [(u, v, pi) for u, v in N.uv]; lv['tri'] += [tuple(i + base for i in t) for t in N.tri]; cuts = []
            for cut in CUTS[piece]:
                P = place(N, cut); nr = normals(P, N.tri); cuts.append(len(blob) // 16); ao = occl(P + nr * .002, nr) if piece in ('TOP', 'LEGS', 'HEAD', 'HAND', 'HAIR') else np.ones(n) * .95
                if piece == 'TAIL': ao = .7 + .3 * ss(1.0, .5, P[:, 1]) * .9 + .0
                tx, ty, tw, th = T[piece, cut]; uv = np.array(N.uv); pu = PAD(uv, tw, th); m = sample(gaussian_filter(Sm[ty:ty + th, tx:tx + tw], (2, 2, 0)), pu[:, 0], pu[:, 1])
                q = np.clip(np.round(P * 8000), -32767, 32767).astype('<i2'); b = np.zeros((n, 16), np.uint8); b[:, :6] = q.view(np.uint8).reshape(n, 6); b[:, 6:9] = np.round(nr * 127).astype(np.int8).view(np.uint8); b[:, 9] = u8(ao); b[:, 10] = [s[0] | s[1] << 4 for s in N.sk]; b[:, 11] = [round(max(0, min(1, s[2])) * 255) for s in N.sk]; b[:, 12:16] = u8(m); blob += b.tobytes()
            lv['pieces'][piece] = dict(at=base, n=n, cuts=cuts, tris=len(N.tri)); base += n; n_t += len(N.tri)
        counts.append((n_t, base)); index[L] = dict(pieces=lv['pieces'], n=base); uvs.append(np.round(np.array(lv['uv']) * [65535, 65535, 1]).astype('<u2').tobytes()); tris.append(np.array(lv['tri'], '<u2').tobytes())
    b64 = lambda b: base64.b64encode(b).decode(); tiles = {p: [list(T[p, c]) for c in CUTS[p]] for p in PIECES}
    with open(os.path.join(ROOT, 'js/world/toolbox/life/figures/wardrobe-data.js'), 'w') as f: f.write('// GENERATED by tools/people/wardrobe.py: do not edit. The people\'s pieces, three levels of detail: see wardrobe.js.\nexport const WARDROBE = ' + json.dumps(dict(pieces=PIECES, cuts=CUTS, tiles=tiles, sheet=2048, tailOf=[TAILS[c]['of'] for c in TAILS], levels=[dict(**index[L], uv=b64(uvs[L]), tri=b64(tris[L])) for L in range(4)]), separators=(',', ':')) + f";\nexport const CORNERS = '{b64(blob)}';\n")
    print('triangles, corners a level (every piece):', counts, '·', len(blob) // 1024, 'KB of corners')
if __name__ == '__main__': main()
