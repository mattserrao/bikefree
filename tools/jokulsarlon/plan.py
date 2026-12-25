"""The ride's own geography, by hand, on the squeezed map (squeeze.py): x, y in metres east and north of the lagoon's bridge. Everything else in this folder is built from this file.
The owner, 25 Dec 2026: a shorter ride, the glaciers and the sea close to the road, a berg that turns over, a tunnel of blue ice."""
import math
import numpy as np
from scipy.ndimage import gaussian_filter1d as _soft

# the road: Hof, the foot of the mountains, through the tip of Kvíárjökull, the shore of Fjallsárlón, the bare plain, the lagoon's south shore, the bridge, up the lagoon's east shore
ROAD = [(-13000, -10620), (-12740, -10330), (-12460, -10020), (-12150, -9750), (-11700, -9540), (-11150, -9330), (-10600, -9110), (-10100, -8830), (-9720, -8500), (-9300, -8290), (-8860, -8090), (-8480, -7880), (-8230, -7640), (-8090, -7370),
        (-7990, -7080), (-7890, -6700), (-7830, -6260), (-7760, -5820), (-7580, -5430), (-7260, -5040), (-6900, -4640), (-6560, -4240), (-6260, -3800), (-6060, -3340), (-5930, -2860), (-5890, -2380), (-5840, -1930), (-5640, -1540), (-5280, -1270), (-4820, -1130), (-4360, -1010), (-3920, -830),
        (-3480, -610), (-3020, -440), (-2500, -345), (-2000, -300), (-1500, -250), (-1000, -170), (-560, -60), (-200, 60), (60, 145), (290, 260), (455, 450), (545, 690), (590, 960), (600, 1130)]
# the road's height: kilometre, metres (no steeper than about 4 %)
PROFILE = [(0, 38), (.9, 34), (1.8, 26), (2.55, 19.5), (3.3, 25), (4.2, 30), (4.9, 25), (5.55, 14), (6.2, 13), (6.7, 16), (7.35, 24), (8.1, 18), (8.9, 13), (9.8, 11.5), (10.6, 12), (11.3, 11.5), (12.3, 11.5), (13.0, 13), (13.8, 21), (14.5, 17), (15.2, 21), (15.75, 24), (16.35, 11), (16.8, 6.2), (17.3, 5.4), (18.05, 5.7), (18.38, 8.6), (18.60, 8.6), (18.95, 5.3), (19.3, 5.0), (20.5, 5.0)]


def road(step=5.):
    """x, y, z of the road every `step` metres"""
    P = np.array(ROAD, float); out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 60, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    P = np.array(out + [P[-1]])
    for _ in range(2):
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.arange(0, s[-1], step); P = np.c_[np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])]; P = np.c_[_soft(P[:, 0], 40 / step, mode='nearest'), _soft(P[:, 1], 40 / step, mode='nearest')]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; k = np.array(PROFILE); z = _soft(np.interp(s, k[:, 0] * 1000, k[:, 1]), 90 / step, mode='nearest'); return P[:, 0], P[:, 1], z


# the glaciers' tongues: down the middle [x, y, half width, height of the ice's surface], from high in the valley to the snout
TONGUES = {
    'Kvíárjökull': [(-12900, -5150, 330, 1010), (-12050, -5560, 330, 700), (-11300, -5950, 360, 470), (-10600, -6350, 400, 310), (-9900, -6720, 430, 205), (-9250, -6980, 430, 140), (-8700, -7130, 330, 98), (-8280, -7220, 205, 66), (-7960, -7270, 118, 46), (-7770, -7300, 70, 30)],
    'Fjallsjökull': [(-11700, -300, 500, 900), (-10900, -900, 540, 640), (-10050, -1500, 640, 420), (-9200, -1850, 720, 260), (-8450, -2050, 800, 150), (-7800, -2130, 860, 84), (-7150, -2120, 900, 74), (-6500, -2080, 880, 60)],
    'Breiðamerkurjökull': [(-6600, 5600, 2500, 430), (-5700, 4300, 2500, 300), (-4900, 3100, 2400, 190), (-4250, 2050, 2200, 112), (-3760, 1200, 2050, 76), (-3380, 560, 1950, 58)],
}
BRIDGE = (18395, 18565)      # the lagoon's bridge, its two ends by this file's line
# the shore of the Atlantic, from the south-west; the land lies to its left
COAST = [(-30000, -16500), (-14000, -13300), (-12000, -12000), (-10500, -10500), (-9000, -9150), (-7850, -8230), (-6950, -7200), (-6150, -5850), (-5250, -4300), (-4250, -2850), (-3150, -1620), (-2100, -800), (-1300, -440), (-600, -215), (60, -45), (430, 85), (700, 300), (900, 580), (1140, 870), (1900, 1500), (3600, 3000), (12000, 10300)]
# how far out the land lies level with the road, left and right: kilometre, metres left, metres right
LEVEL = [(0, 70, 420), (1.0, 70, 420), (1.9, 160, 500), (3.0, 420, 600), (4.6, 300, 600), (5.5, 130, 500), (6.6, 150, 500), (7.4, 260, 600), (8.4, 520, 700), (10.0, 620, 800), (12.0, 700, 800), (13.0, 900, 800), (20, 1300, 700)]
FJALLS, LAGOON = 9.0, 1.8      # the two lagoons' levels
# the rivers of melted ice: down the middle [x, y, half the bed's width]; each crosses the road at its bridge (metre of the ride by this file's own line)
RIVERS = {
    'Stigá': dict(at=2560, line=[(-11980, -8700, 14), (-11760, -8900, 34), (-11480, -9080, 52), None, (-10960, -9640, 80), (-10760, -10040, 110), (-10620, -10500, 90)]),
    'Hrútá': dict(at=8980, line=[(-8260, -4060, 16), (-8060, -4260, 60), (-7760, -4500, 105), (-7380, -4700, 85), None, (-6760, -5100, 120), (-6420, -5420, 170), (-6050, -5700, 130)]),
    'Fjallsá': dict(at=10560, line=[(-6420, -3440, 26), (-6300, -3480, 24), None, (-5820, -3860, 60), (-5480, -4120, 100), (-5150, -4300, 80)]),
}
RIVERS['Svartá'] = dict(at=4190, half=8, gap=9, bed=2.1, line=[(-9488.0, -8274, 9), (-9491, -8294, 9), (-9497, -8335, 8), None, (-9508, -8425, 10), (-9520, -8540, 16), (-9530, -8680, 28), (-9560, -8900, 40)])      # the stream from the black fall
# the black fall: a spur of the mountain that comes down to the road, a wall of basalt on its end; the middle of the wall's foot, the way it looks (east, north), its height, half its width
FALL = dict(at=(-9487.6, -8269.8), look=(-.1508, -.9886), highM=26, halfM=50)
BED = 3.4      # how far under the road a river's bed lies at its bridge
CAVE = (5921, 6219)      # the vault of ice through Kvíárjökull's tip, its two mouths by the ride's metres (land.py says where the ice begins and ends on the road)
