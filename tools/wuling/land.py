"""The land as it is shaped by hand (ground.py) and what the rest of the scene has to know of it: where the tunnel's spur, the level places, the rock cuts, the open pass and the peaks in the cloud lie. Metres ridden; + right of the road, − left."""
import math
import numpy as np
from .way import WAY as W
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
TUNNEL = (3822, 3926)
# rock cuts, from, to, side, how high: everywhere else the bank beside the road is no steeper than a grassy slope
CUTS = [(560, 760, 1, 3.4), (1230, 1400, 1, 3.4), (5320, 5440, -1, 3.4), (6120, 6220, 1, 3.4), (3772, 3850, 1, 3.4), (3772, 3850, -1, 3.4), (3900, 3950, 1, 3.4), (3900, 3950, -1, 3.4), (7460, 7580, 1, 7), (8440, 8560, 1, 7), (10560, 10660, 1, 7), (13420, 13640, -1, 9)]
# small falls beside the road: metres, side. The bank stands back there in a bowl of rock
FALLS = [(1180, 1), (2410, 1), (3010, 1)]
# level places for what stands beside the road: metres along, metres right (− left), half along, half across, height over the road
PADS = [(44, 24, 20, 13, -.5), (150, 15, 18, 8, -.5), (3975, 14.5, 26, 9.5, -.5), (4030, 15, 30, 10, -.5), (3990, -13.5, 34, 7.5, -.5), (4080, 15, 34, 10, -.5), (4070, -12, 30, 7, -.5), (4185, 13, 14, 7, -.5), (3225, -12.5, 16, 6.5, -.5), (7066, 17, 20, 10, -.5), (8690, -13, 14, 6.5, -.5),
        (9205, 27, 34, 15, -.5), (9150, -14, 22, 8, -.5), (12350, -13.5, 16, 7, -.5), (12790, 26, 30, 15, -.5), (12830, -15, 24, 9, -.5), (14080, 15, 60, 9, -.5), (14050, -14, 50, 8, -.5), (1702, 13.5, 8, 5.5, .2), (1010, -13, 9, 7, -.5), (690, 14, 9, 6, -.5), (11436, -14, 9, 7, -.5), (12610, 24, 9, 9, 3.5), (2290, 14, 12, 7, .3), (6610, -13, 9, 7, -.4), (100, -11, 17, 6, -.5), (5905, 11, 8, 6, -.5), (10010, -12, 10, 5, -.5)]
SHIMEN = (11440, 12260)      # (the hillside of rhododendrons, left of the road, laid back so that it is seen from the saddle)
TEA = [(2030, 2350, 14, 100), (2040, 2340, -100, -14), (4140, 4330, -110, -14)]      # (tea gardens: from, to, and between how many metres right)
PASS = 14050      # (from here on the ground to the south-west falls away)
FAN = (192, 274)
LOOK = (236, 15, 19)      # (the place that looks over the cloud, from the end of the road: compass, metres off, how wide)
# peaks that stand in the cloud: (seen from metre, compass, km away, top, half width at the cloud, seed)
PEAKS = [(PASS, 214, 6.6, 3420, 2100, 1), (PASS, 232, 10.5, 4060, 3600, 2), (PASS, 266, 8.4, 3230, 2000, 3), (PASS, 200, 12.5, 3980, 3900, 4), (PASS, 281, 14.5, 4150, 4000, 5), (7080, 93, 10.5, 3400, 2500, 6), (7080, 79, 15.0, 4000, 3800, 7), (9900, 68, 12.0, 3650, 2900, 8)]


def noise(x, y, s, seed=0):
    """Value noise 0–1, the same everywhere for the same place."""
    x, y = np.asarray(x, float) / s + seed * 17.3, np.asarray(y, float) / s - seed * 9.1; i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    def H(a, b): q = (a * 374761393 + b * 668265263 + seed * 1442695041) & 0xffffffff; q = ((q ^ (q >> 13)) * 1274126177) & 0xffffffff; return ((q ^ (q >> 16)) & 0xffff) / 65535.
    return (H(i, j) * (1 - u) + H(i + 1, j) * u) * (1 - v) + (H(i, j + 1) * (1 - u) + H(i + 1, j + 1) * u) * v
ridged = lambda x, y, s, seed: 1 - np.abs(noise(x, y, s, seed) * 2 - 1)


def peaks(x, y):
    """The height of the peaks in the cloud at x, y (metres east and north of the start): each a crest with spurs running down from it, −1e9 where there is none        pure"""
    out = np.full(np.shape(x), -1e9)
    for m, brg, km, top, wide, seed in PEAKS:
        ox, oy = W.xy(m); a = math.radians(brg); cx, cy = ox + math.sin(a) * km * 1000, oy + math.cos(a) * km * 1000; dx, dy = x - cx, y - cy; t = a + math.pi / 2 + (seed * 1.7) % 1.1 - .55; u, v = dx * math.sin(t) + dy * math.cos(t), dx * math.cos(t) - dy * math.sin(t)      # (its crest lies about square to the look)
        th = np.arctan2(v, u); r = np.hypot(u / 1.45, v); spur = 1 + .20 * np.sin(th * 5 + seed) + .11 * np.sin(th * 9 + seed * 2.3); q = r / (wide * spur); h = top - (top - 2150) * (1 - np.sign(1 - q) * np.abs(1 - np.clip(q, 0, 1.25)) ** 1.75)
        crest = 330 * (ridged(u, v, 900, seed) - .62) * S(.75, .1, q) + 150 * (ridged(u, v, 380, seed + 9) - .6); out = np.maximum(out, np.where(q < 1.25, h + crest * S(1.2, .8, q), -1e9))
    return out
