#!/usr/bin/env python3
"""[pittsburgh showcase, third polish, 23 Dec 2026] The city's own new things on the Oakland lap, a street kit beside Pittsburgh's (tools/pittsburgh_kit.py: the same format, two levels each).
  bp_*   the ballpark on game night: the bowl of seats, the lit field, the street front with its rotunda and board, a light tower (tools/pghoakland/city.py puts them down)
  ffa    the fine arts building: a pale villa round a court · mill_*  the works on Second Avenue · bronze  a figure on a stepped base with a wreath
The ballpark's metres: x along East General Robinson Street, z towards the river, home plate far from both; y 0 the street. python3 tools/pghoakland/city_kit.py      → models/pittsburgh/city.json"""
import base64, gzip, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from pittsburgh_kit import M, P, rgb, SNOW, IRON, GREEN, RED, GOLD
from pghoakland.oakland_kit import R, bx, slope, opening, pane, oct_, Turn, set_in, flood, lancet_wall, gable, pinnacle, stained, STONE, STONE2, SLATE
STRINGS, GLOW, REACH, FOOT, ASSETS = {}, {}, {}, {}, {}
LIME, LIME2, STEEL, NAVY, WARM, AMBER = '#cfbf9c', '#a89878', '#2f4a6e', '#22345c', '#ffd9a0', '#ffae58'
r2 = lambda p: [round(float(q), 2) for q in p]
def keep(name, f, reach, glow=None, strings=None, foot=0):
    ASSETS[name] = [f(0).pack(), f(1).pack()]; REACH[name] = reach; FOOT[name] = foot
    if glow: GLOW[name] = glow
    if strings: STRINGS[name] = strings
def face(m, a, b, c, d, col, to, glow=0, gloss=0):      # a quad that looks towards `to` (a direction)
    p = [np.array(q, float) for q in (a, b, c, d)]; n = np.cross(p[1] - p[0], p[3] - p[0])
    if np.linalg.norm(n) < 1e-6: n = np.cross(p[2] - p[1], p[3] - p[1])
    m.quad(*(p if n @ np.array(to, float) > 0 else p[::-1]), col, glow, gloss)


# ---------------------------------------------------------------------------------------------------------------- the ballpark
X1, Z1, IN, RC = 92.0, 77.5, -44.0, 20.0      # the first row: along z = IN from x = X1 to the corner behind home plate, round it, along x = IN to z = Z1
MOD = 14.5; ARC = RC * np.pi / 10; CORNER = [False]      # (a straight piece of the bowl, its middle at 0, looking back along −z; or a fifth of the round behind home plate, about the middle of its circle, its first edge at −z)
def bowl(s, o):      # a place o metres behind the first row, s along it; and the way out from it
    if not CORNER[0]: return np.array([s, -o]), np.array([0, -1.])
    t = s / RC; n = np.array([-np.sin(t), -np.cos(t)]); return n * (RC + o), n
def at3(s, o, y): p, _ = bowl(s, o); return (p[0], y, p[1])
def cuts(step, corner): return np.linspace(0, ARC, corner) if CORNER[0] else np.linspace(-MOD / 2, MOD / 2, max(1, round(MOD / step)) + 1)
LOW = (0, 27, 1.6, 13.4); UP = (22, 45, 18.2, 33.0)      # the decks: from, to (m behind the first row), their feet and heads
CROWD = ['#2c4274', '#2f467a', '#293c6a', '#33497c', '#2c4274', '#2f467a', '#3a5080', '#7d4a4e', '#a39a86', '#5b6478', '#6a5a5c', '#8b94a8']      # (seats of blue, a jacket here and there)
def deck(m, rows, D, seed, far, bays):
    o0, o1, y0, y1 = D; rng = np.random.default_rng(seed); lerp = lambda t: (o0 + (o1 - o0) * t, y0 + (y1 - y0) * (t ** 1.12)); L0, L1 = (0, ARC) if CORNER[0] else (-MOD / 2, MOD / 2); T = []
    for k in range(bays): a, w = L0 + (L1 - L0) * k / bays, (L1 - L0) / bays; T += [(a, a + w * .13, 1)] + [(a + w * (.13 + .87 * j / n), a + w * (.13 + .87 * (j + 1) / n), 0) for n in ((5 if not far else 1),) for j in range(n)]
    for r in range(rows):
        (oa, ya), (ob, yb) = lerp(r / rows), lerp((r + 1) / rows)
        for s, e, aisle in T:
            _, n = bowl((s + e) / 2, 0); c = rgb('#b4c2dc') if aisle else rgb(CROWD[rng.integers(len(CROWD))]) * rng.uniform(.9, 1.1) if not far else rgb('#4a5a80') * rng.uniform(.92, 1.08); k = 1 - .26 * r / rows
            a, b, c3, d = at3(s, oa, ya + .05), at3(e, oa, ya + .05), at3(e, ob, yb), at3(s, ob, yb); face(m, a, b, c3, d, np.clip(c * k * 1.12, 0, 255), (-n[0], 1.6, -n[1]), .46 if aisle else .60 - .14 * r / rows)
def ribbon(m, T, o0, y0, o1, y1, col, up, glow=0):      # a band along the bowl; up: looks up (1), down (−1), in at the field (0) or out at the street (2)
    for s, e in zip(T, T[1:]): _, n = bowl((s + e) / 2, 0); to = {1: (0, 1, 0), -1: (0, -1, 0), 0: (-n[0], .01, -n[1]), 2: (n[0], .01, n[1])}[up]; face(m, at3(s, o0, y0), at3(e, o0, y0), at3(e, o1, y1), at3(s, o1, y1), col, to, glow)
