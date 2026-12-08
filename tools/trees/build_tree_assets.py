#!/usr/bin/env python3
"""Tree Lab assets (tree-lab-test, 8 Dec 2026 — user: trees "towards realism", CC0 sources OK).

Builds the realistic trees' textures from CC0 photo-scanned sources (ambientCG, Poly Haven — see textures/trees/CREDITS.md)
plus a few painted where no CC0 source exists (red oak leaves, palm fronds, paper-birch bark):

  textures/trees/foliage_color.png    2048 x 2048 RGBA  branch-spray cards: colour (sRGB), alpha = coverage
  textures/trees/foliage_normal.png   2048 x 2048 RGBA  tangent-space normal (RGB, OpenGL convention), A = thickness/AO
  textures/trees/bark_<kind>.jpg      512 x 512        tiling bark colour, and bark_<kind>_n.jpg its normal (OpenGL)

Atlas cells (512 px, the card's foot — where it joins its branch — at the bottom centre, the spray growing up):
  row 0: maple A, maple B, birch A, birch B         row 1: oak A, oak B, spruce A, spruce B
  row 2: pine A, pine B, spruce C, pine C            row 3: palm frond (the whole row, 2048 x 512, base at the left)

  python3 tools/trees/build_tree_assets.py         (sources cached in tools/.cache/tree-src)
"""
import io, json, math, os, random, sys, urllib.request, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
CACHE = os.path.join(ROOT, 'tools', '.cache', 'tree-src')
OUT = os.path.join(ROOT, 'textures', 'trees')
os.makedirs(CACHE, exist_ok=True); os.makedirs(OUT, exist_ok=True)
CELL = 512


# ---------------------------------------------------------------- sources
def fetch(url, name):
    p = os.path.join(CACHE, name)
    if not os.path.exists(p):
        print('fetch', url)
        req = urllib.request.Request(url, headers={'User-Agent': 'bikefree-tree-assets/1.0'})
        with urllib.request.urlopen(req) as r, open(p, 'wb') as f: f.write(r.read())
    return p


def acg(asset, maps, res='1K-PNG'):
    """An ambientCG asset's maps (dict name -> PIL image)."""
    z = fetch(f'https://ambientcg.com/get?file={asset}_{res}.zip', f'{asset}_{res}.zip')
    out = {}
    with zipfile.ZipFile(z) as zf:
        for m in maps:
            n = next((x for x in zf.namelist() if x.endswith(f'_{m}.png') or x.endswith(f'_{m}.jpg')), None)
            if n: out[m] = Image.open(io.BytesIO(zf.read(n))).copy()
    return out


def ph(asset, maps, res='1k'):
    """A Poly Haven asset's maps by its file-list names."""
    lst = json.load(open(fetch(f'https://api.polyhaven.com/files/{asset}', f'{asset}.json')))
    src = lst.get('textures', lst)
    out = {}
    for m in maps:
        f = src[m][res]; f = f.get('png') or f.get('jpg')
        out[m] = Image.open(fetch(f['url'], f"{asset}_{m}_{res}.{f['url'].split('.')[-1]}")).copy()
    return out


# ---------------------------------------------------------------- pieces: cut-out leaves and twigs (RGBA + normal)
def pieces(color, alpha, normal, min_area=1500, green=False):
    """Every connected piece of an atlas's alpha as (rgba, normal) crops, largest first."""
    a = np.asarray(alpha.convert('L')) > 96
    lab, n = ndimage.label(ndimage.binary_closing(a, iterations=2))
    out = []
    col = np.asarray(color.convert('RGB')); nor = np.asarray(normal.convert('RGB')); al = np.asarray(alpha.convert('L'))
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if sl is None: continue
        m = lab[sl] == i + 1
        if m.sum() < min_area: continue
        c = col[sl]
        if green:
            g = c[m].mean(0)
            if not (g[1] > g[0] * 1.02 and g[1] > g[2] * 1.05): continue   # (the green twigs only: not cones, bark or needles' brown)
        rgba = np.dstack([c, np.where(m, al[sl], 0)]).astype(np.uint8)
        out.append((Image.fromarray(rgba, 'RGBA'), Image.fromarray(nor[sl], 'RGB'), int(m.sum())))
    out.sort(key=lambda t: -t[2])
    return [(p, q) for p, q, _ in out]


