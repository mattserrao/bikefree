"""What is shaped by hand on this road, in one place: the wall Ramboda's falls come down, the railway with its viaduct, the factory's spur, the garden at the finish, the woods. x east, y north of the start, metres; metres ridden (m), + right / − left of the road."""
import math
import numpy as np
from . import way as W
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
# the falls: the middle of the lip, the compass way the water runs; [metres on from the lip, height, half the water's width]
FALL = {'foot': (-311.4, -1251.5), 'bearing': 30., 'back': 44.}
LINE = [[0, 1236, 13], [4, 1214, 15.5], [11, 1187, 20], [19, 1157, 25], [30, 1125, 31], [44, 1097.5, 37]]
_b = math.radians(FALL['bearing']); UX, UY = math.sin(_b), math.cos(_b); LIP = (FALL['foot'][0] - UX * FALL['back'], FALL['foot'][1] - UY * FALL['back']); POOL = 1097.
def fall_uv(x, y): dx, dy = np.asarray(x) - LIP[0], np.asarray(y) - LIP[1]; return dx * UX + dy * UY, dx * UY - dy * UX      # (on from the lip as the water runs, to its right)
def fall_xy(s, u): return LIP[0] + UX * s + UY * u, LIP[1] + UY * s - UX * u


# the railway: beside the road on its lower side, then straight over the head of the valley the road goes round
RAIL_LAT, RAIL_M = 16.5, (7726, 8290)
VIADUCT = [(-7, 0), (45, -1), (92, 0), (140, 5), (184, 18), (226, 42), (262, 78), (288, 122), (303, 172), (309, 226), (308, 280), (300, 334), (286, 386)]      # (set out from the last point beside the road: along its heading there, to the right)


