#!/usr/bin/env python3
"""The skyline's baked facades (user, 5 Dec 2026, item 1): one atlas (models/nyc/skyline.webp, RGB = facade albedo, alpha =
the lit-window mask the night shader emits) with a painted rectangle for every wall of every building in skyline_spec.py,
and skyline_layout.json (wall key → rect) for skyline.py's UVs. System Python (PIL, numpy) — Blender's has neither.

    python3 tools/blender/nyc/skyline_atlas.py
"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import skyline_spec as SP
ROOT = os.path.join(HERE, '..', '..', '..')
AW, AH, PAD = 2048, 1024, 2

def hexc(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
def mix(a, b, t): return a + (b - a) * t

class Canvas:
    def __init__(self, w, h, ppm): self.w, self.h, self.ppm = max(6, int(round(w * ppm))), max(6, int(round(h * ppm))), ppm; self.px = np.zeros((self.h, self.w, 4), np.float32)
    def rect(self, x0, y0, x1, y1, col, a=0, blend=1.0):
        """metres from the wall's bottom-left (y up)."""
        p = self.ppm; X0, X1 = int(max(0, round(x0 * p))), int(min(self.w, round(x1 * p))); Y0, Y1 = int(max(0, round(self.h - y1 * p))), int(min(self.h, round(self.h - y0 * p)))
        if X1 <= X0 or Y1 <= Y0: return
        reg = self.px[Y0:Y1, X0:X1]; c = np.array([*col, a], np.float32) if len(col) == 3 else np.array(col, np.float32)
        reg[..., :3] = reg[..., :3] * (1 - blend) + c[:3] * blend; reg[..., 3] = np.maximum(reg[..., 3], c[3]) if a else reg[..., 3] * (1 - blend) + c[3] * blend

def noisy(cv, amp, rng, streak=0.0):
    n = rng.normal(0, 1, (cv.h, cv.w, 1)).astype(np.float32) * amp
    if streak:
        col = rng.normal(0, 1, (1, cv.w, 1)).astype(np.float32) * streak; n = n + col
    cv.px[..., :3] = np.clip(cv.px[..., :3] * (1 + n / 255 * 8), 0, 255)

def grad_fill(cv, c0, c1, z_abs0, z_abs1):
    t = np.linspace(1, 0, cv.h, dtype=np.float32)[:, None, None]   # top = 1
    z = z_abs0 + (z_abs1 - z_abs0) * (1 - t)
    f = (np.sin(z / 37.0) * .5 + .5)
    cv.px[..., :3] = mix(hexc(c0), hexc(c1), f)