def rotate_piece(rgba, nor, deg, scale):
    """A piece turned and scaled; its normals' xy turned with it (so the light still falls right)."""
    w, h = rgba.size; size = (max(1, int(w * scale)), max(1, int(h * scale)))
    rgba = rgba.resize(size, Image.LANCZOS).rotate(deg, resample=Image.BICUBIC, expand=True)
    n = nor.resize(size, Image.LANCZOS).rotate(deg, resample=Image.BICUBIC, expand=True, fillcolor=(128, 128, 255))
    v = np.asarray(n).astype(np.float32) / 127.5 - 1
    t = math.radians(deg); c, s = math.cos(t), math.sin(t)
    x, y = v[..., 0] * c - v[..., 1] * s, v[..., 0] * s + v[..., 1] * c   # (image y is down: PIL's ccw turn)
    v[..., 0], v[..., 1] = x, y
    return rgba, Image.fromarray(np.clip((v + 1) * 127.5, 0, 255).astype(np.uint8), 'RGB')


class Card:
    """A cell being composited: colour, normal and a thickness/AO channel."""
    def __init__(self, w=CELL, h=CELL):
        self.c = Image.new('RGBA', (w, h), (0, 0, 0, 0)); self.n = Image.new('RGB', (w, h), (128, 128, 255)); self.ao = Image.new('L', (w, h), 255)
        self.w, self.h = w, h

    def put(self, rgba, nor, x, y, shade=1., ao=255):
        """Paste a piece centred at (x, y), its colour × shade (the leaves behind darker: depth inside the spray)."""
        if shade != 1.:
            a = np.asarray(rgba).astype(np.float32); a[..., :3] *= shade; rgba = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
        px, py = int(x - rgba.width / 2), int(y - rgba.height / 2)
        m = rgba.split()[3]
        self.c.alpha_composite(rgba, (px, py)); self.n.paste(nor, (px, py), m); self.ao.paste(ao, (px, py, px + rgba.width, py + rgba.height), m)

    def twig(self, pts, w0, w1, col=(92, 74, 58)):
        d = ImageDraw.Draw(self.c); dn = ImageDraw.Draw(self.n)
        for i in range(len(pts) - 1):
            w = int(w0 + (w1 - w0) * i / max(1, len(pts) - 2))
            d.line([pts[i], pts[i + 1]], fill=col + (255,), width=max(1, w)); dn.line([pts[i], pts[i + 1]], fill=(128, 150, 230), width=max(1, w))


