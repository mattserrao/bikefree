#!/usr/bin/env python3
"""[menu review, 11 Dec] Long Valley's menu map as a stylised satellite picture (user: "make it more of a stylized satellite
image with the different biomes, blooming colors, bike routes show"): the ground's own data — the land cover grid
(routes/cities/longvalley-land.bin.gz), the terrain (tools/.cache/longvalley/terrain.npz, world.py), the map profile's
biomes (the Pic's snow, the moor, Île de Braise) — drawn as a painted aerial view: hill shading, fields in bloom
(sunflower, lavender, poppy, ripe wheat, young green), woods with a canopy texture, the villages' roofs, sand and dunes,
the sea deep to shallow.

    python3 tools/longvalley/map_image.py [--routes] [--out routes/places/longvalley-map.webp]
    (--routes: the preset routes drawn over it too — a preview; the app draws its own lines over the plain picture)
Writes the picture in the land grid's own frame (west…east, south…north: routes/cities/longvalley-city.json land) so the
menu can lay it under its lines with the same box.
"""
import gzip, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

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

# the terrain on the land grid
T = np.load(os.path.join(ROOT, 'tools/.cache/longvalley/terrain.npz'))
G, x0, y0, cell = T['G'], float(T['x0']), float(T['y0']), float(T['cell'])
LAT0, LON0 = LY.ORIGIN
KY, KX = 110540.0, 111320.0 * math.cos(math.radians(LAT0))
X, Y = (LON - LON0) * KX, (LAT - LAT0) * KY
Z = ndimage.map_coordinates(G, [(Y - y0) / cell, (X - x0) / cell], order=1, mode='nearest')
prof = json.load(open(os.path.join(ROOT, 'routes/cities/longvalley.json')))['profile']