OUT = 52.0
def bp_bowl(corner, seed):
    def g(far):
        CORNER[0] = corner; m = M(seed); T = cuts(MOD, 3 if not far else 2); deck(m, 18 if not far else 5, LOW, seed, far, 1 if corner else 2); deck(m, 13 if not far else 4, UP, seed + 1, far, 1 if corner else 2)
        ribbon(m, T, 0, -3, 0, 1.6, '#1d5a3c', 0, .35); ribbon(m, T, 0, 1.6, .35, 1.6, SNOW, 1, .3); ribbon(m, T, -.05, 1.3, -.05, 1.62, '#ffe9b8', 0, .9)
        # between the decks: the concourse, open and full of light; the upper deck's front with its running board
        ribbon(m, T, 27, 13.4, 27, 17.2, '#ffc27a', 0, .82); ribbon(m, T, 27.6, 13.4, 22, 13.4, '#8a7a66', 1, .2); ribbon(m, T, 22, 16.6, 27, 17.2, '#d9b98a', -1, .45); ribbon(m, T, 22, 16.6, 22, 18.4, NAVY, 0, .5); ribbon(m, T, 21.95, 17.05, 21.95, 17.95, '#ffb84a', 0, .8)
        L = ARC if corner else MOD; lay = lambda k: [(i + .5) * L / k - (0 if corner else L / 2) for i in range(k)]
        for s in lay(2 if not far and not corner else 1): p, n = bowl(s, 26); m.box(p[0], 11.5, p[1], .7, 6, .7, LIME, np.arctan2(n[0], n[1]))
        # the roof over the back rows: a thin blade of steel, lit beneath, snow on it
        ribbon(m, T, 31, 37.4, 50.5, 38.6, '#c8d4ea', -1, .42); ribbon(m, T, 31, 38.0, 50.5, 39.3, SNOW, 1, .10); ribbon(m, T, 31, 37.4, 31, 38.05, '#fff0cc', 0, .95); ribbon(m, T, 50.5, 38.6, 50.5, 39.35, STEEL, 2, .3)
        for s in lay(1):
            f = lambda o, y: at3(s, o, y); m.rod(f(45.5, 32), f(46.5, 38.4), .28, .28, 5 if not far else 3, STEEL)
            if not far: m.rod(f(45.6, 33.5), f(36, 37.6), .18, .18, 4, STEEL); m.rod(f(OUT - .6, 13), f(48, 38.5), .3, .22, 4, STEEL)
        # the back of the seats, from the street: a stone arcade of two storeys, above it steel and lit floors
        ribbon(m, T, 45, 33.0, 45.0, 34.4, NAVY, 0, .3); ribbon(m, T, 46, 34.4, 45, 34.4, SNOW, 1, .1); ribbon(m, T, 46.5, 13.5, 46.5, 34.4, '#33476a', 2, .16)
        for y in (16.6, 21.6, 26.6): ribbon(m, T, 46.6, y, 46.6, y + 2.6, '#ffbf72', 2, .72); ribbon(m, T, 47.2, y - .5, 47.2, y - .1, STEEL, 2, .25)
        n = 3 if corner else 2; wj = np.pi / 10 * (RC + OUT) / n if corner else MOD / n
        for i, s in enumerate(lay(n)):
            p, o = bowl(s, OUT); b = M(502); opening(b, 0, wj * .56, .4, 4.6, 7.6, 0, .8, LIME, False, 8 if not far else 5, (WARM, AMBER), .92, wj, .3 if not far else 0); R(b, -wj / 2, wj / 2, 7.6, 13.2, 0, LIME); R(b, -wj / 2, wj / 2, -1.5, .4, 0, LIME2)
            for q in ((-1, 1) if not far else (0,)): pane(b, q * wj * .17 - (.75 if not far else 1.7), q * wj * .17 + (.75 if not far else 1.7), 8.7, 11.3, -.04, 1 if i % 3 else 2, not far)
            if not far: bx(b, -wj / 2 - .55, -wj / 2 + .55, -1.5, 13.2, -.5, 0, LIME2, top=False)
            bx(b, -wj / 2 - .2, wj / 2 + .2, 13.2, 14.2, -.9, 5.6, LIME, snow=.22, sides=False); bx(b, -wj / 2, wj / 2, 7.5, 7.95, -.35, 0, LIME2, snow=.06, sides=False); set_in(m, Turn(p[0], p[1], np.degrees(np.arctan2(-o[0], -o[1]))), flood(b, lambda y: .10 + .42 * max(0, 1 - max(0, y) / 13), '#ffc986', .3))
        CORNER[0] = False; return m
    return g
def bp_end(way):
  def g(far):      # where the decks are cut: stone, their openings lit; it looks out along +x, the seats rising along −z, or along +z, rising along −x
      m = M(515); f = (lambda o, y: (0, y, -o)) if way == 'x' else lambda o, y: (-o, y, 0); to = (1, 0, 0) if way == 'x' else (0, 0, 1); st = 9 if not far else 4
      for k in range(st):
          t, u = k / st, (k + 1) / st; o0, o1 = 27 * t, 27 * u; y0, y1 = 1.6 + 11.8 * t ** 1.12, 1.6 + 11.8 * u ** 1.12; face(m, f(o0, -5), f(o1, -5), f(o1, y1 + .5), f(o0, y0 + .5), LIME, to, .34)
          o2, o3 = 22 + 23 * t, 22 + 23 * u; y2, y3 = 18.2 + 14.8 * t ** 1.12, 18.2 + 14.8 * u ** 1.12; face(m, f(o2, max(16.6, y2 - 4.4)), f(o3, max(16.6, y3 - 4.4)), f(o3, y3 + .5), f(o2, y2 + .5), NAVY, to, .34)
      face(m, f(27, -5), f(OUT, -5), f(OUT, 13.4), f(27, 13.4), LIME, to, .28); face(m, f(33, 13.4), f(46.5, 13.4), f(46.5, 29), f(38, 19), '#ffbf72', to, .55)
      for o in ((31, 36, 41, 46) if not far else (38,)): face(m, *[(x + .12 * to[0], y, z + .12 * to[2]) for x, y, z in (f(o, .6), f(o + 3, .6), f(o + 3, 8), f(o, 8))], AMBER, to, .85)
      return m
  return g
def bowl_strings(corner):
    CORNER[0] = corner; T = np.linspace(0, ARC, 3) if corner else np.array([-MOD / 2, MOD / 2]); out = [{'pts': [r2(at3(s, o, y)) for s in T], 'every': st, 'size': size} for o, y, st, size in ((30.8, 37.9, 1.7, .2), (50.7, 39.2, 2.1, .2), (21.8, 18.5, 1.3, .15))]; CORNER[0] = False; return out