def spray(leaves, rng, n=11, size=(.22, .34), droop=.0, twig_col=(88, 72, 58), spread=1.):
    """A broadleaf spray: a twig up the cell with side shoots, leaves on short stalks along them (alternate), the back
    ones darker and the tips' smaller — what a crown's outer shoot looks like from a few metres."""
    card = Card(); W = CELL
    base = (W / 2, W - 6); top = (W / 2 + rng.uniform(-40, 40), W * .1)
    # the main twig, gently curved, and three or four side shoots
    main = [(base[0] + (top[0] - base[0]) * t + math.sin(t * 3.1) * 14, base[1] + (top[1] - base[1]) * t) for t in np.linspace(0, 1, 8)]
    shoots = [main]
    for k in range(rng.randint(3, 4)):
        t = .25 + k * .18 + rng.uniform(-.04, .04); i = int(t * 7); p = main[i]; side = -1 if k % 2 else 1
        ang = math.radians(rng.uniform(30, 60)) * side; L = W * rng.uniform(.25, .38) * spread
        shoots.append([(p[0] + math.sin(ang) * L * u, p[1] - math.cos(ang) * L * u + droop * L * u * u) for u in np.linspace(0, 1, 5)])
    placed = []
    for s in shoots:
        for j in range(1, len(s)):
            for k2 in range(2 if s is main else 1):
                placed.append((s[j], j / len(s), s is main))
    rng.shuffle(placed)
    placed = placed[:n]
    # back layer first (darker, a little smaller), then the front
    order = sorted(placed, key=lambda q: rng.random())
    nb = int(len(order) * .45)
    def leaf(item, back):
        (x, y), t, onMain = item
        rgba, nor = leaves[rng.randrange(len(leaves))]
        sc = rng.uniform(*size) * W / max(rgba.size) * (1 - .35 * t)
        deg = rng.uniform(-70, 70) + (180 if rng.random() < .15 else 0)
        r2, n2 = rotate_piece(rgba, nor, deg, sc * (.88 if back else 1.))
        card.put(r2, n2, x + rng.uniform(-18, 18), y + rng.uniform(-18, 18), shade=rng.uniform(.62, .74) if back else rng.uniform(.9, 1.05), ao=150 if back else 255)
    for it in order[:nb]: leaf(it, True)       # the back layer, in the spray's own shade
    for s in shoots: card.twig([(int(x), int(y)) for x, y in s], 7 if s is main else 4, 2, twig_col)
    for it in order[nb:]: leaf(it, False)      # the front, over the twig
    return card


def pine_pad(twigs, rng, n=7):
    """A white pine's tuft pad: its twigs fanned out wide from one foot, overlapping — the soft, flat, upturned brush at
    the end of every limb that makes a white pine's layered look (laid flat on its shoot, seen from the side and above)."""
    card = Card(); W = CELL
    for k in range(n):
        rgba, nor = twigs[rng.randrange(len(twigs))]
        w, h = rgba.size; base_deg = 0 if h >= w else 90
        deg = base_deg + (k / (n - 1) - .5) * 130 + rng.uniform(-8, 8)
        r2, n2 = rotate_piece(rgba, nor, deg, W * rng.uniform(.5, .62) / max(w, h))
        a = math.radians(deg)
        card.put(r2, n2, W / 2 - math.sin(a) * W * .16, W * .62 - math.cos(a) * W * .16, shade=.75 if k % 2 else 1., ao=180 if k % 2 else 255)
    return card


def conifer_card(twigs, rng, n=3, flat=True):
    """A conifer card: a few real branchlets fanned from the foot, overlapping (spruce/fir dense and flat, pine open)."""
    card = Card(); W = CELL
    for k in range(n):
        rgba, nor = twigs[rng.randrange(len(twigs))]
        # the branchlet pointing up the cell, fanned out a little either side
        w, h = rgba.size; base_deg = 0 if h >= w else 90
        sc = W * rng.uniform(.62, .9) / max(w, h)
        deg = base_deg + rng.uniform(-28, 28) * (k > 0)
        r2, n2 = rotate_piece(rgba, nor, deg, sc)
        card.put(r2, n2, W / 2 + rng.uniform(-60, 60) * (k > 0), W * .55 + rng.uniform(-50, 30), shade=.72 if k < n - 1 else 1., ao=170 if k < n - 1 else 255)
    return card


