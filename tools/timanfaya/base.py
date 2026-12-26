"""The scene's groundwork: which files it reads, its ground, its sea, what of the islands' shared dressing stays."""
from timanfaya.surface import BOX


def apply(S, api):
    S['terrainBuild'] = {'note': 'built by tools/timanfaya/land.py'}; S['sea'] = True; S['oceanSide'] = 'left'; S['water'] = {'lakeReachM': 1500}; S['coastRocks'] = False
    S['palette'].update(water='#1c5a86', shallowWater='#3f93a8', sand='#1d1d20', grass='#5b5140', meadow='#6e5244', rock='#3f3533', cliff='#5c3a30')
    S['places'] = {'buildingsM': 60, 'liftsM': 0, 'powerM': 0, 'landcoverCellM': 16, 'trimM': 5.4}; S.pop('osm', None); S.pop('relief', None)
    S['landPaint'] = {'file': 'textures/land/timanfaya.webp', 'box': BOX, 'nearM': 3.9}
    S['vegetation'].update(forestDensity=.0, vergeDensity=.04, coverBoost=.12, bareAboveM=9000); S['vegetation']['zones'].update(broadleaf={'palmizio': 1}, conifer={'palmizio': 1}, alpine={'palmizio': 1}); Z = S['vegetation']['zones']; [d.update({k: 'malpais0' for k, v in d.items() if v == 'tajinaste'}) for d in (Z['roles'], Z['swap'])]; S['vegetation']['cover'] = ['aulaga', 'cerrillo', 'aulaga']; S['suite'] = {**S['suite'], 'vergeCards': {**S['suite']['vergeCards'], 'density': .02, 'flowers': 0}}
    S['homes'].update(villages=[], place=[], fields=[]); S['noHerds'] = True; S['roadStub'] = {'lengthM': 4, 'markings': 'it'}; S['atmosphere'].update(haze=.10)
    S['weather'] = {**S['weather'], 'labels': {'clear': 'From white noon into a night of fire', 'clouds': 'High cloud, red sun', 'rain': 'Rain on hot lava'}}
    S['sound'] = {'note': 'a cockerel in Yaiza, the trade wind, camel bells, water dripping in the dark, surf, then the mountain', 'base': {'woods': .0, 'open': .5}}
    S['paving'] = []; S['lighting']['tune'].update(top='#2468bc'); S['timeOfDay'] = 'morning'
