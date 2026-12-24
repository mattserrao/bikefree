"""The hairpins: bare rock where the road is cut into the wall, low stone parapets over the drop. The line, the gradient and the names of the bends stay as they were."""
from . import way

CUTS = [(1550, 1880, 'right'), (3110, 3440, 'right'), (11700, 11790, 'left'), (12030, 12430, 'left'), (13870, 14160, 'left'), (14470, 14700, 'left'), (14780, 14950, 'left'), (15020, 15262, 'right'), (15275, 15760, 'left'), (15800, 15995, 'right'), (15950, 16312, 'left'), (16368, 16470, 'left'), (16500, 16612, 'right'), (16622, 16985, 'left'),
        (17045, 17400, 'right'), (17440, 18140, 'left'), (18200, 19070, 'right')]

# the great walls: a line on the plan before each (way.py's metres), the way into the rock, the heights between
WALLS = [((-590, 5890), (-240, 5790), 180, 330, 440, 800), ((-830, 5930), (-610, 5930), 180, 260, 470, 800), ((-600, 5890), (-560, 5330), 270, 330, 330, 660), ((-700, 5900), (-700, 5480), 270, 330, 480, 720), ((-1000, 5310), (-700, 5120), 215, 330, 330, 700)]


def apply(S, api):
    P = S['place']; wall = ('no_mur', 'no_murb', 'no_murc', 'no_murlinje', 'no_bergvegg'); P[:] = [q for q in P if not (q['asset'] in wall and 13850 < q.get('atM', 0) < 18900)]
    S['rockCuts'] = [dict(fromM=a, toM=b, side=s, color='#26292b', color2='#3f4445', deepM=1.0, bedM=1.15, backM=7, maxM=4.5 if a < 13000 else 11 if a < 18000 else 6, wet=.62 if a > 15300 and a < 17500 else .4, seed=i) for i, (a, b, s) in enumerate(CUTS)]
    S['groundMesh']['easeM'] = [7, 15]      # (the hillside takes over close behind the rock)
    S['cliffFaces'] = [dict(zip(('from', 'to', 'into', 'reachM', 'low', 'high'), (list(way.latlon(*a)), list(way.latlon(*b)), i, r, l, h))) | (dict(seed=k + 20, wet=.7, color='#15181a', color2='#2b3032', steep=1.2) if k < 2 else dict(seed=k + 20, wet=.5, jointM=12, bedM=4.6, stepM=4, color='#2b3032', color2='#4b5153')) for k, (a, b, i, r, l, h) in enumerate(WALLS)]
