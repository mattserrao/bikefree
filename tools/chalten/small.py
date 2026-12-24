"""[chalten treatment, 24 Dec 2026] The small things of the road: the old ranch's shearing shed, its pens and bales, poles for horses, a gate, a stone shelter with a bench at a look-out, a climbers' camp, packs and ropes, a jetty, the village's sign."""
import math
import numpy as np
from silverton.kit import rgb
from paine.kit import blob, tube, fence, whaleback, reeds
from chalten.houses import KIT as HOUSES, letters, TIN, tinwall, gable
WOOD, OLD, DARK, STONE = '#8a7258', '#8f8577', '#4a3c31', '#8d867c'


def shed(m):
    """The shearing shed: long, of silver iron gone rusty, its doors open on the light inside, a loading ramp, a small wing with a stove pipe."""
    L, W, H = 24, 11, 3.6; m.box(0, -.8, W / 2, L, 1.0, W, '#7d766c'); tinwall(m, -L / 2, L / 2, 0, .1, H, '#9a968c', ((-7.6, -3.6, 3.1), (5.2, 8.8, 3.0))); tinwall(m, -L / 2, L / 2, W, .1, H, '#8f8b82')
    for s in (-1, 1): gable(m, s * L / 2, 0, W, .1, H, 2.3, '#99948a', s); m.roof(-L / 2 - .5, L / 2 + .5, *((-.6, W / 2) if s < 0 else (W + .6, W / 2)), H - .15, H + 2.35, '#8f4a35' if s < 0 else '#86503c', .9)
    for x, w in ((-5.6, 4.0), (7.0, 3.6)): m.box(x, .15, 1.6, w - .1, 2.9, .1, '#f2c583', glow=.75); [m.box(x + s * (w / 2 + .9), .15, -.12, 1.7, 2.9, .09, '#7a4a35') for s in (-1, 1)]
    for x in (-1.5, 1.2): m.box(x, 1.5, -.05, 1.1, 1.0, .08, '#f2c583', glow=.75); m.box(x, 1.5, -.10, .06, 1.0, .05, '#e6e0d2'); m.box(x, 1.38, -.08, 1.3, .1, .14, '#e6e0d2')
    m.quad((-7.4, -.35, -5.2), (-7.4, .2, 0), (-3.8, .2, 0), (-3.8, -.35, -5.2), WOOD, both=True); [m.box(-7.4 + 3.6 * s, .1, -2.6, .08, .9, 5.0, OLD) for s in (0, 1)]
    m.box(-15, -.5, 5, 6, 3.4, 7, '#b0a58e'); m.roof(-18.3, -12, 1.1, 5, 2.8, 4.1, '#8a5a45', .9); m.roof(-18.3, -12, 8.9, 5, 2.8, 4.1, '#8a5a45', .9); m.box(-15, 1.0, 1.45, 1.1, 1.0, .08, '#f2c583', glow=.75); tube(m, (-16.6, 3.4, 5), (-16.6, 5.4, 5), .14, .14, '#55504a')
    letters(m, 'ESQUILA', 0, 3.62, -.82, .62, '#efe6d0', DARK)
    for i, (x, y, z) in enumerate(((10.4, 0, -1.7), (11.6, 0, -1.4), (11.0, 1.0, -1.6), (12.8, 0, -1.9))): m.box(x, y, z, 1.1, 1.0, .95, ('#d9cfb8', '#cfc4ab')[i % 2], yaw=.1 * i); m.box(x, y + .45, z, 1.14, .08, .99, '#7d6b52', yaw=.1 * i)      # (bales of wool)


def pens(m):
    """Sheep pens of split poles, two yards and a race between them, their gates open."""
    def rail(a, b):
        n = max(1, round(math.dist(a, b) / 2.6))
        for i in range(n + 1): t = i / n; m.box(a[0] + (b[0] - a[0]) * t, -.5, a[1] + (b[1] - a[1]) * t, .17, 1.85, .17, OLD, yaw=i)
        for y in ((.25, .62, .99) if m.l < 2 else (.5, .95)): tube(m, (a[0], y, a[1]), (b[0], y + .03, b[1]), .055, .05, WOOD, 5)
    for p in (((-11, 0), (-3, 0)), ((-.5, 0), (11, 0)), ((11, 0), (11, 11)), ((11, 11), (-11, 11)), ((-11, 11), (-11, 0)), ((0, 2.5), (0, 11)), ((1.8, 0), (1.8, 6)), ((-3, 0), (-4.8, -2.0))): rail(*p)


