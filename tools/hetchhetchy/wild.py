"""The shore no road ever reached: granite, trees, water. Boulders and slabs stand where the bank has room for them (land.json), each chapter with its own."""
import json, math, os
LAND = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'land.json'))); RS = (6.5, 9, 13, 20, 28, 40, 55, 70, 90, 130)


def rel(m, side, r):
    row = LAND['rel'][side][int(round(m / 10)) % len(LAND['rel'][side])]
    for (a, x), (b, y) in zip(zip(RS, row), zip(RS[1:], row[1:])):
        if r <= b: return x + (y - x) * max(0, r - a) / (b - a)
    return row[-1]


def apply(S, api):
    W, put, R = api['W'], api['put'], api['R']; P = S['place']; bridge = lambda m, pad=14: any(b['fromM'] - pad < m < b['toM'] + pad for b in S['bridges']) or 270 < m < 385
    level = lambda m, sd, r, w=5: max(abs(rel(m + d, sd, r + e) - rel(m, sd, r)) for d, e in ((-w, 0), (w, 0), (0, w), (0, -min(w, r - 6.5)))) / w
    def rock(kind, m, sd, r, **o): P.append(put(f'hh_rock{kind}', round(m, 1), sd, round(r, 1), rot=R.randrange(360), y=o.pop('y', -.3), scale=round(o.pop('scale', 1) * R.uniform(.9, 1.12), 2), keep=True, clearM=o.pop('clearM', 3), **o))
    def strew(a, b, gap, kinds, sides, near, far, steep=.62):
        m = a + R.uniform(0, gap)
        while m < b:
            sd = sides[R.randrange(len(sides))]; k = kinds[R.randrange(len(kinds))]; r = R.uniform(near, far) + (7 if 'house' in k else 3 if 'slab' in k else 0)
            if not bridge(m) and level(m, sd, r) < steep and rel(m, sd, r) + W.ele(m) > 1155: rock(k, m, sd, r)
            m += gap * R.uniform(.55, 1.5)
    L, B = ('left',), ('left', 'left', 'right')
    strew(400, 2500, 62, ('slaba', 'slabb', 'b', 'slaba', 'd', 'a'), B, 9, 17); strew(2550, 3900, 26, ('a', 'b', 'c', 'd', 'e', 'c'), B, 9, 26)
    strew(3950, 6050, 46, ('c', 'housea', 'e', 'b', 'houseb', 'a'), B, 10, 24); strew(3950, 6050, 80, ('housec', 'housea', 'houseb'), L, 14, 28)
    strew(6100, 9500, 130, ('b', 'd', 'a'), B, 10, 24); strew(9600, 13400, 85, ('a', 'd', 'e', 'b'), B, 9, 22); strew(13500, 17200, 60, ('d', 'a', 'b', 'c'), B, 9, 24); strew(17300, 23400, 110, ('b', 'a', 'c'), B, 10, 22); strew(23500, 28600, 52, ('slaba', 'c', 'slabb', 'housea', 'b', 'e'), B, 10, 20)
    # what the fire left
    for m in range(9650, 13350, 34):
        sd = 'left' if R.random() < .6 else 'right'; r = R.uniform(8, 20)
        if not bridge(m) and level(m, sd, r) < .8: P.append(put(R.choice(('hh_charreda', 'hh_charredb', 'hh_charreda', 'hh_fallen')), m, sd, round(r + 1.5, 1), rot=R.randrange(360), y=-.1, scale=round(R.uniform(.9, 1.35), 2), keep=True, clearM=1.5))
    S['burns'] = []
    for a in range(9700, 13500, 700): la, lo = W.at(a + 350, -90); S['burns'].append({'name': 'The old burn', 'lat': la, 'lon': lo, 'lengthM': 900, 'widthM': 560, 'angle': round(W.head(a + 350)) - 90})
    # bleached trunks along the water at the head of the lake
    for m in range(13600, 17200, 90):
        r = R.uniform(14, 34)
        if not bridge(m) and rel(m, 'right', r) + W.ele(m) > 1154 and level(m, 'right', r) < .5: P.append(put(R.choice(('hh_silverloga', 'hh_silverlogb')), m, 'right', round(r, 1), rot=R.randrange(360), y=0, scale=round(R.uniform(.9, 1.3), 2), keep=True, clearM=1.5))
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((0, 250, 60), (1500, 2700, 26), (2700, 3950, 60), (4600, 5200, 30), (24000, 28970, 34))]
    S['placeReachM'] = {k: v for k, v in (('hh_rockhousea', 2600), ('hh_rockhouseb', 2600), ('hh_rockhousec', 2600), ('hh_rockc', 1300), ('hh_charreda', 700), ('hh_charredb', 500), ('hh_fallen', 600), ('hh_silverloga', 600), ('hh_silverlogb', 500), ('hh_rockd', 500), ('hh_rocka', 900), ('hh_rockb', 900), ('hh_rocke', 900), ('hh_rockslaba', 900), ('hh_rockslabb', 900))}
