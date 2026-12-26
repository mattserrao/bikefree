"""What runs beside the road: red dry-stone walls round the crofts, a kerb of stone along the drop, the signs at the foot of the pass, passing places, snow poles, cattle grids. Models: tools/britain/kit.py, tools/bealach/kit.py."""
import math
from britain import walls
from . import way

DRY, KERB = ('be_walla', 'be_wallb'), ('be_kerbwall',)


def apply(S, api):
    T = walls.kit(S); S['roadKit']['kits'] = ['models/bealach/street.json']; S['roadKit']['lie'].update({'be_walla': 4, 'be_wallb': 4, 'be_kerbwall': 4}); END = way.END
    def W(a, b, sd, lat, k=DRY, **o):
        walls.beside(T, way, a, b, sd, lat, k, **{'ruin': False, **o})
        for i, m in enumerate((a - .3, b + .3)): T.append({'asset': 'be_stone' + 'abc'[int(a + i) % 3], 'atM': round(m, 1), 'side': sd, 'lat': lat + .15, 'rot': int(a * 7 + i * 90) % 360, 'scale': 1.25 if k is KERB else 1.7})      # (a great stone closes each end)
    it = lambda asset, m, sd, lat, **o: T.append({'asset': asset, 'atM': m, 'side': sd, 'lat': lat, **o}); over = lambda P, s: walls.over(T, way, P, DRY, seed=s, clear=5)
    S['homes']['fields'] = []; S['mountainRoad']['guardwalls'] = []; S['road']['narrow'] = {'k': .58, 'keep': [[0, 1560], [END - 330, END]], 'easeM': 120}
    # 1 Kishorn: croft walls above the road, low ones to the loch
    W(150, 1270, 'right', 5.6, gates=(420, 760, 1080), gaps=[(300, 330), (560, 590), (905, 935)]); W(210, 720, 'left', 5.8, KERB); W(760, 1240, 'left', 5.8, gates=(980,)); W(1360, 1460, 'left', 5.6); W(1560, 1790, 'right', 5.0, gates=(1660,)); W(1862, 1990, 'left', 4.7)
    # 2 along the loch and up to the Russel Burn
    W(2060, 3160, 'left', 4.5, KERB, gaps=[(2330, 2400), (2760, 2800)]); W(2160, 2560, 'right', 5.0, gates=(2380,)); W(3260, 3720, 'right', 4.8, gates=(3500,)); W(3800, 4180, 'left', 4.8); W(4300, 4690, 'right', 4.8, gates=(4520,)); W(4780, 4960, 'right', 4.4, KERB); W(5060, 5340, 'left', 4.4, KERB)
    # 3 the ramp: a kerb of stone over the drop, broken where it has gone down the hill
    for a, b in ((5560, 5900), (6330, 6600), (6830, 7110), (7180, 7520), (7600, 8130), (8190, 8600), (8680, 9010), (9080, 9420)): W(a, b, 'left', 4.1, KERB)
    # 4 over the top
    W(10480, 10640, 'left', 4.2, KERB); W(11500, 11680, 'right', 4.2, KERB); W(12030, 12260, 'right', 4.2, KERB); W(12420, 12780, 'right', 4.2, KERB); W(13900, 14060, 'left', 4.2, KERB); W(14560, 14760, 'right', 4.2, KERB); W(15020, 15200, 'left', 4.2, KERB)
    # 5 the burn: old enclosures
    W(15240, 15420, 'left', 4.5); W(15490, 15800, 'right', 4.5, gates=(15640,)); W(16080, 16420, 'left', 4.5, gates=(16260,)); W(16700, 17140, 'right', 4.5, gates=(16900,))
    for m, l0, l1, lean in ((15650, -10, -170, 30), (16250, 10, 180, -40), (16760, -12, -190, 30), (17380, 12, 200, 40), (17820, -10, -160, -30), (18240, 12, 190, 30), (18620, -10, -150, 20)): over([way.plan(m, l0), way.plan(m + lean * .5, (l0 + l1) / 2), way.plan(m + lean, l1)], m)
    # 6 Applecross: walls both sides, low to the bay
    W(17260, 17840, 'left', 4.6, gates=(17480, 17700)); W(17240, 17760, 'right', 4.6, KERB); W(17900, 18560, 'right', 4.6, KERB, gaps=[(18180, 18220)]); W(17900, 18480, 'left', 4.6, gates=(18120, 18360)); W(18640, 19120, 'right', 4.6, KERB); W(18560, 19080, 'left', 4.6, gates=(18800,)); W(19290, 19480, 'left', 4.8, gates=(19380,)); W(19300, 19500, 'right', 4.8, KERB)
    W(19560, 19704, 'right', 5.2, KERB)      # (the sea wall)
    for m, da, db in ((1545, 170, 60), (17190, 190, 160)):      # grids where the open hill begins and ends
        T.append({'asset': 'br_grid', 'atM': m, 'side': 'right', 'lat': 0, 'face': 'along', 'foot': False}); over([way.plan(m, 5.2), way.plan(m + 8, da * .5), way.plan(m - 10, da)], m); over([way.plan(m, -5.2), way.plan(m + 4, -db)], m + 1)
    ring = lambda m, l, r, k=9: over([way.plan(m + r * math.cos(6.283 * i / k), l + r * math.sin(6.283 * i / k)) for i in range(1, k + 1)], m)
    for m, l, r in ((5420, 20, 8), (14930, -19, 8), (16560, 19, 8.5)): ring(m, l, r)
    # signs
    it('be_warning', 1604, 'left', 5.4); it('be_cattlesign', 1720, 'right', 4.4); it('be_cattlesign', 9395, 'right', 4.8); it('be_cattlesign', 17260, 'right', 4.4)
    for k, m in enumerate((2240, 2860, 3480, 4080, 4640, 5180, 5760, 6480, 7140, 7560, 8160, 8640, 9050, 10560, 11520, 12020, 12700, 13250, 13800, 14320, 15150, 15900, 16480, 17100, 17620, 18180, 18760)): it('br_passing', m, ('left', 'right')[k % 2], 3.4)
    for m in range(10480, 13200, 120): it('br_snowpole', m, 'right', 3.5)
