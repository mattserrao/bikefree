#!/usr/bin/env python3
"""Osnabrück's trim sheet (detail pass, 4 Dec 2026): one 2048 px atlas of 4 x 4 cells (512 px each: a 448 px seamless
tile plus a 32 px wrapped gutter, so the mips down to 64 px blocks never bleed into the neighbour), baked procedurally (no photos).

  textures/src/os-trim-albedo.png   sRGB. A *colour factor* around 1 (stored as value / 2): the kits' and surfaces' own colours
                                    are multiplied by it, so the palettes stay and the brick, the joint, the slate and the patina
                                    ride on top (js/world/toolbox/materials/trim-sheet.js). A = the weathering pattern (rain runs and soot: the shader scales it by the stain baked into each corner).
  textures/src/os-trim-nra.png      linear: R,G the tangent-space normal's x,y (up = the image's up), B roughness, A ambient
                                    occlusion. Read on Ultra only (the Balanced shader reads the albedo alone).

Cells (id = row * 4 + column, row 0 at the top):
   0 plain       1 brick         2 sandstone     3 plaster
   4 half-timber 5 clay pantile  6 slate         7 copper (verdigris)
   8 works wall  9 works base    10 setts        11 slab paving
  12 leaf litter 13 granite kerb 14 banner cloth 15 river wall
Each cell's metres (TILE_M) are in trim-sheet.js too: keep the two in step.
    python3 tools/make_osnabrueck_trims.py
"""
import os
import numpy as np
from PIL import Image

T = 448            # the tile's content, px
PAD = 32           # the wrapped gutter, px (a mip chain of 64 px blocks never reaches the next cell)
CELL = T + 2 * PAD  # 512
TILE_M = [1, 1.0, 1.6, 3.2, 1.0, .96, 1.0, 1.2, 6.0, 6.0, 1.6, 2.0, 2.0, 1.6, 1.0, 1.6]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures', 'src')
rng = np.random.default_rng(4126)
Y, X = np.mgrid[0:T, 0:T].astype(np.float64)


def fbm(scale, octaves=4, persist=.5, sx=None):
    """Seamless value noise in [0, 1] (periodic lattices)."""
    out = np.zeros((T, T)); amp = 1.; tot = 0.
    for o in range(octaves):
        cx = max(1, int(scale * 2 ** o)); cy = max(1, int((sx or scale) * 2 ** o))
        lat = rng.random((cy, cx))
        x = X / T * cx; y = Y / T * cy
        x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx = x - x0; fy = y - y0
        fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
        a = lat[y0 % cy, x0 % cx]; b = lat[y0 % cy, (x0 + 1) % cx]; c = lat[(y0 + 1) % cy, x0 % cx]; d = lat[(y0 + 1) % cy, (x0 + 1) % cx]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy); tot += amp; amp *= persist
    return out / tot


def blur(a, r):
    for _ in range(2):
        for ax in (0, 1):
            acc = np.zeros_like(a)
            for k in range(-r, r + 1): acc += np.roll(a, k, axis=ax)
            a = acc / (2 * r + 1)
    return a


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def tint(rgb, k):
    """Colour factor: base rgb tuple times a scalar field -> (T, T, 3)."""
    return np.stack([np.full((T, T), c) * k for c in rgb], -1)


class Tile:
    def __init__(self):
        self.col = np.ones((T, T, 3)); self.h = np.full((T, T), .5); self.r = np.full((T, T), .85); self.ao = np.ones((T, T))
        self.w = None   # the weathering pattern (albedo alpha): rain runs and soot, scaled by the corner's baked stain


