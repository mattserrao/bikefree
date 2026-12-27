"""The bones: what of the first build goes, the road, the race day (a crowd at five places, the moor to the sheep), names painted only where they belong, walls beside the road, trees."""
import json, math, os, random
from britain import walls
from . import way

GONE = ('sn_dry', 'sn_kerb', 'sn_crag', 'sn_sheep', 'sn_loaghtan', 'sn_flagm', 'sn_tram', 'sn_halt', 'sn_benchm', 'sn_camperm', 'sn_gatem', 'sn_carm', 'sn_carn', 'sn_carr', 'sn_ices')
CROWDS = ('Ramsey', 'Ramsey Hairpin', 'The Gooseneck', 'The Bungalow', 'Creg-ny-Baa', 'Glencrutchery Road', 'The Grandstand')


def apply(S, api):
    END = way.END; P = S['place']; P[:] = [q for q in P if q['asset'] not in GONE and not (q['asset'] == 'sn_marshal' and 3000 < q.get('atM', 0) < 11000) and not (q['asset'] == 'sn_marquee' and 11300 < q.get('atM', 0) < 13000)]
    S['kits'] += ['models/britain/rocks.json', 'models/snaefell/tram.json']; S['description'] = DESC
    T = walls.kit(S); S['roadKit'].update(kits=['models/snaefell/road.json'], live=True, fade=True, shadow={'none': ['sn_wire', 'sn_bulbs']})
    # the road: one asphalt, worn and patched, a middle line, grass up to its edge; no kerbstones out on the moor
    S['road']['zones'] = [{'fromM': 0, 'toM': 1000, 'surface': 'worn', 'tone': 1.1, 'warm': .08, 'pavedM': 7, 'centre': 1, 'edges': True, 'patches': .2}, {'fromM': 1000, 'toM': 20090, 'surface': 'worn', 'tone': 1.16, 'warm': .08, 'pavedM': 7, 'centre': 1, 'edges': False, 'patches': .16}, {'fromM': 20090, 'toM': END, 'surface': 'worn', 'tone': 1.1, 'warm': .08, 'pavedM': 7.2, 'centre': 1, 'edges': True, 'patches': .1}]
    S['paving'] = [q for q in S['paving'] if q['fromM'] < 1000] + [{'fromM': 17165, 'toM': 17236, 'reachM': 25, 'color': '#8c8576', 'pattern': 'plain', 'town': False}]; S['roadStub'] = {'lengthM': 4}; S['reflectorPosts'] = False; S['placeLodM'] = [90, 260, 900]; S['finishView'].update(FINISH); S['places'].update(lanes=False)
    N = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'none.json'); S['places']['none'] = json.load(open(N)) if os.path.exists(N) else S['places']['none']
    R = S['raceDay']; R['crowd'] = [q for q in R['crowd'] if q['name'] in CROWDS]; R['kom'] = [{**q, **({'arch': False} if q['atM'] > 12000 else {})} for q in R['kom']]; R['kmToGo'] = [5, 2]; R['mild'] = True; R['poleFlag'] = ['h', '#cf142b', '#f4f2ea', '#f2c81e']
    for q in R['crowd']:
        if q['name'] == 'Creg-ny-Baa': q['toM'] = 17148      # (the yard itself is open: people stand among the motorbikes)
    keep = lambda q: any(c['fromM'] - 40 < q['fromM'] < c['toM'] + 40 for c in R['crowd']); R['paint'] = [q for q in R['paint'] if keep(q)]; R['paintWords'] = [w for w in R['paintWords'] if w not in ('CREG-NY-BAA', 'ALLEZ ALLEZ')]
    for q in P:
        if q['asset'] == 'sn_cottage': q.update(atM=16372, lateralM=17)      # (on its own level ground)
    for b in S['boards']: b['front'] = True
    S['boards'] = [b for b in S['boards'] if b.get('title') not in ('The Black Hut', 'The top of the road', 'Bedstead')]
    import old_town      # (Ramsey and Onchan: clean limewash, lamps that follow the evening)
    S['homes'] = {'set': 'manx', 'map': True, 'seed': 842, 'dropM': 260, 'wear': .12}; old_town.towns('snaefell', S); S['oldTown'].update(dressed=True, wear=.10, thinShadow=True)
    S['andenes']['zones'] = [[0, 14]]; import scrub; S['scrub'] = {**json.loads(json.dumps(__import__('finish').CLIMATE['moor'][0])), 'kinds': {'bracken': 3, 'heather': 1}, 'perHa': 45}      # (the gorse is the engine's own now)
    trees(S); stone(T)


FINISH = {'coastM': 26, 'bearingDeg': 142, 'side': 'left', 'pushM': 330, 'pushDeg': 142, 'liftM': 34, 'pitchDeg': -5, 'arcM': 8, 'arcUpM': 4, 'clearM': 0, 'holdS': 7}
DESC = ('A mountain road beside the sea, closed for the day and given to the bicycles. Out of Ramsey and straight up: the hairpin, the Gooseneck, whole banks of gorse, and then the heather, where brown sheep with four horns watch you go by. '
        'Higher up the island pulls on its cloak. The old mountain tram climbs beside you through the cloud to the Bungalow; on the top it tears open, and there is the sea all round in the evening sun. '
        'Then down, very fast, past Windy Corner and Kate’s Cottage to the white inn at Creg-ny-Baa, its yard full of old motorbikes, and home by the lanes to Douglas, with the lamps coming on round the bay.')


