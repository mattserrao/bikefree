"""[central park treatment, 24 Dec 2026] Central Park's own parts, each with apply(S, api), called at the end of centralpark() in tools/newyork_scenes.py. All metres are the ridden lap's, as the game counts them.
  sights   Bethesda Terrace, Bow Bridge, Belvedere on its rock; the waters; the ground and trees that open them
  woods    the trees along the drive, chapter by chapter (which kinds grow where in the park itself: kinds(), used by tools/centralpark_park.py)
  north    meadows with ball fields, the North Woods' rock, the Pool
  life     geese off the Reservoir, the gust on Harlem Hill, the bronze cat, sailboats; spectators at the key places only
  parklife the Reservoir's gate house and fountain, tennis, picnics, the pianist, rowers on the Lake, kites; houses along the avenues
Models: tools/centralpark/kit.py. The engine's side: "centralpark" in js/engine/routes.js. The camera's turns: tools/sights/glances.json."""
import importlib, math, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sea_slope import Way

RIDE = 6371008.8 / 6378137      # (the game counts a ride on an earth of 6,371,008.8 m and lays its map on one of 6,378,137 m: js/gpx.js, js/world/toolbox/core/geo.js)


class Lap(Way):
    """Way in the ride's own metres."""
    def __init__(s, rid): super().__init__(rid); s.end = s.total * RIDE
    def i(s, m): return super().i((m % s.end) / RIDE)
    def near(s, lat, lon): r, m, side, h = super().near(lat, lon); return r, m * RIDE, side, h


W = Lap('centralpark'); END = round(W.end, 1)
PARTS = ('sights', 'woods', 'north', 'life', 'parklife')


def bearing(la, lo, m):
    """From a place to the drive at metre m: a model whose front is −z looks at the rider there."""
    a, b = W.at(m); return math.degrees(math.atan2((b - lo) * math.cos(math.radians(la)), a - la))


def shift(la, lo, east, north): return round(la + north / 111320, 6), round(lo + east / (111320 * math.cos(math.radians(la))), 6)


def lanes(la, lo, ms, w, upto=1.0, start=16, step=13):
    """Trees out of the way between the drive (each metre of ms) and a place."""
    out = []
    for m in ms:
        a, b = W.at(m); L = math.hypot((la - a) * 111320, (lo - b) * 111320 * math.cos(math.radians(la))); t = start
        while t < L * upto: out.append({'lat': round(a + (la - a) * t / L, 6), 'lon': round(b + (lo - b) * t / L, 6), 'widthM': w}); t += step
    return out


def clear(S, things):
    """The drive's fences, benches and bins broken off where a thing reaches over them."""
    import numpy as np
    f = lambda v: float(np.ravel(v)[0]); R = {'cq_wornrockcat': (7.2, 4.4), 'cq_wornrockoa': (11, 6.2), 'cq_wornrockob': (15, 7), 'cq_wornrockoc': (8.5, 5.2), 'cq_wornrockod': (6.5, 5.4)}
    for q in things:
        d, m, side, _ = (f(v) for v in W.near(q['lat'], q['lon'])); rx, rz = (v * q.get('scale', 1) for v in R[q['asset']]); sd = 'left' if side < 0 else 'right'
        if d - rz * 1.15 > 11.4: continue
        a, b = m - rx * .8, m + rx * .8; S['street']['fences'] = [v for w in S['street']['fences'] for v in ([w] if w['side'] != sd or w['asset'] == 'archwall' or b < w['fromM'] or a > w['toM'] else [{**w, 'toM': round(a, 1)}, {**w, 'fromM': round(b, 1)}])]
        S['street']['every'] = [v for w in S['street']['every'] for v in ([w] if w['side'] != sd or b < w['fromM'] or a > w['toM'] else [{**w, 'toM': round(a, 1)}, {**w, 'fromM': round(b + w['everyM'] * .3, 1)}])]


def dress(S, at):
    from region_kit import pad, pinned
    api = dict(W=W, END=END, at=at, pad=pad, pinned=pinned, R=random.Random(1858), bearing=bearing, shift=shift, lanes=lanes, clear=clear)
    S['kits'] = S['kits'] + ['models/centralpark/sights.json']; S['street']['kits'] = ['models/centralpark/street.json']
    for p in PARTS: importlib.import_module(f'centralpark.{p}').apply(S, api)
    return S
