"""What stands along the street: desert palms, lamps, planters with cactus, a marshal's post, flags. [lasvegas, 28 Dec 2026]"""
import math
import numpy as np
from .forms import *


def _crown(m, y, n, L, droop, far, cols, w=.55, up=.9, seed=3):
    R = np.random.default_rng(seed)
    for i in range(n):
        a = 2.399963 * i; e = up - (up + droop) * (i / n) ** .8; u = np.array((math.cos(a), 0, math.sin(a))); t = np.array((-u[2], 0, u[0])); p = np.array((0, y, 0)) + u * .15; l = L * R.uniform(.88, 1.1); k = 2 if far else 4; c = cols[i % len(cols)]
        for j in range(k):
            s = l / k; e2 = e - .42 * (j + 1) * 4 / k * .6; d = u * math.cos(e2) + np.array((0, math.sin(e2), 0)); q = p + d * s; w0, w1 = (w * (.55 + .45 * math.sin(math.pi * min(1, f + .22))) * (1 - .75 * max(0, f - .55) / .45) for f in (j / k, (j + 1) / k)); nn = np.cross(t, d) * .35
            for sg in (-1, 1): m.quad(p, p + t * sg * w0 - nn * w0, q + t * sg * w1 - nn * w1, q, tint(c, (.86 if sg > 0 else 1.04) * (1 - .10 * j)), both=True)
            p = q
@thing('tr_fan', 1.2, 1.2, 760)
def fan_palm(far):
    """the tall thin palm of the desert towns: a small round head, a skirt of dry leaves"""
    m = M(5); H = 14.5; m.lathe(0, 0, 0, [(.42, 0), (.27, .8), (.21, 6), (.19, H)], 5 if far else 8, '#8a7258'); _crown(m, H + .1, 13 if far else 26, 2.7, 1.0, far, ['#5f7a3c', '#6f8a46', '#54703a'], .62)
    m.lathe(0, H - 2.0, 0, [(.24, 0), (.62, .5), (.7, 1.6), (.3, 2.1)], 5 if far else 8, '#a08a5c'); return m
@thing('tr_date', 1.6, 1.6, 760)
def date_palm(far):
    """a date palm with a string of lights wound round its trunk"""
    m = M(6); H = 8.2; m.lathe(0, 0, 0, [(.5, 0), (.4, .5), (.36, H - .8), (.52, H - .1), (.4, H + .2)], 6 if far else 9, '#7a5f44'); _crown(m, H, 16 if far else 34, 4.3, .75, far, ['#6a8648', '#7a9650', '#5c7a40'], .5, 1.15, 9)
    m.bulbs([(.44 * math.cos(a), .5 + (H - 1.6) * a / 56.5, .44 * math.sin(a)) for a in np.linspace(0, 56.5, 100)], '#ffdc9c', .62, .055, GLIMMER, 0, .37, .9); return m
@thing('st_lamp', .5, .5, 700, glow=[17, '#ffd2a0', .9, 8.6])
def lamp(far):
    m = M(7); m.lathe(0, 0, 0, [(.24, 0), (.24, .5), (.10, .9), (.075, 8.2)], 5 if far else 8, '#3a3440')
    for s in (-1, 1): m.box(s * .75, 8.2, 0, 1.5, .09, .09, '#3a3440'); m.lathe(s * 1.35, 7.75, 0, [(.02, 0), (.30, .08), (.34, .3), (.10, .5)], 6 if far else 10, '#ffe2b4', .95)
    m.lathe(0, 8.2, 0, [(.10, 0), (.16, .25), (.03, .8)], 6, '#3a3440'); return m
@thing('gd_cactus', 2.6, 1.3, 260, 1)
def cactus(far):
    """a long planter with cactus and agave"""
    m = M(8); m.box(0, 0, 0, 2.6, .62, 1.2, '#c8a488'); m.box(0, .5, 0, 2.4, .14, 1.0, '#8a6a50')
    for x, h, r in ((-.7, 1.9, .20), (.15, 1.25, .17), (-.25, .8, .14)): m.lathe(x, .6, .05, [(r * .8, 0), (r, .2), (r, h - .2), (r * .55, h - .04), (.01, h)], 5 if far else 8, '#5c8258')
    for s in (-1, 1): m.lathe(-.7 + s * .42, 1.35, .05, [(.10, 0), (.12, .1), (.12, .62), (.01, .74)], 5 if far else 7, '#658c5e'); m.box(-.7 + s * .22, 1.36, .05, .44, .18, .18, '#5c8258')
    for i in range(6 if far else 11): a = i * 6.283 / (6 if far else 11); u, v = math.cos(a), math.sin(a); m.quad((.85 - v * .07, .64, u * .07), (.85 + v * .07, .64, -u * .07), (.85 + u * .55, 1.02, v * .5), (.85 + u * .56, 1.03, v * .51), ['#7a9c84', '#8cae92'][i % 2], both=True)
    return m
