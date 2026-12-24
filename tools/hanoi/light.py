"""[hanoi treatment, 23 Dec 2026] Hanoi: the evening, the same from start to finish (owner: "Lantern-lit evening all the way"). The sky is js/engine/routes.js "hanoi"; here is what the city does with it, and the older look that phones draw."""
from hanoi import TAY


def apply(S, api):
    TOP, HOR = '#22417c', '#e6a27c'; CB = S['cityBlocks']
    CB.update(nightGlow=.42, treeLight=.75, litK=1.25, lightCellM=4.5, roadFill={'min': .34, 'r': 12, 'color': '#ffbf88'})
    CB['lightSpots'] = [{'atM': 3070, 'side': 'left', 'lat': 80, 'r': 60, 'p': .5}, {'atM': 17120, 'side': 'right', 'lat': 9, 'r': 26, 'p': .7}, {'atM': 17197, 'side': 'right', 'lat': 14, 'r': 30, 'p': .7}, {'atM': 983, 'side': 'right', 'lat': 8, 'r': 26, 'p': .8}]
    CB['riverLights'] = {'box': [21.0775, 105.8070, 21.0385, 105.8480], 'cellM': 8, 'level': TAY, 'sky': ['#1b2f5a', '#7a5f78'], 'k': 1, 'soft': True}      # (West Lake and Trúc Bạch hold the shore's lights)
    S['timeOfDay'] = 'midday'; S['lighting'] = {'baked': 'midday', 'sun': {'elev': 9, 'az': 262}, 'windowM': 5000, 'tune': {'elev': 46, 'az': 238, 'top': TOP, 'horizon': HOR, 'sun': '#ffc6a0', 'hemiSky': '#c6cbd4', 'hemiGround': '#b49a84', 'hemiI': 1.16, 'sunI': .32, 'exposure': 1.06}, 'wet': {'hemi': .85, 'exposure': .97, 'top': '#26324c', 'horizon': '#7d7f97', 'sky': '#aab6d0', 'ground': '#6f6a70'}}      # (tune's elev and az: the sun has set)
    S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.1, 'contrast': .08, 'warm': .35, 'lift': .01, 'sun': 1.0, 'sky': 1.0}}; S['palette'].update(water='#24406a', shallowWater='#3f5f7c', farTint='#8a88a8', farTintAmount=.3, village='#8d8a86', villageAmount=.9)
    S['atmosphere'] = {'fogNearM': 1500, 'fogFarM': 15000, 'airDensity': .00016, 'airFalloff': .0014}; S['vista']['haze'] = {'strength': .4, 'rangeM': 8000, 'falloffM': 500, 'blue': .45}; S['placeGlow'] = .95
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Lantern light', 'clouds': 'Low cloud, city glow', 'rain': 'Lanterns in the rain'}}
    S['fireworks'] = {'atM': 60, 'side': 'left', 'lat': 0, 'reachM': 260, 'seconds': 26}; S['treeTileM'] = 512      # (fewer, larger tiles of wild trees: they were 85 draws at the start)
    S['noGantryM'] = [983, 3070, 17150]
