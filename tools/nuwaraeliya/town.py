"""Nuwara Eliya: cottages behind hedges, the post office, and the garden of the old hill club at the end of the last straight."""
import math
from . import plan as P, way as W


def apply(S, api):
    put, END, FIN = api['put'], api['END'], api['FIN']; L = S['place']; home = lambda a, m, sd, off, **o: S['homes']['place'].append({'asset': a, 'atM': m, 'side': sd, 'offM': off, **o}); hx, hy = P.HOTEL['xy']; face = P.HOTEL['faces']; a = math.radians(face); fx, fy = math.sin(a), math.cos(a); y0 = W.ele(20380) - .22
    def at(asset, on, right, turn=0., y=0., **o):      # on: metres from the hotel's front towards the road; right: as one looks at the hotel
        x, y_ = hx + fx * on - fy * right, hy + fy * on + fx * right; la, lo = W.ll(x, y_); r = abs(float(W.near(x, y_)[0]))
        if r > 7.2: L.append({'asset': asset, 'lat': la, 'lon': lo, 'pinned': True, 'overRoad': True, 'unlessBuilt': 0, 'rot': round((-face + turn) % 360, 1), 'yAbs': round(y0 + y, 2), 'clearM': 3, **o})
    at('nu_hotel', 0, 0, clearM=40); at('nu_fountain', 40, 0, clearM=8); S['fountainJets'] = {}; S.pop('fountainJets')
    for sd in (-1, 1):      # beds and clipped yews along the walk to its door, hedges round the lawn
        for i, d in enumerate((19, 27, 53, 61)): at(('nu_rosesred', 'nu_rosesgold')[i % 2], d, sd * 7.5, 90)
        for i, d in enumerate((23, 32, 48, 57, 66)): at(('nu_coneyew', 'nu_ballyew', 'nu_birdyew')[(i + (sd > 0)) % 3], d, sd * 13.5, 0 if sd < 0 else 180, scale=1.15)
        for i in range(12): at('nu_hedge', 16 + 4 * i, sd * 3.6, 90)
        for i in range(17): at('nu_hedge', 8 + 4 * i, sd * 32, 90, scale=1.0)
        for i in range(6): at('nu_hedge', 73, sd * (12 + 4 * i), 0)
        for r_ in (17, 25): [at(('nu_rosesgold', 'nu_rosesred')[(i + r_) % 2], 16 + 10 * i, sd * r_, 90) for i in range(5)]
    at('nu_gate', 74, 0)
    for i, (m, sd, q) in enumerate(((18700, 'left', 'sl_bungalow'), (18860, 'left', 'sl_tudor'), (18940, 'right', 'sl_bungalow'), (19060, 'right', 'sl_tudor'), (19220, 'left', 'sl_bungalow'), (19330, 'right', 'sl_house2'), (19420, 'left', 'sl_tudor'), (19520, 'right', 'sl_bungalow'), (19600, 'left', 'sl_house2'), (19680, 'right', 'sl_tudor'), (19770, 'left', 'sl_church'), (19790, 'right', 'sl_shop2'), (19860, 'left', 'sl_tudor'), (19880, 'right', 'sl_row'), (19886, 'right', 'sl_row2'), (19960, 'left', 'sl_shop'), (19990, 'right', 'sl_tudor'), (20050, 'left', 'sl_shop2'), (20090, 'left', 'sl_row'), (20096, 'left', 'sl_row2'), (20120, 'right', 'sl_shop'), (20170, 'left', 'sl_tudor'), (20230, 'left', 'sl_hotel'))): home(q, m, sd, {'sl_bungalow': 21, 'sl_tudor': 19, 'sl_church': 26, 'sl_hotel': 24}.get(q, 14))
    for a_, b_, sd in ((18830, 18900, 'left'), (18905, 18980, 'right'), (19030, 19095, 'right'), (19185, 19260, 'left'), (19385, 19460, 'left'), (19490, 19560, 'right'), (19650, 19720, 'right'), (19830, 19900, 'left')): L.extend(put('nu_hedge', m, sd, 8.2, facing='along', rot=90, keep=True, clearM=1, unlessBuilt=0, pinned=True) for m in range(a_, b_, 4) if not (a_ + b_) // 2 - 4 < m < (a_ + b_) // 2 + 3)
    S['placeReachM'].update(nu_hotel=1600, nu_hedge=260, nu_coneyew=320, nu_ballyew=320, nu_birdyew=320, nu_rosesred=240, nu_rosesgold=240, nu_fountain=400, nu_gate=400, te_postoffice=1200)
    S['treeRows'] = S['treeRows'] + [api['row'](18900, 20160, 9.2, 'both', ('gualanday0',), 34, gap=.15, scale=.8)]
    S['finishView'].update(bearingDeg=round((face + 180) % 360), liftM=5, pushM=-6, pitchDeg=0, arcUpM=2)
