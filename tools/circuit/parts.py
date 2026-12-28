"""Parts of a race circuit for any route: a grandstand and its seats, a pit garage with what is in it, a start gantry, a marshal's post, a wall of tyres, a light mast, crowd places for bowl-crowd.js. Each draws on a model m of the kits' kind (tools/pittsburgh_kit.py M or its children), in metres:
a front looks along -z and stands at z 0. Colours are given; no names, teams or sponsors here. [lasvegas, 28 Dec 2026, after monaco's]
    from circuit import parts;  parts.stand(m, far, seats=('#c83c34', '#f2ece0'));  P = parts.seats(random.Random(1))"""
import base64, json, math
import numpy as np
from paris.street_kit import tint
W, ROWS, STEP, RISE = 12.0, 9, .86, .46      # one stand's width, its rows, their depth and rise


def stand(m, far, seats=('#c83c34', '#f2ece0'), frame='#8c9298', roof='#f2ece0', back='#c83c34', high=True):
    """a covered stand, 12 m wide, 9 rows; any number stand side by side"""
    D = ROWS * STEP; H = 1.3 + ROWS * RISE
    if far: m.quad((W / 2, .9, 0), (-W / 2, .9, 0), (-W / 2, H, D), (W / 2, H, D), seats[0])
    else:
        for r in range(ROWS): y, z = 1.3 + RISE * r - .42, STEP * r; m.box(0, y, z + STEP / 2, W, .1, STEP, frame); m.box(0, y + .1, z + STEP * .72, W - .3, .34, .3, seats[r % 2 if r else 0]); m.F(-W / 2, W / 2, y - RISE + .1, y, z, tint(frame, .8))
    m.box(0, 0, -.1, W, 1.5, .14, back); m.quad((-W / 2, 0, D + .3), (W / 2, 0, D + .3), (W / 2, H + 1.6, D + .3), (-W / 2, H + 1.6, D + .3), back); m.F(-W / 2, W / 2, H - .3, H + 1.6, D + .28, tint(back, .8))
    for s in (-1, 1): x = s * W / 2; m.quad((x, 0, 0), (x, 0, D + .3), (x, H, D + .3), (x, .9, 0), tint(back, .7), both=True)
    if high:
        T = H + 4.2; m.quad((W / 2, T - .9, 1.2), (-W / 2, T - .9, 1.2), (-W / 2, T, D + 1), (W / 2, T, D + 1), roof); m.quad((-W / 2, T - 1.05, 1.2), (W / 2, T - 1.05, 1.2), (W / 2, T - .15, D + 1), (-W / 2, T - .15, D + 1), '#d8c4a8', .16); m.box(0, T - 1.15, 1.15, W, .42, .12, back)
        for x in (-W / 2 + .2, W / 2 - .2): m.box(x, H, D + .5, .2, T - H, .2, frame)
