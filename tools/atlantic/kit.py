#!/usr/bin/env python3
"""The Atlantic Road's own models, made in numpy, three levels each: gneiss skerries the ice has rounded, a fishing boat, an orca, a cormorant drying its wings, a field gate, wind turbines, a stone pier, racks of drying cod, a cairn.
    python3 tools/atlantic/kit.py      → models/atlantic/coast.json ("bikefree-scenery-1", as js/world/toolbox/city/kit-loader.js reads it)
Names that end in _wornrock?, _wornslab? or _cairn wear the engine's own stone (js/engine/adopt.js)."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from apostles.kit import Mesh, rgb, mix, st, waves, ball, ROOT, SCALE

GREY, PALE, DARK, WEED, RUST, WHITE, WOOD, WOOD2 = map(rgb, ('#64635f', '#7d7b75', '#454541', '#2b2d27', '#7c6540', '#ece9e0', '#8d8577', '#6f675b'))


def rock(lod, seed, L, W, H, backs=3, sea=True):
    """A roche moutonnée: long backs side by side, smooth on the side the ice came from, broken off on the other; joints across, a dark tide line, lichen above it. Its long way is z."""
    n, m = (((44, 32), (24, 18), (12, 9)) if sea else ((30, 22), (16, 12), (9, 7)))[lod]; R = np.random.default_rng(seed); u, v = np.meshgrid(np.linspace(-1, 1, m), np.linspace(-1, 1, n)); a, b, c = waves(seed + 1, 5, 1, 5), waves(seed + 2, 6, 3, 9), waves(seed + 3, 6, 8, 19)
    x, z = u * W * .62, v * L * .56; h = np.full(u.shape, -9.)
    for k in range(backs):
        cx, cz, w, l, t = (R.uniform(-.38, .38) if k else 0) * W, (R.uniform(-.42, .42) if k else 0) * L, W * R.uniform(.26, .40) * (1.15 if k == 0 else 1), L * R.uniform(.24, .40) * (1.2 if k == 0 else 1), H * (1 if k == 0 else R.uniform(.45, .85))
        d = np.hypot((x - cx) / w, (z - cz) / np.where(z > cz, l * .72, l)); q = t * (1 - d ** 2.3) ; h = np.maximum(h, q)      # (steeper at its lee end)
    e = np.maximum(np.abs(u), np.abs(v)); th = np.arctan2(v, u); h = h + H * (.10 * a(u * 2.2 + v) + .06 * b(v * 3.1 - u)) ; step = H * .17; ter = np.round(h / step + .3 * a(v * 2)) * step; h = np.where(z > 0, mix(h, ter, .55), mix(h, ter, .18)); joint = np.exp(-((((v * 5.3 + u * 1.1 + .3 * b(u)) % 1) - .5) / .06) ** 2); h -= joint * H * .07 * (h > .2)
    h = np.where(e > .93, -2.6, np.maximum(h, -2.4)); x = x + .02 * W * b(v * 3); V = np.stack([x, h, z], 2)
    col = mix(GREY, PALE, np.clip(.5 + .5 * c(v * 2 + u * 5), 0, 1)[..., None]); col = mix(col, DARK, (np.clip(joint, 0, 1) * .6)[..., None]); col = mix(col, RUST, (np.clip(a(u * 3 + v * 4) - .15, 0, 1) * .5 * st(.9, 1.8, h))[..., None]); col = mix(col, WEED, (st(1.25, .45, h + .15 * b(th)) * .92)[..., None]) if sea else mix(col, rgb('#5f6638'), (np.clip(c(v * 7 + u * 4) * 1.6 - .35, 0, 1) * st(.2, .8, h / H) * .75)[..., None]); col = mix(col, WHITE * .62, (st(.78, .97, h / H) * np.clip(c(u * 6 - v * 3), 0, 1) * .55)[..., None])
    M = Mesh(); M.grid(V, col); return M


def boat(lod):
    """A coastal fishing boat, 13 m: a high flared bow, the wheelhouse just aft of the middle, mast, derrick and rails. Bow at −z, y 0 the water."""
    M = Mesh(); n, HULL, STRIPE, DECK, HOUSE, GLASS = (15, 9, 6)[lod], rgb('#1f4c74'), WHITE, rgb('#8a7f6c'), WHITE, rgb('#1e2a30'); z = np.linspace(-6.6, 6.2, n); s = np.clip(-(z + .4) / 6.2, 0, 1); w = 2.15 * np.sqrt(np.clip(1 - s ** 2.4, 0, 1)) * (1 - .10 * st(3, 6.2, z)); top = 1.35 + 1.55 * s ** 1.8 + .18 * st(3, 6, z); rake = -.9 * s ** 2
    for sg in (-1, 1):
        rows = ((.30, -1.1, rgb('#7a2a22')), (.78, -.1, rgb('#7a2a22')), (.86, .12, HULL), (.97, .62, HULL), (1.05, .80, STRIPE), (1.08, 1, STRIPE)); V = np.stack([np.stack([sg * w * k, np.full(n, y) if i < 2 else y * top, z + rake * np.clip(y, 0, 1)], 1) for i, (k, y, _) in enumerate(rows)]); M.grid(V, np.stack([np.tile(c, (n, 1)) for *_, c in rows]), flip=sg < 0)
    M.grid(np.stack([np.stack([sg * w * 1.02, top - .42, z + rake * .8], 1) for sg in (-1, 0, 1)]), np.tile(DECK, (3, n, 1))); M.box((0, .6, 6.2), (3.7, 1.8, .12), HULL)
    M.box((0, 2.2, 1.2), (2.5, 2.3, 3.0), HOUSE); M.box((0, 2.75, 1.2), (2.56, .62, 2.7), GLASS); M.box((0, 2.75, 1.2), (2.2, .6, 3.06), GLASS); M.box((0, 3.42, 1.1), (2.9, .14, 3.5), rgb('#c9432e')); M.box((0, 1.5, -2.6), (1.5, .5, 1.6), rgb('#c9432e'))
    if lod < 2:
        M.rod((0, 3.4, 1.6), (0, 7.4, 1.9), .07, WOOD2, 5); M.rod((0, 6.6, 1.85), (0, 2.9, -5.4), .025, DARK, 3); M.rod((0, 6.9, 1.85), (0, 1.9, 6), .025, DARK, 3); M.rod((0, 4.2, 1.7), (0, 5.6, 5.4), .05, rgb('#d9a32e'), 4); M.rod((-.7, 3.4, .6), (-.7, 4.5, .6), .03, WHITE, 4); M.box((0, 4.6, 1.7), (1.1, .16, .2), WHITE)
        for sg in (-1, 1): P = [(sg * a * 1.05, b + .55, c + d) for a, b, c, d in zip(w, top, z, rake)]; [M.rod(p, q, .03, WHITE, 3) for p, q in zip(P[1:], P[2:])]; [M.rod((p[0], p[1] - .6, p[2]), p, .025, WHITE, 3) for p in P[1:]]
        for x, q, c in ((-1.0, 3.8, '#e0803a'), (.2, 4.3, '#3f7a4a'), (1.0, 3.7, '#e0803a'), (-.4, 5.1, '#3a6f9a')): M.box((x, 1.42, q), (.8, .7, .8), rgb(c))
        ball(M, (-2.25, 1.0, .4), (.26, .34, .26), rgb('#e0803a'), 6); ball(M, (2.25, 1.0, -1.4), (.26, .34, .26), rgb('#e0803a'), 6)
    return M


def orca(lod):
    """A bull orca at the surface: a black back, the tall fin, the pale saddle behind it, the white patch behind the eye. Nose at −z, y 0 its back's height when it lies level."""
    M = Mesh(); n, k = ((26, 16), (15, 10), (9, 7))[lod]; z = np.linspace(-3.6, 4.0, n); t = (z + 3.6) / 7.6; r = 1.02 * np.sqrt(np.clip(np.sin(np.pi * np.clip(t * .86 + .06, 0, 1)), 0, 1)) ** 1.15 * (1 - .72 * st(.55, 1, t)); a = np.linspace(0, math.tau, k, endpoint=False); A, Z = np.meshgrid(a, z); Rr = r[:, None]; X, Y = np.cos(A) * Rr * .92, np.sin(A) * Rr - .55 - .25 * st(.5, 1, t)[:, None]
    B, W = rgb('#14171b'), rgb('#e9ecee'); c = np.tile(B, (n, k, 1)); c = mix(c, W, (np.sin(A) < -.45)[..., None] * 1.); eye = np.exp(-(((Z + 2.35) / .42) ** 2 + ((np.sin(A) - .12) / .22) ** 2)); c = mix(c, W, st(.35, .5, eye)[..., None]); sad = np.exp(-(((Z - 1.0) / .55) ** 2)) * (np.sin(A) > .45); c = mix(c, rgb('#8d969c'), (sad * .8)[..., None]); M.grid(np.stack([X, Y, Z], 2), c, wrap=True)
    f = np.array([(0, .28, -.55), (0, 1.0, -.22), (0, 1.75, .12), (0, 2.0, .34), (0, 1.55, .46), (0, .85, .52), (0, .22, .75)]);
    for sg in (-1, 1): p = f + np.array([sg * .02, 0, 0]); q = np.array((sg * .13, .7, .12)); [M.tri([p[i], p[i + 1], q], [(sg, .1, 0)] * 3, [B] * 3) for i in range(len(p) - 1)]
    for sg in (-1, 1): M.tri([(0, -.72, 3.6), (sg * 1.25, -.60, 4.55), (sg * .25, -.70, 4.3)], [(0, 1, 0)] * 3, [B] * 3); M.tri([(0, -.74, 3.6), (sg * .25, -.72, 4.3), (sg * 1.25, -.62, 4.55)], [(0, -1, 0)] * 3, [W] * 3)
    return M


