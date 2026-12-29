"""What stands in the park: lamps, benches, fences, the chestnut man, the coffee van, bicycles, leaves raked together, a painter, an old racing car in a shed. [monza, 28 Dec 2026]"""
import math
import numpy as np
from .forms import *
LEAF = ['#b8702c', '#c98a34', '#a85c28', '#d8a040', '#8f5a2c', '#b0803a']


@thing('pk_lamp', .5, .5, 620, glow=[13, '#ffcc8c', .9, 4.3])
def lamp(far):
    m = M(1); n = 5 if far else 9; m.lathe(0, 0, 0, [(.20, 0), (.20, .18), (.12, .30), (.10, .75), (.06, .95), (.045, 3.7), (.08, 3.8)], n, GREEN); m.lathe(0, 3.85, 0, [(.10, 0), (.20, .10), (.25, .58), (.24, .60)], n, '#ffe2b0', .95); m.lathe(0, 4.43, 0, [(.32, 0), (.22, .14), (.07, .24), (.03, .42)], n, GREEN)
    if not far: [m.rod((.19 * math.cos(a), 3.92, .19 * math.sin(a)), (.26 * math.cos(a), 4.44, .26 * math.sin(a)), .012, .012, 4, GREEN) for a in np.linspace(0, 4.7, 4)]
    return m
@thing('pk_bench', 1.9, .7, 260, 1)
def bench(far):
    m = M(2)
    for x in (-.75, .75): m.box(x, 0, .10, .07, .42, .44, IRON); m.box(x, .40, .32, .07, .48, .07, IRON)
    for i in range(1 if far else 4): m.box(0, .42, -.06 + .12 * i if not far else .12, 1.9, .045, .10 if not far else .46, WOOD)
    for i in range(1 if far else 3): m.box(0, .56 + .14 * i, .30, 1.9, .10 if not far else .36, .04, WOOD)
    return m
@thing('pk_table', 2.0, 1.8, 300, 1)
def table(far):
    m = M(3); [m.box(0, .72, -.30 + .20 * i, 2.0, .05, .18, tint(WOOD, .95 + .06 * (i % 2))) for i in range(4)]
    for s in (-1, 1): m.box(0, .42, s * .78, 2.0, .05, .28, WOOD); [m.rod((x, 0, s * .72), (x, .72, s * .18), .045, .045, 4, tint(WOOD, .8)) for x in (-.7, .7)]; [m.box(x, .38, 0, .07, .06, 1.6, tint(WOOD, .8)) for x in (-.7, .7)]
    if not far: m.lathe(-.4, .77, -.1, [(.13, 0), (.15, .10), (.13, .12)], 8, '#c8a060'); m.lathe(.2, .77, .1, [(.05, 0), (.05, .20), (.02, .27), (.02, .33)], 7, '#3a5a3a'); [m.lathe(.45 + .16 * i, .77, -.12 + .2 * i, [(.03, 0), (.035, .09)], 6, '#f0e8d8') for i in range(2)]; m.box(-.05, .77, .0, .5, .012, .5, '#d8503c'); m.box(-.05, .783, .0, .5, .004, .16, '#f4ead8')
    return m
@thing('pk_fence', 6.0, .3, 420)
def fence(far):
    """chestnut rails on short posts, as round every Italian park; 6 m"""
    m = M(4)
    for i in range(3): m.lathe(-3 + 2 * i, -.3, 0, [(.075, 0), (.07, 1.35), (.03, 1.40)], 4 if far else 6, tint(WOOD, .86 + .08 * (i % 2)))
    for y, e in ((.92, .02), (.46, -.03)): m.rod((-3, y, .06), (0, y + e, .06), .05, .045, 3 if far else 6, WOOD); m.rod((0, y + e, .06), (3, y, .06), .048, .05, 3 if far else 6, tint(WOOD, 1.1))
    return m
@thing('pk_sign', 1.6, .3, 260, 1)
def sign(far):
    m = M(5); m.box(0, 0, 0, .13, 2.7, .13, tint(WOOD, .8))
    for i, (t, d) in enumerate((('LESMO', -1), ('PARABOLICA', 1), ('SOPRAELEVATA', -1))):
        y = 2.25 - .42 * i; m.box(d * .34, y, -.09, 1.35, .30, .05, '#5a7a4c'); m.quad((d * 1.01, y, -.115), (d * 1.24, y + .15, -.115), (d * 1.01, y + .30, -.115), (d * 1.01, y + .15, -.115), '#5a7a4c', both=True); far or m.text(t, d * .34, y + .08, -.12, .15, '#f4ecd8', wide=1.2)
    return m
