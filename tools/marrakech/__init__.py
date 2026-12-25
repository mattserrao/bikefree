"""[marrakech treatment, 25 Dec 2026] Marrakech, part by part: each file has apply(S, api), called at the end of marrakech() in tools/morocco_scenes.py, in the metres the app reads.
road.py (one carriageway, kerbs, side streets) · city.py (walls, arcades, gates, the covered market: rows of houses) · gardens.py (roses, palms, olives, the blue garden, the pool) · life.py (what stands and who walks there) ·
square.py (the great square, the tower, the finish) · light.py (gold to night, lamps, floodlights, what is seen from where)
Models: tools/blender/town/town_marrakech.py → models/town/town-mk.json; kit.py → models/marrakech/street.json. The land: ground.py and atlas.py, each run once on the freshly built files. Side streets: python3 tools/city_lap.py marrakech → junctions.json"""
import importlib, os, random
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RODE = 6371008.8 / 6378137      # (the app counts a ride's metres on a sphere of 6,371,009 m and lays the world out on one of 6,378,137. All metres here are those ridden)
# the gates, and where one part of the lap gives way to the next
NKO, DOU, KHE, DEB, AYL, HMA, ROY, AGN = 850, 1604, 3344, 5024, 5744, 7752, (8110, 8290, 8458), 9540      # (each on a straight piece of road: a gate's two halves meet over its middle)
SQ0, SQ1 = 10080, 250      # the great square: the lap's last metres and its first
TOWER = (31.62412, -7.99352)
PARTS = ('road', 'city', 'gardens', 'square', 'life', 'light')


def lap(_c=[]):
    """the ride in the app's metres (tools/city_lap.py), and spot(m, right): [lat, lon] beside it"""
    if not _c:
        from city_lap import city
        M = city('marrakech').Lap(); M.D = M.D * RODE; M.end = float(M.D[-1]); M.spot = lambda m, right=0: list(M.ll(*M.off(m, right)))[:2]; _c.append(M)
    return _c[0]


class Put:
    """sets things down beside the road: put(asset, metre, metres right of the middle, how much room it needs). Nothing in a street's mouth, on a crossing, in the lane, before a gate's pier or on another thing."""
    def __init__(s, S): s.S, s.busy, s.items, s.rows = S, [], S['street']['items'], S['treeRows']; s.M = lap(); s.n = {}
    def free(s, p, r, pad=0.): return all((p[0] - x) ** 2 + (p[1] - z) ** 2 > (r + q + pad) ** 2 for x, z, q in s.busy)
    def road(s, p): import numpy as np; return float(np.hypot(*(s.M.X - p).T).min())
    def mouth(s, m, sd, pad): return any(q['side'] == sd and abs(q['s'] - m) < q['hw'] + pad for q in s.S['avenue']['streets'])
    def __call__(s, asset, m, lat, r=.6, rot=0, force=False, **o):
        from .road import CROSS, edge
        import numpy as np
        m = m % s.M.end; sd = 1 if lat > 0 else -1; p = np.array(s.M.off(m, lat), float)
        if not force and (s.mouth(m, sd, r + 1.5) and abs(lat) < 40 or abs(lat) < edge(m, sd) and any(abs(c - m) < r + 2.4 for c in CROSS) or not s.free(p, r) or s.road(p) < min(abs(lat) - .8, 4.7 + r)): return False
        s.busy.append((float(p[0]), float(p[1]), r)); s.items.append({'asset': asset, 'atM': round(float(m), 1), 'side': 'right' if sd > 0 else 'left', 'lat': round(abs(float(lat)), 2), 'r': .5, 'rot': rot, 'foot': False, **o}); s.n[asset] = s.n.get(asset, 0) + 1; return True
    def at(s, asset, p, yaw, r=.6, y=None, **o):
        """the same at a place on the map (x, z) and a compass-free turn (its front along −z at 0)"""
        if r and not s.free(p, r): return False
        m, l = s.M.find(*p)[:2]; r and s.busy.append((float(p[0]), float(p[1]), r)); s.items.append({'asset': asset, 'atM': round(float(m) % s.M.end, 1), 'side': 'right' if l > 0 else 'left', 'lat': 9, 'r': .1, 'xz': [round(float(p[0]), 2), round(float(p[1]), 2)], 'yaw': round(float(yaw) % 360, 1), 'foot': False, **({'y': round(float(y), 2)} if y is not None else {}), **o}); s.n[asset] = s.n.get(asset, 0) + 1; return True
    def tree(s, m, lat, kind, k=1., r=1.0, force=False):
        import numpy as np
        m = m % s.M.end; sd = 1 if lat > 0 else -1; p = np.array(s.M.off(m, lat), float)
        if not force and (s.mouth(m, sd, 2.8) and abs(lat) < 60 or not s.free(p, r) or s.road(p) < min(abs(lat) - 1.5, 7)): return False
        s.busy.append((float(p[0]), float(p[1]), r)); s.rows.append({'fromM': round(float(m), 1), 'toM': round(float(m) + .5, 1), 'lateralM': round(abs(float(lat)), 1), 'everyM': 5, 'species': [kind], 'sides': 'right' if sd > 0 else 'left', 'scale': round(k, 2)}); return True
    def treeat(s, p, kind, k=1., r=1.0): m, l = s.M.find(*p)[:2]; return s.tree(float(m), float(l), kind, k, r)
    def line(s, seq, a, b, lat, step, R=None, **o):
        """one after the other, seq [(asset, room)], from a to b"""
        m, i = a, 0
        while m < b:
            n, r = seq[i % len(seq)]
            if s(n, m, lat, r, **o): i += 1; m += step * (1 if R is None else .8 + .4 * R.random())
            else: m += 1.5


def dress(S):
    M = lap(); api = dict(END=round(M.end, 1), M=M, R=random.Random(1062))
    S['street'] = {'kit': 'models/marrakech/street.json', 'kits': [], 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'cars': [], 'fences': [], 'items': [], 'every': [], 'movers': []}; S['streetPeople'] = {'seed': 62, 'zones': []}; S['treeRows'] = []; S['roadsidePeople'] = []
    for p in PARTS:
        if p == 'gardens': api['put'] = Put(S)
        if os.path.exists(os.path.join(os.path.dirname(__file__), f'{p}.py')): importlib.import_module(f'marrakech.{p}').apply(S, api)
    return S
