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


def ahead(L, box):
    """[(metres past the road's end, metres right)] → [[lat, lon]]"""
    (a, b), (c, d) = L[-8][:2], L[-1][:2]; k = 111320 * math.cos(math.radians(c)); x, y = (d - b) * k, (c - a) * 110950; l = math.hypot(x, y); x, y = x / l, y / l
    return [[round(c + (y * f - x * s) / 110950, 6), round(d + (x * f + y * s) / k, 6)] for f, s in box]


def apply(S, api):
    N = api['N']; Z = S['vegetation']['zones']; PA = S['treeRows'][0]['species']
    S['treeTileM'] = 960; S['buildingKit']['chunkM'] = 800
    # the pavement from the very start (it began 40 m on with a torn end and a kink in the white line; no houses are added), and none beyond the last house
    z = S['oldTown']['stretches'][0]; S['oldTown']['stretches'].append({**z, 'fromM': 0, 'toM': z['fromM'], 'gaps': [[0, z['fromM'] + 1, 'left'], [0, z['fromM'] + 1, 'right']]});      # (a piece of its own, after the street: the street's houses and colours depend on where it starts)
    S['andenes']['zones'] = [q for q in S['andenes']['zones'] if q[0] > 9000]
    R = S['road']['zones']; R[0] = {**R[1], 'fromM': R[0]['fromM'], 'toM': R[0]['toM']}      # (one road from the line: it changed width and colour at the first houses)
    # a gravel lay-by at the footpath, where the jeeps stand
    S['paving'] += [{'fromM': 8284, 'toM': 8344, 'reachM': 8.6, 'color': '#8f7d63', 'pattern': 'plain', 'cellM': 1}]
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
    # colour among the greens where the pastures run on: yellow guayacanes at km 4.35 and 5.8
    S['treeRows'] += [{**N.row(4310, 4400, 15, 'left', ('guayacan0',), 15), 'latToM': 40}, {**N.row(5760, 5850, 14, 'right', ('guayacan0',), 20), 'latToM': 36}]
    # palms up the hollow behind the line (ground.py opened it): the last picture of the ride is what one came for
    F = lambda *box: {'ring': ahead(api['L'], box), 'species': PA, 'edgeM': 0}
    S['treeRows'] += [{**F((55, -34), (215, -62), (215, -30), (55, -17)), 'spacingM': 19}, {**F((55, 17), (215, 30), (215, 62), (55, 34)), 'spacingM': 19}, {**F((235, -150), (470, -190), (470, 190), (235, 150)), 'spacingM': 27}]
    clear = rings(api['L'], [(m, sd, l) for m, sd, l in api['spots']])
    for q in S['treeRows']:
        if q not in was and 'ring' not in q: q['clear'] = clear