def corral(m):
    """A palenque: two posts and a pole, saddles on it, where the gauchos tie their horses."""
    for x in (-2.4, 2.4): tube(m, (x, -.6, 0), (x + .05, 1.35, 0), .13, .11, OLD, 8)
    tube(m, (-2.9, 1.25, 0), (2.9, 1.32, 0), .09, .08, WOOD, 7)
    for x, c in ((-1.2, '#5b3524'), (.7, '#6d4430')): blob(m, x, 1.44, 0, .34, .16, .30, c, 12, 7); blob(m, x, 1.56, .05, .26, .08, .24, '#d9cdb6', 10, 6); [tube(m, (x, 1.36, s * .28), (x, .78, s * .40), .035, .03, c, 5) for s in (-1, 1)]; [m.box(x, .62, s * .42, .16, .16, .05, '#7b7d7e') for s in (-1, 1)]


def gate(m):
    """A ranch's gate: two trunks and a beam, on its plank the outline of the mountain, the leaves standing open."""
    for s in (-1, 1): tube(m, (s * 3.4, -.6, 0), (s * 3.35, 4.4, 0), .19, .16, WOOD, 8); tube(m, (s * 3.4, -.3, 0), (s * 4.5, 1.5, 0), .09, .08, DARK, 6)
    tube(m, (-4.1, 4.25, 0), (4.1, 4.35, 0), .16, .15, WOOD, 8); m.box(0, 3.3, 0, 3.6, .55, .07, '#a58a66'); [m.box(x, 3.85, 0, .03, .45, .03, DARK) for x in (-1.5, 1.5)]; ridge(m, 0, 3.83, -.05, 2.6, .42, '#5a4636')
    for s in (-1, 1): [m.box(s * 3.35, y, 1.55, .06, .11, 3.0, OLD) for y in (.35, .7, 1.05)]; m.box(s * 3.35, .2, 3.0, .08, 1.1, .1, DARK)


RIDGE = ((-1, 0), (-.9, .42), (-.84, .40), (-.76, .05), (-.62, .10), (-.52, .45), (-.45, .16), (-.36, .60), (-.27, .22), (-.14, .72), (-.02, 1), (.08, .96), (.18, .55), (.26, .20), (.40, .48), (.50, .18), (.64, .34), (.78, .08), (1, 0))
def ridge(m, x, y, z, w, h, col):
    """The mountain's outline cut from a board, w wide and h high."""
    for (a, p), (b, q) in zip(RIDGE, RIDGE[1:]): m.quad((x - a * w / 2, y, z), (x - a * w / 2, y + p * h, z), (x - b * w / 2, y + q * h, z), (x - b * w / 2, y, z), col, both=True)


def shelter(m):
    """A look-out: a low half ring of dry stone against the wind, a bench inside it, a slate that names the summits."""
    R = np.random.default_rng(3); n = (17, 11, 7)[m.l]
    for c in range((3, 2, 1)[m.l]):
        for i in range(n): a = math.pi * (.02 + .96 * (i + .5 * (c % 2)) / n); r = 3.6; k = R.uniform(.85, 1.15); blob(m, r * math.cos(a), .1 + c * .32 * (1 if m.l < 2 else 1), r * math.sin(a) * .8, 3.6 * math.pi / n * .56 * k, .24 if m.l == 0 else .34, .30, ('#8d867c', '#7c766d', '#9b9388')[(i + c) % 3], 8, 5, -a + 1.57, .05, i, .06)
    m.box(0, .02, 1.5, 3.4, .42, .5, STONE); m.box(0, .44, 1.5, 3.7, .08, .62, WOOD); m.box(0, -.4, -1.5, 1.6, 1.2, .4, STONE); m.quad((-1.1, .78, -1.85), (-1.1, 1.12, -1.2), (1.1, 1.12, -1.2), (1.1, .78, -1.85), '#4d5358', both=True); m.box(0, .72, -1.5, 2.2, .07, .7, '#6a6f73')


def tent(m, x, z, yaw, col):
    c, s = math.cos(yaw), math.sin(yaw)
    def f(u, v): a = u * math.tau; k = math.cos(v * math.pi / 2) ** .62; p, q = 1.55 * math.cos(a) * k, 1.15 * math.sin(a) * k; return (x + p * c + q * s, -.05 + 1.22 * math.sin(v * math.pi / 2) ** .85, z - p * s + q * c)
    m.solid(f, 20, 8, col, .05, 2); m.box(x + 1.38 * c * .84, .05, z - 1.38 * s * .84, .08, .62, .55, '#3d3a3a', yaw=yaw)
