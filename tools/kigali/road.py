"""Kigali's road: one swept carriageway from kerb to kerb, red paving behind pale kerbs, the streets that leave it; on Kacyiru avenue a second lane for the moto-taxis on the left; along KN 5 the lap goes out on one carriageway and home on the other,
10.5 m apart ('t': the other pass runs on the left, a planted strip between); and up Kimihurura a narrow street of rough setts between stone walls. shut() finds where a kerb would stand in the other pass's road (as in tools/madrid/road.py)."""
import json, os
import numpy as np
from . import RODE, lap, GARDENS, MARKET, VILLAS, VALLEY, GOLF, TOP, KABC, KN5, LEAVE, FOOT, COB, HEAD, BACK, PART

# from, to · right: kerb (m from the middle), pavement, what lies beyond · left: the same, or 't'
ST = [
    (0, 180, 5.4, 6.4, 'stone', 5.4, 6.4, 'stone'),                      # the start, under the dome
    (180, GARDENS, 5.2, 4.2, 'lawn', 5.2, 4.2, 'lawn'),
    (GARDENS, MARKET[0], 4.8, 3.2, 'lawn', 4.8, 3.2, 'lawn'),            # clean avenues between gardens
    (MARKET[0], MARKET[1], 4.8, 3.2, 'lawn', 4.8, 4.2, 'stone'),         # the market square on the left
    (MARKET[1], VILLAS, 4.8, 3.2, 'lawn', 4.8, 3.2, 'lawn'),
    (VILLAS, VALLEY, 4.5, 2.5, 'none', 4.5, 2.5, 'none'),                # Nyarutarama: garden walls
    (VALLEY, GOLF, 4.3, 2.0, 'none', 4.3, 2.0, 'none'),                  # the green valley: a footpath to each side
    (GOLF, TOP, 4.3, 2.0, 'none', 4.3, 2.0, 'none'),                     # the wall by the golf course
    (TOP, 7700, 4.8, 3.4, 'stone', 4.8, 3.4, 'stone'),
    (7700, 10180, 4.8, 3.4, 'lawn', 8.6, 3.4, 'lawn'),                   # Kacyiru avenue, its moto lane on the left
    (10180, KN5, 4.8, 3.2, 'stone', 4.8, 3.2, 'stone'),
    (KN5, LEAVE, 4.8, 3.4, 'stone', 't'),                                # KN 5, out
    (LEAVE, FOOT, 4.8, 3.0, 'none', 4.8, 3.0, 'none'),                   # KN 5, falling to the wetland
    (FOOT, COB, 4.8, 3.0, 'stone', 4.8, 3.0, 'stone'),                   # round at the bottom
    (COB, 12870, 3.3, 6.6, 'none', 3.3, 6.6, 'none'),                     # Kimihurura: its foot, open for the crowd
    (12870, 13880, 3.3, 2.5, 'none', 3.3, 2.5, 'none'),                   # between the walls
    (13880, HEAD, 3.3, 6.2, 'none', 3.3, 6.2, 'none'),                    # and its head
    (HEAD, BACK, 4.6, 2.6, 'stone', 4.6, 2.6, 'stone'),
    (BACK, PART, 4.8, 3.4, 'stone', 't'),                                # KN 5, home
    (PART, 15000, 5.0, 3.6, 'stone', 5.0, 3.6, 'stone'),
    (15000, 15700, 5.4, 6.0, 'stone', 5.4, 6.0, 'stone'),                # the last straight
]
def at(s): return next((q for q in ST if q[0] <= s < q[1]), ST[-1])
def shared(s): return at(s)[5] == 't'
def kerb(s, sd): q = at(s); return q[2] if sd > 0 else 9.0 if q[5] == 't' else q[5]
def walk(s, sd): q = at(s); return q[3] if sd > 0 else 0 if q[5] == 't' else q[6]
edge = lambda s, sd: kerb(s, sd) + walk(s, sd)


_F = None
def shut(s, sd):
    """would this side's kerb and pavement at s stand in the other pass's road?"""
    global _F; M = lap(); END = M.end
    if _F is None: FS = np.arange(0, M.end - 1, 4.0); _F = FS, np.array([M.at(q) for q in FS]), np.array([M.dir(q) for q in FS]), np.array([[kerb(q, -1), kerb(q, 1), shared(q)] for q in FS], float)
    FS, FX, FU, FK = _F; k, w = kerb(s, sd), walk(s, sd)
    if not w: return False
    far = (np.abs(FS - s) >= 60) & (np.abs(FS - s) <= END - 60)
    for l in (k - .2, k + w * .6, k + w):
        d = M.off(s, sd * l) - FX; a = (d * FU).sum(1); b = d[:, 0] * -FU[:, 1] + d[:, 1] * FU[:, 0]
        if (far & (np.abs(a) <= 2.1) & (b > -np.where(FK[:, 2] > 0, 4.4, FK[:, 0]) + .3) & (b < FK[:, 1] - .3)).any(): return True
    return False