def bricklayout(nx, ny, off=.5, joint=.012):
    """Running bond on a tile of nx x ny bricks: per-pixel brick id, the 0..1 position inside it, and the distance to its edge."""
    bw = T / nx; bh = T / ny
    row = np.floor(Y / bh).astype(int)
    xs = (X + (row % 2) * off * bw) % T
    col = np.floor(xs / bw).astype(int)
    fx = (xs - col * bw) / bw; fy = (Y - row * bh) / bh
    jx = joint * T / bw; jy = joint * T / bh
    edge = np.minimum(np.minimum(fx, 1 - fx) / jx, np.minimum(fy, 1 - fy) / jy)   # 0 at the joint's middle... in joint units
    return row, col, fx, fy, edge


def hashid(a, b, salt):
    return (np.sin(a * 12.9898 + b * 78.233 + salt * 37.719) * 43758.5453) % 1.0


# ------------------------------------------------------------------------------------------------------ the tiles
def brick():
    t = Tile(); nx, ny = 4, 12
    row, col, fx, fy, edge = bricklayout(nx, ny, .5, .0105 * 1.0)
    rid = hashid(row, col, 1)
    lum = .84 + .3 * rid + (hashid(row, col, 5) > .93) * -.22 + (hashid(row, col, 7) > .95) * .17   # clinker and light brick
    hue = hashid(row, col, 3) - .5
    grain = fbm(60, 3) - .5
    body = sstep(.0, .9, edge)
    t.col = np.stack([lum * (1 + .06 * hue) + grain * .12, lum * (1 - .02 * hue) + grain * .1, lum * (1 - .09 * hue) + grain * .08], -1)
    mortar = np.stack([1.1 + grain * .15, 1.18 + grain * .15, 1.3 + grain * .15], -1)
    inb = (body > .35)[..., None]
    t.col = np.where(inb, t.col, mortar)
    t.col *= (.9 + .2 * fbm(5, 3))[..., None]
    t.h = np.where(body > .35, .62 + .25 * sstep(.35, 1., body) + grain * .08, .1)
    t.r = np.where(body > .35, .82, .96); t.ao = np.where(body > .35, 1 - .35 * (1 - sstep(.35, 1., body)), .55)
    return t


def ashlar(heights, nblocks, base_lum=.9, spread=.2, joint_col=(.74, .72, .68), rough=1., soot=False):
    """Courses of dressed blocks: a muted grey-ochre, block to block tone, a pitted face, a faint rain run (no grime)."""
    t = Tile(); edges = np.cumsum([0] + list(heights)) / sum(heights) * T
    lum = np.ones((T, T)); hue = np.zeros((T, T)); jointm = np.zeros((T, T))
    for i, hh in enumerate(heights):
        y0, y1 = int(edges[i]), int(edges[i + 1])
        n = nblocks[i % len(nblocks)]
        cuts = (np.arange(n) + .3 * rng.random(n)) / n * T
        for j in range(n):
            x0 = int(cuts[j]); x1 = int(cuts[(j + 1) % n]) if j + 1 < n else int(cuts[0]) + T
            xs = np.arange(x0, x1) % T
            lum[y0:y1][:, xs] = base_lum + spread * rng.random(); hue[y0:y1][:, xs] = rng.random() - .5
            jointm[y0:y1, xs[:3]] = 1; jointm[y0:y1, xs[-2:]] = 1
        jointm[y0:y0 + 4, :] = 1
    jointm = blur(jointm, 1) > .3
    pit = fbm(int(90 * rough), 3); big = fbm(4, 3)
    streak = sstep(.6, .92, fbm(40, 3, sx=2)) * .3          # a faint rain run, not a stain
    patch = (big - .5) * .14                                # the soft large-scale tone of a quarry's beds
    c = lum * (.95 + .1 * pit) * (1 - streak * .3 + patch)
    t.col = np.stack([c * (1 + .025 * hue), c, c * (1 - .045 * hue)], -1)
    t.col[jointm] = np.array(joint_col) * (.95 + .1 * pit[jointm])[:, None]
    t.w = np.clip(streak * 2.2 + (sstep(.55, .85, big) * .5), 0, 1)
    t.h = np.where(jointm, .05, .55 + .3 * pit + .1 * big)
    t.r = np.where(jointm, .97, .9 - .1 * streak); t.ao = np.where(jointm, .55, 1.) * (.92 + .08 * pit)
    return t


