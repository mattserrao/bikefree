"""The green valley, km 4.4-6.6: bananas and red paths, the lake with its jetty, boats and cranes, the golf course round it, a cow or two with horns wider than the road's edge; and the shade of the climb by the golf course."""
from . import VALLEY, GOLF, TOP
from .ground import LAKE
from .road import edge


def apply(S, api):
    M, END, R = api['M'], api['END'], api['R']; T = S['street']['items']; name = {1: 'right', -1: 'left'}; clear = api['clear']
    it = lambda q, s, sd, lat, **o: T.append({'asset': q, 'atM': round(s, 1), 'side': name[sd], 'lat': round(lat, 2), 'r': .5, **o})
    tree = lambda s, sd, lat, sp, k: S['treeRows'].append({'fromM': round(s, 1), 'toM': round(s + .5, 1), 'lateralM': round(lat, 1), 'everyM': 5, 'species': [sp], 'sides': name[sd], 'gap': 0, 'scale': round(k, 2)})
    # the slope on the right: bananas, a mango, eucalyptus above; on the left what does not hide the far hills and the dome
    for s in range(VALLEY + 10, GOLF, 7):
        lake = 5560 < s < 6260
        for l, sp, k in ((9.5, ('platano0', 'platano1', 'platano0', 'guamo0'), .9), (16, ('platano1', 'platano0', 'mango0'), .95), (25, ('platano0', 'eucalipto0', 'guamo1'), .9), (37, ('eucalipto0', 'eucalipto0', 'platano1'), .95)):
            if R.random() < .62 and clear(M.off(s, l), 1.5): tree(s + R.uniform(-2, 2), 1, l + R.uniform(-1.6, 1.6), sp[R.randrange(len(sp))], k * R.uniform(.8, 1.1))
        if s < 5060 and R.random() < .34: tree(s, -1, 15 + R.uniform(0, 9), 'platano0' if R.random() < .7 else 'platano1', R.uniform(.55, .75))
        if 5080 < s < 5540 and R.random() < .55: tree(s, -1, 10.5 + R.uniform(0, 16), ('platano0', 'guamo0', 'platano1')[R.randrange(3)], R.uniform(.7, .95))
        if 6270 < s < GOLF and R.random() < .5: tree(s, -1, 9.5 + R.uniform(0, 14), ('guamo0', 'gualanday0', 'guamo1')[R.randrange(3)], R.uniform(.8, 1.05))
    # the lake: papyrus at its foot, a jetty, boats, cranes on the grass towards the road, lamps along the path
    y = LAKE['level']; c = M.spot(LAKE['m'], LAKE['lat']); S['palette'].update(water='#14242c', shallowWater='#1f3238'); S['stillLake'] = {'lat': c[0], 'lon': c[1], 'fromM': 5480, 'toM': 6260, 'easeM': 60, 'ripple': 1.1, 'strong': 1.0}; S['water']['mirror'] = .55
    for i, s in enumerate(range(5640, 6190, 11)):
        if not 5850 < s < 5950 and R.random() < .7: it('kg_papyrus', s, -1, 23.5 + R.uniform(-1.5, 2.5), y=y - .1, foot=False, scale=round(R.uniform(.7, 1.1), 2), rot=round(R.uniform(0, 360)))
    it('kg_jetty', 5905, -1, 31, y=y + .75, foot=False, keep=True, rot=180)
    for s, l, r in ((5880, 40, 30), (5932, 45, -60), (5790, 62, 120), (6040, 58, 10)): it('kg_boat', s, -1, l, y=y + .05, foot=False, keep=True, rot=r)
    it('kg_cranes', 5745, -1, 13.4, keep=True, rot=30, scale=1.15); it('kg_cranes', 6075, -1, 13.8, keep=True, rot=-40)
    for s in range(5600, 6240, 32): it('kg_lampk', s, -1, 7.4)
    for s in (5700, 5830, 5990, 6120): it('kg_bench', s, -1, 8.6, rot=180)
    # the golf course
    for s, l in ((6330, 27), (6500, 30), (5480, 30)): it('kg_golf', s, -1, l, keep=True, rot=-20)
    it('kg_buggy', 6352, -1, 16, rot=70); it('kg_buggy', 6470, -1, 15, rot=-110)
    for s, sd, l in ((4560, 1, 9.6), (5170, 1, 9.8), (5330, -1, 12)): it('kg_cow', s, sd, l, rot=60 if sd > 0 else -50, keep=True)
    # the course by night: greens under lamps, a lit path that winds through it, bunkers, groups of trees; long-horned cows on the slope above it with their boy
    for s, l in ((4620, 46), (4870, 60), (5120, 40), (5300, 58), (6400, 62), (6560, 44)): it('kg_golf', s, -1, l, keep=True, rot=R.uniform(-60, 60), scale=1.2)
    for i, s in enumerate(range(4500, 5540, 21)): l = 27 + 9 * __import__('math').sin(s / 58.); it('kg_lampk', s, -1, l) if clear(M.off(s, -l), 1.5) else None
    for i, s in enumerate(range(6290, 6620, 21)): l = 24 + 7 * __import__('math').sin(s / 44.); it('kg_lampk', s, -1, l) if clear(M.off(s, -l), 1.5) else None
    for s, l, r in ((5058, 14, 40), (5066, 19, 100), (5074, 13, 200), (5083, 21, 300), (5092, 15, 20), (5101, 20, 150)): it('kg_cow', s, -1, l, rot=r, keep=True, scale=round(R.uniform(.92, 1.12), 2))
    for s in range(5110, 5540, 26):
        for l in (62, 88, 120):
            if R.random() < .55 and clear(M.off(s, -l), 2): tree(s, -1, l + R.uniform(-8, 8), ('guamo0', 'gualanday0', 'eucalipto0')[R.randrange(3)], R.uniform(.7, 1.0))
    # terraces of beds and bananas up the slope on the right, a lamp at every other porch
    for s in range(4450, 5540, 33):
        for l in (12.5, 21):
            if clear(M.off(s, l), 3): it(('kg_bed', 'kg_papyrus', 'kg_porch', 'kg_bed')[(s // 33 + (l > 15)) % 4], s + (l > 15) * 9, 1, l)
        if s % 2 == 0 and clear(M.off(s + 14, 16), 1.5): it('kg_lampk', s + 14, 1, 16)
    # sellers by the road
    for q, s, sd in (('kg_soko0', 4700, 1), ('kg_soko1', 5392, 1), ('kg_ikawa', 5560, 1), ('kg_porch', 5010, 1), ('kg_soko0', 6420, 1)): it(q, s, sd, 7.9, keep=True)
    it('kg_velo', 4905, 1, 7.4, keep=True, face='along', rot=0)      # (the children and their wooden bike)
    # the climb by the golf course: tall eucalyptus in rows, jacaranda below them
    for s in range(GOLF + 8, TOP - 10, 9):
        for sd in (1, -1):
            for l, sp, p in ((10.5, 'eucalipto0', .5), (17, 'eucalipto0', .55), (26, 'eucalipto0', .5)):
                if R.random() < p and not api['mouth'](s, sd, 5) and clear(M.off(s, sd * l), 1.6): tree(s + R.uniform(-2, 2), sd, l + R.uniform(-1.5, 1.5), sp, R.uniform(.85, 1.1))
