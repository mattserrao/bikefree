"""The riders: each of the cast (faces.py) seated on the game's bones and dressed (jersey and bib shorts with hems, mitts), with one sheet of colour, folds and kit areas. Helmets, glasses, caps and hair: gear.py.
  python3 rider_build.py <rocketbox folder> <npz folder> [m1,f1,…]     → models/look/rider-<name>.bin, -color, -normal, -mask.webp"""
import sys, os, tempfile, numpy as np
from PIL import Image
from lib import *
from rider_pose import *
import helmet as H, quick
Image.MAX_IMAGE_PIXELS = None
SHEETS = os.path.join(tempfile.gettempdir(), 'look')      # each rider's sheet between the two steps
SW = {'shell': (.445, .88), 'accent': (.475, .88), 'liner': (.505, .88), 'strap': (.535, .88), 'lens': (.445, .93), 'frame': (.475, .93)}      # flat patches, in the body sheet's own 0–1 (an empty corner of it)


class Place:
    """Where on the body a point lies (standing): the lines the clothes end on."""
    def __init__(s, b): s.j = b.j; s.P, s.N = b.j[B + 'Pelvis'], b.j[B + 'Neck'] + np.array([0, .028, .030]); s.H = s.N[1] - s.P[1]; s.wide = .30 * abs(b.j[B + 'L UpperArm'][0])      # (the collar's half width)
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
    def collar(s, p): return (s.N[1] + .024 - .36 * (p[:, 2] - s.N[2]) + 1.7 * np.maximum(0, np.abs(p[:, 0]) - s.wide)) - p[:, 1]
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

PART = dict(cloth=4, arms=40, legs=41, head=42, crown=43, strap=47)      # (the hands: 9 right, 10 left, as in the old model; what is worn on the head: gear.py)

def girth(V, f, p, pl, W):
    """Where a stronger rider is bigger, metres outward: thighs, calves, upper arms, chest and back, a little belly and seat; nothing at hands, feet, head."""
    n = normals(smooth(V, f, 1., 12), f); a, l = pl.arm(p), pl.leg(p); I = {k: i for i, k in enumerate(BONES)}; hump = lambda x, c, w: np.exp(-((x - c) / w) ** 2); u = (p[:, 1] - pl.P[1]) / pl.H; front = S(-.02, .05, p[:, 2]); trunk = W[:, I['chest']] + W[:, I['pelvis']]
    k = .0105 * hump(a, .42, .38) * (a > -.3) + .0060 * hump(a, 1.22, .22) + .0135 * hump(l, .36, .40) * (l > -.3) + .0085 * hump(l, 1.30, .22); k += trunk * (.0100 * hump(u, .78, .22) + .0035 * hump(u, .25, .28) * front + .0060 * hump(u, .02, .14) * (1 - front)) * (a < .05); k += .0035 * W[:, I['neckA']]
    return n * smooth(k[:, None], f, 1., 10)

