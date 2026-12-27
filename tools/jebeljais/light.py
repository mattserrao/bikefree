"""Gold at sunrise in the wadi, the sun shining up along it; clear morning by the first bends, blue ridges round the top (the owner's choice). js/engine/routes.js has the engine's own light; this is what phones see."""


def apply(S, api):
    S['timeOfDay'] = 'morning'; S['lighting'] = {'windowM': 6000, 'shade': [1, .62], 'sun': {'elev': 11, 'az': 104}, 'tune': {'elev': 11, 'az': 104, 'top': '#3f6fae', 'horizon': '#f4cfa0', 'sun': '#ffc47c', 'hemiSky': '#dfe2ec', 'hemiGround': '#a88c6c', 'hemiI': 1.5, 'sunI': 2.7, 'exposure': 1.08}}
    L = lambda a, b, **o: {'fromM': a, 'toM': b, 'to': o}
    S['rideLight'] = [L(2600, 6400, elev=18, az=110, sun='#ffdba6', horizon='#f0d8b8', top='#3a74ba', sunI=2.9), L(8000, 14000, elev=27, az=118, sun='#fff0d4', horizon='#dfe0dc', top='#2f70c2', sunI=2.9), L(17000, 24000, elev=35, az=128, sun='#fff6e6', horizon='#cfdcea', top='#2766bc', sunI=2.9)]
    S['farLand']['desert'] = True
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Sunrise after winter rain', 'clouds': 'High winter cloud', 'rain': 'A rare winter shower'}}
    S['rocks'] = {**S.get('rocks', {}), 'kind': 'bedded', 'amount': 0, 'crags': 0, 'veg': 0}
    S['atmosphere'].update(fogNearM=6000, fogFarM=90000, haze=.24); S['vista']['haze'] = {'strength': .34, 'rangeM': 15000, 'falloffM': 1300, 'blue': .75}
    S['palette'].update(grass='#8c8068', meadow='#8e8268', rock='#857d72', cliff='#7c746a', cutRock='#948a7c', scree='#958b7c', sand='#b5a68c', water='#4c8a86', shallowWater='#9cb8a8', farmland='#6f9040', forest='#6f8044', canopy='#66763e', shrub='#857d5c', village='#b0a28a', farTint='#98a8c4', farTintAmount=.42)
