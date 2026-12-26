"""The ride's own geography, by hand: x, y in metres east and north of Yaiza's church square. Everything else in this folder is built from this file. [timanfaya treatment, 25 Dec 2026]
The owner, 25 Dec 2026: about 20 km, one way, from white Yaiza through La Geria, the frozen lava, the craters, a lava tunnel and El Golfo to a huge eruption at the Fire Mountains; the river of lava 10–15 m from the road; about 330 m of climbing."""
import math, os
import numpy as np
from scipy.ndimage import gaussian_filter1d as _soft
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 28.9555, -13.7649
KY = 6378137 * math.pi / 180; KX = KY * math.cos(math.radians(LAT0))
def ll(x, y): return LAT0 + np.asarray(y, float) / KY, LON0 + np.asarray(x, float) / KX
def xy(lat, lon): return (np.asarray(lon, float) - LON0) * KX, (np.asarray(lat, float) - LAT0) * KY

ROAD = [(-250, 60), (250, -60), (900, -180), (1600, 60), (2150, 420), (2520, 900), (2600, 1480), (2330, 2000), (1780, 2330), (1100, 2480), (400, 2480), (-280, 2640), (-880, 3000), (-1430, 3450), (-2020, 3560), (-2580, 3300), (-3100, 2980), (-3700, 2800), (-4300, 2760), (-4850, 2540),
        (-5270, 2680), (-5420, 3150), (-5330, 3750), (-5080, 4330), (-4680, 4830), (-4170, 5090), (-3590, 5230), (-3000, 5350), (-2380, 5470), (-1760, 5640), (-1130, 5830), (-480, 6010), (170, 6290)]
# the road's height: kilometre, metres
PROFILE = [(0, 160), (.8, 170), (1.6, 190), (2.4, 197), (3.2, 214), (3.9, 226), (4.6, 236), (5.2, 226), (5.8, 218), (6.5, 226), (7.2, 217), (7.8, 224), (8.6, 239), (9.2, 246), (9.8, 228), (10.4, 204), (10.72, 187), (10.96, 185.5), (11.25, 170), (12.0, 113), (12.6, 66), (13.0, 38), (13.3, 25), (13.7, 17), (14.3, 14), (14.9, 18), (15.4, 30), (16.2, 62), (17.0, 96), (17.8, 132), (18.6, 168), (19.4, 206), (20.1, 241), (20.6, 252)]

BENDS = [(4950, 7300, 24, 430), (11300, 12850, 26, 470), (15300, 16900, 26, 520), (17500, 19700, 16, 440)]      # it winds: from, to, metres to each side, how long a bend is
_S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def road(step=5.):
    """x, y, z of the road every `step` metres"""
    P = np.array(ROAD, float); out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 60, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    P = np.array(out + [P[-1]])
    for _ in range(2):
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.arange(0, s[-1], step); P = np.c_[np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])]; P = np.c_[_soft(P[:, 0], 40 / step, mode='nearest'), _soft(P[:, 1], 40 / step, mode='nearest')]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; g = np.gradient(P, axis=0); g /= np.hypot(*g.T)[:, None]; o = sum(amp * np.sin((s - a) / wave * 2 * np.pi) * _S(a, a + 260, s) * _S(b, b - 260, s) for a, b, amp, wave in BENDS); P = P + np.c_[g[:, 1], -g[:, 0]] * o[:, None]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; k = np.array(PROFILE); z = _soft(np.interp(s, k[:, 0] * 1000, k[:, 1]), 90 / step, mode='nearest'); return P[:, 0], P[:, 1], z


