"""[hunza treatment, 24 Dec 2026] The things of the road: the rope bridge at Hussaini, about twice life size, with people on it."""
import math
import numpy as np
from silverton.kit import rgb
SPAN, SAG = 292., 14.
WOOD, WOOD_D, ROPE, STONE = ('#e6d2ac', '#f2e2c2', '#d8c096', '#f6ead0', '#ccb088'), '#5b4934', '#2b2621', '#a39684'


def person(m, x, y, z, yaw=0., coat='#7a4a38', legs='#4c4a48', head='#e9e2d2', k=1., arm=0., skirt=False):
    """Someone in October clothes: a long shirt or coat to the knee, a felt cap or a scarf. No face, as all small figures."""
    c, s = math.cos(yaw), math.sin(yaw); w = lambda a, b, d: (x + (a * c + d * s) * k, y + b * k, z + (-a * s + d * c) * k); n = (8, 6, 4)[m.l]
    def cone(a, b, r0, r1, col): m.rod(w(*a), w(*b), r0 * k, r1 * k, n, col)
    for q in (-1, 1): cone((q * .10, 0, .03 * q), (q * .09, .62, 0), .075, .10, legs); m.box(*w(q * .10, 0, -.05), .10 * k, .08 * k, .26 * k, '#2f2a26', yaw)
    cone((0, .42, 0), (0, .95, 0), .25 if skirt else .215, .185, coat); cone((0, .95, 0), (0, 1.42, 0), .185, .20, coat); cone((0, 1.42, 0), (0, 1.50, 0), .20, .07, coat)
    for q in (-1, 1): up = arm if q > 0 else arm * .3; cone((q * .22, 1.40, 0), (q * (.30 + .1 * up), 1.14 + .32 * up, -.06), .065, .06, coat); cone((q * (.30 + .1 * up), 1.14 + .32 * up, -.06), (q * (.27 + .12 * up), .90 + .82 * up, -.13), .055, .045, coat)
    m.ball(*w(0, 1.62, 0), .115 * k, '#b98a68', n, sy=1.15); m.lathe(*w(0, 1.66, 0), [(.128 * k, 0), (.13 * k, .045 * k), (.12 * k, .11 * k), (.001, .125 * k)], n, head)
    if skirt: cone((0, 1.44, .02), (0, 1.74, .03), .15, .10, head)


def bridge(m):
    """Hussaini's bridge: four cables over the gorge, a stair of odd planks with air between them, no two at one height."""
    R = np.random.default_rng(77); L = SPAN / 2; y = lambda x: -SAG * (1 - (x / L) ** 2); step = (1.55, 3.1, 6.2)[m.l]; wide = (.44, .52, .66)[m.l]; x = -L + 1
    while x < L - 1:
        w = 6.0 * R.uniform(.86, 1.06); tilt = R.uniform(-.09, .09); o = R.uniform(-.18, .18); d = step * wide * R.uniform(.7, 1.15); a, b = x - d / 2, x + d / 2; col = rgb(WOOD[R.integers(5)]) * R.uniform(.9, 1.1); h = .13
        if R.random() > .04:
            p = [(a, y(a) - tilt, -w / 2 + o), (b, y(b) - tilt, -w / 2 + o), (b, y(b) + tilt, w / 2 + o), (a, y(a) + tilt, w / 2 + o)]; t = [(q[0], q[1] + h, q[2]) for q in p]; m.quad(t[0], t[3], t[2], t[1], col); m.quad(p[0], p[1], p[2], p[3], col * .55)
            for i in range(4): j = (i + 1) % 4; m.quad(p[i], t[i], t[j], p[j], col * .72, both=True)
        x += step
    seg = (48, 24, 12)[m.l]; X = np.linspace(-L - 3, L + 3, seg + 1); f = lambda q: y(q) if abs(q) <= L else (abs(q) - L) * .10
    for z in (-2.4, -.8, .8, 2.4):
        for a, b in zip(X, X[1:]): m.rod((a, f(a) - .06, z), (b, f(b) - .06, z), .10, .10, (5, 4, 3)[m.l], ROPE)
    g = lambda q: 3.0 + f(q) * .93 if abs(q) <= L else 3.0 - (abs(q) - L) * .8
    for z in (-3.0, 3.0):
        for a, b in zip(X, X[1:]): m.rod((a, g(a), z), (b, g(b), z), .20, .20, (5, 4, 3)[m.l], ROPE)
        for a, b in zip(X, X[1:]): m.rod((a, (f(a) + g(a)) / 2, z * .99), (b, (f(b) + g(b)) / 2, z * .99), .07, .07, 3, '#3a332b')
        for q in np.arange(-L + 2, L, (3.1, 6.2, 12.4)[m.l]): m.rod((q, f(q), z * .80), (q, g(q), z), .06, .06, 3, '#3a332b')
    # race day: small flags in the race's plain colours along both hand ropes, so that the bridge is seen from far down the road
    for z in (-3.05, 3.05):
        for i, q in enumerate(np.arange(-L + 3, L - 2, (2.6, 5.2, 7.8)[m.l])): k = (1, 1.5, 2.)[m.l]; c = ('#e0672a', '#f4f2ec', '#1f7a4c', '#e8b83a', '#1f9fae')[i % 5]; m.quad((q - .85 * k, g(q - .85 * k), z), (q + .85 * k, g(q + .85 * k), z), (q + .1, g(q) - 1.75 * k ** .5, z), (q - .1, g(q) - 1.75 * k ** .5, z), c, both=True)
    for e in (-1, 1):      # its ends: a pier of dry stone, a gate of two trunks and a beam, the cables let into the rock behind
        for k in range(5): m.box(e * (L + 3.2), -7 + 1.42 * k, 0, 7.2 - .25 * k, 1.40, 9.4 - .3 * k, rgb('#8f8475') * (.84 + .06 * ((k * 7) % 4)))
        for z in (-3.2, 3.2): m.rod((e * L, -.2, z), (e * (L + .5), 6.4, z * .94), .30, .22, (9, 7, 5)[m.l], WOOD_D)
        m.rod((e * (L + .42), 5.5, -4.0), (e * (L + .42), 5.6, 4.0), .20, .17, (8, 6, 4)[m.l], '#6b563c'); m.box(e * (L + 4.6), -.9, 0, 3.6, 1.0, 8.0, rgb('#8f8475') * .95)
    for q, z, yaw, coat, head, sk in ((-128, .3, 1.5, '#c8452e', '#efe8d8', 0), (-116, -.5, 1.5, '#d9a23a', '#7a3a22', 1), (-96, -.7, 1.5, '#a8432f', '#efe8d8', 0), (-91, .6, 1.6, '#2f5d6b', '#d9b44a', 1), (-28, .2, -1.6, '#55663a', '#efe8d8', 0), (40, -.4, 1.5, '#7c4a6a', '#e6dcc8', 1), (74, .5, -1.5, '#40464f', '#c9bfae', 0)): person(m, q, y(q) + .12, z, yaw, coat, '#4c4540', head, 2.3, .8, sk)


KIT = {'hz_jhula': bridge}