def seats(R, n=20): return [(-W / 2 + .4 + (W - .8) * (i + .5) / n + R.uniform(-.08, .08), 1.3 + RISE * r, STEP * r + .42, r) for r in range(ROWS) for i in range(n) if R.random() < .93]
def pit(m, far, k=0, wall='#f2ece0', trim='#c83c34', floor='#5a5e64', kit=('#e8743c', '#46b8b0', '#4a6cb0', '#d8a83c')):
    """a garage 9 m wide, filled: a bicycle on its stand, wheels on the wall, a bench of tools, crates; a balcony and windows over it"""
    w, H, D = 9.0, 4.0, 7.0; c = kit[k % len(kit)]; [m.box(s * (w / 2 - .25), 0, .2, .5, H, .5, wall) for s in (-1, 1)]; m.quad((w / 2, .03, 0), (-w / 2, .03, 0), (-w / 2, .03, D), (w / 2, .03, D), floor, .06); m.F(-w / 2, w / 2, 0, H, D, '#b8b2a8', .22); m.F(-w / 2 + .3, w / 2 - .3, 2.9, 3.4, D - .02, c, .4)
    for s in (-1, 1):
        x = s * (w / 2 - .02); a, b = (0, D)[::-s]; m.quad((x, 0, a), (x, 0, b), (x, H, b), (x, H, a), '#5c6474', .12, both=True)
        i_ = x - s * .03; W = lambda z0, z1, y0, y1, col, g=.16, d=0: m.quad(*[(i_ - s * d, y, z) for y, z in ((y0, z0), (y0, z1), (y1, z1), (y1, z0))], col, g, both=True)      # (a side wall is what a rider sees most of: a broad band of the team's colour, jerseys on pegs, wheels, a lit board)
        W(.3, D, 0, 1.15, c, .14); W(.3, D, 1.15, 1.24, '#f4ead8', .3); W(.6, 2.5, 2.35, 3.45, '#ffe2ae', .8, .02)
        for j in range(5): z = 3.0 + .72 * j; q = kit[(k + j) % 4]; W(z, z + .44, 1.75, 2.35, q, .22, .04); W(z - .14, z + .58, 2.15, 2.35, q, .22, .04)
        for j in range(0 if far else 2): [m.box(i_ - s * .10, 1.02 + .33 * math.sin(a), 1.1 + .85 * j + .33 * math.cos(a), .06, .10, .10, '#1f2226') for a in np.linspace(0, 5.76, 12)]
    m.quad((-w / 2, H, 0), (w / 2, H, 0), (w / 2, H, D), (-w / 2, H, D), '#ffeccc', .5); m.box(0, H, -.1, w, .7, 1.0, trim); m.F(-w / 2, w / 2, H + .7, H + 5.2, .3, wall, .05); m.box(0, H + .7, -.75, w, .9, .08, tint(wall, .9)); m.box(0, H + 5.2, .1, w, .4, 1.6, trim)
    for x in (-3, 0, 3): m.F(x - 1.2, x + 1.2, H + 1.1, H + 3.9, .24, '#ffe0b0' if (x + k) % 2 else '#4a5a66', .6 if (x + k) % 2 else 0, .4)
    m.box(-2.8, 0, 5.6, 2.4, .95, 1.0, '#4a4e56'); m.box(-2.8, .95, 5.7, 2.2, .3, .6, c, .2)
    if far: return
    for i in range(4): m.lathe(1.2 + .85 * i, 1.75, D - .14, [(.30, -.03), (.36, -.03), (.36, .03), (.30, .03)], 12, '#24262a', axis='z') if False else [m.box(1.2 + .85 * i + .33 * math.cos(a), 1.75 + .33 * math.sin(a) - .04, D - .12, .10, .10, .06, '#24262a') for a in np.linspace(0, 5.76, 12)]
    for s in (-1, 1): [m.box(.4 + s * .52 + .33 * math.cos(a), 1.0 + .33 * math.sin(a) - .03, 3.0, .11, .08, .05, '#1f2124') for a in np.linspace(0, 5.76, 12)]
    for a, b in (((-.12, 1.0), (.2, 1.52)), ((.2, 1.52), (.78, 1.52)), ((.78, 1.52), (.92, 1.0)), ((.4, 1.05), (.78, 1.5)), ((.4, 1.05), (.2, 1.6)), ((-.12, 1.0), (.4, 1.05))): x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; m.box(x, y - .03, 3.0, abs(b[0] - a[0]) + .05, max(.05, abs(b[1] - a[1])), .05, c)
    m.box(.4, 0, 3.0, .08, 1.0, .08, '#8c9298'); m.box(.4, 0, 3.0, .7, .06, .7, '#8c9298'); [m.box(2.6 + .7 * (i % 2), .62 * (i // 2), 4.9 + .1 * i, .66, .6, .6, kit[(k + i) % 4]) for i in range(4)]
def gantry(m, far, w=13.6, h=6.6, body='#2c2450', trim='#ff9a3c'):
    """a frame over the start line; the words are the route's own business"""
    for s in (-1, 1): x = s * w / 2; [m.box(x + a, 0, b, .16, h + 1.8, .16, '#8c9298') for a in (-.4, .4) for b in (-.4, .4)]; None if far else [m.box(x, .6 + .9 * i, 0, .96, .08, .96, '#9ca2a8') for i in range(int(h))]
    m.box(0, h, 0, w + 1.2, 1.9, .9, body); m.box(0, h - .14, 0, w + 1.3, .16, 1.0, trim, .5); m.box(0, h + 1.9, 0, w + 1.3, .16, 1.0, trim, .5)
def post(m, far, col='#e8743c'):
    """a marshal's stand: a platform with a roof, a fire extinguisher, the marshal in overalls with a flag"""
    m.box(0, 0, 0, 1.7, .5, 1.3, '#c8ccd0'); [m.box(a, .5, b, .06, 2.3, .06, '#8c9298') for a in (-.8, .8) for b in (-.6, .6)]; m.box(0, 2.8, 0, 1.9, .1, 1.5, col); m.box(0, .5, -.62, 1.7, .9, .05, col); m.lathe(.6, .5, .3, [(.09, 0), (.1, .1), (.1, .5), (.03, .6)], 6, '#c8202c')
    m.lathe(-.25, .5, .05, [(.13, 0), (.15, .8), (.2, 1.3), (.09, 1.45)], 6, '#f07828'); m.ball(-.25, 2.1, .05, .12, '#b98262', 6); m.lathe(-.25, 2.12, .05, [(.13, 0), (.12, .08), (.02, .13)], 6, '#f2ece0'); m.box(-.55, 1.7, -.3, .05, .05, .8, '#f07828'); m.box(-.55, 1.45, -.85, .04, 1.1, .04, '#d8d4c8'); m.quad((-.55, 2.55, -.85), (-1.25, 2.5, -.8), (-1.25, 2.0, -.8), (-.55, 2.05, -.85), '#f0c83c', both=True)
def tyres(m, far, cols=('#c83c34', '#f2ece0')):
    """three stacks of tyres behind a painted band"""
    for i in range(3): m.lathe(-1.0 + i, 0, 0, [(.46, 0), (.46, 1.1), (.24, 1.1), (.22, .9)], 6 if far else 10, '#24262a')
    m.box(0, .3, -.48, 3.0, .5, .06, cols[0]); [m.box(x, .3, -.5, .5, .5, .06, cols[1]) for x in (-1.0, 0, 1.0)]
def mast(m, far, h=14):
    m.lathe(0, 0, 0, [(.24, 0), (.12, h)], 5 if far else 7, '#8c9298'); m.box(0, h - .2, 0, 3.0, .12, .2, '#8c9298'); [m.box(-1.15 + .77 * i, h, -.15, .62, .44, .22, '#fff4e0', .95) for i in range(4)]


def crowd_file(path, places, middle, note):
    """everyone's place -> the file bowl-crowd.js reads. places: [(x east, z south, y, yaw as atan2(front east, front south), how far back 0-1)], all from `middle` (x, z)"""
    Q = np.array([(x - middle[0], y, z - middle[1], a, r) for x, z, y, a, r in places]); Q = Q[np.lexsort((Q[:, 0] // 24, Q[:, 2] // 24))]; s = min(40, int(32000 / np.abs(Q[:, :3]).max())); assert s >= 12, 'too far from its middle'      # (sixteen bits: a wide lap gets a coarser step, or its places wrap round)
    q = np.c_[np.round(Q[:, :3] * s), np.round(Q[:, 3] / np.pi * 8192), np.round(Q[:, 4] * 255)].astype(np.int32); d = np.diff(q, axis=0, prepend=0).astype(np.int16)
    json.dump({'format': 'bikefree-crowd-places-1', 'note': note, 'n': len(q), 's': s, 'q': base64.b64encode(d.T.tobytes()).decode(), 'flags': []}, open(path, 'w'), separators=(',', ':')); return len(q)
