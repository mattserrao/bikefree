"""One carriageway from kerb to kerb, its pavements by stretch. All metres are the ride's own (rd.py). [philadelphia, 30 Dec 2026]"""
from .rd import AMERICAN, BOATS, BREWERY, BROAD1, BROAD2, CHESTNUT, COLLEGE, COLLEGE2, DELAWARE, ELIN, ELOUT, FAIRMOUNT, FITZWATER, FRANKFORD, FRONT1, GIRARD, HALLIN, HALLOUT, KELLY, LOGANIN, LOGANOUT, LASTSTEP, MORRIS, OVAL, PK0, PK1, RAMP0, SEDGLEY, was
# (from, to, half width (or left, right), pavement left, pavement right)
Q0, Q1 = MORRIS + 341, MORRIS + 383      # the market's square
# the market, four scenes: the road closes in to 2.8 m; its pavements run on under the houses' fronts, which stand straight while the road swings (plan.py SWING, city.front)
MARKET_W = [(MORRIS + 10, MORRIS + 146, (2.0, 2.9), 5.6, 4.9), (MORRIS + 146, MORRIS + 164, (1.6, 2.7), 5.0, 4.0), (MORRIS + 164, Q0 - 6, (.45, 2.35), 6.6, 4.8), (Q0 - 6, Q1 + 6, (1.7, 2.7), 17.4, 7.6), (Q1 + 6, MORRIS + 512, (.5, 2.35), 6.6, 4.8), (MORRIS + 512, MORRIS + 590, (1.6, 2.6), 4.8, 4.0), (MORRIS + 590, FITZWATER, (2.4, 2.9), 4.0, 3.5)]
WIDTHS = [(0, MORRIS + 10, 5.0, 2.8, 2.8), *MARKET_W, (FITZWATER, FRONT1, 5.0, 3.0, 3.0), (FRONT1, FRANKFORD, 5.4, 3.2, 3.6), (FRANKFORD, ELIN + 20, 4.6, 3.2, 3.2), (ELIN + 20, ELOUT, 4.6, 3.2, 3.2), (ELOUT, PK0 - 4, 6.4, 3.0, 3.0), (PK0 - 4, PK1 + 4, 3.5, 3.0, 3.0), (PK1 + 4, GIRARD, 6.4, 3.0, 3.0), (GIRARD, BREWERY - 40, 6.6, 3.4, 3.4), (BREWERY - 40, FAIRMOUNT, 4.6, 2.4, 2.8), (FAIRMOUNT, BROAD2, 6.4, 3.2, 3.2), (BROAD2, HALLOUT, 6.0, 4.6, 4.6), (HALLOUT, LOGANOUT + 50, 5.6, 5.0, 5.0), (LOGANOUT + 50, OVAL - 110, 4.3, 6.4, 6.4), (OVAL - 110, RAMP0 - 30, 3.0, 7.7, 7.7), (RAMP0 - 30, None, 2.7, .6, .6)]
def _h(m, sd): h = next(h for a, b, h, *_ in WIDTHS if b is None or m < b); return h if not isinstance(h, tuple) else h[0] if sd < 0 else h[1]
def half(m, sd=1):
    """the road's half width; in the market eased over 16 m from one stretch to the next, as avenue.js lays it"""
    if not (MORRIS - 8 < m < FITZWATER + 12 or PK0 - 16 < m < PK1 + 16 or m > LOGANOUT): return _h(m, sd)
    e = min((q[0] for q in WIDTHS), key=lambda v: abs(v - m)); t = min(1, max(0, (m - e + 8) / 16)); return _h(e - 1, sd) * (1 - t) + _h(e + .01, sd) * t
def walk(m, sd): return next((l if sd < 0 else r) for a, b, h, l, r in WIDTHS if b is None or m < b)


def apply(S, api):
    E = api['END']; k = lambda v: 5 * round(v / 5)
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'openEnd': 1, 'snow': .82, 'snowTo': [was(5200), was(13400)], 'apartM': 3, 'paintTone': '#cdc7b7', 'asphalt': '#5f5d5e', 'walk': '#8f8a84', 'kerb': '#a8a49c', 'stone': '#8f8a84', 'junctions': [], 'crossings': [], 'streets': [], 'stretches': [{'fromM': k(a), 'toM': E if b is None else k(b), 'left': _h(a, -1), 'right': _h(a, 1), 'walkL': l, 'walkR': r, 'beyond': 'none'} for a, b, h, l, r in WIDTHS]}; S['avenue']['stretches'][-1]['toM'] = LASTSTEP + 1      # (past the last step the terrace is one floor)
