"""Look test: a rider for the game from a body: seated, dressed (jersey and bib shorts with hems, mitts, socks), helmet, glasses, one sheet of colour, folds and kit areas.
  python3 rider_build.py a <body.npz> <textures folder + prefix> <out name>     → models/look/<out>.bin, -color, -normal, -mask.webp"""
import sys, os, numpy as np
from PIL import Image
from lib import *
from rider_pose import *
import helmet as H, quick
Image.MAX_IMAGE_PIXELS = None
SW = {'shell': (.445, .88), 'accent': (.475, .88), 'liner': (.505, .88), 'strap': (.535, .88), 'lens': (.445, .93), 'frame': (.475, .93)}      # flat patches, in the body sheet's own 0–1 (an empty corner of it)

SWB = {k: (1.95, .04 + .055 * i) for i, k in enumerate(SW)}      # (method B's sheet keeps a strip on its right for them)

class Place:
    """Where on the body a point lies (standing): the lines the clothes end on."""
    def __init__(s, b): s.j = b.j; s.P, s.N = b.j[B + 'Pelvis'], b.j[B + 'Neck'] + np.array([0, .028, .030]); s.H = s.N[1] - s.P[1]
    def limb(s, p, a, c, side): A, C = s.j[f'{B}{side} {a}'], s.j[f'{B}{side} {c}']; d = C - A; L = np.linalg.norm(d); d = d / L; t = (p - A) @ d / L; r = np.linalg.norm(p - A - np.outer(t * L, d), axis=-1); return t, r, L
    def arm(s, p):      # how far down the upper arm (0 shoulder, 1 elbow, on to 2 at the wrist); −1 off it
        o = np.full(len(p), -1.)
        for q, sg in (('L', 1), ('R', -1)):
            t, r, _ = s.limb(p, 'UpperArm', 'Forearm', q); m = (p[:, 0] * sg > 0) & (r < .14 - .060 * S(.15, .45, t)) & (t > -.3); o = np.where(m, np.minimum(t, 1), o); t2, r2, _ = s.limb(p, 'Forearm', 'Hand', q); m = (p[:, 0] * sg > 0) & (t2 > .0) & (r2 < .075 + .07 * (t2 > .9)) & (t > .8); o = np.where(m, 1 + t2, o)
        return o
    def leg(s, p):
        o = np.full(len(p), -1.)
        for q, sg in (('L', 1), ('R', -1)): t, r, _ = s.limb(p, 'Thigh', 'Calf', q); t2, _, _ = s.limb(p, 'Calf', 'Foot', q); m = (p[:, 0] * sg >= 0) & (p[:, 1] < s.P[1] + .05) & (r < .22); o = np.where(m, np.where(t > 1, 1 + t2, t), o)
        return o
    def collar(s, p): return (s.N[1] + .024 - .36 * (p[:, 2] - s.N[2])) - p[:, 1]
    def hemline(s, p): return s.P[1] + .045 - .030 * S(.03, -.03, p[:, 2])

