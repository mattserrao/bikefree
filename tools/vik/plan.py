"""The ride's own geography, by hand, on the squeezed map (squeeze.py): x, y in metres east and north of Vík's beach. Everything else in this folder is built from this file.
The owner, 25 Dec 2026: about 20 km, the sights larger and closer, sun between dark showers, the road behind a waterfall. The pass over Reynisfjall and the way down to the sea stay as they were (pass.json)."""
import json, math, os
import numpy as np
from scipy.ndimage import gaussian_filter1d as _soft
HERE = os.path.dirname(os.path.abspath(__file__))

# straight at Skógafoss, along the old sea cliffs, in behind a fall, past the glacier, over the black sands, round Pétursey, along the shore under Dyrhólaey ... pass.json ... through Vík and down to its beach
ROAD = [(-13548, 8290), (-13545, 8480), (-13540, 8660), (-13522, 8800), (-13440, 8893), (-13290, 8925), (-13000, 8890), (-12700, 8815), (-12420, 8765), (-12200, 8775), (-12070, 8822), (-11960, 8842), (-11850, 8818), (-11730, 8745), (-11500, 8590), (-11200, 8420), (-10850, 8240), (-10480, 8060), (-10120, 7830), (-9800, 7520),
        (-9510, 7140), (-9240, 6740), (-8980, 6330), (-8690, 5960), (-8340, 5750), (-7960, 5680), (-7600, 5480), (-7390, 5130), (-7230, 4730), (-6960, 4290), (-6620, 3870), (-6250, 3540), (-5850, 3350), (-5400, 3290), (-4950, 3320), (-4500, 3470), (-4110, 3720), (-3800, 3960)]
TOWN = [(0, 252), (290, 222), (520, 205), (640, 150), (672, 40), (640, -75), (600, -165)]
# the road's height up to the pass: kilometre, metres (nowhere steeper than about 4 %)
PROFILE = [(0, 23), (.55, 25), (.95, 28), (1.5, 33), (2.1, 41), (2.5, 46), (3.0, 40), (3.8, 34), (4.6, 41), (5.1, 38), (5.8, 30), (6.6, 27), (7.3, 31), (7.8, 39), (8.5, 33), (9.2, 24), (10.0, 13), (10.6, 8.6), (12.0, 7.4), (12.6, 13), (13.0, 23), (13.25, 27.6), (13.5, 27.7)]
TOWN_M = [(0, 1), (180, .62), (420, .30), (700, .22), (900, .10), (1300, 0)]; SHORE_M = 5.2      # (how the way through Vík comes down: metres on from the end of pass.json, share of the height left over the finish)


def _curve(ROAD):
    P = np.array(ROAD, float); out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 60, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])


def _even(P, step):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; u = np.arange(0, s[-1], step); return np.stack([np.interp(u, s, P[:, i]) for i in range(P.shape[1])], 1)


def parts():
    """metres of the ride at which the old road begins and ends"""
    x, y, _ = road(5.); K = np.array(json.load(open(os.path.join(HERE, 'pass.json')))['rows']); f = lambda p: float(np.argmin(np.hypot(x - p[0], y - p[1]))) * 5; return f(K[8]), f(K[-4])


