"""The Garden Wall (13.8 to 20 km): the road blasted into the cliff, stone parapets over the valley, the Weeping Wall in flood, Haystack Creek, the Triple Arches, falls on the far side."""
import json, math, os
from . import LOOP, WEST, HAYSTACK, WEEPING, BIGBEND, ARCHES, OBERLIN, PASS, EAST, SIYEH, JACKSON, way as W
from .base import near
from .west import lane, board, loose, rel, KEEP
WALL = (17450, 17725)
GREY, RED = ('#77736c', '#928d84'), ('#7a675e', '#948177')


def apply(S, api):
    put = api['put']; P = S['place']; cut = lambda a, b, hi, c=GREY, sd='left', **o: dict(fromM=a, toM=b, side=sd, color=c[0], color2=c[1], maxM=hi, minM=3, footM=7.6, backM=8, bedM=1.25, jointM=4.6, deepM=.8, wet=.35, seed=a % 97, phone=.45) | o
    S['rockCuts'] = [cut(WEST[1] + 60, 14880, 7), cut(15260, 15890, 8, RED), cut(16310, 16640, 7), cut(16700, 16915, 9), cut(16985, WALL[0] - 30, 9, wet=.6), cut(*WALL, 27, footM=8.6, backM=13, bedM=1.7, jointM=6, deepM=1.15, wet=1, color='#5d5b57', color2='#7d7871'),
                     cut(WALL[1] - 6, 18020, 11, wet=1, color='#625f5a', color2='#827c74'), cut(18230, 20057, 10), cut(EAST[1] + 60, 22420, 8), cut(23350, 23800, 5, RED)]
    S['weepWall'] = [dict(fromM=WALL[0], toM=WALL[1], side='left', footM=8.6, highM=26, leanM=1.7, everyM=3.6, spray=1.1, seed=7, full=[dict(atM=17522, wideM=6, outM=4.4), dict(atM=17588, wideM=10, outM=6.6), dict(atM=17652, wideM=7, outM=5.2)], bow=dict(sun=[11, 262], atM=17690, lat=0, upM=16, size=120, strength=.5)),
                     dict(fromM=WALL[1] + 6, toM=17990, side='left', footM=7.6, highM=10, leanM=1.7, everyM=9, spray=.5, seed=19, full=[])]      # (and it goes on weeping, less and less)
    S['mountainRoad']['waterfalls'] = [dict(name='Haystack Falls', fromM=HAYSTACK - 14, toM=HAYSTACK + 14, heightM=34, widthM=6, spacingM=7), dict(name='Baring Falls', fromM=26233, toM=26245, heightM=16, widthM=4, spacingM=6), dict(name='East Side Tunnel falls', fromM=EAST[1] + 26, toM=EAST[1] + 40, heightM=20, widthM=3, spacingM=7)]
    f = lambda n, la, lo, up, dn, w: dict(name=n, lat=near(la, lo)[0], lon=near(la, lo)[1], upM=up, downM=dn, widthM=w, wetM=18, bold=.95, liftM=2.5)
    S['mountainRoad']['waterfalls'] += [f('Bird Woman Falls', 48.70803, -113.74762, 200, 170, 22), f('Oberlin Falls', 48.6997, -113.7234, 90, 60, 12), f('Piegan Falls', 48.71, -113.6781, 120, 60, 10)] + valley()
    S['bridges'] = [{'fromM': ARCHES - 23, 'toM': ARCHES + 23, 'name': 'Triple Arches', 'style': 'arches', 'side': 1}, {'fromM': 26216, 'toM': 26262, 'name': 'Baring Creek Bridge', 'arch': True, 'creek': {'name': 'Baring Creek', 'widthM': 7}}]
    S['mountainRoad']['guardwalls'] = [{'fromM': LOOP - 420, 'toM': WEST[0] - 6, 'dropM': 3, 'segmentM': 5.4, 'openingM': .5}, {'fromM': WEST[1] + 6, 'toM': OBERLIN + 60, 'dropM': 2.5, 'segmentM': 5.4, 'openingM': .5}, {'fromM': 20860, 'toM': EAST[0] - 6, 'dropM': 2.5, 'segmentM': 5.4, 'openingM': .5}, {'fromM': EAST[1] + 6, 'toM': SIYEH + 60, 'dropM': 2.5, 'segmentM': 5.4, 'openingM': .5}, {'fromM': 26880, 'toM': 27560, 'dropM': 3, 'segmentM': 5.4, 'openingM': .5}]
    S['lookouts'] += [{'atM': LOOP + 70, 'side': 'left', 'widthM': 9, 'lengthM': 40, 'style': 'gravel'}, {'atM': BIGBEND + 30, 'side': 'right', 'widthM': 9, 'lengthM': 40, 'style': 'gravel'}]
    P += [put('gs_coach', BIGBEND + 24, 'right', 9, facing='along', rot=0, clearM=2, **KEEP), put('gs_coach', LOOP + 62, 'left', 9, facing='along', rot=180, clearM=2, **KEEP)]
    # fallen blocks at the foot of the wall, never in the lane
    for k, (m, a, s) in enumerate(((14960, 'gs_wornrocka', .8), (15100, 'gs_wornrockb', .8), (15960, 'gs_wornrockc', .55), (16140, 'gs_wornrockb', .9), (19520, 'gs_wornrockb', .9), (20080, 'gs_wornrocka', 1.1))): P.append(put(a, m, 'left', 8.8, rot=k * 53 % 180 - 90, scale=s, y=-.15, clearM=1, **KEEP))
    FIR = ('subfir0', 'subfir1', 'espruce0'); S['treeRows'] += [loose(LOOP + 190, 14400, 9, 22, 15, FIR, .15, 'right'), loose(14540, 14900, 8.6, 20, 26, FIR, .2, 'right'), loose(15260, 15880, 9, 24, 30, FIR, .2, 'right', scale=.9), loose(16320, 16640, 9, 24, 38, FIR, .2, 'right', scale=.8), loose(18000, 18900, 9, 26, 60, FIR, .2, 'right', scale=.65)]
    S['viewLanes'] += [lane(LOOP - 90, LOOP + 170, 110), lane(14880, 15260, 60), lane(15890, 16310, 60), lane(16650, 20200, 60)]
    S['boards'] += [board(WALL[0] - 170, 'info', 'Weeping Wall', 'Road wet'), board(ARCHES - 130, 'info', 'Triple Arches'), board(BIGBEND - 60, 'info', 'Big Bend')]