def camp(m):
    """A climbers' camp waking up: four small tents, a line with a rope and a jacket on it, packs, a stove."""
    for x, z, y, c in ((-4.2, .5, .4, '#e07a2c'), (.2, 2.8, -.3, '#e2b53a'), (4.2, .2, .9, '#4d8fae'), (7.6, 3.4, .1, '#c2452f')): tent(m, x, z, y, c)
    for x in (-1.9, 2.2): tube(m, (x, -.4, -1.5), (x, 1.75, -1.5), .05, .04, OLD, 6)
    tube(m, (-1.9, 1.7, -1.5), (2.2, 1.7, -1.5), .012, .012, '#d8d2c4', 4); m.box(-.7, .95, -1.5, .62, .72, .05, '#3f7f8a'); m.box(.5, 1.1, -1.5, .5, .58, .05, '#d2513a'); pack(m, -2.4, -2.6, '#c9a233'); pack(m, 2.6, -2.2, '#a8372b'); m.lathe(0, 0, -2.6, [(.01, 0), (.13, 0), (.13, .16), (.01, .17)], 9, '#b9bcbd')
def pack(m, x, z, col, y=0.):
    """A rucksack set down on its foot: a deep square body, its lid, a front pocket, a rolled mat strapped under the lid, two straps."""
    c = rgb(col); m.box(x, y, z, .44, .62, .27, c); blob(m, x, y + .62, z, .22, .10, .15, c * .85, 9, 5); m.box(x, y + .08, z - .17, .30, .30, .09, c * 1.12); m.box(x, y + .66, z - .01, .40, .09, .26, DARK); tube(m, (x - .27, y + .80, z), (x + .27, y + .80, z), .075, .075, '#7f8a8c', 7); [m.box(x + q * .13, y + .06, z - .145, .035, .58, .02, DARK) for q in (-1, 1)]
def coil(m, x, y, z, col, r=.23):
    """A climbing rope, coiled long and hung up, its middle whipped."""
    n = (14, 8, 5)[m.l]
    for k, q in enumerate((1., .82, 1.12) if m.l == 0 else (1.,)): P = [(x + .45 * r * q * math.cos(t) + .012 * k, y - r * .5 + 1.25 * r * q * math.sin(t), z - .02 * k) for t in np.linspace(0, math.tau, n + 1)]; [tube(m, p, w, .024, .024, col, 5) for p, w in zip(P, P[1:])]
    m.box(x, y + r * .15, z, r * 1.0, .10, .10, rgb(col) * .8)
def gear(m):
    """What stands before a gear shop at seven in the morning: a bench, packs, ropes, two ice axes, boots."""
    m.box(0, .42, 0, 2.6, .07, .44, WOOD); [m.box(s * 1.1, -.2, 0, .08, .64, .38, DARK) for s in (-1, 1)]; pack(m, -1.75, -.1, '#c8432f'); pack(m, .85, 0, '#3b6f93', .49); pack(m, 1.85, .05, '#d49a2c'); coil(m, -.35, .74, -.02, '#d6572f'); coil(m, .20, .72, .04, '#4f9d8d', .20)
    for x in (-2.3, -2.42): tube(m, (x, 0, .1), (x + .1, .78, .3), .02, .018, '#6d7276', 5); tube(m, (x - .12, .76, .3), (x + .28, .80, .3), .025, .012, '#9a9ea1', 5)
    for x in (-.75, -.60): blob(m, x, .56, -.06, .06, .07, .13, '#6b4a2f', 8, 5)


def jetty(m):
    """A short jetty of planks with a red rowing boat beside it."""
    for i in range((22, 11, 5)[m.l]): q = 22 / (22, 11, 5)[m.l]; m.box(0, .75, -(i + .5) * .8 * q, 1.9, .07, .74 * q, ('#9a8468', '#8d785d', '#a58e70')[i % 3])
    for i in range(6):
        for s in (-1, 1): tube(m, (s * .95, -2.4, -1 - i * 3.2), (s * .95, 1.35, -1 - i * 3.2), .10, .09, OLD, 6)
    def hull(u, v): t = u * math.tau; k = abs(math.cos(t)); return (2.6 + .78 * math.sin(t) * (.45 + .55 * v) * (1 - .30 * k ** 6), .02 + .62 * v + .18 * k ** 4 * v, -13 + 2.5 * math.cos(t) * (.80 + .20 * v))
    m.solid(hull, 24, 5, '#b8402c', .03); [m.box(2.6, .56, z, 1.2, .05, .26, '#c9ab7e') for z in (-14.2, -13, -11.8)]


def sign(m):
    """The village's sign: three trunks, a long board with the mountain cut out over it, and its name."""
    for x in (-3.2, 0, 3.2): tube(m, (x, -.8, .1), (x, 2.9 if x else 2.6, .1), .17, .14, WOOD, 9)
    m.box(0, 1.15, 0, 7.4, 1.25, .16, '#7a5b40'); m.box(0, 2.40, 0, 7.6, .10, .26, '#5a4231'); ridge(m, 0, 2.48, -.06, 6.6, 1.35, '#6b4d37'); ridge(m, 0, 2.48, .04, 6.6, 1.35, '#4d382a'); letters(m, 'EL CHALTÉN', 0, 1.50, -.10, .62, '#f4ead2'); [blob(m, x, .02, -.2, .55, .34, .38, STONE, 9, 6, x, .06, i, .1) for i, x in enumerate((-3.6, -2.6, -.5, .6, 2.7, 3.7))]


