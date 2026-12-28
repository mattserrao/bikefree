"""One carriageway from kerb to kerb, its pavements by stretch. [chicago, 28 Dec 2026]"""
from .plan import CONGRESS, END, FBRIDGE, FOOT, KINZIE, MICH, OFF, OVER, RAMP, STATE1, WACKER1, WACKER2, WBRIDGE, WELLS
# (from, to, half width, pavement left, pavement right) in plan metres
WIDTHS = [(0, OFF - 30, 8.0, 3.0, 3.0), (OFF - 30, WELLS, 5.0, 3.5, 3.5), (WELLS, RAMP - 70, 4.6, 3.6, 3.6), (RAMP - 70, STATE1 + 20, 4.6, 1.0, 1.4), (STATE1 + 20, WACKER2 + 40, 5.0, 3.5, 4.0), (WACKER2 + 40, MICH - 14, 4.6, 3.4, 3.4), (MICH - 14, CONGRESS - 10, 7.6, 4.4, 4.4), (CONGRESS - 10, None, 5.6, 4.0, 4.0)]
def half(m): return next(h for a, b, h, *_ in WIDTHS if b is None or m < b)
def walk(m, sd): return next((l if sd < 0 else r) for a, b, h, l, r in WIDTHS if b is None or m < b)
def apply(S, api):
    from .city import side_streets
    from . import rd
    E, m_ = api['END'], api['m']; k = lambda v: 5 * round(m_(v) / 5)
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'openEnd': 1, 'apartM': 3, 'paintTone': '#e8e2d0', 'asphalt': '#6b6a6c', 'walk': '#a9a69e', 'kerb': '#c9c6bc', 'stone': '#a9a69e', 'junctions': [], 'crossings': [], 'streets': side_streets(), 'stretches': [{'fromM': k(a), 'toM': E if b is None else k(b), 'left': h, 'right': h, 'walkL': l, 'walkR': r, 'beyond': 'none'} for a, b, h, l, r in WIDTHS]}
