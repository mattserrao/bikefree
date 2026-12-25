#!/usr/bin/env python3
"""[kigali treatment, 25 Dec 2026] What stands in Kigali's streets in the blue hour, a street kit (js/world/toolbox/city/tokyo-street.js; helpers: tools/athens/kit.py, tools/pittsburgh_kit.py). All look out along −z.
  kg_dome the Convention Centre, 150 m across and 88 high (its rings of light: scene "ringLights") · kg_lamp a tall street lamp, kg_lamp2 with two arms, kg_lampk a short one for Kimihurura, kg_banner the race's banner for lamps · kg_flag Rwanda's flag, kg_mast a race flag ·
  kg_motos two moto-taxis waiting, their riders talking, kg_moto one parked; kg_boda0–2 a moto-taxi under way (scene "rideAlong") · kg_matatu a minibus, kg_stasi a bus stop ·
  kg_soko0–3 market stalls: bananas, tomatoes, bolts of cloth, shoes; kg_ikawa coffee, kg_amata a milk bar, kg_brochette a grill, kg_salon a painted barber's hut, kg_tailleur a tailor at his machine, kg_bulbs 12 m of bulbs on poles ·
  kg_table0–1 café tables, kg_bench, kg_bin, kg_bed a flower bed, kg_hedge 4 m, kg_cones, kg_strip 6 m of the planted strip on KN 5 ·
  kg_wall0 brick with bougainvillea, kg_wall1 white with a hedge over it, kg_wall2 stone, kg_wall3 brick lattice, 4 m each; kg_gate, kg_roche 4 m of Kimihurura's dark stone wall, kg_steps ·
  finds: kg_velo children and their wooden bike, kg_ngoma drummers, kg_cranes crowned cranes, kg_golf two at the green, kg_buggy, kg_cow a long-horned cow · kg_papyrus, kg_jetty, kg_boat      python3 tools/kigali/kit.py      → models/kigali/street.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import athens.kit as A
from athens.kit import blooms, face, fire, leaves, parasol, pot, table, tint, wheel, write
from pittsburgh_kit import M, two, rgb
P = lambda *a: os.path.join(ROOT, *a)
TAKE = ('sedan', 'hatch', 'suv')
A.EXTRA.clear(); A.REACH.clear(); A.FOOT.clear(); A.GLOW.clear(); EXTRA, REACH, FOOT, GLOW, thing = A.EXTRA, A.REACH, A.FOOT, A.GLOW, A.thing
STEEL, DARK, WHITE, WARM, WOOD, BRICK, RED, YEL, GREEN, BLUE, STONE = '#9aa2a6', '#2a2e33', '#f3f0e8', '#ffe2ae', '#8a6242', '#a8593c', '#c8322c', '#fad201', '#20603d', '#00a1de', '#4b4744'
SKINS = ['#4a2f20', '#5d3b28', '#6f4a33', '#3e271b']


def person(m, x, z, yaw, top_, low, far, skirt=0, sit=0, y=0, skin=0, hat=None, arms='down', k=1.0, vest=None):
    n = len(m.V); s = 8 if not far else 5; h = .46 if sit else .84; S_ = SKINS[skin % 4]
    if skirt: m.lathe(0, 0 if not sit else .1, 0, [(.25, 0), (.21, .4), (.15, h)], s, low); [m.box(q * .09, 0, -.05, .09, .07, .22, S_) for q in (-1, 1)]
    else: [m.rod((q * .09, .04 if not sit else .44, -.42 if sit else 0), (q * .085, h, 0), .055, .085, 5, low) for q in (-1, 1)]; sit and [m.rod((q * .09, .04, -.42), (q * .09, .45, -.42), .05, .06, 5, low) for q in (-1, 1)]; [m.box(q * .09, 0, (-.47 if sit else -.05), .1, .08, .26, '#2a2420') for q in (-1, 1)]
    m.lathe(0, h - .04, 0, [(.14, 0), (.17, .22), (.19, .46), (.12, .58), (.05, .62)], s, top_); vest and m.lathe(0, h + .06, 0, [(.175, 0), (.2, .2), (.205, .36), (.14, .48)], s, vest)
    m.lathe(0, h + .56, 0, [(.05, 0), (.05, .08)], 5, S_); m.ball(0, h + .75, 0, .115, S_, s, sy=1.15); m.lathe(0, h + .76, .012, [(.12, 0), (.11, .08), (.05, .14), (.001, .145)], s, '#171210')
    if hat: m.lathe(0, h + .80, 0, [(.13, 0), (.135, .06), (.09, .13), (.001, .15)], s, hat)
    for q in (-1, 1):
        a = (q * .19, h + .50, 0)
        if arms == 'up': b, c = (q * .30, h + .76, -.05), (q * .26, h + 1.05, -.06)
        elif arms == 'fwd': b, c = (q * .22, h + .26, -.14), (q * .14, h + .24, -.42)
        else: b, c = (q * .25, h + .22, .02), (q * .23, h - .02, -.08)
        m.rod(a, b, .05, .042, 5, top_); m.rod(b, c, .04, .032, 5, S_)
    a = math.radians(yaw); c, d = math.cos(a), math.sin(a)
    for i in range(n, len(m.V)): u, v, w = m.V[i] * k; m.V[i] = np.array([u * c + w * d + x, v + y, w * c - u * d + z]); u, v, w = m.N[i]; m.N[i] = np.array([u * c + w * d, v, w * c - u * d])


# ---------------------------------------------------------------------------------------------------------------- the dome
HD, RD = 78., 60.      # the shell's height over its drum, and its half width
prof = lambda t: RD * (1 - t ** 2.25) ** .5      # half width at height t (0–1)
@thing('kg_dome', 9000, 0)
def dome(far):
    m = M(1); s = 72 if not far else 36; n = 26 if not far else 13
    # a round hall of glass on a red terrace, a deep white rim, the shell of ribs above it
    m.lathe(0, -4, 0, [(92, 0), (92, 4.0), (90, 4.1), (66, 4.2)], s, '#a06a55'); m.lathe(0, 0, 0, [(75, 0), (75, 1.2), (74, 1.25)], s, '#e2d9c6')
    m.lathe(0, 1.2, 0, [(66, 0), (66, 9.2)], s, '#ffd9a0', .62, .5); m.lathe(0, 10.2, 0, [(66, 0), (73, .5), (73.4, 2.1), (62, 2.6), (60, 2.6)], s, '#f1ece0', .10)
    for i in range(s): a = i / s * 6.2832; c, d = math.cos(a), math.sin(a); m.box(c * 66.6, 1.2, d * 66.6, .8, 9.2, .8, '#e9e2d2', yaw=-a)
    L = [(prof(j / n) + 1e-3, HD * j / n, tint('#243a66', .9 + .5 * (j % 2))) for j in range(n + 1)]; m.lathe(0, 12.6, 0, L, s, '#243a66', .10, .7)
    # the ribs run up it in two spirals that cross
    k = 32 if not far else 16
    for q in (-1, 1):
        for i in range(k):
            p = [(lambda t, a: (math.cos(a) * (prof(t) + .7), 12.6 + HD * t, math.sin(a) * (prof(t) + .7)))(j / n, i / k * 6.2832 + q * .95 * j / n) for j in range(n)]
            for a, b in zip(p, p[1:]): m.rod(a, b, .42, .42, 3, '#c9d2dc')
    m.lathe(0, 12.6 + HD - .6, 0, [(9, 0), (9.4, 1.0), (6, 1.8), (.1, 2.2)], 24, '#e8ecf0', .4); m.lathe(0, 12.6 + HD + 1, 0, [(.4, 0), (.12, 12)], 6, '#dfe5ea')
    # the low wings either side of it, and the hotel's long white block behind
    for q in (-1, 1): m.box(q * 92, 0, 26, 44, 13, 34, '#ece5d6'); [(m.quad((q * 92 - 21, 1 + j * 4.1, zz), (q * 92 + 21, 1 + j * 4.1, zz), (q * 92 + 21, 3.8 + j * 4.1, zz), (q * 92 - 21, 3.8 + j * 4.1, zz), '#e8b878', .42, .4, both=True), [m.box(q * 92 - 21 + 3.5 * i, 1 + j * 4.1, zz, .5, 2.8, .3, '#ece5d6') for i in range(13)]) for j in range(3) for zz in (8.9, 43.1)]; [(m.quad((xx, 1 + j * 4.1, 10.5), (xx, 1 + j * 4.1, 41.5), (xx, 3.8 + j * 4.1, 41.5), (xx, 3.8 + j * 4.1, 10.5), '#e8b878', .42, .4, both=True), [m.box(xx, 1 + j * 4.1, 10.5 + 3.4 * i, .3, 2.8, .5, '#ece5d6') for i in range(10)]) for j in range(3) for xx in (q * 92 - 22.1, q * 92 + 22.1)]
    return m
@thing('kg_porte', 1200, 0, [30, WARM, 1.0, 6])
def porte(far):      # the terrace's edge towards the road: a wide stair between two walls of flowers
    m = M(2); [m.box(0, -.4 + i * .34, -5 + i * 1.2, 26, .5, 1.3, '#d8c8b4') for i in range(9)]
    for q in (-1, 1): m.box(q * 14.5, -.6, 0, 3, 4.4, 12, '#a8705c'); [leaves(m, q * 14.5, 3.6, z, 1.5, '#3f7a34', far, 5) for z in (-4.5, -1.5, 1.5, 4.5)]; blooms(m, q * 14.5, 4.6, -3, 1.3, ['#f2c230', '#e8506a'], 30, far); blooms(m, q * 14.5, 4.6, 2, 1.3, ['#f3efe6', '#e8506a'], 30, far); m.box(q * 12.9, 1.2, 0, .1, .18, 11.4, WARM, glow=.9)
    return m


# ---------------------------------------------------------------------------------------------------------------- light
def arm(m, y, z, far): m.rod((0, y - .5, 0), (0, y, z * .35), .05, .045, 5, STEEL); m.rod((0, y, z * .35), (0, y + .12, z), .045, .04, 5, STEEL); m.box(0, y + .06, z * 1.12, .34, .09, .9, DARK); m.box(0, y + .02, z * 1.12, .28, .05, .78, '#fff0d2', glow=1)
@thing('kg_lamp', 340, .5, [22, '#ffe4be', .9, 8.2])
def lamp(far): m = M(3); m.lathe(0, 0, 0, [(.2, 0), (.2, .5), (.13, .6), (.075, 7.9)], 7 if not far else 4, STEEL); arm(m, 8.2, -1.7, far); return m
@thing('kg_lamp2', 340, .5, [24, '#ffe4be', 1.0, 8.2])
def lamp2(far): m = M(4); m.lathe(0, 0, 0, [(.22, 0), (.22, .5), (.14, .6), (.08, 7.9)], 7 if not far else 4, STEEL); arm(m, 8.2, -1.9, far); arm(m, 8.2, 1.9, far); return m
@thing('kg_lampk', 260, .5, [14, '#ffc98a', .85, 4.0])
def lampk(far): m = M(5); m.lathe(0, 0, 0, [(.14, 0), (.12, .5), (.055, .6), (.05, 3.8)], 7 if not far else 4, DARK); m.rod((0, 3.8, 0), (0, 4.15, -.5), .035, .03, 4, DARK); m.lathe(0, 3.82, -.55, [(.08, .3), (.24, .1), (.2, 0), (.01, .01)], 8 if not far else 5, '#ffdc9a', 1); m.lathe(0, 4.02, -.55, [(.27, 0), (.1, .16), (.001, .2)], 8 if not far else 5, DARK); return m
@thing('kg_banner', 260, 0)
def banner(far):
    m = M(6)
    for y in (3.0, 5.4): m.rod((0, y, 0), (.95, y, 0), .022, .022, 4, STEEL)
    for i, (c, y0, y1) in enumerate((('#00a1de', 4.0, 5.35), ('#fad201', 3.55, 4.0), ('#20603d', 3.05, 3.55))): m.quad((.1, y0, 0), (.92, y0, 0), (.92, y1, 0), (.1, y1, 0), c, .16, both=True)
    [m.lathe(.52, 4.72, z, [(.22, 0), (.001, .001)], 12, YEL, .35, axis=(0, 0, q)) for z, q in ((-.012, -1), (.012, 1))]; return m
def cloth(m, x, y, z, w, h, bands, far, wave=.14):
    n = 7 if not far else 3
    for i in range(n):
        u, v = i / n, (i + 1) / n; g = lambda t: z + wave * math.sin(t * 6.5) * t; y1 = y
        for c, a, b in bands: m.quad((x + w * u, y1 - h * b, g(u)), (x + w * v, y1 - h * b, g(v)), (x + w * v, y1 - h * a, g(v)), (x + w * u, y1 - h * a, g(u)), tint(c, 1 + .16 * math.cos(u * 6.5)), .10, both=True)
RWA = [(BLUE, 0, .5), (YEL, .5, .75), (GREEN, .75, 1)]
@thing('kg_flag', 420, .4)
def flag_(far): m = M(7); m.lathe(0, 0, 0, [(.24, 0), (.2, .3), (.06, .4), (.035, 9.6)], 6, WHITE); m.ball(0, 9.65, 0, .09, YEL, 6); cloth(m, .05, 9.4, 0, 2.7, 1.8, RWA, far); m.lathe(2.1, 8.98, .0, [(.17, 0), (.001, .001)], 10, YEL, .3, axis=(0, 0, -1)); return m
for i_, c_ in enumerate((BLUE, YEL, GREEN)):
    def mast(far, c=c_, i=i_): m = M(8 + i); m.rod((0, 0, 0), (0, 5.4, 0), .035, .02, 5, WHITE); cloth(m, .02, 5.3, 0, .85, 3.1, [(c, 0, .78), (WHITE, .78, .84), (c, .84, 1)], far, .1); return m
    thing(f'kg_mast{i_}', 260, .3)(mast)


# ---------------------------------------------------------------------------------------------------------------- moto-taxis and buses
def moto(m, x, z, yaw, col, far, rider=0, lean=0):
    n = len(m.V); s = 12 if not far else 7
    for w in (-.62, .64): m.ring(0, .3, w, .27, .06, s, '#17181a', axis=(1, 0, 0), sides=5 if not far else 3); m.lathe(-.03, .3, w, [(.1, 0), (.1, .06)], 6, STEEL, axis=(1, 0, 0))
    m.rod((0, .55, -.42), (0, .52, .55), .1, .08, 6, '#33373b'); m.box(0, .28, 0, .26, .3, .42, '#6f757a', gloss=.5); m.lathe(0, .66, -.42, [(.1, 0), (.17, .14), (.17, .36), (.1, .52)], 8, col, gloss=.7, axis=(0, .1, 1)); m.box(0, .72, .38, .27, .1, .82, '#1c1c1e'); [m.rod((q * .07, .3, -.62), (q * .08, .92, -.42), .025, .025, 4, STEEL) for q in (-1, 1)]
    m.rod((-.34, .98, -.36), (.34, .98, -.36), .02, .02, 4, DARK); m.lathe(0, .84, -.52, [(.12, 0), (.1, .1)], 8, '#fff6da', 1, axis=(0, 0, -1)); m.box(0, .62, .84, .16, .1, .04, '#ff3a2a', glow=.9); m.rod((.16, .24, .1), (.17, .34, .8), .045, .05, 5, STEEL); m.box(0, .56, -.62, .16, .05, .5, col)
    if rider:
        vest = '#d8342c'; helm = ('#d8342c', '#1f7a4a', '#2458a6')[rider % 3]
        def sit(z0, top_, low, hv, reach, sk):
            S_ = SKINS[sk]; m.lathe(0, .80, z0, [(.15, 0), (.19, .24), (.2, .44), (.12, .56)], 7 if not far else 5, top_, axis=(0, 1, -.14)); hv and m.lathe(0, .86, z0 - .01, [(.18, 0), (.21, .2), (.21, .36), (.15, .46)], 7 if not far else 5, hv, axis=(0, 1, -.14)); m.ball(0, 1.52, z0 - .1, .125, S_, 7 if not far else 5); m.ball(0, 1.57, z0 - .09, .165, helm, 8 if not far else 5, 0, .7, .95)
            for q in (-1, 1): m.rod((q * .1, .84, z0), (q * .2, .72, z0 - .42), .085, .07, 5, low); m.rod((q * .2, .72, z0 - .42), (q * .17, .34, z0 - .18), .06, .05, 5, low); m.box(q * .17, .27, z0 - .22, .1, .08, .25, '#2a2420'); m.rod((q * .19, 1.28, z0 - .06), (q * .28, 1.1, z0 - .26), .055, .045, 5, top_); m.rod((q * .28, 1.1, z0 - .26), (q * (.3 if reach else .16), 1.0, z0 - (.52 if reach else .38)), .042, .035, 5, S_)
        sit(.16, ('#3a4a5a', '#e6dcc8', '#4a5a3a')[rider % 3], '#2a3040', vest, 1, rider % 4)
        if rider > 1: sit(.62, ('#f2c230', '#e8506a', '#f3f0e8')[rider % 3], ('#5a3a6a', '#2458a6', '#3a3a40')[rider % 3], None, 0, (rider + 1) % 4)
    a = math.radians(yaw); c, d = math.cos(a), math.sin(a)
    for i in range(n, len(m.V)): u, v, w = m.V[i]; u += lean * v; m.V[i] = np.array([u * c + w * d + x, v, w * c - u * d + z]); u, v, w = m.N[i]; m.N[i] = np.array([u * c + w * d, v, w * c - u * d])
for i_, c_ in enumerate((RED, '#2458a6', '#20803d')): thing(f'kg_boda{i_}', 600, .5)(lambda far, i=i_, c=c_: (lambda m: (moto(m, 0, 0, 0, c, far, i + 1), m)[1])(M(12 + i)))
@thing('kg_moto', 200, .6)
def moto1(far): m = M(15); moto(m, 0, 0, 90, '#2458a6', far, 0, .10); return m
@thing('kg_motos', 220, .8, [6, '#ffe8c0', .4, 1.0])
def motos(far):
    m = M(16); moto(m, -1.2, .2, 62, RED, far, 0, .10); moto(m, .5, .3, 66, '#20803d', far, 0, .10); person(m, -.35, -.75, 200, '#3a4a5a', '#2a3040', far, vest='#d8342c', hat='#d8342c', skin=1); person(m, 1.6, -.5, 120, '#e6dcc8', '#33373f', far, vest='#d8342c', skin=2, arms='fwd'); return m
@thing('kg_matatu', 300, .9, [7, '#fff0d8', .5, 1.6])
def matatu(far):
    m = M(17); B = '#f2efe6'; m.box(0, .34, 0, 1.76, .86, 4.7, B, gloss=.4); m.box(0, 1.2, .1, 1.66, .62, 4.3, '#ffdf9e', glow=.4, gloss=.5); m.box(0, 1.82, .1, 1.70, .26, 4.36, B, gloss=.4); m.box(0, .78, 0, 1.79, .2, 4.73, BLUE); m.box(0, .62, 0, 1.79, .14, 4.73, YEL); [m.box(q * .84, 1.2, z, .03, .62, .12, B) for q in (-1, 1) for z in (-1.9, -.7, .5, 1.7)]
    face(m, -.74, .74, 1.2, 1.8, -2.06, '#22303a', 0, .8); [m.box(q * .62, .72, -2.36, .3, .16, .04, '#fff6e0', glow=.9) for q in (-1, 1)]; [m.box(q * .7, .74, 2.36, .16, .26, .04, '#ff3a2a', glow=.7) for q in (-1, 1)]; [wheel(m, q * .8, .33, z, .33, far) for q in (-1, 1) for z in (-1.5, 1.5)]; m.box(0, 2.08, .3, 1.4, .05, 2.6, STEEL); [m.box(x, 2.12, z, .6, .34, .7, c) for x, z, c in ((-.3, -.4, WOOD), (.35, .5, '#3f6a8a'), (-.2, 1.1, '#c8702f'))]; return m
@thing('kg_stasi', 240, .6, [10, WARM, .8, 2.3])
def stasi(far):
    m = M(18); [m.rod((x, 0, .7), (x, 2.5, .7), .05, .05, 5, STEEL) for x in (-2, 2)]; m.box(0, 2.5, .1, 4.8, .12, 1.8, GREEN); m.box(0, 2.44, .1, 4.4, .05, 1.2, WARM, glow=.8); m.quad((-2, .4, .78), (2, .4, .78), (2, 2.1, .78), (-2, 2.1, .78), '#9fb6bd', .14, .8, both=True); m.box(0, .42, .42, 3.4, .06, .42, WOOD); [m.box(x, 0, .42, .1, .42, .36, STEEL) for x in (-1.4, 1.4)]
    person(m, -.8, .4, 0, '#e8506a', '#3a3a5a', far, sit=1, skin=1, skirt=1); person(m, .9, -.1, 25, '#f2c230', '#2a3040', far, skin=2); return m


# ---------------------------------------------------------------------------------------------------------------- market and street trade
def roof(m, w, d, h, a, b, far):
    n = 8 if not far else 4; [m.rod((q * w / 2, 0, p * d / 2), (q * w / 2, h + (.35 if p > 0 else 0), p * d / 2), .035, .035, 4, WOOD) for q in (-1, 1) for p in (-1, 1)]
    for i in range(n): x0, x1 = -w / 2 - .2 + (w + .4) * i / n, -w / 2 - .2 + (w + .4) * (i + 1) / n; m.quad((x1, h, -d / 2 - .5), (x0, h, -d / 2 - .5), (x0, h + .42, d / 2 + .2), (x1, h + .42, d / 2 + .2), a if i % 2 else b, .10, both=True)
    m.ball(0, h - .12, 0, .10, '#ffe0a0', 6, 1); m.ball(-w * .32, h - .16, -.2, .08, '#ffe0a0', 5, 1); m.ball(w * .32, h - .16, -.2, .08, '#ffe0a0', 5, 1)
def heap(m, x, y, z, r, cols, n, far, size=.07):
    m.lathe(x, y, z, [(r, 0), (r * .8, r * .3), (.02, r * .6)], 8 if not far else 5, tint(cols[0], .7))
    for i in range(n if not far else n // 4): a, q = i * 2.39996, ((i + .5) / n) ** .5 * r; m.ball(x + q * math.cos(a), y + (r - q) * .62 + .02, z + q * math.sin(a), size * (1 if not far else 1.7), cols[i % len(cols)], 5 if not far else 4)
def hands(m, x, y, z, col, far):      # a hand of bananas
    for i in range(7 if not far else 3): a = -1.1 + 2.2 * i / 6; m.rod((x + math.sin(a) * .04, y + .13, z), (x + math.sin(a) * .2, y, z - .06 + .05 * abs(a)), .026, .03, 4, tint(col, .9 + .04 * i))
def stall(k, a, b):
    def f(far):
        m = M(20 + k); roof(m, 3.4, 2.2, 2.25, a, b, far); m.box(0, 0, -.2, 3.2, .62, 1.3, WOOD); R = m.R
        if k == 0:      # bananas, green and yellow, hung and heaped
            [hands(m, -1.4 + .4 * i, .66 + .16 * (i % 2), -.62 + .22 * j, ('#d8d04a', '#8fae3a', '#e8c83a')[(i + j) % 3], far) for i in range(8) for j in range(4 if not far else 2)]; m.rod((-1.6, 1.9, -.7), (1.6, 1.9, -.7), .03, .03, 4, WOOD); [(m.rod((x, 1.9, -.7), (x, 1.0, -.7), .04, .05, 4, '#7a8a3a'), [hands(m, x + q * .05, 1.05 + .2 * j, -.72, '#8fae3a', far) for j in range(4 if not far else 2) for q in (-1, 1)]) for x in (-1.1, 0, 1.1)]
        elif k == 1:      # tomatoes, avocados, passion fruit in heaps
            [heap(m, -1.2 + .8 * i, .62, -.5 + .62 * j, .33, (['#d8322c', '#e8553a'], ['#5a7a34', '#3f5a2a'], ['#e8a02e', '#f2c230'], ['#6a3a5a', '#8a5070'])[(i + j * 2) % 4], 26, far) for i in range(4) for j in range(2)]
        elif k == 2:      # bolts of plain bright cloth, standing and folded
            C = ['#e8506a', '#2458a6', '#f2c230', '#20803d', '#e8702a', '#7a3a8a', '#00a1de', '#f3efe6']; [m.lathe(-1.45 + .26 * i, .62, .25, [(.1, 0), (.1, 1.15), (.02, 1.16)], 7 if not far else 4, C[i % 8]) for i in range(12)]; [m.box(-1.2 + .62 * i, .62 + .09 * j, -.45, .54, .085, .6, C[(i * 3 + j) % 8]) for i in range(5) for j in range(4 if not far else 2)]; [m.quad((x - .42, 1.0, -1.02), (x + .42, 1.0, -1.02), (x + .42, 2.2, -1.0), (x - .42, 2.2, -1.0), c, .08, both=True) for x, c in ((-1.25, C[4]), (1.25, C[6]))]
        else:      # shoes in rows, a step for trying them on
            [m.box(-1.4 + .235 * i, .64 + .16 * j, -.62 + .34 * j, .1, .09, .26, ('#f3f0e8', '#1c1c1e', '#c8322c', '#2458a6', '#8a5a3a')[(i * 2 + j) % 5]) for i in range(13) for j in range(3)]; m.box(0, .62, -.3, 3.1, .02, .34, tint(WOOD, .8)); m.box(0, .62, .04, 3.1, .3, .34, tint(WOOD, .9))
        person(m, .5 if k % 2 else -.6, .75, 0, (YEL, '#e8506a', '#2458a6', '#f3f0e8')[k], ('#5a3a6a', '#2a3040', '#c8702f', '#33373f')[k], far, skirt=k < 3, skin=k, arms='fwd'); return m
    return f
for k_, (a_, b_) in enumerate((('#e8c040', '#f3efe6'), ('#c8322c', '#f3efe6'), ('#2f7ab0', '#f3efe6'), ('#2f8a5a', '#f3efe6'))): thing(f'kg_soko{k_}', 230, .8, [9, '#ffd49a', .85, 2.0])(stall(k_, a_, b_))
def hut(m, w, d, h, col, sign, board, far, glow=.62, letters=WHITE):
    m.box(0, 0, d * .5 - .2, w, h, d, col); face(m, -w / 2 + .3, w / 2 - .3, .95, h - .35, -.21, '#d89a52', glow * .5); m.box(0, .88, -.42, w - .4, .08, .5, WOOD); m.quad((w / 2 + .2, h - .1, -1.3), (-w / 2 - .2, h - .1, -1.3), (-w / 2 - .2, h + .28, -.1), (w / 2 + .2, h + .28, -.1), tint(col, .8), both=True); m.box(0, h + .22, -.1, w * .92, .56, .1, board, glow=.2); write(m, sign, 0, h + .35, -.17, .32, letters, .85, w * .8); m.quad((-w / 2 - .2, h + .02, d - .1), (w / 2 + .2, h + .02, d - .1), (w / 2 + .2, h + .2, -.1), (-w / 2 - .2, h + .2, -.1), '#8a9094', both=True)
@thing('kg_ikawa', 240, .8, [10, WARM, .9, 2.2])
def ikawa(far):
    m = M(26); hut(m, 3.4, 1.9, 2.5, '#4a3226', 'IKAWA', '#e9b33a', far, letters='#2a1a12'); [m.lathe(-1.1 + .3 * i, .96, -.45, [(.05, 0), (.065, .12)], 6, WHITE) for i in range(3)]; m.box(.7, .96, -.4, .5, .42, .4, STEEL, gloss=.8); person(m, 0, .35, 0, WHITE, DARK, far, skin=1, y=.05); person(m, -1.0, -1.05, 170, '#2458a6', '#33373f', far, skin=0); table(m, 1.6, -1.3, far, '#c8702f'); return m
@thing('kg_amata', 240, .8, [10, '#e8f4ff', .85, 2.2])
def amata(far):
    m = M(27); hut(m, 3.2, 1.9, 2.5, '#eef4f6', 'MILK BAR', '#2f7ab0', far, .7); [m.lathe(-1.1 + .42 * i, .96, -.4, [(.1, 0), (.1, .26), (.05, .32), (.06, .38)], 8 if not far else 5, '#d8dde0', gloss=.7) for i in range(4)]; person(m, .4, .35, 0, '#f3f0e8', '#2f7ab0', far, skin=2, y=.05, hat=WHITE); person(m, .9, -1.0, 190, '#e8702a', '#4a3a2a', far, skin=1, k=.72); return m
@thing('kg_brochette', 220, .8, [10, '#ffa45a', .95, 1.2])
def brochette(far):
    m = M(28); m.box(0, .5, 0, 1.7, .32, .6, DARK); [m.rod((q * .75, 0, p * .24), (q * .75, .5, p * .24), .03, .03, 4, DARK) for q in (-1, 1) for p in (-1, 1)]; m.box(0, .82, 0, 1.6, .03, .5, '#ff7a2a', glow=.9); [m.rod((-.7 + .16 * i, .9, -.38), (-.7 + .16 * i, .9, .3), .032, .032, 4, '#8a4a2a') for i in range(9 if not far else 4)]; far or [fire(m, x, .84, 0, .1, .22, 1) for x in (-.4, .3)]
    person(m, .2, .7, 0, WHITE, '#33373f', far, skin=0, arms='fwd', hat=RED); parasol(m, -.2, 1.2, RED, '#f3e6cc', far, 1.5, 2.4); m.ball(.3, 2.1, .5, .1, '#ffe0a0', 6, 1); table(m, 2.1, .2, far, '#2f6a9e'); return m
@thing('kg_salon', 260, .8, [10, '#ffe9c8', .9, 2.2])
def salon(far):      # the barber's: a hut painted from top to toe, two heads on its shutters, a man in the chair
    m = M(29); hut(m, 3.6, 2.2, 2.6, '#1f9a9a', 'SALON', '#e8506a', far, .8); [m.quad((q * 1.55 - .26, .95, -.24), (q * 1.55 + .26, .95, -.24), (q * 1.55 + .26, 2.1, -.24), (q * 1.55 - .26, 2.1, -.24), '#f6e2a8', .2, both=True) for q in (-1, 1)]
    for q in (-1, 1): m.lathe(q * 1.55, 1.62, -.26, [(.17, 0), (.001, .002)], 10, SKINS[1], .1, axis=(0, 0, -1)); m.lathe(q * 1.55, 1.75, -.265, [(.16, 0), (.001, .002)], 10, '#171210', 0, axis=(0, 0, -1)); m.box(q * 1.55, 1.12, -.26, .3, .24, .02, (RED, '#2458a6')[q > 0])
    [m.box(-1.8 + .3 * i, .02, -.23, .15, .84, .03, (YEL, '#e8506a')[i % 2]) for i in range(13)]; m.box(-.2, 0, -1.2, .5, .46, .5, RED); m.box(-.2, .46, -.97, .5, .6, .08, RED); person(m, -.2, -1.2, 0, '#f3f0e8', '#2a3040', far, sit=1, skin=2); person(m, .35, -.95, 60, '#2458a6', DARK, far, skin=0, arms='fwd'); return m
@thing('kg_tailleur', 220, .8, [8, WARM, .8, 1.9])
def tailleur(far):      # a tailor under his veranda, the treadle machine, what he has sewn hung behind him
    m = M(30); roof(m, 3.6, 2.0, 2.3, '#e8702a', '#f3e6cc', far); m.box(-.3, .68, -.35, 1.05, .05, .5, WOOD); [m.box(-.3 + q * .45, 0, -.35, .05, .68, .4, DARK) for q in (-1, 1)]; m.box(-.2, .73, -.35, .42, .09, .16, DARK, gloss=.5); m.box(0, .73, -.35, .09, .32, .13, DARK, gloss=.5); m.box(-.2, .98, -.35, .42, .09, .12, DARK, gloss=.5); m.quad((-.8, .74, -.55), (-.35, .74, -.55), (-.35, .74, -.15), (-.8, .74, -.15), '#e8506a', both=True); m.quad((-.82, .2, -.56), (-.35, .2, -.56), (-.35, .75, -.55), (-.82, .75, -.55), '#e8506a', both=True)
    person(m, -.3, .22, 0, '#f3f0e8', '#33373f', far, sit=1, skin=1, arms='fwd'); m.rod((-1.7, 2.05, .8), (1.7, 2.05, .8), .025, .025, 4, WOOD)
    for i, c in enumerate(('#2458a6', '#f2c230', '#20803d', '#e8506a', '#e8702a')): x = -1.35 + .66 * i; m.lathe(x, .95 if i % 2 else 1.2, .8, [(.3 if i % 2 else .2, 0), (.15, .6), (.2, .75 if i % 2 else .5), (.05, .95 if i % 2 else .68)], 7 if not far else 5, c)
    return m
@thing('kg_bulbs', 260, 0, [10, '#ffcf8a', .7, 3.4])
def bulbs(far):
    m = M(31); [m.rod((x, 0, 0), (x, 3.9, 0), .05, .04, 5, WOOD) for x in (-6, 6)]; n = 16 if not far else 8; y = lambda t: 3.8 - 3.2 * t * (1 - t) * .9; p = [(-6 + 12 * i / n, y(i / n), 0) for i in range(n + 1)]; [m.rod(a, b, .012, .012, 3, DARK) for a, b in zip(p, p[1:])]; [m.ball(q[0], q[1] - .1, 0, .085 if not far else .13, ('#ffdc9a', '#ffe9c0', '#ffc27a')[i % 3], 6 if not far else 4, 1) for i, q in enumerate(p[1:-1])]; return m


# ---------------------------------------------------------------------------------------------------------------- gardens and pavements
for k_, (a_, b_, c_) in enumerate(((BLUE, '#f3efe6', '#8a5a36'), ('#e9b33a', '#f3efe6', '#3f6a4e'))):
    def tab(far, a=a_, b=b_, c=c_, k=k_): m = M(32 + k); table(m, -1.25, 0, far, c); parasol(m, -1.25, 0, a, b, far, 1.5, 2.4); table(m, 1.3, .2, far, c, 3); m.ball(-1.25, .86, 0, .06, '#ffd08a', 5, 1); m.ball(1.3, .86, .2, .06, '#ffd08a', 5, 1); person(m, -1.8, -.5, 215, ('#e6dcc8', '#e8506a')[k], '#3a3f4a', far, sit=1, skin=k); person(m, -.65, .4, 40, ('#7a2f3a', '#2458a6')[k], '#2a2f3a', far, skirt=1, sit=1, skin=k + 1); return m
    thing(f'kg_table{k_}', 180, .7, [6, WARM, .6, 1.2])(tab)
@thing('kg_bench', 130, .7)
def bench(far): m = M(34); [m.box(q * .8, 0, 0, .14, .42, .46, '#8a8f92') for q in (-1, 1)]; [m.box(0, .42, -.16 + .16 * i, 2.0, .05, .13, WOOD) for i in range(3)]; m.box(0, .66, .24, 2.0, .3, .05, WOOD); return m
@thing('kg_bin', 120, .5)
def bin_(far): m = M(35); [m.lathe(x, .25, 0, [(.18, 0), (.2, .6), (.21, .62), (.02, .7)], 9 if not far else 5, c) for x, c in ((-.26, GREEN), (.26, BLUE))]; m.rod((-.5, 0, 0), (-.5, .9, 0), .03, .03, 4, STEEL); m.rod((.5, 0, 0), (.5, .9, 0), .03, .03, 4, STEEL); return m
def hedgebox(m, x0, x1, z, far, h=.8, w=.7, col='#4a8040'):
    m.box((x0 + x1) / 2, 0, z, x1 - x0, h, w, tint(col, .86)); R = m.R; n = int((x1 - x0) * (44 if not far else 7))
    for i in range(n):
        x = R.uniform(x0, x1); f = i % 3; y = h if f == 0 else R.uniform(.08, h); zz = z + (R.uniform(-w / 2, w / 2) if f == 0 else (-w / 2 if f == 1 else w / 2)); d = (0, 1, 0) if f == 0 else (0, .25, -1 if f == 1 else 1); s = R.uniform(.05, .10) * (1 if not far else 2.0); c = rgb(tint(col, R.uniform(.82, 1.2)))
        if f == 0: m.add([(x - s, y + .02, zz - s), (x + s, y + .05, zz - s), (x + s, y + .02, zz + s), (x - s, y + .05, zz + s)], [d] * 4, c, [0, 2, 1, 0, 3, 2, 0, 1, 2, 0, 2, 3])
        else: o = .03 * d[2]; m.add([(x - s, y - s, zz + o), (x + s, y - s, zz + o), (x + s, y + s, zz + o * 2), (x - s, y + s, zz + o * 2)], [d] * 4, c, [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
@thing('kg_hedge', 260, 0)
def hedge(far): m = M(36); hedgebox(m, -2.25, 2.25, 0, far); return m
@thing('kg_bed', 230, .5)
def bed(far):
    m = M(37); m.box(0, 0, 0, 5.2, .2, 1.9, '#d8cfc0'); m.box(0, .2, 0, 4.8, .05, 1.5, '#7a4430'); R = m.R; C = (['#e8506a', '#f27a8a'], ['#f2c230', '#ffdf6a'], ['#f6f2ea', '#efe0ee'])
    for i in range(170 if not far else 44): x, z = R.uniform(-2.3, 2.3), R.uniform(-.68, .68); b = int((x + 2.4) / 1.61) % 3; h = R.uniform(.36, .55); s = R.uniform(.09, .15) * (1 if not far else 1.9); m.add([(x - s, h, z), (x, h + .03, z - s), (x + s, h, z), (x, h + .03, z + s)], [(0, 1, .1)] * 4, rgb(tint(C[b][i % 2], R.uniform(.85, 1.15))), [0, 2, 1, 0, 3, 2, 0, 1, 2, 0, 2, 3]); i % 3 == 0 and m.add([(x - .05, .22, z), (x + .05, .22, z), (x, h, z)], [(0, .5, -.8)] * 3, rgb('#4f7a3a'), [0, 1, 2, 0, 2, 1])
    return m
@thing('kg_cones', 220, .5)
def cones(far): m = M(38); [(m.box(x, 0, 0, .9, .62, .9, '#d8cfc0'), m.lathe(x, .62, 0, [(.4, 0), (.46, .3), (.3, 1.3), (.03, 2.3)], 10 if not far else 6, '#37642e')) for x in (-1.0, 1.0)]; return m
@thing('kg_plint', 260, 0)
def plint(far):      # two metres of a low bed, for a bend or a slope
    m = M(40); m.box(0, -.4, 0, 2.04, .56, 1.5, '#e2ddd0'); m.box(0, .15, 0, 2.04, .04, 1.2, '#7a4430'); leaves(m, -.5, .16, 0, .34, '#4f8a3a', far, 2, .7); blooms(m, .5, .4, 0, .4, ['#f2c230', '#e8506a', '#f6d0d8'], 14, far); return m
@thing('kg_strip', 340, 0)
def strip(far):      # six metres of the strip between KN 5's two ways: a pale kerb, low flowers, an agave
    m = M(39); m.box(0, 0, 0, 6.02, .22, 1.2, '#e2ddd0'); m.box(0, .2, 0, 6.0, .05, .9, '#7a4430'); [leaves(m, x, .2, 0, .40, '#4f8a3a', far, 2, .8) for x in (-2.4, -1.1, 1.2, 2.5)]; [blooms(m, x, .55, 0, .4, c, 16, far) for x, c in ((-2.4, ['#f2c230']), (-1.1, ['#e8506a', '#f6d0d8']), (1.2, ['#f2c230']), (2.5, ['#f3efe6', '#e8506a']))]
    for i in range(12 if not far else 6): a = i / 12 * 6.2832 * (1 if not far else 2); c, d = math.cos(a), math.sin(a); m.quad((-.05 * d, .22, .05 * c), (.05 * d, .22, -.05 * c), (c * .55 + .01 * d, .95, d * .5), (c * .55 - .01 * d, .95, d * .5), '#6f9a86', both=True)
    return m


# ---------------------------------------------------------------------------------------------------------------- walls
def gardenwall(k):
    def f(far):
        m = M(40 + k); R = m.R
        if k == 0: m.box(0, -1.2, 0, 4.46, 3.1, .3, BRICK); m.box(0, 1.9, 0, 4.46, .1, .42, '#e2d9c6'); m.box(-1.95, -1.2, 0, .42, 3.4, .42, tint(BRICK, .85)); [(leaves(m, x, 1.62, -.05, r, '#4a803a', far, 7, .62, 1.35, dark=.8), blooms(m, x, 1.86, -.28, r * 1.25, ['#d83a8a', '#e85aa0', '#c82a78', '#f08ab8'], 52, far), blooms(m, x + .2, 1.25, -.34, .5, ['#d83a8a', '#e85aa0'], 14, far)) for x, r in ((-1.25, .62), (.1, .5), (1.3, .66))]
        elif k == 1: m.box(0, -1.2, 0, 4.46, 2.6, .26, '#f1ece0'); m.box(0, 1.4, 0, 4.46, .1, .36, '#c9a88a'); m.box(0, -1.2, 0, 4.47, 1.6, .28, '#a8705c'); n0 = len(m.V); hedgebox(m, -2.2, 2.2, .5, far, .9, .7); [m.V.__setitem__(i, m.V[i] + np.array([0, 1.2, 0])) for i in range(n0, len(m.V))]
        elif k == 2:
            m.box(0, -1.2, .06, 4.46, 2.85, .3, '#8a6a58')
            for j in range(5 if not far else 3):
                x = -2.2
                while x < 2.15: w = min(2.2 - x, R.uniform(.4, .8) * (1 if not far else 1.7)); h = 1.66 / (5 if not far else 3); m.box(x + w / 2, h * j, -.1, w - .05, h - .05, .1, tint('#a07a64', R.uniform(.75, 1.2))); x += w
            m.box(0, 1.65, 0, 4.46, .1, .46, '#d8cbb8')
        else: m.box(0, -1.2, 0, 4.46, 2.0, .3, BRICK); m.box(0, 2.0, 0, 4.46, .14, .36, '#e2d9c6'); [m.box(-1.8 + .36 * i, .8, 0, .16, 1.2, .24, tint(BRICK, 1.08)) for i in range(11)]; [m.box(0, y, 0, 4.0, .1, .2, tint(BRICK, 1.1)) for y in (1.1, 1.5)]; leaves(m, -1.0, .9, .6, .9, '#4a803a', far, 5); leaves(m, 1.0, 1.0, .6, 1.0, '#3f7434', far, 5)
        return m
    return f
for k_ in range(4): thing(f'kg_wall{k_}', 230, 0)(gardenwall(k_))
@thing('kg_gate', 240, 0, [8, WARM, .7, 2.5])
def gate(far): m = M(45); [m.box(q * 2.1, -1.0, 0, .55, 3.4, .55, '#e9e0cf') for q in (-1, 1)]; [m.ball(q * 2.1, 2.62, 0, .2, '#fff0cc', 7 if not far else 5, 1) for q in (-1, 1)]; m.box(0, .05, 0, 3.7, 1.9, .07, '#1f4a3c'); [m.box(-1.7 + .34 * i, .1, -.05, .05, 1.8, .04, tint('#1f4a3c', 1.5)) for i in range(11)]; m.box(0, 1.95, 0, 3.7, .08, .1, tint('#1f4a3c', 1.4)); return m
@thing('kg_roche', 300, 0)
def roche(far):      # Kimihurura's wall: dark lava stones in pale mortar, a red cap, ferns at its joints
    m = M(46); R = m.R; m.box(0, -1.4, .16, 4.46, 3.6, .3, '#b9ab9a'); H = 2.2; n = 7 if not far else 4
    for j in range(-1, n):
        x = -2.22 - R.uniform(0, .2); h = H / n
        while x < 2.18: w = min(2.22 - x, R.uniform(.30, .62) * (1 if not far else 1.7)); y = h * j; m.add([(x + .03, y + .02, -.02), (x + w - .03, y + .05, -.02), (x + w - .05, y + h - .04, -.05), (x + .06, y + h - .02, -.04)], [(0, .15, -1)] * 4, rgb(tint('#8a7a6e', R.uniform(.62, 1.35))), [0, 2, 1, 0, 3, 2]); x += w
    m.box(0, H, .12, 4.46, .13, .52, '#a8593c'); [leaves(m, R.uniform(-1.7, 1.7), R.uniform(.0, .2), -.12, .26, '#4f8a3a', far, 3) for _ in range(2)]; return m
@thing('kg_parapet', 260, 0)
def parapet(far):      # a low wall to lean on where the hills open: pale stone, a warm line of light under its cap
    m = M(49); m.box(0, -1.4, 0, 4.02, 2.15, .32, '#8a7a6e'); m.box(0, .75, 0, 4.04, .12, .5, '#e2d9c6'); m.box(0, .67, -.2, 3.4, .035, .04, '#ffb866', glow=.45); m.box(-1.95, -1.4, 0, .5, 2.4, .5, '#a8705c'); m.box(-1.95, 1.0, 0, .62, .1, .62, '#e2d9c6'); return m
@thing('kg_steps', 220, 0, [7, WARM, .6, 2.4])
def steps(far):
    m = M(47); [m.box(0, -.4 + i * .19, -.2 + i * .32, 1.5, .4, .34, '#b9ab9a') for i in range(11)]; [m.box(q * .9, -1, 1.5, .3, 3.2, 3.6, '#5c5652') for q in (-1, 1)]; [pot(m, q * .9, -.55, .24, .4, far, '#a8593c') or leaves(m, q * .9, .4, -.55, .34, '#4f8a3a', far, 4) for q in (-1, 1)]; m.ball(.9, 2.5, -.1, .14, '#ffdca0', 6, 1); m.rod((.9, 2.2, -.1), (.9, 2.4, -.1), .03, .03, 4, DARK); return m
@thing('kg_porch', 220, .5, [8, WARM, .75, 2.0])
def porch(far):      # a doorstep in Kimihurura: a bench, a grandmother, a radio, a string of washing
    m = M(48); m.box(0, .4, .3, 1.9, .07, .42, WOOD); [m.box(q * .8, 0, .3, .1, .4, .36, WOOD) for q in (-1, 1)]; person(m, -.4, .3, 0, '#2458a6', '#e8702a', far, skirt=1, sit=1, skin=0, hat='#f2c230'); person(m, .5, .3, 10, '#f2c230', '#33373f', far, sit=1, skin=1, k=.8); m.box(1.25, 0, .2, .34, .5, .3, WOOD); m.box(1.25, .5, .2, .4, .22, .14, RED); m.lathe(1.25, .61, .12, [(.07, 0), (.001, .01)], 8, DARK, axis=(0, 0, -1)); m.ball(-1.1, 2.1, .4, .1, '#ffdca0', 6, 1); m.rod((-1.1, 2.1, .4), (-1.1, 2.4, .5), .015, .015, 3, DARK); return m


# ---------------------------------------------------------------------------------------------------------------- small finds
@thing('kg_velo', 260, .5, [6, WARM, .5, 1.4])
def velo(far):      # a boy on a wooden bike cut from the tree, two friends running to push, one with his arms up
    m = M(50); W = '#b07a46'
    for z in (-.85, .75): m.lathe(-.05, .36, z, [(.01, 0), (.36, 0), (.36, .1), (.01, .1)], 16 if not far else 8, W, axis=(1, 0, 0)); m.lathe(-.06, .36, z, [(.1, 0), (.1, .13), (.01, .13)], 7, tint(W, .6), axis=(1, 0, 0))
    m.rod((0, .5, -.7), (0, .62, .95), .1, .12, 6, W); m.rod((0, .4, -.85), (0, 1.16, -.62), .06, .06, 6, tint(W, .85)); m.rod((-.42, 1.16, -.62), (.42, 1.16, -.62), .045, .045, 5, W); m.box(0, .66, .25, .26, .08, .6, tint(W, .8))
    person(m, 0, .2, 0, YEL, '#2458a6', far, sit=1, y=.26, skin=1, arms='fwd', k=.82); person(m, .05, 1.5, 0, '#e8506a', '#33373f', far, skin=2, arms='fwd', k=.78); person(m, 1.05, .7, -12, '#20803d', '#c8a06a', far, skin=0, arms='up', k=.74); person(m, -1.1, .1, 14, '#f3f0e8', '#c8322c', far, skin=3, arms='up', k=.66, skirt=1); return m
@thing('kg_ngoma', 260, .7, [9, '#ffb870', .8, 1.6])
def ngoma(far):      # three drummers and their tall drums, in the race's colours
    m = M(51)
    for x, c, k in ((-1.4, BLUE, 0), (0, YEL, 1), (1.4, '#20803d', 2)): m.lathe(x, 0, -.35, [(.24, 0), (.3, .3), (.42, .85), (.4, .95)], 12 if not far else 6, '#8a4a2c'); m.lathe(x, .95, -.35, [(.41, 0), (.4, .04), (.001, .05)], 12 if not far else 6, '#f0e2c4', .1); [m.rod((x + math.cos(a) * .41, .92, -.35 + math.sin(a) * .41), (x + math.cos(a + .3) * .26, .12, -.35 + math.sin(a + .3) * .26), .014, .014, 3, '#f0e2c4') for a in np.arange(0, 6.2, .52 if not far else 1.6)]; person(m, x, .32, 0, c, '#33373f', far, skin=k, arms=('up', 'fwd', 'up')[k])
    return m
def crane(m, x, z, yaw, far, k=1.5, down=0):      # a grey crowned crane: slate body, white wing, a crown of gold, a red throat
    n = len(m.V); G = '#7f8a94'; [m.rod((q * .05, 0, 0), (q * .05, .52, .02), .014, .016, 3, '#2a2a2c') for q in (-1, 1)]; m.lathe(0, .62, .24, [(.02, 0), (.13, .14), (.16, .3), (.1, .46), (.05, .54)], 8 if not far else 5, G, axis=(0, .25, -1)); m.lathe(0, .6, .3, [(.02, 0), (.15, .1), (.12, .26), (.02, .34)], 7 if not far else 4, '#e9e4d4', axis=(0, .1, -1)); m.rod((0, .62, .3), (0, .46, .52), .07, .02, 5, '#8a5a34')
    p = [(0, .74, -.24), (0, .95, -.3), (0, 1.16, -.26), (0, 1.3, -.32)] if not down else [(0, .7, -.24), (0, .6, -.42), (0, .4, -.5), (0, .22, -.58)]; [m.rod(a, b, .04, .032, 5, '#a9b2ba') for a, b in zip(p, p[1:])]; h = p[-1]; m.ball(h[0], h[1] + .02, h[2] - .02, .055, '#f3efe6', 6); m.ball(h[0], h[1] + .055, h[2] - .04, .04, '#17181a', 5); m.rod((h[0], h[1] + .02, h[2] - .06), (h[0], h[1] - (.0 if not down else .1), h[2] - .16), .016, .004, 4, '#3a3a3c'); m.ball(h[0], h[1] - .05, h[2] - .03, .022, '#d8322c', 4)
    for i in range(16 if not far else 8): a = i / (16 if not far else 8) * 3.14 - 1.57; c, d = math.sin(a), math.cos(a); m.rod((h[0], h[1] + .06, h[2] + .02), (h[0] + c * .13, h[1] + .06 + d * .14, h[2] + .06), .006, .012, 3, '#f2c230')
    a = math.radians(yaw); c, d = math.cos(a), math.sin(a)
    for i in range(n, len(m.V)): u, v, w = m.V[i] * k; m.V[i] = np.array([u * c + w * d + x, v, w * c - u * d + z]); u, v, w = m.N[i]; m.N[i] = np.array([u * c + w * d, v, w * c - u * d])
@thing('kg_cranes', 330, 0, [9, '#fff0d8', .5, 1.5])
def cranes(far): m = M(52); crane(m, 0, 0, 20, far, 2.1); crane(m, 1.9, .5, -40, far, 1.95); crane(m, -1.7, .9, 70, far, 1.9, 1); crane(m, .8, 2.0, 150, far, 1.8); return m
@thing('kg_golf', 330, 0, [10, '#fff0d8', .5, 2.0])
def golf(far): m = M(53); m.lathe(0, -.25, 0, [(7.5, 0), (7.2, .27), (.01, .30)], 24 if not far else 12, '#7fae52'); m.rod((0, 0, 0), (0, 2.6, 0), .02, .02, 4, WHITE); m.quad((0, 2.1, 0), (.75, 2.3, 0), (.75, 2.35, 0), (0, 2.6, 0), RED, .3, both=True); person(m, 2.4, .5, 250, '#f3f0e8', '#8fa3ad', far, skin=1, arms='fwd', y=.03, hat=WHITE); m.rod((2.02, .95, .62), (1.7, .06, .55), .012, .012, 3, STEEL); person(m, 3.6, 1.6, 230, '#2458a6', '#e6dcc8', far, skin=2, y=.03); m.ball(1.5, .1, .5, .05, WHITE, 5); return m
@thing('kg_buggy', 220, .6, [5, WARM, .4, 1.0])
def buggy(far): m = M(54); m.box(0, .3, 0, 1.2, .4, 2.2, WHITE, gloss=.5); m.box(0, .7, .3, 1.1, .16, .6, '#c9a06a'); m.box(0, .86, .62, 1.1, .5, .1, '#c9a06a'); [m.rod((q * .54, .7, z), (q * .54, 1.8, z * .8), .02, .02, 4, DARK) for q in (-1, 1) for z in (-.9, .8)]; m.box(0, 1.8, 0, 1.3, .07, 1.9, WHITE); [wheel(m, q * .55, .24, z, .24, far) for q in (-1, 1) for z in (-.75, .75)]; [m.box(q * .4, .5, -1.12, .16, .1, .03, '#fff6e0', glow=.9) for q in (-1, 1)]; [m.rod((q * .2, .8, 1.05), (q * .26, 1.5, 1.3), .12, .13, 7, c) for q, c in ((-1, RED), (1, '#2458a6'))]; return m
@thing('kg_cow', 240, .6)
def cow(far):      # one of the long-horned kind, red-brown, its horns a lyre wider than a man is tall
    m = M(55); C = '#8a3f24'; m.lathe(0, 1.12, .85, [(.05, 0), (.34, .12), (.40, .5), (.38, 1.1), (.34, 1.5), (.2, 1.75)], 10 if not far else 6, C, axis=(0, .02, -1)); m.rod((0, 1.2, -.72), (0, 1.62, -1.22), .22, .14, 7, C); m.lathe(0, 1.72, -1.12, [(.05, 0), (.15, .08), (.13, .3), (.09, .5), (.02, .56)], 7 if not far else 5, C, axis=(0, -.55, -1)); [m.rod((q * .2, 1.0, z), (q * .19, 0, z), .1, .05, 5, tint(C, .85)) for q in (-1, 1) for z in (-.62, .68)]; m.rod((0, 1.25, .86), (0, .5, 1.0), .03, .03, 4, C)
    for q in (-1, 1): p = [(q * .08, 1.8, -1.2), (q * .42, 1.95, -1.15), (q * .72, 2.35, -1.05), (q * .70, 2.85, -.95), (q * .52, 3.2, -.95)]; [m.rod(a, b, r, r * .82, 6 if not far else 4, '#f0e6d0') for (a, b), r in zip(zip(p, p[1:]), (.1, .085, .065, .042))]; m.quad((q * .12, 1.72, -1.1), (q * .36, 1.7, -1.05), (q * .34, 1.6, -1.04), (q * .12, 1.62, -1.1), C, both=True)
    return m
@thing('kg_papyrus', 260, 0)
def papyrus(far):
    m = M(56); R = m.R
    for i in range(20 if not far else 9):
        a, r = R.uniform(0, 6.28), 1.5 * R.random() ** .5; x, z = math.cos(a) * r, math.sin(a) * r; h = R.uniform(1.9, 3.1); tx, tz = x + math.cos(a) * .3, z + math.sin(a) * .3; m.rod((x, -.4, z), (tx, h, tz), .022, .014, 3, '#4f7a3a')
        for j in range(9 if not far else 5): b = j / (9 if not far else 5) * 6.2832; c, d = math.cos(b), math.sin(b); w = .035 if not far else .07; m.quad((tx - d * w, h, tz + c * w), (tx + d * w, h, tz - c * w), (tx + c * .42 + d * w, h + .16, tz + d * .42 - c * w), (tx + c * .42 - d * w, h + .16, tz + d * .42 + c * w), tint('#7fa04a', R.uniform(.8, 1.25)), both=True)
    return m
@thing('kg_jetty', 330, 0, [12, WARM, .8, 2.2])
def jetty(far): m = M(57); [m.box(0, 0, -7 + .5 * i if not far else -6.6 + 1.4 * i, 2.0, .1, .44 if not far else 1.3, tint(WOOD, m.R.uniform(.85, 1.15))) for i in range(28 if not far else 10)]; [m.rod((q * .95, -2.4, z), (q * .95, .8, z), .07, .07, 5, WOOD) for q in (-1, 1) for z in (-6.8, -3.4, 0, 3.4, 6.6)]; [m.ball(q * .95, .95, z, .13, '#ffdca0', 6, 1) for q in (-1, 1) for z in (-6.8, 0, 6.6)]; person(m, .4, -6.2, 0, '#e8506a', '#2a3040', far, sit=1, y=-.32, skin=1); person(m, -.35, -6.2, 0, '#2458a6', '#33373f', far, sit=1, y=-.32, skin=2); return m
@thing('kg_boat', 330, 0, [6, WARM, .6, 1.2])
def boat(far): m = M(58); [m.quad((q * .1, .55, -2.2), (q * .75, .42, -.8), (q * .55, -.1, -.8), (q * .05, 0, -2.0), c, both=True) or m.quad((q * .75, .42, -.8), (q * .75, .42, 1.5), (q * .55, -.1, 1.5), (q * .55, -.1, -.8), c, both=True) for q, c in ((-1, '#2f7ab0'), (1, '#2f7ab0'))]; m.quad((-.75, .42, 1.5), (.75, .42, 1.5), (.55, -.1, 1.5), (-.55, -.1, 1.5), YEL, both=True); m.quad((-.55, 0, -1.6), (.55, 0, -1.6), (.55, 0, 1.5), (-.55, 0, 1.5), WOOD, both=True); [m.box(0, .28, z, 1.36, .05, .3, WOOD) for z in (-.5, .8)]; m.rod((0, 0, -1.7), (0, 1.3, -1.7), .025, .025, 4, WOOD); m.ball(0, 1.35, -1.7, .14, '#ffdca0', 6, 1); return m
@thing('kg_stand', 330, .5, [16, '#fff0d8', .9, 5])
def stand(far):      # the grandstand at the finish: five steps of people under a white roof, 12 m
    m = M(60); R = m.R; C = [BLUE, YEL, '#20803d', '#f3f0e8', '#e8506a', '#e8702a', '#2458a6']
    for j in range(5): m.box(0, 0, j * .95, 12, .5 + j * .52, .95, '#d8dcdc'); [person(m, -5.6 + .7 * i + R.uniform(-.1, .1), j * .95, R.uniform(-12, 12), C[int(R.integers(7))], ('#33373f', '#2a3040', '#c8a06a')[i % 3], 1, skin=int(R.integers(4)), y=.5 + j * .52, arms=('up', 'fwd', 'down', 'up')[int(R.integers(4))], k=R.uniform(.92, 1.04)) for i in range(17) if not far or i % 2 == j % 2]
    [m.rod((x, 0, 4.9), (x, 6.3, 4.6), .1, .1, 5, STEEL) for x in (-5.9, 0, 5.9)]; m.quad((-6.3, 5.6, -1.2), (6.3, 5.6, -1.2), (6.3, 6.5, 5.2), (-6.3, 6.5, 5.2), WHITE, .16, both=True); m.box(0, 5.5, -1.1, 12.4, .34, .08, BLUE, glow=.3); m.box(0, 5.35, 1.4, 11, .06, .2, '#fff6e0', glow=1); [m.box(q * 6.1, 0, 2, .08, 3.2, 5.4, WHITE) for q in (-1, 1)]; return m


def main():
    from pack_kit import pack
    T = json.load(open(P('models/nippon/tokyo-street.json'))); K = {n: T['assets'][n] for n in TAKE}
    for n, f in EXTRA.items(): K[n] = two(f)
    d = {'format': T['format'], 'note': 'Kigali: tools/kigali/kit.py', 'sheet': T['sheet'], 'assets': K, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}; f = P('models/kigali/street.json'); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); pack(f); print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
