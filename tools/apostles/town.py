"""Port Campbell's end: the finish looks over the foreshore lawn to the jetty, the bay and the open sea between its two heads."""
import math


def apply(S, api):
    W, pinned = api['way'], api['pinned']; END = api['END']; P = S['place']
    def spot(bearing, r, side=0): a = math.radians(bearing); la, lo = W.at(END); return round(la + (math.cos(a) * r - math.sin(a) * side) / 111319.49, 6), round(lo + (math.sin(a) * r + math.cos(a) * side) / W.kx, 6)
    S['place'] = P = [p for p in P if p['asset'] not in ('au_surfclub', 'au_yacht')]
    P += [pinned('au_bench', *spot(b, r), 70, clearM=24) for b, r in ((236, 46), (252, 44), (268, 48), (240, 70), (254, 70), (268, 74))]
    P += [pinned('au_surfclub', *spot(216, 104), 50, clearM=12), pinned('ap_jetty', *spot(262, 111), 82, yAbs=.3, scale=1.1), pinned('ap_anchor', *spot(246, 44), 60, clearM=3)]
    P += [pinned('au_kar', *spot(284, 60), 80, clearM=2), pinned('au_ute', *spot(287, 66), 80, clearM=2), pinned('au_flag', *spot(243, 84), 60)]
    # gardens: grass between the houses, not bare earth, low hedges along the plots
    S['pavedTown'] = [{'lat': W.at(17200, 60)[0], 'lon': W.at(17200, 60)[1], 'r': 3}]
    S['treeRows'] = S['treeRows'] + [api['row'](a, b, l, sd, ('snowgum0', 'snowgum1'), 2.6, scale=.30) for a, b, l, sd in ((17290, 17345, 14, 'right'), (17360, 17400, 15, 'right'), (17470, 17530, 15, 'left'), (17548, 17590, 15, 'left'), (17480, 17540, 15, 'right'), (17590, 17640, 15, 'right'), (17640, 17690, 16, 'left'))]
    # the map's houses that stood where the bay and its beach now lie (tools/drop_houses.py takes them out)
    S['places']['none'] = [[*spot(b, r), q] for b, r, q in ((250, 75, 50), (232, 110, 50), (212, 130, 45), (215, 200, 60), (228, 230, 60), (226, 300, 60), (250, 150, 50), (268, 110, 40), (275, 160, 45), (281, 209, 30), (203, 195, 40), (200, 141, 30), (206, 87, 22), (221, 67, 25))] + [[*W.at(m, -r), q] for m, r, q in ((17505, 182, 42), (17566, 187, 34), (17598, 194, 30))]
    S['treeRows'] = S['treeRows'] + [{'ring': [list(spot(b, r)), list(spot(b, r + 9)), list(spot(b + 9 * 57 / r, r + 9)), list(spot(b + 9 * 57 / r, r))], 'species': ['norfolk0', 'norfolk1'], 'spacingM': 8, 'edgeM': .5, 'scale': .85} for b, r in ((222, 78), (281, 92), (286, 130))]
    S['finishView'] = {**S['finishView'], 'bearingDeg': 249, 'side': 'left', 'clearM': 230, 'liftM': 9, 'pushM': 22, 'pitchDeg': 3}
