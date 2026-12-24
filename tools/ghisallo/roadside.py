"""What stands beside the road: long walls instead of loose lengths, narrow pavements, the villages' houses, villa gardens, small finds, the chapel's square."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__)); WALLS = json.load(open(os.path.join(HERE, 'walls.json')))
STREETS = [(2970, 3216), (3880, 4420), (8790, 9050), (11290, 11650)]      # closed on both sides: nothing of ours in them
TOWN = [(3556, 3880), (4420, 4738)]                                      # the ways into Bellagio and out of it
other = {'left': 'right', 'right': 'left'}; sign = {'left': -1, 'right': 1}


def minus(spans, holes, pad=0, least=18):
    """spans without the holes        pure"""
    out = [tuple(q) for q in spans]
    for a, b in holes: out = [r for s, e in out for r in ((s, min(e, a - pad)), (max(s, b + pad), e)) if r[1] - r[0] >= least]
    return sorted(out)


def apply(S, api):
    put, END, FIN = api['put'], api['END'], api['FIN']; P = S['place']; S['kits'] = S['kits'] + ['models/ghisallo/lario.json']
    P[:] = [q for q in P if not (q['asset'] in ('it_muretto', 'it_ghisallo', 'it_gozzo') or q['asset'] == 'it_villa' and q.get('atM', 0) < 2000)]
    row = lambda a, m, sd, lat, **o: put(a, round(m, 1), sd, lat, facing='along', rot=90, unlessBuilt=2, keep=True, **o)

    # one parapet each where the land falls away (guardwalls build wherever dropM allows: here everywhere but in the gaps)
    stones = S['mountainRoad']['guardwalls'][0]['stones']; walls = []; ends = []
    for sd in ('left', 'right'):
        spans = minus(WALLS['drop'][sd], STREETS + TOWN + [(FIN - 330, END)], 3, 30); gaps = []; at = 0
        for a, b in spans: gaps.append({'fromM': at, 'toM': a, 'side': sign[sd]}); at = b; ends += [(a - 1, sd), (b + 2.4, sd)]
        walls.append({'fromM': 0, 'toM': END, 'dropM': -99, 'segmentM': 2.6, 'openingM': .015, 'stones': stones, 'gaps': [*gaps, {'fromM': at, 'toM': END, 'side': sign[sd]}, {'fromM': -1, 'toM': END + 1, 'side': -sign[sd]}]})
    S['mountainRoad']['guardwalls'] = walls; S.pop('hairpinWalls', None)
    P += [put('gh_pilastro', round(m, 1), sd, 4.85, keep=True) for m, sd in ends if 20 < m < END - 30]

    # dry stone at the foot of the bank, on the climb and by the gardens; villa gardens by the lake and out of Bellagio
    gardens = [(1596, 1704, 'right', 7.6), (2560, 2700, 'right', 7.6), (4760, 5000, 'right', 6.9), (5060, 5330, 'left', 6.9), (9330, 9470, 'right', 6.9), (13010, 13120, 'left', 6.9)]
    for sd in ('left', 'right'):
        for a, b in minus(WALLS['bank'][sd], STREETS + TOWN + [(0, 1420), (FIN - 420, END)] + [(q[0], q[1]) for q in gardens if q[2] == sd] + [tuple(q) for q in WALLS['drop'][sd]], 4):
            n = int((b - a) / 3); P += [row('gh_secco_muretto', a + 1.5 + 3 * i, sd, 6.3) for i in range(n)]; P += [put('gh_pilastro', round(m, 1), sd, 6.3, keep=True) for m in (a - .3, a + 3 * n + .3)]
    for a, b, sd, lat in gardens:
        n = int((b - a) / 3)
        for i in range(n): P.append(row('gh_cancello_muretto' if i % 15 == 8 else 'gh_siepe_muretto' if (i // 15) % 3 == 2 else 'gh_giardino_muretto', a + 1.5 + 3 * i + (0 if i % 15 != 8 else 0), sd, lat))
        P += [put('gh_pilastro', round(m, 1), sd, lat, keep=True) for m in (a - .3, a + 3 * n + .3)]

    # pavements as wide as people need, houses and gardens behind them
    S['paving'] = sorted([q for q in S['paving'] if q.get('pattern') == 'slab'] + [{'fromM': a, 'toM': b, 'reachM': r, 'color': '#a09584', 'pattern': 'slab'} for a, b, r in ((3556, 3880, 6.6), (4420, 4738, 6.6), (9050, 9240, 6.4), (11180, 11290, 6.4), (FIN - 40, END, 17))], key=lambda q: q['fromM'])
    S['andenes']['zones'] = [[3560, 3874], [4426, 4736], [8750, 8784], [9056, 9240], [11180, 11284], [FIN - 40, END]]
    S['homes'] = {'set': 'lakes', 'map': True, 'seed': 851, 'villages': [{'fromM': 3562, 'toM': 3872, 'setbackM': 8.2, 'houses': ['lb_casa', 'lb_loggia', 'lb_villa', 'lb_casa'], 'sheds': 0, 'yards': False}, {'fromM': 4432, 'toM': 4734, 'setbackM': 8.2, 'houses': ['lb_casa', 'lb_loggia', 'lb_villa', 'lb_casa'], 'sheds': 0, 'yards': False},
                                               {'fromM': 9062, 'toM': 9236, 'setbackM': 8.4, 'houses': ['lb_loggia', 'lb_cascina', 'lb_casa'], 'sheds': .3}, {'fromM': 11120, 'toM': 11280, 'setbackM': 8.4, 'houses': ['lb_loggia', 'lb_casa', 'lb_villa'], 'sheds': .3}, {'fromM': 2740, 'toM': 2950, 'setbackM': 10, 'houses': ['lb_loggia', 'lb_villa', 'lb_casa'], 'sheds': .2}],
                  'fields': [{'fromM': 4790, 'toM': 5340, 'side': 'right', 'offM': [9, 46], 'asset': ['fm_ulivi', 'fm_vigna']}, {'fromM': 5060, 'toM': 5600, 'side': 'left', 'offM': [9, 46], 'asset': ['fm_vigna', 'fm_ulivi']}, {'fromM': 9760, 'toM': 9960, 'side': 'left', 'offM': [9, 40], 'asset': ['fm_vigna', 'fm_meli']}, {'fromM': 10560, 'toM': 10860, 'side': 'right', 'offM': [9, 44], 'asset': ['fm_meli', 'fm_vigna']}]}
    for m in range(3580, 3870, 58): P += [put('it_tavolini', m, 'right', 6.4, clearM=3, keep=True)] if m % 116 == 80 % 116 else [put('it_vaso', m, 'left', 6.0, keep=True)]
    P += [put('it_lampione', m, sd, 4.75, keep=True) for a, b in TOWN for m in range(a + 14, b, 34) for sd in (('left', 'right')[(m // 34) % 2],)]

    # the villa on its terrace, cypresses before it
    P.append(put('it_villa', 1650, 'right', 25, clearM=20, keep=True))
    S['treeRows'] = (S.get('treeRows') or []) + [{'fromM': 1600, 'toM': 1702, 'everyM': 8.5, 'lateralM': 10.2, 'sides': ['right'], 'species': ['cipresso0', 'cipresso1'], 'scale': .9, 'gap': 0}, {'fromM': 5066, 'toM': 5330, 'everyM': 11, 'lateralM': 8.6, 'sides': ['left'], 'species': ['cipresso1', 'cipresso2'], 'scale': .9, 'gap': .1}]

    # small finds: a launch being varnished by the water, chestnuts roasting at Guello, the old champions' bikes at the chapel
    P += [put('gh_barca', 3600, 'left', 10.4, rot=68, clearM=5, keep=True), put('it_gozzo', 3612, 'left', 9.5, rot=80, keep=True), put('it_gozzo', 3617, 'left', 9.9, rot=74, keep=True)]
    P += [put('gh_castagne', 9078, 'right', 6.9, clearM=3, keep=True), put('gh_castagne', FIN - 62, 'left', 9.5, clearM=3, keep=True), put('gh_bici', FIN + 34, 'left', 8.2, clearM=2, keep=True, rot=0)]
    P.append({'asset': 'gh_santuario', 'lat': 45.92422, 'lon': 9.26776, 'faceRoad': True, 'frontM': 13.5, 'clearM': 20, 'keep': True})