def green_needles(piece):
    """The scan's needles are part dry brown: every needle pixel given the live blue-green of a white pine, its own
    brightness kept (so the needles' light and shade stay), the twig's bark left alone where it's dark and red."""
    rgba, nor = piece
    a = np.asarray(rgba).astype(np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = .3 * r + .59 * g + .11 * b
    bark = (r > g * 1.15) & (lum < 70)
    tgt = np.array([76, 106, 56], np.float32)
    k = np.clip(lum / 95., .35, 1.6)[..., None]
    out = np.where(bark[..., None], a[..., :3], tgt * k)
    a[..., :3] = out
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'), nor


def crop(src, box):
    """A piece of a Poly Haven twig atlas cut by its box (x0, y0, x1, y1 at 1024 px)."""
    c, a, n = src['twig_diff'].convert('RGB'), src['twig_alpha'].convert('L'), src['twig_nor_gl'].convert('RGB')
    k = c.width / 1024; b = tuple(int(v * k) for v in box)
    rgba = c.crop(b); al = np.asarray(a.crop(b)) > 96
    lab, k2 = ndimage.label(ndimage.binary_closing(al, iterations=2))
    big = np.argmax(ndimage.sum(al, lab, range(1, k2 + 1))) + 1   # (only the twig: not the bark and cone scraps in its box)
    rgba.putalpha(Image.fromarray(np.where(lab == big, np.asarray(a.crop(b)), 0).astype(np.uint8)))
    return rgba, n.crop(b)


# ---------------------------------------------------------------- painted pieces (no CC0 source)
def leaf_from_outline(poly, W, H, base_col, rng, veins):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(img).polygon(poly, fill=base_col + (255,))
    return _shade_leaf(img, np.asarray(img)[..., 3] > 0, rng, veins)


def _shade_leaf(img, m, rng, veins):
    """A leaf painted from its outline: a colour gradient, a midrib and lateral veins, fine mottle; its normal from a
    height (a slight dome, the veins pressed in), so it lights like the scanned leaves."""
    a = np.asarray(img).astype(np.float32); H, W = m.shape
    yy, xx = np.mgrid[0:H, 0:W]
    grad = .86 + .22 * (1 - yy / H)   # lighter toward the tip
    mott = ndimage.gaussian_filter(np.random.default_rng(rng.randrange(1 << 30)).random((H, W)), 3) * .5 + .75
    for c in range(3): a[..., c] *= grad * mott
    h = ndimage.distance_transform_edt(m); h = np.sqrt(h / max(1, h.max()))
    vimg = Image.new('L', (W, H), 0); dv = ImageDraw.Draw(vimg)
    for line, w in veins: dv.line(line, fill=255, width=w)
    v = np.asarray(vimg.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255 * m
    for c in range(3): a[..., c] = a[..., c] * (1 - .25 * v) + 205 * .25 * v * (c == 1) + 190 * .25 * v * (c != 1)
    hgt = h * 1.0 - v * .35
    gy, gx = np.gradient(ndimage.gaussian_filter(hgt, 1.2))
    nz = np.ones_like(gx) * .15; nx, ny = -gx, gy
    l = np.sqrt(nx * nx + ny * ny + nz * nz); nrm = np.dstack([nx / l, ny / l, nz / l])
    nim = Image.fromarray(np.clip((nrm + 1) * 127.5, 0, 255).astype(np.uint8), 'RGB')
    a[..., 3] = np.where(m, 255, 0)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'), nim


def oak_leaf(rng):
    """A red oak leaf: a narrow blade along the midrib with 7–9 lobes off it — each an ellipse reaching out and forward
    to a bristle point — and deep, rounded sinuses between them."""
    W, H = 240, 340; cx = W / 2; top, base = 22, H - 52
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    d.ellipse([cx - W * .13, top, cx + W * .13, base], fill=255)                       # the blade's middle
    lobes = rng.choice([3, 4]); veins = [([(cx, H - 8), (cx, top)], 3)]
    for k in range(lobes):
        t = (k + .6) / (lobes + .4); y = base - (base - top) * t
        L = W * .44 * math.sin(math.pi * (.2 + .8 * t)) ** .8 * rng.uniform(.88, 1.04)
        for side in (-1, 1):
            ang = math.radians(rng.uniform(28, 42))                                    # forward toward the tip
            ex, ey = cx + side * math.cos(ang) * L, y - math.sin(ang) * L
            wl = max(10, L * .22)
            # the lobe: a polygon from the midrib out to its tip, rounded by a fat ellipse along it
            for u in np.linspace(0, 1, 9):
                px, py = cx + (ex - cx) * u, y + (ey - y) * u; r = wl * (1 - .55 * u)
                d.ellipse([px - r, py - r, px + r, py + r], fill=255)
            d.polygon([(ex - side * 4, ey + 6), (ex + side * 12, ey - 9), (ex, ey + 2)], fill=255)   # its bristle
            veins.append(([(cx, y + 6), (ex, ey)], 2))
    d.polygon([(cx - 10, top + 8), (cx, top - 16), (cx + 10, top + 8)], fill=255)    # the terminal lobe's bristle
    mask = np.asarray(m.filter(ImageFilter.GaussianBlur(1))) > 127
    yy, xx = np.nonzero(mask); poly = None
    rgba, nor = leaf_from_mask(mask, (70, 104, 42), rng, veins)
    ImageDraw.Draw(rgba).line([(cx, base), (cx, H - 2)], fill=(96, 84, 52, 255), width=4)
    return rgba, nor


def leaf_from_mask(mask, base_col, rng, veins):
    """leaf_from_outline for a ready mask."""
    H, W = mask.shape
    img = np.zeros((H, W, 4), np.float32); img[mask] = base_col + (255,)
    tmp = Image.fromarray(img.astype(np.uint8), 'RGBA')
    pts = None
    return _shade_leaf(tmp, mask, rng, veins)


def palm_frond(rng, W=2048, H=512):
    """A pinnate palm frond (a date or Canary palm's): a rachis from the left (its base) to the right, leaflets both
    sides angled toward the tip, longest a third of the way out, each folded (a V: lit on one half), the tips split."""
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); nim = Image.new('RGB', (W, H), (128, 128, 255))
    d = ImageDraw.Draw(img); dn = ImageDraw.Draw(nim)
    cy = H / 2; x0, x1 = 40, W - 20
    rach = lambda x: cy + math.sin((x - x0) / (x1 - x0) * math.pi) * -6
    n = 64
    for k in range(n):
        t = .06 + .92 * k / n; x = x0 + (x1 - x0) * t
        L = H * .47 * math.sin(math.pi * min(1, t * 1.15)) ** .7 * rng.uniform(.88, 1.06)
        for side in (-1, 1):
            ang = math.radians(rng.uniform(28, 40)); ex, ey = x + math.cos(ang) * L, rach(x) + side * math.sin(ang) * L
            w = max(3, 10 * (1 - t * .5))
            g = int(rng.uniform(.82, 1.05) * 255)
            col = (int(70 * g / 255), int(110 * g / 255), int(46 * g / 255), 255)
            # the leaflet: a long narrow wedge, its two halves lit differently through the normal (the fold)
            nx, ny = -math.sin(ang) * side, math.cos(ang) * side
            p0 = (x - nx * w * .2, rach(x) - ny * w * .2); pa = (x + nx * w, rach(x) + ny * w); pb = (x - nx * w, rach(x) - ny * w)
            d.polygon([pb, p0, pa, (ex, ey)], fill=col)
            dn.polygon([pa, (x, rach(x)), (ex, ey)], fill=(int(128 + 70 * nx), int(128 - 70 * ny), 220))
            dn.polygon([pb, (x, rach(x)), (ex, ey)], fill=(int(128 - 70 * nx), int(128 + 70 * ny), 220))
    d.line([(x0, rach(x0)), (x1, rach(x1))], fill=(150, 140, 90, 255), width=10)
    dn.line([(x0, rach(x0)), (x1, rach(x1))], fill=(128, 160, 230), width=10)
    a = np.asarray(img).astype(np.float32)
    mott = ndimage.gaussian_filter(np.random.default_rng(7).random((H, W)), 2) * .4 + .8
    for c in range(3): a[..., c] *= mott
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'), nim


def birch_bark(S=512, seed=3):
    """Paper birch: chalky white with horizontal dark lenticels, peeling curls and a few black scars."""
    r = np.random.default_rng(seed)
    base = 222 + ndimage.gaussian_filter(r.random((S, S)), (6, 1.5)) * 30 - 15
    img = np.dstack([base, base * .99, base * .95])
    h = np.zeros((S, S))
    for _ in range(260):
        x, y, L = r.integers(0, S), r.integers(0, S), r.integers(8, 46)
        for dx in range(L):
            xx = (x + dx) % S; img[y, xx] = (60, 55, 52); img[(y + 1) % S, xx] = (95, 90, 86); h[y, xx] = -1
    for _ in range(14):
        x, y, rr = r.integers(0, S), r.integers(0, S), r.integers(6, 22)
        yy, xx = np.ogrid[:S, :S]; m = ((xx - x) % S - rr) ** 2 / (rr * 2.2) ** 2 + ((yy - y) % S - rr) ** 2 / rr ** 2 < .25
        img[m] = (35, 32, 30); h[m] = -1.5
    img = ndimage.gaussian_filter(img, (.6, .6, 0))
    gy, gx = np.gradient(ndimage.gaussian_filter(h, 1))
    n = np.dstack([-gx * 2, gy * 2, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)), Image.fromarray(((n + 1) * 127.5).astype(np.uint8))


# ---------------------------------------------------------------- build
def main():
    rng = random.Random(2026)
    maple = acg('LeafSet010', ['Color', 'Opacity', 'NormalGL'])
    birch = acg('Leaf001', ['Color', 'Opacity', 'NormalGL']); birch3 = acg('Leaf003', ['Color', 'Opacity', 'NormalGL'])   # (pointed, serrated ovate: birch-like)
    fir = ph('fir_tree_01', ['twig_diff', 'twig_alpha', 'twig_nor_gl'])
    pine = ph('pine_tree_01', ['twig_diff', 'twig_alpha', 'twig_nor_gl'])
    maple_l = pieces(maple['Color'], maple['Opacity'], maple['NormalGL'], 4000)
    birch_l = pieces(birch['Color'], birch['Opacity'], birch['NormalGL'], 4000) 
    fir_t = pieces(fir['twig_diff'], fir['twig_alpha'], fir['twig_nor_gl'], 2500, green=True)
    # (the pine atlas's green pieces are mostly UV-stretched strips: its two whole twigs cut by their boxes)
    pine_t = [green_needles(crop(pine, b)) for b in [(30, 45, 230, 460), (660, 345, 965, 535)]]
    oak_l = [oak_leaf(rng) for _ in range(5)]
    print('pieces: maple', len(maple_l), 'birch', len(birch_l), 'fir', len(fir_t), 'pine', len(pine_t))
    # [tree-lab round 2] the modelled cards (tools/trees/blender_tree_assets.py, user: "model all in Blender") in place of
    # the painted oak, the scanned conifer twigs and the painted frond, when they've been rendered
    B = os.path.join(CACHE, 'blender')
    def blend(name, size=(CELL, CELL)):
        p = os.path.join(B, name + '_c.png')
        if not os.path.exists(p): return None
        cd = Card(*size); c = Image.open(p).convert('RGBA').resize(size, Image.LANCZOS)
        cd.c = c; cd.n = Image.open(os.path.join(B, name + '_n.png')).convert('RGB').resize(size, Image.LANCZOS)
        ao = Image.open(os.path.join(B, name + '_ao.png')).convert('L').resize(size, Image.LANCZOS)
        cd.ao = Image.eval(ao, lambda v: int(90 + v * 165 / 255))   # (AO 0–1 → .35–1: a spray's self-shadow, not black)
        return cd
    cells = [
        spray(maple_l, rng, 20, (.26, .38), spread=1.5), spray(maple_l, rng, 18, (.28, .4), droop=.25, spread=1.4),
        spray(birch_l, rng, 26, (.15, .21), droop=.6, twig_col=(70, 52, 44), spread=1.4), spray(birch_l, rng, 24, (.16, .22), droop=.9, twig_col=(70, 52, 44), spread=1.3),
        spray(oak_l, rng, 18, (.28, .38), spread=1.4), spray(oak_l, rng, 16, (.3, .4), droop=.2, spread=1.3),
        conifer_card(fir_t, rng, 3), conifer_card(fir_t, rng, 4),
        pine_pad(pine_t, rng, 7), pine_pad(pine_t, rng, 8),
        conifer_card(fir_t, rng, 5), pine_pad(pine_t, rng, 6),
    ]
    for i, name in {4: 'oak_0', 5: 'oak_1'}.items():
        cards = blend(name)
        if cards: cells[i] = cards
    # the conifers: several modelled sprays fanned and overlapped in each cell (one spray alone left sky between its
    # side twigs — the tree read thin from a few metres off)
    sp_pieces = [(b.c, b.n) for b in (blend(f'spruce_{k}') for k in range(3)) if b]
    pn_pieces = [(b.c, b.n) for b in (blend(f'pine_{k}') for k in range(3)) if b]
    if sp_pieces:
        for i, n in ((6, 4), (7, 5), (10, 6)): cells[i] = conifer_card(sp_pieces, rng, n)
    if pn_pieces:
        for i, n in ((8, 4), (9, 5), (11, 4)): cells[i] = pine_pad(pn_pieces, rng, n)
    print('modelled cards:', 'yes' if os.path.exists(os.path.join(B, 'oak_0_c.png')) else 'no (run blender_tree_assets.py)')
    C = Image.new('RGBA', (2048, 2048), (0, 0, 0, 0)); N = Image.new('RGBA', (2048, 2048), (128, 128, 255, 255))
    for i, cd in enumerate(cells):
        x, y = (i % 4) * CELL, (i // 4) * CELL
        C.paste(cd.c, (x, y)); n = cd.n.convert('RGBA'); n.putalpha(cd.ao); N.paste(n, (x, y))
    fr, frn = palm_frond(rng)
    pb = blend('palm', (2048, 512))
    if pb: fr, frn = pb.c, Image.merge('RGB', pb.n.split())
    C.paste(fr, (0, 3 * CELL)); frn = frn.convert('RGBA'); frn.putalpha(255); N.paste(frn, (0, 3 * CELL))
    # bleed colour into the transparent texels (no dark fringe when the mips average leaf and empty)
    a = np.asarray(C).astype(np.float32); m = a[..., 3] > 8
    idx = ndimage.distance_transform_edt(~m, return_distances=False, return_indices=True)
    for c in range(3): a[..., c] = a[..., c][idx[0], idx[1]]
    Image.fromarray(a.astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'foliage_color.png'), optimize=True)
    N.save(os.path.join(OUT, 'foliage_normal.png'), optimize=True)
    # barks (512, tiling)
    barks = {
        'maple': ph('trident_maple_bark', ['Diffuse', 'nor_gl']), 'oak': ph('jolcham_oak_bark_01', ['Diffuse', 'nor_gl']),
        'pine': ph('pine_bark', ['Diffuse', 'nor_gl']), 'palm': ph('palm_tree_bark', ['Diffuse', 'nor_gl']),
    }
    for k, m in barks.items():
        m['Diffuse'].convert('RGB').resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, f'bark_{k}.jpg'), quality=86)
        m['nor_gl'].convert('RGB').resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, f'bark_{k}_n.jpg'), quality=90)
    sp = acg('Bark014', ['Color', 'NormalGL'], '1K-JPG')
    sp['Color'].convert('RGB').resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, 'bark_spruce.jpg'), quality=86)
    sp['NormalGL'].convert('RGB').resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, 'bark_spruce_n.jpg'), quality=90)
    bc, bn = birch_bark(); bc.save(os.path.join(OUT, 'bark_birch.jpg'), quality=88); bn.save(os.path.join(OUT, 'bark_birch_n.jpg'), quality=90)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
