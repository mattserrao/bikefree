"""The cast: four men and four women, each his own face on his sex's body. Every Rocketbox head of a sex is laid out alike on its sheet, so a face is carried over by its place there: shape and colour both.
Skin is painted rather than photographed: pores and blotches gone, the big forms kept, warmth put back by hand. All skin is brought to one tone (REF); the game gives each his own, or the kit's."""
import numpy as np, glob, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
from lib import *
Image.MAX_IMAGE_PIXELS = None
B = 'Bip01 '; REF = np.array([.60, .34, .215])      # linear: js/world/rider.js's own skin
# name: face from, natural skin (linear), its hair, how far the build leans from the sex's own (−1 slight … 1 broad)
CAST = {
    'm1': dict(sex='m', face='Sports_Male_04', tone=(.56, .315, .205), hair='dark', lean=.1),
    'm2': dict(sex='m', face='Male_Adult_16', tone=(.68, .42, .30), hair='blond', lean=-.25),
    'm3': dict(sex='m', face='Male_Adult_10', tone=(.55, .335, .19), hair='black', lean=-.1),
    'm4': dict(sex='m', face='Male_Adult_12', tone=(.150, .068, .038), hair='black', lean=.3),
    'f1': dict(sex='f', face='Female_Adult_01', tone=(.68, .41, .29), hair='blond', lean=0),
    'f2': dict(sex='f', face='Female_Adult_07', tone=(.60, .355, .235), hair='brown', lean=.15),
    'f3': dict(sex='f', face='Female_Adult_11', tone=(.55, .33, .185), hair='black', lean=-.2),
    'f4': dict(sex='f', face='Female_Party_02', tone=(.205, .096, .054), hair='black', lean=.1),
}
BASE = dict(m='Sports_Male_01', f='Sports_Female_01')
toLin = lambda c: np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4)
toS = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def prefix(rb, n): return glob.glob(f'{rb}/Assets/Avatars/*/{n}/Textures/*_head_color.tga')[0][:-len('_head_color.tga')]

def sheetUV(b): uv = b.uv.copy(); uv[..., 1] = 1 - uv[..., 1]; return np.clip(uv, .0005, .9995)
def oval(uv, cu=.5, cv=.325, ru=.205, rv=.185, soft=.35): r = np.hypot((uv[..., 0] - cu) / ru, (uv[..., 1] - cv) / rv); return S(1, 1 - soft, r)

def graft(b, o, W=1024):
    """o's face on b's skull (both with Bip01 rigs of one sex): each corner of b's head goes where o has the same place of the sheet."""
    uo, ub = sheetUV(o), sheetUV(b); mo = o.mat == 1; R = raster(uo[mo], W, W); P = texels(R, o.v.astype(np.float32), o.f[mo]); on = R[0] >= 0; P = bleed(P, on, 8); mb = b.mat == 1; f = b.f[mb]; u = ub[mb]
    def at(q): x = np.clip(q * W - .5, 0, W - 1.001); i = x.astype(int); d = x - i; g = lambda a, c: P[i[..., 1] + c, i[..., 0] + a]; return (g(0, 0) * (1 - d[..., :1]) + g(1, 0) * d[..., :1]) * (1 - d[..., 1:]) + (g(0, 1) * (1 - d[..., :1]) + g(1, 1) * d[..., :1]) * d[..., 1:]
    w = np.maximum(oval(u), ((u[..., 1] > .60) & (u[..., 0] < .36)) * 1.); new, k, c = np.zeros_like(b.v), np.zeros(len(b.v)), np.zeros(len(b.v)); q = at(u)
    for i in range(3): np.add.at(new, f[:, i], q[:, i]); np.add.at(k, f[:, i], w[:, i]); np.add.at(c, f[:, i], 1)
    m = c > 0; new[m] /= c[m][:, None]; k[m] /= c[m]; d = (new - b.v) * k[:, None]; bad = np.linalg.norm(new - b.v, axis=1) > .05; d[bad & m] = 0; b.v = b.v + np.where(m[:, None], d, 0); return b

