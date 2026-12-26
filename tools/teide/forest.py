"""The pines in their chapters: tall old ones over rust-brown needles with a forester's hut in a glade; the first look-out over the sea of cloud; the burnt forest, black trunks in new green under the fire watch's tower; the great look-out of km 8.6; the high edge with its red cinder, hives and flowers."""
import random
from . import way as W
from .build import put


def lookout(S, m, side, cars=0, scope=True):
    """a balcony of stone over the drop, its floor level with the road"""
    y = W.ele(m); put(S, 'td_vista', m, side, 13.4, rot=180, y=round(y - .20, 2), lean=round((W.ele(m + 6) - W.ele(m - 6)) / 12 * (1 if side == 'left' else -1), 4), foot=False)
    if scope: put(S, 'td_catalejo', m + 2.2, side, 17.0, y=round(y - .10, 2), rot=180)
    put(S, 'td_letrero0', m - 10, side, 8.0)


def apply(S, api):
    R = random.Random(812); I = lambda n, m, sd, l, **o: put(S, n, m, sd, l, **o)
    # a hut in a glade
    I('td_refugio', 3296, 'left', 15.5, y=round(W.ele(3296) - .15, 2)); I('td_lena', 3282, 'left', 12, rot=90); I('td_lena', 3277, 'left', 14.5, rot=90); I('td_mesa', 3310, 'left', 11); I('burro', 3316, 'left', 13, rot=40); [I('td_muro', m, 'left', 21) for m in range(3270, 3322, 6)]
    for m, sd, l in ((1960, 'left', 9), (2470, 'left', 9.5), (3920, 'right', 10), (4300, 'left', 10)): I('td_lena', m, sd, l, rot=90)
    lookout(S, 4990, 'left'); lookout(S, 8602, 'left'); lookout(S, 8627, 'left'); lookout(S, 10800, 'left')
    I('td_remate', 13700.6, 'right', 4.72)
    # after the fire
    for i, m in enumerate(range(5420, 8260, 74)): sd = ('left', 'right')[i % 2]; I(('td_tronco', 'td_tocon', 'td_tocon')[i % 3], m + R.uniform(-12, 12), sd, R.uniform(8.5, 14) + (3 if i % 3 == 0 else 0), rot=R.randrange(360), scale=round(R.uniform(.9, 1.35), 2))
    I('td_torre', 6886, 'right', 14, y=round(W.ele(6886) - .2, 2)); I('td_letrero3', 6868, 'right', 8); I('td_mesa', 6902, 'right', 11)
    # between the look-outs: a pitch kiln, a water gallery, goats on the red cinder
    I('td_horno', 9075, 'right', 14, y=round(W.ele(9075) - .32, 2)); I('td_letrero5', 9058, 'right', 8); I('td_lena', 9091, 'right', 11, rot=90)
    I('td_galeria', 10190, 'right', 12.0, y=round(W.ele(10190) + .1, 2)); I('td_letrero6', 10176, 'right', 8); I('td_mesa', 10203, 'right', 9)
    S['herdSpots'] = [{'atM': m, 'side': sd, 'lat': l, 'kind': ['goatBrown', 'goatWhite'], 'count': n, 'spreadM': 9, 'walk': .25} for m, sd, l, n in ((9720, 'left', 10, 6), (11510, 'left', 10, 9), (13180, 'left', 11, 7))]
    # the high edge: hives, then the red spires, thicker towards the crater
    I('td_colmenas', 12404, 'right', 13, y=round(W.ele(12404) - .28, 2)); I('td_letrero2', 12390, 'right', 8.5); I('td_mesa', 12418, 'right', 10.5)
    def flowers(a, b, n, seed, sides=('left', 'right'), lo=7.2, hi=30):
        r = random.Random(seed)
        for _ in range(n):      # (in families, a tall one with its young round it)
            m, sd, l = r.uniform(a, b), r.choice(sides), lo + (hi - lo) * r.random() ** 1.6
            for k in range(r.choice((2, 3, 4, 5))): put(S, 'td_taji' if r.random() < .74 else 'td_mata', m + r.uniform(-3.2, 3.2), sd, max(lo, l + r.uniform(-2.6, 2.6)), scale=round(r.uniform(.72, 1.28), 2), rot=r.randrange(360))
    flowers(11700, 12380, 14, 1); flowers(12440, 14290, 46, 2, sides=('left',)); flowers(12440, 14290, 24, 12, sides=('right',), hi=14); flowers(14660, 15140, 14, 3, lo=8); flowers(20400, 21330, 26, 4, lo=8, hi=36); flowers(21560, 22400, 14, 5, lo=9, hi=34); flowers(24300, 24900, 12, 6, lo=9)
    def garden(m, sd, n, seed, along=17, deep=13, lo=7.4):
        """a whole slope of them close to the road, the tall ones behind"""
        r = random.Random(seed)
        for i in range(n): l = lo + deep * r.random() ** .8; put(S, 'td_taji' if r.random() < .85 else 'td_mata', m + r.uniform(-along, along), sd, l, scale=round(.7 + .5 * (l - lo) / deep + r.uniform(0, .3), 2), rot=r.randrange(360))
    for i, (m, sd, n) in enumerate(((12560, 'right', 26), (12760, 'left', 30), (13180, 'left', 34), (13330, 'right', 24), (13480, 'left', 28), (13800, 'left', 26), (13960, 'right', 26), (14150, 'left', 26), (20500, 'left', 24), (21060, 'right', 26), (22240, 'left', 22), (21920, 'right', 26), (19340, 'right', 24), (15960, 'right', 18), (17470, 'left', 18))): garden(m, sd, n, 40 + i)
    def broom(a, b, n, seed, yellow=.3, lo=8.0, hi=46, keep=()):
        r = random.Random(seed)
        for _ in range(n):
            m, sd, l = r.uniform(a, b), r.choice(('left', 'right')), lo + (hi - lo) * r.random() ** 1.5
            if any(p < m < q and s in (sd, 'both') for p, q, s in keep): continue
            for k in range(r.choice((1, 2, 3))): put(S, 'td_codeso' if r.random() < yellow else 'td_retama', m + r.uniform(-4, 4), sd, max(lo, l + r.uniform(-3, 3)), scale=round(r.uniform(.6, 1.35), 2), rot=r.randrange(360))
    broom(9300, 12380, 70, 21, .7); broom(12380, 14270, 90, 22, .4); broom(14650, 15160, 26, 23); broom(18350, 20500, 60, 24, .15, lo=9, hi=70); broom(20500, 22480, 110, 25, .25, keep=((21400, 21510, 'left'),)); broom(22760, 23450, 46, 26); broom(23680, 24880, 80, 27, .3)
    # where the road was cut into the hill: bare rock, dark in the woods, red on the edge
    c = lambda a, b, sd, hi, col, col2, seed: {'fromM': a, 'toM': b, 'side': sd, 'footM': 6.6, 'maxM': hi, 'minM': 1.2, 'backM': 8, 'bedM': (1.9, 2.4, 1.6)[seed % 3], 'jointM': 9, 'deepM': .7, 'color': col, 'color2': col2, 'wet': 0, 'seed': seed, 'phone': .075}
    S['rockCuts'] = [c(1700, 1900, 'right', 6, '#1b1615', '#29211f', 3), c(4360, 4500, 'right', 7, '#1b1615', '#29211f', 5), c(5740, 5860, 'right', 6, '#121010', '#1d1918', 8), c(8780, 8900, 'right', 7, '#261715', '#38231d', 11), c(11720, 11900, 'right', 8, '#261715', '#38231d', 14), c(12860, 13080, 'right', 8, '#2c1e1a', '#443126', 17), c(13540, 13680, 'right', 7, '#2c1e1a', '#443126', 19), c(2010, 2230, 'left', 7, '#1b1615', '#29211f', 23), c(3060, 3230, 'right', 5, '#1b1615', '#29211f', 25), c(9430, 9570, 'right', 6, '#241614', '#35211b', 27), c(10380, 10580, 'right', 8, '#241614', '#35211b', 29), c(13400, 13520, 'right', 6, '#2c1e1a', '#443126', 31)]
    # trees one by one where the wood stands back: black ones above the great look-out, wide old ones on the red edge
    r_ = lambda a, b, e, lat, to, sd, sp, k=1.: {'fromM': a, 'toM': b, 'everyM': e, 'lateralM': lat, 'latToM': to, 'sides': sd, 'species': sp, 'scale': k, 'gap': .2}
    S['treeRows'] += [r_(7960, 8500, 13, 11, 60, 'right', ['scots0', 'scots1']), r_(8500, 8760, 12, 12, 70, 'right', ['scots0', 'scots1']), r_(9360, 9620, 20, 13, 50, 'right', ['alarch0']), r_(10360, 10640, 22, 17, 55, 'right', ['alarch0']), r_(6940, 7300, 22, 14, 60, 'right', ['scots0', 'scots1']), r_(5960, 6100, 18, 12, 50, 'right', ['scots0', 'scots1'])]
    # the bare slope before the great look-out: single black trees that lived through it
    r = random.Random(77); S['grandTrees']['phone'].update(pinoquemado='scots0', pinocumbre='alarch0'); S['grandTrees']['trees'] += [[m + r.randrange(-9, 9), (-1 if i % 5 in (1, 3) else 1) * round(r.uniform(9.5, 34), 1), 'pinoquemado', round(r.uniform(.6, 1.15), 2)] for i, m in enumerate(range(7930, 8490, 17))] + [[m, l, 'pinocumbre', k] for m, l, k in ((8722, 16, .9), (8764, 24, 1.1), (8806, 13, .8), (8851, 21, 1.05), (8905, 15, .95), (8962, 19, 1), (12660, 24, .9), (12720, 34, 1.05), (10470, 26, 1))]
