"""[pittsburgh showcase, second polish, 22 Dec 2026] The people, the traffic, the camera and the finish, the whole lap. apply(S, api) after the area files: S the scene so far, api as theirs (tools/pittsburgh_oakland_scenes.py)."""
import math
R_ = 6371000 * math.pi / 180
TREE = (58, 21.5)      # the great tree on PPG Place: metre, metres right of the road
TOWER = (40.44430, -79.95320, 163)


def beside(road, s, d):
    """The place d metres right of metre s, as [lat, lon]."""
    (la, lo), (la2, lo2) = road(s - 2), road(s + 2); k = math.cos(math.radians(la)); n, e = la2 - la, (lo2 - lo) * k; h = math.hypot(n, e); return la - e / h * d / R_, lo + n / h * d / R_ / k


def apply(S, api):
    LAP = api['END']; LINE = S['raceDay']['finishM']
    # the lap's one line: the gantry a race starts and ends under
    S['raceDay']['labels']['finish'] = 'START · FINISH'; S['raceDay'].pop('startM', None)
    # ---- the camera's glances: the Cathedral of Learning up Bigelow foot to crown, its shaft from Fifth, the whole of it again down Bellefield; the great tree from the last corner to the line
    g = lambda a, b, at, deg, back, e, out=None: {'fromM': a, 'toM': b, 'lat': round(at[0], 6), 'lon': round(at[1], 6), 'topM': at[2], 'maxDeg': deg, 'backM': back, 'easeM': e, 'outM': out or e}
    tree = (*beside(api['pos'], *TREE), 30)
    S['glances'] = [g(7385, 7690, TOWER, 32, 7, 85, 80), g(7850, 8040, TOWER, 30, 6, 75), g(8222, 8420, TOWER, 42, 7, 70), g(LAP - 22, 66, tree, 26, 5, 34, 40)]
    S['finishView'].update(coastM=26, bearingDeg=200)
