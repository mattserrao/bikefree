"""The Zig Zag: a low wall of flat schist under every leg, so that all seven read as one sight from below and from above; the cuttings and tors (rock_kit.py); no trees on the hill but at its foot."""
from . import plan as P, way


def apply(S, api):
    S['sculptedRock'] = {'file': 'models/crownrange/rock.bin.gz', 'nearM': 110, 'farM': 420, 'reachM': 3600, 'phone': {'_vrachosschist': .35}}
    gone = ('nz_briar', 'nz_tuft', 'nz_rockstack', 'nz_cutting', 'nz_cutstack', 'nz_beltstack'); S['place'] = [q for q in S['place'] if q['asset'] not in gone]
    a, b = P.STACK; wall = {'color': '#b3ada0', 'cope': '#cfc9ba', 'offM': 4.9, 'parapetM': .62, 'leanM': .16, 'maxM': 8, 'pierM': 0, 'minDropM': .7, 'verge': '#7a6f45', 'earth': True, 'turf': True, 'dry': True, 'stones': ['#b1aca1', '#c6c0b1', '#98948b', '#b5a68b'], 'coursesM': .3, 'nearM': 4.6, 'closeM': 14, 'edgeM': 3.4, 'gaps': [[m - h - 3, m + h + 3] for m, h, *_ in P.LOOKOUTS[:1]]}
    S['terraceWalls'] = [{'fromM': p + (15 if i else 0), 'toM': q + (30 if i < len(P.LEGS) - 1 else 0), 'side': 'left' if sd < 0 else 'right', **wall} for i, (p, q, sd) in enumerate(P.LEGS)]
    marks = [a, *P.TIPS[1:], b]; S['groundMesh'] = {**S['groundMesh'], 'fineCells': 48, 'easeM': [5.6, 13], 'abreast': True, 'terraces': [[p + 8, q - 8] for p, q in zip(marks, marks[1:]) if q - p > 24], 'wallFeet': True}
    S['hairpinWalls'] = {'minDropM': 1.2, 'parapetM': .3, 'color': '#8d8a84', 'courses': True, 'skip': [[a - 60, b + 60]]}
    S['mountainRoad']['guardwalls'] = [g for g in S['mountainRoad']['guardwalls'] if g['fromM'] > 9000]
    S['viewLanes'] = [{'fromM': 2500, 'toM': 3150, 'widthM': 26}, {'fromM': 4500, 'toM': 4880, 'widthM': 40}, {'fromM': 5330, 'toM': 8300, 'widthM': 120}, {'fromM': 11980, 'toM': api['END'], 'widthM': 130}]