def valley():
    """White threads down the gullies on the far side of the valley, found in the shaped land."""
    from citylib.grid_edit import Grid
    from amalfi.ground import sampler
    h = sampler(Grid(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'routes/scenes/goingtothesun-terrain.grid.bin.gz'))); C = []
    for a, b in ((7900, 11300), (14700, 20000), (21000, 25200), (26300, 30500)):
        for m in range(a, b, 90):
            x0, y0 = W.xy(*W.at(m)); i = W._i(m); fx, fy = W.D[i]; e = W.ele(m)
            for s in ((1,) if m > 26000 else (1, -1)):
                for q in range(320, 1500, 60):
                    x, y = x0 + fy * s * q, y0 - fx * s * q; g = lambda u, v: float(h(*W.ll(u, v))); z = g(x, y); gx, gy = (g(x + 25, y) - g(x - 25, y)) / 50, (g(x, y + 25) - g(x, y - 25)) / 50; st = math.hypot(gx, gy)
                    if st < .85 or z < e + 10 and s < 0: continue
                    nx, ny = gx / st, gy / st; hollow = (g(x - ny * 35, y + nx * 35) + g(x + ny * 35, y - nx * 35)) / 2 - z
                    if hollow > 4: C.append((round(hollow * st / (1 + q / 1200), 3), *W.ll(x, y)))
    C.sort(reverse=True); out = []
    for v, la, lo in C:
        if all(math.hypot((la - q['lat']) * 111320, (lo - q['lon']) * 73500) > 620 for q in out): out.append(dict(name=f'Snowmelt {len(out) + 1}', lat=la, lon=lo, upM=230, downM=300, widthM=9 + len(out) % 3 * 4, wetM=18, bold=.8, liftM=2.5))
        if len(out) >= 12: break
    return out
