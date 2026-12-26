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
_a = math.radians(133); _p = W.xy(20350); HOTEL = {'xy': (_p[0] + 122 * math.sin(_a), _p[1] + 122 * math.cos(_a)), 'faces': 313.}
WOOD = (15450, 18560)      # (the cloud forest)
WALLS, TIPS = (2060, 3170), (2222, 2424, 2662, 2862, 3102)      # (the stack of bends above the falls: every leg on a coped wall)
OPEN = (8360, 8830)      # (where the valley lies open below the road)