# the cones: name, x, y, its height over the ground, how wide its foot is (radius), its crater's radius and depth, the side it is broken open to (compass degrees; None: whole), body colour, lip colour
CONES = [
    # where: x, y; or ('@', metre of the ride by this file's own line, metres right of it)
    ('Caldera del Fuego', 1080, 6930, 390, 830, 205, 190, 238, '#2a2322', '#7a2a18'),      # the one that burns
    ('Montaña Rajada', -330, 7090, 170, 400, 95, 50, None, '#5a2a1e', '#9a4a26'),
    ('Pico Partido', 1500, 5480, 190, 470, 120, 70, 300, '#3b2622', '#8a3a22'),
    ('Timanfaya', '@', 18600, -470, 118, 300, 85, 40, 'road', '#6a3020', '#b0562a'),
    ('Volcán del Cuervo', '@', 7780, 262, 86, 215, 82, 56, 'road', '#5a2c22', '#b45c2e'),
    ('Caldera Naranja', '@', 8120, -300, 104, 250, 80, 42, None, '#b0602c', '#d99448'),
    ('Caldera Roja', '@', 8640, 322, 124, 280, 118, 84, 'road', '#94391f', '#d06a30'),      # open towards the road: one looks in
    ('Caldera Negra', '@', 8960, -312, 112, 258, 88, 46, 340, '#2a2526', '#6a3a2c'),
    ('Montaña de los Camellos', '@', 9330, 330, 132, 285, 92, 50, None, '#8a3a24', '#c9763a'),
    ('Montaña Encantada', '@', 9650, -345, 112, 268, 84, 42, None, '#6e2f22', '#b4582c'),
    ('Montaña Colorada', '@', 9960, 305, 112, 262, 78, 36, None, '#a34c2a', '#d2803c'),
    ('Montaña Diama', 3330, 1130, 150, 420, 110, 60, 270, '#33292a', '#5a3a30'),
    ('Chupaderos', 1720, 1330, 104, 330, 90, 42, 90, '#2e2728', '#5c3c30'),
    ('Montaña de Uga', 1500, -760, 140, 420, 105, 50, None, '#4a3630', '#6a4a3a'),
    ('Tinasoria', 3060, 2560, 126, 380, 95, 44, 230, '#382c2b', '#6a4434'),
    ('Atalaya', -900, -900, 170, 520, 100, 36, None, '#54423a', '#6e5648'),
    ('Montaña Quemada', -3600, 5900, 96, 290, 80, 40, 150, '#3a2624', '#7a3c28'),
    ('Montaña de Halcones', '@', 17250, 400, 100, 270, 78, 38, None, '#50302a', '#8a4a30'),
    ('Pedro Perico', '@', 19350, 400, 92, 250, 74, 36, None, '#3c2622', '#80422a'),
]
FIRE = CONES[0]
VENT = (1030, 6900)      # where the fountains stand, inside the burning crater's broken side
# rivers of lava, downstream: x, y, half the bed's width. "road": they keep beside the road (metre of the ride by this file's own line, metres left, half width)
RIVER = dict(head=[(1010, 6887, 17), (840, 6780, 15), (660, 6680, 13), (460, 6570, 11), (300, 6480, 10)], road=[(20060, 30, 9), (19950, 21, 7.5), (19850, 16.5, 6), (19500, 16, 6), (19100, 17, 6.5), (18700, 18, 7), (18300, 16, 6), (17900, 17, 6.5), (17500, 19, 7), (17150, 24, 8), (16800, 46, 9)],
             tail=[(-3420, 5400, 10), (-3800, 5500, 11), (-4300, 5550, 12), (-4750, 5600, 13), (-5060, 5660, 15), (-5212, 5694, 18), (-5236, 5702, 19)])
ARM = dict(at=18480, half=9.5, line=[(18560, 17, 6), (18520, 13, 8), None, (18462, -17, 11), (18432, -23, 12), (18385, -25, 11), (18320, -27, 10), (18262, -33, 12), (18200, -50, 16), (18140, -85, 24)])      # the arm that runs under the road: metres of the ride and metres right
# the coast, from the south; the land lies to its right (east)
COAST = [(-9200, -9000), (-7600, -4200), (-6500, -1500), (-6000, 600), (-5760, 1700), (-5640, 2250), (-5560, 2620), (-5585, 2900), (-5590, 3150), (-5560, 3420), (-5490, 3700), (-5360, 4080), (-5240, 4330), (-5120, 4620), (-5030, 4900), (-5080, 5250), (-5200, 5700), (-5000, 6200), (-4500, 6900), (-3400, 7900), (-1600, 9000), (1400, 10500), (6000, 13500), (14000, 19000)]
LAGOON = dict(c=(-5492, 3215), half=(34, 118), level=1.6)      # El Golfo's green water, between the road and the black beach
TUNNEL = (10420, 11130)
SALT = dict(c=(-5111, 2423), head=275.7, half=(156, 128), level=61.0)      # the salt pans of Janubio, on a terrace over the sea, left of km 12.5 and below the road from km 11.6
LAKE = (10740, 10930)      # where the tunnel opens into a cavern with still water on the left
# the stretches of the ride by this file's own metres (way.py turns them into the app's)
YAIZA, GERIA, LAVA, CRATERS, GOLFO, ASH, FUEGO = (0, 1550), (1700, 4900), (4950, 7250), (7300, 10350), (12900, 14900), (15000, 17000), (17000, 20250)


def cones():
    """[(name, x, y, height, foot radius, crater radius, depth, open side in degrees or None, body, lip)] with every place worked out"""
    x, y, _ = road(); g = np.gradient(np.c_[x, y], axis=0); g /= np.hypot(*g.T)[:, None]; out = []
    for c in CONES:
        if c[1] == '@': i = int(c[2] / 5); c = (c[0], x[i] + g[i, 1] * c[3], y[i] - g[i, 0] * c[3], *c[4:8], (math.degrees(math.atan2(x[i] - x[i] - g[i, 1] * c[3], g[i, 0] * c[3])) % 360 if c[8] == 'road' else c[8]), *c[9:])
        out.append(c)
    return out