HOME = np.array([-27., -27.]); FOUL = 101.0
def turf(x, z): return -1.3 + .020 * max(0, (90 - x) + (80 - z)) * .5      # (it rises a hand towards home plate: from the bridge the eye is only four metres over it)
def bp_field(far):
    m = M(520); n = 26 if not far else 13; X = np.linspace(IN, 88, n + 1); Z = np.linspace(IN, 82, n + 1); C = lambda x, z: (x, turf(x, z), z)
    for i in range(n):
        for j in range(n):
            x0, x1, z0, z1 = X[i], X[i + 1], Z[j], Z[j + 1]; e = lambda z: 88 if z < 44 else 88 - (z - 44) * 26 / 38; c = rgb('#5c9a5c') * (1.1 if (i + j) % 2 else .92); x0 < e(z0) - .1 and m.quad(C(x0, z0), C(min(x0, e(z1)), z1), C(min(x1, e(z1)), z1), C(min(x1, e(z0)), z0), np.clip(c, 0, 255), .5)
    lay = lambda P_, col, up, g: [face(m, *[(x, turf(x, z) + up, z) for x, z in q], col, (0, 1, 0), g) for q in P_]
    h, f, g = HOME, np.array([1., 0]), np.array([0, 1.]); at = lambda a, b: tuple(h + f * a + g * b)
    sect = lambda c, r0, r1, a0, a1, k: [[(c[0] + np.cos(t) * r0, c[1] + np.sin(t) * r0), (c[0] + np.cos(t) * r1, c[1] + np.sin(t) * r1), (c[0] + np.cos(u) * r1, c[1] + np.sin(u) * r1), (c[0] + np.cos(u) * r0, c[1] + np.sin(u) * r0)] for t, u in zip(np.linspace(a0, a1, k + 1), np.linspace(a0, a1, k + 1)[1:])]
    CL = '#b98a58'; k = 14 if not far else 7
    lay(sect(h + 13.5, 14.5, 29.0, -.62, np.pi / 2 + .62, k), CL, .05, .55); lay(sect(h, 0, 5.2, 0, 6.283, k), CL, .06, .55); lay(sect(h + 13, 0, 2.9, 0, 6.283, 8), CL, .3, .6)
    for a, b in (((0, -1), (27.4, 1)), ((-1, 0), (1, 27.4))): lay([[at(a[0], a[1]), at(b[0], a[1]), at(b[0], b[1]), at(a[0], b[1])]], CL, .07, .55)
    lay([[at(2, -.16), at(FOUL, -.16), at(FOUL, .16), at(2, .16)], [at(-.16, 2), at(.16, 2), at(.16, FOUL), at(-.16, FOUL)]], '#ffffff', .1, .9)
    for a, b in ((27.4, 0), (27.4, 27.4), (0, 27.4), (.2, .2)): lay([[at(a - .5, b - .5), at(a + .5, b - .5), at(a + .5, b + .5), at(a - .5, b + .5)]], '#ffffff', .22, 1)
    for x, z, w, d in ((IN + 2, 20, 4, 116), (24, IN + 2, 136, 4), (86, 5, 4, 90), (9, 80, 104, 4)): lay([[(x - w / 2, z - d / 2), (x + w / 2, z - d / 2), (x + w / 2, z + d / 2), (x - w / 2, z + d / 2)]], '#cdd8ea', .06, .42)      # (swept snow along the walls)
    # the players: nine in white, a batter and a catcher, two umpires
    for a, b, c in ((13, 13, '#f4f2ea'), (26, 8, '#f4f2ea'), (24, 21, '#f4f2ea'), (15, 28, '#f4f2ea'), (6, 26, '#f4f2ea'), (75, 22, '#f4f2ea'), (66, 66, '#f4f2ea'), (22, 76, '#f4f2ea'), (.4, -1.4, '#3a4660'), (-1.8, -1.8, '#f4f2ea'), (25, -2, '#1b1d22'), (-2.8, -2.8, '#1b1d22')):
        x, z = at(a, b); y = turf(x, z) + (.25 if a == 13 else .05); m.lathe(x, y, z, [(.2, 0), (.27, .8), (.34, 1.35), (.14, 1.55)], 5, c, .5); m.ball(x, y + 1.72, z, .17, '#c9302c' if c == '#f4f2ea' else '#22345c', 5, .4)
    # the wall round the outfield, low on the river's side; the river walk before it
    def wall(p, q, y1, to, col='#1d5a3c', y0=-3.2, d=.6):
        p, q = np.array(p, float), np.array(q, float); t = np.array(to, float); o = p - t * d, q - t * d; F = lambda a, y: (a[0], y, a[1]); face(m, F(p, y0), F(q, y0), F(q, y1), F(p, y1), col, (t[0], 0, t[1]), .42); face(m, F(o[0], y0 - 5), F(o[1], y0 - 5), F(o[1], y1), F(o[0], y1), LIME, (-t[0], 0, -t[1]), .3); face(m, F(p, y1), F(q, y1), F(o[1], y1), F(o[0], y1), SNOW, (0, 1, 0), .35); face(m, F(p, y1 - .3), F(q, y1 - .3), F(q, y1 - .05), F(p, y1 - .05), '#ffd860', (t[0], 0, t[1]), .8)
    wall((IN, 82), (62, 82), .1, (0, -1)); wall((62, 82), (88, 44), .7, (-.825, -.565)); wall((88, 44), (88, -42), .9, (-1, 0))
    for a, b in (((-112, 95.5), (66, 95.5)), ((66, 95.5), (100, 63))):      # the quay: rough stone, snow along its edge, a rail of light
        p, q = np.array(a), np.array(b); t = (q - p) / np.linalg.norm(q - p); o = np.array([-t[1], t[0]]); f3 = lambda s, y: (s[0], y, s[1]); face(m, f3(p, -9.5), f3(q, -9.5), f3(q, -2.6), f3(p, -2.6), LIME2, (o[0], 0, o[1]), .22); face(m, f3(p, -2.6), f3(q, -2.6), f3(q - o * 12.8, -2.55), f3(p - o * 12.8, -2.55), '#d5deec', (0, 1, 0), .2); face(m, f3(p + o * .1, -2.6), f3(q + o * .1, -2.6), f3(q + o * .1, -2.2), f3(p + o * .1, -2.2), SNOW, (o[0], 0, o[1]), .35)
    for x in np.arange(-100, 66, 16.6 if not far else 33.2): m.rod((x, -2.6, 93.6), (x, 1.6, 93.6), .09, .07, 5, IRON); m.ball(x, 1.95, 93.6, .36, '#fff0cc', 6, 1)
    return m
def field_strings(): return [{'pts': [[-112, -1.7, 95.2], [66, -1.7, 95.2], [100, -1.7, 62.8]], 'every': 1.0, 'size': .15}]


FONT = {'A': '0E11111F111111', 'B': '1E11111E11111E', 'E': '1F10101E10101F', 'G': '0E11101711110E', 'H': '1111111F111111', 'I': '0E04040404040E', 'K': '11121418141211', 'L': '1010101010101F', 'M': '111B1515111111', 'N': '11191513111111', 'O': '0E11111111110E', 'P': '1E11111E101010', 'R': '1E11111E141211', 'S': '0F10100E01011E', 'T': '1F040404040404', 'U': '1111111111110E', '0': '0E11131519110E', '1': '040C040404040E', '2': '0E11010204081F', '3': '1F02040201110E', '5': '1F101E0101110E', '7': '1F010204080808', '9': '0E11110F01020C', ' ': '00' * 7}
def text(m, s, x, y, z, h, col, glow=1):      # lit letters on a board looking out along −z; x its middle, y its foot
    k = h / 7; w = len(s) * 6 * k - k; x0 = x + w / 2
    for i, ch in enumerate(s):
        for r in range(7):
            v = int(FONT[ch][r * 2:r * 2 + 2], 16); c = 0
            while c < 5:
                if v >> (4 - c) & 1:
                    e = c
                    while e + 1 < 5 and v >> (4 - e - 1) & 1: e += 1
                    a, b = x0 - (i * 6 + c) * k, x0 - (i * 6 + e + 1) * k; R(m, b + .06 * k, a - .06 * k, y + (6 - r) * k, y + (7 - r) * k - .1 * k, z, col, glow); c = e
                c += 1
def bp_board(far):      # the great board over the seats: its face to −z, on four legs, a clock under a star on top
    m = M(530); W, H = 34, 15; bx(m, -W / 2, W / 2, 0, H, -.9, .9, '#141d33', snow=.35, under=True); R(m, -W / 2 + .5, W / 2 - .5, .5, H - .5, -.95, '#0b1226', .1); R2 = lambda a, b, c, d: R(m, a, b, c, d, -1.0, '#ffcf7a', .95)
    R2(-W / 2 + .35, W / 2 - .35, H - .75, H - .5); R2(-W / 2 + .35, W / 2 - .35, .5, .75); R2(-W / 2 + .35, -W / 2 + .6, .5, H - .5); R2(W / 2 - .6, W / 2 - .35, .5, H - .5)
    text(m, 'HOME', 7.4, 8.4, -1.02, 3.9, '#ffe9bc'); text(m, '5', -9.5, 8.4, -1.02, 3.9, '#ffb53c'); text(m, 'GUEST', 5.9, 2.4, -1.02, 3.9, '#ffe9bc'); text(m, '3', -9.5, 2.4, -1.02, 3.9, '#ffb53c'); face(m, (-W / 2, 0, .92), (W / 2, 0, .92), (W / 2, H, .92), (-W / 2, H, .92), STEEL, (0, 0, 1), .2)
    bx(m, -4.2, 4.2, H, H + 5.6, -.9, .9, '#1b2745', snow=.3); m.lathe(0, H + 2.9, -.95, [(2.3, 0), (2.3, .12), (2.0, .16)], 20 if not far else 10, GOLD, .6, axis=(0, 0, -1)); m.lathe(0, H + 2.9, -1.08, [(2.0, 0), (.01, .02)], 20 if not far else 10, '#fff2d0', 1, axis=(0, 0, -1))
    for a, l in ((.6, 1.2), (-1.9, 1.7)): c, q = np.sin(a), np.cos(a); m.quad((c * l + q * .13, H + 2.9 + q * l - c * .13, -1.16), (q * .13, H + 2.9 - c * .13, -1.16), (-q * .13, H + 2.9 + c * .13, -1.16), (c * l - q * .13, H + 2.9 + q * l + c * .13, -1.16), '#1b1d22', both=True)
    for i in range(5): t = np.pi / 2 + i * 1.2566; p = lambda u, r: (np.cos(u) * r, H + 8.4 + np.sin(u) * r, -.2); m.quad((0, H + 8.4, -.6), p(t + .628, .8), p(t, 2.2), p(t - .628, .8), '#ffe08a', 1, both=True)
    for x in (-13, -4.5, 4.5, 13): m.rod((x, -14, 3.5), (x, 1, 0), .42, .36, 5, STEEL); m.rod((x, -14, -2), (x, 2, 0), .3, .26, 5, STEEL)
    return m