@thing('pk_leaves', 2.6, 2.2, 240)
def leaves(far):
    """leaves raked together, the barrow and the rake beside them"""
    m = M(6); m.mound(0, 0, 0, 1.15, .72, LEAF, 9 if far else 16, 3 if far else 6); far or [m.box(1.4 + .13 * i, .02, -.7, .02, .02, .30, '#8c7a58', yaw=.2 * (i - 2)) for i in range(5)]; m.rod((1.6, .05, -.5), (2.2, 1.6, .5), .018, .018, 4, WOOD)
    m.box(-1.9, .38, .2, .75, .34, 1.0, '#3c6a54'); m.lathe(-1.9, .24, -.55, [(.22, -.05), (.24, 0), (.22, .05)], 9, '#26282a', axis=(1, 0, 0)); [m.rod((-1.9 + s * .3, .42, .5), (-1.9 + s * .32, .62, 1.35), .02, .02, 4, WOOD) for s in (-1, 1)]; m.mound(-1.9, .66, .2, .42, .26, LEAF, 7, 2); return m
@thing('pk_logs', 3.4, 1.3, 300)
def logs(far):
    m = M(7); R = m.R; n = 0
    for r in range(4):
        for i in range(7 - r): x = -1.32 + .44 * i + .22 * r; q = float(R.uniform(.85, 1.1)); m.lathe(x, .22 + .37 * r, -.65, [(.21, 0), (.21, 1.3)], 6 if far else 9, tint('#6a5440', q), axis=(0, 0, 1)); m.poly([(x + .20 * math.cos(a), .22 + .37 * r + .20 * math.sin(a)) for a in np.linspace(0, 6.283, 9)[:-1]], -.655, tint('#d0a874', q)); n += 1
    return m
@thing('pk_castagne', 3.4, 2.4, 420, 1, glow=[8, '#ff9a4c', .8, 1.2])
def castagne(far):
    """the chestnut man: a drum over the coals, his umbrella, paper cones"""
    m = M(8); m.lathe(.45, 0, -.35, [(.34, 0), (.36, .75), (.34, .80)], 7 if far else 12, '#3a3c3e'); m.lathe(.45, .70, -.35, [(.355, 0), (.355, .06)], 7 if far else 12, '#ff7a2c', 1.0); m.lathe(.45, .84, -.35, [(.46, 0), (.50, .10), (.48, .11), (.02, .06)], 7 if far else 12, '#26282a'); m.mound(.45, .90, -.35, .38, .13, ['#5a3420', '#6e4228', '#3e2416'], 9, 2)
    for i in range(0 if far else 4): m.box(.14 + .16 * i, .70, -.71, .10, .06, .02, '#ffb050', 1.0)
    m.box(-.75, .86, -.3, 1.2, .06, .7, WOOD); [m.box(-.75 + x, 0, -.3 + z, .06, .86, .06, tint(WOOD, .8)) for x in (-.5, .5) for z in (-.28, .28)]; m.box(-.75, .3, -.64, 1.2, .56, .03, '#8c3a2c'); far or m.text('CALDARROSTE', -.75, .48, -.66, .16, '#f4e4c0', wide=1.08)
    for i in range(5): m.lathe(-1.18 + .21 * i, .92, -.42 + .1 * (i % 2), [(.02, 0), (.07, .20)], 6, '#e8dcc0'); far or m.ball(-1.18 + .21 * i, 1.13, -.42 + .1 * (i % 2), .055, '#5a3420', 5)
    m.rod((-.1, 0, .35), (-.1, 2.75, .35), .03, .03, 6, WOOD); K = 10
    for i in range(K): a, b = 6.2832 * i / K, 6.2832 * (i + 1) / K; P = [(-.1, 2.85, .15), (-.1 + 1.55 * math.cos(a), 2.25, .15 + 1.55 * math.sin(a)), (-.1 + 1.55 * math.cos(b), 2.25, .15 + 1.55 * math.sin(b))]; n = np.cross(np.subtract(P[2], P[0]), np.subtract(P[1], P[0])); n = n / np.linalg.norm(n); c = rgb(('#b8402c', '#f0e2c4')[i % 2]); m.add(P, [n] * 3, c, [0, 2, 1]); m.add(P, [-n] * 3, c * .8, [0, 1, 2], .10)
    m.person(.45, 0, .42, '#6a4a34', '#38342e', hat='#4a4a3e', arm=(.10, 1.02, -.42)); return m
