#!/usr/bin/env python3
"""Côte des Brumes' map picture (the menu's map, the planner, the route cards): an illustrated game / travel-poster map
built from the map's own data — the land cover grid (routes/cities/longvalley-city.json land), the terrain
(tools/.cache/longvalley/terrain.npz, world.py) and the profile's biomes (the Pic's snow, the moor, Île de Braise).

[11 Dec 2026] Owner's picks after three style studies (flat illustrated / watercolour / topographic): "A · Flat
illustrated", "Bright summer", "Landmark icons, Area names"; used on the menu map, the planner and the route cards.
  - every area a smooth flat shape (the grid's steps and specks gone), a 3-step soft shade from the relief
  - the sea flat blue, lighter by the shore, rings offshore, a white surf line; the lakes the same
  - fields in large parcels: sunflower, lavender, ripe wheat, poppy — rows drawn as soft stripes
  - woods: a darker green with round crowns; the moor heather purple with gorse; the dunes' soft ripples
  - the Pic: rock bands up to a clean snow cap; Île de Braise: black ash, its crater and lava
  - landmark icons (lighthouse, windmill, chapels, abbey, keep, château, oasis, crater) and the areas' names in a
    painted-map lettering; the app draws the places and routes over it

    python3 tools/longvalley/map_image.py [--out routes/places/longvalley-map.webp] [--routes]   (--routes: a preview)
Needs numpy, scipy, opencv-python, Pillow; cairocffi for the icons and lettering (left out without it).
"""
import gzip, json, math, os, sys
import numpy as np
import cv2
from scipy import ndimage
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'longvalley'))
import layout as LY  # noqa: E402

args = sys.argv[1:]
OUT = args[args.index('--out') + 1] if '--out' in args else os.path.join(ROOT, 'routes/places/longvalley-map.webp')
city = json.load(open(os.path.join(ROOT, 'routes/cities/longvalley-city.json')))['land']
W, H = city['nx'], city['ny']
land = np.frombuffer(gzip.open(os.path.join(ROOT, city['file'])).read(), dtype=np.uint8)[:W * H].reshape(H, W)   # (row 0 north)
lon = city['west'] + (np.arange(W) + .5) / W * (city['east'] - city['west'])
lat = city['north'] - (np.arange(H) + .5) / H * (city['north'] - city['south'])
LON, LAT = np.meshgrid(lon, lat)
T = np.load(os.path.join(ROOT, 'tools/.cache/longvalley/terrain.npz'))
G, x0, y0, cell = T['G'], float(T['x0']), float(T['y0']), float(T['cell'])
LAT0, LON0 = LY.ORIGIN
KY, KX = 110540.0, 111320.0 * math.cos(math.radians(LAT0))
X, Y = (LON - LON0) * KX, (LAT - LAT0) * KY
Z = ndimage.map_coordinates(G, [(Y - y0) / cell, (X - x0) / cell], order=1, mode='nearest')
prof = json.load(open(os.path.join(ROOT, 'routes/cities/longvalley.json')))['profile']
heroes = json.load(open(os.path.join(ROOT, 'routes/cities/longvalley-heroes.json')))
px = lambda la, lo: ((lo - city['west']) / (city['east'] - city['west']) * W, (city['north'] - la) / (city['north'] - city['south']) * H)

