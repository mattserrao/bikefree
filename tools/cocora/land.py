"""The valley opens: bamboo down to the river, then pasture with a few broad trees where a wall of round ones stood (km 2.4-7), and the wax palms sooner.
The mist and the trees' shapes are the "cocora" line in js/engine/routes.js."""
import math

OPEN = ((2420, 2660, 26), (2760, 3040, 30), (3130, 3440, 32), (3520, 4040, 34), (4170, 4560, 34), (4660, 5380, 34), (5460, 5980, 30), (6070, 6700, 28), (6780, 7000, 26))      # (from, to, how far the wood stands back; between them a clump is left)


def rings(L, spots, r=11):
    """Squares of ground kept free of palms, round each (metre, side, distance from the road): [[lat, lon], …]"""
    out = []
    for m, sd, lat in spots:
        i = min(len(L) - 2, max(1, round(m / 10))); (a, b), (c, d) = L[i - 1][:2], L[i + 1][:2]; k = 111320 * math.cos(math.radians(a)); x, y = (d - b) * k, (c - a) * 110950; l = math.hypot(x, y) or 1; x, y = x / l, y / l; sg = 1 if sd == 'right' else -1
        cx, cy = L[i][1] * k + y * sg * lat, L[i][0] * 110950 - x * sg * lat; out.append([[round((cy + v) / 110950, 6), round((cx + u) / k, 6)] for u, v in ((-r, -r), (r, -r), (r, r), (-r, r))])
    return out


def apply(S, api):
    N = api['N']; Z = S['vegetation']['zones']; PA = S['treeRows'][0]['species']
    S['treeTileM'] = 960
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in OPEN] + S['viewLanes']
    # what the wood is made of close to the road: bamboo on the way down, palms and pale yarumos in the pastures
    Z['stands'] = [{'fromM': 680, 'toM': 2330, 'reachM': 45, 'share': .55, 'mix': {'guadua': .8, 'platano': .2}}, {'fromM': 2330, 'toM': 7500, 'reachM': 60, 'share': .6, 'mix': {'palmacera': .5, 'yarumo': .32, 'guadua': .18}}]
    Z['crowns'] = {**Z['crowns'], 'yarumo': [4.6, 4]}      # (its trunk well back from the road: one stood at its edge at km 1.5)
    Z['broadleaf'] = {'guamo': .34, 'encenillo': .32, 'yarumo': .34}
    # the first palms, each a sight of its own; more and more of them; from km 7.6 the rows are as they were
    row = lambda a, b, e, lat, t: {**N.row(a, b, lat, 'both', PA, e), 'latToM': t}
    was = S['treeRows'][2:]; S['treeRows'] = [row(3600, 5400, 26, 14, 170), row(5400, 7600, 12.5, 13, 200)] + was + [row(2480, 3600, 52, 15, 120)]      # (a row's place in the list decides where its trees fall: those two stay third and fourth)
    # where Salento's last house ends, a garden in place of a bare bank; by La Playa bamboo and bananas in front of the plain white houses
    S['treeRows'] += [{**N.row(622, 672, 11, 'left', ('platano0', 'platano1'), 5), 'latToM': 24}, {**N.row(640, 690, 15, 'left', ('guayacan0',), 26), 'latToM': 22}, {**N.row(2290, 2400, 30, 'right', ('platano0', 'guadua0', 'platano1'), 7), 'latToM': 46},
                       {**N.row(3925, 4030, 17, 'right', ('guadua0', 'yarumo0', 'guadua1', 'platano0'), 5), 'latToM': 44}]      # (the last: on a steep bare bank that glared in the low sun)
    clear = rings(api['L'], [(m, sd, l) for m, sd, l in api['spots']])
    for q in S['treeRows']:
        if q not in was: q['clear'] = clear