@thing('pk_caffe', 4.2, 3.2, 420, 1, glow=[9, '#ffd49a', .8, 1.9])
def caffe(far):
    """a little three-wheeled van turned into a coffee bar, its flap up, two small tables"""
    m = M(9); C = '#5f9a8c'; m.box(0, .42, .35, 2.1, 1.42, 1.35, C); m.box(0, 1.84, .35, 2.2, .07, 1.45, '#f0e8d4'); m.box(-1.45, .42, .35, .85, 1.18, 1.15, C); m.box(-1.45, 1.60, .35, .80, .06, 1.10, '#f0e8d4'); m.quad((-1.89, 1.02, -.12), (-1.89, 1.02, .84), (-1.84, 1.52, .84), (-1.84, 1.52, -.12), '#30424a', gloss=.7); m.F(-1.78, -1.16, 1.02, 1.5, -.235, '#30424a', 0, .7)
    m.F(-.88, .88, .98, 1.68, -.335, '#ffe0ac', .75); m.box(0, .92, -.52, 1.9, .06, .42, WOOD); m.quad((.95, 1.72, -.34), (-.95, 1.72, -.34), (-.95, 2.12, -1.15), (.95, 2.12, -1.15), '#d8503c', both=True)
    for i in range(0 if far else 5): x = -.95 + .38 * i + .095; m.quad((x + .19, 1.725, -.35), (x, 1.725, -.35), (x, 2.125, -1.16), (x + .19, 2.125, -1.16), '#f4ead6', both=True)
    m.box(.35, .98, -.40, .52, .34, .16, '#c8ccd0', gloss=.6); [m.lathe(-.6 + .15 * i, .98, -.5, [(.035, 0), (.04, .07)], 6, '#f6f0e4') for i in range(4)]; far or m.text('ESPRESSO', 0, .56, -.34, .24, '#f6ecd6', wide=1.7)
    for x, z in ((-1.55, .35), (.72, -.22), (.72, .92)): m.lathe(x, .22, z, [(.02, -.07), (.22, -.07), (.24, 0), (.22, .07), (.02, .07)], 8 if far else 12, '#24262a', axis=(0, 0, 1))
    for x, z in ((1.9, -1.3), (-1.7, -1.6)):
        m.lathe(x, 0, z, [(.20, 0), (.03, .04), (.03, .70), (.32, .72), (.32, .75), (.01, .75)], 6 if far else 10, '#d8d0bc'); far or [m.lathe(x + a, .75, z + b, [(.03, 0), (.035, .06)], 6, '#fff8ea') for a, b in ((-.1, .05), (.12, -.06))]
    m.person(-.1, .45, .1, '#f0e6d2', '#2c2c30', arm=(.24, .72, -.40)); return m
@thing('pk_bikes', 2.4, 1.2, 260, 1)
def bikes(far):
    m = M(10); m.flat = far; [m.box(x, 0, .3, .05, .75, .05, IRON) for x in (-1.0, 0, 1.0)]; m.box(0, .72, .3, 2.1, .05, .05, IRON)
    for i, c in enumerate(('#b83c2c', '#2f6a5c', '#d8b060')): far and i > 1 or m.cycle(-.5 + .5 * i, 0, -.12 + .16 * i, c, 90 + 7 * i)
    return m
