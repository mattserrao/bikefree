#!/usr/bin/env python3
"""Long Valley's trim sheet (Project doc claude/long-valley-plan.md §4; user, 4 Dec 2026: "full PBR texture sets on the
Ultra tier only"; Balanced/High/Light cheap): sixteen seamless 256 px cells in one 1024 px atlas, baked procedurally here
(numpy — no downloaded images). Each cell is a 248 px periodic tile with a 4 px wrap-copied gutter, so a bilinear read at a
cell's edge never reaches its neighbour (js/world/toolbox/materials/lv-trim.js samples with fract() inside the cell).

  cell  name        tile (m)   what
   0    granite      2.0      fine-grained grey granite, hairline cracks
   1    lichen       2.0      the same, crusted with grey-green and orange lichen (walls, the fort, the coast)
   2    sandstone    4.0      Zhangjiajie quartz sandstone: strata bands (beds of different hardness), ledges, erosion runnels
   3    limewash     2.5      lime-washed plaster: trowel marks, hairline cracks
   4    slate        1.2      slate roof tiles in staggered courses
   5    sootbrick    1.5      the rail tunnel's lining: brick in stretcher bond under soot
   6    ashlar       2.0      granite ashlar courses (quays, lock chambers, the aqueduct): weathered, the joints dark
   7    timber       1.0      weathered planks on end (lock gates, doors, boat sheds)
   8    cobble       1.5      rounded cobbles in earth (the village climb)
   9    sett         1.2      granite setts in courses (the quay)
  10    gravel       1.5      gravel and sand (the Wall's shoulders)
  11    deck         2.0      timber deck planks laid along u, butt joints and nails (the suspension bridges)
  12    iron         1.0      painted iron: rivets, rust streaks
  13    windows      4.0      a lime-wash facade with shuttered windows: the panes are the dark parts (lit at night)
  14    boat         1.0      clinker strakes, caulked, rubbed
  15    cliff        6.0      big granite slabs and joints: the cliffs' and the stacks' large scale

Writes (textures/src/, not committed; tools/longvalley/build_lv_textures.mjs encodes them to KTX2):
  lv-trim-albedo.png   sRGB colour, A = height                    (Ultra)
  lv-trim-nra.png      linear: normal x, y · roughness · AO       (Ultra)
  lv-trimlite.png      linear, ONE read: R, G normal x, y · B detail luminance (the cell's own mean = 0.5, x2 in the shader,
                       the cavities in it) · A roughness            (Balanced, High)
  lv-trim.json         the cells' mean linear colour (the Ultra albedo as a ratio to it: the palette stays) and tile sizes
and the distance's two (user, 4 Dec: "distance/skyline"):
  lv-cloud.png         512 px, periodic over 2048 m of the cloud sea: R, G, B, A = four octaves of value noise (7, 19, 61 and 41
                       cells a tile) — the cloud sea's four procedural 3D noises (js/world/toolbox/landmarks/longvalley/high.js) as one read
  lv-ridge.png         2048 x 128, periodic round the horizon: R, G, B = three ranges' coverage (far, middle, near) below their
                       skyline — the horizon ring's ranges (js/world/toolbox/landmarks/longvalley/horizon.js), one read
    python3 tools/longvalley/make_trims.py
"""
import json, os, sys
import numpy as np
from PIL import Image

CELL, GUT = 256, 4
CORE = CELL - 2 * GUT
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'textures', 'src')
NAMES = ['granite', 'lichen', 'sandstone', 'limewash', 'slate', 'sootbrick', 'ashlar', 'timber', 'cobble', 'sett', 'gravel', 'deck', 'iron', 'windows', 'boat', 'cliff', 'glass', 'sand', 'turf', 'foam']
TILE_M = [2.0, 2.0, 6.0, 2.5, 1.2, 1.5, 2.0, 1.0, 1.5, 1.2, 1.5, 2.0, 1.0, 4.0, 1.0, 11.0, 1.0, 3.0, 2.0, 4.0]
ROWS = 5   # [pass 2] 4 columns x 5 rows: 1024 x 1280 (slot 16 is lit glazing's id, no cell)
N = CORE


def noise(rng, sx, sy=None, octaves=4, persist=.5):
    """Periodic fbm value noise in [0, 1]; sx, sy lattice cells across and down (anisotropic: runnels, grain)."""
    sy = sx if sy is None else sy
    out = np.zeros((N, N)); amp = 1.; tot = 0.
    y, x = np.mgrid[0:N, 0:N] / N
    for o in range(octaves):
        cx, cy = max(1, int(round(sx * 2 ** o))), max(1, int(round(sy * 2 ** o)))
        lat = rng.random((cy, cx))
        X, Y = x * cx, y * cy
        x0, y0 = np.floor(X).astype(int), np.floor(Y).astype(int); fx, fy = X - x0, Y - y0
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a, b = lat[y0 % cy, x0 % cx], lat[y0 % cy, (x0 + 1) % cx]
        c, d = lat[(y0 + 1) % cy, x0 % cx], lat[(y0 + 1) % cy, (x0 + 1) % cx]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy); tot += amp; amp *= persist
    return out / tot