def punched(cv, W, H, z0, rng, base, win, surround=None, pitch=3.2, ww=1.3, wh=2.0, floor=3.5, sill=.9, belt=None, belt_every=0, rust=None, lit=.12, base_zone=0, base_col=None, arch=False):
    """A masonry wall with punched windows."""
    cv.px[..., :3] = hexc(base)
    if base_zone and base_col: cv.rect(0, 0, W, base_zone, hexc(base_col))
    nb = max(1, int(round(W / pitch))); pw = W / nb
    nf = int(H // floor)
    for f in range(nf):
        y0 = f * floor + sill + (0 if H > 0 else 0)
        if y0 + wh > H - .3: continue
        if f * floor < base_zone - .5 and base_zone > floor * 1.2 and f == 0: continue
        for b in range(nb):
            x0 = b * pw + (pw - ww) / 2
            if surround: cv.rect(x0 - .22, y0 - .12, x0 + ww + .22, y0 + wh + .2, hexc(surround))
            litw = rng.random() < lit
            c = hexc(win) * (0.8 + rng.random() * .35)
            if litw: c = hexc(win) * 1.25
            cv.rect(x0, y0, x0 + ww, y0 + wh, c, 255 if litw else 0)
        if belt and belt_every and (f + 1) % belt_every == 0: cv.rect(0, (f + 1) * floor - .9, W, (f + 1) * floor - .3, hexc(belt))
    if belt: cv.rect(0, H - .9, W, H, hexc(belt))
    noisy(cv, 2.2, rng, .6)

def curtain(cv, W, H, z0, rng, c0, c1, mull, floor=4.0, mpitch=1.5, spandrel=.16, bands=None, lit=.18, band_col='#c4c8cc'):
    grad_fill(cv, c0, c1, z0, z0 + H)
    cv.px[..., :3] *= (1 + rng.normal(0, .02, (cv.h, cv.w, 1)).astype(np.float32))
    nf = int(H // floor) + 1
    for f in range(nf):
        y = f * floor
        cv.rect(0, y, W, y + floor * spandrel, hexc(mull) * 0.82)
        if rng.random() < lit * .6: cv.rect(0, y + floor * spandrel, W, y + floor, hexc(mull) * 1.5, 255, blend=.25)
    for x in np.arange(mpitch / 2, W, mpitch): cv.rect(x - .05, 0, x + .05, H, hexc(mull) * 1.05, blend=.55)
    for zb in (bands or []):
        yb = zb - z0
        if 0 <= yb <= H: cv.rect(0, yb, W, yb + 3.2, hexc(band_col))
    noisy(cv, 1.2, rng)

def grid432(cv, W, H, z0, rng):
    cv.px[..., :3] = hexc('#e5e2da'); noisy(cv, 2.0, rng, .5)
    nb = max(3, int(round(W / 3.2))); pw = W / nb; floor = 4.25
    for f in range(int(H // floor) + 1):
        for b in range(nb):
            x0 = b * pw + (pw - 2.9) / 2; y0 = f * floor + .5
            if y0 + 3.0 > H: continue
            litw = rng.random() < .1
            c = hexc('#566270') * (.85 + rng.random() * .3) if not litw else hexc('#6a7683')
            cv.rect(x0, y0, x0 + 2.9, y0 + 3.0, c, 255 if litw else 0)

def open_floor(cv, W, H, z0, rng):
    cv.px[..., :3] = hexc('#32353a'); nb = max(3, int(round(W / 3.2)))
    for b in range(nb + 1): cv.rect(b * W / nb - .12, 0, b * W / nb + .12, H, hexc('#c9c5bb'))
    cv.rect(0, 0, W, .4, hexc('#c9c5bb')); cv.rect(0, H - .4, W, H, hexc('#c9c5bb'))
    noisy(cv, 3, rng)

def terra_fins(cv, W, H, z0, rng):
    cv.px[..., :3] = hexc('#bfa98c'); floor = 4.1
    nb = max(2, int(round(W / 2.3))); pw = W / nb
    for f in range(int(H // floor) + 1):
        cv.rect(0, f * floor, W, f * floor + .9, hexc('#a48f74'))
        for b in range(nb):
            x0 = b * pw + .35; litw = rng.random() < .1
            c = hexc('#4a5560') * (.8 + rng.random() * .35) if not litw else hexc('#5d6a76')
            cv.rect(x0, f * floor + .9, x0 + pw - .7, f * floor + floor - .1, c, 255 if litw else 0)
    for b in range(nb + 1): cv.rect(b * pw - .16, 0, b * pw + .16, H, hexc('#3f3329'))
    noisy(cv, 1.8, rng, .5)

def marble(cv, W, H, z0, rng):
    cv.px[..., :3] = hexc('#eae5d9'); nb = max(2, int(round(W / 3.0))); pw = W / nb; floor = 3.7
    for b in range(nb):
        x0 = b * pw + (pw - 1.0) / 2
        cv.rect(x0, 1.5, x0 + 1.0, H - .6, hexc('#566471') * (.85 + rng.random() * .2))
    for f in range(int(H // floor)):
        if rng.random() < .14:
            for b in range(nb):
                if rng.random() < .6: cv.rect(b * pw + (pw - 1.0) / 2, f * floor + 1.5, b * pw + (pw - 1.0) / 2 + 1.0, f * floor + floor + 1.1, hexc('#6c7a88'), 255)
    cv.rect(0, 0, W, 1.5, hexc('#d6d0c2')); noisy(cv, 1.6, rng, .5)

def seed_of(key): return sum(ord(c) * (i + 3) for i, c in enumerate(key)) % 100003

STYLE = {
    'stone_light': lambda cv, W, H, z0, r: punched(cv, W, H, z0, r, '#cfc7b6', '#5b6571', '#e0d9c8', pitch=3.0, ww=1.5, wh=2.2, floor=4.5, sill=1.2),
    'glass_cpt': lambda cv, W, H, z0, r: curtain(cv, W, H, z0, r, '#7894ab', '#9eb4c4', '#2f3f4f', floor=4.0, bands=[54 * k + 20 for k in range(1, 9)]),
    'glass_blue': lambda cv, W, H, z0, r: curtain(cv, W, H, z0, r, '#4f78a6', '#7aa0c6', '#2c4560', floor=3.9, mpitch=1.4),
    'glass_teal': lambda cv, W, H, z0, r: curtain(cv, W, H, z0, r, '#6f8c96', '#9bb2b8', '#3a4a50', floor=3.8),
    'glass_dbc': lambda cv, W, H, z0, r: curtain(cv, W, H, z0, r, '#5d8294', '#86a8b6', '#34505e', floor=4.0),
    'glass_solow': lambda cv, W, H, z0, r: curtain(cv, W, H, z0, r, '#5b4a3d', '#7a6554', '#2a2018', floor=4.0, mpitch=2.0, lit=.12),
    'grid432': grid432, 'open_floor': open_floor, 'terra_fins': terra_fins, 'marble_gm': marble,
    'brick_buff': lambda cv, W, H, z0, r: punched(cv, W, H, z0, r, '#bda47a', '#4b4f55', '#d6c8a5', pitch=3.1, ww=1.3, wh=2.0, floor=3.5, belt='#d8c9a6', belt_every=8),
    'brick_pierre': lambda cv, W, H, z0, r: punched(cv, W, H, z0, r, '#c0a98c', '#4b4f55', '#d9cdb5', pitch=3.2, ww=1.3, wh=2.1, floor=3.6, belt='#d7ccb4', belt_every=10, base_zone=26, base_col='#d4c9b0'),
    'brick_dark': lambda cv, W, H, z0, r: punched(cv, W, H, z0, r, '#6e5547', '#3c4147', '#8a6f5f', pitch=3.4, ww=1.5, wh=2.6, floor=4.5, sill=.9),
    'plaza_stone': lambda cv, W, H, z0, r: punched(cv, W, H, z0, r, '#d9d0b8', '#4a4e55', '#e8e0cc', pitch=3.2, ww=1.3, wh=2.1, floor=3.6, belt='#c9bfa4', belt_every=6, base_zone=8 if z0 < 1 else 0, base_col='#c8bfa4', lit=.1),
    'dakota_brick': lambda cv, W, H, z0, r: punched(cv, W, H, z0, r, '#c4a67a', '#40444a', '#a07a5e', pitch=3.4, ww=1.2, wh=2.2, floor=4.4, belt='#a07a5e', belt_every=3, lit=.16),
    'sanremo_stone': lambda cv, W, H, z0, r: punched(cv, W, H, z0, r, '#d2c5a8', '#454950', '#e0d5bb', pitch=3.4, ww=1.4, wh=2.2, floor=3.7, belt='#bfb293', belt_every=9),
    'beresford_stone': lambda cv, W, H, z0, r: punched(cv, W, H, z0, r, '#c9b99b', '#454950', '#dccfb3', pitch=3.4, ww=1.4, wh=2.2, floor=3.7, belt='#b3a583', belt_every=9),
    'eldorado_stone': lambda cv, W, H, z0, r: punched(cv, W, H, z0, r, '#cdc2aa', '#454950', '#ddd3bd', pitch=3.4, ww=1.4, wh=2.3, floor=3.7, belt='#b0a58d', belt_every=8, lit=.15),
}

def wall_rects():
    """[(key, W, H, z0, style)] for every wall of every block, and the sign plates."""
    out = []
    for bid, b in SP.B.items():
        for blk in b['blocks']:
            r = blk['ring']
            for i in range(len(r)):
                p, q = r[i], r[(i + 1) % len(r)]; L = math.hypot(q[0] - p[0], q[1] - p[1])
                if L < .3: continue
                out.append((f"{bid}:{blk['id']}:{i}", L, blk['z1'] - blk['z0'], blk['z0'], blk['style']))
        for k, o in enumerate(b['orns']):
            if o['kind'] == 'sign': out.append((f"{bid}:sign{k}", math.hypot(o['ring'][1][0] - o['ring'][0][0], o['ring'][1][1] - o['ring'][0][1]), o['z1'] - o['z0'], 0, 'sign:' + o['text']))
    return out

def paint(key, W, H, z0, style, ppm):
    cv = Canvas(W, H, ppm); rng = np.random.default_rng(seed_of(key))
    if style.startswith('sign:'):
        cv.px[..., :3] = hexc('#26211f'); cv.px[..., 3] = 0
        img = Image.new('RGBA', (cv.w, cv.h), (38, 33, 31, 0)); d = ImageDraw.Draw(img)
        f = ImageFont.truetype('DejaVuSans-Bold.ttf', max(8, int(cv.h * .72))); tw = d.textlength(style[5:], font=f)
        d.text(((cv.w - tw) / 2, cv.h * .1), style[5:], font=f, fill=(238, 78, 52, 255)); a = np.asarray(img, np.float32)
        base = np.zeros_like(a); base[..., :3] = hexc('#26211f'); m = (a[..., 3:4] > 128)
        base[..., :3] = np.where(m, a[..., :3], base[..., :3]); base[..., 3] = np.where(m[..., 0], 255, 0)
        return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), 'RGBA')
    STYLE[style](cv, W, H, z0, rng)
    return Image.fromarray(np.clip(cv.px, 0, 255).astype(np.uint8), 'RGBA')

def build(ppm_tall=1.7, ppm_low=2.6):
    rects = wall_rects()
    while True:
        imgs = {}
        for key, W, H, z0, style in rects:
            ppm = ppm_tall if (z0 + H) > 110 else ppm_low
            if style.startswith('sign:'): ppm = 6
            imgs[key] = paint(key, W, H, z0, style, ppm)
        # shelf pack, tallest first
        order = sorted(imgs, key=lambda k: -imgs[k].height); x = y = shelf = 0; pos = {}; ok = True
        x = 8; y = 0; shelf = 8   # (the solid swatch at 0,0 is 8 × 8)
        for k in order:
            w, h = imgs[k].size; w += PAD * 2; h += PAD * 2
            if x + w > AW: x = 0; y += shelf; shelf = 0
            if y + h > AH: ok = False; break
            pos[k] = (x, y); x += w; shelf = max(shelf, h)
        if ok: return imgs, pos, ppm_tall, ppm_low
        ppm_tall *= .88; ppm_low *= .88; print(f'  atlas full: ppm → {ppm_tall:.2f}/{ppm_low:.2f}')

imgs, pos, pt, pl = build()
atlas = np.zeros((AH, AW, 4), np.uint8); atlas[:8, :8] = (255, 255, 255, 0)
layout = {'atlas': [AW, AH], 'swatch': [0, 0, 8, 8], 'walls': {}}
for k, (x, y) in pos.items():
    im = np.asarray(imgs[k]); h, w = im.shape[:2]
    pad = np.pad(im, ((PAD, PAD), (PAD, PAD), (0, 0)), mode='edge')
    atlas[y:y + h + PAD * 2, x:x + w + PAD * 2] = pad
    layout['walls'][k] = [x + PAD, y + PAD, w, h]
out = os.path.join(ROOT, 'models/nyc/skyline.webp'); os.makedirs(os.path.dirname(out), exist_ok=True)
Image.fromarray(atlas, 'RGBA').save(out, quality=82, alpha_quality=90, method=4, exact=True)
layout['avg'] = {}
for bid in SP.B:
    ks = [k for k in imgs if k.startswith(bid + ':') and ':sign' not in k]
    tot = np.zeros(3); n = 0
    for k in ks: a = np.asarray(imgs[k], np.float32)[..., :3]; tot += a.reshape(-1, 3).sum(0); n += a.shape[0] * a.shape[1]
    layout['avg'][bid] = [round(float(v) / 255, 3) for v in (tot / max(1, n))]
json.dump(layout, open(os.path.join(HERE, 'skyline_layout.json'), 'w'), separators=(',', ':'))
used = sum(imgs[k].width * imgs[k].height for k in imgs)
print(f'skyline atlas: {len(imgs)} walls, {used / (AW * AH) * 100:.0f}% filled, ppm {pt:.2f}/{pl:.2f}, {os.path.getsize(out) / 1e6:.2f} MB webp')
