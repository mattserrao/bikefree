"""Look test, method B: what is painted and modelled by hand on the sculpted body: skin, eyes, brows, lips, stubble, hair; a T-shirt, jeans and shoes cut and draped from it. Landmarks are read off the sculpt (metres, standing)."""
import numpy as np
from scipy.ndimage import gaussian_filter as gf
from lib import *
B = 'Bip01 '
FACE = dict(eye=(.033, 1.579, .122), brow=1.598, mouth=1.5077, lip=(.0305, .0085, .0105), nose=1.548, ear=(.078, 1.557, .035), chin=1.470)

def hairline(p):
    """> 0 where hair grows: a short cut with a clean line round the temples and ears, tapering at the nape."""
    a = np.abs(p[:, 0]); y, z = p[:, 1], p[:, 2]; front = y - (1.640 - .016 * S(.02, .055, a)); side = np.minimum(.088 - .030 * S(1.60, 1.56, y) - z, y - (1.585 - .012 * S(.06, .02, z))); nape = np.minimum(.020 - z, y - 1.508); e = np.array(FACE['ear']); ear = np.hypot(y - e[1], z - e[2]) - .030 + .2 * (a < .066)
    return np.minimum(np.maximum(np.maximum(front, side), nape), np.where(ear < 0, ear, 9))