def trees(S):
    """none on the moor; ash, sycamore and thorn below, thick under Ramsey, in lines along the lanes to Douglas"""
    S['treeRows'] = [{'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': k, 'gap': g, 'sides': sd} for a, b, sd, l, e, k, g in (
        (420, 1040, 'both', 9.5, 17, ['ash0', 'beech0'], .2), (1230, 2300, 'right', 10, 13, ['ash0', 'beech0'], .25), (1330, 1420, 'left', 9, 14, ['ash1', 'beech1'], .2), (1660, 2280, 'left', 9.5, 13, ['ash1', 'beech0'], .3),
        (17500, 18240, 'right', 8.5, 15, ['ash1', 'ash0'], .3), (18420, 18900, 'left', 9, 14, ['beech0', 'ash0'], .3), (19020, 19480, 'both', 9, 14, ['ash0', 'beech1'], .25), (19680, 20060, 'right', 9, 13, ['beech0', 'ash0'], .2), (20200, 20590, 'left', 9.5, 17, ['ash0', 'beech0'], .2), (20950, 21300, 'right', 9.5, 17, ['ash0', 'beech0'], .2))]
    S['treelineM'] = 215; S['vegetation']['windows']['at'] = []; S['viewLanes'] = [{'fromM': 1440, 'toM': 1640, 'widthM': 60}, {'fromM': 2400, 'toM': 3400, 'widthM': 60}, {'fromM': 16000, 'toM': 17600, 'widthM': 40}]; S['keepClear'] = True


def stone(T):
    """drystone walls where land is kept: round the first fields, along the tram, down the straight to the inn, both sides of the lanes; long gaps on the open moor"""
    D, X, K = walls.DRY, walls.MOSSY, walls.KERB; W = lambda a, b, sd, lat, k=D, **o: walls.beside(T, way, a, b, sd, lat, k, **{'ruin': False, **o})      # (the tumbled ends hung in the air here)
    L, R = 'left', 'right'
    W(2310, 2620, R, 5.6, X); W(2420, 2640, L, 5.6, D, gates=(2520,)); W(2810, 3330, L, 5.6, D, gates=(3040,)); W(3420, 4100, R, 5.4, D, gates=(3700,)); W(4230, 4530, L, 5.6, D, gates=(4400,)); W(4600, 4720, L, 5.6, D); W(4860, 5180, R, 5.4, D, gates=(5000,)); W(5900, 6020, R, 5.2, D); W(6480, 6820, R, 5.0, K, ruin=False); W(7300, 7520, L, 5.8, D)
    W(9120, 9330, L, 5.6, D); W(9620, 9900, R, 5.4, D, gates=(9760,)); W(10320, 10560, R, 5.4, D); W(10900, 11260, R, 5.6, D, gates=(11100,)); W(11640, 11880, L, 5.6, D); W(13120, 13320, R, 4.9, K, ruin=False); W(14540, 14900, R, 4.9, K, ruin=False); W(15180, 15560, L, 5.6, D, gates=(15400,)); W(15540, 15820, R, 5.0, K, ruin=False)
    W(18900, 19015, L, 5.4, X); W(18905, 19035, R, 5.4, X, gates=(18958,)); W(19505, 19655, R, 5.4, D); W(19505, 19655, L, 5.4, X, gates=(19560,)); W(16190, 16340, R, 5.4, D); W(16420, 16990, R, 5.6, D, gates=(16700,)); W(16450, 16980, L, 5.6, D, gates=(16820,)); W(17330, 18060, L, 5.6, X, gates=(17620, 17900)); W(17360, 18280, R, 5.6, D, gates=(17800,)); W(18420, 18900, R, 5.4, X, gates=(18700,)); W(18380, 18620, L, 5.4, X); W(19020, 19500, L, 5.4, X, gates=(19260,)); W(19040, 19470, R, 5.4, D); W(19660, 20060, L, 5.4, X, gates=(19850,)); W(19660, 20060, R, 5.4, X)
    ring = lambda m, l, r, k=9: walls.over(T, way, [way.plan(m + r * math.cos(6.283 * i / k), l + r * math.sin(6.283 * i / k)) for i in range(1, k + 1)], D, seed=m, clear=4.8)      # (sheepfolds)
    for m, l, r in ((5490, -19, 7.5), (10720, 20, 7), (14330, 17, 7.5), (15380, 18, 7), (18080, -30, 9)): ring(m, l, r)
    walls.over(T, way, [way.plan(17160, 7.5), way.plan(17160, 27), way.plan(17200, 28), way.plan(17241, 27), way.plan(17241, 7.5)], D, seed=17, clear=6.5)      # (round the yard of the inn)
    W(13900, 14120, R, 5.4, D, gates=(14010,)); W(12180, 12330, L, 5.6, D)
    # old boundary walls that climb straight over the moor: they give the hills their size
    for m, l0, l1, lean in ((3360, -7, -210, 40), (4160, 7, 190, -40), (5230, -7, -230, -50), (5890, 7, 200, 40), (7280, -7, -190, 30), (12020, -8, -200, 40), (13560, -8, -210, -40), (14440, -9, -180, 30), (15150, -8, -230, -50), (16150, 7, 170, 40)): walls.over(T, way, [way.plan(m, l0), way.plan(m + lean * .5, (l0 + l1) / 2), way.plan(m + lean, l1)], D, seed=m, clear=5)
