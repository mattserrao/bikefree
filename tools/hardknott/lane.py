"""What runs beside the lane, chapter by chapter: mossy walls through the oakwoods, dry ones round the intakes, a low kerb of stone and retaining walls on the hairpins, gates, posts, cattle grids. Models: tools/britain/kit.py."""
import math, random
from britain import walls
from . import way


def apply(S, api):
    T = walls.kit(S); W = lambda a, b, sd, lat, k=walls.DRY, **o: walls.beside(T, way, a, b, sd, lat, k, **o); it = lambda asset, m, sd, lat, **o: T.append({'asset': asset, 'atM': m, 'side': sd, 'lat': lat, **o}); R = random.Random(41); END = way.END; MOSS, DRY = walls.MOSSY, walls.DRY
    S['homes']['fields'] = []; S['mountainRoad']['guardwalls'] = []
    B = [(918, 962), (6322, 6380), (15752, 15806), (21270, 21326)]      # (the bridges have walls of their own)
    # 1 Ambleside to Skelwith: estate walls with moss, open where the river shows
    W(520, 1480, 'right', 5.6, MOSS, gates=(760, 1240), gaps=B); W(560, 900, 'left', 5.8, MOSS, gates=(700,), gaps=B); W(1010, 1290, 'left', 5.8, DRY, gaps=B); W(1640, 2380, 'right', 5.4, MOSS, gates=(2010,)); W(1660, 1930, 'left', 5.6, DRY); W(2420, 3000, 'right', 5.4, DRY, gates=(2700,)); W(3060, 3440, 'right', 5.2, MOSS); W(3060, 3440, 'left', 5.4, MOSS); W(3520, 4180, 'right', 5.4, DRY, gates=(3800,)); W(3480, 3900, 'left', 5.6, DRY, gates=(3700,))
    W(338, 418, 'left', 5.6, DRY, gates=(372,), seed=5); W(430, 508, 'left', 5.6, DRY, gates=(470,), seed=6); W(338, 402, 'right', 5.6, DRY, gates=(362,), seed=7); W(414, 500, 'right', 5.6, MOSS, gates=(452,), seed=8)
    # 2 the oakwoods: close walls, thick with moss, both sides
    W(4460, 5190, 'right', 4.7, MOSS, gates=(4980,)); W(4420, 5180, 'left', 4.8, MOSS, gaps=[(4800, 4850)]); W(5780, 6320, 'right', 4.7, MOSS, gaps=[(6080, 6140)]); W(5300, 5700, 'left', 4.8, walls.KERB, ruin=False); W(6390, 7440, 'left', 4.7, MOSS, gates=(6900,), gaps=[(6560, 6640)]); W(6380, 7420, 'right', 4.7, MOSS, gates=(7100,), gaps=[(6720, 6760)])
    # 3 Little Langdale: dry walls round the fields, low towards the tarn
    W(7820, 8640, 'left', 4.6, DRY, gates=(8100, 8420)); W(7990, 9330, 'right', 4.5, DRY, gates=(8300, 9180), gaps=[(8760, 8800)]); W(8660, 9080, 'left', 4.4, walls.KERB, ruin=False); W(9090, 9340, 'left', 4.5, DRY, gates=(9200,)); W(9400, 9760, 'right', 4.4, DRY); W(9960, 10240, 'left', 4.4, DRY, gates=(10080,)); W(9930, 10300, 'right', 4.4, MOSS)
    # 4 the Wrynose: open fell; a kerb of stone on the falling side
    for a, b, sd in ((10620, 10900, 'left'), (11080, 11390, 'left'), (11470, 11760, 'left'), (11900, 12080, 'left'), (12600, 12860, 'right'), (13080, 13260, 'right')): W(a, b, sd, 3.4, walls.KERB, ruin=False)
    # 5–6 the Duddon and Cockley Beck: an old wall that has half fallen down, the farm's own walls
    W(14080, 14260, 'left', 6.5, DRY); W(15180, 15420, 'left', 5.2, DRY); W(15480, 15740, 'left', 4.4, DRY, gates=(15600,)); W(15500, 15746, 'right', 4.4, DRY); W(15812, 16060, 'left', 4.4, DRY, gates=(15900,)); W(15812, 15980, 'right', 4.4, DRY, gates=(15880,))
    # the hairpins: a kerb of slate on the outside of every leg, up and down
    for a, b, sd in ((16590, 16752, 'left'), (16812, 16886, 'right'), (16934, 17000, 'left'), (17046, 17116, 'right'), (17166, 17254, 'left'), (17306, 17440, 'right'), (18220, 18290, 'right'), (18334, 18430, 'left'), (18474, 18556, 'right'), (18602, 18684, 'left'), (18728, 18820, 'right'), (18868, 18960, 'left')): W(a, b, sd, 3.9, ('br_retain',), ruin=False, top=-2.25)
    S['hairpinWalls'] = {'minDropM': 1.2, 'parapetM': .10, 'color': '#878d8d', 'courses': True, 'skip': [[0, 16500], [19100, 24200]]}
    # 7 below the fort: intake walls again
    W(19760, 19900, 'left', 4.0, walls.KERB, ruin=False); W(20200, 20480, 'left', 4.4, MOSS); W(20190, 20420, 'right', 4.4, DRY)
    # 8 Eskdale: walls both sides, gates, thorns over them
    W(20520, 21262, 'right', 4.6, MOSS, gates=(20760, 21080)); W(20520, 21262, 'left', 4.6, DRY, gates=(20900,), gaps=[(21000, 21060)]); W(21336, 21420, 'right', 4.6, DRY); W(22040, 22560, 'right', 4.6, DRY, gates=(22260,)); walls.over(T, way, [way.plan(21700, 34), way.plan(21706, 120), way.plan(21690, 230)], DRY, seed=9); walls.over(T, way, [way.plan(21950, -30), way.plan(21960, -120), way.plan(21940, -220)], DRY, seed=10); W(21336, 21400, 'left', 4.6, MOSS); W(22060, 22120, 'left', 4.6, MOSS); [T.append({'asset': 'br_hurdle', 'atM': m, 'side': 'left', 'lat': 9, 'foot': False}) for m in (21640, 21642.4, 21644.8)]; W(22230, 22560, 'left', 4.6, DRY); W(22740, 23640, 'right', 4.6, MOSS, gates=(23100,)); W(22680, 23560, 'left', 4.6, DRY, gates=(22980, 23380))
    # grids where the fell begins and ends, with a wall that climbs away from them on either side
    for m, da, db in ((9370, 250, 160), (20170, 220, 120)):
        T.append({'asset': 'br_grid', 'atM': m, 'side': 'right', 'lat': 0, 'face': 'along', 'foot': False}); walls.over(T, way, [way.plan(m, 5.2), way.plan(m + 8, da * .5), way.plan(m - 10, da)], DRY, seed=m, clear=4.6); walls.over(T, way, [way.plan(m, -5.2), way.plan(m + 4, -db)], DRY, seed=m + 1, clear=4.6)
    # sheepfolds, round and square, and old intake walls that climb straight up the fell from the road: they give the hills their size
    ring = lambda m, l, r, k=9: walls.over(T, way, [way.plan(m + r * math.cos(6.283 * i / k), l + r * math.sin(6.283 * i / k)) for i in range(1, k + 1)], DRY, seed=m, clear=4.6)
    for m, l, r in ((13560, -19, 7.5), (16080, 19, 8), (17560, 20, 7), (19030, -20, 8)): ring(m, l, r)
    for m, l0, l1, lean in ((12930, -9, -190, 40), (13740, -9, -230, -50), (16190, -9, -170, 30), (17520, 30, 190, 60), (17600, -10, -150, -20), (18980, -30, -210, 30), (19560, -9, -180, -40), (15980, 30, 210, 20)): walls.over(T, way, [way.plan(m, l0), way.plan(m + lean * .5, (l0 + l1) / 2), way.plan(m + lean, l1)], DRY, seed=m, clear=5)
    # the meadows of Boot in the last picture, with their walls: a lattice round the line of sight from the finish to the Scafells
    ex, ez = way.plan(END, 0); b = math.radians(43); G = lambda f, r: (ex + f * math.sin(b) + r * math.cos(b), ez - f * math.cos(b) + r * math.sin(b))
    for k, L in enumerate((((95, -150), (120, -40), (110, 60)), ((215, -190), (235, -60), (205, 70), (190, 130)), ((350, -210), (365, -40), (330, 120)), ((60, -105), (150, -112), (232, -100), (362, -118)), ((112, 22), (225, 10), (352, 26)), ((235, -20), (300, -34), (365, -28)))): walls.over(T, way, [G(*q) for q in L], DRY, seed=70 + k, clear=9)
    for k in range(26): x, z = G(R.uniform(125, 330), R.uniform(-90, 60)); la, lo = way.latlon(x, z); T.append({'asset': ('br_ewea', 'br_eweb', 'br_ewed', 'br_lamba')[k % 4], 'll': [round(float(la), 7), round(float(lo), 7)], 'yaw': R.randrange(360), 'scale': 1.3})
    # posts: places to pass on the single track, the warning at the foot of the climb, fingers at the lane ends
    for k, m in enumerate((8240, 8900, 9560, 10420, 10980, 11560, 12200, 12760, 13340, 13900, 14460, 15060, 16260, 17620, 18160, 19260, 19640)): it('br_passing', m, ('left', 'right')[k % 2], 3.1)
    it('br_steep', 16420, 'left', 3.6); it('br_steep', 10360, 'left', 3.6)
    for a, m, sd in (('br_fingera', 4400, 'right'), ('br_fingerc', 7560, 'left'), ('br_fingerb', 15746, 'right'), ('br_fingerd', 20480, 'left')): it(a, m, sd, 5.2)
    for m in range(11600, 13200, 160): it('br_snowpole', m, 'right', 3.2)
