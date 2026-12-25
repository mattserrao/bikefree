"""[wuling treatment, 24 Dec 2026] Wuling Pass's own parts, called at the end of wuling() in tools/iconic_scenes.py. Everything here is written in metres ridden, as the app counts them; the scene script counts
points of the road file (10 m each before its bends were smoothed), so points() turns the finished scene back and its own true_metres() then lands on the same metres again.
way.py: the road; forest.py, village.py, ridge.py: the three parts of the climb; kit.py: the models; ground.py: the land shaped by hand, run once."""
import math
import numpy as np
from . import forest, places, ridge, village
from .way import WAY, points, ridden

PARTS = (places, village, forest, ridge)


def dress(S, put, R):
    from polish.banks import Banks
    ridden(S); B = Banks('wuling'); W = WAY
    def level(m, sd, lat, r): h = [B.h(*W.at(m + a * r, (lat + b * r) * (1 if sd == 'right' else -1))) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]; return max(h) - min(h)
    up = lambda m: 'right' if W.up(m) > 0 else 'left'
    api = dict(put=put, up=up, dn=lambda m: 'left' if up(m) == 'right' else 'right', R=R, W=W, level=level, h=B.h, END=S['road']['zones'][-1]['toM'], FIN=S['raceDay']['finishM'])
    for p in PARTS: p.apply(S, api)
    # what stands on the old concrete stands on its top: it falls away from the road (kit.py apron, js/engine/shoulder.js bank)
    from .places import APRONS
    on = lambda m, sd: any(a - 1 <= m <= b + 1 and s in (sd, 'both') for a, b, s in APRONS); top = lambda lat: round(.055 - .068 * max(0, min(lat, 9) - 3.75), 2)
    for p in S['place']:
        if not p.get('atM'): continue
        if p['asset'][:3] == 'wu_' and on(p['atM'], p['side']): p['lateralM'] = min(p['lateralM'], 7.6 if 'coach' not in p['asset'] else 7.4); p['roadYM'] = top(p['lateralM'])
        elif p['asset'][:7] in ('wl_shop', 'wl_stal', 'wl_deck', 'wl_brea') or p['asset'] in ('wl_tea', 'wl_police', 'wl_policeb', 'wl_temple') and p['lateralM'] < 17 and p['atM'] != 1702: p['roadYM'] = -.36 if p['asset'] != 'wl_break' else -.42
    for q in S['roadsidePeople']:
        q['look'] = {'shirts': ['#e8e2d4', '#c8402a', '#e0ab2a', '#3f8a86', '#5b86b4', '#e79ab4', '#7fa05a', '#d9dfe0'], 'pants': ['#6b7686', '#8a7a62', '#4f5a68', '#a39a86'], 'shorts': ['#7a8494', '#a08e70', '#5d6a78'], 'skirtCols': ['#b5483a', '#5b7d94', '#d9c79a']}      # (bright: against the low sun a dark coat is a black cut-out)
        if q.get('yM') is None and on(q['atM'], q['side']) and (q['lat'] < 9 or q['atM'] == 9205): q['roadYM'] = top(q['lat']) if q['lat'] < 9 else -.42
    S['raceDay']['floors'] = [[a, b, g, top(5.4)] for a, b, sd in APRONS for g, n in ((-1, 'left'), (1, 'right')) if sd in (n, 'both')]      # (phones: the crowd on the slabs too)
    return points(S)