def sandstone():
    return ashlar([.36, .44, .40, .40], [2, 3, 2, 3])


def plaster():
    """Lime render: a trowelled, softly mottled face; no cracks (the old town is kept up) — a 3.2 m tile so nothing repeats at the eye."""
    t = Tile()
    fine = fbm(150, 3); mid = fbm(18, 3); big = fbm(3, 3)
    trowel = fbm(9, 3, sx=5) - .5                          # broad sweeps of the float
    c = .95 + .1 * mid + .06 * (fine - .5) + .06 * trowel - .04 * sstep(.55, .85, big)
    t.col = np.stack([c * 1.0, c * 1.0, c * .985], -1)
    t.h = .5 + .25 * fine + .12 * mid
    t.r = np.full((T, T), .9); t.ao = np.ones((T, T))
    return t


def timber():
    """Aged oak (the Fachwerk's posts, rails and braces, and old doors): long grain, a few drying checks, silvering. A colour factor
    around 1: the beams of the building engine's framing and the kits' dark-brown wood are multiplied by it."""
    t = Tile()
    grain = fbm(10, 4, sx=90); ring = np.sin((X / T * 11 + fbm(4, 3) * 3) * 2 * np.pi) * .5 + .5
    check = (sstep(.8, .95, fbm(14, 3, sx=140)) * .7)
    silver = sstep(.4, .8, fbm(5, 3))
    c = .9 + .22 * (grain - .5) + .12 * (ring - .5) - .2 * check
    col = np.stack([c * (1 + .03 * silver), c, c * (1 - .05 * silver + .04 * silver * 2)], -1)
    t.col = col; t.h = .5 + .25 * ring + .2 * grain - .3 * check
    t.r = np.full((T, T), .78); t.ao = 1 - .5 * check
    return t


def pantile():
    t = Tile(); npan, ncour = 4, 4
    pw = T / npan; ch = T / ncour
    row = np.floor(Y / ch).astype(int); ys = (Y - row * ch) / ch   # 0 bottom edge (image down) .. wait: image y down -> top of the course at ys=0
    xs = ((X + (row % 2) * pw * .0) % T)
    col = np.floor(xs / pw).astype(int); fx = (xs - col * pw) / pw
    rid = hashid(row, col, 11)
    wave = np.sin(fx * 2 * np.pi - np.pi / 2) * .5 + .5          # pan, then roll
    slope = 1 - ys                                                # the course's exposed face rises toward its top
    hgt = .35 + .45 * wave + .25 * slope
    shade = .86 + .32 * np.cos((fx + .08) * 2 * np.pi) * -1 * .5 + .0 + .1 * rid
    low = sstep(.84, 1., ys)                                       # the lapped lower edge, in the next course's shadow
    lum = (shade + .5 * (rid - .5) * .6) * (1 - .42 * low) * (.9 + .2 * slope)
    moss = sstep(.6, .85, fbm(8, 4)) * .35
    c = tint((1.08, .95, .84), lum) * (1 - moss)[..., None]
    c[..., 1] *= 1 + moss * .25
    # a hairline of dark where two pans meet
    seam = (np.minimum(fx, 1 - fx) < .03).astype(float)
    c *= (1 - .3 * seam)[..., None]
    t.col = c; t.h = np.clip(hgt, 0, 1); t.r = np.full((T, T), .86); t.ao = 1 - .5 * low - .2 * seam
    return t


def slate():
    t = Tile(); nx, ny = 4, 5
    row, col, fx, fy, edge = bricklayout(nx, ny, .5, .004)
    rid = hashid(row, col, 21)
    lum = .78 + .42 * rid + (hashid(row, col, 4) > .94) * .25
    low = sstep(.78, 1., fy)           # overlap shadow at the foot of each slate (image down)
    grain = fbm(10, 4, sx=70) - .5
    c = lum * (1 - .35 * low) * (.93 + .18 * grain)
    t.col = np.stack([c * .97, c * 1.0, c * 1.05], -1)
    t.col[edge < .35] *= .45
    t.h = .55 + .4 * (1 - fy) * .4 + .3 * (edge > .35)
    t.r = np.full((T, T), .55); t.ao = 1 - .45 * low - .4 * (edge < .35)
    return t


