"""Nuwara Eliya: cottages behind hedges, the post office, and the garden of the old hill club at the end of the last straight."""
import math
from . import plan as P, way as W


def apply(S, api):
    put, END, FIN = api['put'], api['END'], api['FIN']; L = S['place']; home = lambda a, m, sd, off, **o: S['homes']['place'].append({'asset': a, 'atM': m, 'side': sd, 'offM': off, **o}); hx, hy = P.HOTEL['xy']; face = P.HOTEL['faces']; a = math.radians(face); fx, fy = math.sin(a), math.cos(a); y0 = W.ele(20380) - .22
    def at(asset, on, right, turn=0., y=0., **o):      # on: metres from the hotel's front towards the road; right: as one looks at the hotel
        x, y_ = hx + fx * on - fy * right, hy + fy * on + fx * right; la, lo = W.ll(x, y_); r = abs(float(W.near(x, y_)[0]))
        if r > 7.2: L.append({'asset': asset, 'lat': la, 'lon': lo, 'pinned': True, 'overRoad': True, 'unlessBuilt': 0, 'rot': round((-face + turn) % 360, 1), 'yAbs': round(y0 + y, 2), 'clearM': 3, **o})
    at('nu_hotel', 0, 0, clearM=40); at('nu_fountain', 40, 0, clearM=8); S['fountainJets'] = {}; S.pop('fountainJets')
    [at('nu_walk', d, 0, 90, clearM=1) for d in (*range(13, 34, 4), *range(47, 76, 4))]
    for sd in (-1, 1):      # beds and clipped yews along the walk to its door, hedges round the lawn
        for i, d in enumerate((19, 27, 53, 61)): at(('nu_rosesred', 'nu_rosesgold')[i % 2], d, sd * 7.5, 90)
        for i, d in enumerate((23, 32, 48, 57, 66)): at(('nu_coneyew', 'nu_ballyew', 'nu_birdyew')[(i + (sd > 0)) % 3], d, sd * 13.5, 0 if sd < 0 else 180, scale=1.15)
        for i in range(12): at('nu_hedge', 16 + 4 * i, sd * 3.6, 90)
        for i in range(17): at('nu_hedge', 8 + 4 * i, sd * 32, 90, scale=1.0)
        for i in range(6): at('nu_hedge', 73, sd * (12 + 4 * i), 0)
        for r_ in (17, 25): [at(('nu_rosesgold', 'nu_rosesred')[(i + r_) % 2], 16 + 10 * i, sd * r_, 90) for i in range(5)]
    at('nu_gate', 74, 0)
    for q, m, sd, o in P.TOWN: home(q, m, sd, o)
    for a_, b_, sd in ((18830, 18900, 'left'), (18905, 18980, 'right'), (19058, 19095, 'right'), (19185, 19260, 'left'), (19385, 19460, 'left'), (19490, 19560, 'right'), (19650, 19720, 'right'), (19830, 19900, 'left'), (19110, 19175, 'left'), (19200, 19262, 'right'), (19296, 19372, 'right'), (19300, 19378, 'left'), (19470, 19560, 'left'), (19570, 19640, 'right'), (19580, 19644, 'left'), (19730, 19780, 'right'), (19726, 19790, 'left'), (19905, 19950, 'left'), (19960, 20010, 'right'), (19965, 20010, 'left')): L.extend(put('nu_hedge', m, sd, 8.2, facing='along', rot=90, keep=True, clearM=1, unlessBuilt=0, pinned=True) for m in range(a_, b_, 4) if not (a_ + b_) // 2 - 4 < m < (a_ + b_) // 2 + 3)
    S['placeReachM'].update(nu_hotel=1600, nu_hedge=260, nu_coneyew=320, nu_ballyew=320, nu_birdyew=320, nu_rosesred=240, nu_rosesgold=240, nu_fountain=400, nu_gate=400, nu_walk=300, te_postoffice=1200)
    S['treeRows'] = S['treeRows'] + [api['row'](18900, 20160, 9.2, 'both', ('gualanday0',), 34, gap=.15, scale=.8)]
    D = S['raceDay']; T = W.END      # (the first script counted the road 130 m long)
    for q in (*D['crowd'], *D['paint'], *S['road']['zones']): q['toM'] = min(q['toM'], T)
    D['barriers'] = [{'fromM': 0, 'toM': 260}, {'fromM': 20000, 'toM': T}]
