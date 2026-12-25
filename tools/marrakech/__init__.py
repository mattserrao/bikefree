"""[marrakech treatment, 25 Dec 2026] Marrakech, part by part: each file has apply(S, api), called at the end of marrakech() in tools/morocco_scenes.py, in the metres the app reads.
road.py (one carriageway, kerbs, side streets) · city.py (walls, arcades, gates, the covered market: rows of houses) · gardens.py (roses, palms, olives, the blue garden, the pool) · life.py (what stands and who walks there) ·
square.py (the great square, the tower, the finish) · light.py (gold to night, lamps, floodlights, what is seen from where)
Models: tools/blender/town/town_marrakech.py → models/town/town-mk.json; kit.py → models/marrakech/street.json. The land: ground.py and atlas.py, each run once on the freshly built files. Side streets: python3 tools/city_lap.py marrakech → junctions.json"""
import importlib, os, random
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RODE = 6371008.8 / 6378137      # (the app counts a ride's metres on a sphere of 6,371,009 m and lays the world out on one of 6,378,137. All metres here are those ridden)
# the gates, and where one part of the lap gives way to the next
NKO, DOU, KHE, DEB, AYL, HMA, ROY, AGN = 868, 1604, 3344, 5024, 5744, 7690, (8010, 8250, 8462), 9498
SQ0, SQ1 = 10080, 250      # the great square: the lap's last metres and its first
TOWER = (31.62412, -7.99352)
PARTS = ('road', 'city', 'gardens', 'life', 'square', 'light')


def lap(_c=[]):
    """the ride in the app's metres (tools/city_lap.py), and spot(m, right): [lat, lon] beside it"""
    if not _c:
        from city_lap import city
        M = city('marrakech').Lap(); M.D = M.D * RODE; M.end = float(M.D[-1]); M.spot = lambda m, right=0: list(M.ll(*M.off(m, right)))[:2]; _c.append(M)
    return _c[0]


def dress(S):
    M = lap(); api = dict(END=round(M.end, 1), M=M, R=random.Random(1062))
    S['street'] = {'kit': 'models/marrakech/street.json', 'kits': [], 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'cars': [], 'fences': [], 'items': [], 'every': [], 'movers': []}; S['streetPeople'] = {'seed': 62, 'zones': []}; S['treeRows'] = []; S['roadsidePeople'] = []
    for p in PARTS:
        if os.path.exists(os.path.join(os.path.dirname(__file__), f'{p}.py')): importlib.import_module(f'marrakech.{p}').apply(S, api)
    return S