def copper():
    t = Tile(); m = 1.2
    seamw = .028 / m * T; panel = T / 2     # 0.6 m panels
    sx = X % panel; seam = (np.minimum(sx, panel - sx) < seamw)
    # cross seams every 0.6 m, offset by half between neighbouring panels
    pidx = np.floor(X / panel).astype(int)
    cy = (Y + (pidx % 2) * panel / 2) % panel
    cross = (np.minimum(cy, panel - cy) < seamw * .7)
    streak = fbm(26, 4, sx=3)
    patina = fbm(5, 4); fine = fbm(80, 2)
    c = .94 + .2 * (streak - .5) + .14 * (patina - .5) + .05 * (fine - .5)
    # a bare-copper brown fleck on a few seams and the crossing joints; a lighter turquoise crust between
    brown = sstep(.72, .9, fbm(11, 3)) * .2
    col = np.stack([c * (1 + brown), c * (1 - brown * .3), c * (1 - brown * .7)], -1)
    col = col * (1 - .22 * sstep(.15, .6, blur(seam.astype(float), 3)))[..., None]
    col *= (1 - .25 * cross)[..., None]
    t.col = col; t.h = .5 + .35 * seam + .2 * cross + .08 * streak
    t.r = np.full((T, T), .62) - .12 * (streak > .6); t.ao = 1 - .4 * blur((seam | cross).astype(float), 3)
    return t


def works_wall():
    t = Tile(); m = 6.0; px = lambda v: v / m * T
    grain = fbm(70, 3) - .5; stain = fbm(12, 4, sx=3); big = fbm(3, 3)
    c = .96 + .1 * grain + .06 * (big - .5)
    col = np.stack([c, c, c * 1.02], -1)
    jointv = (np.minimum(X % px(2.0), px(2.0) - X % px(2.0)) < px(.012))
    jointh = (np.minimum(Y % px(3.0), px(3.0) - Y % px(3.0)) < px(.012))
    joint = jointv | jointh
    # a fine vertical rib pattern between the joints (trapezoidal sandwich cladding): every 0.2 m
    rib = (np.abs((X / px(.2)) % 1 - .5) < .12).astype(float)
    # rain streaks under the joints
    run = sstep(.5, .85, stain) * .22 * (1 - sstep(0, px(.9), (Y % px(3.0)) * 0 + (Y % px(3.0))) * 0)
    col = col * (1 - .12 * rib - run)[..., None]
    col[joint] = .5
    # bolt plates at the joint crossings
    bx = np.abs((X % px(2.0)) - 0) ; bx = np.minimum(X % px(2.0), px(2.0) - X % px(2.0)); by = np.minimum(Y % px(3.0), px(3.0) - Y % px(3.0))
    plate = (bx < px(.07)) & (by < px(.07)); col[plate] = .72
    # the downpipe, round, with brackets every 1.5 m
    dp = (np.abs(X - px(5.7)) < px(.055)); shade = 1 - .5 * np.abs((X - px(5.7)) / px(.055))
    col[dp] = (.3 * shade[dp] + .2)[:, None]
    brk = dp | ((np.abs(X - px(5.7)) < px(.09)) & (np.abs((Y % px(1.5)) - px(.75)) < px(.025)))
    col[brk & ~dp] = .28
    # a louvred vent
    vent = (X > px(2.6)) & (X < px(3.5)) & (Y > px(4.4)) & (Y < px(5.0))
    sl = (np.abs(((Y - px(4.4)) / px(.06)) % 1 - .5) < .3)
    col[vent] = np.where(sl[vent], .32, .15)[:, None]
    col[vent & False] = 1
    t.col = col; t.h = np.where(joint, .1, .5 + .2 * rib + .1 * grain); t.h[dp] = .95; t.h[vent] = .7
    t.r = np.where(dp | vent, .4, .88); t.ao = np.where(joint, .5, 1.) * np.where(vent & ~sl, .6, 1.)
    return t


