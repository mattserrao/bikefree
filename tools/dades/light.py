"""An afternoon that turns to gold (the owner's choice): the sun stands behind the rider's left shoulder and goes down in the west, so that fingers, gorge and hairpins are lit from the front. js/engine/routes.js has the engine's own light; this is what phones see."""


def apply(S, api):
    S['timeOfDay'] = 'afternoon'; S['lighting'] = {'windowM': 6000, 'shade': [1, .62], 'sun': {'elev': 40, 'az': 228}, 'tune': {'elev': 40, 'az': 228, 'top': '#2f74c4', 'horizon': '#e6dccc', 'sun': '#fff0d4', 'hemiSky': '#e8eaee', 'hemiGround': '#b08c70', 'hemiI': 1.5, 'sunI': 2.8, 'exposure': 1.06}}
    L = lambda a, b, **o: {'fromM': a, 'toM': b, 'to': o}
    S['rideLight'] = [L(6000, 13000, elev=32, az=238, sun='#ffe6bc', horizon='#ecdcc4', sunI=2.9), L(16000, 21000, elev=25, az=246, sun='#ffdba4', horizon='#f0d6b0', sunI=2.9), L(24000, 27200, elev=19, az=253, sun='#ffcf8c', horizon='#f4cd9c', sunI=2.9), L(27600, api['END'], elev=13, az=260, sun='#ffbe74', horizon='#f8c48a', top='#3f70b4', sunI=2.7)]
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Afternoon into gold', 'clouds': 'Cloud off the Atlas', 'rain': 'Spring rain'}}
    S['rocks'] = {**S.get('rocks', {}), 'kind': 'bedded', 'amount': 0, 'crags': 0, 'veg': 0}; S['snowLineM'] = 3300
    S['palette'].update(grass='#a8764e', meadow='#a5784c', rock='#a8603f', cliff='#9c5438', cutRock='#b06a48', scree='#a86f50', sand='#bd8a64', water='#4a857c', shallowWater='#8fae94', farmland='#7d9a48', forest='#a5704a', canopy='#8a8a50', village='#b0744e')
