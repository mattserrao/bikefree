"""The ferry quay at Athinios and the lava wall: red, black and pale beds that run on level from one leg of the road to the next, seven hairpins up to the rim (km 0-4.2)."""
from . import way as W
from .towns import rel
# the beds, by height above the sea: iron-red scoria, black lava, pale ash
BANDS = [(-20, '#5a3329'), (14, '#3a302e'), (24, '#8a4030'), (40, '#c0a88a'), (45, '#94472f'), (66, '#403432'), (82, '#7d3a2c'), (97, '#c7b092'), (102, '#a04c34'), (124, '#3c3230'), (141, '#8b4230'), (158, '#bfa688'), (163, '#96452f'), (186, '#443734'), (201, '#a14d35'), (219, '#c9b294'), (224, '#7f3c2d'), (243, '#3b3130'), (256, '#99492f'), (275, '#c4ab8c'), (281, '#8a4030')]


def cuts(a, b, side, hi, foot=6.7, seed=0, bed=1.6, joint=8.5, back=12):
    return {'fromM': a, 'toM': b, 'side': side, 'footM': foot, 'maxM': hi, 'minM': 1.4, 'backM': back, 'bedM': bed, 'jointM': joint, 'deepM': .75, 'color': '#8a4030', 'color2': '#a04c34', 'wet': 0, 'phone': .13, 'seed': seed, 'bands': [list(q) for q in BANDS]}


def apply(S, api):
    I = api['item']; C = S.setdefault('rockCuts', [])
    # uphill of every leg, broken off before each hairpin
    run = None
    for m in range(560, 4000, 10):
        r, l = rel(m, 18), rel(m, -18); sd = 'right' if r > max(l, 3.5) else 'left' if l > 3.5 else None
        turn = abs((W.head(m + 24) - W.head(m - 24) + 180) % 360 - 180) > 75
        if turn: sd = None
        if run and run[0] != sd:
            if m - run[1] >= 60: C.append(cuts(run[1], m - 10, run[0], 11 if len(C) % 3 else 15, seed=len(C)))
            run = None
        if sd and not run: run = (sd, m)
    print('  lava walls', [(q['fromM'], q['toM'], q['side']) for q in C])
    S.pop('hairpinWalls', None)
    # ---- whitewashed parapets wherever the land falls away, open where something stands
    from .towns import strip, grade
    def put(q, m, right, face='road', slope=False, **o):
        if slope: o['lean'] = round(grade(m, 6) * ({'road': 1, 'away': -1}[face] * (1 if right >= 0 else -1)), 4)
        I(q, m, right, face=face, **o)
    for sd in (-1, 1):
        on = [(300 < m < 3480 or 4980 < m < 7390 and sd < 0 or 11720 < m < 15600 or 17330 < m < 17740) and rel(m, sd * 9) < -.9 and rel(m, sd * 20) < -2.4 for m in range(0, 17800, 10)]; on = [any(on[max(0, i - 3):i + 4]) for i in range(len(on))]; run = None
        for i, v in enumerate(on + [False]):
            if v and run is None: run = i
            if not v and run is not None:
                if i - run > 5: strip(put, 'wal', run * 10, i * 10, sd * 5.75, step=4.6, y=-.12); [I('tuna', run * 10 - 1.5 if e == 0 else i * 10 + 1.5, sd * 6.1, dy=-.1) for e in (0, 1)]
                run = None
    # ---- the quay (road 2.7 m over the sea): the ferry's stern on the left, hall and café on the right, boats, nets, octopus on a line
    S['bridges'] = [{'fromM': 0, 'toM': 240, 'style': 'quay'}]; S['bridgeColors'] = {'structure': '#c4b9a6', 'rail': '#efe9dc'}
    I('stern', 84, -17.5, y=-W.ele(84), face='along', foot=False); [I('kai', m, 4.6, y=-.02, foot=False) for m in (6, 26, 46, 66, 86, 104)]; I('tick', 62, 11.6, y=.05)
    for m in (20, 34, 108, 122, 136, 152, 168): I('boll', m, -6.0, y=.06)
    for m, r, t in ((150, -11.5, 80), (163, -13, 95), (178, -11, 70), (196, -14, 100), (120, 17, 90), (138, 15, 70), (156, 18, 110), (176, 15.5, 85), (196, 18, 60)): r > 0 and m < 130 or I('kaik', m, r, y=-W.ele(m), face='along', yaw=t, foot=False)
    I('octo', 92, 8.6, y=.05, face='road', yaw=0); [I('nets', m, r, y=.05) for m, r in ((104, 7.2), (114, 7.6), (142, -6.4), (188, 7.0))]; [I('tables', m, 7.6, y=.05) for m in (44, 80)]
    I('yd1', 18, 12.0, y=.03); [I(q, m, r, y=.03, yaw=t) for q, m, r, t in (('nets', 34, 8, 0), ('kaik', 40, 14, 40), ('potw', 30, 7.5, 0), ('potb', 8, 7.5, 0), ('bnch', 50, 6.8, 180), ('octo', 34, 11, 20), ('potw', 74, 8, 0))]
    for m in (12, 50, 88, 126, 164, 202): I('lamp', m, -5.6, y=.05); I('lamp', m + 14, 6.2, y=.05)
    # ---- on the way up: rocks fallen on the shelf, prickly pears, a chapel in two bends, donkeys on the old steps
    for k, m in enumerate(range(640, 4000, 47)):
        for sd in (-1, 1):
            if rel(m, sd * 11) < -1.5 and rel(m, sd * 20) < -3 and k % 2 == (sd > 0): I(('tuna', 'lv3', 'lr1', 'lv1')[k % 4], m, sd * (7.6 if k % 4 != 3 else 9.5), yaw=k * 47 % 360, dy=-.3)
    I('ch2', 1335, -9.5, yaw=20) if rel(1335, -11) > -3 else None
