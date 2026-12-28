"""The towpath. km 1.9-5.3 the canal festival: the gate and its stalls by a meadow, the pumpkin regatta under gold willows, the low bridge, the lock with its keeper's house, the wide water with its geese. km 15.8-19: a tunnel of gold maples, the aqueduct, boats laid up, the canal store."""
from . import AQ, SPAN, WATER, way
from .layout import LOCK, LOW, STORE
from .village import big, edge
from .water import kit


def apply(S, api):
    it = kit(S); big(it, 1900, 5290); big(it, 15800, 19060); row = api['row']; W = way(); boat = lambda a, m, lat=11.0, **o: it(a, m, 'left', lat, face='along', y=WATER, foot=False, **o); on = lambda a, m, lat, **o: it(a, m, 'left', lat, y=WATER, foot=False, **o)
    # 1 the festival's meadow
    it('festarch', 1978, 'right', 0, y=round(W.ele(1978) - .1, 2), face='along', rot=180, foot=False)
    for k in range(29): it('quay', 1998 + k * 10, 'left', 7.7, y=round(WATER + .62, 2), foot=False)
    boat('boatband', 2064); boat('boatpumpkin', 2100); boat('boatpacket', 2142); boat('boathay', 2184); boat('boatpumpkin', 2262, 16.6); boat('boathay', 2020, 16.8)
    for k, m in enumerate(range(2006, 2166, 15)): it(('stallpie', 'stallcider', 'stalltoy', 'stallpumpkin')[k % 4], m, 'right', 8.4 + .5 * (k % 2))
    for m in range(2002, 2290, 12): it('flagline', m, 'left' if (m - 2002) // 48 % 2 == 0 else 'right', 6.0)
    it('mule', 2232, 'right', 8.2, rot=-25); it('mule', 2238, 'right', 9.0, rot=10); it('hayrack', 2256, 'right', 13, rot=15); it('stallpie', 2280, 'right', 9.0); it('stallcider', 2336, 'right', 9.0); [it('bench', m, 'right', 7.0) for m in (2172, 2216, 2300)]; [it('porchdress', m, 'right', 7.4) for m in (2180, 2212, 2320)]; it('flagpole', 2170, 'right', 11)
    for m, l, r in ((2372, 14, 10), (2386, 22, 60), (2400, 12, 100), (2414, 28, 30)): it('goldbale', m, 'right', l, rot=r, scale=1.15)
    # 2 the pumpkin regatta: a string of buoys, a dozen paddlers in hollow pumpkins
    for k in range(14): on(('pumpkinracer', 'pumpkinracerb')[k % 2], 2690 + k * 9.5, (10.4, 13.2, 16.0)[(k * 2) % 3] + .4 * (k % 2), rot=90 + (k * 29) % 34 - 17)
    [on('rowers', m, l, rot=r) for m, l, r in ((2650, 12, 80), (2852, 15, 96), (3080, 13, 88), (3340, 12, 84))]; it('landing', 3182, 'left', 8.4, y=round(WATER + .5, 2), rot=0, foot=False); it('landing', 2900, 'left', 8.4, y=round(WATER + .5, 2), foot=False)
    for m in range(2668, 2840, 12): it('flagline', m, 'right', 6.0)
    for a, b in ((2500, 2660), (2846, 3400)): edge(it, 'postfence', a, b, 'right', 7.6)
    [it('shocks', m, 'right', l) for m, l in ((2446, 14), (2466, 24), (2492, 15), (2516, 28), (2540, 15), (2562, 24), (2590, 14), (2618, 30), (3010, 16), (3036, 26), (3064, 15))]; [it('pumpkinfield', m + 6.1 * i, 'right', 10.5 + 3.1 * j, foot=False) for m in (2880,) for i in range(17) for j in range(5)]; it('scarecrow', 2930, 'right', 13); it('scarecrow', 2966, 'right', 20)
    for m in range(3230, 3410, 11): it('cattails', m, 'left', 8.6 + (m % 3) * .3, y=round(WATER, 2), foot=False)
    # 3 the low bridge
    it('lowbridge', LOW, 'right', 0, y=round(W.ele(LOW), 2), foot=False)
    # 4 the lock
    it('lock', LOCK, 'left', 11.4, y=round(W.ele(LOCK), 2), foot=False); edge(it, 'picket', 4056, 4100, 'right', 9.2, [(4078, 2.6)]); it('mule', 4036, 'right', 8.0, rot=-40); it('bench', 4050, 'right', 7.2); it('flagpole', 4104, 'right', 10.5); it('hayrack', 4120, 'right', 13, rot=-12); it('stallcider', 4018, 'right', 8.8); [it('porchdress', m, 'right', 8.0) for m in (4066, 4092)]
    # 5 the wide water
    for m, l, r in ((4560, 22, 60), (4680, 40, 110), (4820, 28, 80), (4980, 46, 100)): on('rowers', m, l, rot=r)
    on('canoedog', 4744, 17, rot=94); [it('heron', m, 'left', l, y=WATER - .15, foot=False, scale=.62) for m, l in ((4630, 10.5), (4900, 11), (5070, 10.2))]; it('landing', 4660, 'left', 9.2, y=round(WATER + .5, 2), foot=False); it('landing', 5010, 'left', 9.2, y=round(WATER + .5, 2), foot=False)
    [it('cattails', m + (m * 7 % 5), 'left', 9.0 + (m % 4) * .5, y=WATER, foot=False) for a, b in ((4470, 4640), (4690, 4880), (4925, 4990), (5035, 5140)) for m in range(a, b, 7)]; [it('bench', m, 'right', 7.0) for m in (4650, 5000)]; edge(it, 'boardfence', 4520, 4940, 'right', 8.2)
    it('flagpole', 5244, 'right', 11); [it('bench', m, 'right', 7.0) for m in (5226, 5254)]; it('stallcider', 5272, 'right', 9.4); it('porchdress', 5236, 'right', 7.6); on('rowers', 5196, 12, rot=88)
    # 6 the tunnel of gold: nothing but maples, a boat laid up, then the valley opens
    boat('boathay', 15980, 16.8); on('rowers', 16180, 13, rot=92); it('bench', 16290, 'right', 7.0); it('bench', 16700, 'right', 7.0)
    # 7 past the aqueduct: boats laid up for the winter to come
    boat('boatpumpkin', 17560, 17); boat('boathay', 17960, 11.6); boat('boatband', 18420, 16.8); on('canoedog', 18160, 13, rot=90); [it('heron', m, 'left', 9.4, y=WATER - .15, foot=False, scale=.62) for m in (17740, 18300)]; [it('cattails', m, 'left', 8.6, y=WATER, foot=False) for m in range(17620, 17900, 13)]; edge(it, 'stonewall', 18060, 18380, 'right', 7.8)
    # 8 the canal park
    for k in range(8): it('quay', 18762 + k * 10, 'left', 7.7, y=round(WATER + .62, 2), foot=False)
    boat('boatpacket', 18806); boat('boathay', 18770, 16.8); it('stallpie', 18822, 'right', 9.2); it('stallpumpkin', 18836, 'right', 9.4); it('stallcider', 18926, 'right', 10); it('stalltoy', 18940, 'right', 10); it('mule', 18852, 'right', 7.0, rot=20); [it('flagline', m, 'right', 6.0) for m in range(18776, 18850, 12)]; [it('bench', m, 'left', 6.6, rot=180) for m in (18790, 18830)]; it('porchdress', 18905, 'right', 7.6)
    GOLD, WILLOW, RED = ('tulip0', 'tulip1', 'tulip0', 'amaple0'), ('sycamore0', 'sycamore1'), ('amaple1', 'amaple0', 'amaple1')
    S['treeRows'] += [row(1950, 2480, 24, 'left', ('amaple0', 'amaple1', 'tulip0'), 13, latToM=40), row(1990, 2440, 62, 'right', ('amaple0', 'aoak0', 'amaple1'), 14, latToM=80), row(2480, 3420, 25, 'left', WILLOW, 17, latToM=36), row(2700, 2880, 40, 'right', WILLOW, 30, latToM=60), row(3420, 3540, 7.6, 'right', ('awalnut0', 'ahemlock0'), 11, latToM=18), row(3580, 3950, 7.6, 'right', ('awalnut0', 'ahemlock0', 'awalnut1'), 11, latToM=18), row(3420, 3535, 24.5, 'left', ('ahemlock0', 'awalnut0'), 10, latToM=36), row(3600, 3960, 24.5, 'left', ('ahemlock0', 'awalnut0'), 10, latToM=36),
                      row(3970, 4190, 40, 'right', RED, 12, latToM=60), row(4000, 4420, 25, 'left', RED, 12, latToM=40), row(4210, 4420, 7.6, 'right', RED, 13, latToM=18), row(4430, 5180, 92, 'left', ('amaple0', 'tulip1', 'amaple1', 'ahemlock0'), 15, latToM=130), row(5180, 5280, 24, 'left', RED, 13), row(4960, 5230, 14, 'right', ('tulip1', 'tulip0'), 24, latToM=30),
                      row(15830, 16620, 7.4, 'right', GOLD, 9.5, latToM=9), row(15840, 16640, 15, 'right', GOLD, 12, latToM=26), row(15830, 16660, 23.5, 'left', GOLD, 9.5, latToM=26), row(16640, 16800, 9, 'right', GOLD, 22), row(17720, 18080, 9.5, 'right', ('aoak0', 'amaple1'), 17, latToM=22), row(18090, 18560, 11, 'right', ('awalnut0', 'aoak1'), 17, latToM=24), row(17640, 18600, 25, 'left', ('aoak0', 'amaple1', 'awalnut0'), 34, latToM=40), row(18600, 18760, 12, 'right', ('amaple0', 'amaple1'), 20, latToM=24), row(18720, 18850, 26, 'left', ('amaple0', 'tulip0'), 15)]
