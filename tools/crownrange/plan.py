"""Where everything lies on the Crown Range, in metres of the ride (way.py) or on the plan (x east, z south of the route's middle): one list for the ground (ground.py), the rock (rock_kit.py) and the scene. [crownrange treatment, 26 Dec 2026]"""
import numpy as np

# ---- the Zig Zag: the bends' tips, and the seven legs between them: from, to, the side on which each falls (-1 left)
TIPS = (5345, 6230, 6480, 6885, 7220, 7390, 7475, 7935)
LEGS = ((5372, 6230, -1), (6230, 6480, 1), (6480, 6885, -1), (6885, 7220, 1), (7220, 7390, -1), (7390, 7475, 1), (7475, 7935, -1), (7935, 8230, 1))
STACK = (5372, 8230)
def falls(m, side): return np.max([(m >= a) & (m < b) & (side == s) for a, b, s in LEGS], 0).astype(float)

# ---- schist cut beside the wheels: from, to, side, how high it stands (m)
CUTS = ((5430, 5545, 'right', 6.5), (5690, 5850, 'right', 9.), (5985, 6065, 'right', 6.), (6285, 6452, 'left', 13.), (6535, 6660, 'right', 8.), (7045, 7160, 'left', 8.), (7262, 7352, 'right', 6.5), (7500, 7640, 'right', 8.), (7985, 8052, 'left', 7.),
        (12405, 12560, 'left', 12.), (12610, 12720, 'left', 8.), (13075, 13150, 'left', 10.), (13500, 13620, 'left', 11.), (13960, 14060, 'left', 11.), (14120, 14200, 'left', 9.), (15180, 15290, 'left', 7.), (15345, 15420, 'left', 8.))

# ---- tors: stacks of grey schist that stand out of the tussock: metre, side, how far from the road's middle to their middle, how tall, how wide
TORS = ((9240, 'right', 30, 5., 7.), (11460, 'left', 19, 5.5, 8.), (11880, 'left', 20, 7., 9.), (12290, 'left', 17, 6., 7.5), (12900, 'left', 19, 9.5, 11.), (13330, 'left', 18, 8., 9.5), (13840, 'left', 19, 10., 12.), (14265, 'left', 18, 7., 9.),
        (14690, 'left', 19, 9., 11.), (14700, 'left', 40, 12., 14.), (14990, 'left', 18, 7.5, 9.), (15120, 'left', 42, 11., 13.), (15560, 'left', 20, 9., 11.), (15780, 'left', 24, 6., 8.), (15770, 'right', 21, 6.5, 9.), (16030, 'left', 34, 8., 12.))

# ---- the shoulder in front of the saddle's view: seen from the finish, between these compass bearings, let down by at most DEEP metres under a line that falls so steeply
VIEW = dict(at=16010, b0=236., b1=274., soft=7., near=(330., 620.), far=(2700., 2050.), fall=.135, start=12., deep=190.)

# ---- the lake in the basin, larger than life and a little nearer, in the line of the finish: compass bearing and distance of its middle from there, half its length along that line, half its width, its level (the map's own lake no. 6)
LAKE = dict(at=16060, bearing=259.0, d=7650., long=2350., wide=930., level=320.02, id=6)

# ---- level benches beside the road where one stops and looks: metre, half its length, side, how deep (m)
LOOKOUTS = ((8018, 25, 'right', 11.), (13228, 22, 'right', 11.), (14527, 32, 'right', 15.))

# ---- the Arrow at the bridge: its bed (metre of the ride, metres right of it), how high its water lies over the sea, how wide the shingle is; the painted ground's box (north, south, west, east)
ARROW = ((4752, -235), (4744, -195), (4738, -150), (4736, -100), (4731, -47), (4729, 0), (4727, 30), (4724, 69), (4716, 103), (4696, 137), (4690, 169), (4702, 204))
ARROW_Y, SHINGLE = 361.0, 25.
RIVER_BOX = [-44.9736, -44.9802, 168.8478, 168.8568]

# ---- the Crown Terrace: the woolshed and its yards; ground.py gives each a level seat: model, metre, side, how far from the road's middle to its middle, half its length and depth
FARM = (('cr_woolshed', 9905, 'left', 33, 15, 12), ('cr_yards', 9862, 'left', 27, 13, 12), ('cr_implement', 9950, 'left', 34, 9, 7), ('cr_hut', 14820, 'left', 14.5, 6, 5))

# ---- the two musters: the rider's metres between which each is on its way, where its head stands at the first
MUSTER = dict(terrace=(10080, 11250, 10760), tussock=(12000, 12620, 12330))
