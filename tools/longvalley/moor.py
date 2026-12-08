"""Long Valley — the Landes des Brumes, the moor in the middle (7 Dec 2026; Project doc claude/long-valley-biomes-plan.md,
user: "600m is too steep, this needs to be closer to 100m max … much too straight and needs to have more natural turns",
then the review: keep the moor's own ground, a road that follows it).

The moor road: from the junction where Route des Gorges meets Route des Vignes (~395 m) a stem west under the moor's southern edge, then a loop up
its lower west side, round its north and back down an inner leg — the curves from waypoints that follow the ground, the
heights the ground's own, eased over ±700 m (the road is graded into the moor: cut and fill ≤ ~26 m, mostly a few).
In layout entries: the stem (Chemin de la Lande) and the loop in three named pieces (Boucle de la Lande: ouest, nord, est).

Its heights come from the terrain the build made before the moor road existed (tools/.cache/longvalley/terrain.npz is
read when present; the road's heights are kept in moor_heights.json beside this file so the build is the same every time).
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
HEIGHTS = os.path.join(HERE, 'moor_heights.json')

STEM = [(6650, -2700), (6560, -2580), (6350, -2600), (5950, -2690), (5450, -2650), (5000, -2500)]   # (off Route des Vignes at an angle: the builder drops a way that runs alongside another)
LOOP = [(5000, -2500), (4500, -2150), (4250, -1500), (4300, -700), (4250, 150), (4450, 900), (4600, 1500), (5050, 1950),
        (5650, 2200), (6150, 2150), (6300, 1800), (5900, 1450), (5450, 1200), (5050, 800), (4850, 200), (4900, -500),
        (4750, -1200), (4800, -1900), (5000, -2500)]
POLY = [(3750, 2650), (6000, 2750), (8000, 2250), (9250, 1150), (8350, 150), (7700, -1100), (6500, -1900), (4500, -2000),
        (3650, -1200), (3550, 900), (3750, 2650)]   # (the moor's extent: the ground shader's heather, no woods)
SPLIT = (8, 14)   # the loop's pieces: control points 0–8 (ouest), 8–14 (nord), 14–end (est)


def heights(catmull, ground=None):
    """The road's heights at its control points: the ground under the whole path (stem out, loop, stem back) eased over
    ±700 m. Computed once from the terrain and kept (moor_heights.json)."""
    if os.path.exists(HEIGHTS) and ground is None:
        return json.load(open(HEIGHTS))
    import numpy as np
    path = STEM + LOOP[1:] + STEM[::-1][1:]
    P, idx = catmull(path, 5.0)
    g = np.array([ground(x, y) for x, y in P])
    k = 140
    pad = np.r_[[g[0]] * k, g, [g[-1]] * k]
    z = np.convolve(pad, np.ones(2 * k + 1) / (2 * k + 1), 'valid')
    zc = [float(z[i]) for i in idx]
    n_s, n_l = len(STEM), len(LOOP)
    stem = [(zc[i] + zc[len(zc) - 1 - i]) / 2 for i in range(n_s)]   # (the stem the same both ways)
    loop = [stem[-1]] + zc[n_s:n_s + n_l - 2] + [stem[-1]]
    out = {'stem': [round(v, 1) for v in stem], 'loop': [round(v, 1) for v in loop]}
    json.dump(out, open(HEIGHTS, 'w'), indent=1)
    return out


def roads(catmull, vignes_join):
    """Layout entries. vignes_join: the exact (x, y, z) of the Route des Vignes sample the stem leaves from."""
    H = heights(catmull)
    j = tuple(vignes_join); (ax, ay) = STEM[1]; d = math.dist(j[:2], (ax, ay))
    lv = (j[0] + (ax - j[0]) * 30 / d, j[1] + (ay - j[1]) * 30 / d, j[2])   # (level for 30 m off the junction: the roads there keep their height)
    stem = [j, lv] + [(x, y, z) for (x, y), z in zip(STEM[1:], H['stem'][1:])]
    # (no steeper than ~5 % up from the junction: the ground there rises faster than the moor road should)
    for k in range(2, len(stem)):
        x, y, z = stem[k]; px, py, pz = stem[k - 1]
        stem[k] = (x, y, min(z, pz + 0.05 * math.dist((x, y), (px, py))))
    loop = [(x, y, z) for (x, y), z in zip(LOOP, H['loop'])]
    loop[0] = loop[-1] = stem[-1]
    a, b = SPLIT
    return [
        ('Chemin de la Lande', 'tertiary', 'asphalt', stem, []),
        ('Boucle de la Lande (ouest)', 'tertiary', 'asphalt', loop[:a + 1], []),
        ('Boucle de la Lande (nord)', 'tertiary', 'asphalt', loop[a:b + 1], []),
        ('Boucle de la Lande (est)', 'tertiary', 'asphalt', loop[b:], []),
    ]


NAMES = ['Chemin de la Lande', 'Boucle de la Lande (ouest)', 'Boucle de la Lande (nord)', 'Boucle de la Lande (est)']


# (7 Dec, pass 2) the moor's places: the stone circle on a rise, the bog's pools (a boardwalk across), the flocks and the
# ponies, the mist's hollows
CIRCLE = (5800, 600, 15.0)
BOG = [((4520, 215), 15, 8, 0.4), ((4600, 300), 11, 7, -0.3), ((4575, 150), 9, 6, 1.1), ((4485, 300), 8, 5, 0.2)]
BOARDWALK = [(4440, 175), (4500, 250), (4560, 235), (4620, 260), (4660, 330)]
FLOCKS = [((5900, 1900), 'sheep', 12), ((5000, 1400), 'sheep', 9), ((4300, -1700), 'sheepSuffolk', 10), ((5200, -1400), 'sheep', 8),
          ((4600, -300), 'pony', 4), ((6200, 1900), 'pony', 3)]
MIST = [(4400, 1200, 260), (4300, -1700, 220), (4600, -300, 240), (5000, 1400, 200), (4560, 250, 180)]