def eagle(lod):
    """A cormorant on its post, wings hung out to dry: the shape one knows it by from far off. Looks to −z."""
    M = Mesh(); s = (12, 8, 6)[lod]; B, G, BILL = rgb('#1c211f'), rgb('#2f3a35'), rgb('#d9a83a'); M.rod((0, -.5, 0), (.04, 1.72, .02), .12, WOOD, s, .10)
    ball(M, (.04, 2.10, .04), (.17, .34, .19), B, s); P = [(.04, 2.34, -.02), (.04, 2.58, -.05), (.04, 2.78, -.01), (.04, 2.92, -.06)]; [M.rod(a, b, r, B, s, q) for a, b, r, q in zip(P, P[1:], (.10, .075, .06), (.075, .06, .055))]; ball(M, (.04, 2.95, -.09), (.065, .065, .10), B, s); M.rod((.04, 2.95, -.16), (.04, 2.93, -.36), .028, BILL, 4, .010)
    M.box((.04, 1.86, .20), (.18, .42, .05), G)
    n = (13, 9, 5)[lod]
    for sg in (-1, 1):      # (each wing a sheet from the shoulder: up to the wrist, out, the feathers hanging from it in fingers)
        u = np.linspace(0, 1, n); x = sg * (.10 + 1.02 * u); top = 2.32 + .34 * np.sin(np.minimum(u / .42, 1) * 1.57) - .20 * np.maximum(u - .42, 0); hang = .30 + .46 * np.sin(np.clip(u * 1.1 + .1, 0, 1) * 2.6) ; hang = hang * (1 - .20 * (np.arange(n) % 2) * (u > .3)); z = .02 + .10 * u
        V = np.stack([np.stack([.04 + x, top - hang * k, z + .05 * np.sin(k * 3) + .10 * k], 1) for k in (0, .35, .7, 1)]); C = np.stack([np.tile(mix(B, G, k), (n, 1)) for k in (0, .5, .9, 1)]); M.grid(V, C); M.grid(V + np.array((0, 0, .02)), C, flip=True)
    return M