def bp_tower(far):      # a mast of blue steel, its bank of lamps leaning over the field (to −z); 0 at the street
    m = M(540); H = 47; g = '#466fa5'
    for x in (-1, 1):
        for z in (-1, 1): m.rod((x * 1.7, 0, z * 1.7), (x * .75, H, z * .75), .24, .17, 5 if not far else 3, g)
    n = 11 if not far else 5
    for i in range(n):
        t, u = i / n, (i + 1) / n; w0, w1 = 1.7 - .95 * t, 1.7 - .95 * u
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): m.rod((a[0] * w0, H * t, a[1] * w0), (b[0] * w1, H * u, b[1] * w1), .1, .1, 3, g)
    W, V = 13.5, 8.2; c, q = np.cos(.42), np.sin(.42); T = lambda x, y, z: (x, H + .8 + y * c + z * q, -.4 - y * q + z * c); face(m, T(-W / 2, 0, .25), T(W / 2, 0, .25), T(W / 2, V, .25), T(-W / 2, V, .25), '#1e2c44', (0, -q, -c), .25); face(m, T(-W / 2, 0, .4), T(W / 2, 0, .4), T(W / 2, V, .4), T(-W / 2, V, .4), STEEL, (0, q, c), .1); face(m, T(-W / 2, V, .4), T(W / 2, V, .4), T(W / 2, V, -.5), T(-W / 2, V, -.5), SNOW, (0, 1, 0), .5)
    nx, ny = (8, 5) if not far else (4, 3)
    for i in range(nx):
        for j in range(ny): x, y, r = -W / 2 + (i + .5) * W / nx, (j + .5) * V / ny, .66 * (8 / nx); m.quad(*[T(x + a * r, y + b * r, -.05) for a, b in ((1, -.8), (-1, -.8), (-1, .8), (1, .8))], '#fffdf4', 1, both=True)
    return m


def side(r, H, y0):      # a drum of stone arches, one of its twelve sides: lit floors over the arch, a pilaster at the edge, a frieze
    def g(far):
        b = M(550); w = 2 * r * np.tan(np.pi / 12); opening(b, 0, w * .6, .3, 5.0, 8.4, 0, .9, LIME, False, 10 if not far else 5, (WARM, AMBER), .95, w, .3 if not far else 0); R(b, -w / 2, w / 2, y0, .3, -.1, LIME2)
        y = 8.4; bx(b, -w / 2 - .1, w / 2 + .1, 8.1, 8.5, -.3, 0, LIME, snow=.06, sides=False)
        while y < H - 2.5:
            R(b, -w / 2, w / 2, y, y + 1.5, 0, LIME); R(b, -w / 2, w / 2, y + 1.5, y + 4.4, .25, '#ffc67e', .85, 0, '#ffe2b2')
            if not far: [bx(b, q * w * .25 - .11, q * w * .25 + .11, y + 1.5, y + 4.4, .02, .3, LIME2, top=False) for q in (-1, 0, 1)]; R(b, -w / 2, w / 2, y + 3.4, y + 3.52, .2, LIME2); bx(b, -w / 2, w / 2, y + 1.3, y + 1.5, -.15, 0, LIME2, snow=.05, sides=False)
            y += 4.4
        R(b, -w / 2, w / 2, y, H, 0, LIME); bx(b, -w / 2 - .45, -w / 2 + .45, y0, H, -.45, .2, LIME, top=False); bx(b, -w / 2 - .28, w / 2 + .28, H, H + 1.0, -.9, .4, LIME, snow=.22, under=True)
        if not far:
            b.ring(0, 8.0, -.2, .85, .18, 14, GREEN, lump=.3); b.bow(0, 7.3, -.45, 2)
            for x in (-w * .3 / 1.5, w * .3 / 1.5): R(b, x - .06, x + .06, .3, 5.0 + w * .24, .8, NAVY, .1)
            for yy in (2.8, 5.0): R(b, -w * .3, w * .3, yy, yy + .13, .78, NAVY, .1)
            for x in np.linspace(-w / 2 + .35, w / 2 - .35, 7): R(b, x - .16, x + .16, H - .45, H, -.4, LIME2)
        return flood(b, lambda y: .14 + .4 * max(0, 1 - max(0, y) / 16), '#ffc986', .3)
    return g
def cap(far):      # its roof: a cone of snow with ribs, a lantern full of light, a mast; radius 10.5, its foot at 0
    m = M(551); r = 10.5; s = 24 if not far else 12; m.lathe(0, .1, 0, [(r + 1.2, 0), (r * .55, r * .30), (2.3, r * .46)], s, '#dfe7f3', .10); h = r * .46
    if not far: [m.rod((np.cos(a) * (r + 1), .3, np.sin(a) * (r + 1)), (np.cos(a) * r * .55, r * .30 + .1, np.sin(a) * r * .55), .1, .1, 3, STEEL) for a in np.arange(12) * np.pi / 6]
    for k in range(8): a = k * np.pi / 4; m.rod((np.cos(a) * 2.25, h, np.sin(a) * 2.25), (np.cos(a) * 2.25, h + 2.9, np.sin(a) * 2.25), .16, .16, 4, LIME)
    m.lathe(0, h, 0, [(2.1, 0), (2.1, 2.8)], 10, '#ffe0a0', .95); m.lathe(0, h + 2.8, 0, [(2.9, 0), (2.7, .3), (1.2, 1.4), (.12, 2.6), (.05, 6)], 12, STEEL); m.ball(0, h + 8.9, 0, .3, '#ffe6b0', 6, 1); return m
