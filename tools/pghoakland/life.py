"""[pittsburgh showcase, second polish, 22 Dec 2026] The people, the traffic, the camera and the finish, the whole lap. apply(S, api) after the area files: S the scene so far, api as theirs (tools/pittsburgh_oakland_scenes.py)."""
import bisect, math, os, re
R_ = 6371000 * math.pi / 180
TREE = (58, 21.5)      # the great tree on PPG Place: metre, metres right of the road
TOWER = (40.44430, -79.95320, 163)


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
    tree = (*beside(ridden(api['ROOT']), *TREE), 30)
    S['glances'] = [g(7385, 7690, TOWER, 32, 7, 8, 85, 80), g(7850, 8040, TOWER, 30, 6, 5, 75), g(8222, 8420, TOWER, 42, 7, 9, 70), g(LAP - 22, 66, tree, 26, 5, 6, 34, 40)]
    S['finishView'].update(coastM=26, side='right', turnDeg=55, bearingDeg=352, pushM=-14, liftM=2.6, pitchDeg=10, arcM=7, arcUpM=2)      # (stopped past the line the bike turns to the plaza and the camera goes round behind it: rider, rink and tree, foot to star)