def stretches(END):
    out, stops = [], []
    for q in ST:
        a, b = q[0], min(q[1], END); l = (9.0, 0, 'none') if q[5] == 't' else q[5:8]; marks = [a]; was = None
        for s in np.arange(a, b, 5.0):      # (a stretch that begins and ends on whole fives, or a kerb can spike)
            now = tuple(shut(min(s + 2.5, b), sd) for sd in (-1, 1))
            if was is not None and now != was: marks.append(float(round(s / 5) * 5))
            was = now
        for u, v in zip(marks, marks[1:] + [b]):
            m = (u + v) / 2; L, R = (shut(m, sd) for sd in (-1, 1)); out.append(dict(fromM=u, toM=v, right=q[2], walkR=0 if R else q[3], beyondR='none' if R else q[4], left=l[0], walkL=0 if L else l[1], beyondL='none' if L else l[2]))
        stops += marks[1:]
    return out, stops


SKIP = {735.1, 742.6, 2247.0, 2266.9, 4202.5, 6876.2, 10190.7, 10201.5, 10242.2, 12716.0, 12745.1, 14131.9, 13617.4, 4698.2, 13885.3}      # (a street's other end, one that runs beside the ride, the market)
CROSS = [150, 420, 690, 1020, 1350, 1600, 1900, 2150, 2390, 2690, 3160, 3700, 3990, 4320, 5830, 7110, 7480, 7690, 8060, 8300, 8620, 9000, 9390, 9760, 10090, 10340, 10730, 11180, 11620, 12180, 14110, 14300, 15130, 15380]; CROSS = [s - 14 for s in CROSS]


def streets():
    out = []
    for q in sorted(json.load(open(os.path.join(os.path.dirname(__file__), 'junctions.json'))), key=lambda q: -q['hw']):
        s, sd = round(q['s'] * RODE, 1), q['side']
        if q['s'] in SKIP or sd < 0 and shared(s) or shut(s, sd) or any(o['side'] == sd and abs(o['s'] - s) < 24 for o in out): continue
        s = round(float(lap().find(*q['way'][0])[0]), 1)      # (measured again: the bend at the line took eight metres off the lap)
        out.append({'s': s, 'side': sd, 'name': q['name'], 'hw': min(q['hw'], 5.2), 'L': q['L'], 'way': q['way'], 'cars': 0, **({'one': 1} if q['one'] else {})})
    return sorted(out, key=lambda q: q['s'])


def apply(S, api):
    END = api['END']
    for k in ('andenes', 'buildingKit', 'homes', 'frontRow', 'poles'): S.pop(k, None)
    tar = lambda a, b, tone=1.08, **o: {'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': tone, 'warm': .03, 'edges': False, 'centre': 0, **o}
    S['road'].update(one=1, summer=1, wear=.80, damp=[[0, .12], [4400, .10], [5600, .22], [6600, .16], [10400, .12], [12400, .26], [13300, .34], [14000, .16], [END, .12]], surface='fresh', markings='fr', sett=[.215, .165], settRough=1,
                     zones=[tar(0, COB), {'fromM': COB, 'toM': HEAD, 'surface': 'cobble', 'tone': .92, 'warm': .10, 'pavedM': 6.6, 'edges': False, 'centre': 0}, tar(HEAD, END)]); S['road'].pop('tint', None)
    dash = lambda a, b, lat=0, on=3, every=9, w=.12: {'fromM': a, 'toM': b, 'lat': lat, 'on': on, 'every': every, 'w': w}
    st, stops = stretches(END)
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'chunkM': 640, 'asphalt': '#6f6f72', 'walk': '#a8705c', 'kerb': '#e2ddd0', 'stone': '#a87a66', 'lawn': '#5b8a3e', 'paintTone': '#eee2c8', 'cleanLawn': 1, 'junctions': [], 'crossings': CROSS, 'streets': streets(), 'stretches': st, 'stops': sorted(set(stops)),
                   'lines': [dash(a, b) for a, b in ((196, 2520), (2530, 7690), (LEAVE + 20, FOOT - 6), (HEAD + 14, BACK - 6), (PART + 20, 14990))] + [dash(7720, 10160, -.0), dash(7720, 10160, -4.85, 10, 10.5, .15)] + [dash(a, b, .4) for a, b in ((KN5 + 14, LEAVE - 6), (BACK + 14, PART - 6))]}
    pv = lambda a, b, r, c='#9a6a55', **o: {'fromM': a, 'toM': b, 'reachM': r, 'color': c, 'pattern': 'plain', 'cellM': 5, 'mesh': False, **o}
    S['paving'] = [pv(0, 180, 60, '#a86e5a'), pv(MARKET[0] - 6, MARKET[1] + 6, 72, '#a86a50', side='left'), pv(14800, 14985, 60, '#a86e5a', mesh=True), pv(14985, 15470, 100, '#a86e5a', mesh=True), pv(10520, 10900, 24, '#a86e5a', side='right'), pv(11020, 11200, 24, '#a86e5a'), pv(12560, 12750, 34, '#a86e5a', side='right'), pv(13985, 14130, 26, '#a86e5a', side='left'), pv(14130, 14800, 24, '#a86e5a', side='right'), pv(15470, END, 60, '#a86e5a')]
    S['groundMesh'] = {'fineCells': 32, 'fineRoad': True, 'easeM': [8, 22]}; S['noGantryM'] = [120, COB + 40, HEAD]; S['verge'].update(poles=[], posts=[], debris=[]); S['streetFurniture'] = False; S['roadStub'] = {'lengthM': 4, 'markings': 'none'}