def cap_strings(): return [{'pts': [r2((np.cos(a) * 11.6, .35, np.sin(a) * 11.6)), r2((np.cos(a) * 2.3, 4.9, np.sin(a) * 2.3))], 'every': .7, 'size': .11} for a in np.arange(8) * np.pi / 4] + [{'pts': [r2((np.sin(t) * 11.7, .1, np.cos(t) * 11.7)) for t in np.linspace(0, 6.283, 25)], 'every': .55, 'size': .12}]
FRONT = (136.0, -36.0, 30.0, 9)      # the street front: x, from z, to z, bays
def bp_bay(gate):      # a bay of the front on Federal Street
    def g(far):
        w = (FRONT[2] - FRONT[1]) / FRONT[3]; b = M(561); h = 13.6 if gate else 10.4; top = 5.8 if gate else 4.4; hw = w * (.33 if gate else .3)
        opening(b, 0, hw * 2, .05 if gate else .9, top, h - 3.6, 0, 1.1, LIME, False, 5 if far else 12, ('#ffe6bc', AMBER), .97, w, .4 if not far else 0); R(b, -w / 2, w / 2, h - 3.6, h, 0, LIME); bx(b, -w / 2, w / 2, -2.5, .05 if gate else .9, -.18, 0, LIME2)
        if not far:
            for x in (-hw / 3, hw / 3): R(b, x - .06, x + .06, .1, top + hw * .85, 1.0, NAVY, .1)
            for y in (2.7, top): R(b, -hw, hw, y, y + .13, .98, NAVY, .1)
            b.ring(0, top + hw * .55, -.12, .9, .2, 16, GREEN, lump=.3); b.bow(0, top + hw * .55 - .8, -.35, 2.2); b.box(-w / 2, 5.0, -.85, .34, .8, .34, '#ffe6b4', glow=1); b.box(-w / 2, 5.8, -.85, .5, .12, .5, IRON, snow=.08)
        bx(b, -w / 2 - .62, -w / 2 + .62, -2.5, h, -.62, 0, LIME, top=False)
        for q in ((-1, 0, 1) if not gate else ()): R(b, q * w * .24 - .55, q * w * .24 + .55, h - 2.8, h - 1.0, -.03, '#ffcf8a', .85); (not far) and bx(b, q * w * .24 - .7, q * w * .24 + .7, h - 3.0, h - 2.82, -.2, 0, LIME, snow=.08)
        bx(b, -w / 2 - .3, w / 2 + .3, h, h + .9, -1.0, 1.4, LIME, snow=.26, under=True); bx(b, -w / 2, w / 2, h + 1.1, h + 2.0, 1.2, 1.5, LIME2, snow=.2); return flood(b, lambda y: .12 + .5 * max(0, 1 - max(0, y) / 12), '#ffc986', .3)
    return g
def bp_left(far):      # the name over the gate; behind the front the outfield seats, from the wall of the field up
    m = M(560); X, Z0, Z, n = FRONT; b = M(575); g = (Z - Z0) / 3; R(b, -g / 2 + .6, g / 2 - .6, 10.6, 13.0, -.7, NAVY, .35); text(b, 'BALLPARK', 0, 11.0, -.78, 1.6, '#fff0c8'); bx(b, -g / 2 + .4, g / 2 - .4, 10.3, 10.62, -1.1, 0, GOLD, .5, snow=0); set_in(m, Turn(X, (Z0 + Z) / 2, -90), b)
    rng = np.random.default_rng(9); rows, seg = (13, 36) if not far else (4, 8); A, B = 89.5, 128.0
    for r in range(rows):
        for i in range(seg):
            x0, x1 = A + (B - A) * r / rows, A + (B - A) * (r + 1) / rows; y0, y1 = .8 + 9.4 * r / rows, .8 + 9.4 * (r + 1) / rows; z0, z1 = Z0 + (Z - Z0) * i / seg, Z0 + (Z - Z0) * (i + 1) / seg; c = '#b4c2dc' if i % 9 == 0 and not far else CROWD[rng.integers(len(CROWD))] if not far else '#4a5a80'; face(m, (x0, y0, z0), (x0, y0, z1), (x1, y1, z1), (x1, y1, z0), c, (-1, 1.5, 0), .45)
    face(m, (A, -3, Z0), (A, -3, Z), (A, .85, Z), (A, .85, Z0), '#1d5a3c', (-1, 0, 0), .4); face(m, (128, 10.2, Z0), (128, 10.2, Z), (X + 1.2, 10.4, Z), (X + 1.2, 10.4, Z0), SNOW, (0, 1, 0), .1)
    for z, t in ((Z, 1), (Z0, -1)): face(m, (A, -5, z), (B, -5, z), (B, 10.2, z), (A, .8, z), LIME, (0, 0, t), .3); face(m, (B, -5, z), (X + 1, -5, z), (X + 1, 11, z), (B, 11, z), LIME, (0, 0, t), .3)
    return m
def front_strings(): return [{'pts': [[137.1, 10.35, -36], [137.1, 10.35, -14]], 'every': .5, 'size': .12}, {'pts': [[137.1, 10.35, 8], [137.1, 10.35, 30]], 'every': .5, 'size': .12}, {'pts': [[137.1, 13.55, -14], [137.1, 13.55, 8]], 'every': .42, 'size': .13}]


# ---------------------------------------------------------------------------------------------------------------- the works on Second Avenue
MB, RUST, RUST2, SOOT = 9.0, '#6e4434', '#4c2f28', '#33292a'
def panes(m, x0, x1, y0, y1, z, nx, ny, seed, far, hot=('#ff7a22', '#ffd690'), bar='#2a2422'):      # an iron window: the furnace behind it, brightest at the floor; a pane here and there patched dark, the bars in two weights
    r = np.random.default_rng(seed); a, b = rgb(hot[0]), rgb(hot[1])
    if far: R(m, x0, x1, y0, y1, z, hot[0], .92, 0, hot[1]); return
    for j in range(ny):
        t0, t1 = j / ny, (j + 1) / ny; R(m, x0, x1, y0 + (y1 - y0) * t0, y0 + (y1 - y0) * t1, z, a + (b - a) * t0 ** .7, .95 - .12 * t0, 0, None)
        for i in range(nx):
            if r.random() < .13: X = x0 + (x1 - x0) * i / nx; R(m, X, X + (x1 - x0) / nx, y0 + (y1 - y0) * t0, y0 + (y1 - y0) * t1, z - .01, '#5a3a2c', .35)
    for i in range(nx + 1): X = x0 + (x1 - x0) * i / nx; w = .13 if i % 3 == 0 else .045; R(m, X - w / 2, X + w / 2, y0, y1, z - .03, bar)
    for j in range(ny + 1): Y = y0 + (y1 - y0) * j / ny; w = .15 if j % 3 == 0 else .045; R(m, x0, x1, Y - w / 2, Y + w / 2, z - .035, bar)
