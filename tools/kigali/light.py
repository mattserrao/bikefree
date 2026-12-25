"""The blue hour on both laps (the owner, 25 Dec 2026). The sky is js/engine/routes.js "kigali"; here the words, the older look that phones draw, the race's crowds, what is seen from where, and two of the evening's three great moments:
the moto-taxis that ride along on Kacyiru avenue and the fireworks over the dome (the third, the lights on the hills, is hills.py)."""
import math
from . import VIEWS, COB, HEAD, TOP
from .city import DOME


def apply(S, api):
    M, END, R = api['M'], api['END'], api['R']; W = __import__('kigali').way()
    S['timeOfDay'] = 'evening'; S['lighting'] = {'baked': 'evening', 'sun': {'elev': 7, 'az': 262}, 'windowM': 6000, 'tune': {'elev': 7, 'az': 262, 'top': '#1f3a6a', 'horizon': '#dcb49c', 'sun': '#ffdcc4', 'hemiSky': '#8fa6d8', 'hemiGround': '#7a6a62', 'hemiI': 1.35, 'sunI': .85, 'exposure': 1.05}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Blue hour', 'clouds': 'Cloud over the hills', 'rain': 'Lights on wet cobbles'}}
    # ---- the race's people: three deep where it matters, eight at the foot and the head of the cobbles, two all the way up between the walls
    RD = S['raceDay']; q0 = RD['crowd'][0]; RD['noCrowd'] = []; RD['bankM'] = 2.6; RD['ownLook'] = True
    def between(a, b):      # two deep between the walls; one where the wall is low and the hills open behind it
        cuts = sorted({a, b, *(v for u, w, sd, *_ in VIEWS if u > COB for v in (u - 2, min(w + 2, b)))}); out = []
        for u, v in zip(cuts, cuts[1:]):
            low = next((sd for p, q, sd, *_ in VIEWS if p - 3 < (u + v) / 2 < q + 3), None)
            out += [(u, v, 1.9, 2, 'Kimihurura', {'barrier': False})] if low is None else [(u, v, 1.9, 2, 'Kimihurura', {'barrier': False, 'sides': [-low]}), (u, v, .8, 1, 'Kimihurura', {'barrier': False, 'sides': [low]})]
        return out
    RD['crowd'] = [{**q0, 'fromM': a, 'toM': b, 'perM': n, 'rows': r, 'cheer': .95, 'name': w, **o} for a, b, n, r, w, o in ((0, 182, .9, 3, 'Kigali', {}), (6952, 7082, .7, 2, 'Kigali Golf', {'barrier': False}), (7300, 7541, 1.0, 3, 'Kigali Golf', {'barrier': False}), (8390, 8461, .6, 2, 'Kacyiru', {'barrier': False}), (12590, 12741, .7, 2, 'Kimihurura', {'barrier': False}),
        (COB + 12, 12861, 2.6, 9, 'Kimihurura', {}), *between(12886, 13877), (13888, HEAD - 6, 2.6, 9, 'Kimihurura', {}), (14830, 14981, .7, 2, 'Kigali', {'barrier': False}), (15010, END, 1.0, 3, 'Kigali', {}))]
    RD['barriers'] = [{'fromM': 0, 'toM': 260}, {'fromM': 15000, 'toM': END}]; RD['paint'] = [{'fromM': a, 'toM': b, 'perKm': 26, 'words': .85} for a, b in ((0, 200), (6950, 7550), (12600, 12740), (15000, END))]
    # ---- the company of moto-taxis
    off, R2 = [], __import__('random').Random(41)
    for i in range(24): off.append([round(-19 + 2.55 * i + R2.uniform(-.7, .7), 1), f'kg_boda{(i * 2 + i // 3) % 3}', round((.85 if i % 2 else -.85) + R2.uniform(-.2, .2), 2)])
    S['street']['movers'].append({'kind': 'escort', 'asset': 'kg_boda0', 'fromM': 7790, 'toM': 9880, 'off': off, 'lats': [[7690, -6.7], [10110, -6.7], [10230, -2.6], [10600, -2.6]]})
    # ---- fireworks over the dome
    back = math.radians(W.head(END - 2)); f = []
    for b, d in ((250, 120), (285, 130), (215, 95), (320, 100), (268, 170), (240, 180)): f.append([round(DOME[0] + d * math.cos(math.radians(b)) / 111320, 6), round(DOME[1] + d * math.sin(math.radians(b)) / 111257, 6), 1502])
    S['fireworks'] = {'atM': END - 40, 'side': 'right', 'lat': 160, 'reachM': 60, 'seconds': 34, 'from': f, 'high': [105, 190], 'sizeK': 3.4, 'salvo': 2, 'sparkK': 1.8, 'during': [15330, END]}
    # ---- the finish looks back at the dome
    e = W.at(END - 1); deg = math.degrees(math.atan2((DOME[1] - e[1]) * math.cos(math.radians(e[0])), DOME[0] - e[0])) % 360
    S['finishView'] = {'coastM': 24, 'brakeMps2': 3.4, 'side': 'left', 'bearingDeg': round(deg + 4), 'pushM': -26, 'liftM': 8, 'pitchDeg': 5, 'arcM': 8, 'arcUpM': 3}
    # ---- wild trees stand clear of the lines to the dome and of the lake
    lanes, seen = [], set()
    for m in (4470, 4560, 4650, 4740, 4830, 4920, 5010, *range(8680, 10060, 110), *range(14240, 15000, 90)):
        a = W.at(m); d = math.hypot((DOME[0] - a[0]) * 111320, (DOME[1] - a[1]) * 111257); t = 45.
        while t < min(d - 60, 1500):
            k = t / d; p = (a[0] + (DOME[0] - a[0]) * k, a[1] + (DOME[1] - a[1]) * k); c = (round(p[0] * 2400), round(p[1] * 2400)); t += 48
            if c not in seen: seen.add(c); lanes.append({'lat': round(p[0], 6), 'lon': round(p[1], 6), 'widthM': 54})
    lanes += [dict(zip(('lat', 'lon'), W.at(s, -l)), widthM=60) for s in range(5600, 6230, 50) for l in (24, 70, 120)] + [dict(zip(('lat', 'lon'), W.at(s, sd * l)), widthM=58) for a, b, sd, *_ in VIEWS for s in range(a, b + 40, 34) for l in (24, 62, 105, 150)] + [dict(zip(('lat', 'lon'), W.at(s, l)), widthM=30) for s in range(12420, 12760, 26) for l in (-16, 14, 30)]
    for m in range(11760, 12360, 90):      # (the hill straight ahead as KN 5 falls towards it)
        a = W.at(m); b = math.atan2((30.0560 - a[1]) * 111257, (-1.9470 - a[0]) * 111320); lanes += [{'lat': round(a[0] + t * math.cos(b) / 111320, 6), 'lon': round(a[1] + t * math.sin(b) / 111257, 6), 'widthM': 50} for t in range(70, 620, 60)]
    S['viewLanes'] = lanes; S['treeTileM'] = 640
    S['description'] = ('The circuit of the first World Championships in Africa, in the blue hour. Out under the lit dome of the Convention Centre, down clean avenues between jacarandas, past the evening market and the garden walls of Nyarutarama to a lake in a green valley, and up the wall by the golf course. '
                        'On Kacyiru avenue a company of moto-taxis rides along with you, straight at the dome. Then the long fall down KN 5, and the climb everyone came for: thirteen hundred metres of cobbles up Kimihurura, lined ten deep, while the lights come on over a thousand hills. Two laps.')
