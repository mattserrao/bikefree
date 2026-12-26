"""The ride's own geography, by hand, on the squeezed map (squeeze.py): x, y in metres east and north of the lodge on Bow Lake. Everything else in this folder is built from this file.
The owner, 26 Dec 2026: about 24.5 km; the road on a bank over Bow Lake with the glacier behind the water; a clear late-September morning; ice that breaks off the hanging glacier; the finish looks down on Peyto Lake."""
import math
import numpy as np
from scipy.ndimage import gaussian_filter1d as _soft

# the road: Lake Louise, Herbert Lake, up through the burn, the bench over Hector Lake, down to the gravel river, the elk meadow, under the Crowfoot, the bank over Bow Lake, the lodge, the high meadows, through the notch at Bow Summit
ROAD = [(10890, -13760), (10790, -13540), (10640, -13320), (10440, -13130), (10260, -12900), (10170, -12620), (10040, -12350), (9800, -12170), (9600, -11960), (9540, -11690), (9400, -11430), (9180, -11230), (9060, -10960), (9080, -10660), (8960, -10380), (8760, -10170), (8700, -9880), (8560, -9610), (8330, -9400), (8200, -9110), (8080, -8800),
        (7850, -8540), (7740, -8220), (7770, -7880), (7660, -7560), (7490, -7270), (7500, -6940), (7450, -6610), (7260, -6330), (7190, -6010), (7230, -5690), (7090, -5390), (6840, -5170), (6720, -4860), (6680, -4540), (6480, -4280), (6200, -4090), (5960, -3850), (5780, -3560), (5530, -3310), (5180, -3190), (4830, -3230), (4490, -3360), (4130, -3420), (3780, -3330), (3470, -3150), (3140, -3010), (2780, -2890),
        (2430, -2690), (2090, -2500), (1780, -2270), (1540, -1980), (1330, -1680), (1120, -1390), (900, -1090), (700, -790), (490, -500), (290, -230), (110, 40), (-110, 300), (-280, 600), (-330, 930), (-440, 1250), (-630, 1550), (-690, 1890), (-790, 2230), (-1010, 2510), (-1190, 2810), (-1430, 3060), (-1720, 3250), (-2020, 3420), (-2330, 3560), (-2640, 3680), (-2850, 3760)]


def road_xy(step=5.):
    P = np.array(ROAD, float); out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 60, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    P = np.array(out + [P[-1]])
    for _ in range(2):
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.arange(0, s[-1], step); P = np.c_[np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])]; P = np.c_[_soft(P[:, 0], 40 / step, mode='nearest'), _soft(P[:, 1], 40 / step, mode='nearest')]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; return s, P[:, 0], P[:, 1]


# the road's height: kilometre, metres (no steeper than about 6.5 %; the valley's floor lies higher in the south than in life: land.py LIFT)
PROFILE = [(0, 1694), (.6, 1705), (1.2, 1719), (1.55, 1723.5), (2.1, 1725), (2.45, 1736), (3.0, 1766), (3.5, 1797), (4.0, 1815), (4.5, 1820), (5.0, 1816), (5.6, 1815), (6.1, 1822), (6.6, 1846), (7.0, 1859), (7.3, 1854), (7.8, 1834), (8.2, 1827), (8.8, 1828.5), (9.3, 1836), (9.8, 1845), (10.2, 1852), (10.6, 1873), (11.0, 1895), (11.5, 1901), (12.0, 1901), (12.4, 1895), (12.9, 1892), (13.4, 1892), (13.9, 1906), (14.4, 1935), (14.9, 1960), (15.3, 1967.5),
           (16.0, 1969), (17.2, 1969.5), (18.3, 1970), (18.9, 1971.5), (19.3, 1976), (19.8, 1988), (20.3, 2000), (21.0, 2002), (21.4, 2005), (21.9, 2023), (22.5, 2039), (23.0, 2048), (23.4, 2070), (23.75, 2092), (24.0, 2107), (24.13, 2112), (25, 2112)]


def road(step=5.):
    """x, y, z of the road every `step` metres"""
    s, x, y = road_xy(step); k = np.array(PROFILE); return x, y, _soft(np.interp(s, k[:, 0] * 1000, k[:, 1]), 60 / step, mode='nearest')


# the lakes: level; the great ones lie as in life, Herbert Lake nearer to the road and larger
HERBERT, HECTOR, POND, BOW, PEYTO = 1721.6, 1812., 1887.4, 1957., 1878.
HERBERT_AT, POND_AT = (1500, 2330), (12830, 13230)      # beside which metres of the ride
# the Bow in many arms: beside which metre, how far left of the road, half its width; it runs south, towards the start
BOW_RIVER = [(10330, -330, 26), (10120, -215, 38), (9860, -128, 50), (9560, -86, 52), (9200, -78, 50), (8820, -84, 56), (8480, -92, 58), (8200, -118, 56), (7980, -240, 54), (7840, -420, 60)]
MOSQUITO = dict(at=9080, half=13, line=[(165, 5), (120, 9), (70, 12), (0, 13), (-40, 15), (-74, 22)])      # its creek from the right, under a bridge: metres right of the road, half width
MEADOW = (11850, 13750)      # the level meadow left of the road

# the glaciers: x, y, half width, height of the ice's middle, from high on the mountain to the snout; the height their margins run down to
TONGUES = {'Crowfoot': [(2700, -5560, 460, 2800), (2820, -5130, 440, 2590), (2960, -4760, 400, 2430), (3040, -4430, 350, 2345)], 'Crowfoot toe': [(3420, -5420, 260, 2660), (3580, -5060, 240, 2500), (3760, -4720, 205, 2390)],
           'Bow Glacier': [(-4000, -1560, 760, 3010), (-3300, -1440, 720, 2810), (-2700, -1330, 660, 2600), (-2150, -1230, 580, 2370), (-1700, -1150, 500, 2160), (-1390, -1090, 430, 2032)]}
FOOT = {'Crowfoot': 2292., 'Crowfoot toe': 2348., 'Bow Glacier': 1963.}
RAGGED = {'Crowfoot': 34, 'Crowfoot toe': 26, 'Bow Glacier': 60}
EDGE = {'Crowfoot': .16, 'Crowfoot toe': .16, 'Bow Glacier': .16}
END_AT = 24180

# level ground beside the road, for what stands there: from, to, side (−1 left), how far out, how much lower than the road
PADS = [(40, 760, -1, 42, .7), (40, 760, 1, 46, .7), (760, 1440, 1, 25, .8), (5690, 5810, 1, 30, .2), (4020, 4100, 1, 42, -4.6), (9700, 9820, 1, 36, .3), (11560, 11680, 1, 38, .3), (18860, 19300, -1, 62, .9), (18880, 19290, 1, 40, .5), (24050, 24200, -1, 24, .7), (24050, 24200, 1, 16, .7), (1762, 1782, -1, 13, .6), (6900, 6964, -1, 18, .02), (14180, 14233, -1, 18, .02), (17206, 17274, -1, 17, .02), (18732, 18782, -1, 19, .6), (21790, 21850, 1, 38, .4), (19660, 19760, 1, 34, .3), (9715, 9835, 1, 36, .3)]
TARN, TARN_AT = 1998.3, (20330, 20760)      # a small lake among the larches, left of the road
HELEN = dict(at=11130, off=27, high=27, halfM=58)      # Helen Creek's fall, right of the road: how far out its foot, how high its wall
CUT = (10400, 10800)      # the road blasted through a rib of rock, on its right
NOTCH = (23560, 23930)      # the last gap in the rock before Peyto Lake comes into view
