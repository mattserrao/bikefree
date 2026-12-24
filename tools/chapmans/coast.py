"""The coast between the towns, in chapters: boulders above Llandudno, groves under the Twelve Apostles, the road beside the surf with its whale."""
import math
from . import drop

STACKS = ((18130, 108), (18430, 84), (18900, 60), (19180, 76), (19500, 64), (19640, 62), (20120, 54), (20560, 66), (21030, 66), (21120, 56), (21420, 78))


def apply(S, api):
    M, END, R = api['M'], api['END'], api['R']
    drop(S, lambda a, m, sd: a == 'za_rockgranietb' or a == 'za_rockbank' and m > 14000 or a in ('za_villaa', 'za_villab', 'za_villac') and 15100 < m < 15300); P = S['place']
    put = lambda asset, m, side, lat, **o: P.append({'asset': asset, 'atM': round(m, 1), 'side': side, 'lateralM': round(lat, 1), 'keep': True, **o})
    turn = {}
    def other(c): turn[c] = turn.get(c, 0) + 1; return {'a': 'af', 'b': 'bg', 'c': 'chk', 'd': 'di', 'e': 'ej'}[c][turn[c] % (3 if c == 'c' else 2)]      # (two or three shapes of every size, in turn)
    def big(m, sd, l, kinds, k):
        """a heap: the first in the middle, the others leaning about it, each set into its own ground"""
        out = 1 if sd == 'right' else -1
        for i, c in enumerate(kinds):
            a = i * 2.4 + R.uniform(-.4, .4); r = 0 if not i else {'a': 5.6, 'b': 4.8, 'c': 4.6, 'd': 7.0, 'e': 4.4}[c] * k * R.uniform(.9, 1.15); mm, ll = m + r * math.cos(a), l + r * math.sin(a) * .9; s = k * R.uniform(.88, 1.12)
            if ll > 7.4 + 2.2 * s * (1 if c in 'ce' else 1.7): put(f'cp_kransround_wornrock{other(c)}', mm, sd, ll, scale=round(s, 2), rot=R.randrange(360), y=round(-(.25 + .055 * min(ll, 24)) * s * (1.2 if sd == 'right' else 1.0) * (.5 if c in 'ce' else 1) - (({'a': .95, 'b': .6, 'd': 1.25}.get(c, .3) + (.6 if ll > 26 else 0)) * s if sd == 'right' and ll > 12 else 0 if c in 'ce' else .55 * s), 2), clearM=round(3 * k, 1), overRoad=True)
    # ---- km 15.4 to 17.5: boulder country, a heap every few turns of the pedals, one split over the other
    for i, m in enumerate(range(15420, 17480, 74)): big(m + R.uniform(-16, 16), 'right', (14, 18, 13.5, 21)[i % 4], ('acbec', 'dbcce', 'bcaec', 'dacbe')[i % 4], (1.0, 1.2, 1.1, 1.3)[(i * 3) % 4])
    for i, m in enumerate(range(15080, 17500, 118)): big(m + R.uniform(-20, 20), 'right', 10.8, ('bce', 'cec', 'ace')[i % 3], (.95, 1.15, .85)[i % 3])
    for i, m in enumerate((6170, 6330, 6700, 7690, 7930, 8300, 21380, 21500, 5946, 5966)): big(m, 'right', 10.8, ('ace', 'bce', 'cce')[i % 3], (.9, 1.05, .85)[i % 3])
    for i, m in enumerate(range(15450, 17480, 128)): big(m + R.uniform(-20, 20), 'left', (15, 19, 16)[i % 3], ('bcec', 'dace', 'abcc')[i % 3], (1.0, 1.15, .95)[i % 3])
    for i, m in enumerate(range(15480, 17450, 96)): big(m, 'right', 34 + 9 * (i % 3), ('dbc', 'dac', 'dbb')[i % 3], 1.7 + .3 * (i % 2))
    # ---- km 17.5 to 19.3: groves of milkwood and pine between which the peaks stand
    for i, m in enumerate((17560, 18420, 18700, 19150)): big(m, 'right', 16, ('acc', 'bace', 'cbe', 'ace')[i], .95)
    # ---- km 19.3 to 21.7: down by the water
    for i, m in enumerate(range(19330, 21680, 118)): big(m + R.uniform(-18, 18), 'left', (14, 20, 26, 17)[i % 4], ('bcec', 'dacbc', 'dabce', 'abcc')[i % 4], (.95, 1.15, 1.35, 1.0)[i % 4])
    for i, m in enumerate(range(19420, 21700, 176)): big(m + R.uniform(-18, 18), 'right', (13, 19, 15)[i % 3], ('ace', 'dbcc', 'bace')[i % 3], (.9, 1.15, 1.0)[i % 3])
    for m in (1180, 1620, 6420, 7560, 8700, 14790, 14980): big(m, 'right', 12.5, 'ace', .8)
    for m, sd, l, kinds, k in ((1330, 'right', 15, 'dacbe', 1.25), (1545, 'right', 17, 'dbce', 1.3), (6060, 'right', 15, 'dace', 1.2), (6560, 'left', 14, 'dbce', 1.1), (7030, 'right', 15, 'dacb', 1.2), (8060, 'right', 16, 'dbcce', 1.2), (8360, 'right', 14, 'dace', 1.1), (14560, 'left', 14, 'dace', 1.15), (14890, 'right', 17, 'dbcce', 1.35), (15230, 'right', 15, 'dacb', .95)): big(m, sd, l, kinds, k)
    for m, l, kinds, k in ((5941, 13, 'dabc', 1.35), (5956, 15, 'dacb', 1.2), (5949, 23, 'daab', 1.7), (5972, 14, 'ace', 1.0)): big(m, 'right', l, kinds, k)
    # an old gun battery and its blockhouse above Hout Bay (the East Fort stands there in truth)
    put('cp_kransbattery_wornrock', 8152, 'left', 17.5, rot=180, clearM=14, y=1.3, scale=1.15, overRoad=True); put('cp_guns', 8152, 'left', 17.5, rot=180, y=1.3, scale=1.15, overRoad=True); put('cp_kransruin_wornrock', 8222, 'right', 15.5, face='road', clearM=9, y=.4, overRoad=True)
    # white water at the rocks nearest the road
    S['swellBursts'] = [{'atM': m, 'right': -l, 'y': 0, 'highM': h, 'wideM': h * .9, 'everyS': round(8.6 + 1.3 * (i % 4), 1), 'phase': round((i * .381) % 1, 2), 'puffs': 60, 'sizeM': 4.6} for i, (m, l, h) in enumerate((m, l + 9, 9 + 3 * (i % 3)) for i, (m, l) in enumerate(STACKS))]
    # the whale
    S['breach'] = [{'asset': 'cp_whale', 'atM': 20440, 'right': -74, 'headDeg': 305, 'scale': 2.5, 'highM': 17, 'fromM': 20180, 'toM': 20640, 'firstS': 2.0, 'everyS': 13, 'splashM': 15, 'airS': 4.4, 'restM': 1.2}]
    # ---- seals at the harbour, wings over Lion's Head's landing field, the pool below Camps Bay
    lat, lon = M.spot(10560, -42); S['vegetation']['windows']['at'] = [*S['vegetation']['windows']['at'], 780, 10640, 20400]
    # trees by chapter
    row = lambda a, b, l, sd, sp, e, k=1, **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .12, 'sides': sd, 'scale': k, **o}
    pine, milk, gum, palm = ('pinodom0', 'pinodom1'), ('melkhout0', 'melkhout1'), ('bloekom0', 'bloekom1'), ('palmizio0',)
    S['treeRows'] = [row(1300, 1400, 15, 'left', pine, 34, 1.0), row(1640, 1740, 14, 'left', pine, 36, 1.0), row(6300, 6440, 13, 'left', pine, 30, 1.05), row(6860, 6990, 13, 'left', ('melkhout0',), 26, 1.0), row(7560, 7640, 13, 'right', pine, 28, 1.0), row(8250, 8330, 13, 'right', ('melkhout0', 'melkhout1'), 24, 1.1), row(60, 640, 13, 'left', gum, 22, .8), row(180, 700, 12.5, 'right', pine, 26, .9), row(11560, 12570, 11.5, 'right', pine, 27, .95), row(13080, 13600, 12.5, 'right', gum, 23, 1.1), row(13640, 13960, 11.5, 'right', pine, 27, .95), row(11580, 12570, 11.5, 'left', ('bloekom0', 'melkhout0'), 31, .85), row(13090, 13600, 12.5, 'left', gum, 23, 1.1), row(13640, 13940, 11.5, 'left', ('bloekom0', 'melkhout0'), 31, .85),
                     row(17520, 17760, 14.5, 'right', milk, 21, .9), row(17540, 17740, 11, 'left', milk, 15, 1.0), row(18330, 18860, 11, 'right', pine, 17, 1.0), row(18620, 18840, 10.5, 'left', milk, 15, 1.0), row(19080, 19300, 13.5, 'right', milk, 19, .85)]
    # ---- wild things at places of their own, none in the towns
    S['noHerds'] = True; herd = lambda m, sd, l, k, n, **o: {'atM': m, 'side': sd, 'lat': l, 'kind': k, 'count': n, **o}
    S['herdSpots'] = [herd(520, 'left', 24, 'ostrich', 5), herd(1240, 'left', 17, 'springbok', 8, spreadM=11), herd(6480, 'right', 16, 'springbok', 7, spreadM=10), herd(7120, 'left', 17, 'ostrich', 4), herd(13240, 'left', 19, 'ostrich', 6, spreadM=10), herd(13430, 'right', 20, 'springbok', 9, spreadM=12), herd(14830, 'right', 17, 'zebra', 5, spreadM=9), herd(18240, 'right', 17, 'zebra', 4), herd(19700, 'left', 9.5, 'penguin', 12, spreadM=5, scale=1.35), herd(21330, 'left', 9.5, 'penguin', 16, spreadM=6, scale=1.35)]
