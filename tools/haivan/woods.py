"""What grows where, a chapter at a time: palms by the lagoon, wet forest in the cloud, pines and silver grass on the granite, forest at the fall, open slopes over the bay, palms at Nam Ô. The engine's trees are named in js/engine/routes.js."""
from . import way
from .ground import GATE


def row(a, b, side, sp, every, lat, scale=1., gap=.15, **o): return {'fromM': a, 'toM': b, 'everyM': every, 'lateralM': lat, 'species': sp, 'sides': side, 'scale': scale, 'gap': gap, **o}


def apply(S, api):
    V = S['vegetation']; Z = V['zones']; Z['steep'] = [1.4, 2.3]
    Z['bands'] = [{'maxM': 45, 'mix': {'cocotero': .4, 'almendro': .3, 'guamo': .3}}, {'maxM': 230, 'mix': {'guamo': .5, 'mango': .2, 'guadua': .2, 'platano': .1}}, {'mix': {'roble': .45, 'guamo': .25, 'sarro': .2, 'encenillo': .1}}]
    mix = {k: 1 for b in Z['bands'] for k in b['mix']}; Z['broadleaf'] = Z['conifer'] = Z['alpine'] = Z['bands'][1]['mix']; Z['roles']['giants'] = '|'.join(mix); Z['roles']['snag'] = Z['roles']['regrowth'] = ['guamo0', 'guamo1']
    st = lambda a, b, m, share=.9, reach=120: {'fromM': a, 'toM': b, 'reachM': reach, 'share': share, 'mix': m}
    Z['stands'] = [st(4200, 5300, {'guamo': .5, 'mango': .5}), st(5300, 6000, {'guadua': 1}), st(6300, 7600, {'roble': .5, 'mango': .5}), st(7600, 8900, {'sarro': .5, 'encenillo': .5}), st(9300, 10300, {'roble': 1}), st(10300, 11200, {'guadua': .8, 'sarro': .2}), st(11900, 12500, {'encenillo': .5, 'sarro': .5}),
                   st(13000, 15400, {'eucalipto': 1}), st(15800, 16700, {'roble': .5, 'sarro': .5}), st(17600, 19000, {'eucalipto': .5, 'guamo': .5}), st(19000, 21400, {'mango': .55, 'guayacan': .25, 'gualanday': .2})]
    S['suite']['trees'].update(guayacan0='guayacan', gualanday0='gualanday')
    A, C, P, F = ['almendro0', 'almendro1'], ['cocotero0', 'cocotero1'], ['eucalipto0'], ['guayacan0']
    S['treeRows'] = [row(250, 1420, 'right', C, 17, 13.5, 1.05, .25), row(660, 1360, 'left', A, 24, 9.8, .9, .2), row(24140, 24440, 'both', C, 21, 10.5, 1., .25), row(1360, 1590, 'left', C, 19, 9.6, 1., .25), row(2140, 3260, 'right', C, 26, 10.5, 1., .3), row(21900, 22980, 'both', F, 37, 9.4, 1., .3), row(1010, 1330, 'left', F, 41, 9.8, 1., .1), row(2160, 3260, 'right', F, 58, 11, 1.05, .2), row(4300, 5100, 'right', F, 90, 11, 1., .2), row(18700, 21720, 'right', F + ['gualanday0'], 52, 10.5, 1.05, .25), row(19880, 20310, 'both', F + ['guayacan0', 'gualanday0'], 13.5, 7.6, 1.12, .04), row(24160, 24420, 'left', F, 44, 10, 1., .1), row(24450, 25150, 'left', C, 15, 11.8, 1.1, .3), row(24450, 25230, 'right', C, 26, 10.4, 1., .35), row(13500, 15300, 'right', P, 34, 13, .8, .35)]
    # the views: the wood stands back on the valley's side
    from .land import Land
    G = Land(); v = lambda m: -1 if G.over(m, -26) < G.over(m, 26) else 1; L = []
    clear = lambda a, b, near=70: [L.append({'lat': way.at(m, v(m) * r)[0], 'lon': way.at(m, v(m) * r)[1], 'widthM': w}) for m in range(a, b, 16) for r, w in ((13, 18), (28, 24), (50, 34), (82, 40)) if r < near + 20]
    for a, b in ((3340, 4060), (4540, 4720), (5130, 5480), (5960, 6260), (8960, 9240), (11500, 11930), (13040, 14700), (14780, 15720), (16290, 16420), (16860, 17500), (18120, 18320), (18540, 18700), (19160, 19260), (19500, 19920), (20140, 20260), (21120, 21280)): clear(a, b)
    L += [{'fromM': 0, 'toM': 2120, 'widthM': 60}, *[{'lat': way.at(m, -r)[0], 'lon': way.at(m, -r)[1], 'widthM': 46} for m in range(2120, 3320, 30) for r in (28, 60, 95)], *[{'lat': way.at(m, 14)[0], 'lon': way.at(m, 14)[1], 'widthM': 14} for m in range(2120, 3240, 12)], {'fromM': GATE - 540, 'toM': GATE - 40, 'widthM': 16}, {'fromM': GATE - 60, 'toM': GATE + 230, 'widthM': 90}, {'fromM': 24300, 'toM': round(way.END), 'widthM': 120}]
    L += [{'lat': way.latlon(x, z)[0], 'lon': way.latlon(x, z)[1], 'widthM': 90} for x in range(1500, 2060, 70) for z in range(5380, 6700, 70)]
    L += [{'lat': way.at(16392, r)[0], 'lon': way.at(16392, r)[1], 'widthM': 44} for r in (14, 30, 46, 62)]; L += [{'lat': way.at(m, 14)[0], 'lon': way.at(m, 14)[1], 'widthM': 20} for m in range(11500, 11720, 14)]; import math; ex, ez = way.plan(GATE + 40); L += [{'lat': way.latlon(ex + math.sin(math.radians(b)) * r, ez - math.cos(math.radians(b)) * r)[0], 'lon': way.latlon(ex + math.sin(math.radians(b)) * r, ez - math.cos(math.radians(b)) * r)[1], 'widthM': 60} for b in range(136, 232, 12) for r in (70, 120, 170, 220, 280)]; S['viewLanes'] = L
