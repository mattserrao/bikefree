"""The groundwork: which of the first build's things stay, the weather, what grows where."""
from . import plan as P, way as W

GONE = ('te_falls', 'te_factory', 'te_factory2', 'te_arch', 'te_rows', 'te_drain', 'te_lawn', 'te_stall', 'te_baskets', 'te_weigh', 'as_banca', 'te_tuktuk', 'te_tuktukb', 'te_tuktukg', 'te_teashop', 'te_shelter', 'te_bus')


def apply(S, api):
    END = api['END']; S['kits'] = ['models/nextregions/tea.json', 'models/nuwaraeliya/tea.json']; S['place'] = [p for p in S['place'] if p['asset'] not in GONE]; S['placeReachM'] = {'te_kmpost': 160, 'te_lamp': 420}
    S['terrainBuild'] = {'note': 'built by tools/nuwaraeliya/land.py from the survey’s grid'}; S.pop('osm', None); S['places'] = {'buildingsM': 950, 'landcoverCellM': 20, 'trimM': 5.6}
    S['weather']['mist'] = {'fromM': 15200, 'rampM': 1500, 'toM': 20600, 'fadeM': 600, 'amount': .8, 'closeM': 420, 'grey': .7}; S['weather']['labels']['clear'] = 'Gold on the tea, mist at the top'
    S['homes'].update(yardFlat=.6, dropM=140); S['homes']['map'] = True; S['homes']['without'] = ['sl_glass']
    V = S['vegetation']; Z = V['zones']; V['windows'] = {**V['windows'], 'keep': .3}; a, b = P.WOOD
    Z['bands'] = [{'maxM': 1880, 'mix': {'eucalipto': .84, 'guamo': .10, 'sarro': .06}}, {'mix': {'encenillo': .40, 'roble': .40, 'sarro': .20}}]; Z['broadleaf'] = Z['orchard'] = {'eucalipto': .94, 'sarro': .06}; Z['town'] = {'gualanday': .2, 'pino': .5, 'eucalipto': .3}
    # the wood in stretches of its own: tree ferns, low mossy crowns, bearded oaks, then all of them, close
    Z['stands'] = [{'fromM': p, 'toM': q, 'reachM': 150, 'share': .92, 'mix': m} for p, q, m in ((a - 100, 16050, {'encenillo': .70, 'sarro': .30}), (16050, 16700, {'roble': .45, 'sarro': .55}), (16700, 17420, {'roble': .85, 'encenillo': .15}), (17420, b, {'roble': .4, 'encenillo': .3, 'sarro': .3}))]; V['forestDensity'] = .95
    S['treeRows'] = [r(a + 60, b - 100, 9.5, 'both', ('encenillo0', 'sarro0', 'encenillo1'), 15, latToM=17, scale=.62, gap=.25) for r in (api['row'],)]; S['treeRows'] += [api['row'](a + 200, b - 60, 8.2, 'both', ('sarro0', 'sarro1'), 27, latToM=12, scale=.55, gap=.3)]; S['treeTileM'] = 800
    S['mountainRoad']['culverts'] = {}; S['mountainRoad'].pop('culverts'); S['poles'] = {**S['poles'], 'spacingM': 46}; S['scrub'] = {**S['scrub'], 'perHa': 40, 'kinds': {'bracken': 1}}
    for q in S['mountainRoad']['guardwalls']: q.update(segmentM=6, footFlush=True, footM=0)
    for q in S['boards']: q['front'] = True
    S['noHerds'] = True
    # the stack of bends above the falls
    look = {'color': '#7b7462', 'cope': '#b5ad9b', 'coursesM': 420, 'offM': 5.0, 'parapetM': .74, 'leanM': .5, 'verge': '#4c5c2c', 'vergeLowM': .16, 'earth': True, 'maxM': 12, 'pierM': 8, 'minDropM': 1.0, 'blunt': True}; A, B = P.WALLS; marks = [A - 7, *P.TIPS, B + 7]
    from .height import at as h
    def hill(sd):
        out = []; g = 1 if sd == 'right' else -1
        for m in range(A, B, 5):
            if h(m, 14 * g) > h(m, -14 * g) and min(abs(m - q) for q in P.TIPS) > 30:
                if out and m - out[-1][1] <= 5: out[-1][1] = m
                else: out.append([m, m])
        return [[p - 4, q + 4] for p, q in out if q - p > 15]
    S['terraceWalls'] = [{'fromM': A, 'toM': B, 'side': sd, **look, 'gaps': hill(sd)} for sd in ('left', 'right')]; q = S['terraceWalls'][0]; S['terraceWalls'][:1] = [{**q, 'toM': 2234}, {**q, 'fromM': 2236, 'toM': 2420, 'leanM': .06, 'maxM': 5, 'minDropM': -4}, {**q, 'fromM': 2420, 'toM': 2446, 'minDropM': -4, 'leastM': 6}, {**q, 'fromM': 2446}]      # (km 2.24–2.41, over the highest slope: a low wall on a green bank)
    S['hairpinWalls'] = {**S['hairpinWalls'], 'skip': [[A, B]]}; S['groundMesh'] = {'fineCells': 48, 'fineRoad': True, 'wallFeet': True, 'abreast': True, 'easeM': [6.5, 13], 'terraces': [[a + 7, b - 7] for a, b in zip(marks, marks[1:])]}
    g = S['mountainRoad']['guardwalls'][0]; S['mountainRoad']['guardwalls'] = [{**g, 'fromM': a, 'toM': b, 'minRunM': 18} for a, b in ((g['fromM'], A - 6), (B + 6, 8340), (8960, g['toM']))] + [{**g, 'fromM': 8340, 'toM': 8950, 'dropM': .8, 'minRunM': 60}]
    S['roadStub'] = {**S.get('roadStub', {}), 'lengthM': 4}
    S['road']['zones'] = [{**z, 'pavedM': 6.4} for z in S['road']['zones']]; S['paving'] = []