def road(step=5.):
    """x, y, z of the road every `step` metres; over the pass exactly the old one"""
    K = np.array(json.load(open(os.path.join(HERE, 'pass.json')))['rows']); a = _curve(ROAD + [tuple(K[0, :2]), tuple(K[2, :2])])[:-61]; b = _curve([tuple(K[-3, :2]), tuple(K[-1, :2])] + TOWN)[61:]
    P = np.r_[np.c_[a, a[:, 0] * 0], K[1:-1] * [1, 1, 0] + [0, 0, 1], np.c_[b, b[:, 0] * 0 + 2]]; P = _even(P, 2.5); n = P[:, 2]; Q = np.c_[_soft(P[:, 0], 14, mode='nearest'), _soft(P[:, 1], 14, mode='nearest')]; i0, i1 = np.argmax(n >= 1), np.argmax(n > 1.001)
    i = np.arange(len(P)); w = np.clip(np.minimum(i - i0, i1 - i) / 40, 0, 1); w = np.where((i > i0) & (i < i1), w * w * (3 - 2 * w), 0)[:, None]; P = Q * (1 - w) + P[:, :2] * w; s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; k = np.array(PROFILE); sa, sb = s[i0], s[i1]
    z = np.interp(s, k[:, 0] * 1000, k[:, 1]); kd = np.r_[0, np.cumsum(np.hypot(*np.diff(K[:, :2], axis=0).T))]; z = np.where(s > sa, np.interp(s - sa, kd, K[:, 2]), z); t = np.array(TOWN_M); zb = K[-1, 2]; z = np.where(s > sb, SHORE_M + (zb - SHORE_M) * np.interp(s - sb, t[:, 0], t[:, 1]), z)
    zz = _soft(z, 80 / 2.5, mode='nearest'); far = np.minimum(np.abs(s - sa), np.abs(s - sb)); keep = ((s > sa) & (s < sb)) * np.clip(far / 260, 0, 1); z = zz * (1 - keep) + z * keep; return tuple(_even(np.c_[P, z], step).T)


# ---------------------------------------------------------------------------------- the land
FOSS = dict(at=(-13513., 9085.), foot=25.2, top=117.0)      # Skógafoss: the middle of its foot; it falls to the south
# the foot of the old sea cliffs, from the west to the glacier and on beyond it: x, y, how high they stand over the plain
CLIFFS = [[(-17500, 9500, 60), (-16600, 9250, 80), (-15700, 9080, 95), (-15300, 9040, 104), (-14900, 8960, 100), (-14550, 9010, 84), (-14250, 8965, 92), (-13880, 8995, 88), (-13680, 9022, 88), (-13608, 9054, 89), (-13562, 9088, 90), (-13513, 9099, 91), (-13464, 9088, 90), (-13420, 9052, 89), (-13350, 9018, 88), (-13180, 8996, 86), (-12950, 8985, 90), (-12700, 8935, 84), (-12470, 8885, 78), (-12280, 8850, 66), (-12130, 8858, 56), (-11960, 8872, 52), (-11800, 8868, 60),
            (-11610, 8800, 82), (-11330, 8620, 96), (-11060, 8510, 104), (-10800, 8420, 100), (-10620, 8400, 96), (-10540, 8500, 110), (-10500, 8800, 150), (-10420, 9500, 260)],
          [(-9560, 9500, 280), (-9500, 8850, 190), (-9440, 8450, 130), (-9250, 8080, 96), (-8950, 7700, 84), (-8550, 7380, 80), (-8050, 7120, 90), (-7450, 6900, 100), (-6900, 6600, 90), (-6500, 6100, 90)]]