def folds(p, pl):
    """The jersey's folds, seams, pockets: height in metres, and how much cloth is there."""
    N, P, Hh = pl.N, pl.P, pl.H; u = (p[:, 1] - P[1]) / Hh; front = S(-.02, .05, p[:, 2]); back = 1 - front; ax = np.abs(p[:, 0]); arm = pl.arm(p); h = np.zeros(len(p)); w = noise3(p * 9) * .8 + noise3(p * 21, 3) * .35; ridge = lambda x: (1 - np.abs(np.sin(x))) ** 1.7
    # bent forward: the cloth gathers across the belly and the flanks; the back is drawn smooth, with a few long soft waves
    g = np.exp(-((u - .27) / .15) ** 2); h += .0030 * g * (front * .9 + .55 * S(.08, .15, ax) * back) * ridge(p[:, 1] * 62 + w * 2.3 + ax * 9) * S(-.3, .5, noise3(p * np.array([6, 13, 6]), 5) + .25)
    A = np.stack([np.sign(p[:, 0]) * .165, np.full(len(p), N[1] - .175), np.full(len(p), .0)], 1); d = p - A; r = np.linalg.norm(d, axis=1); th = np.arctan2(d[:, 1], ax - .165); h += .0026 * np.exp(-((r - .085) / .045) ** 2) * ridge(th * 3.2 + w * 1.6) * S(-.1, .5, noise3(p * 14, 9) + .2) * (arm < .3)
    h += .0013 * back * np.exp(-((u - .62) / .22) ** 2) * ridge((ax * .8 - p[:, 1] * .55) * 34 + w * 1.2) * S(.02, .08, ax)
    h += .0016 * S(.05, .25, arm) * S(.75, .6, arm) * ridge(arm * 11 + np.arctan2(p[:, 2], p[:, 1]) * 1.5 + w * 1.4)
    seam = lambda d, q=.0011: np.exp(-(d / q) ** 2); line = np.zeros(len(p)); top = pl.hemline(p)
    # three pockets on the lumbar, each with a slack elastic top
    py = P[1] + .225 - .012 * np.cos(ax * 30); ins = back * (ax < .150) * S(.0, .006, py - p[:, 1]) * (p[:, 1] > top); h += .0022 * ins + .0022 * ins * np.exp(-((py - p[:, 1]) / .014) ** 2); line += back * (ax < .152) * seam(py - p[:, 1], .0016) + ins * (seam(ax - .050) + seam(ax - .150)); line += back * (ax < .150) * (p[:, 1] < py) * seam(py - .016 - p[:, 1]) * .5
    line += front * seam(p[:, 0], .0016) * (u > .1)                                                        # the zip
    line += seam(arm - .02, .006) * (arm > -.3) * (p[:, 1] < N[1]) * .7      # the sleeve and the side panel
    line += (np.abs(arm - .69) < .012) * seam(arm - .69, .004); return h, line

