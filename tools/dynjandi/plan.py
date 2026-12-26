"""The ride's own geography, on the squeezed map (squeeze.py): x, y in metres east and north of the finish. Everything else in this folder is built from this file.
The owner, 25 Dec 2026: about 22 km; the waterfall larger, 150 m nearer, set in its mountain wall, smaller falls below it; stone, tarns and old snow on the heath; a rainbow in the spray."""
import gzip, json, math, os
import numpy as np
from scipy.ndimage import gaussian_filter1d as _soft
from .squeeze import xy
_R = np.array(json.loads(gzip.decompress(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'real.json.gz'), 'rb').read())))      # (the real road as it was ridden until v1.119: lat, lon, height)
_x, _y = xy(_R[:, 0], _R[:, 1]); _d = np.r_[0, np.cumsum(np.hypot(np.diff((_R[:, 1]) * 45760), np.diff(_R[:, 0]) * 111319))]; _d *= 29415 / _d[-1]
UP, DOWN = 10150, 25850                              # the real road up to here, and again from here on
# between them the road over the heath by hand: past the mirror tarn, up to the second summit, along Afréttarvatn
HEATH = [(-2150, -5080), (-1760, -4900), (-1420, -4640), (-1130, -4330), (-800, -4080), (-400, -3920), (0, -3720), (300, -3420), (450, -3080), (690, -2760), (860, -2420), (900, -2060), (1080, -1720), (1340, -1430), (1520, -1090), (1570, -700), (1530, -310), (1600, 60), (1790, 380), (1990, 670), (2080, 990), (2060, 1290)]
# heights by hand from the first summit to the bends: kilometre of the shorter ride, metres
PROFILE = [(10.15, 500), (10.55, 495), (11.1, 456), (11.7, 408), (12.25, 366), (12.7, 349), (13.1, 361), (13.6, 398), (14.15, 445), (14.6, 473), (14.95, 466), (15.5, 424), (16.1, 374), (16.7, 325), (17.1, 303), (17.5, 294), (17.95, 285), (18.4, 252), (18.95, 200)]


def road(step=5.):
    """x, y, z of the road every `step` metres"""
    a, b = _d <= UP, _d >= DOWN; Q = np.array([(_x[a][-1], _y[a][-1])] + HEATH + [(_x[b][0], _y[b][0])]); out = []
    for i in range(len(Q) - 1):
        p, q, r, s = Q[max(0, i - 1)], Q[i], Q[i + 1], Q[min(len(Q) - 1, i + 2)]
        for t in np.linspace(0, 1, 60, endpoint=False): out.append(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3))
    P = np.r_[np.c_[_x[a], _y[a]], out, np.c_[_x[b], _y[b]]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; ia, ib = s[a.sum() - 1], s[a.sum() + len(out)]
    u = np.arange(0, s[-1], step); P = np.c_[np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])]; w = np.interp(u, [0, ia - 150, ia, ib, ib + 150, s[-1]], [0, 0, 1, 1, 0, 0])[:, None]      # (the hand-drawn stretch and its joins smoother than the real bends)
    P = np.c_[_soft(P[:, 0], 9 / step, mode='nearest'), _soft(P[:, 1], 9 / step, mode='nearest')] * (1 - w) + np.c_[_soft(P[:, 0], 55 / step, mode='nearest'), _soft(P[:, 1], 55 / step, mode='nearest')] * w
    zr = np.interp(u, np.r_[s[:a.sum()], s[a.sum() + len(out):]], np.r_[_R[a, 2], _R[b, 2]]); k = np.array(PROFILE); zh = np.interp(u / 1000, k[:, 0], k[:, 1]); z = np.where((u > k[0, 0] * 1000) & (u < ib), zh, zr); z = _soft(z, 60 / step, mode='nearest')
    e = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; v = np.arange(0, e[-1], step); return np.interp(v, e, P[:, 0]), np.interp(v, e, P[:, 1]), np.interp(v, e, z)


