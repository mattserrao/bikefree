"""Four woods, each with its own trees, floor and one or two open places: birch and maple by the river, beech in gold like a hall of columns, fir and maple among rock with short tunnels, black spruce with a glade the storm has cut."""
import random
from . import plan, way
from .village import adder, fence, people

GLADES = [(6240, 6360, 60), (9180, 9330, 44), (10480, 10640, 80), (11200, 11380, 50), (12260, 12400, 70), (14500, 14740, 80), (15720, 15860, 40), (17460, 17620, 50), (18590, 18690, 40), (19960, 20230, 90), (21330, 21480, 44), (22650, 23360, 70), (23360, 24800, 90)]


FOLD = (10574, 'left')      # (ground.py lays level ground for it)


def apply(S, api):
    it = adder(S); R = random.Random(2034); V = S['vegetation']; Z = V['zones']
    Z['bands'] = [{'maxM': 640, 'mix': {'mesteacan': .3, 'paltin': .35, 'ash': .35}}, {'maxM': 1120, 'mix': {'fag': .92, 'molid': .08}}, {'maxM': 1300, 'mix': {'brad': .45, 'fag': .35, 'paltin': .2}}, {'mix': {'molid': .92, 'zada': .08}}]; Z['broadleaf'] = {'fag': .7, 'paltin': .15, 'ash': .15}; Z['conifer'] = {'molid': .8, 'brad': .2}; Z['alpine'] = {'arolle': .7, 'zada': .3}
    Z['stands'] = [{'fromM': a, 'toM': b, 'reachM': 170, 'share': .95, 'mix': m} for a, b, m in ((5300, 8300, {'mesteacan': .45, 'paltin': .35, 'ash': .2}), (8300, 9340, {'fag': 1}), (9340, 10460, {'paltin': .6, 'fag': .4}), (10640, 11920, {'mesteacan': .6, 'fag': .4}), (11920, 13480, {'fag': .55, 'molid': .45}), (13480, 16780, {'brad': .55, 'paltin': .45}), (16860, 17860, {'brad': .5, 'zada': .5}), (17940, 22540, {'molid': 1}), (22640, 24000, {'zada': .8, 'molid': .2}))]
    V['windows'] = {**V.get('windows', {}), 'at': [9250, 10560, 11300, 12330, 14620, 15790, 18640, 20080, 21400]}; S['viewLanes'] = [{'lat': way.at(m, r)[0], 'lon': way.at(m, r)[1], 'widthM': w} for m, r, w in ((5742, 31, 34), (5724, 16, 24), (5755, 14, 18), (FOLD[0], -14 if FOLD[1] == 'left' else 14, 40))] + [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in GLADES]
    S['sunBeams'] = {'zones': [[8500, 9100, .8], [9500, 10400, .9], [11500, 12200, .9], [13000, 13400, .7], [18400, 18560, .5], [19300, 19900, .7], [20300, 21000, .6]], 'everyM': 17, 'highM': 26, 'k': .42}
    row = lambda a, b, lat, sp, e=9, sd='both', to=None, k=1.: {'fromM': a, 'toM': b, 'everyM': e, 'lateralM': lat, 'sides': sd, 'species': sp, 'scale': k, 'gap': .2, **({'latToM': to} if to else {})}
    S['treeRows'] += [row(8420, 9150, 9, ['fag0', 'fag1'], 10, to=22), row(9360, 10440, 9, ['paltin1', 'fag0', 'paltin0'], 10, to=22), row(10660, 11190, 8, ['mesteacan0', 'mesteacan1'], 9, to=24), row(11420, 11900, 8, ['mesteacan0', 'mesteacan1', 'fag1'], 9, to=24), row(11940, 12240, 9.5, ['fag1', 'molid0'], 11, to=22), row(12420, 13460, 9.5, ['fag0', 'molid0', 'fag1', 'molid1'], 11, to=22), row(13900, 14460, 10, ['brad0', 'paltin0'], 13, to=22), row(14800, 15660, 10, ['brad0', 'paltin0'], 13, to=22), row(17960, 18560, 9.5, ['molid0', 'molid0', 'molid1'], 9, to=24), row(18720, 19920, 9.5, ['molid0', 'molid0', 'molid1'], 9, to=24), row(20260, 21300, 9.5, ['molid0', 'molid0', 'molid1'], 9, to=24), row(21500, 22520, 9.5, ['molid0', 'molid1', 'molid0'], 9, to=24), row(23560, 24700, 34, ['oak1'], 130, to=36), row(24000, 25600, 12, ['arolle0', 'arolle0', 'arolle1', 'zada0'], 15, to=46), row(25600, 30250, 12, ['arolle0', 'arolle0', 'arolle0', 'arolle1'], 15, to=46)]
    # ---- 14.6: the lookout back over the plain, a spring with its little roof
    it('tf_izvor', 14566, way.uphill(14566), 9.5); sd = 'left' if way.uphill(14640) == 'right' else 'right'; it('tf_foisor', 14640, sd, 11.5, y=round(way.h(14640) - .3, 2)); people(S, (14632, sd, [6.5, 8], 8, 4, 'cheer', 'road'), (14566, way.uphill(14566), [5.8, 7], 5, 3, 'talk', 'around'))
    for i, (m, l) in enumerate(((14566, 17), (14590, 25), (14612, 16), (14640, 28), (14668, 18))): it('tf_capita', m, way.uphill(14600), l, rot=70 * i, scale=1.2 + .1 * (i % 3), up=-.3)
    S['herdSpots'].append({'atM': 14604, 'side': way.uphill(14604), 'lat': 13, 'kind': ['icehorse'], 'count': 3, 'spreadM': 7, 'walk': .1, 'scale': 1.15}); fence(it, 14578, 14690, way.uphill(14630), 9, 'tf_nuiele')
    # ---- the fold in the beech wood; hurdles, the flock, the hut
    f, sd = FOLD; q = (f, 15); it('tf_stana', q[0], sd, q[1]); [it('tf_tarc', q[0] + 12 + 4 * i, sd, q[1] - 6, foot=False) for i in range(8)]; S['herdSpots'].append({'atM': round(q[0] + 28), 'side': sd, 'lat': round(q[1] + 3, 1), 'kind': ['sheep', 'sheepSuffolk'], 'count': 26, 'spreadM': 11, 'walk': .1, 'scale': 1.2}); people(S, (q[0] - 4, sd, [q[1] - 6, q[1] - 3], 5, 3, 'mixed', 'road'))
    # ---- the storm's glade
    for i in range(130):
        m = R.uniform(19950, 20230); sd = R.choice(('left', 'right')); l = R.uniform(9, 34); k, near = way.rise(m, (max(l, 12) if i % 2 else l) * (1 if sd == 'right' else -1), 4 if i % 2 else 1.5)
        if k > (3.4 if i % 2 else 2.5) or near < 8: continue
        it('tf_trunchi' if i % 2 else 'tf_ciot', m, sd, max(l, 12) if i % 2 else l, face='along', rot=90 + R.uniform(-16, 16), scale=round(R.uniform(.8, 1.15), 2), foot=False)
    # ---- rock blasted open, and boulders where no other thing stands
    S['rockCuts'] = [dict(fromM=a, toM=b, side=way.uphill((a + b) / 2), color='#5d5f5e', color2='#7d7c74', deepM=.9, bedM=1.6, backM=7, maxM=h, wet=w, phone=.4, seed=50 + i) for i, (a, b, h, w) in enumerate(((12560, 12700, 6, .3), (13660, 13840, 7, .4), (15080, 15330, 8, .5), (16080, 16300, 8, .5), (16620, 16780, 8, .4), (16960, 17120, 8, .5), (18170, 18350, 8, .7), (19040, 19260, 8, .6), (20600, 20860, 8, .8), (21560, 21800, 8, .6)))]
    m = 8450.
    while m < 22500:
        sd = R.choice(('left', 'right')); l = R.uniform(8.2, 11)
        if not any(a - 14 < m < b + 14 for a, b in plan.TUNNELS) and not any(c['fromM'] - 8 < m < c['toM'] + 8 and c['side'] == sd for c in S['rockCuts']) and way.beside(m, l if sd == 'right' else -l) > -4 and way.rise(m, l if sd == 'right' else -l, 2.6)[0] < 1.4: k = R.choice((0, 1, 1, 2, 2)); it(f'tf_stanca{k}', m, sd, l + k, rot=R.randrange(360), scale=round(R.uniform(.9, 1.5), 2), up=-.25)
        m += R.uniform(60, 190)
    # ---- a yard of cut beech with the horses that haul it, a forester's hut, a second spring, the sharp bend with its lookout
    for m, sd, l, a in ((7350, 'left', 13, 'tf_stana'), (6420, 'left', 14, 'tf_salvamont'), (8330, 'right', 11, 'tf_busteni'), (13060, 'left', 11, 'tf_busteni'), (13070, 'left', 11, 'tf_busteni'), (13160, 'right', 11, 'tf_busteni'), (13500, 'left', 12, 'tf_busteni'), (15450, 'left', 11, 'tf_izvor'), (16420, 'right', 13, 'tf_stana'), (17120, 'left', 10, 'tf_izvor'), (21560, 'right', 12, 'tf_stana'), (22180, 'left', 11, 'tf_izvor'), (17480, 'right', 11, 'tf_foisor'), (17640, 'right', 10, 'tf_taraba'), (11980, 'right', 11, 'tf_busteni'), (21860, 'left', 11, 'tf_busteni')):
        r = {'tf_stana': 4.5, 'tf_salvamont': 7}.get(a, 3); best = None
        for s in (sd, 'left' if sd == 'right' else 'right'):
            q = way.level(m, s, l, r, 110, 2.2 if r < 4 else 2.6, 14)
            if q and not any(a_ - 16 < q[0] < b_ + 16 for a_, b_ in plan.TUNNELS): best = (*q, s); break
        if best: it(a, best[0], best[2], best[1]); a == 'tf_busteni' and people(S, (best[0] + 8, best[2], [7.5, 10], 4, 2, 'talk', 'around')); 13000 < best[0] < 13200 and S['herdSpots'].append({'atM': round(best[0] + 14), 'side': best[2], 'lat': round(best[1] + 1, 1), 'kind': ['icehorse'], 'count': 2, 'spreadM': 3, 'walk': 0, 'scale': 1.15})
        else: print('no level ground for', a, m)
    # ---- two short tunnels through the ribs of the mountain
    S['mountainRoad']['tunnels'] = [{'name': f'Tunel {i + 1}', 'fromM': a, 'toM': b, 'valleySide': 1 if way.uphill((a + b) / 2) == 'left' else -1, 'hewn': {'calm': True, 'lampM': 18, 'glow': .6, 'frame': '#8c8a82', 'rock': '#5c5d5a'}, 'rock': ['#7c7c76', '#84837b', '#75756e'], 'turf': ['#6d6936', '#666232', '#746f3a']} for i, (a, b) in enumerate(plan.TUNNELS)]