def mill_bay(kind):      # nine metres of the great shed, its front to −z: brick piers, a window two storeys tall or the casting floor's open door, a saw's tooth of glass and snow on top; 34 m deep
    def g(far):
        m = M(600); D = 34; H = 11.5; b = MB; 
        bx(m, -b / 2 - .7, -b / 2 + .7, -3, H + .4, -.7, 0, RUST, snow=.12); R(m, -b / 2 + .7, b / 2 - .7, -3, 1.3 if kind != 'door' else 0, 0, RUST); bx(m, -b / 2 + .7, b / 2 - .7, H - 1.0, H, -.25, 0, RUST, snow=0, top=False); w = b / 2 - .95
        if kind == 'door':      # open: the floor inside orange, the lip of a ladle, a crane's beam against the light
            R(m, -w, w, 0, H - 1, 6, '#ff6a1c', 1, 0, '#ffb45a'); m.quad((w, .02, -.2), (-w, .02, -.2), (-w, .02, 6), (w, .02, 6), '#ff8a36', .8); [m.quad(*(p if e > 0 else p[::-1]), '#c4501e', .7) for e in (-1, 1) for p in [[(e * w, 0, 6), (e * w, 0, 0), (e * w, H - 1, 0), (e * w, H - 1, 6)]]]
            bx(m, -w, w, 6.6, 7.5, 3.4, 3.9, '#2a1c18'); m.lathe(.8, 1.5, 4.2, [(1.2, 0), (1.55, 1.9), (1.75, 2.2), (1.45, 2.25)], 14 if not far else 7, '#2a1c18'); m.lathe(.8, 3.6, 4.2, [(1.45, 0), (.01, .02)], 14 if not far else 7, '#fff0b8', 1); m.rod((.8, 3.6, 4.2), (.8, 6.7, 3.7), .1, .1, 4, '#2a1c18'); [m.rod((e, .1, -9), (e, .1, 4), .07, .07, 4, '#8f959c') for e in (-.72, .72)]
            for e in (-1, 1): bx(m, *sorted((e * w, e * (w + 1.6))), .1, H - 1.2, -.5, -.3, RUST2)
        else: panes(m, -w, w, 1.3, H - 1.0, .35, 9, 12, 600 + ord(kind[-1]), far); bx(m, -w - .2, w + .2, 1.1, 1.32, -.3, .2, '#8d8378', snow=.07)
        # the tooth: its glass looks to −x, its slope is white
        T = 4.6; q = M(601); L = D
        q.quad((-b / 2, H, 0), (-b / 2, H, D), (-b / 2, H + T, D), (-b / 2, H + T, 0), '#ffa852', .55)
        for i in range(9 if not far else 0): z = i * D / 9; q.quad((-b / 2 - .04, H, z - .1), (-b / 2 - .04, H, z + .1), (-b / 2 - .04, H + T, z + .1), (-b / 2 - .04, H + T, z - .1), '#2a2422')
        for y in ((1.5, 3.0) if not far else ()): q.quad((-b / 2 - .05, H + y - .06, 0), (-b / 2 - .05, H + y - .06, D), (-b / 2 - .05, H + y + .06, D), (-b / 2 - .05, H + y + .06, 0), '#2a2422')
        q.quad((-b / 2, H + T + .25, -.35), (-b / 2, H + T + .25, D), (b / 2, H + .25, D), (b / 2, H + .25, -.35), '#dfe7f3'); q.quad((b / 2, H, -.35), (-b / 2, H + T, -.35), (-b / 2, H + T + .27, -.35), (b / 2, H + .27, -.35), SNOW, .05); q.quad((-b / 2 - .06, H + T - .1, 0), (-b / 2 - .06, H + T - .1, D), (-b / 2 - .06, H + T + .27, D), (-b / 2 - .06, H + T + .27, 0), SNOW, .06); set_in(m, Turn(0, 0, 0), q)
        m.add([(b / 2, H, 0), (-b / 2, H, 0), (-b / 2, H + T, 0)], [(0, 0, -1)] * 3, rgb(RUST), [0, 1, 2]); m.quad((-b / 2, -3, D), (b / 2, -3, D), (b / 2, H, D), (-b / 2, H, D), RUST2)
        return flood(m, lambda y: .05 + .20 * max(0, 1 - max(0, y) / 12), '#f0a070', .22)
    return g
def mill_end(far):      # the shed's end wall, looking to +x: brick, two windows
    m = M(604); b = M(605); D = 34
    for x in (-8.5, 8.5): panes(b, x - 5.5, x + 5.5, 1.6, 9.4, -.02, 9, 9, 605, far); bx(b, x - 5.8, x + 5.8, 1.35, 1.6, -.3, 0, '#8d8378', snow=.07)
    R(b, -D / 2, D / 2, -3, 11.5, 0, RUST); [bx(b, x - .6, x + .6, -3, 11.7, -.5, 0, RUST, snow=.12) for x in (-16.4, 0, 16.4)]; set_in(m, Turn(0, D / 2, -90), b); return flood(m, lambda y: .05 + .20 * max(0, 1 - max(0, y) / 12), '#f0a070', .22)