def hexc(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32)
rng = np.random.default_rng(7)
def noise(scale, seed):
    r = np.random.default_rng(seed).random((H // scale + 2, W // scale + 2)).astype(np.float32)
    return ndimage.zoom(r, scale, order=3)[:H, :W]
n1, n2, n3 = noise(6, 1), noise(24, 2), noise(80, 3)

C = np.zeros((H, W, 3), np.float32)
def paint(mask, base, var=.08, nz=None):
    nz = n2 if nz is None else nz
    C[mask] = base * (1 + var * (nz[mask][:, None] - .5) * 2)

# the ground: pasture, grass, yards (villages), woods, crops, sand, water
# fields: a patchwork of plots (a skewed grid, ~330 × 230 m, its lines wandering), each its own shade, hedges between
wx, wy = X + 30 * (n2 - .5) * 2, Y + 30 * (n3 - .5) * 2
fx, fy = np.floor((wx * .94 + wy * .34) / 330).astype(np.int64), np.floor((wy * .94 - wx * .34) / 230).astype(np.int64)
fid = ((fx * 73856093) ^ (fy * 19349663)) & 0xffff
PAST = [hexc('#93b85a'), hexc('#a6c463'), hexc('#86ad55'), hexc('#b5c76f'), hexc('#9fbe74'), hexc('#c2c27a')]
past = land == 11
for k, col in enumerate(PAST):
    m = past & (fid % len(PAST) == k); C[m] = col * (1 + .06 * (n1[m][:, None] - .5))
edge = (np.diff(fid, axis=0, prepend=fid[:1]) != 0) | (np.diff(fid, axis=1, prepend=fid[:, :1]) != 0)
hedge = edge & np.isin(land, (10, 11))
paint(land == 1, hexc('#a9c76a'), .1)
paint(land == 0, hexc('#b9b2a3'), .05)
paint(land == 8, hexc('#c9b8a0'), .1, n1)
woods = land == 2
paint(woods, hexc('#3f6b35'), .22, n1 * .7 + n3 * .3)
paint(land == 5, hexc('#e3c98f'), .1, n3)
# fields in bloom: each field (a 60 m block of crop cells) its own crop — the menu's postcard summer
crop = land == 10
h = fid
BLOOM = [hexc('#f0c22e'), hexc('#f0c22e'), hexc('#a184d4'), hexc('#dcb45c'), hexc('#dcb45c'), hexc('#8fbf4a'), hexc('#d65a44'), hexc('#c9d36a')]
for k, col in enumerate(BLOOM):
    m = crop & (h % len(BLOOM) == k)
    # (rows: the field's drill lines, a faint stripe)
    stripe = .94 + .06 * np.sin((X[m] * .7 + Y[m] * .45) * 1.3)
    C[m] = col * stripe[:, None]
hedge &= ~(inbox_ := (LAT > prof['snow']['box'][0]) & (LON > prof['snow']['box'][1]) & (LON < prof['snow']['box'][3]))
C[hedge] = C[hedge] * .6 + hexc('#4a6a34') * .4
# the villages: roofs (slate and terracotta) in their yards
vil = land == 8
n0 = noise(2, 4)
roof = vil & (n0 > .6)
C[roof] = np.where((fid[roof] % 3 == 0)[:, None], hexc('#6d6f78'), hexc('#b8654a')) * (1 + .1 * (n2[roof][:, None] - .5))
# the moor: heather and gorse
mo = prof['moor']; mc = np.array([(mo['c'][1] - LON0) * KX, (mo['c'][0] - LAT0) * KY])
rr = ((X - mc[0]) / mo['a']) ** 2 + ((Y - mc[1]) / mo['b']) ** 2 + .35 * (n2 - .5)   # (a ragged edge)
moor = (rr < 1) & np.isin(land, (1, 11))
heath = (n1[moor] * .6 + n2[moor] * .4)
mix = np.clip((heath - .38) * 4, 0, 1)[:, None]
C[moor] = (hexc('#8a5a86') * mix + hexc('#a88f58') * (1 - mix)) * (1 + .1 * (n1[moor][:, None] - .5))
gorse = moor & (n1 > .78); C[gorse] = hexc('#d6b83a')
# Île de Braise: black sand and ash, the crater's lava
vo = prof['volcanic']; vc = np.array([(vo['c'][1] - LON0) * KX, (vo['c'][0] - LAT0) * KY]); cs, sn = math.cos(vo['rot']), math.sin(vo['rot'])
dx, dy = X - vc[0], Y - vc[1]; u, v = dx * cs + dy * sn, -dx * sn + dy * cs
volc = (u / vo['a']) ** 2 + (v / vo['b']) ** 2 < 1
volc &= land != 3
C[volc] = hexc('#3b3633') * (1 + .25 * (n1[volc][:, None] - .5))
cone = np.array([(vo['cone'][1] - LON0) * KX, (vo['cone'][0] - LAT0) * KY]); rc = np.hypot(X - cone[0], Y - cone[1])
C[(rc < vo['rimM'] * .55) & volc] = hexc('#e2582a')
# the Pic: bare rock above the rock line, snow above the snow line
sw = prof['snow']; box = sw['box']
inbox = (LAT > box[0]) & (LAT < box[2]) & (LON > box[1]) & (LON < box[3]) & (land != 3)
rock = inbox & (Z > sw['rockM'])
C[rock] = C[rock] * .45 + hexc('#8f8a82') * .55
snow = inbox & (Z > sw['lineM'] + (sw['fullM'] - sw['lineM']) * n2) & (np.hypot(*np.gradient(Z, city['m'])) < .9)
C[snow] = hexc('#f4f6f8') * (1 - .06 * n1[snow][:, None])

# the sea and the lakes: deep to shallow by the distance to the shore
water = land == 3
d = ndimage.distance_transform_edt(water) * city['m']
deep, shallow, turq = hexc('#1f4f7a'), hexc('#3f86a6'), hexc('#7cc7c4')
f = np.clip(d / 260, 0, 1)[..., None]
Wc = turq * np.clip(1 - d / 40, 0, 1)[..., None] + (shallow * (1 - f) + deep * f) * (1 - np.clip(1 - d / 40, 0, 1)[..., None])
C[water] = Wc[water] * (1 + .05 * (n3[water][:, None] - .5))

# hill shading (light from the north-west), stronger on the land than on the water
gy, gx = np.gradient(np.where(water, ndimage.uniform_filter(Z, 3), Z), city['m'])
nx_, ny_, nz_ = -gx * 1.6, gy * 1.6, np.ones_like(Z)
L = np.array([-.55, .55, .63]); L /= np.linalg.norm(L)
shade = (nx_ * L[0] + ny_ * L[1] + nz_ * L[2]) / np.sqrt(nx_ ** 2 + ny_ ** 2 + 1)
shade = np.clip(shade, 0, 1)
k = np.where(water, .15, .85)[..., None]
C = C * ((1 - k) + k * (.35 + .9 * shade[..., None]))
# woods' canopy: a dappled texture of crowns, darker in their shade
can = woods & (n1 < .35)
C[can] *= .78
# a soft painterly finish
img = Image.fromarray(np.clip(C, 0, 255).astype(np.uint8))
img = img.filter(ImageFilter.SMOOTH_MORE)

if '--routes' in args:
    g = json.load(open(os.path.join(ROOT, 'routes/cities/longvalley.json')))
    edges = {}
    for e in g['edges']:
        la = np.cumsum(e['lat']) * g['unit']['latlon']; lo = np.cumsum(e['lon']) * g['unit']['latlon']
        edges[e['id']] = list(zip(((lo - city['west']) / (city['east'] - city['west']) * W).tolist(), ((city['north'] - la) / (city['north'] - city['south']) * H).tolist()))
    dr = ImageDraw.Draw(img, 'RGBA')
    for e in edges.values(): dr.line(e, fill=(255, 255, 255, 110), width=2)
    for p in g['presets']:
        for key in p['path']:
            pts = edges[key[:-1]]
            dr.line(pts, fill=(255, 255, 255, 235), width=7)
    for p in g['presets']:
        for key in p['path']:
            dr.line(edges[key[:-1]], fill=(255, 90, 40, 255), width=4)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
if OUT.endswith('.webp'):
    img.save(OUT, 'WEBP', quality=72, method=6)
    # (its box, for the menu's map: js/app/city-panel.js lays the picture under its lines by it)
    json.dump({'format': 'bikefree-map-image-1', 'image': os.path.relpath(OUT, ROOT), 'box': [city['west'], city['south'], city['east'], city['north']]},
              open(OUT[:-5] + '.json', 'w'), indent=1)
else: img.save(OUT, quality=85)
print(f'wrote {OUT}: {W} × {H} ({os.path.getsize(OUT) // 1024} KB)')
