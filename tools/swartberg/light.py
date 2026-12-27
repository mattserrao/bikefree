"""An afternoon that sinks (the owner's choice): high in the north over the gorge, gold from the west along the bends below Die Top. js/engine/routes.js has the engine's own light; this is what phones see."""


def apply(S, api):
    S['timeOfDay'] = 'afternoon'; S['lighting'] = {'windowM': 6000, 'shade': [1, .62], 'sun': {'elev': 38, 'az': 52}, 'tune': {'elev': 38, 'az': 52, 'top': '#2c6cbc', 'horizon': '#e8dcc6', 'sun': '#fff0d4', 'hemiSky': '#e8ebf0', 'hemiGround': '#b4906e', 'hemiI': 1.5, 'sunI': 2.8, 'exposure': 1.06}}
    L = lambda a, b, **o: {'fromM': a, 'toM': b, 'to': o}
    S['rideLight'] = [L(900, 7600, elev=38, az=-2), L(7600, 10700, elev=34, az=-26, sun='#ffecca', sunI=2.9), L(10700, 14000, elev=31, az=-48, sun='#ffe4b6', horizon='#ecdcc0', sunI=2.9), L(14000, 17200, elev=26, az=-68, sun='#ffdba2', horizon='#f0d6ae', sunI=2.9), L(17200, 20400, elev=18, az=-82, sun='#ffc987', horizon='#f5cb98', top='#3a6eb4', sunI=2.8)]
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Afternoon into gold', 'clouds': 'Thunderheads over the Karoo', 'rain': 'A Karoo cloudburst'}}
    S['rocks'] = {**S.get('rocks', {}), 'kind': 'bedded', 'amount': 0, 'crags': 0, 'veg': 0}
    S['palette'].update(grass='#a08e66', meadow='#a8946c', rock='#a5644a', cliff='#9a573e', cutRock='#ad6a4c', scree='#ab8060', sand='#c2a47e', water='#55807a', shallowWater='#93ab96', farmland='#8f9a5c', forest='#8c8258', canopy='#7f7a4e', shrub='#928a68', hay='#bca268', village='#bfa27c')
