"""Monaco's shop fronts: each bay a trade of its own, with a painted room behind the glass, goods standing out of it, its name over the door and a sign on an iron arm. Trades, not firms: no real shop's name. A front looks along -z. [monaco polish, 28 Dec 2026]"""
from . import art
from .forms import *
from .forms import tint, rgb
# name, the frame's colour, the awning's two, the room's colour, the lettering's
TRADES = {'cafe': ('CAFÉ', '#1f4a3c', ('#1f5a48', '#f3e6c8'), '#e0a860', '#f3e6c8'), 'cakes': ('PÂTISSERIE', '#8a3a4c', ('#e8a0b0', '#f7f0e4'), '#f0cda0', '#f7e6c8'), 'mode': ('MODE', '#24282c', ('#24282c', '#e8e2d2'), '#e8d0b4', '#f7f5f0'), 'velo': ('CYCLES', '#1e4f7a', ('#2f6fa8', '#f7f5f0'), '#d8b47c', '#f0c83c'),
          'fleurs': ('FLEURS', '#3f6a4c', ('#8fb88a', '#f7f5f0'), '#e8d8a8', '#f7f5f0'), 'livres': ('LIBRAIRIE', '#6a2a24', ('#a8383a', '#f0dcb0'), '#d8a868', '#f0c878'), 'glaces': ('GLACES', '#2f8fa0', ('#58b8c4', '#f7f5f0'), '#f4dcc0', '#f7f5f0'), 'montres': ('HORLOGER', '#3a2c4a', ('#4a3a60', '#e2c070'), '#c89a5c', '#e2c070')}
ORDER = list(TRADES)


