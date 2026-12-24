"""What stands beside the road: long walls instead of loose lengths, narrow pavements, the villages' houses, villa gardens, small finds, the chapel's square."""
import json, os, subprocess
import numpy as np
from .life import CHAPEL
from .way import W

HERE = os.path.dirname(os.path.abspath(__file__)); WALLS = json.load(open(os.path.join(HERE, 'walls.json')))
F = np.array([list(map(float, l.split())) for l in subprocess.run(['node', os.path.join(HERE, 'frames.mjs')], capture_output=True, text=True, check=True).stdout.split('\n')])      # (frames.mjs: x, z and the way to the right, every .25 m)
STREETS = [(2970, 3216), (3642, 4600), (8790, 9050), (11290, 11650)]      # closed on both sides: nothing of ours in them
TOWN = [(3556, 3642), (4600, 4738)]                                      # the ways into Bellagio and out of it
other = {'left': 'right', 'right': 'left'}; sign = {'left': -1, 'right': 1}


def minus(spans, holes, pad=0, least=18):
    """spans without the holes        pure"""
    out = [tuple(q) for q in spans]
    for a, b in holes: out = [r for s, e in out for r in ((s, min(e, a - pad)), (max(s, b + pad), e)) if r[1] - r[0] >= least]
    return sorted(out)


