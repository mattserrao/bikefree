"""Km 7.8 to 17.8: the forge, Medusa's garden, the sleeping Titan, Atlas, the rock that Zeus split; then, over the clouds, the ruined temple and the columns that grow whole again."""
import math, random
from olympus import plan, way as W
from olympus.place import off_road


def look_at(m, right, m2, right2=0.):
    """the compass way from a place beside the road to another"""
    (a, b), (c, d) = W.at(m, right), W.at(m2, right2); x0, y0 = W.xy(a, b); x1, y1 = W.xy(c, d); return math.degrees(math.atan2(x1 - x0, y1 - y0))


def SPOTS():
    """the rocks that go with things in the kit: name → (model, metre, metres right, which way it looks, over the road)"""
    A, C, Fo = plan.ATLAS, plan.CLEFT, plan.FORGE
    return {'forge': (lambda K: K.sidirourgeio(None), Fo + 14, 27, look_at(Fo + 14, 27, Fo - 60), -.7), 'atlas': (lambda K: K.atlas(None), A, -9.8, W.head(A) + 90, -.15), 'schisma_l': (lambda K: K.cleft(None, 1), C, 5.7, W.head(C), -2.4), 'schisma_r': (lambda K: K.cleft(None, -1), C, -5.7, W.head(C), -2.4)}


def apply(S, api):
    G = api['G']; R = random.Random(77); put = G.put; I = G.items; y = lambda m, d=0.: round(W.ele(m) + d, 2)
    I.append(off_road('sidirourgeio', plan.FORGE + 14, 27, look_at(plan.FORGE + 14, 27, plan.FORGE - 60), y=y(plan.FORGE + 14, -.7))); G.bare.append([plan.FORGE + 10, 18, 18]); [put('pyr', m, sd, 6.8, gap=.1, scale=1.2) for m in (8230, 8290, 8350) for sd in ('left', 'right')]; [put('kionas2', m, 'left', 9.5, rot=R.uniform(0, 90)) for m in (8560, 8900)]
    for m, sd, l in ((8620, 'right', 10), (8700, 'left', 11), (8790, 'right', 9), (8880, 'right', 14), (8960, 'left', 10), (9010, 'right', 17), (9120, 'left', 14), (9290, 'left', 9), (9430, 'left', 12), (10560, 'right', 13), (10690, 'right', 10), (10880, 'right', 11), (11040, 'left', 13), (11190, 'right', 12), (11260, 'left', 11), (11960, 'right', 11), (12090, 'right', 15), (12300, 'left', 10), (12420, 'left', 14), (12820, 'right', 10), (12870, 'right', 12), (13130, 'left', 10), (13180, 'left', 13), (12990, 'left', 12), (13060, 'right', 13), (13250, 'right', 10), (13420, 'left', 11)): put(f'keravnos{R.randrange(3)}', m, sd, l, rot=R.uniform(0, 360), scale=R.uniform(.9, 1.25), up=-.2)      # pines that lightning struck
    for m, sd in ((12760, 'left'), (12850, 'left'), (12945, 'right'), (13035, 'right'), (13110, 'right'), (13210, 'left')): put('kionas2', m, sd, 9.6, rot=R.uniform(0, 90), scale=1.15)      # stumps of the gods' road, thrown down
    # Medusa's garden: men of stone all over the bare ground, more of them the nearer to her
    a, b = plan.GARDEN; n = 0
    for i in range(260):
        m = a + (b - a) * R.random() ** .75; sd = R.choice(('left', 'right')); l = 6.9 + 17 * R.random() ** 1.7
        if n < 92 and put(f'polemistis{R.randrange(4)}', m, sd, l, face='along', rot=R.uniform(-50, 50), gap=1.4, scale=R.uniform(.98, 1.12), up=-.05): n += 1
    I.append(off_road('gorgo', plan.GORGO, 33, look_at(plan.GORGO, 33, plan.GORGO - 210), y=y(plan.GORGO, -.8), scale=1.9))
    I.append(off_road('atlas', plan.ATLAS, -9.8, W.head(plan.ATLAS) + 90, y=y(plan.ATLAS, -.15)))
    for a_, s in (('schisma_l', 5.7), ('schisma_r', -5.7)): I.append(off_road(a_, plan.CLEFT, s, W.head(plan.CLEFT), y=y(plan.CLEFT, -2.4)))
    # the temple over the clouds
    I.append(off_road('ereipio', plan.TEMPLE, -60, look_at(plan.TEMPLE, -60, plan.TEMPLE - 46), y=y(plan.TEMPLE, -.75))); G.bare.append([plan.TEMPLE, -58, 24]); [put('kionas2', m, 'left', 11, rot=R.uniform(0, 90)) for m in (15730, 15850)]
    # the old road of the gods: stumps first, then whole columns, then fire on them
    for k, m in enumerate(range(14080, 17800, 62)):
        if 15640 < m < 15900: continue
        u = (m - 14080) / 3700; [put('kionas0' if R.random() < u else 'kionas1' if R.random() < .4 + u else 'kionas2', m + R.uniform(-4, 4), sd, 8.3, rot=R.uniform(-4, 4) if u > .5 else R.uniform(0, 90)) for sd in ('left', 'right') if R.random() < .35 + .65 * u]