def build(kind, src, skinTex, out, W=4096, house=1):
    global SW
    if kind == 'b': SW = SWB
    Hh = W // 2; b = Body(src); neck(b); proportion(b, (RIG['thigh'], RIG['shin']), (RIG['upperArm'], RIG['forearm']), spine=.95); V, _, R, P = seat(b); V = throat(b, V, R); weights = rig_weights(b); pl = Place(b); p0 = b.v
    uv = b.uv.copy(); uv[..., 1] = 1 - uv[..., 1]; uv = np.clip(uv, .0005, .9995); uv[..., 0] = uv[..., 0] * .5 + .5 * b.mat[:, None] if kind == 'a' else uv[..., 0]
    M = dict(v=V, f=b.f, c_uv=uv, a_p=p0, a_w=weights, a_part=np.full((len(V), 1), 4.))
    SL, LG = .74, .80; fs = lambda m: SL - pl.arm(m['a_p']); fl = lambda m: LG - pl.leg(m['a_p']); fc = lambda m: pl.collar(m['a_p'])
    c = cut(M, fs(M)); c = cut(c, fl(c)); c = cut(c, fc(c))
    isB = np.zeros(len(c['v'])); isB[np.unique([[a, e] for a, e, _, _ in border(c)])] = 1; jer = S(-.004, .004, c['a_p'][:, 1] - pl.hemline(c['a_p'])); n = normals(c['v'], c['f'])
    cleft = .9 * np.exp(-(c['a_p'][:, 0] / .075) ** 2) * S(.02, -.03, c['a_p'][:, 2]) * np.exp(-((c['a_p'][:, 1] - pl.P[1] - .05) / .10) ** 2); away = S(.012, .045, np.abs(c['a_p'][:, 1] - pl.hemline(c['a_p']))); c['v'] = rim(c); sv = smooth(c['v'], c['f'], (1 - isB) * cleft, 40) - c['v']; c['v'] = smooth(c['v'] + n * (sv * n).sum(1)[:, None], c['f'], (1 - isB) * np.clip(cleft * 1.3, 0, 1) * away, 5); n = normals(c['v'], c['f']); sv = smooth(c['v'], c['f'], (1 - isB) * np.clip(.35 + .45 * jer + cleft, 0, 1), 18) - c['v']; c['v'] = smooth(c['v'] + n * (.002 + (sv * n).sum(1))[:, None], c['f'], (1 - isB) * np.clip(cleft * 1.3, 0, 1) * away, 4); n = normals(c['v'], c['f']); arm = pl.arm(c['a_p']); c['v'] += n * (.0016 + .0030 * jer + .0012 * S(.3, .7, arm) * 0)[:, None]; c = hem(c, lambda p: np.ones(len(p), bool), depth=.005)
    head = cut(M, .014 - fc(M)); arms = cut(M, .045 - fs(M)); legs = cut(M, .035 - fl(M)); legs = cut(legs, 1.955 - pl.leg(legs['a_p']))
    for m in (head, arms, legs): m['a_part'][:] = 20.      # (bare: only skin takes the skin's tone; on the cloth what has no kit area is print)
    body = [c, head, arms, legs]
    # the helmet and the glasses, built round his own head as it stands, then carried with it
    hb = b.w[:, [i for i, k in enumerate(b.names) if k == B + 'Head']].sum(1) + sum(b.w[:, i] for i, k in enumerate(b.names) if root_is(b, k, B + 'Head') and k != B + 'Head'); hp = p0[hb > .95]; e = (b.j[B + 'LEye'] + b.j[B + 'REye']) / 2; C = np.array([0, e[1] + .012, (hp[:, 2].max() + hp[:, 2].min()) / 2 - .006]); Rh, Ph = R[B + 'Head'], P[B + 'Head']; J = b.j[B + 'Head']; tip = (hp[:, 1] > e[1] + .05) ; K = H.helmet(hp - C)
    tilt = rotAxis([1, 0, 0], .05); put = lambda v: ((v @ tilt.T + C) - J) @ Rh.T + Ph; I = {k: i for i, k in enumerate(BONES)}
    def flat(m, zone, part, vv=None):
        v = put(m['v']) if vv is None else vv; u = np.array(SW[zone]) * [.5, 1]; w = np.zeros((len(v), len(BONES))); w[:, I['head']] = 1; return dict(v=v, f=m['f'], c_uv=np.tile(u, (len(m['f']), 3, 1)), a_p=np.full_like(v, -9.), a_w=w, a_part=np.full((len(v), 1), part))
    sh = K['shell']; x = np.abs(sh['v'][:, 0]) / K['rx']; two = lambda v: np.maximum(.012 + .30 * v[:, 2] / K['zb'] * .2 - v[:, 1] + .030, (-(v[:, 2] + .012 + .5 * (v[:, 1] - .04))) * np.where(np.abs(v[:, 0]) > K['rx'] * .62, 1, -1)) * 0 + np.minimum(-(v[:, 2] + .020 + .6 * (v[:, 1] - .05)), np.abs(v[:, 0]) - K['rx'] * .60); sA, sB = cut(dict(sh), -two(sh['v']) + 1e-5), cut(dict(sh), two(sh['v'])); s0 = simpler(flat(sA, 'shell', 6.), 7000); s1 = simpler(flat(sB, 'accent', 6.), 2000)
    hel = [s0, s1, flat(dict(v=K['liner']['v'], f=K['liner']['f']), 'liner', 6.)]; far = K['liner']['f'][:, ::-1]; hel.append(flat(dict(v=K['liner']['v'] - normals(K['liner']['v'], K['liner']['f']) * .002, f=far), 'liner', 6.))
    jaw = hp - C; 
    for s in (-1, 1):      # the straps lie on his cheek: each point is brought to the skin
        def on(y, z): q = jaw[(np.sign(jaw[:, 0]) == s)]; d = (q[:, 1] - y) ** 2 + (q[:, 2] - z) ** 2; k = np.argsort(d)[:3]; return [s * (np.abs(q[k, 0]).max() + .0035), y, z]
        buckle = on(-.075, .022)
        for pts in ([[s * (K['rx'] - .020), .012, .058], on(-.035, .046), buckle], [[s * (K['rx'] - .022), .006, -.050], on(-.045, -.014), buckle], [buckle, on(-.098, .034), [s * .020, -.113, .050], [0, -.116, .052]]): v, f = K['band'](pts); hel.append(flat(dict(v=v, f=f), 'strap', 6.))
    tm = np.abs(hp[(np.abs(hp[:, 1] - e[1]) < .015) & (hp[:, 2] > e[2] - .09) & (hp[:, 2] < e[2] - .045)][:, 0]).max(); nose = hp[(np.abs(hp[:, 1] - e[1]) < .02)][:, 2].max(); tilt2 = np.eye(3); gl = []
    for zone, m in H.glasses(np.array([0, e[1], max(nose - .004, e[2] + .018)]), tm, None): gl.append(flat(m, zone, 5., (m['v'] - J) @ Rh.T + Ph))
    hv = ((head['v'] - Ph) @ Rh + J - C) @ tilt; r0 = np.hypot(np.hypot(hv[:, 0] / (K['rx'] - .018), hv[:, 2] / np.where(hv[:, 2] > 0, K['zf'] - .018, K['zb'] - .018)), hv[:, 1] / (K['ry'] - .018)); hide = (hv[:, 1] > .045 + .02 * (hv[:, 2] > 0)) & (head['a_w'][:, I['head']] > .9); body[1] = cut(head, np.where(hide, -1., 1.))
    body[1] = decimate(body[1], 7600); arms = decimate(arms, 5600); wr = lambda m: 1.985 - pl.arm(m['a_p']); fore, hand = cut(arms, wr(arms)), cut(arms, wr(arms) - .02, -1); hand['a_part'] = np.where(hand['a_p'][:, :1] < 0, 9., 10.); body[2] = join([fore, hand])      # (the hands by themselves: 9 the right, 10 the left, left out while an emote draws its own)
    # ---- the sheet
    R0 = raster(uv, W, Hh); tid = R0[0]; on = tid >= 0; pos = texels(R0, p0.astype(np.float32), b.f); print('painting', pos.shape); q = pos[on]; col, nrm = skinTex(W, Hh, dict(pos=pos, on=on, mat=np.where(on, b.mat[np.maximum(tid, 0)], 0), body=b, place=pl, raster=R0))
    arm, leg, cf = pl.arm(q), pl.leg(q), pl.collar(q); c0 = col[on]; A0, L0 = np.median(c0[(arm > .9) & (arm < 1.9)], 0), np.median(c0[(leg > .7) & (leg < 1.9)], 0); lw = S(.05, .3, leg)[:, None]; col[on] = c0 * (1 - lw) + np.clip(c0 * (A0 / L0) * .97, 0, 1) * lw; isCloth = (arm < SL + .01) & (leg < LG + .01) & (cf > -.002); top = pl.hemline(q); jersey = isCloth & (q[:, 1] > top); shorts = isCloth & ~jersey; h, line = folds(q, pl); m3 = np.zeros((*on.shape, 3), np.float32); k = np.zeros((len(q), 3), np.float32)
    ax = np.abs(q[:, 0]); back = S(.03, -.03, q[:, 2]); side = (np.abs(np.arctan2(q[:, 2] - .012, ax - .035)) < .50 - .22 * S(pl.P[1] + .05, pl.N[1] - .16, q[:, 1])) & (arm < .05) & (q[:, 1] < pl.N[1] - .15); panel = jersey & (side | (arm > .69) | (cf < .017)); k[jersey, 0] = 1; k[panel] = [0, 1, 0]; k[shorts] = [0, 0, 1]
    sock = leg > 1.40; k[sock] = [1, 0, 1]; fing = np.zeros(len(q)); hj = [b.j[f'{B}{s} Hand'] for s in 'LR']; hd = [unit(b.j[f'{B}{s} Finger2'] - j) for s, j in zip('LR', hj)]
    for s, j, d in zip((1, -1), hj, hd): fing = np.where((q[:, 0] * s > .4), (q - j) @ d, fing)
    glove = (ax > .4) & (fing > -.012) & (fing < .118); k[glove] = [0, 1, 1]; m3[on] = k
    H2 = np.zeros(on.shape, np.float32); hh = np.zeros(len(q), np.float32); hh[jersey] = (h - .0012 * line)[jersey]; grip = shorts & (leg > LG - .07); hh[shorts] = (-.0009 * np.exp(-((leg - (LG - .07)) / .004) ** 2))[shorts] + (.0004 * np.sin(leg * 400) * (leg > LG - .07))[shorts]; hh += jersey * .0024 * S(0, .002, q[:, 1] - top); hh[sock] = .0004 * np.sin(np.arctan2(q[:, 2] + .01, ax - .11)[sock] * 46); hh += .0012 * sock * S(1.40, 1.405, leg); hh[glove] += (.0009 * ((fing < -.002) | (fing > .108)))[glove]; H2[on] = hh
    from scipy.ndimage import gaussian_filter as gf
    nf = bump(H2, pos, on); cav = H2 - gf(H2, W / 340); cavs = np.clip(cav / .0011, -1, 1)[on]; cl = (jersey | shorts | sock | glove); base = np.where(shorts, .70, .74)[:, None] * (1 + .17 * cavs)[:, None] * (1 - .34 * np.clip(line, 0, 1) * jersey)[:, None] * (1 + .03 * noise3(q * 160))[:, None]; C3 = col[on]; C3[cl] = np.repeat(base, 3, 1)[cl]; col[on] = C3
    keep = np.where(jersey, .05 + .30 * S(pl.P[1] + .17, pl.P[1] + .30, q[:, 1]), np.where(shorts, .55, np.where(glove | sock, .55, 1.)))[:, None]; N3 = nrm[on] * np.concatenate([keep, keep, np.ones_like(keep)], 1); N3[:, :2] += nf[on][:, :2] * cl[:, None]; nrm[on] = unit(N3)
    from PIL import ImageDraw, ImageFont      # the house's name across the shoulder blades
    tw, th = 1024, 192; im0 = Image.new('L', (tw, th)); dr = ImageDraw.Draw(im0); ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf', 150); bb = dr.textbbox((0, 0), 'bikefree', font=ft); dr.text(((tw - bb[2] - bb[0]) / 2, (th - bb[3] - bb[1]) / 2), 'bikefree', 255, font=ft); T = np.asarray(im0, np.float32) / 255; wd = .27; cy = pl.N[1] - .215
    tx = ((-q[:, 0] / wd + .5) * tw); ty = ((cy - q[:, 1]) / (wd * th / tw) + .5) * th; okk = jersey & (q[:, 2] < -.02) & (tx > 1) & (tx < tw - 2) & (ty > 1) & (ty < th - 2); a = np.zeros(len(q), np.float32); a[okk] = T[ty[okk].astype(int), tx[okk].astype(int)]; a *= house; C3 = col[on]; col[on] = C3 * (1 - a[:, None]) + .93 * a[:, None] * (C3 / .74); k = m3[on]; m3[on] = k * (1 - a[:, None])
    col = bleed(col, on, 14); m3 = bleed(m3, on, 14); nrm = bleed(nrm, on, 14)
    for zone, c3, mk in (('shell', (.93,) * 3, (1, 0, 0)), ('accent', (.93,) * 3, (0, 1, 0)), ('liner', (.035, .037, .042), (0, 0, 0)), ('strap', (.05, .05, .055), (0, 0, 0)), ('lens', (.05, .06, .08), (0, 0, 0)), ('frame', (.06, .06, .065), (0, 0, 0))):
        u, v = SW[zone]; r = int((.0125 if kind == 'a' else .0100) * W * .5); y, x = int(v * Hh), int(u * W / 2); col[y - r:y + r, x - r:x + r] = c3; m3[y - r:y + r, x - r:x + r] = mk; nrm[y - r:y + r, x - r:x + r] = [0, 0, 1]
    d = os.path.join(ROOT, 'models', 'look'); os.makedirs(d, exist_ok=True); im = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); im(col).save(f'{d}/{out}-color.webp', quality=86, method=6); im(nrm * .5 + .5).save(f'{d}/{out}-normal.webp', quality=82, method=6); im(m3).resize((W // 2, Hh // 2), Image.BILINEAR).save(f'{d}/{out}-mask.webp', quality=92, method=6)
    # ---- the mesh
    A = join(body + hel + gl); nb = join(body); nn = normals(A['v'], A['f']); occ = occlusion(A['v'], nn, A['f'], 32, .45); part = A['a_part'][:, 0]
    gloss = np.full(len(A['v']), .12); gloss[part == 6] = .62; zone = A['c_uv']; lens = np.zeros(len(A['v']), bool); lensT = np.all(np.abs(zone - np.array(SW['lens']) * [.5, 1]) < 1e-6, (1, 2)); lens[A['f'][lensT].ravel()] = True; gloss[lens] = 1.; lin = np.all(np.abs(zone - np.array(SW['liner']) * [.5, 1]) < 1e-6, (1, 2)) | np.all(np.abs(zone - np.array(SW['strap']) * [.5, 1]) < 1e-6, (1, 2)); g2 = np.zeros(len(gloss), bool); g2[A['f'][lin].ravel()] = True; gloss[g2] = .05
    vi, tu, f = weld(A, None); si, sw = top4(A['a_w'][vi]); pack(f'{d}/{out}.bin', dict(kind='rider', tris=len(f), tex=out, bones=BONES, neck=[P[B + k].round(5).tolist() for k in ('Neck', 'NeckB', 'Head')], skull=[*(Ph + Rh @ (C - J)).round(5).tolist(), PITCH['Head']], shoulder={s: SH1[s].round(5).tolist() for s in 'LR'}, elbow={s: EL1[s].round(5).tolist() for s in 'LR'}), dict(pos=np.round(A['v'][vi] * 8000).astype(np.int16), nrm=np.concatenate([np.round(nn[vi] * 127).astype(np.int8), np.zeros((len(vi), 1), np.int8)], 1), uv=np.round(tu * 65535).astype(np.uint16), si=si, sw=sw, shade=np.round(np.stack([.42 + .58 * occ[vi], gloss[vi]], 1) * 255).astype(np.uint8), part=part[vi].astype(np.uint8), idx=f.astype(np.uint32)))
    print('tris', len(f), 'corners', len(vi), {k: len(m['f']) for k, m in zip(('cloth', 'head', 'arms', 'legs'), body)}, 'helmet', sum(len(m['f']) for m in hel)); return A, nn

def photo(prefix):
    """The avatar's own sheets: body | head."""
    def tex(W, Hh, X):
        g = lambda q: np.asarray(Image.open(f'{prefix}_{q}.tga').convert('RGB').resize((W // 2, Hh), Image.LANCZOS), np.float32) / 255
        col = np.concatenate([g('body_color'), g('head_color')], 1); n = np.concatenate([g('body_normal'), g('head_normal')], 1) * 2 - 1; return col, unit(n).astype(np.float32)
    return tex

if __name__ == '__main__':
    k, src, t, out = sys.argv[1:5]
    if k == 'a': A, n = build(k, src, photo(t), out)
    else: import sculpt; A, n = build(k, src, sculpt.paint(t), out)
    c = np.tile(np.array([[.8, .8, .8]]), (len(A['v']), 1)); c[A['a_part'][:, 0] == 6] = [.95, .6, .3]; at = (0, 1.0, .15); quick.sheet([quick.view(A['v'], n, A['f'], *q, c=c) for q in ((180, 18, at, 1.6), (90, 5, at, 1.6), (25, 8, (0, 1.40, .42), .42), (180, 25, (0, 1.25, .2), .8), (90, 5, (0, 1.40, .42), .42), (-35, 5, (0, 1.40, .42), .42))], 3, '/tmp/look/quick.png')
