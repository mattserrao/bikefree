"""One carriageway from kerb to kerb, its pavements by stretch. All metres are the ride's own (rd.py). [philadelphia, 30 Dec 2026]"""
from .rd import AMERICAN, BOATS, BREWERY, BROAD1, BROAD2, CHESTNUT, COLLEGE, COLLEGE2, DELAWARE, ELIN, ELOUT, FAIRMOUNT, FITZWATER, FRANKFORD, FRONT1, GIRARD, HALLIN, HALLOUT, KELLY, LOGANIN, LOGANOUT, MORRIS, OVAL, RAMP0, SEDGLEY
# (from, to, half width, pavement left, pavement right)
WIDTHS = [(0, MORRIS + 10, 5.0, 2.8, 2.8), (MORRIS + 10, FITZWATER, 2.4, 2.5, 2.5), (FITZWATER, FRONT1, 5.0, 3.0, 3.0), (FRONT1, FRANKFORD, 5.4, 3.2, 3.6), (FRANKFORD, ELIN + 20, 4.6, 3.2, 3.2), (ELIN + 20, ELOUT, 4.6, 3.2, 3.2), (ELOUT, GIRARD, 6.4, 3.0, 3.0), (GIRARD, BREWERY - 40, 6.6, 3.4, 3.4), (BREWERY - 40, FAIRMOUNT, 4.6, 2.4, 2.8), (FAIRMOUNT, BROAD2, 6.4, 3.2, 3.2), (BROAD2, HALLOUT, 6.0, 4.6, 4.6), (HALLOUT, RAMP0 - 30, 6.0, 5.0, 5.0), (RAMP0 - 30, None, 4.0, 1.2, 1.2)]
def half(m): return next(h for a, b, h, *_ in WIDTHS if b is None or m < b)
def walk(m, sd): return next((l if sd < 0 else r) for a, b, h, l, r in WIDTHS if b is None or m < b)


def apply(S, api):
    E = api['END']; k = lambda v: 5 * round(v / 5)
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'openEnd': 1, 'snow': .82, 'snowTo': [5200, 13400], 'apartM': 3, 'paintTone': '#cdc7b7', 'asphalt': '#5f5d5e', 'walk': '#8f8a84', 'kerb': '#a8a49c', 'stone': '#8f8a84', 'junctions': [], 'crossings': [], 'streets': [], 'stretches': [{'fromM': k(a), 'toM': E if b is None else k(b), 'left': h, 'right': h, 'walkL': l, 'walkR': r, 'beyond': 'none'} for a, b, h, l, r in WIDTHS]}