def works_base():
    t = works_wall(); m = 6.0; px = lambda v: v / m * T
    # image y is up-down: the tile's bottom (world 0) is the image's bottom row; a roller door 3.4 x 3.2 m, a plinth, a bumper rail
    yb = T - Y                                      # metres-ish above the foot, in px
    door = (X > px(1.3)) & (X < px(4.7)) & (yb < px(3.2)) & (yb > px(.05))
    slat = (np.abs((yb / px(.085)) % 1 - .5) < .42).astype(float)
    dcol = np.stack([.62 + .1 * slat, .68 + .1 * slat, .64 + .08 * slat], -1)
    frame = (X > px(1.2)) & (X < px(4.8)) & (yb < px(3.35)) & ~door & (yb > px(.0))
    t.col[door] = dcol[door]; t.col[frame] = .45
    box = (X > px(1.2)) & (X < px(4.8)) & (yb > px(3.2)) & (yb < px(3.6)); t.col[box] = .55   # the shutter box over it
    plinth = yb < px(.35); t.col[plinth & ~door] *= .62
    bumper = (yb > px(.8)) & (yb < px(1.0)) & ((X < px(.9)) | (X > px(5.2)))
    t.col[bumper] = (.4, .4, .38)
    t.h[door] = .5 + .2 * slat[door]; t.r[door] = .5; t.ao[door] = (1 - .3 * (1 - slat))[door]
    return t


def setts():
    t = Tile(); nx, ny = 10, 9
    row, col, fx, fy, edge = bricklayout(nx, ny, .5, .014)
    rid = hashid(row, col, 31)
    tone = np.array([(1.0, .97, .92), (.9, .88, .86), (1.08, .96, .84), (.82, .82, .84), (1.02, .98, .9)])
    k = (rid * 5).astype(int) % 5
    base = tone[k] * (.8 + .4 * hashid(row, col, 32))[..., None]
    dome = sstep(.5, 5.0, edge)
    grain = fbm(70, 3) - .5
    c = base * (.78 + .34 * dome[..., None]) * (1 + .18 * grain[..., None])
    sand = np.stack([.74 + grain * .2, .7 + grain * .2, .62 + grain * .2], -1)
    t.col = np.where((edge > .5)[..., None], c, sand)
    t.h = np.where(edge > .5, .5 + .5 * dome, .05); t.r = np.where(edge > .5, .68, .98); t.ao = np.where(edge > .5, .6 + .4 * dome, .45)
    return t


def slabs():
    t = Tile(); n = 4
    row = np.floor(Y / (T / n)).astype(int); col = np.floor(X / (T / n)).astype(int)
    fx = (X % (T / n)) / (T / n); fy = (Y % (T / n)) / (T / n)
    e = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) * (T / n)
    joint = e < 2.2
    rid = hashid(row, col, 41); grain = fbm(100, 3) - .5; big = fbm(5, 3)
    c = (.86 + .26 * rid + .1 * grain) * (.94 + .12 * big)
    sandj = (.62, .6, .55)
    col3 = np.stack([c, c, c * .98], -1)
    # moss-green and dark in a few joints, a worn lighter centre
    t.col = np.where(joint[..., None], np.array(sandj) * (.9 + .2 * grain[..., None]), col3)
    t.h = np.where(joint, .1, .55 + .2 * grain); t.r = np.where(joint, .98, .85); t.ao = np.where(joint, .5, 1.)
    return t


