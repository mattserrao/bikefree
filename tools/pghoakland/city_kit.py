#!/usr/bin/env python3
"""[pittsburgh showcase, third polish, 23 Dec 2026] The city's own new things on the Oakland lap, a street kit beside Pittsburgh's (tools/pittsburgh_kit.py: the same format, two levels each).
  bp_*   the ballpark on game night: the bowl of seats, the lit field, the street front with its rotunda and board, a light tower (tools/pghoakland/city.py puts them down)
  ffa    the fine arts building: a pale villa round a court · mill_*  the works on Second Avenue · bronze  a figure on a stepped base with a wreath
The ballpark's metres: x along East General Robinson Street, z towards the river, home plate far from both; y 0 the street. python3 tools/pghoakland/city_kit.py      → models/pittsburgh/city.json"""
import base64, gzip, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from pittsburgh_kit import M, P, rgb, SNOW, IRON, GREEN, RED, GOLD
from pghoakland.oakland_kit import R, bx, slope, opening, pane, oct_, Turn, set_in, flood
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


def main():
    keep('bp_seat1', bp_bowl(False, 501), 1550, None, bowl_strings(False)); keep('bp_seat2', bp_bowl(False, 503), 1550, None, bowl_strings(False)); keep('bp_corner', bp_bowl(True, 505), 1550, None, bowl_strings(True)); keep('bp_endx', bp_end('x'), 1550); keep('bp_endz', bp_end('z'), 1550); keep('bp_field', bp_field, 1550, [120, '#cfe2ff', .8], field_strings()); keep('bp_left', bp_left, 1200, None, front_strings()); keep('bp_bay', bp_bay(False), 1100); keep('bp_gate', bp_bay(True), 1100, [18, '#ffcf94', .8]); keep('bp_side1', side(10.5, 14.5, -6), 1100); keep('bp_side2', side(10.5, 31, -7), 1550); keep('bp_cap', cap, 1550, [34, '#ffd29a', 1.0], cap_strings()); keep('bp_board', bp_board, 1550); keep('bp_tower', bp_tower, 1560)
    out = P('models/pittsburgh/city.json'); json.dump({'format': 'street-kit-2', 'note': 'tools/pghoakland/city_kit.py', 'assets': ASSETS, 'strings': STRINGS, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'))
    for n, L in ASSETS.items(): print(f'{n:12}', *[len(base64.b64decode(q['i'])) // 6 for q in L], 'triangles', max(q['n'] for q in L), 'corners')
    print(len(gzip.compress(open(out, 'rb').read(), mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
