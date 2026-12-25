"""[meteora treatment, 25 Dec 2026] Where every tower stands: its shape and size (rock_kit.py SHAPES), its place beside the road or on the map, how it is turned. No foot comes nearer than 7.4 m to the middle of any part of the road (assert below).
Spots are written as road metre + metres right (minus: left) + metres further on straight ahead, or as a place on the map; heights come from the baked ground."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meteora import Road, Land
from meteora.rock_kit import SHAPES
W, G = Road(), Land()


def spot(m, right, ahead=0): x, y = W.pos(m, right); h = math.radians(W.head(m)); return W.ll(x + math.sin(h) * ahead, y + math.cos(h) * ahead)


#  shape  size  (metre, right, ahead) or (lat, lon)      turned (degrees from facing the road, or a compass way for a place on the map)      top: a height of its own
ROWS = [
    # Kastraki: straight up behind the roofs, the nearest over the lane itself
    ('e', .92, (1200, 150, 0), 10), ('c', 1.05, (1440, 118, 0), -20), ('f', 1.25, (1624, 40, 0), 30), ('a', 1.05, (1800, 66, 0), 60), ('b', 1.1, (1770, -58, 0), 0), ('d', 1.1, (1930, 48, 0), 40), ('c', .80, (1935, -82, 0), 200),
    ('a', 1.12, (2120, 8, 112), 0), ('b', 1.05, (2090, -34, 150), 90), ('f', 1.1, (2275, 36, 0), 10), ('d', 1.0, (2330, -46, 0), 150), ('e', .80, (2440, -112, 30), 170), ('b', 1.1, (2600, -66, 0), 20), ('f', 1.15, (2640, 52, 0), 100),
    ('a', 1.25, (1930, 4, 170), 90), ('e', 1.0, (1690, 4, 300), 20), ('d', 1.0, (5000, 20, 76), 0),
    # the rock gate
    ('g', 1.0, (2912, -36, 0), 6), ('g', 1.06, (2918, 37, 0), 176), ('f', .95, (2828, 36, 0), 60), ('b', .74, (2800, -44, 0), 10),
    # under the monasteries
    ('b', .80, (3180, 62, 0), 80), ('f', 1.05, (3455, 38, 0), 0), ('a', .80, (3560, -58, 0), 160), ('b', .86, (3730, -40, 0), 30), ('d', .95, (3985, 44, 0), 0), ('f', .95, (4130, -34, 0), 120), ('a', .80, (4395, -55, 0), 30), ('d', .72, (4560, 38, 0), 60),
    # the climb and the high road: one over every bend
    ('b', .66, (5125, 36, 0), 0), ('d', .66, (5290, 36, 0), 90), ('f', .92, (5570, -30, 0), 40), ('b', .62, (5905, -36, 0), 0), ('c', .55, (6120, -44, 0), 0), ('f', 1.0, (6330, -32, 0), 10), ('d', .74, (6930, -38, 0), 180), ('b', .72, (7190, -40, 0), 0), ('f', .9, (7420, 36, 0), 0),
    ('d', .62, (7905, -34, 0), 20), ('f', .8, (8300, -30, 0), 0), ('d', .8, (8640, -42, 0), 80), ('f', .85, (9060, 30, 0), 0), ('b', .55, (9420, -36, 0), 10),
    # islands in the mist, seen from the high road
    ('a', 1.0, (39.7212, 21.6272), 20), ('b', 1.15, (39.7220, 21.6291), 0), ('c', .95, (39.7201, 21.6293), 100), ('d', 1.2, (39.7217, 21.6249), 60), ('f', 1.5, (39.7207, 21.6316), 0), ('b', 1.25, (39.7192, 21.6338), 150), ('e', .85, (39.7180, 21.6318), 200), ('f', 1.6, (39.7181, 21.6352), 30), ('d', 1.3, (39.7168, 21.6345), 0), ('a', .95, (39.7158, 21.6327), 80), ('b', 1.2, (39.7236, 21.6283), 10),
    ('c', .9, (39.7243, 21.6236), 300), ('a', 1.1, (39.7254, 21.6215), 40), ('b', 1.2, (39.7266, 21.6233), 0), ('d', 1.3, (39.7238, 21.6214), 90), ('a', .9, (39.7279, 21.6289), 0),
    # the wall over Kalambaka
    ('e', 1.05, (39.7098, 21.6236), 190), ('c', 1.25, (39.7104, 21.6262), 170), ('b', 1.4, (39.7093, 21.6268), 0), ('e', 1.15, (39.7108, 21.6296), 185), ('a', 1.35, (39.7099, 21.6319), 200), ('b', 1.35, (39.7094, 21.6338), 0), ('c', 1.25, (39.7090, 21.6360), 175), ('a', 1.2, (39.7082, 21.6375), 160), ('c', 1.2, (39.7080, 21.6402), 180), ('d', 1.5, (39.7078, 21.6426), 200), ('a', 1.2, (39.7092, 21.6436), 120), ('f', 1.7, (39.7086, 21.6305), 0), ('d', 1.4, (39.7089, 21.6250), 30),
]
# the monasteries: which house, its tower and size, where, the height of its floor above the sea, which way its front looks (compass)
MONKS = {
    'Megalo Meteoro': ('megalo', 'megalo', 1.32, (39.7258, 21.6257), 598, 200), 'Varlaam': ('broad', 'megalo', 1.02, (39.7246, 21.6296), 545, 150), 'Rousanou': ('keep', 'finger', .78, (4888, -56, 0), 470, 172), 'Agios Nikolaos': ('keep', 'finger', .70, (3322, -50, 0), 432, 150),
    'Agia Triada': ('spire', 'finger', 1.12, (39.7152, 21.6374), 588, 20), 'Agios Stefanos': ('broad', 'megalo', .85, (39.7094, 21.6397), 604, 190),
    'Over the square': ('spire', 'finger', 1.0, (13520, 4, 330), 322, 192),
}


def _tower(n, k, at, rot, floor=None):
    q = SHAPES[n]; la, lo = spot(*at) if len(at) == 3 else at; x, y = W.xy(la, lo); foot = max(v for h, v in q['out'] if h < .2); big = max(q['a'], q['b']) * k * foot
    yaw = rot if len(at) == 2 or floor else W.head(at[0]) + (90 if at[1] < 0 else -90) + rot      # (its front, −z, looks at the road)
    t = np.linspace(0, math.tau, 40, endpoint=False); p = q['p']; r0 = (np.abs(np.sin(t) / q['a']) ** p + np.abs(np.cos(t) / q['b']) ** p) ** (-1 / p) * k * foot; a = t + math.radians(yaw); X, Y = x + np.sin(a) * r0, y + np.cos(a) * r0
    off = float(W.near(*W.ll(X, Y))[0].min()); g = [G.at(*W.ll(u, v)) for u, v in zip(X[::4], Y[::4])]; base = min(max(min(g) + 22 * k, np.mean(g) - 10 * k), np.mean(g)) if floor is None else floor - q['h'] * k
    return dict(n=n, k=k, lat=round(float(la), 6), lon=round(float(lo), 6), yaw=round(yaw % 360, 1), y=round(float(base), 1), top=round(float(base) + q['h'] * k, 1), r=big, off=off, low=float(min(g)), x=float(x), yy=float(y))


TOWERS = [_tower(*r) for r in ROWS]; HOUSES = {n: {**_tower(t, k, at, face, floor), 'house': h} for n, (h, t, k, at, floor, face) in MONKS.items()}
if __name__ == '__main__':
    for t in [*TOWERS, *HOUSES.values()]: print(t['n'], t['k'], f"off {t['off']:.1f} base {t['y']} ground {t['low']:.0f} top {t['top']}", '<<<<' if t['off'] < 7.4 or t['y'] - 32 * t['k'] > t['low'] else '')
else: assert all(t['off'] >= 7.4 for t in [*TOWERS, *HOUSES.values()]), [(t['n'], t['lat'], t['off']) for t in [*TOWERS, *HOUSES.values()] if t['off'] < 7.4]


def model(t, **o): return {'asset': f"gr_vrachos{t['n']}", 'lat': t['lat'], 'lon': t['lon'], 'rot': round(-t['yaw'] % 360, 1), 'pinned': True, 'overRoad': True, 'yAbs': t['y'], 'clearM': round(t['r'] + 2), 'scale': t['k'], **o}


def apply(S, api):
    P = S['place']; old = ('gr_rock', 'gr_mandilas', 'gr_megalo', 'gr_varlaam', 'gr_triada', 'gr_stefanos', 'gr_rousanou', 'gr_nikolaos', 'gr_skalia', 'gr_dichty'); S['place'] = P = [p for p in P if not p['asset'].startswith(old)]
    P += [model(t) for t in TOWERS]
    for t in HOUSES.values(): P += [model(t), {'asset': f"mt_moni{t['house']}", 'lat': t['lat'], 'lon': t['lon'], 'rot': round(-t['yaw'] % 360, 1), 'pinned': True, 'overRoad': True, 'yAbs': round(t['top'] - .5, 1), 'clearM': 1, 'scale': t['k']}]
    S['kits'] = ['models/meteora/rock.json'] + S['kits']; S['placeLodM'] = [420, 1100]; S['placeReachM'] = {**S.get('placeReachM', {}), **{f'gr_vrachos{n}': 6000 for n in SHAPES}, **{f'mt_moni{n}': 6000 for n in ('megalo', 'broad', 'spire', 'keep')}}
