"""The finish at Arashiyama: hundreds of lanterns on the river, fires that draw a ring and a blossom on the dark hills, fireworks over the bridge under the moon (owner, 25 Dec: "All three"); and where the camera looks, there and on the way."""
import math
import numpy as np
from italy_scenes import FINISH_VIEW
from . import city, land, plan
from .plan import END, FIN, LAST, QUAY, TOGE, FARB, KINB, KIN1, BENDP, at, off, river


def drape(c, pts, seen):      # points of a figure as it is seen from `seen`, laid on the hillside
    c = np.array(c, float); s = np.array(seen, float); d = (c - s) / np.hypot(*(c - s)); r = np.array((d[1], -d[0])); y0 = city.ground(*c); e = plan.height(END) + 6; L0 = np.hypot(*(c - s)); out = []
    for a, b in pts:      # a to the right, b upwards, in metres at the figure's own distance
        best = None
        for t in np.arange(-260, 420, 6.0):
            p = c + d * t; p = s + (p - s) + r * a * (L0 + t) / L0; h = city.ground(*p); want = e + (y0 + b - e) * (L0 + t) / L0
            if h >= want: best = (p, h); break
        if best: out.append((*best[0], best[1]))
    return out


def apply(S, api):
    m, E, LL = api['m'], api['END'], api['ll']; q = lambda p: [round(float(v), 6) for v in plan.ll(*p)]
    S['waterLanterns'] = {'y': plan.W_OI + .14, 'size': 1.25, 'seed': 7, 'colors': ['#ff8a3a', '#ffb347', '#ff6a4a', '#ffd070', '#ff9ab0'], 'zones': [{'fromM': m(QUAY[0] - 20), 'toM': m(QUAY[1]), 'side': 'right', 'lat': [16, 120], 'per100': 85}, {'fromM': m(LAST[0] - 10), 'toM': E, 'side': 'left', 'lat': [62, 200], 'per100': 150}]}
    see = at(FIN + 30); ring = [(150 * math.sin(a), 150 * math.cos(a) * .62 - 22) for a in np.linspace(0, 2 * math.pi, 61)[:-1]]
    def blossom(R=250):      # five petals, each notched at its tip
        P = []
        for k in range(5):
            a0 = k * 2 * math.pi / 5
            for t in np.linspace(-1, 1, 13): r = R * (.34 + .66 * (1 - abs(t) ** 2.6) ** .55 - .13 * math.exp(-(t / .16) ** 2)); a = a0 + t * math.pi / 5 * .92; P.append((r * math.sin(a), r * math.cos(a) * .72))
        return P
    F = drape(land.FIRES[0], ring, see) + drape(land.FIRES[1], blossom(), see); print('  fires', len(F)); S['shoreFires'] = {'points': [[*q(p[:2]), round(float(p[2]) + 9, 1)] for p in F], 'waterM': 0, 'dry': True, 'fromM': m(LAST[0] - 60), 'fullM': m(FIN - 60), 'sizeM': 10, 'farK': .0062, 'smoke': 0, 'windDeg': 250}
    S['fireworks'] = {'atM': m(FIN), 'side': 'left', 'lat': 120, 'reachM': 60, 'seconds': 34, 'from': [[*q(river(u, v)), plan.W_OI + 1] for u, v in ((70, -60), (120, -95), (170, -50), (30, -110), (230, -80))], 'high': [75, 135], 'sizeK': 1.9, 'sparkK': 1.5, 'during': [m(LAST[0] + 70), E]}
    see = np.array(at(END - 10)); br = np.array(river(20, -60)) - see; b = math.degrees(math.atan2(*br)) % 360
    S['finishView'] = {**{k: v for k, v in FINISH_VIEW.items() if k != 'viewDeg'}, 'coastM': 30, 'bearingDeg': round(b + 9), 'side': 'left', 'turnDeg': 30, 'pushM': -14, 'liftM': 5, 'pitchDeg': 6, 'arcM': 5, 'arcUpM': 2, 'clearM': 80}; S['preview'] = {'positionM': m(FIN - 40), 'camera': 'chase'}
    from region_kit import sight
    S['sights'] = [sight(n, *q(p), topM=t, wideM=w) for n, p, t, w in (('The vermilion gates of Fushimi Inari', at(300), 53, 10), ('The long hall', off((plan.HALL[0] + plan.HALL[1]) / 2, 42), 60, 96), ('Yasaka Pagoda', city.PAGODA, 128, 26), ('The great torii', at(plan.TORII), 76, 36), ('The golden pavilion', land.PAV, 113, 20), ('Ninna-ji’s gate', off(plan.NINNA, 27), 112, 25), ('Togetsukyō', at(TOGE), 53, 150))]