def smile(b):
    """A friendlier rest face: the mouth's corners up and out, the cheeks with them."""
    for k, d in ((('LMouthCorner',), (.004, .0055, -.002)), (('RMouthCorner',), (-.004, .0055, -.002)), (('LCheek', 'LMasseter'), (.001, .0028, .001)), (('RCheek', 'RMasseter'), (-.001, .0028, .001))): b.v += b.weight(*k)[:, None] * np.array(d)

def soften(b, sex):
    """A game's face, not a scan's: eyes a little larger, mouth at ease, the hard lines eased."""
    smile(b); b.v += b.weight('MBottomLip', 'LMouthBottom', 'RMouthBottom')[:, None] * np.array([0, .0020, 0]); e = [b.j[B + s + 'Eye'].copy() for s in 'LR']; g = .20 if sex == 'f' else .15
    for c in e: d = b.v - c - np.array([0, 0, .006]); r = np.linalg.norm(d * [1, 1.1, 1], axis=1); b.v += d * [1, 1, .55] * (g * S(.030, .012, r))[:, None]
    return b

def lum(c): return c @ np.array([.2126, .7152, .0722])

def island(b, W):
    """The sheet's own pieces on b's head: which texels are the face and scalp, and which the mouth's inside and the eyes."""
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
    m = b.mat == 1; uv = sheetUV(b)[m]; f = b.f[m]; key = np.round(uv * 8192).astype(np.int64); key = key[..., 0] * 100000 + key[..., 1]; u, inv = np.unique(key, return_inverse=True); inv = inv.reshape(-1, 3); e = np.concatenate([inv[:, [0, 1]], inv[:, [1, 2]]]); _, lab = connected_components(sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(u),) * 2)); tl = lab[inv[:, 0]]; c = uv.mean(1); main = tl[np.argmin(np.hypot(c[:, 0] - .5, c[:, 1] - .45))]; R = raster(uv, W, W)[0]; on = R >= 0; face = np.zeros((W, W), bool); face[on] = (tl == main)[R[on]]; return on, face, tl == main

