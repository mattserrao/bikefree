"""What stands along the way, chapter by chapter: the bridges and the river, the town, the relics of the logging days, the signs, the lanterns of the last grove, the people and the small finds."""
import math, random
from . import plan, way

OVER = 19060
TRUSS, COVERED, CREEK, DYER = (4469, 4565), (5311, 5361), (14528, 14552), (15636, 15766)


def apply(S, api):
    END, FIN, US = api['END'], api['FIN'], api['US']; I = []; R = random.Random(5)
    def put(asset, m, right, face='road', rot=0, scale=1., **o): I.append({'asset': asset, 'atM': round(m, 2), 'side': 'left' if right < 0 else 'right', 'lat': round(abs(right), 2), 'face': face, **({'rot': rot} if rot else {}), **({'scale': scale} if scale != 1 else {}), **o})
    sign = lambda a, m, right=6.9, turn=-8, k=1.15: put(a, m, right, 'along', 180 + (turn if right > 0 else -turn), k)      # (its face to whoever comes)
    deck = lambda m, up=0.: round(way.ele(m) + up, 2)
    # ---- the river
    river = lambda n, w, **o: {'path': [list(way.latlon(*way.xz(*plan.ll(x, y)))) for x, y in plan.river(n)[::3]], 'widthM': w, 'color': '#2a4f42', 'shallow': '#5d7f62', 'bar': '#a59d8a', 'foam': .28, 'depthM': 1.55, 'stepM': 14, **o}
    S['gorgeRiver'] = [river('southFork', 44), river('eel', 66)]
    # ---- the bridges
    S['bridges'] = [{'fromM': TRUSS[0], 'toM': TRUSS[1], 'name': 'The old steel bridge', 'style': 'quay'}, {'fromM': COVERED[0], 'toM': COVERED[1], 'name': 'The covered bridge', 'style': 'quay'}, {'fromM': CREEK[0], 'toM': CREEK[1], 'name': 'Creek bridge'}, {'fromM': DYER[0], 'toM': DYER[1], 'name': 'Dyerville Bridge', 'arch': True}]
    S['bridgeColors'] = {'structure': '#77695a', 'rail': '#c4bdac'}
    for m in (4493, 4541): put('truss', m, .01, 'along', y=deck(m), lean=0, foot=False)
    put('pier', 4517, .01, 'along', y=deck(4517), foot=False); put('covered', 5336, .01, 'along', y=deck(5336), foot=False); [put('pier', m, .01, 'along', y=deck(m), foot=False) for m in (5312, 5360)]
    for a, b in (TRUSS, COVERED):
        for m in (a - 4.2, b + 4.2): [put('wing', m, q * 6.0, foot=False, y=deck(m, -.02)) for q in (-1, 1)]
    # ---- signs
    sign('sg_avenue', 46, 7.4); sign('sg_tree', 2790); sign('sg_river', 4392); sign('sg_fallen', 6556); sign('sg_burn', 7962); sign('sg_mill', 9990); sign('sg_elk', 12030, -7.2); sign('sg_dyer', 14470); sign('sg_founders', 14985, 7.4, k=1.3); sign('sg_last', 17990)
    # ---- 1 fog: what one hardly sees
    put('owl', 1010, -8.6, scale=1.25); put('bench', 652, -7); put('rails', 420, 7.4, 'road')
    for m in range(424, 480, 4): put('rails', m, 7.4)
    # ---- 2 the tree
    for k, (m, r, a) in enumerate(((2940, 7.4, 200), (2944, 8.6, 160), (3008, -8.6, 20), (3040, 7.6, 190))): put(f'walker{k}', m, r, rot=a)
    put('bench', 3052, 8.4); put('slab', 2895, -10.5, 'along', 180 + 24, 1.25)
    for m in range(2860, 2972, 4): put('rails', m, -7.2); put('rails', m, 7.2) if m > 2900 else None
    # ---- 3 the river bar: canoes, tents, a fire, driftwood
    for a, m, r, t in (('canoe0', 4400, -24, 60), ('canoe1', 4404, -27, 48), ('canoe2', 4640, 15, 100), ('canoe0', 4646, 17.5, 112), ('canoe0', 4700, 34, 20), ('canoe1', 4980, 14, 75), ('canoe2', 4986, 16, 88), ('canoe0', 4993, 17, 64), ('canoe1', 5260, 24, 70), ('tent', 5060, 21, 30), ('tent', 5074, 25, -10), ('driftwood', 5110, 15, 60), ('driftwood', 4890, 18, 20), ('tent', 4738, 19, 30), ('tent', 4756, 18, -20), ('tent', 4730, 25, 60), ('driftwood', 4660, 40, 20), ('driftwood', 4830, 44, 70), ('driftwood', 5180, 42, 140), ('driftwood', 4380, -36, 50), ('driftwood', 3700, -44, 30)): put(a, m, r, rot=t, scale=1.2)
    for k in range(44): m = R.choice((R.uniform(4350, 4450), R.uniform(4590, 5290))); put(f'rocks{k % 2}', m, (-1 if m < 4450 else 1) * R.uniform(12, 58), rot=R.uniform(0, 360), scale=round(R.uniform(.7, 1.7), 2))
    # ---- 4 the fallen giant
    put('walker2', 6700, 4.6, rot=8); put('walker3', 6702, 5.0, rot=-20); put('slug', 7012, 7.4, rot=8, scale=1.3); put('bench', 6804, -7)
    # ---- 6 the logging show
    put('donkey', 10190, 13, rot=24, scale=1.2); put('logdeck', 10262, 13.5, 'along', 0, 1.0); put('logdeck', 10585, -14, 'along', 0, 1.1); put('loco', 10490, -11.5, scale=1.15); put('loghouse', 11010, 12.5, rot=6, scale=1.1); put('bench', 11024, 8.6); put('slab', 10460, 9.4, 'along', 180, 1.2)
    # ---- 7 the town
    T0, T1 = plan.TOWN; put('townbear', T0 + 26, 9.2, 'along', 180 - 26, 1.0); put('bears', 11588, -8.6, scale=1.25); put('bear', 11621, 8.4, scale=1.2); put('bear', 11666, -8.4, scale=1.15); put('bear', 11524, 8.4, scale=1.1); put('slab', 11742, 9.5, 'along', 180 - 18, 1.2); put('logdeck', 11856, 17, 'along', 4, 1.0); put('logdeck', 11758, -14.5, 'along', 0, 1.1); put('bear', 11741, -9.5, scale=1.3); put('bench', 11736, -8.5)
    rows_ = {'left': (11414, [('rt_watertower', 24), ('rt_craftsman', 13), ('rt_cabin', 14), ('rt_victoria', 13), ('rt_burl', 11), ('rt_front', 11), ('rt_front2', 11), ('rt_gas', 11.5), ('rt_motel', 14), ('rt_front2', 11), ('rt_front', 11), ('rt_craftsman', 14), ('rt_victoria', 14), ('rt_cabin', 15), ('rt_cabin', 15), ('rt_craftsman', 16)]),
             'right': (11442, [('rt_cabin', 14), ('rt_victoria', 13), ('rt_craftsman', 14), ('rt_cabin', 14), ('rt_chapel', 17), ('rt_victoria', 13), ('rt_front', 11), ('rt_front2', 11), ('STORE', 0), ('rt_burl', 11), ('rt_front', 11), ('rt_craftsman', 13), ('rt_cabin', 14), ('rt_victoria', 14), ('rt_cabin', 16)])}
    WIDE = {'rt_watertower': 6, 'rt_craftsman': 13, 'rt_cabin': 11, 'rt_victoria': 12, 'rt_burl': 14, 'rt_front': 12, 'rt_front2': 12, 'rt_gas': 16, 'rt_motel': 32, 'rt_chapel': 11, 'STORE': 17}; homes = []
    for sd, (m, L) in rows_.items():
        for k, (a, off) in enumerate(L):
            w = WIDE[a]; m += w / 2
            if a == 'STORE': store = m
            else: homes.append({'asset': a, 'atM': round(m, 1), 'side': sd, 'offM': off, 'turn': 0, **({'yard': True} if a in ('rt_cabin', 'rt_victoria', 'rt_craftsman') else {})})
            if a in ('rt_front', 'rt_front2', 'rt_burl'): n = len([q for q in I if q['asset'].startswith('nm_')]); put('nm_' + ('burl' if a == 'rt_burl' else ('diner', 'tackle', 'bakery', 'gifts')[n % 4]), m - 1.2, (-1 if sd == 'left' else 1) * (off - .16), foot=False)
            m += w / 2 + (9 if a in ('rt_cabin', 'rt_victoria', 'rt_craftsman') else 3.5)
    homes += [{'asset': 'rt_mill', 'atM': 11790, 'side': 'right', 'offM': 26, 'turn': 0}, {'asset': 'rt_watertower', 'atM': 11824, 'side': 'right', 'offM': 17, 'turn': 0}]
    homes += [{'asset': 'rt_cabin', 'atM': 16215, 'side': 'left', 'offM': 15, 'turn': 0, 'yard': True}]
    S['homes'] = {'set': 'redwoodtown', 'seed': 7, 'place': homes}; put('store', store, 13.5); print('store', store, 'row ends', homes[15]['atM'], homes[-3]['atM'])
    for m in (11432, 11474, 11516, 11558, 11600, 11642, 11684, 11726): put('lantern', m, -6.2 if (m // 2) % 2 else 6.2)
    # ---- 8 the elk's meadow: a rail fence along its edge, open where they cross
    for a, b in ((12036, 12600), (13340, 13500), (13640, 13980)):
        for m in range(a, b, 4): put('rails', m, -7.4)
    # ---- 9 Founders Grove
    G = plan.GROVE + 14
    for k, f in enumerate((8, 17, 26, 35, 44)): f_ = math.radians(f); put(f'walker{(k * 2 + 1) % 5}', G - 11.6 * math.cos(f_), 14.6 - 11.6 * math.sin(f_), 'along', -f, 1.05)      # (a half ring of people looking up, clear of the roots)
    for k, (m, r, a) in enumerate(((15266, -8, 200), (15268, -9.2, 170), (15352, 8, 150), (15238, 8.4, 190), (15440, -7.6, 10))): put(f'walker{k}', m, r, rot=a)
    for m in range(15250, 15286, 4): put('boardwalk', m, 8.4); 
    for m in range(15334, 15420, 4): put('boardwalk', m, 8.4)
    put('bench', 15390, -7); put('slab', 15205, 9.6, 'along', 180 - 20, 1.25); (lambda b, h: put('cub', b['atM'] - .5, b['right'] + (b['r'] * .97 + b['r'] * .52 * math.exp(-h / (b['r'] * .62))) * 1.02 + .20, 'road', scale=1.35, up=h, held=False))(next(b for b in plan.BOLES if b['atM'] == 15405), 3.0)
    # ---- 10 the fern canyon and its fall
    C0, C1 = plan.CANYON; mid = (C0 + C1) / 2; k = 0; m = C0 + 4.
    while m < C1:
        put('ferngrotto' if abs(m - mid) < 4.1 else f'fernwall{k % 3}', m, -8.1, rot=0, foot=False, scale=1.0); m += 8.2 if k % 2 else 8.0; k += 1
    m = C0 + 10.; k = 0
    while m < C1 - 10: put(f'fernwall{(k + 1) % 3}', m, 8.2, foot=False, scale=(.80, .72, .84)[k % 3]); m += 6.3; k += 1
    g = min((q for q in I if q['asset'] == 'ferngrotto'), key=lambda q: q['atM']); S['veilFalls'] = [{'at': list(way.at(g['atM'], -8.6)), 'bearing': round((way.head(g['atM']) + 90) % 360, 1), 'y': -.3, 'sheets': [[0, 4.5, 1.0, 1.7, -1.9, .3], [.9, 4.3, .45, .9, -1.8, .5]], 'spray': 1.4, 'poolM': 2.6, 'tone': [.50, .58, .60]}]; S['veilFalls'].append({**S['veilFalls'][0], 'y': 4.3, 'sheets': [[0, 5.6, .5, 1.0, -5.2, -2.0], [-.4, 5.5, .3, .8, -5.1, -1.9]], 'spray': .4}); put('fallrocks', g['atM'], -7.6, foot=False)
    put('walker3', mid + 6, 5.6, rot=200); put('walker0', mid + 7.4, 5.9, rot=170)
    # ---- 11 a camp in the dusk, and the trunk over the road
    for a, m, r, t in (('campfire', 18330, -15, 0), ('glowtent', 18316, -19, 30), ('glowtent', 18334, -22.5, -8), ('glowtent', 18349, -17.5, -40)): put(a, m, r, rot=t, scale=1.15)
    for k, (m, r, t) in enumerate(((18326.5, -13.2, 140), (18333.5, -13.4, 215), (18335, -16.5, 285))): put(f'walker{k}', m, r, rot=t)
    put('overlog', OVER, .01, 'along', y=deck(OVER), foot=False)
    # ---- 12 the last grove: lanterns on posts, candles at the feet of the boles
    for k, m in enumerate(range(18240, int(END) - 20, 34)): put('lantern', m, 5.7 if k % 2 else -5.7, scale=1.1)
    for m in range(18620, int(END), 13): put('candle', m, R.choice((-1, 1)) * R.uniform(4.6, 7.4), rot=R.uniform(0, 360), scale=round(R.uniform(1, 1.5), 2))
    for b in plan.BOLES:
        if b['atM'] > 18600:
            for a in (-1.1, -.35, .4, 1.1): (abs(abs(b['right']) - math.cos(a) * (b['r'] * 1.75 + .5)) > 3.9) and put('candle', b['atM'] + math.sin(a) * (b['r'] * 1.75 + .5), b['right'] - math.copysign(math.cos(a) * (b['r'] * 1.75 + .5), b['right']), scale=1.3)
    [put('lantern', m, r) for m, r in ((17560, 6.2), (17690, -6.2), (17850, 6.2), (17990, -6.2), (18120, 6.2))]; la0, lo0 = way.at(way.END, 0); la1, lo1 = way.at(way.END - 10, 0); on = lambda p, r: (lambda k: [la0 + (la0 - la1) * k[0] / 10 , lo0 + (lo0 - lo1) * k[0] / 10])((p, r)); far = []
    for p, r in ((36, 6), (56, -6), (80, 6), (104, -6)): h = math.radians(way.head(way.END - 5)); la, lo = on(p, r); la -= math.sin(h) * r / 111320; lo += math.cos(h) * r / (111320 * math.cos(math.radians(la))); far.append([la, lo]); I.append({'asset': 'lantern', 'atM': round(END - 1, 2), 'side': 'left' if r < 0 else 'right', 'lat': 6, 'll': [round(la, 7), round(lo, 7)], 'yaw': round(-math.degrees(h) + (90 if r > 0 else -90), 1), 'scale': 1.1})
    pts = []
    for q in I:
        if q['asset'] in ('lantern', 'candle') and q['atM'] > 12000 and 'll' not in q: s = -1 if q['side'] == 'left' else 1; l = q['lat'] - (.72 * q.get('scale', 1) if q['asset'] == 'lantern' else 0); pts.append((q['atM'], [*way.at(q['atM'], s * l), round((2.95 if q['asset'] == 'lantern' else .22) * q.get('scale', 1), 2)]))
    pts.sort(key=lambda q: q[0]); S['lampRise'] = {'lamps': {'fromM': 17450, 'fullM': 19700, 'points': [p for _, p in pts], 'colors': ['#ffb45a', '#ffc97a', '#ff9f4a'], 'sizeM': .62, 'k': 1.2}, 'wakeAt': .1}
    S['lampPools'] = {'fromM': 17480, 'points': [[*way.at(q['atM'], (-1 if q['side'] == 'left' else 1) * (q['lat'] - (1.2 if q['asset'] == 'lantern' else 0))), 6.5 if q['asset'] == 'lantern' else 2.6, 1 if q['asset'] == 'lantern' else .8] for q in I if q['asset'] in ('lantern', 'candle') and q['atM'] > 12000 and 'll' not in q] + [[*p, 6.5, 1] for p in far] + [[*way.at(OVER, 0), 7.5, .9], [*way.at(18330, -15), 8, 1]]}
    S['roadKit'] = {'kit': 'models/giants/street.json', 'items': I, 'lie': {'rails': 4, 'boardwalk': 4}, 'bare': [[4400, -25, 9], [4745, 19, 13], [18333, -17, 12], [10190, 13, 8], [10262, 13, 10], [10585, -14, 10], [10490, -12, 13], [11010, 12.5, 9], [11856, 17, 11], [T0 + 26, 9.2, 4], [G, 7, 5], [2940, 7.6, 5]]}
    S['kits'] = ['models/nextregions/redwoods.json']; S['place'] = [api['put']('rw_picknick', m, sd, l, clearM=3) for m, sd, l in ((4766, 'right', 14), (4778, 'right', 17), (11750, 'right', 11), (15222, 'left', 11), (640, 'right', 18))] + [api['put']('rw_laster', 11762, 'right', 9.5, facing='along', clearM=5)]
    S['paving'] = [{'fromM': 11570, 'toM': 11645, 'reachM': 9, 'color': '#8d8272', 'mesh': False, 'town': False}]
    # ---- the road: smooth in the fog, patched under the trees, worn planks' colour in town
    api['zones'](S, (0, 4460, {'surface': 'worn', 'tone': .96, 'pavedM': 6.2, 'centre': 1, 'patches': .25}), (4460, 5900, {'surface': 'worn', 'tone': 1.14, 'pavedM': 6.2, 'centre': 1, 'patches': .1}), (5900, 11380, {'surface': 'patched', 'tone': 1.0, 'pavedM': 6.2, 'centre': 1, 'patches': .4}), (11380, 11860, {'surface': 'fresh', 'tone': 1.05, 'pavedM': 7.4, 'edges': True, 'centre': 1}), (11860, 14900, {'surface': 'worn', 'tone': 1.08, 'pavedM': 6.2, 'centre': 1, 'patches': .2}), (14900, END, {'surface': 'fresh', 'tone': .95, 'pavedM': 6.2, 'centre': 1}))
    # ---- race and people: crowds only at the start, in town and at the finish; elsewhere a handful, or nobody
    D = S['raceDay']; c = lambda a, b, per, rows, cheer, name, **o: {'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'cheer': cheer, 'name': name, 'flags': .1, **o}
    D['crowd'] = [c(6, 90, .5, 2, .8, 'Myers Flat'), c(11566, 11590, .4, 1, .9, 'Weott', barrier=False), c(FIN - 90, END - 2, .9, 2, .95, 'The last grove')]
    D['barriers'] = [{'fromM': 0, 'toM': 60}, {'fromM': FIN - 88, 'toM': END}]; D['paint'] = []; D['kom'] = []
    for k in ('camps', 'helicopter', 'perches'): D.pop(k, None)
    S['boards'] = [b for b in S['boards'] if b.get('atM', 0) > 1e9]
    S['roadsidePeople'] = [{'atM': 4746, 'side': 'right', 'lat': 14, 'count': 7, 'pose': 'sit', 'face': 'around'}, {'atM': 4690, 'side': 'right', 'lat': 11, 'count': 5, 'pose': 'cheer', 'face': 'road'}, {'atM': 11638, 'side': 'right', 'lat': 8, 'count': 4, 'pose': 'talk', 'face': 'around'}, {'atM': 11676, 'side': 'left', 'lat': 8.4, 'count': 4, 'pose': 'cheer', 'face': 'road'}]
    S['burns'] = [{'name': 'The burned grove', 'lat': way.at(8920)[0], 'lon': way.at(8920)[1], 'lengthM': 2150, 'widthM': 520, 'angle': round(way.head(8920) % 180, 1)}]
    from .paint import BOX
    S['landPaint'] = {'file': 'textures/land/giants.webp', 'box': BOX, 'nearM': 3.8}
    S['roadStub'] = {'lengthM': 5}      # (the road's own surface goes on)
    S['finishView'] = {'coastM': 26, 'brakeMps2': 3.4, 'side': 'left', 'pushM': 4, 'liftM': 5.5, 'pitchDeg': 14, 'arcM': 7, 'arcUpM': 3, 'bearingDeg': round((way.head(END - 30) + 172) % 360, 1)}      # (back along the lanterns and the lit trunks)
