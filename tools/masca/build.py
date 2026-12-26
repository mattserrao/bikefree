"""The helpers all of Masca's parts share: putting a thing by the road or on the map, a street of houses wall to wall, pavements that follow the road."""
import math, random
from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon
from . import way as W
MC, TF = 'models/masca/street.json', 'models/timanfaya/street.json'
ROAD = LineString([W.plan(m) for m in range(0, int(W.END) + 1, 3)])
# width, depth of every house
SIZE = {'mc_casa0': (13.5, 8.2), 'mc_casa1': (16.5, 8.4), 'mc_casa2': (13.5, 8.6), 'mc_casa3': (14.5, 9), 'mc_casa4': (9.5, 7.8), 'mc_casa5': (18, 8), 'mc_casa6': (14.5, 8.8), 'mc_pajar': (9, 6.5),
        'casa0': (9.5, 8), 'casa1': (12, 9), 'casa2': (8, 9), 'casa3': (14, 8), 'casa4': (10, 10), 'casa5': (12.2, 8), 'casa6': (7.5, 8), 'casa7': (13, 9), 'casona0': (15, 10), 'casona1': (12, 9)}


class Taken:
    def __init__(s): s.g, s.t = [], None
    def add(s, p): s.g.append(p); s.t = None
    def hit(s, p, tol=.4):
        if not s.g: return False
        s.t = s.t or STRtree(s.g); return any(s.g[i].intersection(p).area > tol for i in s.t.query(p))
T = Taken()


def box(x, z, front, w, d):
    """the ground a house takes: the middle of its front wall at x, z, looking out to the compass heading `front`"""
    a = math.radians(front); fx, fz = math.sin(a), -math.cos(a); rx, rz = -fz, fx; return Polygon([(x + rx * u - fx * v, z + rz * u - fz * v) for u, v in ((-w / 2, 0), (w / 2, 0), (w / 2, d), (-w / 2, d))])


def kit(S): return S.setdefault('roadKit', {'kit': MC, 'kits': [TF], 'items': [], 'fade': .5, 'shadow': {'none': ['mc_acera', 'mc_acerah', 'mc_camino', 'mc_plaza', 'mc_era', 'mc_helecho', 'mc_tocon', 'aloe', 'macetas']}, 'lie': {'mc_muro': 6, 'mc_bancal': 8, 'mc_bancalv': 8, 'mc_bancalp': 8, 'tapia': 6, 'tapia_b': 6, 'tapia_p': 6}})
def put(S, asset, m, side, lat, **o): q = {'asset': asset, 'atM': round(m, 1), 'side': side, 'lat': round(lat, 2), **o}; kit(S)['items'].append(q); return q
def pin(S, asset, x, z, y, front, **o):
    """on the map: x, z in way's plan, its own height, the compass heading its front looks out to"""
    q = {'asset': asset, 'll': list(W.latlon(x, z)), 'y': round(y, 2), 'yaw': round(-front % 360, 1), **o}; kit(S)['items'].append(q); return q

def rock(S, asset, x, z, y, turn, k=1.):
    """a tooth of rock (rock_kit.py), its foot at the height y"""
    la, lo = W.latlon(x, z); S['place'].append({'asset': f'mc_{asset}_aguja', 'lat': la, 'lon': lo, 'rot': round(turn % 360, 1), 'pinned': True, 'overRoad': True, 'yAbs': round(y, 2), 'clearM': 0, 'scale': k})


def street(S, a, b, side, lat, names, seed, gap=(.3, 1.4), skip=(), wall=None, up=0., deep=0.):
    """houses side by side from a to b, their fronts `lat` from the road's middle; where one doesn't fit the next kind is tried"""
    R = random.Random(seed); sd = 1 if side == 'right' else -1; m, last, n = a, [], 0
    while m < b:
        hop = next((q for p, q in skip if p <= m < q), None)
        if hop: m = hop; continue
        pick = [q for q in names if q not in last[-2:]]; R.shuffle(pick)
        for q in pick:
            w, d = SIZE[q]; mid = m + w / 2; l = lat + R.choice((0, 0, .4, .9)) + deep * R.random(); x, z = W.plan(mid, sd * l); front = W.head(mid) - 90 * sd; g = box(x, z, front, w, d)
            if mid + w / 2 > b + 3 or any(p < mid + w / 2 and mid - w / 2 < e for p, e in skip) or ROAD.distance(g) < lat - 1.4 or T.hit(g): continue
            put(S, q, mid, side, l, up=up); T.add(g); last.append(q); m = mid + w / 2 + R.uniform(*gap); n += 1; break
        else:
            if wall and all(not (p < m + 6 and m < e) for p, e in skip):
                x, z = W.plan(m + 3, sd * (lat + .4)); g = box(x, z, W.head(m + 3) - 90 * sd, 6, .6)
                if not T.hit(g, .1) and m + 6 < b: put(S, R.choice(wall), m + 3, side, lat + .4); T.add(g)
                m += 6.05
            else: m += 2
    return n


def walk(S, a, b, sides, asset='mc_acera', lat=3.62, skip=()):
    """a pavement in pieces of 6 m, each in one plane with the street beside it"""
    for sd in sides:
        s = 1 if sd == 'right' else -1; m = a
        while m + 3 <= b + .1:
            half = abs(bend(m + 3)) > .010 or m + 6 > b; n = 3 if half else 6; long = n / max(.55, 1 - s * (lat + 1.5) * bend(m + n / 2)); c = m + long / 2      # (metres of the road that this piece lies beside)
            if not any(p < c < q for p, q in skip): put(S, asset + 'h' * half, c, sd, lat, foot=False, y=round((W.ele(m) + W.ele(m + long)) / 2 - .02, 3), lean=round((W.ele(m + long) - W.ele(m)) / n * s, 4))
            m += long
def bend(m, s=8): return math.radians((W.head(min(m + s, W.END)) - W.head(max(m - s, 0)) + 180) % 360 - 180) / (2 * s)


def square(S, m, along, deep, lat=13.4, up=.02):
    """a flagged square right of the road at m, `along` by `deep` pieces of 10 m, in one plane with the street; at(d, l) → a height on it"""
    h = W.head(m); a = math.radians(h); fx, fz = math.sin(a), -math.cos(a); x0, z0 = W.plan(m); g = (W.ele(m + 12) - W.ele(m - 12)) / 24
    for i in range(along):
        for j in range(deep): d, l = 10 * (i - (along - 1) / 2), lat + 10 * j; pin(S, 'mc_plaza', x0 + fx * d - fz * l, z0 + fz * d + fx * l, W.ele(m) + g * d + up, h - 90, lean=round(g, 4), foot=False)
    return lambda d: round(W.ele(m) + g * d + up, 2)


def bananas(S, a, b, side, seed, lats=(10.5, 13.6, 16.7, 19.8, 22.9, 26, 29.1, 32.2)):
    """rows of banana plants behind a wall, each on its own ground"""
    R = random.Random(seed); sd = 1 if side == 'right' else -1
    for i, l in enumerate(lats):
        m = a + (i % 2) * 1.7
        while m < b:
            if R.random() < .93 and ROAD.distance(Point(W.plan(m, sd * l))) > l - 1: put(S, f'mc_platano{int(R.random() < .4)}', m, side, l + R.uniform(-.3, .3), rot=R.randrange(360), scale=round(R.uniform(.85, 1.15), 2))
            m += 3.4 / max(.6, 1 - sd * l * bend(m, 14))
