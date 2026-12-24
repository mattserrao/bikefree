"""The green half in acts: shade trees over coffee, a bamboo tunnel, open dairy hills with wax palms, then the cloud forest closing in: mossy oaks, tree ferns, silver yarumos.
The planter's names stay the packs' (roble, encenillo, guamo …), which the Classic world draws; the engine grows its own for them (js/engine/routes.js, trees)."""
OAK, ENC, FERN, YAR, GUA, SHADE, EUC, PALM, PLA = ('roble0',), ('encenillo0', 'encenillo1'), ('sarro0', 'sarro1'), ('yarumo0',), ('guadua0', 'guadua1'), ('guamo0', 'guamo1'), ('eucalipto0',), ('palmacera0', 'palmacera1', 'palmacera2'), ('platano0', 'platano1')


def loose(a, b, lo, hi, every, sp, gap=.1, side='both', **o): return {'fromM': a, 'toM': b, 'lateralM': lo, 'latToM': hi, 'everyM': every, 'species': list(sp), 'gap': gap, **({'side': side} if side != 'both' else {}), **o}


def apply(S, api):
    V = S['vegetation']; Z = V['zones']; Z['broadleafMaxM'] = 0; Z['maxSlope'] = 1.05; Z['sinkM'] = .5
    # (three or four kinds in a place: every kind more is a draw or two along the whole view, and as many again in the shadows)
    Z['bands'] = [{'maxM': 2450, 'mix': {'guamo': .56, 'yarumo': .22, 'platano': .22}, 'wet': {'guadua': .6, 'yarumo': .4}, 'sunny': {'guamo': .7, 'platano': .3}},
                  {'maxM': 2680, 'mix': {'encenillo': .44, 'eucalipto': .28, 'yarumo': .28}, 'wet': {'yarumo': .4, 'encenillo': .6}},
                  {'maxM': 3180, 'mix': {'roble': .62, 'sarro': .20, 'yarumo': .18}, 'wet': {'sarro': .5, 'roble': .5}}, {'maxM': 3345, 'mix': {'encenillo': .86, 'frailejon': .14}}, {'mix': {'frailejon': 1}}]
    Z['broadleaf'] = {'guamo': .6, 'yarumo': .4}; Z['conifer'] = {'eucalipto': 1}; Z['town'] = {'guamo': .7, 'platano': .3}
    Z['crowns'] = {**Z['crowns'], 'roble': [6.4, 5.6], 'encenillo': [4.6, 3.2], 'yarumo': [4.6, 9], 'guamo': [6.6, 4.6], 'sarro': [3.2, 3.4], 'frailejon': [1.1, .9]}
    S['treeTileM'] = 1200; S['treelineM'] = 3900
    V['windows'].update(everyM=760, at=[1350, 2700, 4700, 7500, 8900, 9900, 11760, 12830, 14150, 15500, 17030, 18100, 20250, 21050, 23300, 25550, 28600], atLengthM=300, keep=.10)
    S['viewLanes'] = [{'fromM': 1040, 'toM': 1260, 'widthM': 24}, {'fromM': 7420, 'toM': 7600, 'widthM': 22}, {'fromM': 9250, 'toM': 9430, 'widthM': 20}, {'fromM': 10500, 'toM': 10700, 'widthM': 24}, {'fromM': 11690, 'toM': 11860, 'widthM': 40}, {'fromM': 12770, 'toM': 12900, 'widthM': 22}, {'fromM': 18030, 'toM': 18180, 'widthM': 30},
                       {'fromM': 25490, 'toM': 25620, 'widthM': 22}, {'fromM': 31180, 'toM': 31350, 'widthM': 34}, {'fromM': 32500, 'toM': api['END'], 'widthM': 17}] + [{'fromM': m - 55, 'toM': m + 26, 'widthM': 40} for m in (8240, 22350, 24720, 26620, 29330)]
    # trees the rider passes close by, never in a line
    S['treeRows'] = [loose(620, 6300, 8, 24, 34, SHADE, .2), loose(700, 6300, 7, 15, 62, PLA, .3), loose(1500, 9900, 9, 30, 150, YAR, .2),
                     loose(6440, 6900, 5.9, 8.6, 5.2, GUA, .05), loose(6440, 6900, 9, 20, 11, GUA, .1),                      # the bamboo tunnel
                     loose(8280, 8620, 8, 22, 9, FERN, .15), loose(8330, 8500, 13, 46, 7, GUA + YAR, .1), loose(8330, 8500, 10, 40, 16, SHADE, .2), loose(9500, 10400, 8, 24, 40, EUC, .2),
                     loose(11000, 14900, 9, 30, 92, ENC, .3), loose(13050, 13650, 6.8, 10, 11, EUC, .1),                      # an avenue of old gums
                     loose(15150, 15750, 7.4, 16, 17, ENC, .2), loose(16650, 17480, 12, 75, 15, PALM, .15),             # the wax palms' pasture
                     loose(18250, 18800, 8, 22, 26, EUC + ENC, .25), loose(19500, 20600, 8, 26, 40, ENC, .25),
                     loose(20700, 24500, 7.4, 20, 17, OAK, .12), loose(20900, 29000, 6.9, 13, 19, FERN, .2), loose(24900, 29000, 7.4, 20, 19, OAK, .15), loose(28900, 30100, 7.4, 17, 25, ENC, .2), loose(21200, 28800, 9, 24, 78, YAR, .2),
                     loose(23420, 24180, 6.4, 9.5, 9, OAK, .1), loose(27150, 27950, 5.8, 15, 5.5, FERN, .1), loose(27150, 27950, 15, 30, 8, FERN, .15),      # a tunnel of old oaks; a gully of tree ferns
                     loose(26900, 27080, 6.2, 11, 5, GUA, .1, scale=.42),      # chusque, the cloud forest's own small bamboo
                     loose(29000, 30900, 7.2, 20, 18, ENC, .2, scale=.72)]
    S['suite']['trees'] = {**S['suite']['trees']}
    clear([(m - 60, m + 30) for m in (8240, 22350, 24720, 26620, 29330)] + [(28420, 28960)], S)


def clear(gaps, S):
    """No planted row runs in front of a waterfall, or across the clearing at km 28.7."""
    out = []
    for r in S['treeRows']:
        parts = [(r['fromM'], r['toM'])]
        for a, b in gaps: parts = [q for f, t in parts for q in ((f, min(t, a)), (max(f, b), t)) if q[1] - q[0] > 1]
        out += [{**r, 'fromM': f, 'toM': t} for f, t in parts]
    S['treeRows'] = out