def build(name, rb, npz, W=4096, lod=None, gear=None):
    """One of the cast (faces.py): body, head and the sheet they share."""
    import faces as F
    Hh = W // 2; b, c0 = F.person(rb, npz, name); sex = c0['sex']; shoulders(1. if sex == 'm' else .90); neck(b); proportion(b, (RIG['thigh'], RIG['shin']), (RIG['upperArm'], RIG['forearm']), spine=.95, head=1. if sex == 'm' else .98); V, _, R, P = seat(b); V = throat(b, V, R); weights = rig_weights(b); pl = Place(b); p0 = b.v
    G = girth(V, b.f, p0, pl, weights); V = V + G * c0['lean']
    uv = b.uv.copy(); uv[..., 1] = 1 - uv[..., 1]; uv = np.clip(uv, .0005, .9995); uv[..., 0] = uv[..., 0] * .5 + .5 * b.mat[:, None]
    cell = None
    if lod: i = list(F.CAST).index(name); cell = [.5 * (i % 2), .25 * (i // 2), .5, .25]; uv = uv * cell[2:] + cell[:2]
    M = dict(v=V, f=b.f, c_uv=uv, a_p=p0, a_w=weights, a_g=G, a_part=np.full((len(V), 1), float(PART['cloth'])))
    SL, LG = .74, .80; fs = lambda m: SL - pl.arm(m['a_p']); fl = lambda m: LG - pl.leg(m['a_p']); fc = lambda m: pl.collar(m['a_p'])
    c = cut(M, fs(M)); c = cut(c, fl(c)); c = cut(c, fc(c))
    isB = np.zeros(len(c['v'])); isB[np.unique([[a, e] for a, e, _, _ in border(c)])] = 1; jer = S(-.004, .004, c['a_p'][:, 1] - pl.hemline(c['a_p'])); n = normals(c['v'], c['f'])
    cleft = .9 * np.exp(-(c['a_p'][:, 0] / .075) ** 2) * S(.02, -.03, c['a_p'][:, 2]) * np.exp(-((c['a_p'][:, 1] - pl.P[1] - .05) / .10) ** 2); bust = S(pl.N[1] - .33, pl.N[1] - .25, c['a_p'][:, 1]) * S(pl.N[1] - .04, pl.N[1] - .09, c['a_p'][:, 1]) * S(.19, .14, np.abs(c['a_p'][:, 0])) * (.80 + .20 * np.exp(-(c['a_p'][:, 0] / .05) ** 2)) if sex == 'f' else 0; cleft = np.maximum(cleft, bust)
    pit = np.stack([np.sign(c['a_p'][:, 0]) * (.160 if sex == 'm' else .135), np.full(len(c['v']), pl.N[1] - (.17 if sex == 'm' else .18)), np.full(len(c['v']), -.01)], 1); cleft = np.maximum(cleft, .95 * np.exp(-(np.linalg.norm(c['a_p'] - pit, axis=1) / .075) ** 4))      # (a jersey spans her chest, it does not follow it)
    fore = np.stack([np.sign(c['a_p'][:, 0]) * (.135 if sex == 'm' else .110), np.full(len(c['v']), pl.N[1] - .095), np.full(len(c['v']), .055)], 1); cleft = np.maximum(cleft, np.exp(-(np.linalg.norm(c['a_p'] - fore, axis=1) / .095) ** 4))      # (where arm and chest fold on each other as he leans: smooth, or it shows when he sits up)
    away = S(.012, .045, np.abs(c['a_p'][:, 1] - pl.hemline(c['a_p']))); c['v'] = rim(c); sv = smooth(c['v'], c['f'], (1 - isB) * cleft, 70) - c['v']; c['v'] = smooth(c['v'] + n * (sv * n).sum(1)[:, None], c['f'], (1 - isB) * np.clip(cleft * 1.3, 0, 1) * away, 5); n = normals(c['v'], c['f']); sv = smooth(c['v'], c['f'], (1 - isB) * np.clip(.35 + (.60 if sex == 'f' else .45) * jer + cleft, 0, 1), 18 if sex == 'm' else 70) - c['v']; c['v'] = smooth(c['v'] + n * (.002 + (sv * n).sum(1))[:, None], c['f'], (1 - isB) * np.clip(cleft * 1.3, 0, 1) * away, 4); c['v'] = smooth(c['v'], c['f'], (1 - isB) * np.clip(bust * 1.1, 0, 1), 60) if sex == 'f' else c['v']; c['v'] = smooth(c['v'], c['f'], (1 - isB) * np.clip(np.exp(-(np.linalg.norm(c['a_p'] - fore, axis=1) / .095) ** 4) + np.exp(-(np.linalg.norm(c['a_p'] - pit, axis=1) / .075) ** 4), 0, 1), 25); n = normals(c['v'], c['f']); c['v'] += n * (.0016 + .0030 * jer + .006 * (bust if sex == 'f' else 0))[:, None]; c = hem(c, lambda p: np.ones(len(p), bool), depth=.005)
    head = cut(M, .014 - fc(M)); arms = cut(M, .045 - fs(M)); legs = cut(M, .035 - fl(M)); legs = cut(legs, 1.955 - pl.leg(legs['a_p'])); head['a_part'][:], arms['a_part'][:], legs['a_part'][:] = PART['head'], PART['arms'], PART['legs']
    # his head in its own frame (origin: the skull's middle), what gear.py builds on
    hb = b.w[:, [i for i, k in enumerate(b.names) if k == B + 'Head']].sum(1) + sum(b.w[:, i] for i, k in enumerate(b.names) if root_is(b, k, B + 'Head') and k != B + 'Head'); hp = p0[hb > .95]; e = (b.j[B + 'LEye'] + b.j[B + 'REye']) / 2; C = np.array([0, e[1] + .012, (hp[:, 2].max() + hp[:, 2].min()) / 2 - .006]); Rh, Ph = R[B + 'Head'], P[B + 'Head']; J = b.j[B + 'Head']; put = lambda v: (v + C - J) @ Rh.T + Ph
    import gear as Q; own = Q.headOf(hp - C, e - C); K = gear or own; I = {k: i for i, k in enumerate(BONES)}
    hv = (head['v'] - Ph) @ Rh + J - C; hide = (hv[:, 1] - .030 - .040 * S(.02, .10, hv[:, 2]) + .022 * S(-.02, -.08, hv[:, 2])); hide = np.where(head['a_w'][:, I['head']] > .9, hide, -1.); crown = cut(head, hide); head = cut(head, -hide); crown['a_part'][:] = PART['crown']; body = [c, head, crown, arms, legs]
    size = lod or dict(cloth=9400, head=6800, crown=1000, arms=5000, legs=5200); body = [decimate(m, size[k]) for m, k in zip(body, ('cloth', 'head', 'crown', 'arms', 'legs'))]; c, head, crown, arms, legs = body
    wr = lambda m: 1.985 - pl.arm(m['a_p']); fore, hand = cut(arms, wr(arms)), cut(arms, wr(arms) - .02, -1); hand['a_part'] = np.where(hand['a_p'][:, :1] < 0, 9., 10.); arms = join([fore, hand]); body = [c, head, crown, arms, legs]
    jaw = hp - C      # the straps lie on his own cheeks
    for s in (() if lod else (-1, 1)):
        def on(y, z): q = jaw[(np.sign(jaw[:, 0]) == s)]; d = (q[:, 1] - y) ** 2 + (q[:, 2] - z) ** 2; k = np.argsort(d)[:3]; return [s * (np.abs(q[k, 0]).max() + .0035), y, z]
        buckle = on(-.075, .022); rx = K['half'] + .024
        for pts in ([[s * (rx - .020), .012, .058], on(-.035, .046), buckle], [[s * (rx - .022), .006, -.050], on(-.045, -.014), buckle], [buckle, on(-.098, .034), [s * .020, -.113, .050], [0, -.116, .052]]): v, f = Q.band(pts); w = np.zeros((len(v), len(BONES))); w[:, I['head']] = 1; body.append(dict(v=put(v), f=f, c_uv=np.tile(np.array(SW['strap']) * [.5, 1] * (cell[2:] if cell else [1, 1]) + (cell[:2] if cell else [0, 0]), (len(f), 3, 1)), a_p=np.full_like(v, -9.), a_w=w, a_g=np.zeros_like(v), a_part=np.full((len(v), 1), float(PART['strap']))))
    d = os.path.join(ROOT, 'models', 'look'); os.makedirs(d, exist_ok=True); out = f'rider-{name}'
    # ---- the sheet
    if not lod and not os.environ.get('MESH'):
        R0 = raster(uv, W, Hh); tid = R0[0]; on = tid >= 0; pos = texels(R0, p0.astype(np.float32), b.f); q = pos[on]; cb, nb = F.bodySheet(rb, F.BASE[sex], Hh); ch, nh, mh = F.paint(rb, F.BASE[sex], c0['face'], Hh, b); col = np.concatenate([cb, ch], 1).astype(np.float32); nrm = np.concatenate([nb, nh], 1).astype(np.float32)
        arm, leg, cf = pl.arm(q), pl.leg(q), pl.collar(q); isCloth = (arm < SL + .01) & (leg < LG + .01) & (cf > -.002); top = pl.hemline(q); jersey = isCloth & (q[:, 1] > top); shorts = isCloth & ~jersey; h, line = folds(q, pl); k = np.zeros((len(q), 3), np.float32)
        ax = np.abs(q[:, 0]); side = (np.abs(np.arctan2(q[:, 2] - .012, ax - .035)) < .50 - .22 * S(pl.P[1] + .05, pl.N[1] - .16, q[:, 1])) & (arm < .05) & (ax < (.190 if sex == 'm' else .165)) & (q[:, 1] < pl.N[1] - .15); panel = jersey & (side | (arm > .69) | (cf < .017)); k[jersey, 0] = 1; k[panel] = [0, 1, 0]; k[shorts] = [0, 0, 1]
        bareLeg = (leg > LG + .01) & ~isCloth; k[bareLeg, 0] = np.clip((leg[bareLeg] - 1) / .96, 0, 1)      # (how far down the calf: the game draws the sock as high as he wants it)
        fing = np.zeros(len(q)); hj = [b.j[f'{B}{s} Hand'] for s in 'LR']; hd = [unit(b.j[f'{B}{s} Finger2'] - j) for s, j in zip('LR', hj)]
        for s, j, dd in zip((1, -1), hj, hd): fing = np.where((q[:, 0] * s > .4), (q - j) @ dd, fing)
        glove = (ax > .4) & (fing > -.012) & (fing < .118); k[glove] = [0, 1, 1]; m3 = np.zeros((*on.shape, 3), np.float32); m3[on] = k; hd3 = np.zeros_like(m3); hd3[:, W // 2:] = mh; skinHead = np.zeros(on.shape, bool); skinHead[on] = (b.mat[tid[on]] == 1) & ~isCloth; m3[skinHead] = hd3[skinHead]
        H2 = np.zeros(on.shape, np.float32); hh = np.zeros(len(q), np.float32); hh[jersey] = (h - .0012 * line)[jersey]; hh[shorts] = (-.0009 * np.exp(-((leg - (LG - .07)) / .004) ** 2))[shorts] + (.0004 * np.sin(leg * 400) * (leg > LG - .07))[shorts]; hh += jersey * .0024 * S(0, .002, q[:, 1] - top); hh[glove] += (.0009 * ((fing < -.002) | (fing > .108)))[glove]; H2[on] = hh
        from scipy.ndimage import gaussian_filter as gf
        nf = bump(H2, pos, on); cav = H2 - gf(H2, W / 340); cavs = np.clip(cav / .0011, -1, 1)[on]; cl = (jersey | shorts | glove); base = np.where(shorts, .70, .74)[:, None] * (1 + .17 * cavs)[:, None] * (1 - .34 * np.clip(line, 0, 1) * jersey)[:, None] * (1 + .03 * noise3(q * 160))[:, None]; C3 = col[on]; C3[cl] = np.repeat(base, 3, 1)[cl]; col[on] = C3
        keep = np.where(jersey, 0. if sex == 'f' else .05 + .30 * S(pl.P[1] + .17, pl.P[1] + .30, q[:, 1]), np.where(shorts, .55, np.where(glove, .55, 1.)))[:, None]; N3 = nrm[on] * np.concatenate([keep, keep, np.ones_like(keep)], 1); N3[:, :2] += nf[on][:, :2] * cl[:, None]; nrm[on] = unit(N3)
        from PIL import ImageDraw, ImageFont      # the house's name across the shoulder blades
        tw, th = 1024, 192; im0 = Image.new('L', (tw, th)); dr = ImageDraw.Draw(im0); ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf', 150); bb = dr.textbbox((0, 0), 'bikefree', font=ft); dr.text(((tw - bb[2] - bb[0]) / 2, (th - bb[3] - bb[1]) / 2), 'bikefree', 255, font=ft); T = np.asarray(im0, np.float32) / 255; wd = .31 if sex == 'm' else .235; cy = pl.N[1] - (.25 if sex == 'm' else .165)
        tx = ((-q[:, 0] / wd + .5) * tw); ty = ((cy - q[:, 1]) / (wd * th / tw) + .5) * th; okk = jersey & (q[:, 2] < -.02) & (tx > 1) & (tx < tw - 2) & (ty > 1) & (ty < th - 2); a = np.zeros(len(q), np.float32); a[okk] = T[ty[okk].astype(int), tx[okk].astype(int)]; C3 = col[on]; col[on] = C3 * (1 - a[:, None]) + .93 * a[:, None] * (C3 / .74); k = m3[on]; m3[on] = k * (1 - a[:, None])
        col = bleed(col, on, 14); m3 = bleed(m3, on, 14); nrm = bleed(nrm, on, 14)
        for i, (zone, (u, v)) in enumerate(SW.items()): r = int(.0125 * W * .5); y, x = int(v * Hh), int(u * W / 2); col[y - r:y + r, x - r:x + r] = .74; m3[y - r:y + r, x - r:x + r] = 0; nrm[y - r:y + r, x - r:x + r] = [0, 0, 1]      # (flat patches: gear's colours are the game's)
        im = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); im(col).save(f'{d}/{out}-color.webp', quality=85, method=6); im(nrm * .5 + .5).resize((W // 2, Hh // 2), Image.LANCZOS).save(f'{d}/{out}-normal.webp', quality=86, method=6); im(m3).resize((W // 2, Hh // 2), Image.BILINEAR).save(f'{d}/{out}-mask.webp', quality=92, method=6); np.savez_compressed(f'{SHEETS}/sheet-{name}.npz', col=(np.clip(col, 0, 1) * 255).astype(np.uint8)[::2, ::2], m3=(np.clip(m3, 0, 1) * 255).astype(np.uint8)[::2, ::2])
    # ---- the mesh
    A = join(body); nn = normals(A['v'], A['f']); occ = occlusion(A['v'], nn, A['f'], 32, .45); beard = np.zeros(len(A['v'])); isH = A['a_part'][:, 0] == PART['head']; cu = A['c_uv'] if not cell else (A['c_uv'] - cell[:2]) / cell[2:]; fb = isH[A['f']].all(1); bx, by = cu[fb][..., 0] * 2 - 1, cu[fb][..., 1]; bu = F.beardField(bx, by) * S(.055, .115, np.hypot(bx - .5, (by - .400) * 1.5));      # (how far it stands out: not at the lips)
    np.maximum.at(beard, A['f'][fb].ravel(), bu.ravel())
    vi, tu, f = weld(A, None); si, sw = top4(A['a_w'][vi]); pack(f'{d}/{out}{"-lod" if lod else ""}.bin', dict(kind='rider', sex=sex, tone=c0['tone'], hair=c0['hair'], tris=len(f), tex=out, **(dict(cell=cell) if cell else {}), bones=BONES, neck=[P[B + k].round(5).tolist() for k in ('Neck', 'NeckB', 'Head')], skull=[*(put(np.zeros(3))).round(5).tolist(), PITCH['Head']], frame=[*Rh.round(6).ravel().tolist()], eye=[float(x) for x in np.round(own['eye'], 5)], nose=round(float(own['nose']), 5), shoulder={s: SH1[s].round(5).tolist() for s in 'LR'}, elbow={s: EL1[s].round(5).tolist() for s in 'LR'}), dict(pos=np.round(A['v'][vi] * 8000).astype(np.int16), nrm=np.concatenate([np.round(nn[vi] * 127).astype(np.int8), np.zeros((len(vi), 1), np.int8)], 1), uv=np.round(tu * 65535).astype(np.uint16), si=si, sw=sw, shade=np.round(np.stack([.42 + .58 * occ[vi], np.where(A['a_part'][vi, 0] == PART['strap'], .05, .12)], 1) * 255).astype(np.uint8), part=A['a_part'][vi, 0].round().astype(np.uint8), cloth=np.round((A['a_p'][vi] - [0, (pl.hemline(np.zeros((1, 3)))[0] + pl.N[1]) / 2, 0]) * .78 * 8000).clip(-32767, 32767).astype(np.int16), girth=np.round(A['a_g'][vi] * 8000).clip(-127, 127).astype(np.int8), beard=np.round(beard[vi] * 255).astype(np.uint8), idx=f.astype(np.uint32)))
    print(name, 'tris', len(f), 'corners', len(vi), {k: len(m['f']) for k, m in zip(('cloth', 'head', 'crown', 'arms', 'legs'), body)}); return own

LOD = dict(cloth=1750, head=1350, crown=200, arms=900, legs=760)
def atlas():
    """One small sheet for all eight, the other riders' (each a cell of 1024 × 512)."""
    import faces as F; col, mask = np.zeros((2048, 2048, 3), np.uint8), np.zeros((1024, 1024, 3), np.uint8)
    for i, n in enumerate(F.CAST): z = np.load(f'{SHEETS}/sheet-{n}.npz'); y, x = i // 2, i % 2; col[y * 512:y * 512 + 512, x * 1024:x * 1024 + 1024] = np.asarray(Image.fromarray(z['col']).resize((1024, 512), Image.LANCZOS)); mask[y * 256:y * 256 + 256, x * 512:x * 512 + 512] = np.asarray(Image.fromarray(z['m3']).resize((512, 256), Image.BILINEAR))
    d = os.path.join(ROOT, 'models', 'look'); Image.fromarray(col).save(f'{d}/riders-color.webp', quality=84, method=6); Image.fromarray(mask).save(f'{d}/riders-mask.webp', quality=92, method=6)

if __name__ == '__main__':
    rb, npz = sys.argv[1:3]; names = sys.argv[3].split(',') if len(sys.argv) > 3 else list('m1 m2 m3 m4 f1 f2 f3 f4'.split())
    if sys.argv[-1] == 'atlas': atlas(); sys.exit()
    for n in names:
        if not os.environ.get('LOD'): build(n, rb, npz)
        build(n, rb, npz, lod=LOD)      # (MESH=1: the mesh alone, its sheets as they are)