def bay(m, x, w, kind, far, base=.32, top=3.25):
    """one bay w wide with its middle at x: from the plinth to the board with its name"""
    t, frame, (c0, c1), room, ink = TRADES[kind]; a, b = x - w / 2 + .10, x + w / 2 - .10; R = m.R; Z = -.055; g = R.uniform(.55, .8)
    if far: m.F(a, b, base, top, Z, tint(room, .95), g * .8); m.F(a, b, top, top + .52, -.12, frame); return
    m.F(a, b, 0, base, -.10, tint(frame, .85)); m.F(a, b, base, top, Z, tint(room, .80), g * .62)      # the room: its back wall brighter, floor and ceiling drawn in
    q = (b - a) * .14; m.F(a + q, b - q, base + .42, top - .36, Z - .006, room, g); [m.quad((x1, base, Z - .008), (x0, base, Z - .008), (x0 + q * s0, base + .42, Z - .008), (x1 - q * s1, base + .42, Z - .008), '#7a5a3e', g * .35) for x0, x1, s0, s1 in ((a, b, 1, 1),)]
    for i in range(2): px = x + (-.24 + .48 * i) * w; m.box(px, top - .62, Z - .16, .02, .60, .02, '#3a3230'); m.lathe(px, top - .82, Z - .17, [(.17, 0), (.05, .20)], 8, '#fff0cc', .95)
    F = lambda x0, x1, y0, y1, c, e=.02, k=.45: m.F(x0, x1, y0, y1, Z - e, c)
    L, Rr = a + q * .7, b - q * .7; W = Rr - L; Y = base + .10
    if kind == 'cafe':
        F(L, Rr, 1.9, 1.95, '#5a3a26', .03); [F(L + W * (i + .2) / 11, L + W * (i + .2) / 11 + .10, 1.95, 1.95 + .22 + .12 * ((i * 7) % 3) / 2, ['#3f7a4c', '#c8803a', '#8a2a2a', '#e8d8a0'][i % 4], .035) for i in range(11)]; m.box(x, base, Z - .20, W * .9, .95, .22, '#6a3a24'); m.box(x, base + .95, Z - .22, W * .94, .06, .30, '#e8dcc4'); m.lathe(x - W * .28, base + 1.01, Z - .22, [(.12, 0), (.14, .34), (.03, .42)], 9, '#c9ced1', 0, .8)
        [m.lathe(x + W * (.05 + .13 * i), base + 1.01, Z - .24, [(.045, 0), (.065, .09)], 7, WHITE_) for i in range(3)]
    elif kind == 'cakes':
        for k, y in enumerate((.95, 1.55, 2.12)):
            m.box(x, y, Z - .12, W * .94, .035, .24, '#f7efe0')
            for i in range(6): px = L + W * (i + .5) / 6; c = ['#f0a8b8', '#f7efe0', '#8a5236', '#e8c05a', '#a8d0a0'][(i + 2 * k) % 5]; m.lathe(px, y + .035, Z - .14, [(.115, 0), (.12, .13), (.09, .16), (.02, .17)] if (i + k) % 3 else [(.14, 0), (.10, .10), (.06, .20), (.01, .30)], 8, c); m.ball(px, y + .23, Z - .14, .035, '#d8303c', 5)
    elif kind == 'mode':
        for i, c in enumerate((['#c8202c', '#f0c83c', '#2f8f9c'], ['#24508a', '#f7f5f0', '#e0709a'])[R.integers(2)]):
            px = L + W * (i + .5) / 3; m.lathe(px, base + .02, Z - .20, [(.02, 0), (.02, .55)], 5, '#8a7a5c'); m.lathe(px, base + .50, Z - .20, [(.27, 0), (.16, .52), (.11, .72), (.18, 1.02), (.16, 1.12), (.05, 1.20)], 9, c); m.ball(px, base + 1.80, Z - .20, .085, '#e8d0b0', 7); m.lathe(px, base + 1.84, Z - .20, [(.22, 0), (.09, .02), (.085, .10), (.01, .11)], 9, tint(c, .8))
    elif kind == 'velo':
        S_ = art.rider(0, 0, 1.25, RED_, RED_)[:12]; [m.add([(x - u, base + .16 + v, Z - .12) for u, v in (tr if (tr[1][0] - tr[0][0]) * (tr[2][1] - tr[0][1]) - (tr[1][1] - tr[0][1]) * (tr[2][0] - tr[0][0]) < 0 else [tr[0], tr[2], tr[1]])][::-1], [(0, 0, -1)] * 3, rgb(c), [0, 1, 2]) for sh, c in S_ for poly in art.parts(sh.simplify(.01)) for tr in [list(q_.exterior.coords)[:3] for q_ in art.cdt(poly).geoms]]
        [(m.lathe(px, 2.35, Z - .10, [(.30, 0), (.34, .02), (.34, .05), (.30, .07)], 16, '#24272a', axis=(0, 0, 1))) for px in (x - W * .3, x + W * .3)]; F(x - .35, x + .35, 2.1, 2.65, '#f0c83c', .03)
    elif kind == 'fleurs':
        for k, (y, z) in enumerate(((base, -.42), (base + .42, -.24), (base + .84, -.10))):
            m.box(x, y - .02, Z + z + .12, W * .95, .04 if k else .02, .24, '#8a6a48')
            for i in range(5): px = L + W * (i + .5) / 5; c = ['#d8303c', '#f0b83a', '#e8709a', '#f7f5f0', '#8a5ab0'][(i * 2 + k) % 5]; m.lathe(px, y, Z + z + .10, [(.09, 0), (.13, .22)], 7, '#9aa8ac'); mound(m, px, y + .34, Z + z + .10, .17, 6, core=False); flowers(m, px, y + .34, Z + z + .10, .17, 7, [c], .085, low=0, lite=True)
    elif kind == 'livres':
        for y in (base + .30, base + .85, base + 1.40, base + 1.95):
            F(L, Rr, y - .05, y, '#5a3a22', .05); u = L + .03
            while u < Rr - .10: d = R.uniform(.035, .075); F(u, u + d, y, y + R.uniform(.26, .40), ['#a8383a', '#2f5a7a', '#c89a3c', '#3f6a4c', '#e8dcc0', '#6a3a5a'][R.integers(6)], .03); u += d + .008
        m.box(x, base, Z - .22, W * .5, .42, .26, '#7a4a2c'); [m.box(x - W * .16 + .22 * i, base + .42, Z - .24, .17, .24, .03, c) for i, c in enumerate(('#c8202c', '#f0c83c', '#2f8fa8', '#f7f5f0'))]
    elif kind == 'glaces':
        m.box(x, base, Z - .24, W * .94, .86, .30, '#f7f5f0'); [m.lathe(L + W * (i + .5) / 7, base + .86, Z - .26, [(.12, 0), (.13, .05), (.09, .13), (.02, .17)], 8, ['#f0a8b8', '#a8d8b8', '#8a5236', '#f7e8b0', '#e0705a', '#c8a8d8', '#f7f5f0'][i]) for i in range(7)]; m.lathe(x, 1.62, Z - .14, [(.01, 0), (.22, .62)], 10, '#e2a63c'); [m.ball(x + e, 2.34 + f, Z - .14, .19, c, 8) for e, f, c in ((-.11, 0, '#f0a8b8'), (.12, 0, '#f7efe0'), (0, .19, '#c8303c'))]
    else:
        for i in range(8): px = L + W * (i % 4 + .5) / 4; y = 2.2 if i < 4 else 1.35; r = .17 + .05 * ((i * 3) % 3); m.lathe(px, y, Z - .06, [(r, 0), (r, .05), (.01, .055)], 14, '#e2b85a', 0, .5, axis=(0, 0, -1)); m.lathe(px, y, Z - .115, [(r * .82, 0), (.01, .004)], 14, '#fbf4e0', axis=(0, 0, -1)); m.box(px, y, Z - .13, .018, r * .62, .01, '#24272a'); m.box(px + r * .22, y - .009, Z - .13, r * .44, .018, .01, '#24272a')
        m.box(x, base, Z - .22, W * .9, .52, .28, '#4a3a60'); [m.box(L + W * (i + .5) / 6, base + .52, Z - .22, .12, .10, .12, '#e2c070', gloss=.6) for i in range(6)]
    # the frame, a door at one side, the board with the name, the sign on its arm
    n = 3; [m.box(a + (b - a) * i / n, base, Z - .10, .07 if 0 < i < n else .12, top - base, .09, frame) for i in range(n + 1)]; m.box(x, top - .42, Z - .10, b - a, .055, .08, frame); m.box(x, base - .04, Z - .16, b - a, .08, .22, frame)
    d = 1 if R.random() < .5 else -1; hx = a + (b - a) * (.5 + d * (.5 - .5 / n)) - (b - a) / n * .34 * d; m.box(hx, 1.15, Z - .17, .04, .42, .05, '#e2b85a', gloss=.7)
    H = .52; L_ = b - a; board(m, [(art.box(0, 0, L_, H), frame), (art.box(0, 0, L_, .035), ink), (art.box(0, H - .035, L_, H), ink), (art.fit(t, L_, H, 'round' if kind in ('cafe', 'glaces', 'velo') else 'poster', .52, track=.10), ink)], L_, H, b, top, -.20, step=9); m.box(x, top, -.10, L_, H, .19, frame)
    s = b - .12; m.box(s, 2.98, -.52, .035, .035, .86, '#24282c'); m.lathe(s, 2.55, -.78, [(.24, 0), (.24, .06)], 14, frame, 0, .2, axis=(1, 0, 0)); [m.lathe(s + e, 2.55, -.78, [(.19, 0), (.01, .003)], 14, ink, .3, axis=(math.copysign(1, e), 0, 0)) for e in (-.004, .064)]
def awn(m, x, w, kind, far, y=3.86):
    c0, c1 = TRADES[kind][2]; awning(m, x, y + .30, w * .94, far, c0, c1, 1.55, .50)