def gate(lod):
    """A field gate, shut, between two stone posts, a few metres of fence on either side. Along x, its front to −z."""
    M = Mesh(); R = np.random.default_rng(5)
    for sg in (-1, 1): M.box((sg * 2.35, .65, 0), (.42, 1.5, .42), mix(GREY, PALE, .5), .1 * sg)
    for y in (.32, .58, .84, 1.12): M.box((0, y, 0), (4.2, .11, .05), mix(WOOD, WOOD2, R.random()))
    for x in (-2.02, 2.02): M.box((x, .7, .03), (.10, 1.0, .07), WOOD2)
    if lod < 2: M.rod((-2.0, .28, .05), (2.0, 1.14, .05), .045, WOOD, 4)
    for sg in (-1, 1):
        for k in range(3): x = sg * (3.7 + 1.55 * k); M.rod((x, -.4, 0), (x + R.uniform(-.05, .05), 1.15, .02), .06, WOOD2, 5)
        for y in (.45, .8, 1.08): M.box((sg * 4.75, y, 0), (4.4, .07, .035), mix(WOOD, WOOD2, R.random()))
    return M


def mast(lod, H=66):
    """A wind turbine's tower and the housing at its top. Front to −z."""
    M = Mesh(); W = rgb('#d9dcdc'); M.rod((0, -4, 0), (0, H, 0), 2.1, W, (16, 10, 7)[lod], 1.15); M.box((0, H + 1.2, 1.4), (3.1, 3.0, 8.4), W); return M


