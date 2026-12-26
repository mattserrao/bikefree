"""[cairo, 25 Dec 2026] Km 18.7 to the finish: the way down, the temple the road runs through, the avenue of rams, the Great Sphinx, the pyramids and their show of light."""
import math
import numpy as np
from . import plan as P
from .place import R, beside, ground, put
from .plan import at, find, height, off
from .way import scene_xz


def apply(S, api):
    m = api['m']; ll = lambda x, y: [round(float(v), 6) for v in P.ll(x, y)]; pyr = lambda q, **o: {'lat': ll(q[0], q[1])[0], 'lon': ll(q[0], q[1])[1], 'halfM': q[2], 'highM': q[3], 'footM': q[4], **o}
    show = dict(show=True); beams = [{'lat': ll(x, y)[0], 'lon': ll(x, y)[1], 'y': 48, 'highM': 520, 'leanDeg': l, 'azDeg': a, 'color': c} for x, y, l, a, c in ((-520, -60, 16, 40, '#ffd9a0'), (-160, -30, 9, -30, '#a0e0ff'), (175, -30, 9, 20, '#ffb0d0'), (590, -50, 16, -40, '#ffd9a0'), (-240, 400, 5, 0, '#c0b0ff'), (180, 420, 6, 60, '#a0ffe0'))]
    S['casedPyramids'] = {'list': [pyr(P.PYR['Khufu'], color='#efe2c6', **show), pyr(P.PYR['Khafre'], color='#f2e6cc', rider=True, **show), pyr(P.PYR['Menkaure'], color='#ead2b4', **show), pyr(P.STEP, steps=6, color='#b4854f'), *[pyr((x, y, 26, 34, 48), color='#e8d6b4', **show) for x, y in ((590, 120), (590, 200), (-335, -90), (-420, -90))]],
        'show': {'fromM': m(P.TEMPLE0 + 40), 'fullM': m(P.TEMPLE1 + 40), 'k': .95}, 'beams': beams, 'far': [pyr((-2500, -8800, 170, 160, 30), color='#dcbf94', tip=0), pyr((-1500, -9900, 150, 150, 30), color='#dcbf94', tip=0)]}
    # ---- the temple: pylons, kings and obelisks before them, columns on both hands, the open gate that frames the pyramid
    a, b = P.TEMPLE0, P.TEMPLE1; H = lambda q: float(height(q))
    beside('tm_pylon', a, .01, 'back', y=0)
    for sd in (-1, 1): beside('tm_king', a - 9, sd * 10.6, 'back', y=0); beside('tm_king', a - 9, sd * 19.5, 'back', y=0); beside('tm_obelisk', a - 24, sd * 13.5, 'back', y=0); [beside('ds_torch', a - d, sd * 6.4, 'road') for d in (6, 40, 74, 108)]
    rows = np.arange(a + 24, b - 14, 10.4)
    for i, q in enumerate(rows):
        for sd in (-1, 1):
            stub = (i * 7 + (sd > 0) * 3) % 11 in (4, 8); beside('tm_stub1' if stub else 'tm_col0', q, sd * 6.5, 'road', y=0)
            for j, d in enumerate((13.0,)): k = (i * 5 + j * 2 + (sd > 0)) % 7; beside('tm_stub0' if k in (2, 5) else 'tm_col1', q, sd * d, 'road', y=0)
            if not stub and i % 3 != 2: beside('tm_beam', q + 5.2, sd * 6.5, 'road', y=17.95) if (((i + 1) * 7 + (sd > 0) * 3) % 11 not in (4, 8) and i < len(rows) - 1) else None
            beside('ds_torch', q + 5.2, sd * 4.7, 'road', scale=.9) if i % 2 == 0 else None
        if i % 4 == 1 and all((i * 7 + k * 3) % 11 not in (4, 8) for k in (0, 1)): beside('tm_cross', q, .01, 'back', y=18.0)
    for i, q in enumerate(np.arange(a + 14, b - 4, 12.05)):
        for sd in (-1, 1): beside('tm_wallbike' if (i == 6 and sd > 0) else 'tm_wall', q + 4, sd * 17.2, 'road', y=0)
    beside('tm_exit', b, .01, 'back', y=0)
    for q, d, k in ((a + 45, 9.6, 'tm_drum'), (a + 118, -9.4, 'tm_drum'), (a + 160, 9.9, 'tm_drum')): beside(k, q, d, 'road', y=0)
    # the finds: who lives in the ruin
    beside('tm_mummywave', a + 60.6, 6.15, 'back', y=.05, turn=-24, scale=1.2); beside('tm_mummy', a + 122.8, -5.0, 'back', y=.05, turn=22, scale=1.2); beside('tm_bike', a + 164.6, 4.9, 'along', y=.07, turn=8, scale=1.2); beside('tm_cat', a + 102, -5.5, 'back', y=.05, turn=35); [beside('tm_falcon', b - 9, sd * 5.4, 'back', y=0) for sd in (-1, 1)]
    # ---- the avenue: eighty rams; one of them ready to ride
    for i, q in enumerate(np.arange(P.AVENUE - 20, P.SPHINXM - 96, 14.5)): [beside('av_ram', q, sd * 8.6, 'road', y=0) for sd in (-1, 1)]; i == 21 and beside('av_ramcap', q, -8.6, 'road', y=0); i % 4 == 2 and [beside('ds_torch', q + 7.2, sd * 5.6, 'road') for sd in (-1, 1)]
    x, y, *_ = P.SPHINX; put('gz_sphinx', (x, y), (0, -1), y=ground((x, y - 20)) + .0); put('gz_stela', (x, y - 44), (0, -1), y=ground((x, y - 44)))
    [put('gz_lamp', (x + dx, y + dy), (0, 1), y=ground((x + dx, y + dy))) for dx, dy in ((-14, -64), (14, -64), (-15, 0), (16, 0), (-15, 50), (16, 50))]
    # ---- at the foot of the pyramids
    for (px, py, half, h, ft), dx in ((P.PYR['Khufu'], 0), (P.PYR['Khafre'], 0), (P.PYR['Menkaure'], 0)): put('gz_temple', (px + dx, py - half - 34), (0, -1), y=ft - .4, scale=1.0 if half > 100 else .8)
    put('gz_boat', (-118, -330), (.3, -1), y=ground((-118, -330)) + 1.2, scale=1.2); put('gz_boat', (150, -300), (-.4, -1), y=ground((150, -300)) + 1.2)
    beside('ca_arch1', P.END - 58, .01, 'back', y=0)
    h = H(P.END)
    for cx in (0, 355, -335):      # fires along the ways to the pyramids, camps, camels, a few who walked out there
        for yy in np.arange(-470, -40, 34): [put('ds_torch', (cx + sd * 9, yy), (0, -1), y=h, scale=1.5) for sd in (-1, 1)]
    for i, (px, py) in enumerate(((-120, -430), (-190, -380), (120, -440), (200, -390), (-240, -440), (270, -450), (-90, -250), (100, -230), (240, -250), (-220, -240))): put('ds_tent' if i % 3 else 'ca_lamp', (px, py), (R.uniform(-.4, .4), -1), y=h, scale=1.5); put('ds_fire', (px + 7, py - 11), (0, -1), y=h, scale=1.3)
    for i, xx in enumerate(range(-150, 160, 30)): abs(xx) > 20 and put('av_ram', (xx, -150), (0, -1), y=h, scale=1.6)
    e = at(P.END)      # fires lead on from the line to the middle pyramid
    for k in range(8):
        for sd in (-1, 1): put('ds_torch', (e[0] + sd * 6.5, e[1] + 9 + 11 * k), (0, -1), y=h, scale=1.35)
    # ---- lit windows in the dark: a village on both sides of the avenue, fires out on the sand
    for i in range(130):
        q = P.TEMPLE1 + 90 + (P.END - P.TEMPLE1 - 60) * R.random(); d = (1 if i % 2 else -1) * (62 + 190 * R.random() ** 1.4); p = off(q, d); f = at(q) - p
        if np.hypot(*(p - at(find(*p)))) < 55 or np.hypot(p[0] - P.SPHINX[0], (p[1] - P.SPHINX[1]) * .7) < 62 or p[1] > -500: continue
        if i % 5 == 0: put('ds_fire', p, (0, -1), scale=1.6); put('ds_tent', p + np.array((8., 5.)), (0, -1))
        else: put(f'vl_house{i % 4}', p, (f[0] + 30 * R.uniform(-1, 1), f[1] + 30 * R.uniform(-1, 1)), scale=1.1)
    # ---- the last square: lamps, palms, a fair of stalls behind the crowd
    for i, q in enumerate(np.arange(P.SPHINXM - 60, P.END + 30, 17)): [beside('ca_lamp', q, sd * 12.6, 'road') for sd in (-1, 1)]
    for i, q in enumerate(np.arange(P.SPHINXM + 40, P.END + 20, 12.5)): [beside(['st_lamps', 'st_tea', 'st_spice', 'st_fruit', 'st_cloth', 'st_tea', 'st_copper', 'st_bread'][(i + 3 * (sd > 0)) % 8], q, sd * 16.5, 'road') for sd in (-1, 1) if sd < 0 or q > P.SPHINXM + 120]
    S.setdefault('treeRows', []).append({'fromM': m(P.SPHINXM + 70), 'toM': api['END'], 'everyM': 14, 'lateralM': 20.5, 'species': ['dattier0', 'dattier1'], 'gap': 0}); S['treeRows'].append({'fromM': m(P.AVENUE - 20), 'toM': m(P.SPHINXM - 90), 'everyM': 29, 'lateralM': 14, 'species': ['dattier0', 'dattier1'], 'gap': .1})
    S['skyLanterns'] = {'fromM': m(P.TEMPLE1 - 120), 'toM': api['END'] + 80, 'count': 900, 'areas': [dict(zip('xz', (round(float(v), 1) for v in scene_xz(px, py)))) | {'r': r} for px, py, r in ((-60, -640, 34), (74, -640, 34), (-70, -470, 40), (80, -470, 40), (0, -330, 60), (-52, -900, 26), (58, -820, 22))], 'y': 40, 'highM': 230, 'mps': 3.0, 'size': 1.35, 'wind': [.35, .2], 'colors': ['#ffb35a', '#ffd08a', '#ff9a5a', '#ffe0b0']}