def noise(scale, seed):
    r = np.random.default_rng(seed).random((H // scale + 2, W // scale + 2)).astype(np.float32)
    return ndimage.zoom(r, scale, order=3)[:H, :W]
def hexc(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
def smooth(mask, sigma, t=.5, warp=0, seed=1):
    """A class's cells as a smooth shape: blurred, a little wobbled, thresholded — no grid steps, no specks."""
    f = ndimage.gaussian_filter(mask.astype(np.float32), sigma)
    if warp: f = f + (noise(60, seed) - .5) * warp
    return f > t

# ---- the areas, as smooth shapes -----------------------------------------------------------------------------------
water = smooth(land == 3, 3)
sand = smooth(land == 5, 7, .5, .16, 2) & ~water
woods = ndimage.binary_opening(smooth(land == 2, 5, .5, .14, 3) & ~water, structure=np.ones((5, 5)))   # (no slivers)
crops = smooth(land == 10, 5) & ~water
village = smooth(land == 8, 4, .42) & ~water
mo = prof['moor']; mc = ((mo['c'][1] - LON0) * KX, (mo['c'][0] - LAT0) * KY)
moor = (((X - mc[0]) / mo['a']) ** 2 + ((Y - mc[1]) / mo['b']) ** 2 + (noise(90, 4) - .5) * .45 < 1) & ~water & ~woods
vo = prof['volcanic']; vc = ((vo['c'][1] - LON0) * KX, (vo['c'][0] - LAT0) * KY); cs, sn = math.cos(vo['rot']), math.sin(vo['rot'])
u, v = (X - vc[0]) * cs + (Y - vc[1]) * sn, -(X - vc[0]) * sn + (Y - vc[1]) * cs
volc = ((u / vo['a']) ** 2 + (v / vo['b']) ** 2 < 1) & ~water
cone = ((vo['cone'][1] - LON0) * KX, (vo['cone'][0] - LAT0) * KY); rc = np.hypot(X - cone[0], Y - cone[1])
sw = prof['snow']; box = sw['box']
dbox = np.minimum.reduce([(LAT - box[0]) * KY, (box[2] - LAT) * KY, (LON - box[1]) * KX, (box[3] - LON) * KX])
Zs = ndimage.gaussian_filter(Z, 10)
inPic = smooth((dbox > 250 * noise(80, 15)) & ~water, 8, .5, .3, 15) & ~water   # (the massif's box: ragged, not a ruled edge)
rock = smooth(inPic & (Zs > sw['rockM']), 6, .5, .2, 5) & inPic
snow = smooth(inPic & (Zs > sw['lineM']), 6, .5, .25, 6) & rock
dshore = ndimage.distance_transform_edt(water) * city['m']
gy, gx = np.gradient(ndimage.gaussian_filter(Z, 6), city['m'])
Ld = np.array([-.55, .55, .63]); Ld /= np.linalg.norm(Ld)
shade = np.clip((-gx * Ld[0] * 2.4 + gy * Ld[1] * 2.4 + Ld[2]) / np.sqrt((gx * 2.4) ** 2 + (gy * 2.4) ** 2 + 1), 0, 1)

# field parcels: a wandering grid, ~420 × 280 m
wx, wy = X + 140 * (noise(80, 7) - .5) * 2, Y + 140 * (noise(80, 8) - .5) * 2
fx, fy = np.floor((wx * .94 + wy * .34) / 420).astype(np.int64), np.floor((wy * .94 - wx * .34) / 280).astype(np.int64)
fid = ((fx * 73856093) ^ (fy * 19349663)) & 0xffff

P = dict(sea='#2f7fbf', sea2='#4ea0d4', shallow='#86d2dc', foam='#ffffff', grass='#9fd062', grass2='#8fc558', grass3='#b3d96f',
         woods='#3f8c45', crown='#357a3c', crownHi='#5ea953', sand='#f2d79a', dune='#e6c47f', moor='#9a6fb0', moor2='#b088c2',
         gorse='#f0c838', village='#f3e6cf', roof='#d9694c', roof2='#8a8f9c', rock='#b7b1a8', rock2='#a49d94', rock3='#c9c3ba',
         snow='#fbfcfd', ash='#3f3a38', ash2='#55504c', lava='#ff6a2b', lava2='#ffb02e')
C = np.zeros((H, W, 3), np.float32)
C[:] = hexc(P['grass'])
C[fid % 4 == 0] = hexc(P['grass2']) * .5 + hexc(P['grass']) * .5; C[fid % 4 == 1] = hexc(P['grass3']) * .5 + hexc(P['grass']) * .5   # (the meadows' parcels: barely there)
# fields in bloom: rows as soft stripes along each parcel's own angle
BLOOM = [('#f6c933', '#e8b21f'), ('#a988dc', '#9270c8'), ('#ecc46c', '#dcae55'), ('#e5604b', '#cf4b39'), ('#f6c933', '#e8b21f')]
ang = (fid % 7) * .45
rows = np.sin((X * np.cos(ang) + Y * np.sin(ang)) * .45) > .2
for k, (a, b) in enumerate(BLOOM):
    m = crops & (fid % len(BLOOM) == k)
    C[m & rows] = hexc(a); C[m & ~rows] = hexc(b)
# the moor: heather, lighter patches, gorse dots
C[moor] = hexc(P['moor']); C[moor & (noise(40, 9) > .58)] = hexc(P['moor2'])
C[moor & (noise(9, 10) > .8) & (noise(40, 11) > .55)] = hexc(P['gorse'])
# sand and the dunes' ripples
C[sand] = hexc(P['sand'])
C[sand & (np.sin(X * .045 + Y * .012 + noise(80, 12) * 9) > .72)] = hexc(P['dune'])
# villages: cream ground, roofs as small blocks in rows
C[village] = hexc(P['village'])
rx, ry = (X * .94 + Y * .34), (Y * .94 - X * .34)
roofs = village & ((rx % 40) < 26) & ((ry % 30) < 18) & (noise(12, 13) > .25)
C[roofs] = hexc(P['roof']); C[roofs & (fid % 5 == 0)] = hexc(P['roof2'])
# woods: the flat shape, then round crowns on a jittered hex grid, the lit (north-west) side lighter
C[woods] = hexc(P['woods'])
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
cp = 11.0
row = np.floor(yy / cp); off = (row % 2) * cp / 2
cxp = np.floor((xx - off) / cp) * cp + cp / 2 + off; cyp = row * cp + cp / 2
jit = (noise(2, 14) - .5) * 3
rr = np.hypot(xx - cxp - jit, yy - cyp + jit)
C[woods & (rr < 5.2)] = hexc(P['crown'])
C[woods & (rr < 2.6) & (xx - cxp < 0) & (yy - cyp < 0)] = hexc(P['crownHi'])
# the Pic: rock bands to a snow cap
lv = np.floor((Zs - sw['rockM']) / 110).astype(int)
for k, col in enumerate((P['rock'], P['rock2'], P['rock3'])):
    C[rock & (lv % 3 == k)] = hexc(col)
C[snow] = hexc(P['snow'])
# Île de Braise: ash, a rim, the lava lake
C[volc] = hexc(P['ash']); C[volc & (rc < vo['rimM'] * 1.1)] = hexc(P['ash2'])
C[volc & (rc < vo['rimM'] * .55)] = hexc(P['lava']); C[volc & (rc < vo['rimM'] * .3)] = hexc(P['lava2'])
# the relief: a soft light wash in 3 steps (not photographic)
sh = np.round(shade * 3) / 3
C *= np.where(water, 1, .86 + .18 * sh)[..., None]
# the sea: flat, lighter by the shore, rings offshore, a white surf line
f = np.clip(dshore / 260, 0, 1)[..., None]
sea = hexc(P['sea']) * f + hexc(P['sea2']) * (1 - f)
C[water] = sea[water]
C[water & (dshore < 35)] = hexc(P['shallow'])
for d in (80, 170, 290):
    ring = water & (np.abs(dshore - d) < 2.4); C[ring] = C[ring] * .82 + hexc(P['shallow']) * .18
coast = ndimage.binary_dilation(water, iterations=2) & ~water; C[coast] = hexc(P['foam'])
u8 = cv2.GaussianBlur(np.clip(C, 0, 255).astype(np.uint8), (0, 0), .7)

# ---- landmark icons and the areas' names (cairo) -------------------------------------------------------------------
try:
    import cairocffi as cairo
except ImportError:
    cairo = None
if cairo:
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    def rgb(h, a=1): c = hexc(h) / 255; cr.set_source_rgba(c[0], c[1], c[2], a)
    def outline(w=1.6): cr.set_line_width(w); rgb('#2b2b2b', .85); cr.stroke_preserve()
    def badge(x, y, r=13):
        cr.arc(x, y, r, 0, 2 * math.pi); rgb('#ffffff', .92); cr.fill_preserve(); cr.set_line_width(1.4); rgb('#2b2b2b', .35); cr.stroke()
    def lighthouse(x, y):
        badge(x, y)
        cr.move_to(x - 4, y + 8); cr.line_to(x - 2.5, y - 5); cr.line_to(x + 2.5, y - 5); cr.line_to(x + 4, y + 8); cr.close_path(); rgb('#ffffff'); cr.fill_preserve(); outline(1.2); cr.new_path()
        for k in (0, 1): cr.rectangle(x - 3.3 + k * .4, y - 1 + k * 5, 6.6 - k * .8, 2.2); rgb('#d9393a'); cr.fill()
        cr.rectangle(x - 3, y - 9, 6, 4); rgb('#ffd34a'); cr.fill_preserve(); outline(1); cr.new_path()
    def windmill(x, y):
        badge(x, y)
        cr.move_to(x - 4, y + 8); cr.line_to(x - 2.5, y - 2); cr.line_to(x + 2.5, y - 2); cr.line_to(x + 4, y + 8); cr.close_path(); rgb('#f1e6d0'); cr.fill_preserve(); outline(1.1); cr.new_path()
        for a in (.6, 2.17, 3.74, 5.31):
            cr.save(); cr.translate(x, y - 3); cr.rotate(a); cr.rectangle(-1.2, 0, 2.4, 9); rgb('#8a5a3b'); cr.fill(); cr.restore()
    def chapel(x, y):
        badge(x, y)
        cr.rectangle(x - 5, y - 1, 10, 8); rgb('#f3ede2'); cr.fill_preserve(); outline(1.1); cr.new_path()
        cr.move_to(x - 6, y - 1); cr.line_to(x, y - 6); cr.line_to(x + 6, y - 1); cr.close_path(); rgb('#6d6f7a'); cr.fill()
        cr.rectangle(x - .8, y - 11, 1.6, 6); rgb('#2b2b2b'); cr.fill(); cr.rectangle(x - 2.5, y - 9.5, 5, 1.4); cr.fill()
    def castle(x, y):
        badge(x, y)
        cr.rectangle(x - 7, y - 3, 14, 10); rgb('#d8cdb8'); cr.fill_preserve(); outline(1.1); cr.new_path()
        for k in range(4): cr.rectangle(x - 7 + k * 4, y - 6, 2.4, 3); rgb('#d8cdb8'); cr.fill()
        cr.rectangle(x - 1.5, y + 2, 3, 5); rgb('#5b4a3a'); cr.fill()
    def palm(x, y):
        badge(x, y)
        cr.move_to(x, y + 8); cr.curve_to(x + 1, y + 3, x + 1, y - 2, x, y - 4); cr.set_line_width(2); rgb('#8a5a3b'); cr.stroke()
        for a in (-2.6, -1.9, -1.2, -.5, .2):
            cr.save(); cr.translate(x, y - 4); cr.rotate(a); cr.scale(1, .45); cr.arc(5, 0, 5, 0, 2 * math.pi); cr.restore(); rgb('#3f9a44'); cr.fill()
    def volcano(x, y):
        badge(x, y)
        cr.move_to(x - 8, y + 7); cr.line_to(x - 2.5, y - 4); cr.line_to(x + 2.5, y - 4); cr.line_to(x + 8, y + 7); cr.close_path(); rgb('#4a4441'); cr.fill()
        cr.move_to(x - 2.5, y - 4); cr.line_to(x, y - 1); cr.line_to(x + 2.5, y - 4); cr.close_path(); rgb('#ff6a2b'); cr.fill()
        for dx in (-2, 1, 3): cr.arc(x + dx, y - 7 - abs(dx), 1.6, 0, 2 * math.pi); rgb('#bdb6b0', .9); cr.fill()
    def peak(x, y):
        badge(x, y)
        cr.move_to(x - 8, y + 6); cr.line_to(x - 1, y - 7); cr.line_to(x + 8, y + 6); cr.close_path(); rgb('#8f8a84'); cr.fill()
        cr.move_to(x - 4, y - 1); cr.line_to(x - 1, y - 7); cr.line_to(x + 2.2, y - 1.5); cr.line_to(x, y); cr.close_path(); rgb('#ffffff'); cr.fill()
    items = [it for l in heroes['landmarks'] if l.get('model') == 'lv_country' for it in l['items']]
    ICON = {'lv_cwindmill': windmill, 'lv_cchapel_spire': chapel, 'lv_cchapel_gable': chapel, 'lv_csailors_chapel': chapel,
            'lv_cabbey': chapel, 'lv_ckeep': castle, 'lv_cchateau': castle}
    marks = [(ICON[it['a']], *px(*it['p'][0])) for it in items if it['a'] in ICON]
    for l in heroes['landmarks']:
        if l.get('model') == 'lv_lighthouse': marks.append((lighthouse, *px(*l['center'])))
        if l.get('model') == 'lv_fort': marks.append((castle, *px(*l['center'])))
        if l.get('model') == 'lv_pic': marks.append((peak, *px(*l['center'])))
    marks.append((volcano, *px(*vo['cone'])))
    # the oasis: the largest patch of green with dunes all round it
    lab, n = ndimage.label(np.isin(land, (1, 11)))
    best = None
    for k in range(1, n + 1):
        m = lab == k; ys, xs = np.nonzero(m)
        if len(xs) < 20 or len(xs) > 20000: continue
        ring = ndimage.binary_dilation(m, iterations=3) & ~m
        if ring.any() and (land[ring] == 5).mean() > .9 and (best is None or len(xs) > best[0]): best = (len(xs), xs.mean(), ys.mean())
    if best: marks.append((palm, best[1], best[2]))
    S_ = 2.1   # (drawn for the menu's size: the picture is shown at about half its pixels)
    for f_, x, y in marks:
        cr.save(); cr.translate(x, y); cr.scale(S_, S_); f_(0, 0); cr.restore()
    # the areas' names: spaced capitals, white with a soft dark edge
    def name(text, la, lo, size=20, spacing=4.0, color='#fff8e6', italic=False):
        x, y = px(la, lo)
        cr.select_font_face('Lora' if italic else 'DejaVu Serif', cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cr.set_font_size(size)
        widths = [cr.text_extents(ch)[4] for ch in text]
        total = sum(widths) + spacing * (len(text) - 1)
        for pass_ in (0, 1):
            cx = x - total / 2
            for ch, wd in zip(text, widths):
                cr.move_to(cx, y); cr.text_path(ch); cx += wd + spacing
            if pass_ == 0: cr.set_line_width(6); rgb('#2a2a26', .8); cr.stroke()   # (a dark casing, as the roads: legible on any ground)
            else: rgb(color, 1); cr.fill()
    name('PIC DES BRUMES', 44.3598, -3.392, 34, 8)
    name('LANDES', 44.2935, -3.4300, 32, 9)
    name('LES DUNES', 44.358, -3.482, 34, 9)
    name('ÎLE DE BRAISE', 44.2672, -3.5085, 24, 5)
    name('Océan', 44.33, -3.5215, 40, 2, '#fff8e6', True)
    surf.flush()
    a = np.frombuffer(surf.get_data(), np.uint8).reshape(H, surf.get_stride() // 4, 4)[:, :W].astype(np.float32)
    al = a[..., 3:4] / 255
    u8 = np.clip(u8 * (1 - al) + a[..., [2, 1, 0]], 0, 255).astype(np.uint8)   # (cairo: premultiplied BGRA)

img = Image.fromarray(u8)
if '--routes' in args:
    from PIL import ImageDraw
    g = json.load(open(os.path.join(ROOT, 'routes/cities/longvalley.json')))
    edges = {}
    for e in g['edges']:
        la = np.cumsum(e['lat']) * g['unit']['latlon']; lo = np.cumsum(e['lon']) * g['unit']['latlon']
        edges[e['id']] = [px(a_, b_) for a_, b_ in zip(la, lo)]
    dr = ImageDraw.Draw(img, 'RGBA')
    for e in edges.values(): dr.line(e, fill=(255, 255, 255, 120), width=2)
    p0 = g['presets'][0]
    for key in p0['path']: dr.line(edges[key[:-1]], fill=(255, 255, 255, 240), width=8)
    for key in p0['path']: dr.line(edges[key[:-1]], fill=(255, 106, 43, 255), width=5)
os.makedirs(os.path.dirname(OUT) or '.', exist_ok=True)
if OUT.endswith('.webp'):
    img.save(OUT, 'WEBP', quality=80, method=6)
    if '--routes' not in args:
        json.dump({'format': 'bikefree-map-image-1', 'image': os.path.relpath(OUT, ROOT), 'box': [city['west'], city['south'], city['east'], city['north']]},
                  open(OUT[:-5] + '.json', 'w'), indent=1)
else: img.save(OUT, quality=88)
print(f'wrote {OUT}: {W} × {H} ({os.path.getsize(OUT) // 1024} KB)')
