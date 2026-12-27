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
GROVE = (16960, 17760)                       # silver trees, the Cape's own
BATTERY = (20930, 19)                        # an old gun battery, on the sunny side
CROSS = (20210, 46)                           # the Dias Cross on its knoll
VLEI = dict(m=21760, r=66, along=205, out=36, drop=2.9)      # dark water of the heath, right of the road
WRECK = (22985, 262)                          # a steamer on the sand under the last climb
#        metre, right, height wanted, which shape (rocks.py): the rock garden, larger than life
TOWERS = [(14640, -19, 1.25, 'b'), (14700, 24, 1.3, 'd'), (14790, -26, 1.5, 'c'), (14880, 17, 1.2, 'e'), (14950, -17, 1.15, 'a'), (15010, 25, 1.6, 'b'), (15120, -24, 1.5, 'd'), (15190, 18, 1.3, 'a'), (15290, -18, 1.25, 'b'), (15350, 27, 1.7, 'c'), (15450, -25, 1.5, 'a'), (15530, 19, 1.3, 'd'), (15640, -17, 1.2, 'e'), (15700, 24, 1.45, 'a'),
          (15800, -27, 1.7, 'c'), (15900, 18, 1.2, 'b'), (16060, 22, 1.25, 'arch'), (16130, -19, 1.35, 'a'), (16250, 25, 1.5, 'd'), (16330, -22, 1.5, 'b'), (16440, 20, 1.3, 'e'), (16520, -28, 1.7, 'c'), (16640, 23, 1.4, 'a'), (16750, -20, 1.3, 'd'),
          (12960, 24, 1.1, 'e'), (13160, -22, 1.2, 'b'), (13420, 26, 1.4, 'a'), (13700, -26, 1.4, 'd'), (13900, 21, 1.1, 'e'), (14150, -24, 1.5, 'c'), (14330, 22, 1.3, 'b'), (10640, 20, 1.1, 'e'), (10930, -19, 1.2, 'b'), (11180, 21, 1.3, 'a'), (11450, -20, 1.2, 'd'), (12080, 20, 1.2, 'b'), (12330, 21, 1.1, 'e'), (10740, -22, 1.5, 'c'), (11330, 24, 1.5, 'c'), (11900, -24, 1.5, 'a'), (12250, -24, 1.5, 'd'), (12420, 25, 1.5, 'c'), (19200, -24, 1.6, 'c'), (19800, 24, 1.3, 'arch'), (19930, -22, 1.4, 'a'), (20090, -26, 1.5, 'b'), (20440, -23, 1.5, 'd'), (20640, 25, 1.7, 'c'), (20790, -20, 1.2, 'e'), (19060, -23, 1.1, 'e'), (19330, 24, 1.4, 'a'), (22070, -23, 1.4, 'b'), (22180, 21, 1.3, 'd'), (22400, -21, 1.3, 'a'), (22300, 24, 1.3, 'c'), (22500, -19, 1.1, 'e'), (22560, 19, 1.2, 'b'), (23130, -15, 1.1, 'a'), (23350, -16, 1.2, 'b'), (23560, -15, 1.1, 'd'), (23800, -16, 1.2, 'c'), (24020, -15, 1.1, 'a')]
PUMPS = [(10830, 'left', 15), (12170, 'right', 15), (19530, 'right', 15), (20360, 'left', 16)]      # wind pumps with their water tanks, one for every plain stretch
# the same rock where it breaks out of the cliff over False Bay
CLIFF = [(8240, 1.1, 'a'), (8300, 1.2, 'd'), (8365, 1.3, 'b'), (8440, 1.4, 'c'), (8510, 1.3, 'd'), (8590, 1.4, 'b'), (8665, 1.2, 'a'), (8740, 1.5, 'c'), (8830, 1.4, 'd'), (8905, 1.2, 'b'), (8985, 1.3, 'a'), (9070, 1.4, 'd'), (9160, 1.2, 'b'), (9250, 1.5, 'c'), (9440, 1.4, 'd'), (9520, 1.3, 'a'), (9600, 1.5, 'c'), (9690, 1.3, 'b'), (9780, 1.4, 'd'), (9860, 1.2, 'a'), (9950, 1.4, 'b'), (10070, 1.3, 'd'), (10160, 1.2, 'a'), (10260, 1.4, 'c'), (10350, 1.2, 'b')]
# level places beside the road: from, to, side, out to how many metres, how far over the road
BENCHES = [(925, 2420, 'right', 20, .1), (3420, 3760, 'right', 20, .1), (3920, 4070, 'right', 20, .1), (5812, 5890, 'right', 12, .05), (5660, 5800, 'left', 15, -.3), (11690, 11790, 'left', 22, 0), (11690, 11790, 'right', 22, 0), (12570, 12690, 'left', 15, 0), (12570, 12690, 'right', 12, 0), (14435, 14500, 'left', 24, .1), (18000, 18660, 'right', 22, 0), (18680, 18800, 'right', 42, .1), (20885, 20990, 'right', 34, 1.2), (3134, 3165, 'right', 20, .1), (3134, 3165, 'left', 19, .1), (22590, 22650, 'right', 11, 0), (24260, 24420, 'right', 15, 0), (24330, 24420, 'left', 13, 0)]


def cove_to_sea(r, road):
    """how high the land lies r metres left of the road in the cove: a shelf, a fall among boulders, a beach, the sea"""
    import numpy as np
    R = [0, 5, 13.5, 24, 37, 45, 62, 80, 130]; return road * np.interp(r, R, [1, 1, 1, .62, 0, 0, 0, 0, 0]) + np.interp(r, R, [0, -.35, -.75, 0, 2.3, 1.5, .15, -1.4, -7])