@thing('pk_painter', 2.0, 1.6, 320, 1)
def painter(far):
    """an old man paints the wall; on his canvas it stands at sunset"""
    m = M(11); [m.rod((-.35 + a, 0, -.75 + b), (-.35 + a * .2, 1.75, -.55), .022, .018, 4, WOOD) for a, b in ((-.42, 0), (.42, 0), (0, .55))]; m.box(-.35, .86, -.62, 1.0, .05, .08, WOOD)
    m.box(-.35, .92, -.60, 1.08, .78, .035, '#f0e8d8'); z = -.60 + .02      # (he sits behind it: the picture looks back at him and at the rider)
    B = lambda x0, x1, y0, y1, c, g=0: m.quad((-.35 + x0, .92 + y0, z), (-.35 + x1, .92 + y0, z), (-.35 + x1, .92 + y1, z), (-.35 + x0, .92 + y1, z), c, g)
    for i, c in enumerate(('#e88c4c', '#f0a85c', '#f4c47c', '#d89c94')): B(-.50, .50, .36 + .095 * i, .455 + .095 * i, c)
    for i, c in enumerate(('#9a8c7a', '#b0a088', '#8c7e6e')): m.quad((-.85, .96 + .10 * i, z + .002), (.15, .96 + .03 * i, z + .002), (.15, .99 + .05 * i, z + .002), (-.85, 1.06 + .12 * i, z + .002), c)
    for i in range(6): m.ball(-.75 + .17 * i, 1.33 + .02 * (i % 2), z, .07, LEAF[i], 5)
    m.lathe(.15, 0, .15, [(.17, 0), (.17, .44), (.19, .46), (.01, .46)], 7, WOOD); m.person(.15, 0, .15, '#dcd2bc', '#5a5a64', hat='#c8a860', sit=True, yaw=8, arm=(-.06, .98, -.52)); m.box(.85, 0, -.2, .5, .22, .34, '#7a4c30'); return m
@thing('pk_oldcar', 5.2, 3.4, 460, 1, glow=[10, '#ffc98a', .9, 2.6])
def oldcar(far):
    """an old single-seater of nobody's make, blue with a cream band, on trestles in the light of one lamp; a man polishes it"""
    m = M(12); C, B = '#2f6a86', '#f0e4c8'; n = 8 if far else 16; P = [(-2.0, .10, .60), (-1.85, .20, .60), (-1.5, .30, .62), (-.8, .38, .66), (0, .43, .70), (.55, .44, .74), (1.1, .38, .76), (1.7, .22, .74), (2.05, .04, .72)]
    for (x0, r0, y0), (x1, r1, y1) in zip(P, P[1:]):
        for i in range(n):
            a, b = 6.2832 * i / n, 6.2832 * (i + 1) / n; q = lambda x, r, y, t: (x, y + r * math.sin(t), r * 1.08 * math.cos(t)); v = [q(x0, r0, y0, a), q(x1, r1, y1, a), q(x1, r1, y1, b), q(x0, r0, y0, b)]; nn = [(0, math.sin(t), math.cos(t)) for t in (a, a, b, b)]; m.add(v, nn, rgb(B if x0 in (-1.5,) else C), [0, 1, 2, 0, 2, 3], 0, .55)
    m.lathe(-2.02, .60, 0, [(.10, 0), (.02, .03)], 8, '#c8ccd0', axis=(-1, 0, 0)); m.box(.30, 1.02, 0, .85, .10, .56, '#2c2420'); m.box(.62, 1.04, 0, .18, .32, .44, '#6a3c28'); m.quad((-.12, 1.08, -.25), (-.12, 1.08, .25), (.02, 1.30, .2), (.02, 1.30, -.2), '#b8d0d4', .05, .8, both=True); m.ring(.18, 1.16, 0, .15, .014, 10, '#3a2a20', axis=(1, .4, 0))
    for sg in (-1, 1): m.poly([(.95 + .24 * math.cos(a), .74 + .24 * math.sin(a)) for a in np.linspace(0, 6.283, 13)[:-1]], -.415, B) if sg < 0 else None
    far or m.text('7', .95, .60, -.43, .30, '#23262a')
    for x, r in ((-1.25, .33), (1.25, .37)):
        for sg in (-1, 1):
            m.lathe(x, r, sg * .74, [(r - .07, -.08), (r, -.06), (r, .06), (r - .07, .08)], 9 if far else 16, '#24262a', axis=(0, 0, 1)); m.lathe(x, r, sg * .74, [(.02, sg * .05), (r - .08, sg * .03)], 9 if far else 16, '#a8acb0', axis=(0, 0, 1)); m.rod((x, r, 0), (x, r, sg * .70), .025, .025, 4, '#8c9298')
    m.rod((-.6, .62, -.46), (1.9, .56, -.50), .045, .045, 6, '#c0b8a8'); m.person(-.55, 0, -1.02, '#5a6a80', '#3a4048', hat='#8c8070', yaw=196, arm=(.12, 1.0, -.44)); m.box(2.9, 0, .9, .9, .85, .6, '#8a4a34'); m.box(2.9, .85, .9, 1.0, .05, .7, WOOD); m.lathe(2.7, .9, .8, [(.10, 0), (.10, .22), (.03, .30)], 8, '#3c6a54'); return m
