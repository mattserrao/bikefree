"""Four woods, each with its own trees, floor and one or two open places: birch and maple by the river, beech in gold like a hall of columns, fir and maple among rock with short tunnels, black spruce with a glade the storm has cut."""
import random
from . import plan, way
from .village import adder, fence, people

GLADES = [(6240, 6360, 60), (9180, 9330, 60), (10480, 10640, 90), (11180, 11420, 70), (12240, 12420, 90), (14480, 14760, 90), (15700, 15880, 60), (17440, 17640, 60), (18560, 18720, 60), (19940, 20240, 110), (21300, 21520, 60), (22650, 23360, 70), (23360, 24800, 90)]


def apply(S, api):
    it = adder(S); R = random.Random(2034); V = S['vegetation']; Z = V['zones']
    Z['bands'] = [{'maxM': 640, 'mix': {'mesteacan': .3, 'paltin': .35, 'ash': .35}}, {'maxM': 1120, 'mix': {'fag': .92, 'molid': .08}}, {'maxM': 1300, 'mix': {'brad': .45, 'fag': .35, 'paltin': .2}}, {'mix': {'molid': .92, 'zada': .08}}]; Z['broadleaf'] = {'fag': .7, 'paltin': .15, 'ash': .15}; Z['conifer'] = {'molid': .8, 'brad': .2}; Z['alpine'] = {'arolle': .7, 'zada': .3}
    Z['stands'] = [{'fromM': a, 'toM': b, 'reachM': 170, 'share': .95, 'mix': m} for a, b, m in ((5300, 8300, {'mesteacan': .45, 'paltin': .35, 'ash': .2}), (8300, 13480, {'fag': 1}), (13480, 16780, {'brad': .55, 'paltin': .45}), (16860, 17860, {'brad': .5, 'zada': .5}), (17940, 22540, {'molid': 1}), (22640, 24000, {'zada': .8, 'molid': .2}))]
    V['windows'] = {**V.get('windows', {}), 'at': [9250, 10560, 11300, 12330, 14620, 15790, 18640, 20080, 21400]}; S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in GLADES]
    S['sunBeams'] = {'zones': [[8500, 9100, .8], [9500, 10400, .9], [11500, 12200, .9], [13000, 13400, .7], [18400, 18560, .5], [19300, 19900, .7], [20300, 21000, .6]], 'everyM': 17, 'highM': 26, 'k': .42}
    # ---- 14.6: the lookout back over the plain, a spring with its little roof
    it('tf_izvor', 14566, way.uphill(14566), 9.5); sd = 'left' if way.uphill(14640) == 'right' else 'right'; it('tf_foisor', 14640, sd, 11.5, y=round(way.h(14640) - .3, 2)); people(S, (14632, sd, [6.5, 8], 8, 4, 'cheer', 'road'), (14566, way.uphill(14566), [5.8, 7], 5, 3, 'talk', 'around'))
    # ---- the fold in the beech wood; hurdles, the flock, the hut
    f = 10560; sd = way.uphill(f); q = way.level(f, sd, 17, 6, 80, 4, 14) or (f, 17); it('tf_stana', q[0], sd, q[1]); [it('tf_tarc', q[0] + 12 + 4 * i, sd, q[1] - 6, foot=False) for i in range(8)]; S['herdSpots'].append({'atM': round(q[0] + 28), 'side': sd, 'lat': round(q[1] + 3, 1), 'kind': ['sheep', 'sheepSuffolk'], 'count': 26, 'spreadM': 11, 'walk': .1, 'scale': 1.2}); people(S, (q[0] - 4, sd, [q[1] - 6, q[1] - 3], 5, 3, 'mixed', 'road'))
    # ---- the storm's glade
    for i in range(26):
        m = R.uniform(19950, 20230); sd = R.choice(('left', 'right')); l = R.uniform(9, 34)
        it('tf_trunchi' if i % 2 else 'tf_ciot', m, sd, max(l, 12) if i % 2 else l, face='along', rot=70 + R.uniform(-25, 25), scale=round(R.uniform(.8, 1.15), 2), foot=False)
    # ---- rock blasted open, and boulders where no other thing stands
    S['rockCuts'] = [dict(fromM=a, toM=b, side=way.uphill((a + b) / 2), color='#5d5f5e', color2='#7d7c74', deepM=.9, bedM=1.6, backM=7, maxM=h, wet=w, phone=.4, seed=50 + i) for i, (a, b, h, w) in enumerate(((12560, 12700, 6, .3), (13660, 13840, 7, .4), (15080, 15330, 8, .5), (16080, 16300, 8, .5), (16620, 16780, 8, .4), (16880, 17120, 8, .5), (18060, 18330, 8, .7), (19040, 19260, 8, .6), (20600, 20860, 8, .8), (21560, 21800, 8, .6), (22350, 22540, 9, .6)))]
    m = 8450.
    while m < 22500:
        sd = R.choice(('left', 'right')); l = R.uniform(8.2, 11)
        if not any(a - 14 < m < b + 14 for a, b in plan.TUNNELS) and not any(c['fromM'] - 8 < m < c['toM'] + 8 and c['side'] == sd for c in S['rockCuts']) and way.beside(m, l if sd == 'right' else -l) > -4: k = R.choice((0, 1, 1, 2, 2)); it(f'tf_stanca{k}', m, sd, l + k, rot=R.randrange(360), scale=round(R.uniform(.9, 1.5), 2), up=-.25)
        m += R.uniform(60, 190)
    # ---- three short tunnels through the ribs of the mountain
    S['mountainRoad']['tunnels'] = [{'name': f'Tunel {i + 1}', 'fromM': a, 'toM': b, 'valleySide': 1 if way.uphill((a + b) / 2) == 'left' else -1, 'hewn': {'calm': True, 'lampM': 18, 'glow': .6, 'frame': '#8c8a82', 'rock': '#5c5d5a'}, 'rock': ['#6a6b67', '#77776f', '#5d5e5b']} for i, (a, b) in enumerate(plan.TUNNELS)]
