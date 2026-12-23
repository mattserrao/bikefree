"""Mundi Mundi: the last rise, the rim, and the plain far below with enough small things on it to say how far. (owner: "a true edge at the lookout")"""
import math
from silverton import way


def apply(S, api):
    put, pinned = api['put'], api['pinned']; P = S['place']; FIN = api['FIN']; ex, ey = way.xy(way.END); fx, fy = way.heading(way.END)
    out = lambda ahead, right: way.geo(ex + fx * ahead + fy * right, ey + fy * ahead - fx * right); turn = math.degrees(math.atan2(fx, fy))
    P[:] = [p for p in P if not (p['asset'] in ('au_stall', 'au_bench', 'au_ute', 'au_kar', 'au_karb', 'au_van', 'au_flag') and p.get('atM', 0) > FIN - 60)]
    # the look-out's low wall along the rim, open in the middle; its name in rusted iron at one side of the view
    for k in range(-6, 7):
        if abs(k) < 2: continue
        P.append(pinned('sv_wallstone', *out(27 - .10 * k * k, k * 6.15), turn - k * 2.0, clearM=3))
    P.append(pinned('sv_lookout', *out(24.5, -8.2), turn + 188, clearM=4)); P += [pinned('au_flag', *out(12, 15), turn, clearM=1), pinned('au_bench', *out(18, 12), turn + 180, clearM=1), pinned('au_bench', *out(18, 18), turn + 186, clearM=1)]
    # the plain: creeks' trees in winding lines, a station, two pumps, all tiny from up here
    for a, r, rot, sc in ((520, -160, 20, 1), (760, 40, 12, 1.1), (840, 290, 30, 1), (1250, -340, 100, 1.2), (1500, -90, 74, 1.2), (1650, 170, 82, 1.3), (1900, 460, 70, 1.3), (2500, -700, 95, 1.6), (2700, -240, 86, 1.6), (2850, 240, 92, 1.7), (3100, 760, 80, 1.7), (620, -560, 40, 1), (900, 760, 20, 1.1)): P.append(pinned('sv_treeline', *out(a, r), turn + rot, scale=sc, clearM=4))
    P += [pinned('sv_outstation', *out(980, 120), turn + 150, scale=1.2, clearM=20), pinned('au_windpump', *out(930, 160), turn + 90, clearM=5), pinned('sv_outstation', *out(1850, -420), turn + 200, scale=1.4, clearM=20)]
    # a dry river that winds away over the plain into the sun
    S['dryCreeks'].append({'atM': way.END - 5, 'widthM': 46, 'reachM': 4200, 'roadM': 330, 'turn': -90, 'sides': [1], 'stepM': 16, 'liftM': .9, 'bends': [[150, 210, .4], [60, 83, 2]], 'color': '#e2bd92', 'edge': '#96573a'})
    P += [pinned('au_rocks', *out(a, r), turn + k * 70, scale=sc, clearM=4) for k, (a, r, sc) in enumerate(((28, -50, 1.2), (22, 60, 1.3), (30, 96, 1.5), (26, -92, 1.4)))]
    S['finishView'] = {**S['finishView'], 'bearingDeg': 274, 'side': 'right', 'pushM': 15, 'liftM': 13, 'pitchDeg': -9, 'clearM': 300}
    S['viewLanes'] = [{'fromM': 26000, 'toM': way.END, 'widthM': 70}]
    for b in S['boards']: b['front'] = True
