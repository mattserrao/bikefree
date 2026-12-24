"""The Scheldt's valley and the farms between the hills: poplars in rows, pollard willows along the ditches, square farms, white farmhouses with their barns, tracks between the fields. The fields themselves are the engine's (js/engine/land-fields.js)."""
KNO, POP, ELM, BEU, HAW = ('knotwilg0', 'knotwilg1'), ('peuplier0', 'peuplier1'), ('ash0', 'ash1'), ('beech0', 'beech1'), ('hawthorn0', 'hawthorn1')


def apply(S, api):
    W, END, put, pinned, row = (api[k] for k in ('way', 'END', 'put', 'pinned', 'row')); P = S['place']; S['treeTileM'] = 960
    V = S['vegetation']; V['forestDensity'] = .55; V['windows'] = {**V.get('windows', {}), 'everyM': 500, 'lengthM': 260, 'reachM': 420}; V['zones']['bands'] = [{'mix': {'ash': .32, 'beech': .22, 'fieldmaple': .14, 'eik': .2, 'peuplier': .12}, 'wet': {'knotwilg': .35, 'peuplier': .4, 'ash': .25}}]
    along = lambda a, b, l, sd, sp, e, s=1.0, **o: row(a, b, l, sd, sp, e, scale=s, **{'gap': .06, **o}); ring = lambda a, b, l0, l1, sp, gap, s=1.0: {'ring': [list(W.at(m, l)) for m, l in ((a, l0), (b, l0), (b, l1), (a, l1))], 'species': list(sp), 'spacingM': gap, 'edgeM': .5, 'scale': s}
    S['treeRows'] = S['treeRows'] + [
        # out of town and over the river
        along(680, 860, 9, 'both', ELM, 15, .9), along(930, 1320, 9, 'both', POP, 14, .9), along(1450, 1820, 9.5, 'both', ELM, 16, .9),
        # the long straight past the works: poplars both sides, then the ditches
        along(1960, 3080, 9, 'both', POP, 12, 1.0), along(3260, 3390, 8.2, 'right', KNO, 9.5, .95), along(3800, 3900, 8.2, 'right', KNO, 9.5, .95), along(3300, 3860, 14, 'left', POP, 13, 1.05), along(4020, 4500, 8.2, 'both', KNO, 10, 1.0), along(4620, 5120, 8.6, 'right', KNO, 9, 1.0), along(4650, 5100, 9.5, 'left', POP, 14, .95),
        along(5860, 6060, 8.4, 'both', KNO, 9, .95), along(6100, 6560, 9.2, 'left', POP, 13, 1.05), along(6640, 7300, 8.4, 'right', KNO, 10, .95, gap=.15), along(7320, 7720, 9, 'both', ELM, 17, .85), along(7780, 8020, 8.2, 'left', KNO, 9, 1.0),
        along(8120, 8440, 8.2, 'both', KNO, 9, 1.05), along(8480, 9060, 9.4, 'right', POP, 12, 1.05), along(9110, 9520, 8.2, 'both', KNO, 10, 1.0), along(9780, 10260, 8.6, 'left', KNO, 9.5, 1.0),
        # down from the Paterberg and along the Molenbeek
        along(14080, 14560, 8.8, 'right', HAW, 12, .95, gap=.3), along(15080, 15220, 8.4, 'both', KNO, 10, .95, gap=.12), along(15240, 15540, 9.6, 'both', POP, 12, 1.05), along(15600, 16100, 8.4, 'left', KNO, 9.5, 1.0), along(16520, 17340, 9.2, 'right', POP, 13, 1.0), along(17000, 17330, 8.4, 'left', KNO, 9, 1.0), along(17420, 18300, 8.4, 'both', KNO, 11, .95, gap=.18),
        # over the ridge and between the climbs
        along(20620, 20840, 9, 'right', ELM, 15, .95), along(21080, 21560, 8.8, 'both', BEU, 15, .85), along(21640, 22080, 8.8, 'left', HAW, 11, .95, gap=.3), along(23720, 24060, 9, 'both', POP, 13, .95), along(24120, 24380, 8.4, 'both', KNO, 9, .95),
        along(25480, 26080, 9.2, 'right', ELM, 18, .9), along(26160, 26760, 9, 'left', BEU, 14, .85), along(26860, 27160, 8.8, 'both', HAW, 12, .95, gap=.25), along(28210, 28520, 9, 'right', POP, 13, 1.0), along(28100, 28520, 9, 'left', POP, 13, 1.0), along(28600, 29320, 8.4, 'right', KNO, 9.5, 1.0), along(28840, 29340, 9.4, 'left', POP, 14, .95), along(29420, 29980, 8.4, 'both', KNO, 10, .95, gap=.12), along(30900, 31080, 9, 'right', POP, 13, .95),
        # rows out in the land, away from the road
        *[ring(m, m + 7, l0, l1, sp, g, s) for m, l0, l1, sp, g, s in ((3155, 14, 190, POP, 8, 1.0), (3945, -190, -14, KNO, 8, 1.0), (6085, 14, 210, KNO, 8, 1.0), (7755, -230, -14, POP, 8, 1.05), (9085, 14, 240, POP, 8, 1.0), (10285, -200, -14, KNO, 8, 1.0), (12625, 14, 170, POP, 8, .95), (15565, 14, 180, KNO, 8, 1.0), (16485, -210, -14, KNO, 8, 1.0), (17385, 14, 200, POP, 8, 1.0), (21605, 14, 180, POP, 8, .95), (22125, -190, -14, ELM, 13, .9), (26125, 14, 220, POP, 8, .95), (26825, -200, -14, ELM, 13, .9), (28785, 14, 220, KNO, 8, 1.0), (29385, -230, -14, POP, 8, 1.0))]]
    sp = api['spot']; grove = lambda f, r, w, d: {'ring': [list(sp(f + a, r + c)) for a, c in ((-d, -w), (d, -w), (d, w), (-d, w))], 'species': ['beech1', 'ash1'], 'spacingM': 11, 'edgeM': .5, 'scale': .85}
    S['treeRows'] += [grove(96, 58, 26, 13), grove(70, 60, 18, 12), grove(84, -44, 9, 22), grove(58, -52, 14, 10), grove(140, 10, 40, 14)]      # (limes behind the town hall, where the map has flats)
    H = lambda asset, m, sd, off, turn=0, **o: dict(asset=asset, atM=m, side=sd, offM=off, turn=turn, **o); L = S['homes']['place']
    farm = lambda m, sd, kind, off=17: [H('vl_vierkant', m, sd, off)] if kind == 'v' else [H('vl_hoeve', m, sd, off), H('vl_schuur', m + 24, sd, off + 8, 90), H('vl_stal', m - 17, sd, off + 14)] if kind == 'h' else [H('vl_laag', m, sd, off - 3), H('vl_stal', m + 14, sd, off + 5)]
    for m, sd, k in ((3560, 'left', 'v'), (4320, 'left', 'l'), (6300, 'right', 'h'), (6980, 'left', 'l'), (8300, 'right', 'v'), (8800, 'left', 'h'), (9330, 'left', 'l'), (10180, 'right', 'h'), (12560, 'right', 'l'), (13010, 'left', 'v'), (14380, 'left', 'h'), (15140, 'right', 'l'), (15880, 'right', 'v'), (16760, 'left', 'h'), (17600, 'right', 'l'), (20480, 'left', 'h'), (21240, 'right', 'l'), (21900, 'right', 'v'), (22880, 'right', 'h'), (23900, 'left', 'l'), (24560, 'left', 'h'), (25600, 'left', 'v'), (26440, 'right', 'l'), (28320, 'right', 'h'), (28960, 'left', 'l'), (29660, 'left', 'v'), (30300, 'right', 'h')): L += farm(m, sd, k)
    # (April: an orchard in blossom on both sides of the road)
    S['treeRows'] += [along(14700, 15060, l, 'both', ('walnut0', 'walnut1'), 7, .95, gap=.03) for l in (8.6, 14.5, 20.5)]
    P += [put('vl_hop', m, sd, 14.6, facing='along', clearM=0) for m in range(16256, 16496, 12) for sd in ('left', 'right')]
    # a second orchard over the ridge, and trees at the ends of the town's pavement
    S['treeRows'] += [along(20860, 21060, l, 'both', ('walnut0', 'walnut0'), 7.5, .95, gap=.03) for l in (8.8, 15, 21)] + [along(644, 672, l, 'both', ('tilleul0', 'tilleul0'), 9, .8) for l in (8.5,)]
    # apples on wires, and hay lying out, where the valley would run on without a change
    S['homes']['fields'] = [dict(fromM=a, toM=c, side=sd, offM=[o, p], asset=list(k), crop=1 if k[0] == 'fm_meli' else 0, extras=.3, plotM=80) for a, c, sd, o, p, k in ((2120, 2520, 'right', 13, 44, ('fm_meli',)), (3410, 3770, 'right', 14, 80, ('fm_rotoballe', 'fm_trattore')), (5880, 6050, 'left', 13, 60, ('fm_rotoballe',)), (7340, 7700, 'left', 14, 46, ('fm_meli',)), (17440, 17580, 'left', 13, 50, ('fm_rotoballe', 'fm_trattore')), (26120, 26420, 'right', 13, 44, ('fm_meli',)), (30560, 30900, 'right', 14, 60, ('fm_rotoballe',)))]