def leaves():
    t = Tile()
    m = np.zeros((T, T)); col = np.ones((T, T, 3))
    pal = [(1.55, 1.0, .42), (1.35, .78, .32), (1.15, .6, .3), (1.6, 1.25, .45), (.9, .55, .3), (1.2, .85, .4)]
    for _ in range(900):
        cx, cy = rng.random(2) * T; a = rng.random() * 6.28; l = 6 + rng.random() * 9; w = l * (.4 + .2 * rng.random())
        dx = (X - cx + T / 2) % T - T / 2; dy = (Y - cy + T / 2) % T - T / 2
        u = dx * np.cos(a) + dy * np.sin(a); v = -dx * np.sin(a) + dy * np.cos(a)
        d = (u / l) ** 2 + (v / w) ** 2
        inside = d < 1
        if not inside.any(): continue
        p = pal[rng.integers(len(pal))]; sh = .78 + .35 * rng.random()
        for ch in range(3): col[..., ch][inside] = (p[ch] * sh)
        m[inside] = 1
    density = sstep(.42, .62, fbm(6, 4))   # piles: leaves only where the noise is high
    keep = (m > 0) & (density > hashid(X, Y, 3) * .9)
    out = np.ones((T, T, 3)); out[keep] = col[keep]
    t.col = out; t.h = np.where(keep, .6 + .2 * rng.random((T, T)), .4); t.r = np.where(keep, .8, .9); t.ao = np.where(keep, 1., .85)
    return t


def kerb():
    t = Tile(); m = 1.6
    grain = fbm(150, 2) - .5; spk = (rng.random((T, T)) > .93) * .2
    c = .94 + .14 * grain + spk - .07
    joint = (np.minimum(X % (T / 1.6), T / 1.6 - X % (T / 1.6)) < 3)
    # a worn arris along the top (image up) and a dark soiled gutter edge along the bottom
    soil = 1 - .3 * sstep(.55, 1., Y / T) * sstep(.3, .9, fbm(8, 3))
    col = np.stack([c * 1.0, c * 1.0, c * 1.02], -1) * soil[..., None]
    col[joint] = .55
    t.col = col; t.h = np.where(joint, .1, .55 + .2 * grain); t.r = np.where(joint, .97, .78); t.ao = np.where(joint, .5, 1.)
    return t


def banner():
    t = Tile()
    wv = (np.sin(X / T * 2 * np.pi * 90) * .5 + np.sin(Y / T * 2 * np.pi * 90) * .5)
    fold = np.sin(X / T * 2 * np.pi * 3 + fbm(3, 2) * 4) * .5
    c = 1 + .035 * wv + .07 * fold
    t.col = np.stack([c, c, c], -1); t.h = .5 + .08 * wv + .25 * fold
    t.r = np.full((T, T), .8); t.ao = 1 - .12 * (fold < -.35)
    return t


def riverwall():
    """Quay and river wall: big rough-faced blocks, greyer and darker than the dressed sandstone, uneven courses. (The wet line and the
    moss are the shader's, from the height above the water.)"""
    t = ashlar([.5, .62, .48], [2, 2, 3], base_lum=.84, spread=.3, joint_col=(.58, .57, .54), rough=1.6)
    t.col = t.col * np.stack([np.full((T, T), .97), np.full((T, T), 1.0), np.full((T, T), 1.02)], -1)
    return t


NSTR = [1, .6, .33, .2, .5, .8, .7, .6, .6, .6, 1, .8, .5, .8, .4, .45]   # normal strength per cell (sandstone cut to a third: [osn pass 2] the Ultra relief was a quilt; plaster, banner cloth stay quiet)
BUILDERS = [lambda: Tile(), brick, sandstone, plaster, timber, pantile, slate, copper, works_wall, works_base, setts, slabs, leaves, kerb, banner, riverwall]


def pack_cell(a, wrap=True):
    """(T, T, ...) -> (CELL, CELL, ...) with the wrapped gutter."""
    return np.pad(a, [(PAD, PAD), (PAD, PAD)] + [(0, 0)] * (a.ndim - 2), mode='wrap')


