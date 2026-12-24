"""The coast between the towns, in chapters: boulders above Llandudno, groves under the Twelve Apostles, the road beside the surf with its whale."""
from . import drop

STACKS = ((18130, 108), (18430, 84), (18900, 60), (19180, 76), (19500, 64), (19640, 62), (20120, 54), (20300, 62), (20560, 66), (21030, 66), (21120, 56), (21420, 78))


def apply(S, api):
    M, END, R = api['M'], api['END'], api['R']
    drop(S, lambda a, m, sd: a in ('za_rockbank', 'za_rockgranietb') and m > 14000 and not (m < 14900 and sd == 'left')); P = S['place']
    put = lambda asset, m, side, lat, **o: P.append({'asset': asset, 'atM': round(m, 1), 'side': side, 'lateralM': round(lat, 1), 'keep': True, **o})
    big = lambda m, sd, l, c, k, **o: put(f'cp_round_wornrock{c}', m, sd, l, scale=round(k * R.uniform(.92, 1.08), 2), rot=R.randrange(360), clearM=round(5 * k, 1), **o)
    # ---- km 15.4 to 17.5: boulder country, a heap every few turns of the pedals, one split over the other
    for i, m in enumerate(range(15420, 17480, 74)): big(m + R.uniform(-16, 16), 'right', (13, 17, 12.5, 21)[i % 4], 'adbc'[i % 4], (1.15, 1.35, 1.2, 1.5)[(i * 3) % 4])
    for i, m in enumerate(range(15450, 17480, 128)): big(m + R.uniform(-20, 20), 'left', (15, 19, 16)[i % 3], 'bca'[i % 3], (1.1, 1.3, 1.0)[i % 3])
    for i, m in enumerate(range(15480, 17450, 96)): big(m, 'right', 34 + 9 * (i % 3), 'dab'[i % 3], 2.0 + .35 * (i % 2))
    # ---- km 17.5 to 19.3: groves of milkwood and pine between which the peaks stand
    for i, m in enumerate((17560, 18420, 18700, 19150)): big(m, 'right', 16, 'cabd'[i], 1.1)
    # ---- km 19.3 to 21.7: down by the water
    for i, m in enumerate(range(19330, 21680, 118)): big(m + R.uniform(-18, 18), 'left', (14, 20, 26, 17)[i % 4], 'bcad'[i % 4], (1.0, 1.35, 1.6, 1.1)[i % 4])
    for i, m in enumerate(range(19420, 21700, 176)): big(m + R.uniform(-18, 18), 'right', (13, 19, 15)[i % 3], 'cad'[i % 3], (1.0, 1.4, 1.2)[i % 3])
    for m in (1180, 1620, 6420, 7560, 8700, 14790, 14980): big(m, 'right', 12.5, 'acbd'[m // 100 % 4], .9)
    # white water at the rocks nearest the road
    S['swellBursts'] = [{'atM': m, 'right': -l, 'y': 0, 'highM': h, 'wideM': h * .9, 'everyS': round(8.6 + 1.3 * (i % 4), 1), 'phase': round((i * .381) % 1, 2), 'puffs': 60, 'sizeM': 4.6} for i, (m, l, h) in enumerate((m, l + 9, 9 + 3 * (i % 3)) for i, (m, l) in enumerate(STACKS))]
    # the whale
    S['breach'] = [{'asset': 'cp_whale', 'atM': 20440, 'right': -118, 'headDeg': 40, 'scale': 1.7, 'highM': 9.5, 'fromM': 20215, 'toM': 20600, 'firstS': 2.2, 'everyS': 10, 'splashM': 20}]
    # ---- seals at the harbour, wings over Lion's Head's landing field, the pool below Camps Bay
    lat, lon = M.spot(10560, -42); S['vegetation']['windows']['at'] = [*S['vegetation']['windows']['at'], 780, 10640, 20400]
    # trees by chapter
    row = lambda a, b, l, sd, sp, e, k=1, **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .12, 'sides': sd, 'scale': k, **o}
    pine, milk, gum, palm = ('pinodom0', 'pinodom1'), ('melkhout0', 'melkhout1'), ('bloekom0', 'bloekom1'), ('palmizio0',)
    S['treeRows'] = [row(60, 640, 13, 'left', gum, 22, .8), row(180, 700, 12.5, 'right', pine, 26, .9), row(11560, 13960, 11.5, 'right', pine, 27, .95), row(11580, 13940, 11.5, 'left', ('bloekom0', 'melkhout0'), 31, .85),
                     row(17520, 17760, 10.5, 'right', milk, 12, 1.15), row(17540, 17740, 11, 'left', milk, 15, 1.0), row(18330, 18860, 11, 'right', pine, 17, 1.0), row(18620, 18840, 10.5, 'left', milk, 15, 1.0), row(19080, 19300, 11, 'right', milk, 13, 1.1)]
