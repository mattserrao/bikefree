"""One carriageway from kerb to kerb, its pavements by stretch. [chicago, 28 Dec 2026]"""
from .plan import CONGRESS, DRIVE, END, LAKE, LTRACKS, VANBUREN, WABASH, FBRIDGE, FOOT, KINZIE, MICH, OFF, OVER, RAMP, STATE1, WACKER1, WACKER2, WBRIDGE, WELLS
# (from, to, half width, pavement left, pavement right) in plan metres
WIDTHS = [(0, OFF - 30, 5.8, 5.2, 5.2), (OFF - 30, WELLS, 5.0, 3.5, 3.5), (WELLS, RAMP - 70, 4.6, 3.6, 3.6), (RAMP - 70, STATE1 + 20, 4.6, 1.0, 1.4), (STATE1 + 20, WACKER2 + 40, 5.0, 3.5, 4.0), (WACKER2 + 40, MICH - 14, 4.6, 3.4, 3.4), (MICH - 14, CONGRESS - 10, 6.0, 6.0, 6.0), (CONGRESS - 10, None, 5.6, 4.0, 4.0)]
def half(m): return next(h for a, b, h, *_ in WIDTHS if b is None or m < b)
def walk(m, sd): return next((l if sd < 0 else r) for a, b, h, l, r in WIDTHS if b is None or m < b)
# The chapters and the one colour of each: the bands along the road, flags, cloths, neon and pennants all take it. (from, to, name, colour, a lighter one)
CHAPTERS = [(0, 1000, 'point', '#1f5fa8', '#bfe0f4'), (1000, OFF - 26, 'lake', '#0f8a8f', '#f2e6c4'), (OFF - 26, WELLS, 'division', '#2f7a4a', '#f4ead0'), (WELLS, LTRACKS, 'wells', '#b8382e', '#f6e2b8'), (LTRACKS, VANBUREN, 'loop', '#1f7a63', '#c8f0dc'), (VANBUREN, WABASH, 'vanburen', '#c22f3c', '#ffe0d0'), (WABASH, LAKE, 'wabash', '#e0982a', '#fff0c0'),
            (LAKE, FOOT - 40, 'lakest', '#1f7a63', '#c8f0dc'), (FOOT - 40, STATE1 + 9, 'lower', '#d8a02a', '#fff0c0'), (STATE1 + 9, KINZIE, 'river', '#e2582c', '#ffe2c0'), (KINZIE, MICH - 14, 'north', '#6a45a8', '#e8d8ff'), (MICH - 14, CONGRESS - 10, 'michigan', '#1f4fb0', '#f8e4a8'), (CONGRESS - 10, None, 'fountain', '#c83c78', '#ffdce8')]
def chapter(m): return next(c for c in CHAPTERS if c[1] is None or m < c[1])
WORDS = [(100, 'LAKE TO FOUNTAIN', 9.6, 7), (1250, 'THE LAKE', 9.4, 9), (6215, 'OLD TOWN', 8.2, 8), (8085, 'THE LOOP', 7.6, 8), (10318, 'ON WITH THE SHOW', 8.0, 7), (12066, 'THE RIVER', 8.2, 9), (14330, 'MICHIGAN AVENUE', 10, 7), (16120, 'LAST KM' if False else 'THE FOUNTAIN', 9.2, 8)]


def apply(S, api):
    from .city import side_streets
    from . import rd
    E, m_ = api['END'], api['m']; k = lambda v: 5 * round(m_(v) / 5)
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'openEnd': 1, 'noPaint': [[k(0), k(OFF - 30)], [k(MICH - 14), k(CONGRESS - 10)]], 'apartM': 3, 'paintTone': '#cdc7b7', 'asphalt': '#6b6a6c', 'walk': '#a9a69e', 'kerb': '#c9c6bc', 'stone': '#a9a69e', 'junctions': [], 'crossings': [], 'streets': side_streets(), 'stretches': [{'fromM': k(a), 'toM': E if b is None else k(b), 'left': h, 'right': h, 'walkL': l, 'walkR': r, 'beyond': 'none'} for a, b, h, l, r in WIDTHS]}
    # ---- what is laid in it and painted on it (js/engine/road-inlay.js)
    N = []; sp = lambda a, b, **o: N.append({'fromM': round(m_(a), 1), 'toM': round(E if b is None else m_(b), 1), **o})
    for a, b, n, c, c2 in CHAPTERS:
        if n != 'lower': sp(a, b, band=c, bandM=.95 if half(a + 60) > 5.4 else .72, bandW=.36 if half(a + 60) > 5.4 else .28)
    sp(0, OFF - 30, tint=[1, 1, 1], slabM=6.2); sp(OFF - 30, OFF + 13, tint=[1.35, 1.24, 1.12]); sp(OFF + 13, WELLS - 15, tint=[1.62, .86, .66], covers=True); sp(WELLS - 15, WELLS, tint=[1.35, 1.24, 1.12]); sp(WELLS, LTRACKS, tint=[1.18, 1.1, 1.04], rails=0, covers=True)
    sp(LTRACKS, VANBUREN, rails=0, dapple=.55); sp(VANBUREN, WABASH, rails=0, dapple=.55, tint=[1.1, 1.02, .98]); sp(WABASH, LAKE, rails=0, dapple=.45); sp(LAKE, RAMP - 40, covers=True); sp(FOOT - 40, STATE1 + 9, tint=[.62, .60, .57], slabM=5)
    sp(STATE1 + 9, FBRIDGE - 60, tint=[1.12, 1.06, 1.02], covers=True); sp(KINZIE, MICH - 14, rails=0, covers=True); sp(MICH - 14, CONGRESS - 10, tint=[1.05, 1.03, 1.02], covers=True); sp(CONGRESS - 10, None, tint=[.92, .64, .68], slabM=3.35)
    S['road']['inlay'] = {'spans': N, 'words': [{'atM': round(m_(a), 1), 'text': t, 'w': w, 'h': h, 'color': '#f6f0e0'} for a, t, w, h in WORDS]}
    S['avenue']['crossings'] = [q['s'] for i, q in enumerate(CROSS(S, m_))]


def CROSS(S, m_):
    """zebras before the streets that go off, none within 60 m of another, none on a bridge or in the lower road"""
    out = []; last = -99
    for q in sorted(S['avenue']['streets'], key=lambda q: q['s']):
        s = q['s'] - 9
        if s - last < 60 or m_(RAMP) - 60 < s < m_(STATE1) + 60 or any(abs(s - m_(w[0])) < 14 for w in WORDS): continue
        out.append({'s': round(s, 1)}); last = s
    return out
