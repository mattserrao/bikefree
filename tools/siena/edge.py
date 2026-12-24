"""The edge of the town (km 13.5–17.2) and the green valley under its walls (km 18.3–20.9): garden walls, hedges, gates, villas with cypresses, olives and allotments, long brick walls; the bare slabs of before are gone."""
import json, os, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sign = {'left': -1, 'right': 1}; CY, OLIVE, OAK = ['cipresso0', 'cipresso1'], ['olivo0', 'olivo1'], ['leccio0', 'roverella0']
BUILT = json.load(open(os.path.join(HERE, 'built.json'))) if os.path.exists(os.path.join(HERE, 'built.json')) else []
F = np.array([list(map(float, l.split())) for l in subprocess.run(['node', os.path.join(ROOT, 'tools/road_frames.mjs'), 'siena'], capture_output=True, text=True, check=True).stdout.split('\n')])      # (x, z and the way to the right, every .25 m)


def minus(spans, holes, pad=0, least=12):
    """spans without the holes        pure"""
    out = [tuple(q) for q in spans]
    for a, b in holes: out = [r for s, e in out for r in ((s, min(e, a - pad)), (max(s, b + pad), e)) if r[1] - r[0] >= least]
    return sorted(out)


def lengths(a, b, sd, lat, L=3.):
    """The metres at which lengths of L m stand end to end on a line lat m from the road's middle: each begins where the last one ends."""
    out = []; m = a + L / 2; c = lambda m: (lambda f: (f[:2] + f[2:] * sign[sd] * lat, np.array([f[3], -f[2]])))(F[min(len(F) - 1, int(round(m * 4)))])
    while m <= b - L * .42:
        out.append(round(m, 2)); p, t = c(m); end = p + L / 2 * t; ok = [m + .25 * k for k in range(2, int(L * 5.4)) if (lambda q, u: float((q - L / 2 * u - end) @ t))(*c(m + .25 * k)) <= .08]; m = ok[-1] if ok else m + 1
    return out


def houses(sd, reach): return [(m - h, m + h) for m, r, s, h in BUILT if s == sign[sd] and r < reach]


# (from, to, side, how far off, what): plaster — a garden wall with a gate, green looking over it; hedge; stone — a low dry wall and the view over it; brick — the city's own wall
WALLS = [(13500, 13620, 'left', 6.6, 'stone'), (13500, 13680, 'right', 6.6, 'hedge'), (13700, 13850, 'right', 6.8, 'plaster'), (13880, 14060, 'left', 6.8, 'plaster'), (13900, 14070, 'right', 6.8, 'hedge'), (14090, 14250, 'right', 6.8, 'plaster'),
         (14290, 14470, 'left', 6.8, 'plaster'), (14280, 14520, 'right', 6.6, 'stone'), (14500, 14700, 'left', 6.8, 'brick'), (14900, 15040, 'left', 6.6, 'stone'), (14780, 14960, 'right', 6.8, 'plaster'),
         (15060, 15180, 'left', 6.8, 'brick'), (15000, 15240, 'right', 6.6, 'stone'), (15220, 15420, 'left', 6.8, 'plaster'), (15450, 15640, 'right', 6.8, 'brick'), (15460, 16160, 'left', 6.4, 'stone'), (15680, 15860, 'right', 6.8, 'hedge'), (15890, 16080, 'right', 6.8, 'plaster'), (16100, 16280, 'right', 6.6, 'stone'), (16200, 16330, 'left', 6.8, 'plaster'),
         (16350, 16520, 'left', 6.6, 'hedge'), (16340, 16500, 'right', 6.8, 'plaster'), (16640, 16820, 'left', 6.8, 'brick'), (16630, 16900, 'right', 6.6, 'stone'), (16850, 17040, 'left', 6.8, 'hedge'), (16930, 17120, 'right', 6.8, 'plaster'), (17070, 17290, 'left', 6.8, 'plaster'), (17150, 17290, 'right', 6.8, 'hedge'),
         (18330, 18440, 'right', 6.8, 'plaster'), (18510, 18760, 'right', 6.6, 'stone'), (18800, 18940, 'right', 6.6, 'hedge'), (18960, 19120, 'right', 6.6, 'stone'), (18890, 19000, 'left', 6.8, 'hedge'), (19130, 19250, 'left', 6.8, 'brick'), (19150, 19330, 'right', 6.8, 'hedge'), (19290, 19560, 'left', 6.6, 'stone'), (19360, 19520, 'right', 6.8, 'plaster'), (19560, 19830, 'right', 6.6, 'stone'), (19800, 19980, 'left', 6.8, 'plaster'), (19880, 20060, 'right', 6.8, 'brick'), (20010, 20180, 'left', 6.6, 'stone'), (20090, 20290, 'right', 6.6, 'stone')]
