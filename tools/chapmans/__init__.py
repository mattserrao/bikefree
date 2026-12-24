"""[chapmans treatment, 24 Dec 2026] Chapman's Peak, part by part: each file has apply(S, api), called at the end of chapmans() in tools/southafrica_scenes.py, in the metres the app rides."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RODE = 6371008.8 / 6378137      # (the app counts a ride's metres on a sphere of 6,371,009 m and lays the world out on one of 6,378,137)


def lap(_c=[]):
    """the ride in the app's metres (tools/city_lap.py), and spot(m, right): [lat, lon] beside it"""
    if not _c:
        from city_lap import city
        M = city('chapmans').Lap(); M.D = M.D * RODE; M.end = float(M.D[-1]); M.spot = lambda m, right=0: M.ll(*M.off(m, right)); _c.append(M)
    return _c[0]


CITY = 21650      # from here on the map's houses are the city's (cityBlocks.fromM); before it the Cape's country houses
PARTS = ('road', 'cliff', 'coast', 'town', 'life', 'light')


def dress(S):
    import importlib, random
    M = lap(); api = dict(M=M, END=round(M.end, 1), ROOT=ROOT, R=random.Random(1922)); S['kits'] = [*S['kits'], 'models/chapmans/coast.json']
    S['street'] = {'kit': 'models/chapmans/street.json', 'signals': False, 'roofs': {'nearM': 70, 'maxH': 40}, 'zones': [], 'lamps': [], 'cars': [], 'fences': [], 'items': [], 'every': [], 'movers': []}
    for p in PARTS: importlib.import_module(f'chapmans.{p}').apply(S, api)
    return S


def drop(S, test):
    """take placed models out: test(asset, metre, side) → true for those that go"""
    S['place'] = [q for q in S['place'] if q.get('atM') is None or not test(q['asset'], q['atM'], q.get('side'))]