def skinPaint(q, n, cav, tone=(.83, .615, .50), stubble=.55, hair=(.23, .15, .095), brows=1.):
    """Colour (sRGB) on the bare skin, by place."""
    a, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; G = lambda cx, cy, cz, r: np.exp(-(((a - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) / r ** 2)); c = np.tile(np.array(tone), (len(q), 1)); nz = noise3(q * 38) * .5 + noise3(q * 90, 2) * .3 + noise3(q * 240, 4) * .2; c *= (1 + .035 * nz)[:, None]
    red = .55 * G(.045, 1.545, .115, .026) + .65 * G(0, 1.548, .160, .016) + .7 * G(.080, 1.56, .035, .026) * (a > .07) + .25 * G(0, 1.475, .135, .02); head = y > 1.44; red *= head
    hand = S(.37, .41, a) * (y < .95); red += .35 * hand + .30 * np.exp(-((y - .47) / .05) ** 2) * (a < .3) + .22 * np.exp(-((y - 1.07) / .05) ** 2) * (a > .25); c *= 1 - red[:, None] * np.array([.03, .21, .24])
    c *= (1 + .55 * np.clip(cav, -.5, .35))[:, None]                                                           # (hollows deeper, ridges lighter: the sculpt's own forms, painted)
    eye = np.hypot((a - .033) / 1.5, y - 1.5795); sock = np.exp(-(eye / .0125) ** 2) * (z > .09); c *= 1 - sock[:, None] * np.array([.20, .29, .27]); lash = np.exp(-((eye - .0085) / .0016) ** 2) * (y > 1.577) * (z > .09) * (a < .052); c *= 1 - .78 * lash[:, None]
    lw, up, lo = FACE['lip']; t = np.clip(a / lw, 0, 1); dy = y - FACE['mouth']; top = up * (1 - t ** 2.2) * (1 - .22 * np.exp(-(a / .005) ** 2)); bot = lo * (1 - t ** 2.6); lip = np.where(dy > 0, S(top + .0012, top - .0012, dy), S(bot + .0015, bot - .0015, -dy)) * (a < lw) * (z > .11); c = c * (1 - .72 * lip[:, None]) + .72 * lip[:, None] * np.array([.70, .40, .36]) * (1 - .22 * (dy > 0))[:, None]; c *= 1 - .62 * (np.exp(-(dy / .0011) ** 2) * (a < lw + .002) * (z > .11))[:, None]
    c *= 1 - .7 * (np.exp(-(((a - .0095) / .0045) ** 2 + ((y - 1.5375) / .0028) ** 2)) * (z > .13))[:, None]
    u = (a - .012) / .046; by = FACE['brow'] + .0055 * np.sin(np.clip(u, 0, 1) * 2.4) - .004 * np.clip(u - .6, 0, 1); th = .0052 * np.clip(1.15 - u, .15, 1) * S(-.08, .10, u); st = np.clip(.80 + .38 * noise3(np.stack([(a * .62 + (y - by) * .78) * 950, (a * .78 - (y - by) * .62) * 120, a * 0], 1), 11), .3, 1); brow = S(1.25, .6, np.abs(y - by) / np.maximum(th, 1e-5)) * (u > -.1) * (u < 1.06) * (z > .07) * st * brows
    h = np.array(hair); c = c * (1 - .88 * brow[:, None]) + .88 * brow[:, None] * h * .9
    jaw = S(1.522, 1.500, y + .35 * (.13 - z) * (a > .03)) * S(1.440, 1.462, y) * S(.030, .060, z) * (1 - lip); jaw = np.maximum(jaw, .9 * np.exp(-(((y - 1.5235) / .0065) ** 2)) * (a < .034) * (z > .12) * (1 - lip)) * S(.0, .004, np.abs(dy) + .004 * (a > lw)); spk = .55 + .45 * (noise3(q * 900, 7) > -.1); c = c * (1 - stubble * .62 * (jaw * spk)[:, None]) + stubble * .62 * (jaw * spk)[:, None] * np.array([.30, .24, .21])
    f = S(-.010, .010, hairline(q) + .004 * noise3(q * 200, 8)) * (y > 1.49) * np.clip(.35 + 1.1 * S(1.515, 1.56, y) , 0, 1); th2 = np.arctan2(q[:, 0], z - .03); s2 = .80 + .30 * noise3(np.stack([th2 * 46, y * 60, th2 * 0], 1), 5) + .12 * noise3(q * 300, 6); c = c * (1 - .93 * f[:, None]) + .93 * f[:, None] * h * s2[:, None]
    return np.clip(c, 0, 1), f, lip

def eyePaint(q, side):
    """The eyeball from the front: white, iris, pupil and the light in it."""
    r = np.hypot(q[:, 0], q[:, 1]); c = np.tile(np.array([.86, .84, .81]), (len(q), 1)); c *= (1 - .18 * S(.006, .012, r))[:, None]; iris = S(.0062, .0056, r); ir = np.array([.30, .36, .34]) * (.62 + .55 * S(.002, .0055, r) + .14 * np.sin(np.arctan2(q[:, 1], q[:, 0]) * 26))[:, None] * (1 - .6 * S(.0048, .0060, r))[:, None]; c = c * (1 - iris[:, None]) + ir * iris[:, None]; c *= 1 - .96 * S(.0027, .0022, r)[:, None]; gl = np.exp(-(((q[:, 0] + .0016) ** 2 + (q[:, 1] - .0022) ** 2) / .0009 ** 2)); return np.clip(c * (1 - .35 * S(.001, .006, q[:, 1]))[:, None] + gl[:, None], 0, 1)

def cavity(v, f):
    """How hollow (−) or proud (+) the sculpt is at each corner, at two sizes."""
    n = normals(v, f); o = 0
    for t, w in ((3, 260.), (14, 90.)): o = o + ((v - smooth(v, f, 1., t)) * n).sum(1) * w
    return np.clip(o, -1, 1)

def paint(_):
    def tex(W, Hh, X):
        b = X['body']; raw = np.load('/tmp/look/w/bodyB.npz'); v0 = raw['v'].astype(float); R = X['raster']; f = b.f; p = texels(R, v0.astype(np.float32), f); on = X['on']; n = texels(R, normals(v0, f).astype(np.float32), f); cv = texels(R, cavity(v0, f)[:, None].astype(np.float32), f)[..., 0]
        col = np.zeros((Hh, W, 3), np.float32); c, hr, lip = skinPaint(p[on].astype(float), n[on], cv[on]); col[on] = c; et = raw['eye'][np.maximum(R[0], 0)] & on; q = p[et].astype(float); J = {s: raw['j'][list(raw['jn']).index(f'{B}{s}Eye')] for s in 'LR'}
        for s, sg in (('L', 1), ('R', -1)): m = q[:, 0] * sg > 0; t = col[et]; t[m] = eyePaint(q[m] - J[s], s); col[et] = t
        h = np.zeros(on.shape, np.float32); hh = .00005 * noise3(p[on] * 700.) + .00006 * noise3(p[on] * 380., 3); th2 = np.arctan2(p[on][:, 0], p[on][:, 2] - .03); hh = hh * (1 - hr) + hr * .0006 * noise3(np.stack([th2 * 46, p[on][:, 1] * 60, th2 * 0], 1), 5); hh -= lip * .00025 * np.abs(np.sin(p[on][:, 0] * 2400)); h[on] = hh; h[et] = 0; return col, bump(h, p, on).astype(np.float32)
    return tex

# ---------- the fan's clothes: cut from the body, hung from the chest and the hips
SLEEVE, HEM, CUFF = .66, .790, .062
def zones(p, pl):
    arm = pl.arm(p); y = p[:, 1]; col = pl.collar(p) - .060; shirt = (arm < SLEEVE) & (y > HEM) & (col > 0); jean = ~shirt & (y <= HEM) & (y > CUFF) & (arm < .5); shoe = y <= CUFF; return shirt, jean, shoe, arm, col
def dress(b, W, pl):
    """→ the clothed figure's pieces joined: skin (head, arms), T-shirt, jeans, shoes; a_p keeps where each corner lay on the bare body (the paint goes by it)."""
    p = b.v.copy(); M = dict(v=p.copy(), f=b.f, c_uv=b.uvA, a_w=W, a_p=p, a_acc=np.zeros((len(p), 1))); arm = pl.arm(p); n = b.normals(); armW = b.weight('UpperArm', 'Forearm', 'Hand', 'Finger')
    # the hair stands off the scalp, in locks
    h = hairline(p); th = np.arctan2(p[:, 0], p[:, 2] - .03); lift = (.0125 * S(0, .022, h) + .0045 * S(.004, .03, h) * noise3(np.stack([th * 5, p[:, 1] * 26, p[:, 2] * 26], 1), 3)) * S(1.53, 1.60, p[:, 1]); skin = dict(M, v=p + n * lift[:, None]); fr = S(1.632, 1.66, p[:, 1]) * S(.04, .10, p[:, 2]); skin['v'] = skin['v'] + np.stack([.006 * fr, .010 * fr, .007 * fr], 1)
    col = lambda m: pl.collar(m['a_p']) - .060; ar = lambda m: pl.arm(m['a_p']); head = cut(skin, .014 - col(skin)); hands = cut(skin, ar(skin) - SLEEVE + .06)
    # T-shirt
    s = cut(M, SLEEVE - arm); s = cut(s, s['a_p'][:, 1] - HEM); s = cut(s, col(s)); q = s['a_p']; nn = normals(s['v'], s['f']); ap = pl.arm(q); aw = S(.05, .3, ap); v = s['v'] + nn * (.010 + .010 * aw + .010 * S(.3, .66, ap))[:, None]; tor = ap < .02; zc = .012; a = np.arctan2(v[:, 0], v[:, 2] - zc); r = np.hypot(v[:, 0], v[:, 2] - zc); bins = ((a + np.pi) / (2 * np.pi) * 48).astype(int) % 48; rt = r.copy()
    for k in range(48):
        m = tor & np.isin(bins, [(k - 1) % 48, k, (k + 1) % 48]); ys = v[m, 1]; o = np.argsort(-ys); ok = ys[o] < 1.31; cm = np.maximum.accumulate(np.where(ok, r[m][o], 0)); me = tor & (bins == k); 
        if m.any(): rt[me] = np.maximum(r[me], .965 * np.interp(-v[me, 1], -ys[o], cm))
    g = rt / np.maximum(r, 1e-4); v[:, 0] *= g; v[:, 2] = zc + (v[:, 2] - zc) * g; isB = np.zeros(len(v)); isB[np.unique([[x, y] for x, y, _, _ in border(s)])] = 1; s['v'] = rim(dict(s, v=v), 8); s['v'] = smooth(s['v'], s['f'], 1 - isB, 10); s = hem(s, lambda p: np.ones(len(p), bool), depth=.006)
    # jeans, a little wide at the foot
    j = cut(M, .935 - p[:, 1]); j = cut(j, .5 - ar(j)); j = cut(j, j['a_p'][:, 1] - CUFF); q = j['a_p']; nn = normals(j['v'], j['f']); off = .007 + .010 * S(.93, .78, q[:, 1]) + .012 * S(.55, .25, q[:, 1]) + .010 * S(.30, .09, q[:, 1]); isB = np.zeros(len(q)); isB[np.unique([[x, y] for x, y, _, _ in border(j)])] = 1; j['v'] = smooth(j['v'] + nn * off[:, None], j['f'], 1 - .8 * isB, 14); j = hem(j, lambda p: np.ones(len(p), bool), depth=.006)
    # shoes: the foot rounded off, on a sole
    o = cut(M, .125 - p[:, 1]); nn = normals(o['v'], o['f']); v = smooth(o['v'], o['f'], S(.12, .08, o['v'][:, 1]), 30); v = v + normals(v, o['f']) * .011; v[:, 1] = np.maximum(v[:, 1], .0); o['v'] = v
    return join([{k: m[k] for k in ('v', 'f', 'c_uv', 'a_w', 'a_p', 'a_acc')} for m in (head, hands, s, j, o)])
def clothFolds(p, arm):
    y, a = p[:, 1], np.abs(p[:, 0]); w = noise3(p * 8) * .9 + noise3(p * 19, 3) * .4; rg = lambda x: .5 + .42 * np.cos(2 * x) + .08 * np.cos(4 * x); A = np.stack([np.sign(p[:, 0]) * .150, np.full(len(p), 1.235), np.full(len(p), .0)], 1); d = p - A; r = np.linalg.norm(d, axis=1); th = np.arctan2(d[:, 1], a - .15); h = .0050 * np.exp(-((r - .09) / .060) ** 2) * rg(th * 3.0 + w * 1.5) * (arm < .25)
    h += .0042 * S(1.10, .90, y) * rg(np.arctan2(p[:, 0], p[:, 2]) * 3.2 + w * 1.1 + y * 5) * (y > HEM) * (arm < 0); h += .0032 * np.exp(-((y - .93) / .07) ** 2) * rg(y * 46 + w * 2.4 + a * 8) * (arm < 0); h += .0030 * S(.05, .3, arm) * rg(arm * 9 + w * 1.8 + p[:, 2] * 20)
    leg = y < HEM; h += leg * (.0045 * np.exp(-((y - .47) / .060) ** 2) * rg(y * 60 + w * 2.6) * S(.02, -.03, p[:, 2] + .01) + .0065 * S(.24, .10, y) * rg(y * 72 + w * 2.8 + p[:, 2] * 12) + .0045 * np.exp(-((y - .765) / .05) ** 2) * rg((a * .8 + y) * 44 + w * 2) + .0016 * rg(y * 18 + a * 16 + w * 2)); return h
def paintFan(_):
    def tex(W, Hh, X):
        from rider_build import Place
        b = X['body']; R = X['raster']; p = X['pos']; on = X['on']; q = p[on].astype(float); raw = np.load('/tmp/look/w/bodyB.npz'); n = texels(R, b.normals().astype(np.float32), b.f); cv = texels(R, cavity(b.v, b.f)[:, None].astype(np.float32), b.f)[..., 0]; c, hr, lip = skinPaint(q, n[on], cv[on], stubble=.35, hair=(.34, .22, .13)); col = np.zeros((Hh, W, 3), np.float32); pl = Place(b); shirt, jean, shoe, arm, cl = zones(q, pl); h = clothFolds(q, arm) * (shirt | jean); line = np.zeros(len(q)); y = q[:, 1]; a = np.abs(q[:, 0]); sm = lambda d, w=.0013: np.exp(-(d / w) ** 2)
        line += shirt * (sm(y - HEM - .018) + sm(arm - SLEEVE + .055, .006) * (arm > .3) + sm(cl - .016) + .8 * sm(arm - .02, .008) * (y < 1.42)); line += jean * (sm(q[:, 2] - .005 - .02 * (y - .4), .0016) * 1.0 + sm(y - CUFF - .016)); wear = jean * (.16 * np.exp(-((y - .60) / .11) ** 2) * S(.0, .07, q[:, 2]) + .10 * np.exp(-((y - .44) / .05) ** 2) * S(.0, .07, q[:, 2])); H0 = np.zeros(on.shape, np.float32); H0[on] = h; cav = np.clip((H0 - gf(H0, W / 150))[on] / .0022, -1, 1); weave = jean * .035 * noise3(q * 420, 9); g = np.clip(.74 * (1 + .20 * cav - .30 * np.clip(line, 0, 1) + wear + weave), .1, 1); cloth = shirt | jean; c[cloth] = g[cloth][:, None]; sole = y < .020; c[shoe] = np.where(sole[:, None], .90, .30 + .30 * (np.sin(q[:, 2] * 300) > .2)[:, None] * (q[:, 2] > .02)[:, None] * (a < .24)[:, None])[shoe]; col[on] = c
        et = raw['eye'][np.maximum(R[0], 0)] & on; qe = p[et].astype(float)
        for s, sg in (('L', 1), ('R', -1)): m = qe[:, 0] * sg > 0; t = col[et]; t[m] = eyePaint(qe[m] - b.j[f'{B}{s}Eye'], s); col[et] = t
        th2 = np.arctan2(q[:, 0], q[:, 2] - .03); hh = (h - .0008 * np.clip(line, 0, 1)) * cloth + ~cloth * (hr * .0012 * noise3(np.stack([th2 * 46, y * 60, th2 * 0], 1), 5) + (1 - hr) * .00012 * noise3(q * 500)); H0[on] = hh; H0[et] = 0; k = np.zeros((Hh, W, 3), np.float32); kk = np.zeros((len(q), 3), np.float32); kk[shirt, 0] = 1; kk[jean, 1] = 1; k[on] = kk; return col, bump(H0, p, on).astype(np.float32), k
    return tex