def rotor(lod, L=38):
    """Its three blades and nose, round (0, 0, 0)."""
    M = Mesh(); W = rgb('#e3e6e6'); ball(M, (0, 0, -.6), (1.5, 1.5, 2.0), W, (12, 8, 6)[lod]); n = (9, 6, 3)[lod]; t = np.linspace(0, 1, n)
    for k in range(3):
        a = k * math.tau / 3; r = 1 + L * t; w = np.interp(t, (0, .08, .22, 1), (1.0, 1.2, 2.5, .35)); c, s = math.cos(a), math.sin(a); V = np.stack([np.stack([c * r - s * w * q, s * r + c * w * q, -.6 + d * (1 - t) * .7 - .8 * q * (1 - t) * .4], 1) for q, d in ((-.32, 0), (.12, -.7), (.68, 0), (.12, .35))]); M.grid(np.transpose(V, (1, 0, 2)), np.tile(W, (n, 4, 1)), wrap=True)
    return M


def pier(lod, L=26):
    """A dry-stone pier out into the water, planks along its edge, bollards, a ladder and a lamp. Shore end at −z (level with y 2.0), y 0 the water."""
    M = Mesh(); R = np.random.default_rng(12); k = (13, 7, 3)[lod]; rows = (4, 3, 1)[lod]; Y = 2.0
    for i in range(k):
        for j in range(rows):
            for sg in (-1, 1): d = L / k; M.box((sg * (2.45 + .12 * (rows - 1 - j) + R.uniform(-.05, .05)), -1.2 + (Y + 1.1) * (j + .5) / rows, -L / 2 + d * (i + .5 + (.25 if j % 2 else 0) * (i < k - 1))), (.75, (Y + 1.1) / rows * .97, d * .96), mix(DARK if j else WEED, PALE, R.uniform(.05, .75) * (.4 + .6 * (j > 0))))
    M.box((0, Y - .85, 0), (4.5, 1.7, L), GREY); M.box((0, .3, L / 2 + .1), (5.2, 3.3, .7), DARK)
    for i in range((26, 13, 2)[lod]): n = (26, 13, 2)[lod]; M.box((0, Y + .05, -L / 2 + L * (i + .5) / n), (5.3, .1, L / n - (.05 if lod < 2 else 0)), mix(WOOD, WOOD2, R.uniform(0, .9)))
    if lod < 2:
        for sg in (-1, 1): M.box((sg * 2.55, Y + .2, 0), (.22, .22, L), WOOD2)
        for z in (-6, 1, 8): M.rod((2.2, Y, z), (2.2, Y + .55, z), .13, DARK, 7); M.rod((-2.2, Y, z + 2), (-2.2, Y + .55, z + 2), .13, DARK, 7)
        M.rod((-2.0, Y, 11.6), (-2.0, Y + 4.4, 11.6), .06, DARK, 5); M.rod((-2.0, Y + 4.3, 11.6), (-1.1, Y + 4.6, 11.6), .045, DARK, 4); ball(M, (-1.05, Y + 4.45, 11.6), (.16, .14, .16), rgb('#fff0c8'), 6)
        for x, z, c in ((1.2, -8, '#3a6f9a'), (1.3, -6.9, '#e0803a'), (1.1, -7.6, '#c9432e'), (-1.5, 4.5, '#3f7a4a')): M.box((x, Y + .4, z), (1.0, .6, .7), rgb(c), R.uniform(0, 1.5))
        for a in np.linspace(0, 5.5, 7): M.rod((-1.4 + .5 * math.cos(a), Y + .16, 7 + .5 * math.sin(a)), (-1.4 + .5 * math.cos(a + .9), Y + .16, 7 + .5 * math.sin(a + .9)), .07, rgb('#c8a860'), 4)
    return M