def paint(rb, base, face, W=2048, b=None):
    """→ the head's sheet: colour (sRGB, skin at REF), normal, and what is hair (R), beard (G), neither (B: eyes, mouth)."""
    pf, pb = prefix(rb, face), prefix(rb, base); g = lambda p, q: np.asarray(Image.open(f'{p}_{q}.tga').convert('RGB').resize((W, W), Image.LANCZOS), np.float32) / 255
    c, n = g(pf, 'head_color'), g(pf, 'head_normal') * 2 - 1; cb, nb = g(pb, 'head_color'), g(pb, 'head_normal') * 2 - 1
    y, x = np.mgrid[0:W, 0:W] / W; uv = np.stack([x, y], -1); fw = oval(uv, .5, .33, .24, .22, .3)[..., None]; L = toLin(c); ly = lum(L); skinRef = np.median(L[(np.hypot((x - .5) / .10, (y - .40) / .05) < 1)], 0)      # (cheeks and upper lip)
    r = ly / lum(skinRef)
    # hair: above the face's own line, where it is darker than skin or has no skin's hue
    sat = (c.max(-1) - c.min(-1)) / (c.max(-1) + 1e-4); above = S(.44, .40, y) ; out = 1 - oval(uv, .5, .335, .225, .205, .22); dark = S(.62, .36, gf(r, W / 400)); fair = lum(skinRef) > .28 and np.median(ly[(x < .12) & (y > .1) & (y < .3)]) > .16
    tem = hairline(x, y); deep = hairline(x, y + .035) * S(.47, .43, y); fair = fair or face in FAIR; hair = np.maximum(tem, 0) if fair else np.maximum(np.maximum(dark * out * above, tem * S(.9, .5, gf(r, W / 300))), deep); ears = np.maximum(np.exp(-(((np.abs(x - .5) - .262) / .032) ** 2 + ((y - .355) / .072) ** 2) ** 2), 0); hair = np.clip(hair, 0, 1) * (1 - ears) * (y < .5)
    hair = gf(hair, W / 900)
    isl = island(b, W) if b is not None else None; near = cv2.dilate((isl[0] & ~isl[1]).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0 if isl else None; inner = near & ~isl[1] if isl else (y > .59) & (x < .36)      # (mouth and eyes, low on the left)
    # brows
    brow = np.exp(-(((np.abs(x - .5) - .052) / .045) ** 2 + ((y - .250) / .022) ** 2) ** 2) * S(.80, .50, gf(r, W / 900) / np.maximum(gf(r, W / 50), .05)) * (1 - hair)
    # skin: everything that is not hair, painted smooth
    sk = np.clip(1 - hair, 0, 1) * ~inner; base8 = (np.clip(c, 0, 1) * 255).astype(np.uint8); s = base8
    for _ in range(3): s = cv2.bilateralFilter(s, 0, 26, W / 260)
    s = s.astype(np.float32) / 255; Ls = toLin(s); big = np.stack([gf(Ls[..., i] * sk, W / 22) for i in range(3)], -1) / np.maximum(gf(sk, W / 22), 1e-3)[..., None]; feature = Ls / np.maximum(big, 1e-3)      # (what the features do to the tone, without the photograph's own light)
    dk = lum(skinRef) < .12; feature = np.clip(feature, .18 if not dk else .30, 1.45 if not dk else 1.3); k = np.full(3, .92 if not dk else .80); low = S(.50, .56, y)[..., None]; feature = feature * (1 - low) + low; sock = np.exp(-(((np.abs(x - .5) - .055) / .040) ** 2 + ((y - .262) / .016) ** 2)) * S(.30, .55, lum(feature)); feature = feature + (np.maximum(feature, .80) - feature) * sock[..., None]; lobe = (np.exp(-(((np.abs(x - .5) - .247) / .016) ** 2 + ((y - .388) / .022) ** 2)) > .4)[..., None]; feature = np.where(lobe, np.clip(feature.mean(-1, keepdims=True), .75, 1.05), feature); P = REF * feature ** k
    cheek = np.exp(-(((np.abs(x - .5) - .105) / .050) ** 2 + ((y - .375) / .040) ** 2)); nose = np.exp(-(((x - .5) / .030) ** 2 + ((y - .345) / .022) ** 2)); warm = (.55 * cheek + .45 * nose + .6 * ears)[..., None]; P = P * (1 + warm * np.array([.10, -.13, -.12])); fore = np.exp(-(((x - .5) / .10) ** 2 + ((y - .19) / .05) ** 2))[..., None]; P = P * (1 + .05 * fore)
    lips = np.exp(-(((x - .5) / .050) ** 2 + ((y - .405) / .020) ** 2) ** 2) * S(1.02, 1.25, (Ls[..., 0] / np.maximum(Ls[..., 1], .01)) / (skinRef[0] / skinRef[1])); P = P * (1 + lips[..., None] * np.array([.02, -.22, -.14]))
    # hair: its strands, a little broader, as grey for the game to dye
    h8 = base8
    for _ in range(2): h8 = cv2.bilateralFilter(h8, 0, 22, W / 700)
    hl = lum(toLin(h8.astype(np.float32) / 255)); loc = gf(hl * hair, W / 30) / np.maximum(gf(hair, W / 30), 1e-3); st = np.clip((hl + .01) / (loc + .01), .35, 2.2) ** .8; H3 = REF * st[..., None] * .85      # (in skin's own hue, so no grey edge where the two meet)
    out3 = P * (1 - hair[..., None]) + H3 * hair[..., None]; bl = np.clip(brow, 0, 1)[..., None]; out3 = out3 * (1 - bl) + REF * .62 * bl; eyes = toLin(np.clip((c - .5) * 1.10 + .60, 0, 1)) * np.array([.96, 1, 1.02]); out3 = np.where(inner[..., None], eyes, out3)
    beard = beardField(x, y) * (1 - hair); mask = np.stack([np.maximum(hair, brow), beard * ~inner, inner * 1.], -1)
    nn = np.stack([gf(n[..., i], W / 420) for i in range(3)], -1); nn[..., :2] *= .8; nh = n * [1.1, 1.1, 1]; N = unit(nn * (1 - hair[..., None]) + nh * hair[..., None])
    return toS(np.clip(out3, 0, 1)), N.astype(np.float32), mask.astype(np.float32)

FAIR = ('Male_Adult_16', 'Female_Adult_01')
def hairline(x, y):
    """Where hair grows, for a fair head whose own colour does not tell: over the brow, down before the ear, and round behind it to the nape."""
    a = np.abs(x - .5); top = .135 + .10 * S(.06, .17, a) + .10 * S(.17, .215, a) + .10 * S(.285, .30, a); return S(.008, -.008, y - top)
def beardField(x, y):
    a = np.abs(x - .5); jaw = S(.335, .375, y) * S(.485, .455, y) * S(.215, .185, a); cheek = S(.0, .03, y - (.385 - .05 * S(.09, .19, a))); lip = np.exp(-((a / .042) ** 2 + ((y - .408) / .013) ** 2) ** 2); mous = np.exp(-((a / .060) ** 2 + ((y - .385) / .013) ** 2) ** 2); return np.clip(np.maximum(jaw * cheek * S(.02, .06, a + (y - .40) * 1.4), mous) * (1 - lip), 0, 1)

def bodySheet(rb, base, W=2048):
    """The body's own half of the sheet: smooth skin at REF with its muscles' shading, and the normals eased."""
    p = prefix(rb, base); g = lambda q: np.asarray(Image.open(f'{p}_{q}.tga').convert('RGB').resize((W, W), Image.LANCZOS), np.float32) / 255; c = (g('body_color') * 255).astype(np.uint8); n = g('body_normal') * 2 - 1
    for _ in range(3): c = cv2.bilateralFilter(c, 0, 24, W / 240)
    L = toLin(c.astype(np.float32) / 255); big = np.stack([gf(L[..., i], W / 14) for i in range(3)], -1); f = np.clip(L / np.maximum(big, 1e-3), .35, 1.5); P = REF * f.mean(-1, keepdims=True) ** .9 * (f / f.mean(-1, keepdims=True)) ** .5
    n = np.stack([gf(n[..., i], W / 600) for i in range(3)], -1) * [1.15, 1.15, 1]; return toS(np.clip(P, 0, 1)), unit(n).astype(np.float32)

def close(b):
    """The round place on the back of her head where the bun stood: closed with the hair beside it."""
    E = {}; n0 = len(b.v); back = b.j[B + 'Head'][1]
    for t in np.where(b.mat == 1)[0]:
        for i in range(3): E[(b.f[t, i], b.f[t, (i + 1) % 3])] = (t, i)
    edge = {a: (c, t, i) for (a, c), (t, i) in E.items() if (c, a) not in E and b.v[a, 1] > back + .06 and b.v[a, 2] < -.06}; seen = set()
    for a0 in list(edge):
        if a0 in seen: continue
        loop = []; a = a0
        while a in edge and a not in seen: seen.add(a); loop.append(a); a = edge[a][0]
        if a != a0 or len(loop) < 5: continue
        mid = b.v[loop].mean(0); out = unit(mid - np.array([0, back + .09, -.0])); mid = mid + out * .006; k = len(b.v); b.v = np.r_[b.v, mid[None]]; b.w = np.r_[b.w, b.w[loop].mean(0)[None]]; t, i = edge[a0][1:]; u = b.uv[t, i]; F = [[edge[q][0], q, k] for q in loop]; U = [[b.uv[edge[q][1], (edge[q][2] + 1) % 3], b.uv[edge[q][1], edge[q][2]], b.uv[edge[q][1], edge[q][2]]] for q in loop]; b.f = np.r_[b.f, np.array(F)]; b.uv = np.r_[b.uv, np.array(U)]; b.mat = np.r_[b.mat, np.ones(len(F), b.mat.dtype)]; print('closed a hole of', len(loop))

def person(rb, npz, name):
    c = CAST[name]; b = Body(f'{npz}/{BASE[c["sex"]]}.npz'); o = Body(f'{npz}/{c["face"]}.npz'); b = graft(b, o)
    if c['sex'] == 'f': u = sheetUV(b)[..., 0].mean(1); ok = np.ones(len(b.f), bool); ok[b.mat == 1] = island(b, 1024)[2]; keep = ok | (u < .40) | (b.v[b.f].mean(1)[:, 1] < b.j[B + "Head"][1]); b.f, b.uv, b.mat = b.f[keep], b.uv[keep], b.mat[keep]; close(b)      # (her own bun: hair is a choice)
    return soften(b, c['sex']), c