def apply(S, api):
    put, END, FIN = api['put'], api['END'], api['FIN']; P = S['place']; S['kits'] = S['kits'] + ['models/ghisallo/lario.json']
    P[:] = [q for q in P if not (q['asset'] in ('it_muretto', 'it_ghisallo', 'it_gozzo') or q['asset'] == 'it_villa' and q.get('atM', 0) < 2000)]
    row = lambda a, m, sd, lat, **o: put(a, round(m, 2), sd, lat, facing='along', rot=90, keep=True, lean=True, roadYM=o.pop('up', 0), **o)      # (at the road's height and with its grade, so that no length steps above the next; the foot reaches 2 m down)
    def along(a, b, sd, lat):      # the metres at which lengths of 3 m stand end to end on a line `lat` m from the middle: each begins where the last one ends, on the road as the ride draws it (its heading steps a little every 10 m, and lengths laid by a smooth line parted there)
        out = []; m = a + 1.5; c = lambda m: (lambda f: (f[:2] + f[2:] * sign[sd] * lat, np.array([f[3], -f[2]])))(F[min(len(F) - 1, int(round(m * 4)))])
        while m <= b - 1.25:
            out.append(round(m, 2)); p, t = c(m); end = p + 1.5 * t; ok = [m + .25 * k for k in range(2, 16) if (lambda q, u: float((q - 1.5 * u - end) @ t))(*c(m + .25 * k)) <= .08]; m = ok[-1] if ok else m + 1
        return out
    pier = lambda m, sd, lat: put('gh_pilastro', round(m, 1), sd, lat, keep=True, roadYM=0)

    # one parapet each where the land falls away (guardwalls build wherever dropM allows: here everywhere but in the gaps)
    stones = S['mountainRoad']['guardwalls'][0]['stones']; gaps = []; ends = []
    for sd in ('left', 'right'):
        spans = minus(WALLS['drop'][sd], STREETS + TOWN + [(FIN - 330, END)] + ([(12905, 13000)] if sd == 'right' else []), 3, 30); at = 0
        for a, b in spans: gaps.append({'fromM': at, 'toM': a, 'side': sign[sd]}); at = b; ends += [(a - 1, sd), (b + 2.4, sd)]
        gaps.append({'fromM': at, 'toM': END, 'side': sign[sd]})
    S['mountainRoad']['guardwalls'] = [{'fromM': 0, 'toM': END, 'dropM': -99, 'segmentM': 2.6, 'openingM': .015, 'stones': stones, 'gaps': gaps}]; S['cables'] = {**S['cables'], 'power': False}; S.pop('hairpinWalls', None)
    P += [pier(m, sd, 4.85) for m, sd in ends if 20 < m < END - 30]

    # dry stone at the foot of the bank, on the climb and by the gardens; villa gardens by the lake and out of Bellagio
    gardens = [(1596, 1704, 'right', 6.6), (2560, 2700, 'right', 6.4), (3420, 3553, 'right', 6.2), (3558, 3640, 'right', 6.4), (2750, 2966, 'left', 6.2), (2750, 2966, 'right', 6.2), (3217, 3245, 'left', 6.2), (3217, 3245, 'right', 6.2), (9054, 9190, 'left', 6.2), (9104, 9190, 'right', 6.2), (9250, 9470, 'left', 6.2), (9700, 9900, 'right', 6.2), (4604, 4744, 'left', 6.4), (4604, 4744, 'right', 6.4), (4764, 5000, 'right', 6.2), (5060, 5330, 'left', 6.2), (9250, 9470, 'right', 6.2), (13010, 13120, 'left', 6.2)]
    for sd in ('left', 'right'):
        for a, b in minus(WALLS['bank'][sd], STREETS + TOWN + [(0, 2060), (9062, 9100), (FIN - 420, END)] + [(q[0], q[1]) for q in gardens if q[2] == sd] + [tuple(q) for q in WALLS['drop'][sd] + WALLS['built'][sd]], 4):
            ms = along(a, b, sd, 5.6); P += [row('gh_secco_muretto', m, sd, 5.6) for m in ms]; P += [pier(m, sd, 5.6) for m in (ms[0] - 1.8, ms[-1] + 1.8)]
    for a, b in ((225, 1560), (1722, 2052)): ms = along(a, b, 'right', 6.1); P += [row('gh_secco_muretto', m, 'right', 6.1) for m in ms] + [pier(m, 'right', 6.1) for m in (ms[0] - 1.8, ms[-1] + 1.8)]      # at the foot of the cliff
    for a, b, sd, lat in [(a, b, sd, lat) for a0, b0, sd, lat in gardens for a, b in minus([(a0, b0)], WALLS['built'][sd], 1, 12)]:
        ms = along(a, b, sd, lat); n = len(ms)
        for i, m in enumerate(ms): P.append(row('gh_cancello_muretto' if i % 15 == 8 and n > 12 and a < 4000 else 'gh_siepe_muretto' if (i // 15) % 3 == 2 or 3555 < a < 3645 or 4600 < a < 4750 or 9000 < a < 9950 or 3215 < a < 3250 else 'gh_giardino_muretto', m, sd, lat))
        P += [pier(m, sd, lat) for m in (ms[0] - 1.8, ms[-1] + 1.8)]

    # pavements as wide as people need, houses and gardens behind them
    S['paving'] = sorted([q for q in S['paving'] if q.get('pattern') == 'slab'], key=lambda q: q['fromM']) + [{'fromM': 13386, 'toM': END, 'reachM': 42, 'color': '#a09584', 'pattern': 'slab', 'mesh': False}]      # (the chapel's square is a model of its own: nothing grows there)
    S['sites'] = [*S['sites'], {'name': 'Il sagrato', 'lat': round(float(W.at(13418, -24)[0]), 6), 'lon': round(float(W.at(13418, -24)[1]), 6), 'widthM': 78, 'lengthM': 78, 'angle': 0, 'levelM': 750.1}]
    S['andenes']['zones'] = [[FIN - 40, END]]      # (a flat grey strip with open ends beside the good asphalt: verge and hedge instead)
    for q in S['paving']: q['reachM'] = 6.6 if q['toM'] in (3216, 3877, 4600) else q['reachM']      # (no slabs past the last house)
    S['homes'] = {'set': 'lakes', 'map': True, 'seed': 851, 'yards': False, 'villages': [{'fromM': 3562, 'toM': 3638, 'sides': ['right'], 'setbackM': 8.2, 'houses': ['lb_casa', 'lb_loggia', 'lb_villa', 'lb_casa'], 'sheds': 0, 'yards': False}, {'fromM': 4606, 'toM': 4734, 'setbackM': 8.2, 'houses': ['lb_casa', 'lb_loggia', 'lb_villa', 'lb_casa'], 'sheds': 0, 'yards': False},
                                               {'fromM': 9062, 'toM': 9236, 'setbackM': 8.4, 'houses': ['lb_loggia', 'lb_cascina', 'lb_casa'], 'yards': False}, {'fromM': 11120, 'toM': 11280, 'setbackM': 8.4, 'houses': ['lb_loggia', 'lb_casa', 'lb_villa'], 'yards': False}, {'fromM': 2740, 'toM': 2950, 'setbackM': 10, 'houses': ['lb_loggia', 'lb_villa', 'lb_casa'], 'yards': False}],
                  'fields': [{'fromM': 4790, 'toM': 5340, 'side': 'right', 'offM': [9, 46], 'asset': ['fm_ulivi', 'fm_vigna']}, {'fromM': 5060, 'toM': 5600, 'side': 'left', 'offM': [9, 46], 'asset': ['fm_vigna', 'fm_ulivi']}, {'fromM': 9760, 'toM': 9960, 'side': 'left', 'offM': [9, 40], 'asset': ['fm_vigna', 'fm_meli']}, {'fromM': 10560, 'toM': 10860, 'side': 'right', 'offM': [9, 44], 'asset': ['fm_meli', 'fm_vigna']}, {'fromM': 12860, 'toM': 13000, 'side': 'left', 'offM': [12, 48], 'asset': ['fm_vigna', 'fm_meli']}, *[{'fromM': a, 'toM': b, 'side': sd, 'offM': [11, 58], 'asset': ['fm_fascia'], 'extras': 0, 'crop': 1, 'steep': 5} for a, b, sd in ((9720, 9990, 'right'), (10180, 10490, 'right'), (11690, 11980, 'right'), (12100, 12430, 'right'), (3240, 3420, 'right'))], {'fromM': 5480, 'toM': 5620, 'side': 'right', 'offM': [9, 40], 'asset': ['fm_ulivi']}]}
    P += [put('it_tavolini', 3628, 'left', 6.6, clearM=3, keep=True), put('it_vaso', 3575, 'left', 6.0, keep=True), put('it_vaso', 3590, 'left', 6.0, keep=True)]
    P[:] = [{**q, 'asset': 'gh_lampione'} if q['asset'] == 'it_lampione' else q for q in P if not (q['asset'] == 'it_lampione' and q['atM'] < 2500 and int(q['atM']) // 62 % 2)]      # (half as many on the lake road)
    P += [put('gh_lampione', m, sd, 4.75, keep=True) for a, b in TOWN for m in range(a + 14, b, 34) for sd in (('left', 'right')[(m // 34) % 2],)]

    # the villa on its terrace, cypresses before it
    P.append(put('gh_villa', 1650, 'right', 25, clearM=20, keep=True))
    S['treeRows'] = (S.get('treeRows') or []) + [*[{'fromM': a, 'toM': b, 'everyM': 9 + k, 'lateralM': 11 + 8 * k, 'sides': [sd], 'species': ['olivo0', 'olivo1'], 'scale': 1.1, 'gap': .15} for a, b, sd in ((2060, 2550, 'right'),) for k in range(3)],
        *[{'fromM': a, 'toM': b, 'everyM': e, 'lateralM': l, 'sides': [sd], 'species': [k], 'scale': s, 'gap': 0} for a, b, e, l, sd, k, s in ((3226, 3300, 12, 13, 'left', 'castagno0', .8), (9196, 9240, 8, 8.4, 'right', 'cipresso0', .7), (12406, 12520, 14, 12, 'left', 'castagno0', .8))], {'fromM': 700, 'toM': 1420, 'everyM': 88, 'lateralM': 7.4, 'sides': ['left'], 'species': ['cipresso0'], 'scale': .8, 'gap': 0}, *[{'fromM': 9480, 'toM': 9720, 'everyM': 13 + 2 * k, 'lateralM': 12 + 10 * k, 'sides': ['right'], 'species': ['castagno0', 'beech0'], 'scale': 1, 'gap': .2} for k in range(2)], {'fromM': 1600, 'toM': 1702, 'everyM': 8.5, 'lateralM': 10.2, 'sides': ['right'], 'species': ['cipresso0', 'cipresso1'], 'scale': .9, 'gap': 0}, {'fromM': 5066, 'toM': 5330, 'everyM': 11, 'lateralM': 8.6, 'sides': ['left'], 'species': ['cipresso1', 'cipresso2'], 'scale': .9, 'gap': .1}]

    S['placeReachM'] = {'gh_secco_muretto': 330, 'gh_giardino_muretto': 420, 'gh_siepe_muretto': 420, 'gh_cancello_muretto': 420, 'gh_pilastro': 420, 'gh_lampione': 420, 'gh_sagrato': 700, **{k: 260 for k in ('gh_castagne', 'gh_bici', 'gh_barca', 'gh_legna', 'it_vaso', 'it_tavolini', 'it_utilitaria', 'it_fontana', 'it_edicola', 'it_ape', 'it_panchina', 'it_gozzo', 'it_vespa', 'it_ciclista')}}
    # the map's church at Guello came out as a blank tower beside the road
    P += [put('it_chiesa', 9211, 'right', 21, clearM=15, keep=True)]
    # the wood's own business between the hairpins and Guello: stacked logs, a shrine, a hay hut
    P += [put('gh_legna', m, sd, 7.2, keep=True, clearM=3) for m, sd in ((5870, 'left'), (7440, 'right'), (7700, 'right'), (7712, 'right'), (8052, 'right'), (8290, 'right'), (8470, 'right'))] + [put('it_malga', 7760, 'right', 19, clearM=12, keep=True), put('it_edicola', 8010, 'right', 6.4, clearM=2, keep=True), put('it_serra', 9990, 'right', 24, clearM=12)]
    # small finds: a launch being varnished by the water, chestnuts roasting at Guello, the old champions' bikes at the chapel
    P += [put('gh_sagrato', 3600, 'left', 15.2, scale=.52, clearM=15, keep=True, roadYM=.16), put('gh_barca', 3603, 'left', 10.2, rot=78, clearM=5, keep=True, roadYM=.17), put('it_gozzo', 3594, 'left', 12.5, rot=80, keep=True, roadYM=.17), put('it_gozzo', 3590, 'left', 13.2, rot=66, keep=True, roadYM=.17), put('gh_lampione', 3586, 'left', 8.2, keep=True, roadYM=.16)]
    P += [put('gh_castagne', 9080, 'right', 6.2, clearM=3, keep=True), put('gh_bici', 9094, 'right', 6.6, clearM=2, keep=True, roadYM=0, rot=20), put('gh_castagne', FIN - 62, 'left', 9.5, clearM=3, keep=True), put('gh_bici', FIN + 26, 'left', 11.5, clearM=2, keep=True, yAbs=750.55)]
    P[:] = [q for q in P if q['asset'] != 'it_ciclista']; P += [put('it_ciclista', 13421, 'left', 27, keep=True, yAbs=750.55), *[put('it_vaso', m, 'left', l, keep=True, yAbs=750.55) for m, l in ((13402, 38.5), (13412, 38.5), (13396, 16), (13440, 16))], *[put('it_tavolini', m, 'left', l, keep=True, yAbs=750.55) for m, l in ((13400, 31), (13400, 24))]]
    P.append(put('gh_sagrato', 13418, 'left', 24, rot=0, clearM=26, keep=True, yAbs=750.55))
    P.append({'yAbs': 750.53, 'asset': 'gh_santuario', 'lat': CHAPEL[0], 'lon': CHAPEL[1], 'pinned': True, 'rot': 62, 'clearM': 24, 'keep': True})
