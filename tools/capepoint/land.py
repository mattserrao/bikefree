"""The open land: no trees over the coast's own few, no grey lace of cliffs drawn on, a calm wall by the sea, a middle line only outside the town."""
from . import plan as P, way as W


def apply(S, api):
    END = api['END']; S['keepClear'] = True; S['places']['lanes'] = False; S['coastRocks'] = False
    V = S['vegetation']; V.update(forestDensity=.05, vergeDensity=.8); V['zones'].update(bareAboveM=44); S['treelineM'] = 44; S['treeTileM'] = 640
    M = S['mountainRoad']; M['guardwalls'] = [{'fromM': 4200, 'toM': 10420, 'dropM': 2.5, 'minRunM': 40, 'openingM': .04, 'footFlush': True, 'footM': 3, 'gaps': [{'fromM': 5655, 'toM': 5805}]}, {'fromM': 22640, 'toM': END - 150, 'dropM': 2.5, 'minRunM': 40, 'openingM': .04, 'footFlush': True, 'footM': 3}]; M['culverts'] = {**M['culverts'], 'maxCount': 5}
    for z in S['road']['zones']: z['patches'] = min(z.get('patches', 0), .2); z.update({'centre': 0} if (z['fromM'], z['toM']) in ((8, 905), (3165, 3400), (3775, 3905)) else {})      # (no middle line in the old streets)
    S['paving'] = [{'fromM': 0, 'toM': 90, 'reachM': 7, 'color': '#bfb49c', 'pattern': 'slab'}, {'fromM': 24330, 'toM': END, 'reachM': 13, 'color': '#b7a88c', 'pattern': 'plain', 'mesh': False, 'town': False}]
    S['andenes'].update(zones=[[0, 900]], frontM=8); S['poles'].update(toM=9000, gaps=[[2440, 3200], [5600, 5850]])
    S['viewLanes'] = [{'fromM': 4000, 'toM': END, 'widthM': 60}]; S['placeReachM'] = {'kp_vuurtoring': 9000, 'kp_kruis': 4000, 'kp_wrak': 3000, 'kp_hek': 2500, 'kp_klip': 1800, 'cp_kranscut': 900, 'cp_kranstier': 1100, 'cp_kransround': 520, 'cp_kransbattery': 1200, 'cp_kransruin': 1200, 'cp_guns': 500, 'za_lamp': 300, 'za_benk': 200}