def rack(lod, L=15):
    """A rack of cod drying in the wind: leaning poles, two decks of rails, the fish in pairs by their tails. Along z."""
    M = Mesh(); R = np.random.default_rng(31); n = (5, 5, 3)[lod]; F1, F2 = rgb('#b9a888'), rgb('#8f8268')
    for i in range(n):
        z = -L / 2 + L * i / (n - 1)
        for sg in (-1, 1): M.rod((sg * 2.7, -.4, z), (sg * -.35, 4.9, z + .15), .075, mix(WOOD, WOOD2, R.random()), (6, 4, 3)[lod], .05)
        M.rod((-1.75, 2.0, z), (1.75, 2.0, z), .055, WOOD2, 4); M.rod((-1.05, 3.3, z), (1.05, 3.3, z), .055, WOOD2, 4)
    bars = [(x, 2.08) for x in (-1.5, -.75, 0, .75, 1.5)] + [(x, 3.38) for x in (-.8, 0, .8)] + [(0, 4.55)]
    for x, y in bars: M.rod((x, y, -L / 2 - .3), (x, y + .03, L / 2 + .3), .045, WOOD, 4)
    for x, y in bars[:-1]:
        if lod == 2: M.box((x, y - .42, 0), (.18, .62, L * .92), mix(F1, F2, .5)); continue
        k = (30, 15)[lod]
        for i in range(k):
            if R.random() < .12: continue
            z = -L / 2 + L * (i + .5) / k; h = R.uniform(.62, .9); c = mix(F1, F2, R.random()); w = .10 if lod == 0 else .2; q = R.uniform(-.06, .06); M.tri([(x - .04, y - .02, z), (x - .11 + q, y - h * .62, z - w), (x - .11 + q, y - h * .62, z + w), (x - .11 + q, y - h * .62, z - w), (x - .06 + q, y - h, z), (x - .11 + q, y - h * .62, z + w)], [(-1, .1, 0)] * 6, [c] * 6); M.tri([(x + .04, y - .02, z), (x + .11 + q, y - h * .62, z + w), (x + .11 + q, y - h * .62, z - w), (x + .11 + q, y - h * .62, z + w), (x + .06 + q, y - h, z), (x + .11 + q, y - h * .62, z - w)], [(1, .1, 0)] * 6, [c] * 6)
    return M


def cairn(lod, H=3.0):
    """A seamark: flat stones laid up to a point, one white-washed band."""
    M = Mesh(); R = np.random.default_rng(8); rows = (13, 8, 4)[lod]
    for j in range(rows):
        y = H * (j + .5) / rows; r = 1.15 * (1 - y / H) ** .8 + .16; k = max(3, int((9, 6, 4)[lod] * r / 1.2) + 2); a0 = R.uniform(0, 6)
        for i in range(k): a = a0 + math.tau * i / k; M.box((math.cos(a) * r * .72, y, math.sin(a) * r * .72), (r * .95, H / rows * 1.06, r * .75), mix(DARK, PALE, R.uniform(.2, .95)), -a + R.uniform(-.2, .2), R.uniform(-.05, .05))
    M.box((0, H * .5, 0), (.8, H * .9, .8), DARK); return M


MODELS = {'at_wornrocka': lambda l: rock(l, 4, 46, 21, 4.6, 4), 'at_wornrockb': lambda l: rock(l, 19, 27, 14, 3.1, 3), 'at_wornrockc': lambda l: rock(l, 33, 16, 10, 2.3, 2), 'at_wornrockd': lambda l: rock(l, 57, 60, 26, 7.5, 5), 'at_wornslaba': lambda l: rock(l, 71, 11, 6.2, 1.9, 3, False), 'at_wornslabb': lambda l: rock(l, 90, 8, 5.4, 1.5, 2, False), 'at_boat': boat, 'at_orca': orca, 'at_eagle': eagle, 'at_pier': pier, 'at_rack': rack, 'at_cairn': cairn, 'at_gate': gate, 'at_mast': mast, 'at_rotor': rotor}

if __name__ == '__main__':
    out = {}
    for k, f in MODELS.items():
        for l in range(3): out[k + ('' if l == 0 else f'-lod{l}')] = f(l).out()
        print(k, [out[k + s]['triangles'] for s in ('', '-lod1', '-lod2')])
    os.makedirs(os.path.join(ROOT, 'models/atlantic'), exist_ok=True); p = os.path.join(ROOT, 'models/atlantic/coast.json')
    json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'tools/atlantic/kit.py', 'assets': out}, open(p, 'w'), separators=(',', ':')); print(os.path.getsize(p) // 1024, 'KB')
