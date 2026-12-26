"""What lies and stands beside the road: Yaiza's white street, the wine pits and the bodega, the frozen sea with its chapel, the camels' stop, El Golfo's wall, lagoon and houses, boards."""
import random
from timanfaya import plan, stretches as M, way as W
KIT = 'models/timanfaya/street.json'
WIDE = {'casa0': 9.5, 'casa1': 12, 'casa2': 8, 'casa3': 14, 'casa4': 10, 'casa5': 11, 'casa6': 7.5, 'casa7': 13, 'casona0': 15, 'casona1': 12, 'casa_l0': 9.5, 'casa_l1': 14, 'casa_l2': 10, 'casa_l3': 7.5, 'casa_l4': 13}
SQUARE = (690, 772)      # the church square, on the right


def street(I, a, b, side, lat, names, rg, skip=(), wall=True, gap=(.4, 1.6), back=0):
    """houses wall to wall along the road, garden walls in the gaps"""
    m, i = a, 0
    while m < b:
        if any(p <= m <= q for p, q in skip): m += 1; continue
        n = names[i % len(names)]; i += 1; w = WIDE[n]
        if any(p < m + w and m < q for p, q in skip): m = max(q for p, q in skip if p < m + w and m < q) + 1; continue
        I.append({'asset': n, 'atM': round(m + w / 2, 1), 'side': side, 'lat': round(lat + rg.choice((0, 0, .5, 1.1)) + back, 2), 'up': -.05}); m += w + rg.uniform(*gap)
        if wall and rg.random() < .42:
            for k in range(rg.choice((1, 1, 2))):
                if m + 6 > b or any(p < m + 6 and m < q for p, q in skip): break
                I.append({'asset': rg.choice(('tapia_b', 'tapia_b', 'tapia_p', 'porton', 'tapia')), 'atM': round(m + 3, 1), 'side': side, 'lat': lat + .5}); m += 6.1


