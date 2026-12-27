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


PALE = {'color': '#bdb29c', 'cope': '#ded5c3', 'offM': 4.95, 'parapetM': .74, 'leanM': .4, 'verge': '#8a7f6a', 'earth': True, 'maxM': 13, 'pierM': 0, 'minDropM': 1.0, 'coursesM': 1.1}
def apply(S, api):
    END = api['END']; spans = [(a, b) for a, _, b in P.STACK]
    S['terraceWalls'] = [{'fromM': a, 'toM': b, 'side': s, **PALE, 'gaps': hill(s, a, b)} for a, b in spans for s in ('left', 'right')]
    S['groundMesh'] = {'fineCells': 48, 'fineRoad': True, 'wallFeet': True, 'abreast': True, 'easeM': [7, 26], 'terraces': [[a, b] for q in spans for a, b in legs(*q)]}
    S['mountainRoad'] = {**S['mountainRoad'], 'guardwalls': [{'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': 2.6, 'tidy': True, 'minRunM': 24} for a, b in ((2330, 4020), (4700, 5400), (20890, 21530), (25410, END - 90))], 'chevrons': {'fromM': 5300, 'chevronDeg': 62}, 'waterfalls': []}
    S['hairpinWalls'] = {'skip': [[a, b] for a, b in spans]}; S['switchbacks'] = False