def blur(a, r):
    for _ in range(2):
        for ax in (0, 1):
            acc = np.zeros_like(a)
            for k in range(-r, r + 1): acc += np.roll(a, k, axis=ax)
            a = acc / (2 * r + 1)
    return a


def vor(rng, cx, cy, jitter=.85):
    """Periodic Voronoi on a cx x cy jittered grid: (F1, F2, cell id in [0,1)) in cell units."""
    pts = np.stack(np.meshgrid(np.arange(cx), np.arange(cy)), -1).astype(float) + .5 + (rng.random((cy, cx, 2)) - .5) * jitter
    ids = rng.random((cy, cx))
    y, x = np.mgrid[0:N, 0:N]; X, Y = x / N * cx, y / N * cy
    f1 = np.full((N, N), 9.); f2 = np.full((N, N), 9.); idm = np.zeros((N, N))
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            gx = np.floor(X).astype(int) + dx; gy = np.floor(Y).astype(int) + dy
            p = pts[gy % cy, gx % cx]
            px = p[..., 0] + (gx - gx % cx); py = p[..., 1] + (gy - gy % cy)
            d = np.hypot(X - px, Y - py)
            upd = d < f1
            f2 = np.where(upd, f1, np.minimum(f2, d)); idm = np.where(upd, ids[gy % cy, gx % cx], idm); f1 = np.where(upd, d, f1)
    return f1, f2, idm


def bricks(rng, rows, cols, stagger=.5, mortar=.1, rowjit=0.):
    """Courses of blocks: (inside-block mask 0..1 smooth, block id, local u, local v) on a periodic rows x cols grid."""
    y, x = np.mgrid[0:N, 0:N] / N
    r = np.floor(y * rows).astype(int); v = y * rows - r
    off = (r % 2) * stagger + rng.random(rows)[r] * rowjit
    u = x * cols + off; c = np.floor(u).astype(int); fu = u - c
    bid = ((c % cols) * 7 + r * 13) % 101 / 101.
    bid = np.where(rowjit > 0, rng.random((rows, cols + 2))[r, c % cols], bid)
    mu = np.minimum(fu, 1 - fu) / (mortar * .5); mv = np.minimum(v, 1 - v) / (mortar * .5)
    inside = np.clip(np.minimum(mu, mv), 0, 1)
    return inside, bid, fu, v


