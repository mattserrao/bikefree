"""Where everything lies on the road to Cape Point, in metres of the ride (way.py): one list for the ground (ground.py), the kits and the scene. Sides: − left (False Bay), + right (the hill, then the Atlantic)."""
import math
from . import way as W
S = W.S
STREET, SUBURB, GATE, CREST = 905, 4100, 11735, 12640
LIGHT = (-34.35266, 18.48938)                 # the old lighthouse on its crest
COVE = (2470, 3160)                           # the penguins': a shelf beside the road, boulders, a beach (the road runs some 15 m over the water)
WALL = (9120, 9700)                           # the sea wall the baboons run along (Baboon Rock, km 9.36 on the map)
RACE = (18010, 18620)                         # where ostriches run beside the rider, on the right: the lighthouse stands left of them
OLDGATE = (14468, -17)                        # the ruin of the old main gate
FARM = (18730, 30)                            # Buffelsfontein
CROSS = (20210, 46)                           # the Dias Cross on its knoll
VLEI = dict(m=21760, r=66, along=205, out=36, drop=2.9)      # dark water of the heath, right of the road
WRECK = (22985, 262)                          # a steamer on the sand under the last climb
#        metre, right, height wanted, which shape (rocks.py): the rock garden, larger than life
TOWERS = [(14690, -21, 1.0, 'a'), (14740, 24, .85, 'b'), (14905, 17, .8, 'e'), (15010, -26, 1.1, 'c'), (15140, 30, 1.15, 'd'), (15235, -15.5, .7, 'e'), (15390, 22, 1.0, 'a'), (15480, -30, 1.2, 'b'), (15640, -18, .9, 'd'), (15760, 27, 1.1, 'c'), (15905, -24, 1.0, 'a'),
          (16060, 21, 1.0, 'arch'), (16180, -19, .8, 'b'), (16330, 26, 1.15, 'd'), (16470, -28, 1.1, 'c'), (16600, 18, .75, 'e'), (16720, -21, .9, 'a'),
          (13150, 24, .8, 'e'), (13420, -26, .9, 'b'), (13760, 27, .9, 'a'), (14080, -30, 1.0, 'd'), (14290, 21, .7, 'e'), (17090, 24, .8, 'b'), (17420, -26, .9, 'd'), (19080, 21, .7, 'e'), (19420, 27, .9, 'a'), (20620, -20, .8, 'b'), (20900, 25, .9, 'd'), (21180, -22, .7, 'e'), (22210, 23, .8, 'a'), (22420, -19, .9, 'c')]
# level places beside the road: from, to, side, out to how many metres, how far over the road
BENCHES = [(925, 1400, 'right', 20, .1), (1600, 2420, 'right', 18, .1), (5660, 5800, 'left', 15, -.3), (9330, 9395, 'right', 12, .2), (11690, 11790, 'left', 22, 0), (11690, 11790, 'right', 22, 0), (12570, 12690, 'left', 15, 0), (12570, 12690, 'right', 12, 0), (14435, 14500, 'left', 24, .1), (18000, 18660, 'right', 22, 0), (18680, 18800, 'right', 42, .1), (22590, 22650, 'right', 11, 0), (24260, 24420, 'right', 15, 0), (24330, 24420, 'left', 13, 0)]


def cove_to_sea(r, road):
    """how high the land lies r metres left of the road in the cove: a shelf, a fall among boulders, a beach, the sea"""
    import numpy as np
    R = [0, 5, 13.5, 24, 37, 45, 62, 80, 130]; return road * np.interp(r, R, [1, 1, 1, .62, 0, 0, 0, 0, 0]) + np.interp(r, R, [0, -.35, -.75, 0, 2.3, 1.5, .15, -1.4, -7])
