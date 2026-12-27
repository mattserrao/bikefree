"""Arrowtown in gold and the way down to the river: the street put right, leaves blowing over the road, poplars with gaps in which the Zig Zag stands ahead, vines, the Arrow in its shingle with a gold panner beside it."""
from britain import walls
from . import plan as P, way
DRY, LOW = ('cr_walla', 'cr_wallb'), ('cr_lowwall',)


def apply(S, api):
    T = walls.kit(S); S['roadKit']['kits'] = ['models/crownrange/street.json']; S['roadKit']['lie'].update({'cr_walla': 4, 'cr_wallb': 4, 'cr_lowwall': 4, 'cr_fence': 5, 'cr_rail': 4, 'cr_hedgea': 9, 'cr_hedgeb': 9}); row, put = api['row'], api['put']; it = lambda a, m, sd, lat, **o: T.append({'asset': a, 'atM': m, 'side': sd, 'lat': lat, **o})
    S['weather']['labels'] = {'clear': 'Wind and torn cloud', 'clouds': 'Cloud over the basin', 'rain': 'A southerly'}
    S['description'] = 'The highest main road in the country, on a day of wind and torn cloud with the first snow on the tops. Out of Arrowtown under gold trees and down to the river, then straight up the Zig Zag, seven legs on schist walls stacked over the Wakatipu basin. Across the high sheep country of the Crown Terrace, where the autumn muster is coming down, and up into red tussock that runs in waves before the wind, to a saddle that looks out over all of it.'
    for b in S.get('boards') or []: b['front'] = b['postBehind'] = True
    # ---- the street: no shop inside another; hedges and greens that stood in houses or in the bank are out
    shops = [q for q in S['place'] if q['asset'] in ('nz_shop', 'nz_shopb', 'nz_shopc', 'nz_pub')]; gap = {('nz_shopc', 14, 'left'): 10, ('nz_shopb', 77.4, 'left'): 79}
    S['place'] = [q for q in S['place'] if q['asset'] not in ('nz_golfgreen', 'nz_schistwall', 'nz_hedge', 'nz_taiapa', 'nz_vineyard', 'nz_camper')]
    for q in shops: q['atM'] = gap.get((q['asset'], q['atM'], q['side']), q['atM'])
    # vines: the same rows, let up to the ground they stand on
    vine = api['put']; R = api['R']; S['place'] += [vine('nz_vineyard', m, sd, l, lean=True, y=1.6, unlessBuilt=2) for l in (14, 22.5, 31) for a, b, sd in ((3640, 3890, 'right'), (4210, 4330, 'left'), (4300, 4450, 'right')) for m in range(a, b, 27)]
    # ---- trees: maples in the street, then the long poplar avenue in lengths, each with its own light between
    S['treeRows'] = [row(40, 620, 8.2, sp=('maplegold0', 'maplered0'), e=15), row(660, 960, 9.5, sp=('maplegold0',), e=17), row(1000, 1480, 9.5, e=8), row(1760, 2000, 9.5, 'left', e=8), row(2060, 2380, 10, 'right', ('maplered0', 'maplegold0'), 21), row(3180, 3420, 9.5, e=8), row(3500, 3620, 9.5, 'left', e=8), row(3800, 4200, 9.5, 'left', e=8), row(3920, 4180, 10.5, 'right', ('maplegold0',), 19),
                     row(4470, 4620, 15, 'left', ('wiro0',), 12, latToM=60), row(4900, 5200, 14, 'right', ('wiro0', 'maplegold0'), 17), row(4930, 5060, 24, 'left', ('maplegold0', 'poplar0'), 21), row(5080, 5290, 10, 'left', e=9), row(5210, 5320, 10, 'right', ('maplered0', 'maplegold0'), 18),
                     # the terrace: one poplar break, one belt of old gold trees by the woolshed
                     row(8790, 8980, 12, 'left', e=7), row(10020, 10160, 13, 'left', ('maplegold0', 'wiro0'), 16), row(11120, 11330, 12, 'left', e=7), row(11560, 11760, 13, 'right', ('tawhairiki0',), 13)]
    S['treeTileM'] = 640; S['vegetation'].update(forestDensity=.42, loneTrees=.4)
    S['leafGust'] = {'zones': [{'fromM': 40, 'toM': 1500, 'k': 1}, {'fromM': 4420, 'toM': 5250, 'k': .85}], 'colors': ['#d99a2b', '#c8702a', '#e0b84a', '#a8482a'], 'windDeg': 140, 'mps': 8}
    W = lambda a, b, sd, lat, k=DRY, **o: walls.beside(T, way, a, b, sd, lat, k, **{'ruin': False, **o})
    W(1500, 1740, 'right', 6.6, gates=(1610,)); W(2010, 2300, 'left', 6.6, gates=(2150,)); W(2420, 2520, 'right', 6.4); W(4460, 4640, 'right', 6.6, LOW); W(4775, 4900, 'left', 6.4, LOW)
    W(5070, 5300, 'right', 6.6, gates=(5190,)); it('cr_hut', 5150, 'left', 19, foot=False)
    for m, sd in ((1498, 'right'), (1742, 'right'), (2008, 'left'), (2302, 'left')): it('cr_wallpier', m, sd, 6.6)
    F = lambda a, b, sd, lat=7.6: [it('cr_fence', m + 2.5, sd, lat, face='along', rot=90, foot=False) for m in range(a, b - 4, 5)]
    F(2640, 3170, 'left'); F(3180, 3470, 'right', 7.2); F(3560, 3790, 'left')
    # ---- the Arrow: a wide bed of shingle, clear water in it, an old hand with a pan where Arrowtown's gold was found
    for q in S['streams']:
        if q['name'] == 'Arrow River': q.update(widthM=11, belowRoadM=5, minRoadM=0, path=[[round(float(v), 6) for v in way.at(m, o)] for m, o in P.ARROW[1:-1]], beck=.18, riffle=.35, bank=False); [q.pop(k, None) for k in ('color', 'wild')]
    S['homes'] = {'set': 'southisland', 'map': True, 'seed': 1078, 'dropM': 95}; S['poles']['gaps'] = [[2540, 2960], [4500, 5400]]
    S['landPaint'] = {'file': 'textures/land/crownrange.webp', 'box': P.RIVER_BOX, 'dry': True}
    for a, sd, off, y, rot in (('cr_panner', 'right', 18.5, 0, 150), ('cr_tent', 'right', 27, 0, 115)): T.append({'asset': a, 'atM': 4714 if a == 'cr_panner' else 4749, 'side': sd, 'lat': off, 'rot': rot, 'foot': False, 'scale': 1.7 if a == 'cr_panner' else 1.2})
    S['cables'] = {**S['cables'], 'power': False}
    S['bridgeColors'] = {'structure': '#8f8a80', 'rail': '#d8d5ca'}


def river(S):
    return next(q for q in S['streams'] if q['name'] == 'Arrow River')
