"""Port Campbell's end: the finish looks over the foreshore lawn to the jetty, the bay and the open sea between its two heads."""
import math


def apply(S, api):
    W, pinned = api['way'], api['pinned']; END = api['END']; P = S['place']
    def spot(bearing, r, side=0): a = math.radians(bearing); la, lo = W.at(END); return round(la + (math.cos(a) * r - math.sin(a) * side) / 111319.49, 6), round(lo + (math.sin(a) * r + math.cos(a) * side) / W.kx, 6)
    S['place'] = P = [p for p in P if p['asset'] not in ('au_surfclub', 'au_yacht')]
    P += [pinned('au_bench', *spot(b, r), 70, clearM=24) for b, r in ((236, 60), (252, 60), (268, 60), (238, 100), (252, 105), (266, 100), (240, 150), (251, 150), (263, 150), (243, 195), (255, 195), (266, 190))]
    P += [pinned('au_surfclub', *spot(231, 172), 60, clearM=12), pinned('ap_jetty', *spot(254, 285), 74, yAbs=0, scale=1.5), pinned('ap_anchor', *spot(246, 44), 60, clearM=3)]
    P += [pinned('ap_boat', *spot(b, r), h, yAbs=0, scale=1.35) for b, r, h in ((249.5, 305, 200), (247, 370, 30), (251, 420, 120), (247, 500, 80))]
    P += [pinned('au_kar', *spot(270, 128), 80, clearM=2), pinned('au_ute', *spot(272, 134), 80, clearM=2), pinned('au_flag', *spot(258, 208), 60)]
    S['treeRows'] = S['treeRows'] + [{'ring': [list(spot(b, r)), list(spot(b, r + 9)), list(spot(b + 9 * 57 / r, r + 9)), list(spot(b + 9 * 57 / r, r))], 'species': ['norfolk0', 'norfolk1'], 'spacingM': 8, 'edgeM': .5, 'scale': .85} for b, r in ((228, 90), (229, 130), (274, 95), (274, 150), (270, 200), (232, 215))]
    S['finishView'] = {**S['finishView'], 'bearingDeg': 249, 'side': 'left', 'clearM': 230, 'liftM': 9, 'pushM': 22, 'pitchDeg': 3}