@thing('pk_easel2', .1, .1, 1)
def _none(far): m = M(1); m.box(0, 0, 0, .01, .01, .01, WOOD); return m
del THINGS['pk_easel2'], REACH['pk_easel2'], FOOT['pk_easel2'], SIZE['pk_easel2']
@thing('pk_marshal', 1.8, 1.4, 380, 1)
def marshal(far):
    """a marshal's post, shut for the season: a low concrete wall, a small roof, a lamp board that is dark"""
    m = M(13); m.box(0, 0, 0, 2.2, 1.05, .16, '#b8b0a0'); m.box(-1.02, 0, .7, .16, 1.05, 1.4, '#a8a090'); m.box(1.02, 0, .7, .16, 1.05, 1.4, '#a8a090'); [m.box(x, 1.05, z, .06, 1.35, .06, '#8c9298') for x in (-1.0, 1.0) for z in (0, 1.35)]; m.box(0, 2.40, .68, 2.5, .08, 1.75, '#4a7a5c'); m.box(-1.0, 1.45, -.10, .5, .7, .07, '#23262a'); m.box(.6, .3, -.09, .5, .5, .02, '#e8a83c'); far or m.text('14', .6, .40, -.105, .28, '#23262a'); return m
@thing('pk_tyres', 3.0, 1.0, 300)
def tyres(far):
    m = M(14); [m.lathe(-1.05 + .70 * i, 0, 0, [(.34, 0), (.34, .22 * 4), (.18, .22 * 4), (.16, .7)], 7 if far else 11, tint('#2a2c30', 1 + .12 * (i % 2))) for i in range(4)]; m.box(0, .28, -.36, 2.8, .34, .04, '#c83c34'); [m.box(-1.05 + .70 * i, .28, -.375, .35, .34, .03, '#f2ece0') for i in range(4)]; return m
@thing('pk_kids', 3.0, 1.6, 300, 1)
def kids(far):
    """two children and a dog in a heap of leaves, leaves in the air"""
    m = M(15); m.mound(0, 0, .2, 1.3, .55, LEAF, 9 if far else 17, 3 if far else 5, 5); m.person(-.5, .22, .1, '#d8503c', '#3c5a80', hat='#f0c050', k=.72, yaw=-14, arm=(.42, 1.7, -.1)); m.person(.62, .16, .0, '#e8b040', '#5a4a6a', k=.62, yaw=24, arm=(.40, 1.72, -.05)); R = m.R
    for i in range(0 if far else 26): x, y, z, a = R.uniform(-1.3, 1.3), R.uniform(.9, 2.3), R.uniform(-.6, .8), R.uniform(0, 6); m.quad((x, y, z), (x + .09 * math.cos(a), y + .03, z + .09 * math.sin(a)), (x + .10 * math.cos(a) - .05 * math.sin(a), y + .09, z + .1), (x - .05 * math.sin(a), y + .06, z + .05), LEAF[i % 6], .05, both=True)
    return m
@thing('pk_accordion', 2.0, 1.2, 340, 1)
def accordion(far):
    m = M(16); m.lathe(0, 0, .1, [(.16, 0), (.16, .44), (.18, .46), (.01, .46)], 7, '#a85c3c'); m.person(0, 0, .1, '#2f4a44', '#4a4038', hat='#3a2e28', sit=True, yaw=-10, arm=(.36, .84, -.34)); [m.box(-.22 + .055 * i, .70, -.42, .035, .34, .22, '#c83c34' if i % 2 else '#f0e4cc') for i in range(8)]; m.box(-.30, .68, -.42, .10, .40, .26, '#7a1f24', gloss=.5); m.box(.26, .68, -.42, .10, .40, .26, '#7a1f24', gloss=.5); m.box(.9, 0, -.4, .5, .12, .34, '#5a3a28'); return m
@thing('pk_floor', 9.0, 7.0, 380)
def floor_(far):
    """a round of pale gravel for whoever stops here"""
    m = M(17); n = 9 if far else 18; C = ['#c0ac88', '#b6a27e', '#c8b490']
    for i in range(n): a, b = 6.2832 * i / n, 6.2832 * (i + 1) / n; r = lambda t: 4.4 + .3 * math.sin(3 * t + 1); P = [(0, .05, 0), (r(a) * math.cos(a), .02, .78 * r(a) * math.sin(a)), (r(b) * math.cos(b), .02, .78 * r(b) * math.sin(b))]; m.add(P, [(0, 1, 0)] * 3, rgb(C[i % 3]), [0, 2, 1])
    return m