SEAWALL = [(-3330, 3010, 0), (-3230, 2820, 70), (-3130, 2400, 150), (-3040, 1700, 190), (-2900, 900, 215), (-2580, -100, 230), (-2290, -1000, 200), (-2000, -1500, 150)]      # Reynisfjall's cliffs over the bay
# little stacks off the shore road: x, y, radius, height
SKERRIES = [(-4700, 3095, 13, 34), (-4640, 3060, 8, 20), (-4500, 3140, 10, 25), (-4030, 3300, 15, 40), (-3990, 3250, 8, 19)]
# Sólheimajökull's tongue: x, y, half width, height of the ice
TONGUES = {'Sólheimajökull': [(-7900, 12300, 460, 1040), (-8500, 11200, 440, 780), (-9050, 10200, 420, 500), (-9500, 9450, 420, 330), (-9850, 8880, 390, 215), (-10060, 8500, 310, 140), (-10160, 8280, 215, 98), (-10200, 8130, 120, 66)]}
TONGUE_FOOT = 37.
# the shore, from the south-west; the land lies to its left. The bay between Dyrhólaey and Reynisfjall is wider than in life, so that the road runs beside it
COAST = [(-40000, 14500), (-18000, 7300), (-15000, 6550), (-12600, 5800), (-11200, 5050), (-10100, 4500), (-9100, 4030), (-8200, 3700), (-7400, 3480), (-6800, 3330), (-6300, 3235), (-5900, 3185), (-5450, 3165), (-5000, 3200), (-4560, 3330), (-4180, 3540), (-3780, 3640), (-3420, 3420), (-3180, 2950), (-3060, 2400), (-2960, 1700), (-2820, 900), (-2500, -100), (-2200, -1100), (-1700, -1800), (-1200, -1750), (-900, -1050), (-650, -560), (-300, -330), (150, -262), (700, -262), (1400, -240), (3000, -160), (9000, -300), (40000, -2500)]
PETURSEY = (-8150., 5165., 248., 420., 320.)      # x, y, how high over the plain, half its length, half its width
# Dyrhólaey, out in the bay on a spit of its own: x, y, half its width, how high; its great arch goes on from the last point to the west (kit.py)
CAPE = [(-5085, 3205, 34, 6), (-5120, 3110, 52, 26), (-5190, 2960, 84, 66), (-5270, 2800, 112, 92), (-5345, 2650, 112, 100), (-5385, 2545, 86, 98)]
ARCH = dict(at=(-5420., 2560.), turn=8.)
STACKS = dict(at=(300., -880.), turn=-14.)      # Reynisdrangar, larger than life, off the beach of Vík
CHURCH = (622., 352., 27., 88.)      # the church's hill: x, y, height over the town, radius
BASALT = [(-5640, 3408, 0), (-5590, 3385, 16), (-5500, 3352, 27), (-5380, 3338, 31), (-5240, 3339, 30), (-5120, 3350, 25), (-5040, 3372, 14), (-4990, 3392, 0)]      # the columns beside the shore road: x, y of their foot, how high
# how far out the land lies level with the road, left and right: kilometre, metres left, metres right
LEVEL = [(0, 1700, 700), (.55, 1700, 700), (.8, 300, 800), (2, 200, 700), (3, 300, 700), (4, 300, 700), (4.6, 420, 700), (6, 700, 900), (7.0, 500, 420), (7.6, 500, 130), (8.3, 600, 150), (9, 420, 600), (10, 260, 500), (11, 90, 200), (11.8, 90, 200), (12.4, 120, 200), (13.2, 60, 90)]
# rivers: the line down the middle of the bed [x, y, half its width]; None is the bridge, at that metre of this file's road
RIVERS = {
    'Skógá': dict(at=None, bed=[(-13513, 9050, 15, 24.2), (-13528, 8990, 13, 24.0), (-13580, 8920, 11, 23.6), (-13616, 8820, 10, 23.1), (-13632, 8680, 10, 22.4), (-13640, 8500, 11, 21.4), (-13662, 8250, 13, 20.2), (-13760, 7950, 16, 19), (-13900, 7400, 18, 12), (-14100, 6700, 20, 3), (-14200, 6350, 22, .3)]),
    'Kverná': dict(at=None, bed=[(-11946, 8826, 12, 35.9), (-11940, 8800, 11, 35.6), (-11925, 8740, 9, 35.0), (-11900, 8640, 9, 34.2), (-11890, 8480, 10, 33.0), (-11930, 8200, 12, 31), (-12000, 7800, 14, 27), (-12080, 7200, 16, 18), (-12150, 6500, 18, 8), (-12180, 5900, 20, .4)]),
    'Jökulsá': dict(at=5568, line=[(-10090, 8060, 34), (-9900, 7930, 60), (-9620, 7690, 80), (-9420, 7300, 100), (-9330, 7030, 74), None, (-9330, 6640, 95), (-9480, 6200, 130), (-9640, 5600, 140), (-9700, 4900, 120), (-9650, 4300, 90)]),
}
BED = 3.2
BROOKS = [(-14560, 2.2), (-13040, 1.8), (-11560, 2.6), (-11170, 1.6), (-10870, 3.0)]      # thin falls down the old sea cliffs: x, half their width
BEHIND = (2030, 2205)      # where the road runs in behind the fall, by the ride's metres
FALL2 = 2122