def apply(S, api):
    END, R = api['END'], random.Random(1730); I = []; T = lambda n, m, s, l, **k: I.append({'asset': n, 'atM': m, 'side': s, 'lat': l, **k})
    S['lavaSea'] = {'seed': 7, 'zones': [{'fromM': 4980, 'toM': 5400, 'wallM': [.5, 2.0], 'outM': 110, 'thick': .8, 'torn': .5}, {'fromM': 5400, 'toM': 6260, 'wallM': [1.4, 5.2], 'outM': 130, 'thick': 1.0, 'torn': .8}, {'fromM': 6260, 'toM': 7200, 'wallM': [.8, 3.8], 'outM': 120, 'thick': .9, 'torn': .65},
        {'fromM': 11330, 'toM': 12500, 'wallM': [0, 1.3], 'outM': 80, 'thick': .45, 'torn': .4}, {'fromM': 14480, 'toM': 14900, 'side': 'left', 'wallM': [0, 1.2], 'outM': 60, 'thick': .7, 'torn': .5}, {'fromM': 15300, 'toM': 17200, 'wallM': [0, 1.0], 'outM': 90, 'thick': .35, 'torn': .5}, {'fromM': 17200, 'toM': 18330, 'side': 'right', 'wallM': [.2, 2.4], 'outM': 90, 'thick': .55, 'torn': .7}, {'fromM': 18520, 'toM': 19780, 'side': 'right', 'wallM': [.2, 2.4], 'outM': 90, 'thick': .55, 'torn': .7}],
        'gaps': [[5880, 6010, 'right'], [6560, 6680, 'left'], [18120, 18440, 'right']]}
    FARMS = []
    pista = lambda m, s, far_, a=6.4: [T('pista', m, s, round(a + 4.7 * k, 2), rot=90) for k in range(int((far_ - a) / 4.7) + 1)]      # (a track that leaves the road)
    S['winePits'] = {'leaf': '#22381a', 'leaf2': '#40561f', 'fields': [{'fromM': a, 'toM': b, 'side': s, 'fromLat': 8.2, 'toLat': o} for a, b, s, o in ((1700, 4860, 'left', 300), (1700, 4860, 'right', 270))], 'gaps': [[M.BODEGA - 34, M.BODEGA + 40, 'left', 48], [2290, 2330, 'right', 34], [3660, 4330, 'right', 62], [3728, 3764, 'left', 130], [2522, 2578, 'left', 36], [2967, 3023, 'right', 36], [4537, 4593, 'right', 36], [4140, 4180, 'left', 30]], 'windDeg': 40, 'seed': 3}
    # Yaiza
    A = ['casa3', 'casa0', 'casona0', 'casa6', 'casa1', 'casa4', 'casa2', 'casa7', 'casa5']; B = ['casa7', 'casa4', 'casa1', 'casa5', 'casona1', 'casa2', 'casa0', 'casa3', 'casa6']
    street(I, 16, 214, 'left', 15.5, A, R); street(I, 10, 214, 'right', 15.5, B, R); street(I, 236, 1190, 'left', 8.3, B[3:] + B[:3], R); street(I, 236, 1190, 'right', 8.3, A[2:] + A[:2], R, skip=[(SQUARE[0] - 2, SQUARE[1] + 2)])
    for a, b, s, l in ((240, 1100, 'left', 24), (240, 640, 'right', 25), (800, 1120, 'right', 25)): street(I, a, b, s, l, A if s == 'left' else B, R, wall=False, gap=(5, 16))
    n0 = len(I); street(I, 1230, 1560, 'left', 13, ['casa5', 'casa2', 'casa7'], R, gap=(16, 34)); street(I, 1240, 1600, 'right', 12, ['casa6', 'casa3', 'casa0'], R, gap=(18, 36))
    HOUSES = [(q['atM'], q['side']) for q in I[n0:]]
    for a, b, sides in ((228, 684, ('left', 'right')), (684, 780, ('left', 'right')), (780, 1194, ('left', 'right')), (13792, 14424, ('right',)), (13850, 14340, ('left',))):
        for sd in sides: [T('acera', a + 3 + 6 * k, sd, 3.62, foot=False, y=round(W.ele(a + 3 + 6 * k) - .02, 3), lean=round((W.ele(a + 6 + 6 * k) - W.ele(a + 6 * k)) / 6 * (1 if sd == 'right' else -1), 4)) for k in range(int((b - a) / 6))]
    for i in range(8):
        for j in range(3): T('plaza', SQUARE[0] + 6 + 10 * i, 'right', 13.4 + 10 * j, foot=False, y=round(W.ele(731) - .06, 2)) if SQUARE[0] + 6 + 10 * i < SQUARE[1] + 4 else None
    T('iglesia', 731, 'right', 37); T('fuente', 731, 'right', 21, foot=False); [T(n, m, 'right', l, face='along', rot=r) for n, m, l, r in (('casona1', 692, 24, 180), ('casa4', 772, 26, 0), ('casa1', 773, 40, 0), ('casa7', 690, 41, 180))]
    for m, l, r in ((716, 17, 0), (746, 17, 0), (716, 27, 180), (746, 27, 180)): T('banco', m, 'right', l, rot=r)
    for m in range(250, 1190, 46): T('farol', m, 'left' if (m // 46) % 2 else 'right', 5.6)
    for m, l in ((706, 13), (756, 13), (706, 30), (756, 30)): T('farol', m, 'right', l)
    for k, m in enumerate(range(262, 1180, 31)): T(('macetas', 'aloe', 'macetas', 'banco', 'buganvilla', 'gato')[k % 6], m, 'right' if k % 2 else 'left', 6.9)
    for m, s, l in ((722, 'right', 32), (740, 'right', 32), (1262, 'right', 9), (1420, 'left', 9), (1530, 'right', 10)): T('cardon' if m < 800 else 'agave', m, s, l)
    for m, s, l in ((1300, 'left', 10), (1375, 'right', 11), (1480, 'left', 11), (1600, 'right', 10), (1650, 'left', 10)): T('chumbera', m, s, l, scale=1.3)
    # the cactus garden behind Yaiza, its white mill
    T('molino', 1668, 'right', 19, rot=-34)
    for i in range(3):
        for k, m in enumerate(range(1252, 1246 + 7 * 64, 7)):
            for s in ('left', 'right'):
                l = 9.4 + 5.2 * i + R.uniform(-.8, .8); q = ('cardon', 'chumbera', 'aloe', 'agave', 'cardon', 'aloe', 'chumbera', 'aloe', 'macetas')[(k * 2 + i * 5 + (s == 'left')) % 9]
                if q != 'macetas' and not (s == 'right' and 1652 < m < 1686) and not any(a - 9 < m < a + 9 and s == s2 for a, s2 in HOUSES): T(q, m + R.uniform(-2, 2), s, l, rot=R.randint(0, 359), scale=round(R.uniform(1.1, 2.0) if q in ('cardon', 'chumbera') else R.uniform(.9, 1.3), 2))
    T('drago', 640, 'left', 19, scale=1.2); T('drago', 1215, 'right', 13, scale=1.35)
    # La Geria
    b = M.BODEGA; T('bodega', b, 'left', 19); [T(n, b + d, 'left', l, rot=r) for n, d, l, r in (('barriles', -10, 15, 10), ('barriles', -13.5, 14, 30), ('tinaja', 7.5, 15.5, 0), ('prensa', 17, 13.5, 20), ('carreta', -21, 12, 70), ('cesto', -18.5, 9.5, 0), ('mesas', 11, 10.8, 0), ('macetas', 3.4, 16.6, 0), ('macetas', -3.4, 16.6, 0), ('burro', -25, 11.5, 80))]
    T('casa3', 2310, 'right', 19); T('casa5', 4160, 'left', 17); T('drago', 2296, 'right', 15, scale=1.1); T('barriles', 2321, 'right', 14); T('tinaja', 4170, 'left', 13)
    for m, s, l in ((2050, 'left', 12.4), (2620, 'right', 11.8), (3000, 'left', 12.6), (3620, 'right', 12), (4420, 'right', 12.6)): T('vendimia', m, s, l, rot=R.randint(-40, 40)); T('cesto', m + 3, s, 7.4)
    # two white farms among the vines, palms at their doors
    for m, s, n1, n2, k in ((2545, 'left', 'casona1', 'casa6', 1), (2990, 'right', 'casa7', 'casona0', 2), (4560, 'right', 'casa3', 'casa2', 3)):
        T(n1, m, s, 17); T(n2, m + 17, s, 20); T('arco', m - 12, s, 12.5); pista(m - 12, s, 24); T('tapia_b', m - 16.2, s, 12.5); T('tapia', m - 7.8, s, 12.5); T('barriles', m + 6, s, 13); T('tinaja', m - 4, s, 14); T('macetas', m + 1, s, 14.5); T('cardon', m + 27, s, 13, scale=1.4); T('mesas', m + 12, s, 11.5); FARMS.append((m, s))
    T('carreta', 3790, 'left', 9.6, rot=80); T('burro', 3793.5, 'left', 9.4, rot=80)
    # the other way to plant a vine here: straight walls of loose stone, a white farm at the end of its track; a track to a house on the left
    for i in range(9):
        lat = 9.6 + 5.6 * i
        for k in range(int((4326 - 3664) / 6.05)):
            m = 3664 + 6.05 * k + 1.6 * (i % 2)
            if 3752 < m < 3778 and i < 9 or R.random() < .03: continue
            T('zanja', round(m, 1), 'right', round(lat + .5 * R.uniform(-1, 1), 2), rot=180 + R.randint(-3, 3))
    for n, m, l, r in (('casa3', 3765, 76, 0), ('casa2', 3783, 79, 0), ('casa_l0', 3747, 78, 0), ('casa5', 3746, -88, 0), ('casa6', 3762, -92, 0)): T(n, m, 'right' if l > 0 else 'left', abs(l), rot=r)
    for s, m0 in (('right', 3765), ('left', 3746)): T('arco', m0, s, 13); pista(m0, s, 72 if s == 'right' else 82); T('tapia_b', m0 - 6.6, s, 13.2); T('tapia', m0 + 6.6, s, 13.2); T('cardon', m0 - 11, s, 12.6, scale=1.5); T('drago', m0 + 13, s, 15 if s == 'left' else 70, scale=1.2)
    for m, s, l in ((3700, 'right', 12.6), (3850, 'right', 18.2), (4010, 'right', 12.7), (4120, 'right', 23.6)): T('vendimia', m, s, l, rot=R.randint(-40, 40)); T('cesto', m + 3, s, l + .3)
    T('burro', 3802, 'right', 12.6, rot=70); T('carreta', 3798, 'right', 12.6, rot=70)
    # the park's gate, the chapel in the black, its lizard
    for s in ('left', 'right'): T('hierro', M.LAVA - 14, s, 7.6, rot=0, foot=False, scale=1.3); T('hierro', M.UP + 420, s, 7.8, foot=False, scale=1.3)
    T('ermita', 5962, 'right', 23, up=.25); T('agave', 5940, 'right', 12); T('banco', 5975, 'right', 13.5)
    # the camels' stop
    c = 8180; T('cartel_camello', c, 'right', 9.4, rot=20); T('sillas', c + 9, 'right', 11.5); T('sillas', c + 13, 'right', 13.5, rot=30); [T('guia', c + d, 'right', l, rot=r) for d, l, r in ((5, 10.5, 40), (16, 11, -30))]; [T('valla', c + 6 * k, 'right', 8.2) for k in range(-1, 6)]
    S['camelTrain'] = [{'path': [[8170, 21], [8250, 17], [8360, 15], [8480, 14.5], [8600, 15], [8720, 16.5], [8840, 15], [8960, 15.5], [9080, 17], [9200, 21]], 'count': 16, 'gapM': 4.8, 'atM': .30, 'mps': .8, 'riders': .8, 'scale': 1.3}]
    # the lake's crabs
    T('cangrejo', 10758, 'left', 8.0, scale=1.6, foot=False); T('cangrejo', 10812, 'left', 7.7, scale=1.3, rot=80, foot=False)
    # the salt of Janubio: its pans, its two mills, a look-out on the road above
    q = plan.SALT; S['saltPans'] = [{'at': [round(float(v), 7) for v in plan.ll(*q['c'])], 'headDeg': q['head'], 'halfU': q['half'][0] - 4, 'halfV': q['half'][1] - 4, 'y': q['level'], 'cellM': [16, 11.5], 'cones': 190, 'heaps': [[-60, -118, 7], [-42, -119, 5], [-74, -120, 4.5]], 'seed': 5}]
    T('molino', 12352, 'left', 44, rot=40, scale=.9); T('faro', 12628, 'left', 34, rot=-20); [T('valla', 11930 + 6 * k, 'left', 7.2) for k in range(9)]; T('banco', 11950, 'left', 8.4, rot=180)
    pista(1684, 'right', 40); pista(8206, 'right', 16); pista(12322, 'left', 38)
    # the round house on the hot hill
    pista(15701, 'right', 26)
    T('islote', 15725, 'right', 27)
    # El Golfo: the look-out, the red wall, the houses by the sea
    S['shoreRock'] = {'walls': [{'fromM': 12800, 'toM': 13690, 'side': 'right', 'footM': 9.2, 'leanM': 13, 'seed': 4}],
        'stacks': [{'atM': m, 'right': r, 'highM': h, 'wideM': w, 'turn': t, **({'arch': True} if a else {})} for m, r, h, w, t, a in ((13560, -168, 19, 30, 70, 1), (13120, -205, 13, 12, 0, 0), (13040, -230, 9, 14, 40, 0), (13730, -150, 11, 9, 10, 0), (13780, -170, 15, 11, 80, 0), (14080, -112, 8, 8, 0, 0), (14330, -128, 12, 10, 30, 0), (14610, -140, 17, 26, 100, 1), (12960, -250, 16, 13, 0, 0), (14780, -175, 11, 12, 50, 0))]}
    B_ = lambda m, r, h, w, e, p: {'atM': m, 'right': r, 'y': 0, 'highM': h, 'wideM': w, 'everyS': e, 'phase': p, 'puffs': 80, 'sizeM': round(h * .22, 1)}; S['swellBursts'] = [B_(13560, -160, 24, 20, 9.5, 0), B_(13545, -176, 17, 16, 10.4, .4), B_(13120, -200, 19, 16, 9.8, .2), B_(13730, -146, 16, 13, 9, .6), B_(13780, -164, 22, 18, 10.6, .85), B_(14080, -108, 14, 11, 8.6, .3), B_(14330, -124, 18, 14, 9.4, .7), B_(14610, -132, 23, 19, 10.2, .1), B_(12960, -244, 20, 16, 11, .5), B_(14780, -168, 16, 14, 9.7, .9)]
    T('mirador', 13085, 'left', 7.4, foot=False); [T('valla', 12990 + 6 * k, 'left', 7.2) for k in range(13)]; [T('valla', 13106 + 6 * k, 'left', 7.2) for k in range(30)]
    L = ['casa_l1', 'casa_l0', 'casa_l4', 'casa_l3', 'casa_l2']; street(I, 13790, 14420, 'right', 9, L, R, gap=(1, 7)); street(I, 13830, 14380, 'right', 27, L[2:] + L[:2], R, wall=False, gap=(5, 16)); street(I, 14170, 14330, 'left', 10, L[1:], R, wall=False, gap=(3, 9))
    for m in range(13800, 14440, 40): T('farol', m, 'right' if (m // 40) % 2 else 'left', 5.8)
    for m in (13880, 13898, 13960, 14020): T('mesas', m, 'left', 11.5)
    for k, (m, l, r) in enumerate(((13925, 24, 60), (13932, 27, 75), (13985, 25, 100), (14052, 24, 70), (14062, 28, 120), (14100, 25, 40), (14120, 22, 85))): T(f'barca{k % 3}', m, 'left', l, rot=r)
    for n, m, l in (('redes', 13940, 17), ('pescado', 13950, 13), ('redes', 14070, 16), ('pescado', 14090, 12.5), ('gato', 13946, 9.5), ('gato', 14030, 9)): T(n, m, 'left', l)
    for k, m in enumerate(range(13815, 14420, 37)): T(('macetas', 'aloe', 'banco', 'buganvilla')[k % 4], m, 'right', 7.2)
    for m, s, l in ((12250, 'right', 11), (12420, 'left', 11), (12560, 'right', 12), (11700, 'left', 10)): T('agave' if m % 3 else 'chumbera', m, s, l, scale=1.2)
    at_ = 18455; T('puente', at_, 'right', 0, face='along', rot=90, foot=False, y=round(W.ele(at_) - .02, 2), lean=0)
    # a stone every kilometre
    for k in range(1, 20):
        if not M.TUBE < k * 1000 < M.TUBE_END: T('mojon', k * 1000, 'right', 5.4, foot=False)
    S['roadKit'] = {'kit': KIT, 'items': I, 'lie': {'tapia': 6, 'tapia_b': 6, 'tapia_p': 6, 'valla': 6, 'pista': 5}}
    row = lambda a, b, l, s, st: {'fromM': a, 'toM': b, 'lateralM': l, 'side': s, 'kinds': ['palmizio0', 'palmizio1'], 'stepM': st}
    from newfive_scenes import row as row_
    S['treeRows'] = [row_(300, 1180, 7.4, 'left', ('palmizio0', 'palmizio1'), 58), row_(330, 660, 7.4, 'right', ('palmizio0', 'palmizio1'), 61), row_(812, 1180, 7.4, 'right', ('palmizio0', 'palmizio1'), 57), row_(700, 766, 14.5, 'right', ('palmizio0', 'palmizio1'), 21), row_(1230, 1640, 9.5, 'both', ('palmizio0', 'palmizio1'), 74), row_(3290, 3372, 9.5, 'left', ('palmizio0', 'palmizio1'), 27), *[row_(a, b, l, s, ('palmizio0', 'palmizio1'), 15) for a, b, l, s in ((3742, 3800, 68, 'right'), (3730, 3776, 80, 'left'))], *[row_(m - 20, m + 34, 9.6, s, ('palmizio0', 'palmizio1'), 18) for m, s in FARMS], row_(2292, 2330, 10, 'right', ('palmizio1', 'palmizio0'), 17), row_(13800, 14420, 7.6, 'right', ('palmizio0', 'palmizio1'), 88)]
    for q in S['boards']: q['front'] = True
    S['bridges'] = [{'fromM': 18441, 'toM': 18469, 'name': 'Puente del Fuego', 'style': 'placed', 'halfM': 5}]
    S['noGantryM'] = [M.UP, {'start': M.UP}]