def windmill(m):
    """A ranch's windpump: an iron lattice, a wheel of blades, its red vane, the round tank it fills."""
    G = '#7f8386'; H = 9.2; at = lambda s, t, y: (s * (1.15 - .95 * y / H), y, t * (1.15 - .95 * y / H)); r = (.05, .06, .10)[m.l]
    for s in (-1, 1):
        for t in (-1, 1): tube(m, at(s, t, -.4), at(s, t, H), r, r * .7, G, 5)
    Y = [.4, 2.6, 4.6, 6.4, 7.9, H]
    if m.l < 2:
        for y, w in zip(Y, Y[1:]):
            for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): tube(m, at(*a, w), at(*b, w), .025, .025, G, 4); m.l == 0 and tube(m, at(*a, y), at(*b, w), .018, .018, G, 4)
    c = (0, H + .55, -.45); n = (18, 12, 8)[m.l]
    for i in range(n):
        a, b = math.tau * i / n, math.tau * (i + .62) / n; q = lambda r_, g, z: (c[0] + r_ * math.cos(g), c[1] + r_ * math.sin(g), c[2] + z); m.quad(q(.45, a, 0), q(1.55, a, -.06), q(1.55, b, .10), q(.45, b, .08), ('#b9bdbd', '#a3a8a9')[i % 2], both=True)
    tube(m, (0, H + .55, -.5), (0, H + .55, 1.3), .05, .04, G, 5); m.quad((0, H + .15, 1.1), (0, H + 1.05, 1.3), (0, H + 1.05, 2.5), (0, H + .15, 2.3), '#b03a2a', both=True); m.lathe(3.6, -.3, .4, [(.01, 0), (1.5, 0), (1.5, 1.05), (1.38, 1.05), (1.36, .85), (.01, .85)], (18, 12, 8)[m.l], '#8d8a83')


def pickets(m):
    """Six metres of a low garden fence, its boards pale and a little uneven."""
    n = (22, 11, 5)[m.l]
    for i in range(n): m.box(-3 + 6 * (i + .5) / n, -.25, 0, .15 * 22 / n * .62, 1.05 + .06 * math.sin(i * 2.7), .035, ('#ddd3bd', '#cfc4ac', '#d8cdb6')[i % 3])
    [m.box(0, y, .05, 6.05, .07, .05, '#b9ad95') for y in (.18, .58)]


def flamingos(m):
    """Nine flamingos in the shallows, some feeding, some with their necks up."""
    R = np.random.default_rng(8)
    for i in range((9, 9, 7)[m.l]):
        x, z, t = R.uniform(-6, 6), R.uniform(-3.4, 3.4), R.uniform(0, 6.28); c, s = math.cos(t), math.sin(t); w = lambda a, y, b=0.: (x + a * c + b * s, y, z - a * s + b * c); P, L = ('#e58f8a', '#eaa7a0', '#dd7d78')[i % 3], '#d98d86'
        for q in (-1, 1): tube(m, w(.02 * q, -.7, .05 * q), w(0, .78, .05 * q), .022, .022, L, 5)
        blob(m, *w(0, .98), .34, .19, .18, P, 10, 7, t); blob(m, *w(-.30, .96), .13, .08, .08, '#2c2426' if i % 3 == 0 else P, 7, 5, t); up = i % 2; N = [(.26, 1.05), (.44, 1.30), (.38, 1.58), (.46, 1.74), (.60, 1.68)] if up else [(.26, 1.02), (.50, 1.05), (.60, .72), (.52, .36), (.44, .16)]
        [tube(m, w(a, y), w(b, v), .045, .038, P, 6) for (a, y), (b, v) in zip(N, N[1:])]; a, y = N[-1]; blob(m, *w(a, y), .075, .06, .055, P, 7, 5, t); tube(m, w(a + .05, y), w(a + (.17 if up else .05), y - .10), .03, .008, '#2c2426', 5)


KIT = {'ch_flamencos': flamingos, 'ch_cerco': pickets, 'ch_molino': windmill, 'ch_alambrado': fence, 'ch_rock': whaleback(1, 9.5, 2.9, 5.2), 'ch_rockb': whaleback(2.6, 6.2, 2.3, 3.9), 'ch_juncos': reeds, 'ch_galpon': shed, 'ch_corrales': pens, 'ch_palenque': corral, 'ch_porton': gate, 'ch_reparo': shelter, 'ch_carpas': camp, 'ch_mochilas': gear, 'ch_cartel': sign, **HOUSES}
