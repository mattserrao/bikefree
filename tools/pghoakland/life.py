"""[pittsburgh showcase, second polish, 22 Dec 2026] The people, the traffic, the camera and the finish, the whole lap. apply(S, api) after the area files: S the scene so far, api as theirs (tools/pittsburgh_oakland_scenes.py)."""
import bisect, math, os, re
R_ = 6371000 * math.pi / 180
TREE = (58, 21.5)      # the great tree on PPG Place: metre, metres right of the road
TOWER = (40.44430, -79.95320, 163)
COATS = ['#b5303a', '#b5303a', '#2f7d50', '#3f64a8', '#ece4d4', '#dba63a', '#8a5a9c', '#cc6a3c', '#78a6bd', '#d99aa4', '#98a3ad', '#b08a5c', '#4a5568', '#5b7f6a']


def ridden(root):
    """metre → (lat, lon) on the lap as it is ridden."""
    P = [tuple(map(float, m)) for m in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"', open(os.path.join(root, 'routes/parks/pghoakland.gpx')).read())]; k = math.cos(math.radians(P[0][0])) * R_; L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + math.hypot((b[0] - a[0]) * R_, (b[1] - a[1]) * k))
    def at(s): s %= L[-1]; i = max(1, min(len(P) - 1, bisect.bisect(L, s))); t = (s - L[i - 1]) / ((L[i] - L[i - 1]) or 1); return tuple(P[i - 1][j] + (P[i][j] - P[i - 1][j]) * t for j in (0, 1))
    return at


def beside(road, s, d):
    """The place d metres right of metre s, as (lat, lon)."""
    (la, lo), (la2, lo2) = road(s - 2), road(s + 2); k = math.cos(math.radians(la)); n, e = la2 - la, (lo2 - lo) * k; h = math.hypot(n, e); return la - e / h * d / R_, lo + n / h * d / R_ / k


def apply(S, api):
    LAP = api['END']; LINE = S['raceDay']['finishM']
    # the lap's one line: the gantry a race starts and ends under
    S['raceDay']['labels']['finish'] = 'START · FINISH'; S['raceDay'].pop('startM', None)
    # ---- the camera's glances: the Cathedral of Learning up Bigelow foot to crown, its shaft from Fifth, the whole of it again down Bellefield; the great tree from the last corner to the line
    g = lambda a, b, at, deg, back, wide, e, out=None: {'fromM': a, 'toM': b, 'lat': round(at[0], 6), 'lon': round(at[1], 6), 'topM': at[2], 'maxDeg': deg, 'backM': back, 'wideDeg': wide, 'easeM': e, 'outM': out or e}
    tree = (*beside(ridden(api['ROOT']), *TREE), 36)
    S['glances'] = [g(7385, 7690, TOWER, 22, 7, 8, 85, 80), g(7850, 8040, TOWER, 30, 6, 5, 75), g(8222, 8420, TOWER, 37, 7, 9, 70), g(LAP - 22, 66, tree, 26, 5, 6, 34, 40)]
    S['finishView'].update(coastM=26, side='right', turnDeg=55, bearingDeg=352, pushM=-18, liftM=3.2, pitchDeg=7, arcM=7, arcUpM=2)      # (stopped past the line the bike turns to the plaza and the camera goes round behind it: rider, rink and tree, foot to star)
    # ---- near and far models dissolve into each other; better far trees and carts (tools/pghoakland/life_kit.py)
    S['street']['fade'] = True; S['street'].setdefault('kits', []).append('models/pittsburgh/life.json')
    # ---- the people: winter coats with some colour in them; each walks where his way is clear and turns about, dogs and prams among them (js/world/toolbox/life/street-people.js "smooth"); skaters round the great tree
    PL = S['streetPeople']; PL.update(smooth=True, skate=[10.4, 14.0]); PL['look'] = {**PL['look'], 'caps': .2, 'beanies': .45, 'packs': .2, 'jackets': .9, 'hoodies': .1, 'skirts': .1, 'shirts': COATS, 'pants': ['#3a4458', '#4a5872', '#5c5048', '#31363f', '#6d6a62', '#3f4a44'], 'skirtCols': ['#5a2f3a', '#3f4a5e', '#5c5048']}
    for q in PL['zones']:
        if q.get('walk') and q['walk'][0] < 1.7 and not (q['fromM'] > 19000): q['walk'] = [min(1.7, q['walk'][1] - .4), q['walk'][1]]
    for q in S['street']['items']:
        if q['asset'] == 'rink' and q['atM'] < 100: q.update(asset='rink2', up=.06)
    # ---- the snow in the air: bright, small, warm under the lamps
    S['petals'].update(snow='lit', count=5200, colors=['#ffffff', '#f3f6ff', '#fbfcff'])