HILL = [(19270, 19560, 'left', 64), (19600, 20180, 'left', 66)]      # the wall again, up on the hill over the green valley
CITY = [(18316, 18790, 'left', 9.6), (20230, 20560, 'left', 9.4), (20580, 20905, 'left', 9.0), (20790, 20905, 'right', 9.4)]      # lengths of the city's own wall
VILLAS = [(13780, 'right', 'v'), (13960, 'left', 'v'), (14180, 'right', 't'), (14390, 'left', 'v'), (14600, 'left', 't'), (14860, 'right', 'v'), (15110, 'left', 'p'), (15330, 'left', 'v'), (15540, 'right', 't'), (15780, 'right', 'p'), (15980, 'right', 'v'), (16260, 'left', 't'), (16430, 'right', 'v'), (16730, 'left', 'v'), (17000, 'right', 't'), (17170, 'left', 'v'),
          (18385, 'right', 'v'), (18700, 'right', 't'), (18870, 'right', 'p'), (19160, 'left', 't'), (19440, 'right', 'v'), (19890, 'left', 'p'), (20180, 'right', 't')]


def apply(S, api):
    put, at, P = api['put'], api['way'].at, S['place']; S['kits'] = S['kits'] + ['models/ghisallo/lario.json', 'models/siena/siena.json']
    P[:] = [q for q in P if not (q['asset'] in ('it_muretto', 'it_porta') or q['asset'] == 'it_utilitaria')]
    S['paving'] = [q for q in S['paving'] if q['fromM'] > 20800]; S['andenes']['zones'] = []; S['mountainRoad']['guardwalls'] = []; S['cables'] = {**S['cables'], 'power': False}; S['places']['lanes'] = False
    row = lambda a, m, sd, lat, **o: put(a, round(m, 2), sd, lat, facing='along', rot=90, keep=True, lean=True, roadYM=0, **o); pier = lambda m, sd, lat: put('gh_pilastro', round(m, 1), sd, lat, keep=True, roadYM=0)
    for a0, b0, sd, lat, kind in WALLS:
        for a, b in minus([(a0, b0)], houses(sd, lat + 1.2), 1):
            ms = lengths(a, b, sd, lat); n = len(ms); gate = {n // 3, 2 * n // 3} if n > 16 and kind != 'stone' else set()
            P += [row('gh_cancello_muretto' if i in gate else {'plaster': 'si_giardino_muretto', 'brick': 'si_orto_muretto', 'hedge': 'gh_siepe_muretto', 'stone': 'gh_secco_muretto'}[kind], m, sd, lat) for i, m in enumerate(ms)] + [pier(m, sd, lat) for m in (ms[0] - 1.8, ms[-1] + 1.8)]
    for a0, b0, sd, lat in CITY:
        for a, b in minus([(a0, b0)], houses(sd, lat + 1), 1, 18): ms = lengths(a, b, sd, lat, 6.); P += [row('si_mura_muretto', m, sd, lat) for m in ms] + [put('si_bastione_tower', round(m, 1), sd, lat + 2.2, keep=True, roadYM=0) for m in ([ms[0] - 5, ms[-1] + 5] + ([ms[len(ms) // 2]] if len(ms) > 30 else []))]
    for a, b, sd, lat in HILL: ms = lengths(a, b, sd, lat, 6.); P += [put('si_mura_muretto', round(m, 2), sd, lat, facing='along', rot=90, keep=True, clearM=9) for m in ms] + [put('si_bastione_tower', round(m, 1), sd, lat, keep=True, clearM=12) for m in ms[::16]]
    S['paving'] = [{'fromM': 18452, 'toM': 18490, 'reachM': 9.4, 'color': '#a3937d', 'pattern': 'slab', 'town': False}] + S['paving']      # (before the spring)
    # villas behind their gardens
    H = S['homes']['place']; kinds = {'v': 'ts_colonica', 't': 'ts_colombaia', 'p': 'ts_paese'}
    for i, (m, sd, k) in enumerate(VILLAS): H.append(dict(asset=kinds[k], atM=m, side=sd, offM=(15, 19, 17)[i % 3], turn=0))
    row_ = lambda a, b, lat, sd, sp, e, s=1., gap=.06: {'fromM': a, 'toM': b, 'everyM': e, 'lateralM': lat, 'sides': [sd], 'species': sp, 'scale': s, 'gap': gap}
    ring = lambda a, b, l0, l1, sp, gap, s=1., g=.05: {'ring': [list(at(m, l)) for m, l in ((a, l0), (b, l0), (b, l1), (a, l1))], 'species': sp, 'spacingM': gap, 'edgeM': .5, 'scale': s, 'gap': g}
    T = []
    for i, (m, sd, k) in enumerate(VILLAS): g = sign[sd]; T += [ring(m + 16, m + 24, g * 10, g * 36, CY, 7.5, .85, 0), ring(m - 30, m - 18, g * 11, g * 30, (OLIVE, OAK, ['pinodom0'])[i % 3], 10, .95, 0)]
    T += [row_(13520, 13610, 9.5, 'left', CY, 12, .95), row_(14300, 14500, 9.4, 'right', CY, 22, 1.), row_(15010, 15230, 9.4, 'right', ['pinodom0'], 26, .95), row_(16650, 16890, 9.4, 'right', CY, 13, .95)]
    T += [ring(a, b, l0, l1, OLIVE, 9.5, .82, .05) for a, b, l0, l1 in ((14290, 14520, 15, 70), (14560, 14740, 12, 60), (15270, 15430, 12, 58), (14090, 14250, -62, -12), (15010, 15240, 17, 66), (15470, 15900, -74, -16), (16110, 16270, 15, 60), (17160, 17280, 15, 50), (19300, 19550, -70, -15), (19570, 19820, 16, 74), (20020, 20170, -60, -15), (18970, 19110, 16, 56), (18540, 18670, 15, 60))]
    T += [ring(18330, 18780, -34, -16, CY, 15, .95, .1), ring(20260, 20880, -38, -16, CY, 14, .95, .15), ring(20320, 20540, 24, 60, OLIVE, 9.5, .85), ring(20600, 20770, 15, 60, OLIVE, 9.5, .85)]
    S['treeRows'] = [q for q in S['treeRows'] if q.get('fromM') != 15500] + T
    # allotments in the valley, the old spring under the wall, washing on a line
    S['homes']['fields'] += [dict(fromM=a, toM=b, side=sd, offM=[10, 44], asset=['fm_agrumi', 'fm_alberello'], crop=1, extras=.1, plotM=60) for a, b, sd in ((16360, 16500, 'left'), (19620, 19750, 'left'), (19160, 19320, 'right'))]
    P += [put('si_fonte', 18470, 'right', 17.5, clearM=20, keep=True, roadYM=-.1), put('si_bucato', 19060, 'left', 8.6, keep=True, clearM=3, scale=1.35, rot=-28), put('si_bucato', 19072, 'left', 10, keep=True, clearM=3, scale=1.35, rot=-20), put('si_bucato', 20425, 'right', 8.4, keep=True, clearM=4, scale=1.35, rot=28), put('it_edicola', 14990, 'right', 6.2, clearM=2, keep=True), put('it_fontana', 16610, 'right', 7.2, clearM=3, keep=True)]
    S['placeReachM'] = {'gh_secco_muretto': 330, 'si_giardino_muretto': 460, 'si_orto_muretto': 420, 'gh_siepe_muretto': 420, 'gh_cancello_muretto': 460, 'gh_pilastro': 420, 'gh_lampione': 420, 'si_mura_muretto': 900, 'si_bastione_tower': 1400, 'si_lepre': 160, 'si_bucato': 260, 'si_gaia': 500, 'si_fonte': 900, 'si_profilo_fah': 9000, 'si_domenico_tower': 3500, 'si_ombrellone': 330, **{k: 260 for k in ('it_vaso', 'it_tavolini', 'it_edicola', 'it_ape', 'it_fontana', 'it_lampione')}}
    # the map's big plain blocks go
    api['none'] += BLOCKS


BLOCKS = [[*q, 3] for q in json.load(open(os.path.join(HERE, 'blocks.json')))] if os.path.exists(os.path.join(HERE, 'blocks.json')) else []
