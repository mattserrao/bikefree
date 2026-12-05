#!/usr/bin/env python3
"""NYC's road-decal atlas (user, 5 Dec 2026, item 4): textures/nyc-decals.png, one 2048 x 1024 RGBA sheet of worn white
paint on clear — the bike stencil, the "PEDESTRIANS" lane text, arrows, a zebra crossing, and the pedestrian signal heads'
walk and don't-walk icons on a dark housing. js/world/toolbox/effects/park-decals.js lays them on the drives. The cells
(px, [x, y, w, h]) are CELLS below — the same numbers in the effect.

  python3 tools/nyc_decals.py
"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
W, H, SS = 2048, 1024, 2
CELLS = {'bike': [0, 0, 512, 512], 'arrow': [512, 0, 256, 512], 'chevron': [768, 0, 512, 256], 'ped': [0, 512, 1536, 256],
         'zebra': [1280, 0, 512, 512], 'walk': [1792, 0, 256, 256], 'hand': [1792, 256, 256, 256], 'housing': [1536, 768, 256, 256], 'dark': [1792, 768, 8, 8],
         'runner': [1536, 512, 256, 256], 'grate': [1792, 512, 128, 256], 'crack': [0, 768, 1024, 128], 'patch': [1024, 768, 512, 256], 'leaves': [0, 896, 1024, 128]}
img = Image.new('L', (W * SS, H * SS), 0)   # paint coverage
d = ImageDraw.Draw(img)
S = lambda v: int(v * SS)
def cell(n): x, y, w, h = CELLS[n]; return x, y, w, h
def poly(pts, fill=255): d.polygon([(S(x), S(y)) for x, y in pts], fill=fill)
def line(a, b, w): d.line([(S(a[0]), S(a[1])), (S(b[0]), S(b[1]))], fill=255, width=S(w))
def ring(c, r, w): d.ellipse([S(c[0] - r), S(c[1] - r), S(c[0] + r), S(c[1] + r)], outline=255, width=S(w))

# --- bike stencil (a bicycle, side on, in a 512 cell; "up" = the way of travel is the image's right)
x0, y0, w, h = cell('bike')
fx, fy = x0 + 120, y0 + 330; rx, ry = x0 + 392, y0 + 330; R = 82   # wheels
ring((fx, fy), R, 20); ring((rx, ry), R, 20)
crank = (x0 + 262, y0 + 330); seat = (x0 + 238, y0 + 200); bars = (x0 + 340, y0 + 190)
line((rx, ry), crank, 18); line(crank, seat, 18); line(seat, (x0 + 322, y0 + 250), 18); line(crank, (x0 + 322, y0 + 250), 18); line((x0 + 322, y0 + 250), bars, 18)
line(bars, (fx, fy), 16); line((x0 + 322, y0 + 250), (rx, ry), 16)
line((x0 + 205, y0 + 190), (x0 + 275, y0 + 190), 22); line(bars, (x0 + 372, y0 + 176), 16)
# --- arrow (straight, head to the top of its cell)
x0, y0, w, h = cell('arrow')
poly([(x0 + 128, y0 + 30), (x0 + 236, y0 + 190), (x0 + 160, y0 + 190), (x0 + 160, y0 + 480), (x0 + 96, y0 + 480), (x0 + 96, y0 + 190), (x0 + 20, y0 + 190)])
# --- a double chevron
x0, y0, w, h = cell('chevron')
for k in range(2):
    oy = y0 + 20 + k * 110
    poly([(x0 + 30, oy), (x0 + 256, oy + 80), (x0 + 482, oy), (x0 + 482, oy + 36), (x0 + 256, oy + 116), (x0 + 30, oy + 36)][:6])
# --- the lane text
x0, y0, w, h = cell('ped')
f = ImageFont.truetype('DejaVuSans-Bold.ttf', S(176))
tw = d.textlength('PEDESTRIANS', font=f); d.text((S(x0 + (w - tw / SS) / 2), S(y0 + 30)), 'PEDESTRIANS', font=f, fill=255)
# --- zebra: six bars across (bars run along the cell's long side, the road's travel direction)
x0, y0, w, h = cell('zebra')
for k in range(6): poly([(x0 + 14 + k * 82, y0 + 0), (x0 + 14 + k * 82 + 50, y0 + 0), (x0 + 14 + k * 82 + 50, y0 + h), (x0 + 14 + k * 82, y0 + h)])
# --- the signal icons (white on the housing's dark: drawn into their own coverage, the housing painted by colour below)
x0, y0, w, h = cell('walk')
cx = x0 + 128; d.ellipse([S(cx - 26), S(y0 + 20), S(cx + 26), S(y0 + 72)], fill=255)   # head
poly([(cx - 36, y0 + 84), (cx + 36, y0 + 84), (cx + 30, y0 + 160), (cx - 30, y0 + 160)])   # torso
line((cx - 8, y0 + 150), (cx - 40, y0 + 236), 26); line((cx + 8, y0 + 150), (cx + 44, y0 + 236), 26); line((cx - 34, y0 + 90), (cx - 62, y0 + 150), 20); line((cx + 34, y0 + 90), (cx + 66, y0 + 140), 20)
x0, y0, w, h = cell('hand')
cx = x0 + 128
poly([(cx - 60, y0 + 100), (cx + 60, y0 + 100), (cx + 60, y0 + 190), (cx + 20, y0 + 240), (cx - 40, y0 + 240), (cx - 60, y0 + 190)])
for k, (fx_, top) in enumerate([(-54, 36), (-18, 14), (18, 14), (54, 36)]): poly([(cx + fx_ - 14, y0 + top), (cx + fx_ + 14, y0 + top), (cx + fx_ + 14, y0 + 120), (cx + fx_ - 14, y0 + 120)])
# --- a runner (pedestrian-lane stencil; facing right)
x0, y0, w, h = cell('runner')
d.ellipse([S(x0 + 150), S(y0 + 20), S(x0 + 196), S(y0 + 66)], fill=255)                      # head
line((x0 + 120, y0 + 90), (x0 + 150, y0 + 160), 34)                                           # torso, leaning into the stride
line((x0 + 150, y0 + 160), (x0 + 205, y0 + 205), 24); line((x0 + 205, y0 + 205), (x0 + 200, y0 + 245), 22)   # front leg
line((x0 + 150, y0 + 160), (x0 + 95, y0 + 195), 24); line((x0 + 95, y0 + 195), (x0 + 55, y0 + 170), 22)      # back leg
line((x0 + 130, y0 + 100), (x0 + 180, y0 + 125), 20); line((x0 + 180, y0 + 125), (x0 + 205, y0 + 100), 18)   # front arm
line((x0 + 125, y0 + 100), (x0 + 75, y0 + 115), 20); line((x0 + 75, y0 + 115), (x0 + 55, y0 + 150), 18)      # back arm
img = img.resize((W, H), Image.LANCZOS)
cov = np.asarray(img, dtype=np.float32) / 255
# worn paint: patchy loss, fine chips, a little grey
rng = np.random.default_rng(5)
def noise(sz, scale):
    a = rng.random((H // sz + 2, W // sz + 2)).astype(np.float32)
    return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), dtype=np.float32) / 255
n = .6 * noise(48, 1) + .4 * noise(10, 1)
wear = np.clip((n - .28) * 3.2, 0, 1)
alpha = np.round(cov * (.82 + .16 * wear) * 12) / 12
rgb = np.stack([np.full((H, W), 238), np.full((H, W), 236), np.full((H, W), 228)], -1).astype(np.float32) 
out = np.zeros((H, W, 4), np.float32); out[..., :3] = rgb; out[..., 3] = alpha * 255
# the signal housing: dark steel with the icons in amber (walk: white, hand: orange) over it
x0, y0, w, h = CELLS['walk']; y1 = CELLS['hand'][1]
for name, col in (('walk', (240, 244, 235)), ('hand', (255, 120, 40))):
    x, y, ww, hh = CELLS[name]
    m = cov[y:y + hh, x:x + ww]
    out[y:y + hh, x:x + ww, :3] = np.array((28, 30, 32)) * (1 - m[..., None]) + np.array(col) * m[..., None]
    out[y:y + hh, x:x + ww, 3] = 255
x, y, ww, hh = CELLS['housing']; out[y:y + hh, x:x + ww] = (30, 32, 34, 255)
x, y, ww, hh = CELLS['dark']; out[y:y + hh, x:x + ww] = (24, 26, 28, 255)
res = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')
# --- the surface's wear (dark on clear): crack sealing, patches, a drain grate, and fall leaves for the gutters
rg = random.Random(11); drw = ImageDraw.Draw(res)
x, y, ww, hh = CELLS['crack']; blank = Image.new('RGBA', (ww, hh), (0, 0, 0, 0)); cd = ImageDraw.Draw(blank)
for k in range(2):   # two long sealed cracks, wandering, with a few branches
    cy = hh * (.3 + .4 * k); px = 0; py = cy
    while px < ww:
        nx = px + rg.uniform(12, 30); ny = max(14, min(hh - 14, py + rg.uniform(-9, 9)))
        cd.line([(px, py), (nx, ny)], fill=(18, 18, 20, 215), width=rg.choice((5, 6, 7))); px, py = nx, ny
        if rg.random() < .08: cd.line([(px, py), (px + rg.uniform(20, 50), py + rg.uniform(-30, 30))], fill=(18, 18, 20, 190), width=4)
res.paste(blank, (x, y))
x, y, ww, hh = CELLS['patch']; blank = Image.new('RGBA', (ww, hh), (0, 0, 0, 0)); cd = ImageDraw.Draw(blank)
pts = [(30 + rg.uniform(-6, 6), 30 + rg.uniform(-6, 6)), (ww - 30 + rg.uniform(-8, 8), 34 + rg.uniform(-6, 6)), (ww - 24 + rg.uniform(-8, 8), hh - 30 + rg.uniform(-6, 6)), (36 + rg.uniform(-8, 8), hh - 26 + rg.uniform(-6, 6))]
cd.polygon(pts, fill=(14, 14, 16, 120)); cd.line(pts + [pts[0]], fill=(10, 10, 12, 200), width=6)   # a darker repair with a sealed edge
for _ in range(900): cx_, cy_ = rg.uniform(40, ww - 40), rg.uniform(40, hh - 40); cd.point((cx_, cy_), fill=(60, 60, 62, 90))
res.paste(blank, (x, y))
x, y, ww, hh = CELLS['grate']; blank = Image.new('RGBA', (ww, hh), (28, 29, 31, 255)); cd = ImageDraw.Draw(blank)
cd.rectangle([6, 6, ww - 7, hh - 7], outline=(64, 62, 58, 255), width=7)
for k in range(8): cd.rectangle([22 + k * 12, 24, 28 + k * 12, hh - 25], fill=(8, 8, 9, 255))   # the slots
res.paste(blank, (x, y))
x, y, ww, hh = CELLS['leaves']; blank = Image.new('RGBA', (ww, hh), (0, 0, 0, 0)); cd = ImageDraw.Draw(blank)
LC = [(196, 158, 62), (172, 104, 44), (150, 112, 52), (112, 120, 52), (128, 84, 46), (186, 140, 54)]
for _ in range(210):
    cx_, cy_ = rg.uniform(10, ww - 10), hh / 2 + rg.gauss(0, hh * .2); r = rg.uniform(4, 8); c = rg.choice(LC); a = rg.uniform(0, 3.14)
    cd.polygon([(cx_ + r * 1.5 * math.cos(a), cy_ + r * 1.5 * math.sin(a)), (cx_ + r * .6 * math.cos(a + 1.6), cy_ + r * .6 * math.sin(a + 1.6)), (cx_ - r * 1.5 * math.cos(a), cy_ - r * 1.5 * math.sin(a)), (cx_ + r * .6 * math.cos(a - 1.6), cy_ + r * .6 * math.sin(a - 1.6))], fill=c + (235,))
res.paste(blank, (x, y))
path = os.path.join(ROOT, 'textures/nyc-decals.png')
res.save(path, optimize=True)
print(f'textures/nyc-decals.png {W}x{H} {os.path.getsize(path) / 1e6:.2f} MB')