def srgb(v):
    v = np.clip(v, 0, 1); return np.where(v <= .0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - .055)


WMEAN = .4   # the weathering pattern's mean in every cell (trim-sheet.js TS_WM)
AOM = [1.] * 16


def main():
    os.makedirs(OUT, exist_ok=True)
    A = np.zeros((CELL * 4, CELL * 4, 4)); N = np.zeros((CELL * 4, CELL * 4, 4))
    for id_, build in enumerate(BUILDERS):
        t = build()
        col = np.clip(t.col, 0, 1.999)
        # [osn pass 2] every cell's colour factor has the mean 1 (per channel), so a surface that fades to 1 far off is exactly its
        # own mean (no banding, no cast: pass 1's cells averaged darker and warmer than 1, worst on the sandstone). The leaf litter
        # keeps its 1 ground (a drift on plain stone); the weathering pattern's mean is WMEAN and each ambient-occlusion's is recorded.
        if id_ not in (0, 12):
            col = np.clip(col / col.reshape(-1, 3).mean(0), 0, 1.999)
        h = t.h
        w = t.w if t.w is not None else sstep(.5, .85, fbm(14, 3, sx=2)) * .8 + sstep(.55, .85, fbm(4, 3)) * .4
        w = np.clip(w * WMEAN / max(w.mean(), 1e-3), 0, 1)
        AOM[id_] = float(np.clip(t.ao, 0, 1).mean())
        # tangent-space normal from the height (up = the image's up; strength per tile by its metres)
        k = 3.2 * (1.6 / TILE_M[id_]) ** .5 * NSTR[id_]
        gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 * T * k / T * 6
        gy = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 * T * k / T * 6
        nx, ny, nz = -gx, -gy, np.ones_like(h); l = np.sqrt(nx * nx + ny * ny + nz * nz)
        nxy = np.stack([nx / l * .5 + .5, ny / l * .5 + .5], -1)
        r0, c0 = divmod(id_, 4)
        sl = np.s_[r0 * CELL:(r0 + 1) * CELL, c0 * CELL:(c0 + 1) * CELL]
        rgb = srgb(col / 2)
        A[sl][..., :3] = 0  # (assigned below)
        cell = np.zeros((CELL, CELL, 4)); cell[..., :3] = pack_cell(rgb); cell[..., 3] = pack_cell(np.clip(w, 0, 1))
        A[sl] = cell
        ncell = np.zeros((CELL, CELL, 4)); ncell[..., :2] = pack_cell(nxy); ncell[..., 2] = pack_cell(t.r); ncell[..., 3] = pack_cell(np.clip(t.ao, 0, 1))
        N[sl] = ncell
    for name, arr in (('albedo', A), ('nra', N)):
        Image.fromarray((np.clip(arr, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(os.path.join(OUT, f'os-trim-{name}.png'))
    # a contact sheet for a look (not used by the app)
    prev = (np.clip(A[..., :3], 0, 1) * 255 + .5).astype(np.uint8)
    Image.fromarray(prev).resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, 'os-trim-preview.png'))
    # the means the shader fades to (generated: js/world/toolbox/materials/trim-sheet-means.js)
    js = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'js', 'world', 'toolbox', 'materials', 'trim-sheet-means.js')
    open(js, 'w').write('// GENERATED by tools/make_osnabrueck_trims.py (do not edit): the trim sheet\'s per-cell constants, so the shader fades to the cell\'s mean.\n'
                        f'export const TRIM_TILE_M = [{", ".join(str(v) for v in TILE_M)}];\n'
                        f'export const TRIM_AO_MEAN = [{", ".join(f"{v:.3f}" for v in AOM)}];   // mean ambient occlusion of each cell (the Ultra nra\'s alpha)\n'
                        f'export const TRIM_W_MEAN = {WMEAN};   // mean of the weathering pattern (the albedo\'s alpha) in every cell\n')
    print('os-trim-albedo.png, os-trim-nra.png', A.shape)


if __name__ == '__main__':
    main()