def rail():
    """The line every 6 m: [x, y, height], and the metre of the line where the viaduct begins and ends."""
    from scipy.interpolate import CubicSpline
    P = [W.xy(m, RAIL_LAT) for m in range(RAIL_M[0], RAIL_M[1] + 1, 24)]; o = P[-1]; a = math.radians(W.head(RAIL_M[1])); fx, fy = math.sin(a), math.cos(a); P += [(o[0] + fx * u + fy * v, o[1] + fy * u - fx * v) for u, v in VIADUCT[1:]]
    P = np.array(P); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; c = CubicSpline(d, P); q = c(np.arange(0, d[-1], 1.)); k = np.ones(31) / 31; f = np.pad(q, ((15, 15), (0, 0)), mode='reflect', reflect_type='odd'); q = np.c_[np.convolve(f[:, 0], k, 'valid'), np.convolve(f[:, 1], k, 'valid')]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.arange(0, s[-1], 6.); X, Y = np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1]); s0 = float(np.interp(d[(RAIL_M[1] - RAIL_M[0]) // 24], np.arange(len(s)), s))
    r, m, lat, h = W.near(X, Y); z = np.where(t < s0, h - 1.5, 0); e0 = float(np.interp(s0, t, h)) - 1.5; z = np.where(t >= s0, e0 + .030 * (t - s0), z); g = np.ones(9) / 9; z = np.convolve(np.pad(z, 4, mode='edge'), g, 'valid'); return np.c_[X, Y, z], t, s0
RAIL, RAIL_S, OVER = rail(); BRIDGE = (OVER + 6, OVER + 306)      # (the arches, metres along the line)
BRIDGE_MID = [round(float(np.interp(sum(BRIDGE) / 2, RAIL_S, RAIL[:, k])), 2) for k in range(3)]
# the factory on its spur: the middle, the compass way of its long side, half its pad
FACTORY = {'xy': W.xy(9260, -120), 'along': 30., 'half': (45, 14), 'y': 1542.2}
# the hotel at the end of the garden
_a = math.radians(133); _p = W.xy(20350); HOTEL = {'xy': (_p[0] + 122 * math.sin(_a), _p[1] + 122 * math.cos(_a)), 'faces': 323.}
WOOD = (15450, 18560)      # (the cloud forest)
WALLS, TIPS = (2060, 3170), (2222, 2424, 2662, 2862, 3102)      # (the stack of bends above the falls: every leg on a coped wall)
OPEN = (8360, 8830)      # (where the valley lies open below the road)
# houses by the road: model, metre, side, metres from the road's middle to its front; each gets a level seat in the ground
HOMES = [('sl_shop', 24, 'left', 13), ('sl_house', 40, 'left', 13), ('sl_house2', 72, 'right', 13), ('sl_row', 92, 'left', 13), ('sl_row2', 98, 'left', 13), ('sl_shop', 112, 'right', 13), ('sl_house2', 150, 'left', 13), ('sl_house', 190, 'right', 13), ('sl_small', 214, 'left', 13), ('sl_bungalow', 252, 'right', 17), ('sl_house', 300, 'left', 13), ('sl_small', 356, 'right', 13), ('sl_bungalow', 420, 'left', 17),
         ('sl_shop', 3352, 'left', 13), ('sl_house', 3384, 'left', 13), ('sl_house2', 3420, 'left', 13), ('sl_small', 3458, 'left', 14), ('sl_lines', 4460, 'left', 20), ('sl_house', 4500, 'left', 14), ('sl_lines', 5900, 'left', 20), ('sl_small', 5940, 'left', 14), ('sl_lines', 6880, 'left', 17), ('sl_shop', 9730, 'left', 13), ('sl_lines', 9775, 'left', 20), ('sl_house2', 10560, 'left', 14), ('sl_house', 10592, 'left', 14),
         ('sl_bungalow', 12330, 'right', 30), ('sl_lines', 13640, 'left', 20), ('sl_small', 13690, 'left', 14), ('sl_lines', 13730, 'left', 20), ('sl_house', 14460, 'left', 14), ('sl_shop', 15120, 'right', 13), ('sl_house2', 15210, 'left', 14)]
SHEDS = [(1960, 'left', 13), (5690, 'right', 13), (7020, 'left', 13), (11240, 'left', 13), (13300, 'right', 13), (14820, 'right', 13)]
TEASHOPS = [(180, 'left'), (1215, 'left'), (3490, 'left'), (6340, 'left'), (9860, 'left'), (12480, 'left'), (15160, 'right')]
LORRIES = [(960, 'right', 180), (5735, 'right', 180), (8990, 'right', 180), (9560, 'left', 0), (11275, 'left', 0), (14560, 'left', 0)]
STANDING = [(m, 8 if sd == 'right' else -8) for m, sd in ((3400, 'left'), (6362, 'left'), (6410, 'left'), (6430, 'left'), (9900, 'left'), (10610, 'left'), (10630, 'left'), (4420, 'left'), (12500, 'left'), (13100, 'right'), (13980, 'left'), (1192, 'left'), (3330, 'left'), (6880, 'left'))] + [(10286, 27), (10280, 20), (10294, 34)] + [(m, l) for m in range(9330, 9530, 10) for l in (-8, 8)]      # (tuk-tuks, stalls, buses, shelters, the school’s children: no bushes where they stand)
POT = (11990, 'right', 19)      # (the teapot)
TOWN = [('sl_bungalow', 18700, 'left', 21), ('sl_house2', 18780, 'right', 14), ('sl_tudor', 18860, 'left', 19), ('sl_bungalow', 18940, 'right', 21), ('sl_tudor', 19060, 'right', 19), ('sl_house2', 19130, 'left', 14), ('sl_bungalow', 19220, 'left', 21), ('sl_house', 19280, 'right', 14),
        ('sl_house2', 19330, 'right', 14), ('sl_house', 19350, 'left', 14), ('sl_tudor', 19420, 'left', 19), ('sl_bungalow', 19520, 'right', 21), ('sl_house', 19580, 'right', 14), ('sl_house2', 19600, 'left', 14), ('sl_bungalow', 19640, 'left', 21), ('sl_tudor', 19680, 'right', 19),
        ('sl_bungalow', 19735, 'right', 21), ('sl_church', 19770, 'left', 26), ('sl_shop2', 19790, 'right', 14), ('sl_shop', 19830, 'right', 14), ('sl_tudor', 19860, 'left', 19), ('sl_row', 19880, 'right', 14), ('sl_row2', 19886, 'right', 14), ('sl_row', 19894, 'right', 14),
        ('sl_row2', 19902, 'right', 14), ('sl_row2', 19918, 'left', 14), ('sl_shop2', 19922, 'right', 14), ('sl_row', 19926, 'left', 14), ('sl_shop2', 19934, 'left', 14), ('sl_shop', 19946, 'right', 14), ('sl_shop', 19960, 'left', 14), ('sl_tudor', 19990, 'right', 19),
        ('sl_row', 20020, 'left', 14), ('sl_row2', 20027, 'left', 14), ('sl_row', 20034, 'left', 14), ('sl_shop', 20034, 'right', 14), ('sl_shop2', 20050, 'left', 14), ('sl_shop2', 20060, 'right', 14), ('sl_row', 20082, 'right', 14), ('sl_row2', 20089, 'right', 14),
        ('sl_row', 20090, 'left', 14), ('sl_row2', 20096, 'left', 14), ('sl_shop', 20108, 'left', 14), ('sl_shop', 20120, 'right', 14), ('sl_house2', 20140, 'left', 14), ('sl_house2', 20150, 'right', 14), ('sl_tudor', 20170, 'left', 19), ('sl_tudor', 20200, 'right', 19),
        ('sl_hotel', 20230, 'left', 24), ('sl_tudor', 20262, 'left', 19)]
_W = {'sl_shop': (9, 9), 'sl_house': (9, 7), 'sl_shop2': (8, 9), 'sl_row': (5.6, 9), 'sl_row2': (5.6, 9), 'sl_house2': (8, 8), 'sl_small': (6.5, 6), 'sl_bungalow': (17, 12), 'sl_lines': (25, 7.5), 'sl_tudor': (14, 10.5), 'sl_church': (11, 20), 'sl_hotel': (25, 12)}
# level seats: metre, metres right (− left), half along, half across
SEATS = [(m, (o + _W[a][1] / 2) * (1 if sd == 'right' else -1), _W[a][0] / 2 + 5.5, _W[a][1] / 2 + 5.5) for a, m, sd, o in HOMES + TOWN] + [(m, l * (1 if sd == 'right' else -1), 6.4, 5) for m, sd, l in SHEDS] + [(m, 10.5 * (1 if sd == 'right' else -1), 7, 5.6) for m, sd in TEASHOPS] + [(m, 8 * (1 if sd == 'right' else -1), 6.5, 3.2) for m, sd, _ in LORRIES] + [(POT[0], POT[2], 9, 8), (12330, 19, 26, 14), *[(m, -13.5, 5, 2.4) for m in (4446, 9762, 13744)], (3400, -9, 60, 3), (1192, -9, 4, 3.4), (3330, -9, 4, 3.4), (130, 9, 8, 3.6)]
# brooks that come down to the road over a step of rock: metre, side, metres off to the foot, how high
BROOKS = [(5480, 1, 15, 14), (7160, -1, 15, 13.5), (14600, -1, 15, 13)]
