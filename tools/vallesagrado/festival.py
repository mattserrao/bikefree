"""The set piece: the town's festival on the great steps and in the square before them (invented; no real one is copied), everyone in red and gold, woven cloth hung over the walls."""
from . import land


def apply(S, api):
    S['terraceDance'] = {'file': 'models/vallesagrado/dancers.json', 'beat': 1.9, 'sizeK': 1.25, 'nearM': 320, 'reachM': 1300}
    S['flagToss'] = [{'lat': la, 'lon': lo, 'yM': land.BASE, 'turnDeg': 10, 'count': 9, 'rowM': 4.2, 'upM': 15, 'paints': p, 'sizeM': 2.1} for (la, lo), p in ((land.latlon(50, -31), ['#c4202b', '#f3c23c']), (land.latlon(50, 31), ['#f0b020', '#8a1733']))]
    S['viewLanes'] = S.get('viewLanes', []) + [{'lat': la, 'lon': lo, 'widthM': r} for (la, lo), r in ((land.latlon(u, v), r) for u, v, r in ((40, 0, 62), (85, -45, 48), (85, 40, 48), (120, -80, 40), (120, 78, 40), (165, 0, 95), (30, -50, 45), (30, 45, 40)))]
    S['finishView'] = {**S['finishView'], 'coastM': 24, 'brakeMps2': 4.2, 'bearingDeg': 281, 'turnDeg': 20, 'side': 'right', 'lane': 0, 'pushM': -34, 'liftM': 12.5, 'pitchDeg': 3, 'arcM': 8, 'arcUpM': 3, 'swingS': 7, 'holdS': 6}
