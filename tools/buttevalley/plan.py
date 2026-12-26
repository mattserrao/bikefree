"""[buttevalley treatment, 26 Dec 2026] Where everything of Butte Valley lies: metres as the ride counts them, metres right of the road (minus: left)."""
import math
from . import way as W

US89, GRAVEL, NORTH, PAVED, END = 800, 6590, 9010, 16860, W.END
FINISH = 19810                                    # (the race's line)
SUN = (10, 288)

# the buttes: name, metre, metres right, half its length, its height over the land, longer way, turned (deg), kind, seed
BUTTES = (('sisters', 4650, -120, 13, 96, 1.0, 0, 'sisters', 21),
          ('westmitten', 7970, 430, 96, 190, 1.30, 8, 'mitten', 3),
          ('eastmitten', 9700, 400, 90, 178, 1.35, 186, 'mitten', 8),
          ('merrick', 12520, -330, 112, 168, 1.45, 72, 'butte', 14),
          ('totem', 13330, 98, 12, 128, 1.25, 30, 'spire', 27),
          ('sentinel', 10900, 1900, 190, 130, 2.6, 80, 'mesa', 33))
HERO = ('sundown', 2., 760., 128, 222, 1.5, 38, 'hero', 41)          # (compass bearing and metres from the ride's end)
SPOT = {'sisters': 'Three Sisters', 'westmitten': 'West Mitten Butte', 'eastmitten': 'East Mitten Butte', 'merrick': 'Merrick Butte', 'totem': 'Totem Spire', 'sentinel': 'Sentinel Mesa', 'sundown': 'Sundown Butte'}


def hero(): b = math.radians(HERO[1]); x, y = W.pos(END); return x + math.sin(b) * HERO[2], y + math.cos(b) * HERO[2]
def centre(name): return hero() if name == 'sundown' else next(W.pos(q[1], q[2]) for q in BUTTES if q[0] == name)
def latlon(name): return W.ll7(*centre(name))


# ledges and walls of rock along the road: name, side, [(metre, foot: metres off the road's middle, height over the road)], seed
ARCH = (8318, 0, 150, 46, 36)      # (seen dead ahead down the straight from km 7.4: metre, right, metres straight on from there, its width, its height)
WALLS = (('ledgef', 'right', [(2960, 30, 0), (3010, 20, 5), (3090, 15, 8), (3170, 17, 6), (3230, 28, 0)], 84),
         ('ledgeg', 'left', [(5180, 30, 0), (5230, 19, 6), (5320, 14, 11), (5410, 16, 9), (5480, 29, 0)], 87),
         ('ledgea', 'left', [(10096, 27, 0), (10116, 20, 5), (10150, 15, 9), (10185, 17, 8), (10212, 27, 0)], 60),
         ('ledgeb', 'right', [(10120, 28, 0), (10150, 19, 6), (10205, 15, 10), (10270, 16, 8), (10325, 27, 0)], 63),
         ('ledgec', 'left', [(12960, 34, 0), (13000, 21, 9), (13060, 15, 14), (13130, 13, 16), (13200, 17, 13), (13260, 28, 0)], 66),
         ('ledged', 'right', [(13480, 28, 0), (13540, 17, 7), (13640, 13, 12), (13760, 14, 14), (13850, 16, 9), (13920, 27, 0)], 69),
         ('ledgee', 'left', [(13700, 30, 0), (13760, 18, 8), (13860, 14, 13), (13960, 15, 11), (14040, 28, 0)], 72),
         ('canyonl', 'left', [(16940, 34, 0), (17010, 20, 10), (17150, 15, 18), (17330, 13, 24), (17480, 17, 17), (17640, 13, 26), (17820, 14, 30), (17990, 19, 20), (18140, 28, 9), (18200, 38, 0)], 75),
         ('canyonr', 'right', [(16990, 32, 0), (17060, 19, 9), (17210, 14, 15), (17380, 16, 21), (17560, 13, 25), (17740, 17, 18), (17880, 13, 22), (18030, 18, 13), (18120, 32, 0)], 78),
         ('lastbend', 'left', [(18640, 40, 0), (18730, 22, 12), (18880, 16, 26), (19020, 15, 36), (19160, 17, 42), (19290, 18, 40), (19400, 21, 30), (19480, 27, 16), (19540, 40, 0)], 81))


def side(m, table, k):
    import numpy as np
    return np.interp(m, [q[0] for q in table], [q[k] for q in table])


CARVED = (13120, -11.6)                           # the wall with the old carvings
HORSES = (10420, 11380)
CREEK = [(17000, 18300)]
RAIL = [(14020, 14150, 330), (14160, 14200, 170), (14330, 14330, 52), (14470, 14470, 36), (14950, 14950, 36), (15080, 15060, 42), (15200, 15200, 104), (15340, 15330, 215), (15500, 15700, 78), (15640, 15840, 40), (15800, 15980, 36), (16700, 16700, 36), (16800, 16760, 60), (17050, 16760, 330)]      # (ride's metre, road's metre, right of it)
# fallen blocks: metre, metres right, how large (m), seed
BLOCKS = ((9330, 17, 3.4, 1), (9620, -19, 4.2, 2), (11560, -16, 4.4, 4), (11690, -22, 7.0, 5), (11742, 15, 3.6, 6), (11850, -15, 5.2, 7), (11905, -31, 8.6, 8), (12010, 17, 5.6, 9), (12090, -14, 4.6, 10), (12170, -27, 9.4, 11), (12255, 19, 4.0, 12), (12330, -17, 7.4, 13), (12420, 14, 4.8, 14), (12490, -36, 10.2, 15), (12570, -15, 5.0, 16), (12660, 18, 6.2, 17), (12750, -21, 7.8, 18), (12840, 15, 3.8, 19), (12900, -16, 4.6, 20),
          (1750, -17, 3.4, 40), (2360, 17, 4.2, 41), (2820, -16, 3.6, 42), (3560, 16, 4.4, 43), (4060, -17, 4.0, 44), (4960, 17, 5.2, 45), (5700, 16, 3.8, 46), (7380, 17, 4.6, 47), (7880, -17, 5.0, 48), (8960, -16, 3.6, 49), (9480, 16, 4.0, 50), (11480, 16, 3.4, 51), (14640, 15, 3.4, 52), (15260, 17, 4.8, 53), (15920, 15, 3.2, 54), (16600, -17, 5.4, 55), (16850, 18, 4.2, 56), (5080, -17, 3.8, 21), (6020, 16, 3.2, 22), (6280, 18, 4.4, 23), (7050, 16, 3.4, 24), (7620, -17, 4.0, 25), (8180, 18, 4.6, 26), (8720, 17, 3.2, 27), (13330, -16, 5.4, 28), (14110, -17, 4.8, 29), (14460, -16, 3.8, 30), (15480, -18, 4.6, 31), (16080, -16, 3.6, 32), (16420, -18, 5.0, 33), (18330, 17, 4.6, 34), (18480, -16, 5.4, 35), (18600, 18, 3.8, 36), (2060, 17, 3.0, 37), (3420, -16, 3.6, 38), (3900, 17, 3.2, 39))
