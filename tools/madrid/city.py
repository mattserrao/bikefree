"""Madrid's houses. Where the rider passes close, rows of the town's own fronts (tools/blender/town/town_madrid.py);
the squares are closed in: on Recoletos the row stands 27 m out, not fifty (owner, 24 Dec: "larger sights, narrower squares"). Behind them the map's own houses, plain (cityBlocks)."""
from . import lap
from .road import END, kerb, walk

PALE = ['#f2ead9', '#ece0c8', '#f4eee2', '#e9dcc4', '#efe6d6', '#e6d9c2']; PAINT = ['#eec9a8', '#f0dcb0', '#e6b49a', '#efe6d4', '#dfe0c8', '#e9c6b4', '#f2e2c0']; OCHRE = ['#e2bd8a', '#d9a684', '#e8d2a6', '#efe2c8', '#cf9474', '#e6c79a']
GV = ['mdtorre', 'mdmiradores', 'mdcolumnas', 'mdhotel', 'mdgaleria', 'mdloggia', 'mddeco', 'mdcine']; BLV = ['mdrosa', 'mdladrillo', 'mdmiradores', 'mdrosa', 'mdpalacete', 'mdloggia', 'mdgaleria']; OLD = ['mdcastizo', 'mdbalcones', 'mdtaberna', 'mdestrecha', 'mdcastizo', 'mdrosa', 'mdbalcones', 'mdestrecha']
# from, to, the front's metres from the road's middle, houses, wall colours
ROWS = [
    (254, 592, 27, ['mdrosa', 'mdladrillo', 'mdgaleria', 'mdrosa', 'mdpalacete', 'mdmiradores'], PAINT),      # Recoletos, out: painted flats and brick
    (1010, 1518, 29, ['mdpalacete', 'mdmiradores', 'mdladrillo', 'mdrosa', 'mdloggia', 'mdrosa'], PAINT),     # Recoletos, back
    (1712, 1950, 14.5, ['mdcolumnas', 'mdhotel', 'mdbanco', 'mdmiradores', 'mdgaleria'], PALE),              # Alcalá, up
    (1968, 2626, 9.7, GV, PALE),                                                                              # the Gran Vía, up
    (2638, 2680, 12.5, ['mddeco', 'mdloggia', 'mdhotel'], PALE), (2736, 2792, 12.5, ['mdcolumnas', 'mdtorre', 'mdgaleria', 'mdhotel'], PALE),      # round Callao
    (2800, 3480, 9.7, ['mdcine', 'mdloggia', 'mdgaleria', 'mddeco', 'mdcolumnas', 'mdhotel', 'mdmiradores', 'mdtorre', 'mdcine'], PALE),
    (1946, 1982, 34, ['mdcolumnas', 'mdmiradores', 'mdgaleria'], PALE), (3470, 3512, 32, ['mdhotel', 'mdrosa', 'mdmiradores', 'mdgaleria'], PALE),      # closing the two corners of the Gran Vía
    (5702, 5756, 100, ['mdrosa', 'mdladrillo', 'mdmiradores', 'mdgaleria', 'mdrosa'], PAINT),
    (3500, 3728, 14.5, ['mdbanco', 'mdrosa', 'mdladrillo', 'mdhotel', 'mdmiradores'], PAINT),                # Alcalá, down: the long orange house is five now
    (3778, 4150, 11.0, ['mdladrillo', 'mdpalacete', 'mdrosa', 'mdbalcones', 'mdgaleria', 'mdcastizo'], PAINT),
    (4162, 4230, 36, ['mdritz', 'mdpalacete', 'mdrosa'], PAINT),                                              # the great hotel by Neptuno
    (4244, 4846, 13.0, OLD, OCHRE),                                                                           # the writers' quarter: iron balconies, green shutters
    (5068, 5130, 40, ['mdladrillo', 'mdrosa', 'mdmiradores'], PAINT),                                        # Atocha, by the garden's corner
    (5784, 6078, 30, ['mdritz', 'mdpalacete', 'mdrosa', 'mdmiradores', 'mdladrillo', 'mdloggia'], PAINT),               # the white hotel, then painted flats
]


def apply(S, api):
    M = lap(); O = S['oldTown']; O['kit'] = ['models/town/town-md.json', 'models/town/town-things.json']; O.update(dressed=True, wear=.05, reachM=560, thinShadow=True, seed=74, stretches=[], things=False, strings=[], busy=[])
    O['trims'] = [['#3a2a22', '#a3282c'], ['#2a3f38', '#2f6a4a'], ['#4a3226', '#b5862e'], ['#22303f', '#24507a'], ['#5a2420', '#7a1f2a'], ['#26443a', '#d9cdb0']]
    gaps = [[q['s'] - q['hw'] - 2.4, q['s'] + q['hw'] + 2.4] for q in S['avenue']['streets']]      # (and the wall of plants, km 4.7)
    for a, b, lat, names, walls in ROWS: O['stretches'].append({'fromM': a, 'toM': b, 'sides': ['right'], 'roadM': kerb((a + b) / 2, 1), 'walkM': round(lat - kerb((a + b) / 2, 1), 2), 'slabs': False, 'pave': False, 'houses': names, 'walls': walls, 'gaps': [[round(max(a, x), 1), round(min(b, y), 1), 'right'] for x, y in [*gaps, [4703, 4733]] if y > a and x < b]})
    CB = S['cityBlocks']; Q = lambda a, b, kind, **o: {'fromM': a, 'toM': b, 'kind': kind, **o}
    CB.update(fine=True, live=True, dusk=.3, streetLight=1, keepStreets=True, reliefM=60, chunkM=420, reachM=700, zones=[Q(0, 790, 'salamanca'), Q(790, 990, 'gr-office'), Q(990, 1690, 'salamanca'), Q(1690, 3742, 'granvia'), Q(3742, 4860, 'castizo', minM=16, maxM=22), Q(4860, 5160, 'salamanca'), Q(5160, END + 1, 'salamanca')])
    drop = CB.setdefault('areas', []); box = lambda s, lat, w, d: [M.spot(s + a, lat + b) for a, b in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
    def strip(a, b, l0, l1):      # everything between two distances from the road goes off the map
        s = a
        while s < b: e = min(b, s + 40); drop.append({'drop': True, 'pts': [M.spot(s, l0), M.spot(e, l0), M.spot(e, l1), M.spot(s, l1)]}); s = e
    strip(3500, 3730, 8, 60); strip(3770, 3920, 8, 40); strip(596, 800, 8, 230); strip(4160, 4232, 14, 90); strip(5062, 5140, 14, 70); strip(1944, 1984, 24, 60); strip(3468, 3514, 24, 56); strip(5700, 5760, 14, 130); strip(5756, 5850, 48, 170); strip(2636, 2682, 6, 44); strip(2734, 2796, 6, 44); strip(5850, 6087, 26, 170); drop.append({'drop': True, 'pts': [M.ll(x, z)[:2] for x, z in ((535, -75), (610, -75), (610, 40), (535, 40))]})
    for b in S['boards']: b['front'] = True