# the fjords by hand (the survey's tiles have steps of 64 m along every shore): rings of open water
FJORDS = {
    'Arnarfjörður': [(-150, -70), (-330, -185), (-620, -205), (-1000, -110), (-1250, 40), (-1500, 150), (-2000, 300), (-2500, 400), (-3000, 440), (-3700, 480), (-4400, 480), (-6000, -300), (-7900, -950), (-12000, -700), (-12000, 3400), (-8000, 2800), (-4500, 2900), (-3300, 3200), (-2000, 4000), (-1000, 4900), (100, 5200), (900, 4900), (1300, 4500), (800, 4150), (0, 3900), (-700, 3300), (-1100, 2700), (-1240, 2100), (-1130, 1790), (-900, 1450), (-560, 1190), (-300, 1010), (-165, 780), (-110, 520), (-120, 260), (-105, 60)],
    'Geirþjófsfjörður': [(-1350, -3830), (-1900, -3730), (-3000, -3650), (-5000, -3560), (-8000, -3450), (-12000, -3250), (-12000, -4800), (-8000, -4520), (-6000, -4310), (-4000, -4080), (-2600, -3950), (-1700, -3900)],
    'Vatnsfjörður': [(1480, -14600), (1700, -14060), (1960, -13760), (2150, -13400), (2400, -13000), (2700, -12650), (3300, -12300), (3650, -12500), (3900, -13500), (4300, -15000), (5000, -17000), (6500, -19500), (7600, -23000), (-600, -23000), (200, -18500), (900, -15900)]}
# still water: metre of the ride where it lies abreast, side, metres from the road to its middle, half length along the road, half width, how far below the road
TARNS = [('Þverdalsvatn', 5950, -1, 128, 185, 108, 1.7), ('Þverdalsvatn litla', 5950, 1, 60, 66, 38, 1.7), ('Seljadalsvatn', 9250, -1, 118, 120, 78, 2.2), ('Heiðartjörn', 12700, -1, 124, 260, 98, 1.6), ('Skarðstjörn', 14640, 1, 66, 74, 42, 1.4), ('Afréttarvatn', 17480, -1, 168, 290, 142, 1.8)]
# the waterfall: its lip in the wall, the way its water runs (compass), and its line [metres on from the lip, height, half the water's width]
FALL = dict(lip=(350., -415.), bearing=322.6, high=214.)
LINE = [[0, 214, 30], [7, 192, 37], [21, 163, 46], [38, 128, 57], [56, 94, 67], [83, 51.5, 78]]
# below it the river Dynjandisá comes down to the shore in five smaller falls: x, y, half width, height; a drop between two near points is a fall
RIVER = [(275, -317, 34, 49.5), (236, -266, 17, 48.6), (232, -261, 17, 39), (196, -222, 13, 38.2), (190, -217, 13, 29.6), (150, -193, 15, 28.8), (144, -190, 15, 21.5), (92, -170, 12, 20.8), (86, -168, 12, 13.6), (30, -150, 15, 12.8), (24, -148, 15, 6.4), (-60, -122, 14, 4.6), (-120, -100, 20, 1.2), (-190, -84, 34, .1)]
# level ground: metre, side (−1 left), metres from the road, radius
SEATS = [(120, -1, 27, 20), (300, -1, 25, 14), (630, -1, 19, 11), (1010, 1, 46, 24), (4700, 1, 38, 20, -2.6), (4800, 1, 31, 10, -1.8), (7600, 1, 27, 13), (10250, 1, 19, 11), (17240, -1, 30, 10), (20900, -1, 30, 16), (22320, 1, 24, 14)]
# brooks down the hillsides: metre, side, metres from the road to the foot, width, metres they come down; those near the road have a niche of bare rock cut for them (half its width)
CASCADES = [(1950, -1, 33, 8, 44), (2380, -1, 88, 7, 60), (3080, -1, 36, 11, 62), (3420, -1, 105, 8, 70), (3720, -1, 32, 8, 40), (19080, 1, 95, 8, 80), (19380, 1, 35, 11, 90), (19620, 1, 110, 7, 80), (19830, 1, 31, 8, 60), (20160, 1, 70, 7, 60)]
NICHES = {1950: 15, 3080: 21, 3720: 14, 19380: 19, 19830: 13}
