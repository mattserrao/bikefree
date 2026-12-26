"""The groundwork: which of the first build's things stay, the weather, what grows where."""
from . import plan as P, way as W

GONE = ('te_falls', 'te_factory', 'te_factory2', 'te_arch', 'te_rows', 'te_drain', 'te_lawn', 'te_stall', 'te_baskets', 'te_weigh', 'as_banca', 'te_tuktuk', 'te_tuktukb', 'te_tuktukg', 'te_teashop', 'te_shelter', 'te_bus')


def apply(S, api):
    END = api['END']; S['kits'] = ['models/nextregions/tea.json', 'models/nuwaraeliya/tea.json']; S['place'] = [p for p in S['place'] if p['asset'] not in GONE]; S['placeReachM'] = {'te_kmpost': 160, 'te_lamp': 420}
    S['terrainBuild'] = {'note': 'built by tools/nuwaraeliya/land.py from the survey’s grid'}; S.pop('osm', None); S['places'] = {'buildingsM': 950, 'landcoverCellM': 20, 'trimM': 5.6}
    S['weather']['mist'] = {'fromM': 15200, 'rampM': 1500, 'toM': 18500, 'fadeM': 1500, 'amount': .8, 'closeM': 420, 'grey': .7}; S['weather']['labels']['clear'] = 'Gold on the tea, mist at the top'
    S['homes'].update(yardFlat=.6, dropM=140); S['homes']['map'] = True
    V = S['vegetation']; Z = V['zones']; V['windows'] = {**V['windows'], 'keep': .3}; a, b = P.WOOD
    Z['bands'] = [{'maxM': 1880, 'mix': {'eucalipto': .84, 'guamo': .10, 'sarro': .06}}, {'mix': {'encenillo': .58, 'roble': .24, 'sarro': .18}}]; Z['broadleaf'] = {'encenillo': .6, 'roble': .22, 'sarro': .18}; Z['town'] = {'gualanday': .2, 'pino': .5, 'eucalipto': .3}
    # the wood in stretches of its own: tree ferns, low mossy crowns, bearded oaks, then all of them, close
    Z['stands'] = [{'fromM': p, 'toM': q, 'reachM': 150, 'share': .92, 'mix': m} for p, q, m in ((a - 100, 16050, {'encenillo': .75, 'sarro': .25}), (16050, 16700, {'sarro': .72, 'encenillo': .28}), (16700, 17420, {'roble': .85, 'encenillo': .15}), (17900, b, {'encenillo': .6, 'sarro': .4}))]; V['forestDensity'] = .95
    S['treeRows'] = [r(a + 60, b - 100, 9.5, 'both', ('encenillo0', 'sarro0', 'encenillo1'), 15, latToM=17, scale=.62, gap=.25) for r in (api['row'],)]; S['treeTileM'] = 800
    S['mountainRoad']['culverts'] = {}; S['mountainRoad'].pop('culverts'); S['poles'] = {**S['poles'], 'spacingM': 46}; S['scrub'] = {**S['scrub'], 'perHa': 40}
    for q in S['mountainRoad']['guardwalls']: q.update(segmentM=6, footFlush=True)
    for q in S['boards']: q['front'] = True
    S['road']['zones'] = [{**z, 'pavedM': 6.4} for z in S['road']['zones']]; S['paving'] = []
