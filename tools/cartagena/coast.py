"""[cartagena treatment, 23 Dec 2026] Cartagena: the water's edge. Bocagrande's beach with its tents and bars, the bay walls of Manga and Avenida Chile, the boulders under the sea wall road, what sails."""
from cartagena.road import at, kerb, walk
from old_town import cut

SEA = 0.0
WALLS = [(3737, 4558, -1), (10205, 11213, 1)]
ROCKS = (12675, 14590)
# the beach by turns: tents and people, then open sand, so that the sea is always in view past the next gap
CAMPS = [(6830, 6900), (7000, 7075), (7190, 7270), (7360, 7440), (7560, 7640), (7730, 7800), (7900, 7970), (8110, 8180), (8290, 8370), (8480, 8550), (8650, 8730), (8830, 8900), (9010, 9080), (9150, 9205)]


def apply(S, api):
    M, END, R = api['M'], api['END'], api['R']; T = S['street']; items, every, movers = T['items'], T['every'], T['movers']; name = {1: 'right', -1: 'left'}
    def stand(asset, s, right, y=None, turn=0, **o): sd = 1 if right > 0 else -1; items.append({'asset': asset, 'atM': round(s, 1), 'side': name[sd], 'lat': round(abs(right), 2), 'r': .5, 'rot': turn, **({'y': y} if y is not None else {}), **o})
    edge = lambda s, sd: kerb(s, sd) + walk(s, sd); top = lambda s: round(M.y(s) + .25, 2)      # (the pavement's own height: the ground beside it falls to the water)
    # ---- the bay walls: a coping to sit on, the water at its foot
    for a, b, sd in WALLS:
        n = round((b - a) / 12)
        for i in range(n): s = a + (i + .5) * (b - a) / n; stand('ct_malecon', s, sd * (edge(s, sd) + .3), top(s), foot=False)
        for i in range(1, n, 2): s = a + i * (b - a) / n; stand('ct_banca', s + 3, sd * (edge(s, sd) - .75), top(s))
    a, b = ROCKS; n = round((b - a) / 12)
    for i in range(n): s = a + (i + .5) * (b - a) / n; stand('ct_malecon', s, -(edge(s, -1) + .3), top(s), foot=False)
    for i in range(round((b - a) / 9.4)): s = a + 5 + i * 9.4; stand(f'ct_rocas{i % 3}', s, -(edge(s, -1) + 1.0), foot=False, y=round(top(s) - 1.6, 2), turn=180) if s < b - 5 else None      # (its boulders fall away from the road)
    for s, l in ((12900, 15.5), (12907, 16.5), (13330, 15), (13338, 16.2), (13344, 15.4), (13980, 15.8), (14260, 15), (14266, 16.6), (3900, 13), (3905, 14.5), (4310, 13.4), (10420, -13), (10427, -14), (10980, -13.5)): stand('ct_pelicano', s, -l, .1, turn=R.randrange(360), foot=False)
    # ---- the beach
    for k, (a, b) in enumerate(CAMPS):
        for row, (l, e) in enumerate(((23, 7.4), (32, 8.2))):
            s = a + 3 + row * 3
            while s < b: stand(f'ct_carpa{R.randrange(4)}', s, l + R.uniform(-1, 1), turn=180 + R.uniform(-9, 9)); s += e + R.uniform(-.4, 1.2)
        for j in range(6): stand(f'ct_sombrilla{(j + k) % 3}', a + 5 + j * 12, 41 + R.uniform(-2, 3), turn=180 + R.uniform(-15, 15))
    for i, s in enumerate((7120, 7690, 8230, 8780)): stand('ct_salvavidas', s, 40, turn=180)
    for i, s in enumerate((6945, 7315, 7850, 8420, 8960)): stand('ct_kiosko', s, 15.5)
    for i, s in enumerate((6960, 7488, 7500, 7512, 8600, 8611, 9100, 9112)): stand(f'ct_canoa{i % 3}', s, 48 + 2 * (i % 2), turn=180 + R.uniform(-22, 22))
    for s, t in ((8016, 0), (8046, 180)): stand('ct_porteria', s, 32, face='along', turn=t, foot=False)      # a game on the sand
    stand('ct_balon', 8034, 30.5)
    # ---- what sails, and what flies
    for i, (s, l, a) in enumerate(((3790, -44, 0), (3830, -58, 1), (3868, -42, 2), (3960, -60, 0), (4010, -48, 1), (4070, -66, 2), (4150, -46, 0), (4230, -62, 1), (4330, -44, 2), (4420, -56, 0), (6330, -42, 1), (6400, -48, 0), (6460, -56, 2), (6520, -60, 1), (6570, -70, 0), (10300, 52, 0), (10380, 80, 1), (10560, 56, 2), (10760, 70, 0), (10900, 95, 1), (11080, 60, 2), (780, 48, 2), (820, 60, 0))): stand(f'ct_velero{a}', s, l, SEA, turn=R.randrange(360), foot=False)
    for s, l in ((3890, -30), (4110, -28), (4390, -30), (6490, -38), (10450, 30), (10680, 34), (11020, 28), (850, 36)): stand('ct_lancha', s, l, SEA, turn=80 + R.randrange(40), foot=False)
    stand('ct_galeon', 4180, -118, SEA, turn=70, foot=False, scale=1.15); stand('ct_crucero', 8900, 3300, SEA, turn=20, foot=False)
    P = lambda *q: [M.spot(s, l) for s, l in q]
    for pts, v, o in ((((6900, 330), (8000, 300), (9100, 340)), 3.2, 100), (((9100, 520), (8000, 470), (6900, 560)), 3.6, 700), (((13000, -260), (13700, -230), (14400, -270)), 3.0, 60), (((4500, -190), (4000, -210), (3760, -240)), 2.4, 40), (((10250, 170), (10700, 190), (11150, 160)), 2.6, 120)): movers.append({'kind': 'line', 'cars': ['ct_sail'], 'path': P(*pts), 'y': SEA + .1, 'speed': v, 'offsetM': o, 'restM': 60})
    movers.append({'kind': 'line', 'cars': ['ct_lancha'], 'path': P((7000, 150), (7600, 130), (8300, 135), (9000, 150)), 'y': SEA + .2, 'speed': 9, 'offsetM': 200, 'restM': 300})
    for pts, y, o in ((((9150, 62), (8500, 64), (7800, 66), (7000, 62)), 4.5, 100), (((14500, -34), (13800, -36), (13000, -34)), 5, 40)): movers.append({'kind': 'line', 'cars': ['ct_vuelo'], 'path': P(*pts), 'y': y, 'speed': 8.5, 'offsetM': o, 'restM': 200})
    S['viewLanes'] = [{'fromM': 6775, 'toM': 9235, 'widthM': 80}, {'fromM': 3737, 'toM': 4558, 'widthM': 30}, {'fromM': 10217, 'toM': 11203, 'widthM': 30}, {'fromM': 12690, 'toM': 14590, 'widthM': 40}, {'fromM': 940, 'toM': 1160, 'widthM': 150}, {'fromM': 700, 'toM': 900, 'widthM': 30}, {'fromM': 4735, 'toM': 5085, 'widthM': 30}, {'fromM': 6640, 'toM': 6780, 'widthM': 60}]
