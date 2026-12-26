"""Where the houses stand: metres as the ride counts them; side −1 left, +1 right; lat: metres from the road's middle to the front wall."""
import math
from . import way
W = {**{f'ong{k}': w for k, w in enumerate((5.4, 6.2, 5.0, 5.8, 6.4, 5.2))}, **{f'nha{k}': w for k, w in enumerate((9.9, 8.7, 10.9, 9.3, 9.5, 8.3))}}
HOUSES = []      # (asset, metre, side, lat, turned by)


def rows(a, b, side, lat, order, gap=.3, first=0, holes=()):
    m, k = a, first
    while True:
        h = order[k % len(order)]; w = W[h]; q = way.head(m + w / 2 + 4) - way.head(m + w / 2 - 4); q = (q + 180) % 360 - 180; stretch = 1 + math.radians(q) / 8 * -side * lat; step = (w + gap) / max(.55, min(1.6, stretch)); c = m + step / 2
        if m + step > b: return
        hole = next((h_ for h_ in holes if h_[0] < c + step / 2 and h_[1] > c - step / 2), None)
        if hole: m = hole[1]; k += 1; continue
        HOUSES.append((h, round(c, 1), side, lat, 0)); m += step; k += 1


# ---- Lăng Cô: houses on the land side only, wall to wall in the middle, gardens at both ends; the lagoon lies open on the right
rows(6, 196, -1, 11.5, ('ong1', 'nha0', 'ong4', 'nha3', 'ong2', 'nha5'), gap=.5, holes=[(96, 104)]); rows(210, 640, -1, 10.2, ('nha0', 'nha1', 'ong0', 'nha4', 'nha2', 'ong3', 'nha5'), gap=1.6, holes=[(300, 312), (560, 568)])
rows(668, 1340, -1, 12.5, ('nha3', 'nha5', 'nha1', 'nha2', 'nha4', 'nha0'), gap=8.5, holes=[(820, 850), (1040, 1075)])
rows(1350, 1470, -1, 14, ('nha1', 'nha3', 'nha5'), gap=8); rows(1500, 1572, -1, 13, ('nha4', 'nha0'), gap=6); rows(20, 620, -1, 32, ('ong3', 'nha2', 'ong5', 'nha4', 'ong1', 'nha1'), gap=3.5); rows(700, 1300, -1, 36, ('nha1', 'nha4', 'nha0', 'nha5'), gap=17)
# (the houses stand clear of every leg of the road, not only their own, and of each other)
# ---- a last few under the hill across the bridge
for q in (('nha2', 2120, 1, 13, 0), ('nha5', 2142, 1, 14, 6), ('nha1', 2700, 1, 13.5, 0), ('nha3', 2724, 1, 14.5, -5), ('nha0', 2352, 1, 14, 5), ('nha4', 2376, 1, 13.5, -4), ('nha5', 3010, 1, 14, 0), ('nha2', 3034, 1, 15, 7)): HOUSES.append(q)
# ---- Nam Ô: farms, then the street, then the lane down to the beach
rows(21960, 22960, 1, 13, ('nha0', 'nha4', 'nha1', 'nha5', 'nha2'), gap=26, holes=[(22280, 22330), (22600, 22680)]); rows(21990, 22960, -1, 13.5, ('nha3', 'nha2', 'nha5', 'nha0'), gap=34, holes=[(22100, 22160), (22500, 22560)])
rows(23010, 24150, 1, 9.6, ('ong1', 'nha0', 'ong5', 'ong2', 'nha3', 'ong4', 'nha1', 'ong0'), gap=.5, holes=[(23240, 23248), (23790, 23798), (24020, 24027)]); rows(23010, 24110, -1, 9.6, ('nha4', 'ong3', 'ong0', 'nha2', 'ong5', 'nha5', 'ong1'), gap=.5, first=2, holes=[(23150, 23158), (23660, 23668), (23900, 23930)])
rows(23020, 24100, 1, 31, ('ong4', 'nha2', 'ong0', 'nha5', 'ong3'), gap=4.); rows(23020, 24060, -1, 31, ('ong2', 'nha1', 'ong5', 'nha4'), gap=5.)
rows(24440, 25236, 1, 12.5, ('nha1', 'ong2', 'nha5', 'nha0', 'ong4', 'nha2', 'nha3', 'ong1', 'nha4'), gap=4.5, holes=[(24690, 24716), (24900, 24926)]); rows(24170, 24420, 1, 14, ('nha4', 'nha1', 'nha3'), gap=9); rows(24150, 24420, -1, 15, ('nha2', 'nha5', 'nha0'), gap=16, holes=[(24270, 24330)]); rows(24460, 25230, 1, 34, ('nha0', 'ong2', 'nha4', 'ong1', 'nha1'), gap=9.)


def _clear():
    import numpy as np
    keep, spots = [], []
    for h in HOUSES:
        a, m, sd, lat, rot = h; w = W[a]; pts = np.array([way.plan(m + u, sd * (lat + v)) for u in (-w / 2, 0, w / 2) for v in (0, 4.5, 9)]); d = way.near(pts[:, 0], pts[:, 1])[0].min(); c = pts.mean(0)
        if d > min(lat - 1.2, 8.) and all(math.hypot(c[0] - x, c[1] - z) > (w + q) / 2 * .93 for x, z, q in spots): keep.append(h); spots.append((*c, w))
    HOUSES[:] = keep
_clear()