def normal_from_height(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.stack([-dx, -dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)


def ao_from(h, r=5, k=2.5):
    return np.clip(1 - np.clip(blur(h, r) - h, 0, None) * k, 0, 1)


def mix3(c0, c1, t): t = np.asarray(t)[..., None]; return np.array(c0) * (1 - t) + np.array(c1) * t


# ------------------------------------------------------------------------------------------------ the cells
# (each returns albedo linear-ish RGB (N, N, 3), height 0..1, roughness, normal strength)

def granite(rng, lichen=False):
    grain = noise(rng, 90, octaves=2); blot = noise(rng, 7, octaves=4)
    spk = (rng.random((N, N)) > .93).astype(float) * .5 + (rng.random((N, N)) < .06) * -.3
    base = mix3([.27, .265, .255], [.41, .4, .385], blot)
    col = base * (.86 + .28 * grain + .06 * spk)[..., None]
    f1, f2, _ = vor(rng, 5, 5, .9)
    crack = np.clip(1 - (f2 - f1) * 30, 0, 1) * (noise(rng, 3, octaves=2) > .6)
    col *= (1 - .4 * crack)[..., None]
    h = .5 + .25 * grain + .2 * blot - .35 * crack
    rough = .86 + .1 * grain
    if lichen:
        # crusts: pale grey-green discs and orange patches, growing from a few seeds and a lot of rim texture
        l1 = noise(rng, 5, octaves=4); l2 = noise(rng, 11, octaves=3)
        crust = np.clip((l1 - .56) * 6, 0, 1) * (.6 + .4 * l2)
        orange = np.clip((l2 - .66) * 8, 0, 1) * (l1 > .38)
        rim = np.clip(1 - np.abs(l1 - .56) * 30, 0, 1)
        col = col * (1 - crust[..., None] * .8) + mix3([.3, .34, .22], [.5, .5, .34], l2) * (crust * .8)[..., None]
        col = col * (1 - orange[..., None] * .8) + np.array([.62, .36, .08]) * (orange * .8)[..., None]
        h += crust * .12 + rim * .06; rough = rough + crust * .1
    return col, np.clip(h, 0, 1), rough, 5.


def sandstone(rng):
    # [pass 2] the pillars' rock GRAIN, not their strata: pass 1's cell carried beds and runnels that repeated every tile and read as
    # plaid on a 500 m column (the strata are now the geometry's and the shader's, noise-driven). Fine quartz grain, honeycomb
    # weathering pits (tafoni), faint slanted cross-laminae, a few hairline cracks, mottling — nothing periodic that the eye can count.
    grain = noise(rng, 110, octaves=2); mid = noise(rng, 26, octaves=3); blot = noise(rng, 5, octaves=4)
    f1, f2, idm = vor(rng, 11, 11, .95)
    wall = np.clip((f2 - f1) * 4.0, 0, 1)                         # the pit walls: ridges between cavities
    pit = (1 - wall) * np.clip((noise(rng, 4, octaves=3) - .5) * 2.2, 0, 1) * .6   # cavities only in patches, shallow
    wy = (noise(rng, 5, 3, octaves=3) - .5) * 6
    y, x = np.mgrid[0:N, 0:N] / N
    lam = .5 + .5 * np.sin((y * 38 + x * 9 + wy) * 2 * np.pi / 1.0)   # slanted laminae (integer cycles: periodic enough over the tile)
    lam = np.sin((np.round(y * 19) * 0 + y * 19 + np.round(x * 4) * 0 + x * 4 + wy * .3) * 2 * np.pi) * .5 + .5
    f3, f4, _ = vor(rng, 3, 3, .95)
    crack = np.clip(1 - (f4 - f3) * 28, 0, 1) * np.clip((noise(rng, 3, octaves=2) - .7) * 6, 0, 1) * .5
    h = .55 + .18 * grain + .12 * mid - .38 * pit + .1 * wall * (1 - pit) + .05 * lam - .3 * crack
    tone = .9 + .2 * grain + .22 * (blot - .5) + .06 * (lam - .5)
    base = mix3([.56, .38, .25], [.7, .53, .38], blot * .7 + idm * .3)
    col = base * tone[..., None] * (1 - .4 * pit - .25 * crack)[..., None]
    return col, np.clip(h, 0, 1), .9 - .05 * grain, 6.


def limewash(rng):
    low = noise(rng, 4, octaves=4); mid = noise(rng, 18, 12, octaves=3); fine = noise(rng, 110, octaves=2)
    h = .5 + .25 * low + .3 * mid + .15 * fine
    col = np.array([.78, .76, .70]) * (.93 + .1 * low + .05 * fine)[..., None]
    f1, f2, _ = vor(rng, 4, 4, .95)
    crack = np.clip(1 - (f2 - f1) * 22, 0, 1) * (noise(rng, 2, octaves=2) > .58)
    col *= (1 - .3 * crack)[..., None]; h -= crack * .25
    return col, np.clip(h, 0, 1), .9 - .05 * fine, 2.5


def slate(rng):
    rows, cols = 10, 6
    inside, bid, fu, v = bricks(rng, rows, cols, .5, .09)
    slope = v    # each tile overlaps the one below: a ramp, shadow at its foot
    h = .35 + .5 * slope * inside - (1 - inside) * .2 + .06 * noise(rng, 60, octaves=2)
    col = mix3([.14, .16, .19], [.28, .31, .35], bid * .8 + noise(rng, 30, octaves=2) * .2) * (.85 + .2 * slope)[..., None]
    col *= (.55 + .45 * np.clip(v * 6, 0, 1))[..., None]
    return col, np.clip(h, 0, 1), .62 + .1 * bid, 6.


def sootbrick(rng):
    rows, cols = 22, 10
    inside, bid, fu, v = bricks(rng, rows, cols, .5, .12)
    soot = noise(rng, 5, 3, octaves=4); drip = noise(rng, 40, 2, octaves=2)
    br = mix3([.3, .13, .08], [.42, .22, .14], bid) * (.8 + .3 * noise(rng, 90, octaves=2))[..., None]
    br *= (1 - .75 * np.clip(soot * 1.1 + .15 * drip - .1, 0, 1))[..., None]
    col = br * inside[..., None] + np.array([.07, .065, .06]) * (1 - inside)[..., None]
    h = inside * (.7 + .15 * noise(rng, 70, octaves=2)) + (1 - inside) * .25
    return col, np.clip(h, 0, 1), .92, 4.


def ashlar(rng):
    rows, cols = 5, 3
    inside, bid, fu, v = bricks(rng, rows, cols, .0, .07, rowjit=1.)
    blot = noise(rng, 6, octaves=4); grain = noise(rng, 80, octaves=2)
    base = mix3([.27, .265, .25], [.4, .39, .37], bid * .6 + blot * .4)
    face = base * (.86 + .26 * grain)[..., None]
    chip = np.clip((noise(rng, 14, octaves=3) - .62) * 6, 0, 1) * (1 - inside * .6)
    h = (.55 + .18 * noise(rng, 20, octaves=3)) * inside + (1 - inside) * .12 + chip * -.1
    col = face * (inside * .9 + .1)[..., None] + np.array([.13, .125, .115]) * (1 - inside)[..., None]
    col *= (1 - .25 * np.clip((noise(rng, 4, 9, octaves=3) - .55) * 4, 0, 1))[..., None]   # rain streaks
    return col, np.clip(h, 0, 1), .86, 4.5


def timber(rng):
    pw = 6
    y, x = np.mgrid[0:N, 0:N] / N
    p = np.floor(x * pw).astype(int); fu = x * pw - p
    grain = noise(rng, 70, 3, octaves=3) * .7 + noise(rng, 160, 1, octaves=1) * .3
    plank = rng.random(pw)[p]
    gap = np.clip(np.minimum(fu, 1 - fu) / .05, 0, 1)
    knot = np.clip(1 - np.hypot((fu - .5) * 3, ((y * 2.3 + plank) % 1 - .5) * 2.2) * 2.6, 0, 1) * (plank > .55)
    base = mix3([.17, .12, .08], [.34, .27, .2], plank * .5 + grain * .5)
    col = base * (.8 + .3 * grain)[..., None] * (.5 + .5 * gap[..., None]) * (1 - .45 * knot[..., None])
    col *= (1 - .3 * np.clip((noise(rng, 6, 2, octaves=3) - .5) * 4, 0, 1))[..., None]   # grey weathering
    h = gap * (.6 + .15 * grain) + (1 - gap) * .15 - knot * .1
    return col, np.clip(h, 0, 1), .9, 4.


def cobble(rng):
    f1, f2, idm = vor(rng, 9, 9, .55)
    dome = np.clip(1 - (f1 / .56) ** 2.2, 0, 1)
    edge = np.clip((f2 - f1) * 7, 0, 1)
    h = dome ** .7 * (.55 + .45 * edge) * (.85 + .15 * noise(rng, 30, octaves=2)) + .02
    stone = mix3([.2, .19, .18], [.45, .4, .36], idm * .7 + noise(rng, 20, octaves=2) * .3) * (.85 + .25 * noise(rng, 100, octaves=2))[..., None]
    soil = mix3([.12, .1, .08], [.22, .19, .14], noise(rng, 40, octaves=3))
    m = np.clip((h - .12) * 6, 0, 1)
    col = stone * m[..., None] + soil * (1 - m)[..., None]
    moss = np.clip((noise(rng, 6, octaves=3) - .62) * 5, 0, 1) * (1 - m)
    col = col * (1 - moss[..., None] * .5) + np.array([.12, .17, .06]) * (moss * .5)[..., None]
    return col, np.clip(h, 0, 1), .82 - .12 * m, 6.


def sett(rng):
    rows, cols = 10, 6
    inside, bid, fu, v = bricks(rng, rows, cols, .37, .1, rowjit=1.)
    dome = (.7 + .3 * np.sin(np.clip(fu, 0, 1) * np.pi) * np.sin(np.clip(v, 0, 1) * np.pi))
    base = mix3([.25, .24, .23], [.45, .43, .41], bid) * (.88 + .22 * noise(rng, 80, octaves=2))[..., None]
    col = base * inside[..., None] + np.array([.12, .11, .1]) * (1 - inside)[..., None]
    h = inside * dome * .8 + (1 - inside) * .1
    return col, np.clip(h, 0, 1), .8 - .1 * inside, 5.


def gravel(rng):
    f1, f2, idm = vor(rng, 28, 28, .9)
    h = np.clip(1 - (f1 / .6) ** 2, 0, 1) * (.6 + .4 * rng.random((N, N)) * .3) + .2 * noise(rng, 60, octaves=2)
    stone = mix3([.28, .26, .23], [.62, .58, .52], idm)
    sand = mix3([.32, .28, .22], [.45, .4, .32], noise(rng, 30, octaves=3))
    m = np.clip((np.clip(1 - (f1 / .6) ** 2, 0, 1) - .1) * 6, 0, 1)
    col = stone * m[..., None] + sand * (1 - m)[..., None]
    return col, np.clip(h, 0, 1), .92 - .08 * m, 7.


def deck(rng):
    pw = 14
    y, x = np.mgrid[0:N, 0:N] / N
    p = np.floor(y * pw).astype(int); fv = y * pw - p
    grain = noise(rng, 4, 70, octaves=3) * .7 + noise(rng, 2, 180, octaves=1) * .3
    plank = rng.random(pw)[p]; shift = rng.random(pw)[p]
    u = (x + shift) % 1
    gap = np.clip(np.minimum(fv, 1 - fv) / .06, 0, 1)
    butt = np.clip(1 - np.abs(((u * 1.0) % 1) - .5) * 160, 0, 1) * 0
    # butt joints: one per plank, at its own spot
    jx = (rng.random(pw)[p] + .0) % 1
    bj = np.clip(1 - np.abs(((x - jx + 1) % 1) - 0) * 150, 0, 1) * (gap > .3)
    nail = np.clip(1 - np.hypot(((x * 4 * 1.0) % 1 - .12) * 28, (fv - .5) * 9), 0, 1) * 0
    nx = ((x * 4) % 1 - .1) * 20; nl = np.clip(1 - np.hypot(nx, (fv - .5) * 6), 0, 1) * (np.abs((fv - .5)) < .4)
    base = mix3([.2, .15, .1], [.38, .31, .24], plank * .4 + grain * .6) * (.8 + .3 * grain)[..., None]
    col = base * (.45 + .55 * gap[..., None]) * (1 - .5 * bj[..., None])
    col = col * (1 - .35 * nl[..., None]) + np.array([.1, .08, .06]) * (.35 * nl)[..., None]
    col *= (1 - .3 * np.clip((noise(rng, 3, 5, octaves=3) - .5) * 4, 0, 1))[..., None]
    h = gap * (.6 + .1 * grain) + (1 - gap) * .15 - bj * .2 + nl * .08
    return col, np.clip(h, 0, 1), .88, 4.


def iron(rng):
    y, x = np.mgrid[0:N, 0:N] / N
    r = noise(rng, 20, 3, octaves=3); streak = noise(rng, 40, 2, octaves=3)
    rust = np.clip((streak - .5) * 3, 0, 1) * (.3 + .7 * r)
    base = np.array([.07, .1, .1]) * (.85 + .3 * noise(rng, 90, octaves=2))[..., None]
    col = base * (1 - rust[..., None]) + mix3([.28, .12, .05], [.42, .2, .08], r) * rust[..., None]
    cx = ((x * 5) % 1 - .5) * 5; cy = ((y * 5) % 1 - .5) * 5
    rivet = np.clip(1 - np.hypot(cx, cy) * 1.3, 0, 1)
    seam = np.clip(1 - np.abs(((y * 5) % 1) - .0) * 55, 0, 1) * .5
    h = .5 + rivet * .35 - seam * .2 + .08 * noise(rng, 60, octaves=2) + rust * .05
    col = col * (1 + .25 * rivet[..., None]) * (1 - .35 * seam[..., None])
    return col, np.clip(h, 0, 1), .55 + .35 * rust, 5.


def windows(rng):
    y, x = np.mgrid[0:N, 0:N] / N
    # 2 x 2 windows in 4 m: each 0.9 m wide x 1.4 m high (tile fractions .225 x .35), shutters either side
    fx, fy = (x * 2) % 1, (y * 2) % 1
    wx = np.abs(fx - .5) / .1125; wy = np.abs(fy - .5) / .175
    win = (wx < 1) & (wy < 1)
    frame = (wx < 1.18) & (wy < 1.12) & ~win
    muntin = win & ((np.abs(fx - .5) < .012) | (np.abs(fy - .5) < .012) | (np.abs(fy - .5 + .17) < .01) | (np.abs(fy - .5 - .17) < .01))
    pane = win & ~muntin
    shut = ((wx > 1.2) & (wx < 2.35) & (wy < 1.12))
    wall = noise(rng, 5, octaves=4); fine = noise(rng, 100, octaves=2)
    col = np.array([.77, .75, .69]) * (.92 + .1 * wall + .05 * fine)[..., None]
    col = np.where(shut[..., None], mix3([.12, .2, .26], [.16, .25, .3], noise(rng, 3, 60, octaves=2)) * (.8 + .3 * fine)[..., None], col)
    col = np.where(frame[..., None], np.array([.62, .6, .56]), col)
    col = np.where((muntin)[..., None], np.array([.5, .48, .44]), col)
    col = np.where(pane[..., None], np.array([.012, .018, .024]) * (.7 + .6 * noise(rng, 6, octaves=2))[..., None], col)
    h = np.where(pane, .1, np.where(frame | muntin, .72, np.where(shut, .55, .5 + .2 * wall)))
    return col, np.clip(h, 0, 1), np.where(pane, .12, .9), 3.5, pane


def boat(rng):
    y, x = np.mgrid[0:N, 0:N] / N
    sn = 8
    r = np.floor(y * sn).astype(int); fv = y * sn - r
    lap = np.clip(fv * 5, 0, 1) * np.clip((1 - fv) * 20, 0, 1) * .0 + np.clip(fv / .18, 0, 1)
    grain = noise(rng, 3, 60, octaves=3)
    wear = np.clip((noise(rng, 5, 5, octaves=3) - .55) * 5, 0, 1)
    caulk = np.clip(1 - np.abs(fv - .05) * 70, 0, 1)
    h = .35 + .5 * fv ** 1.5 - caulk * .15 + .05 * grain
    col = np.array([.55, .55, .55]) * (.8 + .3 * grain)[..., None] * (.55 + .45 * lap[..., None])   # (greyscale: the kit's hull colours tint it)
    col = col * (1 - .35 * wear[..., None]) * (1 - .6 * caulk[..., None])
    return col, np.clip(h, 0, 1), .62 + .2 * wear, 4.


def course_blocks(rng, nrows=6, jit=.5, warp=0., spread=.55):
    """Irregular coursed blocks (periodic): per-row heights and per-row column breaks, joints wandering a little. Returns (inside 0..1
    with a rounded edge, block id 0..1, signed distance to the nearest joint in px)."""
    y, x = np.mgrid[0:N, 0:N].astype(float)
    if warp:   # (a domain warp: the courses tilt and bow, the joints are no longer ruled lines — jointed rock, not masonry)
        y = (y + (noise(rng, 2, 2, octaves=3) - .5) * N * warp * 2) % N
        x = (x + (noise(rng, 2, 2, octaves=3) - .5) * N * warp * 2) % N
    wob_y = (noise(rng, 3, 1, octaves=3) - .5) * N * .06 + (noise(rng, 9, 1, octaves=2) - .5) * N * .02
    yy = (y + wob_y) % N
    th = rng.random(nrows) + spread; th = th / th.sum() * N
    edges = np.concatenate([[0], np.cumsum(th)])
    row = np.zeros((N, N), int)
    for i in range(nrows): row = np.where((yy >= edges[i]) & (yy < edges[i + 1]), i, row)
    dy = np.minimum(yy - edges[row], edges[row + 1] - yy)
    bid = np.zeros((N, N)); dx = np.full((N, N), 1e9)
    for i in range(nrows):
        nc = int(rng.integers(2, 5)); w = rng.random(nc) + .6; w = w / w.sum() * N
        ce = np.concatenate([[0], np.cumsum(w)]) + rng.random() * N
        wob_x = (noise(rng, 1, 4, octaves=2) - .5) * N * .04
        xx = (x + wob_x) % N
        xx2 = (xx - ce[0]) % N
        ce0 = ce - ce[0]
        m = row == i
        for k in range(nc):
            sel = m & (xx2 >= ce0[k]) & (xx2 < ce0[k + 1])
            bid = np.where(sel, rng.random(), bid)
            dx = np.where(sel, np.minimum(xx2 - ce0[k], ce0[k + 1] - xx2), dx)
    d = np.minimum(dy, dx)
    return d, bid


def cliff(rng):
    # [pass 2] jointed granite, not crazy paving (pass 1's Voronoi cells): sheeting joints in irregular courses, vertical joints that
    # break each course differently, the blocks' edges rounded and weathered, tafoni pits, rain streaks and pale lichen crusts
    d, bid = course_blocks(rng, 4, warp=.09, spread=.2)
    grain = noise(rng, 60, octaves=3); big = noise(rng, 3, 3, octaves=4); mid = noise(rng, 12, octaves=4)
    edge = np.clip(d / 7., 0, 1)                      # 0 in the joint, 1 on the face (7 px ~ 16 cm of the 6 m tile)
    round_ = edge ** .55
    f1, f2, _ = vor(rng, 16, 16, .9)
    pit = (1 - np.clip((f2 - f1) * 3, 0, 1)) * np.clip((noise(rng, 5, octaves=3) - .6) * 2.5, 0, 1) * .6
    streak = np.clip((noise(rng, 16, 2, octaves=3) - .5) * 3, 0, 1)
    h = (.45 + .22 * round_ + .12 * mid + .06 * grain - .22 * pit) * (.35 + .65 * np.clip(edge * 2, 0, 1))
    base = mix3([.24, .235, .23], [.42, .41, .39], bid * .5 + big * .35 + mid * .15)
    col = base * (.86 + .25 * grain)[..., None] * (1 - .3 * streak[..., None]) * (.28 + .72 * np.clip(edge * 1.6, 0, 1))[..., None]
    lich = np.clip((noise(rng, 7, octaves=4) - .62) * 5, 0, 1) * (edge > .3)
    col = col * (1 - lich[..., None] * .5) + mix3([.38, .4, .3], [.5, .5, .38], mid) * (lich * .5)[..., None]
    col *= (1 - .3 * pit)[..., None]
    return col, np.clip(h, 0, 1), .9, 6.5


def sand(rng):
    # [pass 2] the gorge floor's sand (3 m): wind ripples that wander and fork, grit, a few shell flecks and pebbles
    y, x = np.mgrid[0:N, 0:N] / N
    w1 = (noise(rng, 4, 4, octaves=3) - .5) * 1.4
    rip = np.sin((y * 11 + x * 3 + w1) * 2 * np.pi) * .5 + .5
    rip2 = np.sin((y * 5 - x * 7 + w1 * 1.5) * 2 * np.pi) * .5 + .5
    grain = noise(rng, 120, octaves=2); mid = noise(rng, 18, octaves=3); blot = noise(rng, 4, octaves=3)
    fleck = (rng.random((N, N)) > .985).astype(float)
    peb = np.clip((noise(rng, 40, octaves=1) - .86) * 14, 0, 1) * .6
    h = .5 + .3 * rip * (.6 + .4 * blot) + .12 * rip2 + .08 * grain + .25 * peb
    col = mix3([.5, .42, .28], [.64, .55, .38], blot * .6 + mid * .4) * (.9 + .16 * grain + .12 * (rip - .5))[..., None]
    col = col * (1 - fleck[..., None] * .25) + np.array([.72, .68, .6]) * (fleck * .25)[..., None]
    col = col * (1 - peb[..., None] * .4) + np.array([.34, .31, .27]) * (peb * .4)[..., None]
    return col, np.clip(h, 0, 1), .96, 4.


def turf(rng):
    # [pass 2] short coastal grass (2 m): thousands of blade strokes leaning every way, tussocks, bare flecks, a few clover and daisy dots
    nstroke = 5200
    acc = np.zeros((N, N)); tone = np.zeros((N, N)); cnt = np.zeros((N, N)) + 1e-3
    px, py = rng.random(nstroke) * N, rng.random(nstroke) * N
    ang = (rng.random(nstroke) - .5) * 2.2 + np.pi / 2; ln = 5 + rng.random(nstroke) * 11
    tn = rng.random(nstroke)
    for t in np.linspace(0, 1, 10):
        xs = ((px + np.cos(ang) * ln * t).astype(int)) % N; ys = ((py + np.sin(ang) * ln * t).astype(int)) % N
        np.add.at(acc, (ys, xs), 1.0 - t * .5); np.add.at(tone, (ys, xs), tn); np.add.at(cnt, (ys, xs), 1)
    acc = blur(acc, 1); tone = blur(tone / cnt, 1)
    tuss = noise(rng, 8, octaves=4); patch = noise(rng, 3, octaves=3)
    bare = np.clip((noise(rng, 14, octaves=3) - .72) * 8, 0, 1)
    dots = (rng.random((N, N)) > .9993).astype(float); dots = blur(dots, 1) * 9
    h = .35 + .4 * np.clip(acc / (acc.max() + 1e-6) * 1.8, 0, 1) + .2 * tuss
    base = mix3([.1, .17, .05], [.26, .36, .1], tone * .6 + tuss * .4) * (.8 + .4 * np.clip(acc / (acc.mean() * 2 + 1e-6), 0, 1))[..., None]
    base = base * (1 - .28 * np.clip((patch - .5) * 5, 0, 1)[..., None])
    col = base * (1 - bare[..., None] * .5) + np.array([.3, .25, .15]) * (bare * .5)[..., None]
    col = col * (1 - np.clip(dots, 0, 1)[..., None]) + np.array([.8, .78, .7]) * np.clip(dots, 0, 1)[..., None] * .8
    return col, np.clip(h, 0, 1), .92, 4.5


def foam(rng):
    # [pass 2] surf foam (4 m, scrolled in the shader): a lacy network of bubble walls over a soft patchy body — 0..1 coverage in luminance
    f1, f2, _ = vor(rng, 15, 15, .95)
    g1, g2, _ = vor(rng, 34, 34, .95)
    lace = np.clip(1 - (f2 - f1) * 7, 0, 1) * .7 + np.clip(1 - (g2 - g1) * 9, 0, 1) * .45
    body = noise(rng, 6, octaves=4)
    cov = np.clip(.15 + .8 * body + .45 * lace - .35, 0, 1)
    col = np.repeat(cov[..., None], 3, -1) * np.array([.92, .96, 1.0]) + .02
    return col, np.clip(cov, 0, 1), np.full_like(cov, .35), 2.


def unused(rng):
    z = np.full((N, N), .5)
    return np.full((N, N, 3), .2), z, np.full((N, N), .9), 1.


CELLS = [lambda r: granite(r), lambda r: granite(r, True), sandstone, limewash, slate, sootbrick, ashlar, timber, cobble, sett, gravel, deck, iron, windows, boat, cliff, unused, sand, turf, foam]


def pad(a):
    """A periodic CORE x CORE array → CELL x CELL with a wrap-copied gutter."""
    return np.pad(a, [(GUT, GUT), (GUT, GUT)] + [(0, 0)] * (a.ndim - 2), mode='wrap')


def vnoise(rng, cx, cy, w, h):
    """One octave of periodic value noise on a cx x cy lattice, w x h px, smoothstep-interpolated, in [0, 1]."""
    lat = rng.random((cy, cx))
    y, x = np.mgrid[0:h, 0:w]; X, Y = x / w * cx, y / h * cy
    x0, y0 = np.floor(X).astype(int), np.floor(Y).astype(int); fx, fy = X - x0, Y - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = lat[y0 % cy, x0 % cx], lat[y0 % cy, (x0 + 1) % cx]
    c, d = lat[(y0 + 1) % cy, x0 % cx], lat[(y0 + 1) % cy, (x0 + 1) % cx]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def distance_maps():
    rng = np.random.default_rng(4412)
    cloud = np.stack([vnoise(rng, c, c, 512, 512) for c in (7, 19, 61, 41)], -1)
    Image.fromarray((cloud * 255 + .5).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'lv-cloud.png'), optimize=True)
    # ranges: a skyline per layer as a periodic 1-D height (0..1 of the strip), a few big peaks and fine jag; coverage is 1
    # below it with a soft edge a few px wide (the aerial haze softens the far range most)
    W, H = 2048, 128
    u = np.arange(W) / W
    def skyline(seed, peaks, base, amp, jag):
        r = np.random.default_rng(seed); h = np.full(W, base)
        for k in range(peaks):
            c, wd, a = r.random(), .012 + r.random() * .05, amp * (.35 + .65 * r.random())
            d = np.minimum(np.abs(u - c), 1 - np.abs(u - c)); h += a * np.exp(-(d / wd) ** 1.3)
        for f, a in ((17, jag), (43, jag * .6), (97, jag * .35)):
            ph = r.random() * 6.283; h += a * np.sin(u * 6.283 * f + ph) * (.5 + .5 * np.sin(u * 6.283 * 3 + ph * 2))
        return np.clip(h, 0, .95)
    layers = [skyline(11, 14, .26, .5, .035), skyline(23, 18, .17, .3, .03), skyline(37, 22, .09, .17, .02)]
    yy = np.arange(H)[:, None]
    out = np.zeros((H, W, 4))
    for k, (h, soft) in enumerate(zip(layers, (3.2, 2.0, 1.3))):
        top = (1 - h[None, :]) * H          # row of the skyline (0 = top of the strip)
        out[..., k] = np.clip((yy - top) / soft + .5, 0, 1)
    out[..., 3] = 1
    Image.fromarray((out * 255 + .5).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'lv-ridge.png'), optimize=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    distance_maps()
    H = CELL * ROWS
    alb = np.zeros((H, 1024, 4)); nra = np.zeros((H, 1024, 4)); lite = np.zeros((H, 1024, 4))
    means = []
    for k, f in enumerate(CELLS):
        rng = np.random.default_rng(1200 + k * 17)
        res = f(rng)
        col, h, rough, ns = res[:4]
        col = np.clip(col, 0, 1); rough = np.broadcast_to(rough, h.shape)
        n = normal_from_height(h, ns); ao = ao_from(h, 4, 2.2)
        lum = col @ np.array([.2126, .7152, .0722])
        mean_col = col.reshape(-1, 3).mean(0); mean_lum = max(lum.mean(), 1e-3)
        means.append([round(float(v), 4) for v in mean_col])
        mult = np.clip(lum / mean_lum * (.55 + .45 * ao), 0, 2) / 2        # the lite B: detail luminance, mean ≈ .5
        px, py = (k % 4) * CELL, (k // 4) * CELL
        a = np.concatenate([np.clip(col, 0, 1) ** (1 / 2.2), np.clip(h, 0, 1)[..., None]], -1)
        r = np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, np.clip(rough, 0, 1), ao], -1)
        l = np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, mult, np.clip(rough, 0, 1)], -1)
        alb[py:py + CELL, px:px + CELL] = pad(a); nra[py:py + CELL, px:px + CELL] = pad(r); lite[py:py + CELL, px:px + CELL] = pad(l)
        print(f'  cell {k:2d} {NAMES[k]:10s} mean {mean_col.round(3)}')
    for name, arr in (('lv-trim-albedo', alb), ('lv-trim-nra', nra), ('lv-trimlite', lite)):
        Image.fromarray((np.clip(arr, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(os.path.join(OUT, f'{name}.png'), optimize=True)
    json.dump({'cells': NAMES, 'tileM': TILE_M, 'cell': CELL, 'gutter': GUT, 'rows': ROWS, 'mean': means}, open(os.path.join(OUT, 'lv-trim.json'), 'w'))
    print('wrote', os.path.abspath(OUT))


if __name__ == '__main__':
    main()