def mill_furnace(far):      # a blast furnace: its stoves in a row, the stack with its ring of light, the skip bridge up to the top, pipes from one to the other; about 46 m wide, 40 m high
    m = M(610); s = 16 if not far else 8; steel = '#5a3a32'
    for k in range(4):      # the stoves
        x = -20 + k * 7.6; m.lathe(x, -3, 4, [(3.1, 0), (3.1, 26)], s, steel); m.lathe(x, 23, 4, [(3.3, 0), (3.1, 1.3), (2.2, 2.6), (.6, 3.3)], s, '#cfd8e6'); m.lathe(x, 26, 4, [(.6, 0), (.6, 2.2), (.01, 2.3)], 6, steel)
        for y in ((6, 13, 20) if not far else (13,)): m.lathe(x, y, 4, [(3.34, 0), (3.34, .28)], s, RUST2)
        m.ball(x, 7.5, .7, .3, '#ffe2a8', 5, 1)
    fx = 14; m.lathe(fx, -3, 4, [(7.2, 0), (7.2, 7.5), (5.0, 9.5), (4.2, 11), (5.4, 15), (4.2, 27), (3.2, 31)], s, '#4c322c'); m.lathe(fx, 4.4, 4, [(7.35, 0), (7.35, .9)], s, '#ff8a36', 1); m.lathe(fx, 11.4, 4, [(5.5, 0), (6.1, .4), (5.5, .9)], s, steel)
    for i in range(8): a = i * np.pi / 4; m.lathe(fx + np.cos(a) * 7.25, 1.2, 4 + np.sin(a) * 7.25, [(.62, 0), (.62, 1.5)], 6, '#ffb45a', 1)
    for y, r in ((15.4, 7.0), (21.5, 6.2), (28, 5.4)):      # platforms, a lamp on each corner
        m.lathe(fx, y, 4, [(r, 0), (r, .22), (.5, .24)], 8, '#c3cede'); m.lathe(fx, y + 1.0, 4, [(r, 0), (r, .1)], 8, steel); [m.ball(fx + np.cos(a) * r, y + 1.5, 4 + np.sin(a) * r, .26, '#ffe6b8', 5, 1) for a in np.arange(4) * np.pi / 2 + .4]
        for a in np.arange(4) * np.pi / 2 + np.pi / 4: m.rod((fx + np.cos(a) * 6.6, -3, 4 + np.sin(a) * 6.6), (fx + np.cos(a) * 5.0, 33, 4 + np.sin(a) * 5.0), .28, .22, 4, steel) if y < 16 else None
    m.box(fx, 31, 4, 6.4, 5.4, 6.4, steel, snow=.35); m.quad((fx + 2.4, 32.4, .75), (fx - 2.4, 32.4, .75), (fx - 2.4, 34.6, .75), (fx + 2.4, 34.6, .75), '#ffc06a', .9, both=True); m.ball(fx, 38.2, 4, .5, '#ff4a30', 6, 1)
    a, b = np.array([fx + .5, 0, 32.]), np.array([fx + .5, 35.5, 6.])      # the skip bridge, up from behind
    for x in (-1.4, 1.4):
        for dy in (0, 2.0): m.rod(a + [x, dy, 0], b + [x, dy, 0], .2, .2, 4, steel)
        n = 11 if not far else 5
        for i in range(n): p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; m.rod(p + [x, 0, 0], q + [x, 2, 0], .1, .1, 3, steel)
    for t in (.33, .66): p = a + (b - a) * t; [m.rod((p[0] + x, -3, p[2]), (p[0] + x, p[1], p[2]), .3, .25, 4, steel) for x in (-1.4, 1.4)]
    pipe = [(fx - 1, 33, 4), (fx - 8, 36, 5), (4.5, 29, 6), (4.5, 6, 6)]; [m.rod(p, q, .95, .95, s // 2, '#6b463c') for p, q in zip(pipe, pipe[1:])]; [m.ball(*p, 1.0, '#6b463c', 8) for p in pipe[1:3]]; m.rod((-20, 8.6, 7.8), (8, 8.6, 7.8), .8, .8, 8 if not far else 5, '#6b463c'); m.lathe(4.5, -1, 6, [(3.0, 0.0), (3.0, 9.0), (1.0, 12.0)], s, steel)
    m.snowtop(.9, .5); return flood(m, lambda y: .06 + .36 * max(0, 1 - max(0, y) / 26) ** 1.2, '#e89a70', .3)
def furnace_strings(): return [{'pts': [[13, 2.2, 32], [13, 37.6, 6]], 'every': 1.5, 'size': .2}, {'pts': [r2((14 + np.cos(t) * 7.1, 16.5, 4 + np.sin(t) * 7.1)) for t in np.linspace(0, 6.283, 13)], 'every': 1.2, 'size': .16}]
def mill_stack(far):      # a brick chimney, bands of paler brick, its foot in the light; 44 m
    m = M(620); s = 14 if not far else 7; H = 44; P_ = [(3.1, -3), (3.1, 3.2), (2.6, 3.8)] + [(2.6 - .9 * t, 3.8 + (H - 5.4) * t) for t in np.linspace(.1, 1, 8 if not far else 3)] + [(2.15, H - 1), (2.15, H), (1.5, H), (1.45, H - 1.5)]; m.lathe(0, 0, 0, P_, s, '#7c4636')
    for y in (12, 22, 32): r = 2.6 - .9 * (y - 3.8) / (H - 5.4); m.lathe(0, y, 0, [(r + .1, 0), (r + .08, 1.2)], s, '#a98a70')
    for a in (0, 2.1, 4.2): m.ball(np.cos(a) * 2.3, H - 4, np.sin(a) * 2.3, .34, '#ff4a30', 5, 1)
    return flood(m, lambda y: .05 + .5 * max(0, 1 - max(0, y) / 26) ** 1.3, '#ff9a50', .45)


# ---------------------------------------------------------------------------------------------------------------- the fine arts building, a bronze
MARB, MARB2, TILE = '#dfd6c0', '#b9ae96', '#a34a32'
VW = 4.6
def ffa_bay(far, H=7.6):      # one bay of the villa's wall: a round-headed window between slim pilasters, a frieze, a deep white cornice
    b = M(630); w = VW; opening(b, 0, w * .44, 1.5, 4.3, H - 1.5, 0, .45, MARB, False, 9 if not far else 4, ('#ffdfa8', AMBER), .92, w, .22 if not far else 0); bx(b, -w / 2 - .24, -w / 2 + .24, .8, H - 1.4, -.18, 0, MARB, top=False)
    if not far: [R(b, q * w * .073 - .03, q * w * .073 + .03, 1.5, 4.3 + w * .2, .4, '#6b5a48') for q in (-1, 1)]; R(b, -w * .22, w * .22, 3.0, 3.08, .4, '#6b5a48'); R(b, -w * .22, w * .22, 4.26, 4.36, .4, '#6b5a48'); b.lathe(0, H - .72, -.06, [(.24, 0), (.01, .05)], 8, '#c9a24a', .15, axis=(0, 0, -1)); bx(b, -w * .27, w * .27, 1.3, 1.5, -.2, 0, MARB2, snow=.05)
    R(b, -w / 2, w / 2, -5, 1.5, -.02, MARB2); bx(b, -w / 2 - .05, w / 2 + .05, -5, .8, -.3, 0, MARB2, snow=.06); R(b, -w / 2, w / 2, H - 1.5, H, 0, MARB); bx(b, -w / 2 - .05, w / 2 + .05, H - 1.55, H - 1.35, -.2, 0, MARB2); bx(b, -w / 2 - .5, w / 2 + .5, H, H + .5, -.85, 0, MARB, snow=.1, under=True); return flood(b, lambda y: .12 + .42 * max(0, 1 - max(0, y) / 8), '#ffcf94', .3)
def ffa_side(door):      # one of the eight sides of its lantern hall
    def g(far):
        r = 10.4; b = M(641); w = 2 * r * np.tan(np.pi / 8); d = door; opening(b, 0, w * .46, .1 if d else 1.8, 6.4, 10.4, 0, .6, MARB, False, 12 if not far else 5, ('#ffe4b2', AMBER), .95, w, .3 if not far else 0); R(b, -w / 2, w / 2, -5, 1.8 if not d else .1, -.02, MARB2); R(b, -w / 2, w / 2, 10.4, 11.6, 0, MARB); bx(b, -w / 2 - .4, w / 2 + .4, 11.6, 12.2, -.9, 0, MARB, snow=.12, under=True); bx(b, -w / 2 - .4, -w / 2 + .4, -5, 11.6, -.3, 0, MARB, top=False)
        if not far: [R(b, q * w * .077 - .04, q * w * .077 + .04, 1.0, 6.4 + w * .2, .55, '#6b5a48') for q in (-1, 1)]; [R(b, -w * .23, w * .23, y, y + .1, .55, '#6b5a48') for y in (3.4, 6.35)]
        if d: [bx(b, -3.6 - i * .5, 3.6 + i * .5, -5 if i == 3 else -.2 * (i + 1), -.2 * i + .1, -1.6 - i * .5, 0, '#c9c2b2', snow=.03) for i in range(4)]; b.ring(0, 9.0, -.15, .8, .17, 16 if not far else 8, GREEN, lump=.3); b.bow(0, 8.3, -.4, 2)
        return flood(b, lambda y: .14 + .44 * max(0, 1 - max(0, y) / 12), '#ffcf94', .3)
    return g
def ffa_parts():      # the villa put together: walls all round, the hall in the middle of its front
    w = VW; out = [('ffa_bay', s * (9.9 + (k + .5) * w), 0, -14, 0) for s in (-1, 1) for k in range(5)] + [('ffa_bay', s * 32.9, 0, -14 + (k + .5) * w, -90 * s) for s in (-1, 1) for k in range(8)] + [('ffa_bay', -32.2 + (k + .5) * w, 0, 22.8, 180) for k in range(14)]
    return out + [('ffa_side2' if k == 0 else 'ffa_side1', -np.sin(np.radians(k * 45)) * 10.4, 0, -9.24 - np.cos(np.radians(k * 45)) * 10.4, k * 45) for k in range(8)]
def hip(m, x0, x1, z0, z1, y, h):      # a low roof of red tiles, the snow drawn back from its eaves and its ridges
    W, D = x1 - x0, z1 - z0; e = min(W, D) / 2; A = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; B = [(x0 + e, z0 + e), (x1 - e, z0 + e), (x1 - e, z1 - e), (x0 + e, z1 - e)]
    for i in range(4):
        P_ = [np.array((A[i][0], y, A[i][1])), np.array((A[(i + 1) % 4][0], y, A[(i + 1) % 4][1])), np.array((B[(i + 1) % 4][0], y + h, B[(i + 1) % 4][1])), np.array((B[i][0], y + h, B[i][1]))]; to = [(0, 1, -1), (1, 1, 0), (0, 1, 1), (-1, 1, 0)][i]; at = lambda t: (P_[0] + (P_[3] - P_[0]) * t, P_[1] + (P_[2] - P_[1]) * t)
        for t0, t1, c, g in ((0, .2, TILE, .3), (.2, .93, '#e3eaf4', .05), (.93, 1, TILE, .12)): (a, b), (d, c2) = at(t0), at(t1); face(m, a, b, c2, d, c, to, g)
def ffa(far):      # a pale villa of one tall storey round a court, wings to the street, an eight-sided lantern hall in the middle of its front; the front to −z, 66 m wide: here its roofs
    m = M(640); H = 7.6; r = 10.4; z = -9.24
    for x0, x1, z0, z1 in ((-33.8, -9.4, -14.9, 0), (9.4, 33.8, -14.9, 0), (-33.8, -19, 0, 23.7), (19, 33.8, 0, 23.7), (-19, 19, 8.8, 23.7)): hip(m, x0, x1, z0, z1, H + .5, 4.4)
    oct_(m, 0, z, r * 1.17, 12.3, 13.0, TILE, 8, r * 1.02, .2); oct_(m, 0, z, r * 1.02, 13.0, 16.2, '#e3eaf4', 8, r * .36, .06); oct_(m, 0, z, r * .27, 16.0, 18.4, '#ffdc9c', 8, glow=.95); oct_(m, 0, z, r * .36, 18.4, 18.8, MARB, 8); oct_(m, 0, z, r * .36, 18.8, 20.8, TILE, 8, .1, .15); m.ball(0, 21.1, z, .28, GOLD, 6, .5); return m
def ffa_strings(): return [{'pts': [[a, 8.3, -15.1], [b, 8.3, -15.1]], 'every': .55, 'size': .11} for a, b in ((-33.6, -10), (10, 33.6))] + [{'pts': [r2((np.sin(t) * 12.2, 12.5, -9.24 + np.cos(t) * 12.2)) for t in np.pi / 8 + np.arange(9) * np.pi / 4], 'every': .5, 'size': .12}]
def nave(far):      # the church behind its tower on Grant Street: six bays of lancets each side under a steep white roof; its front to −z at 0
    m = M(660); W, H, L, n, RH = 17.0, 9.6, 5.2, 6, 11.5
    T = Turn(0, 0, 0); q = M(662); R(q, -W / 2, W / 2, -5, H, 0, STONE); set_in(m, T, q); gable(m, T, W, H, RH); E = n * L; m.quad((-W / 2, -5, E), (W / 2, -5, E), (W / 2, H, E), (-W / 2, H, E), STONE); gable(m, Turn(0, E, 180), W, H, RH)
    for s in (-1, 1):
        stained(m, T, s * 6.0, 1.8, 2.2, 6.6, -.06, 8 if not far else 4, 671 + s, far); m.ring(s * 6.0, 6.8, -.1, 1.25, .09, 12, STONE2, sides=3) if not far else None; pinnacle(m, s * W / 2, -.1, H + .4, 6.4, .7, far); bx(m, *sorted((s * (W / 2 - .7), s * (W / 2 + .7))), -5, H + .5, -1.0, 0, STONE, top=False)
        a, b, c, d = (s * (W / 2 + .6), H - .3, -.3), (s * (W / 2 + .6), H - .3, E + .3), (s * .9, H + RH * .93, E + .3), (s * .9, H + RH * .93, -.3); face(m, a, b, c, d, '#e4eaf3', (s, 1, 0), .03); face(m, d, c, (0, H + RH, E + .3), (0, H + RH, -.3), SLATE, (s, 1, 0))
    return flood(m, lambda y: .08 + .44 * max(0, 1 - max(0, y) / 20) ** 1.2 * .62)
def nave_bay(far): return flood(lancet_wall(5.2, 9.6, 2.0, 1.9, 6.0, 661, far), lambda y: .08 + .27 * max(0, 1 - max(0, y) / 20) ** 1.2)
def bronze(far):      # a standing figure in a long coat on a stepped base of granite, a wreath laid against it; 6 m
    m = M(650); s = 12 if not far else 7; g, d = '#6f6a62', '#4a5a50'
    for i, (w, h) in enumerate(((4.6, .3), (3.6, .3), (2.6, .35))): m.box(0, -1 if i == 0 else i * .3, 0, w, h + (1 if i == 0 else 0), w, g, snow=.07)
    m.box(0, .95, 0, 1.75, 1.7, 1.75, '#7d776d'); m.box(0, 2.65, 0, 2.05, .22, 2.05, '#8b857a', snow=.06); m.ring(0, 1.75, -1.0, .52, .13, 16 if not far else 8, GREEN, lump=.3); m.bow(0, 1.3, -1.14, 1.5)
    y = 2.93
    for q in (-1, 1): m.lathe(q * .17, y, 0, [(.17, 0), (.13, .12), (.14, .9)], 8, d); m.rod((q * .36, y + 2.02, 0), (q * .46, y + 1.45, -.06), .12, .10, 6, d)
    m.lathe(0, y + .5, 0, [(.44, 0), (.38, .55), (.34, .95), (.42, 1.45), (.30, 1.66), (.12, 1.76)], s, d); m.rod((.46, y + 1.45, -.06), (.14, y + 1.52, -.36), .10, .08, 6, d); m.rod((-.46, y + 1.45, -.06), (-.44, y + .98, -.12), .10, .08, 6, d); m.ball(0, y + 2.46, -.02, .19, d, 10, sy=1.2); m.lathe(0, y + 2.58, 0, [(.21, 0), (.17, .1), (.02, .14)], s, SNOW); m.lathe(0, y + 2.1, 0, [(.43, 0), (.2, .1)], s, SNOW)
    return flood(m, lambda y: .10 + .30 * max(0, 1 - max(0, y - 1) / 6), '#ffd09a', .2)


def main():
    keep('bp_seat1', bp_bowl(False, 501), 1550, None, bowl_strings(False)); keep('bp_seat2', bp_bowl(False, 503), 1550, None, bowl_strings(False)); keep('bp_corner', bp_bowl(True, 505), 1550, None, bowl_strings(True)); keep('bp_endx', bp_end('x'), 1550); keep('bp_endz', bp_end('z'), 1550); keep('bp_field', bp_field, 1550, [120, '#cfe2ff', .8], field_strings()); keep('bp_left', bp_left, 1200, None, front_strings()); keep('bp_bay', bp_bay(False), 1100); keep('bp_gate', bp_bay(True), 1100, [18, '#ffcf94', .8]); keep('bp_side1', side(10.5, 14.5, -6), 1100); keep('bp_side2', side(10.5, 31, -7), 1550); keep('bp_cap', cap, 1550, [34, '#ffd29a', 1.0], cap_strings()); keep('bp_board', bp_board, 1550); keep('bp_tower', bp_tower, 1560)
    keep('mill_bay1', mill_bay('w1'), 700); keep('mill_bay2', mill_bay('w2'), 700); keep('mill_door', mill_bay('door'), 700, [30, '#ff8436', 1.5]); keep('mill_end', mill_end, 700); keep('mill_furnace', mill_furnace, 1100, [40, '#ff9348', .9], furnace_strings()); keep('mill_stack', mill_stack, 1300)
    keep('ffa_bay', ffa_bay, 700); keep('ffa_side1', ffa_side(False), 700); keep('ffa_side2', ffa_side(True), 700); keep('nave_bay', nave_bay, 420); keep('ffa', ffa, 700, [44, '#ffcf98', .8], ffa_strings()); keep('nave', nave, 420, [22, '#ffd09a', .7]); keep('bronze', bronze, 260, [9, '#ffd6a0', .8], foot=.5)
    out = P('models/pittsburgh/city.json'); json.dump({'format': 'street-kit-2', 'note': 'tools/pghoakland/city_kit.py', 'assets': ASSETS, 'strings': STRINGS, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'))
    for n, L in ASSETS.items(): print(f'{n:12}', *[len(base64.b64decode(q['i'])) // 6 for q in L], 'triangles', max(q['n'] for q in L), 'corners')
    print(len(gzip.compress(open(out, 'rb').read(), mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
