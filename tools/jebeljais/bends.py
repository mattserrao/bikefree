"""The stack of bends: a pale coped wall under every leg, steel rail nowhere on them, so that from the wadi and from the decks the whole climb reads as one line laid down the mountain."""
from . import plan as P, way as W


def legs(a, b):
    marks = [a - 7, *[m for m in W.TIPS if a < m < b], b + 7]; return [(p + 7, q - 7) for p, q in zip(marks, marks[1:]) if q - p > 24]
def hill(side, a, b):
    out = []
    for m in range(a, b, 5):
        if W.uphill(m) == side and min(abs(m - q) for q in W.TIPS) > 30:
            if out and m - out[-1][1] <= 5: out[-1][1] = m
            else: out.append([m, m])
    return [[p - 4, q + 4] for p, q in out if q - p > 15]


PALE = {'color': '#bdb29c', 'cope': '#ded5c3', 'offM': 4.95, 'parapetM': .74, 'leanM': .4, 'verge': '#8a7f6a', 'earth': True, 'maxM': 13, 'pierM': 12, 'minDropM': 1.0, 'coursesM': 1.1}
# each part of the climb its own stone and height; where the parapet is only a kerb, steel rail or nothing stands between the saddle and the view
GREY, SAND, KERB, STEEL, DARK = {'color': '#aca699', 'cope': '#d2cdc0'}, {'color': '#a8926f', 'cope': '#d9c59e', 'parapetM': .52}, {'parapetM': .34, 'color': '#a99e87', 'cope': '#ddd4c2'}, {'parapetM': .10, 'color': '#a99e87', 'cope': '#cfc6b3'}, {'color': '#8d8880', 'cope': '#c9c3b7'}
LOOKS = [(0, 6900, GREY), (6900, 8965, {**GREY, 'parapetM': .5}), (8965, 10770, SAND), (10770, 13575, {**SAND, 'parapetM': .36}), (13575, 15015, KERB), (15015, 17480, {**GREY, 'parapetM': .74}), (17480, 19300, STEEL), (19300, 21000, {**SAND, 'parapetM': .74}), (21000, 23415, DARK), (23415, 24500, STEEL), (24500, 26000, KERB)]
def apply(S, api):
    END = api['END']; spans = [(a, b) for a, _, b in P.STACK]
    S['terraceWalls'] = [{'fromM': max(a, p), 'toM': min(b, q), 'side': s, **PALE, **o, 'gaps': hill(s, max(a, p), min(b, q))} for a, b in spans for p, q, o in LOOKS if max(a, p) < min(b, q) - 40 for s in ('left', 'right')]
    S['groundMesh'] = {'fineCells': 48, 'fineRoad': True, 'wallFeet': True, 'abreast': True, 'easeM': [7, 26], 'terraces': [[a, b] for q in spans for a, b in legs(*q)]}
    S['mountainRoad'] = {**S['mountainRoad'], 'guardwalls': [{'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': 2.6, 'tidy': True, 'minRunM': 24} for a, b in ((2330, 4020), (4700, 5400), (17480, 19270), (20890, 21530), (23415, 24500), (25410, END - 90))], 'chevrons': {'fromM': 5300, 'chevronDeg': 62}, 'waterfalls': []}
    # the land beside the wall's foot, exactly: ten-metre cells of ground cannot follow a wall and stood before it as a row of teeth (as tools/sacalobra/snake.py)
    pits = []
    for a, b in spans:
        for m in range(a + 6, b - 20, 20):
            c = m + 10; low = W.fall(c); sd = 1 if low == 'right' else -1
            if min(abs(c - t) for t in W.TIPS if t != 6900) < 34 or any(p - 18 < c < q + 18 and s == low for p, q, s, *_ in P.BENCHES): continue
            d = -min(W.beside(c + k, r * sd) for r in (9, 12) for k in (-6, 0, 6))
            if d > 2.5: pits.append({'fromM': m - 6, 'toM': m + 26, 'side': low, 'startM': 4.8, 'outM': 10, 'pitM': round(min(d + 1.4, 11.5), 1)})
    S['sunkLanes'] = pits
    S['hairpinWalls'] = {'skip': [[a, b] for a, b in spans]}; S['switchbacks'] = False
