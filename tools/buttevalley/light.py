"""The last hour (the owner's choice): the sun behind the rider in the west, gold sinking to the last red, and a storm that stands in the east behind the buttes. js/engine/routes.js has the engine's own light and its cloud deck (storm-deck.js); this is what phones see."""


def apply(S, api):
    S['timeOfDay'] = 'golden'; S['lighting'] = {'windowM': 6000, 'shade': [1, .62], 'sun': {'elev': 15, 'az': 282}, 'tune': {'elev': 15, 'az': 282, 'top': '#4a5f86', 'horizon': '#d9b79a', 'sun': '#ffca8c', 'hemiSky': '#dcd6dc', 'hemiGround': '#b0684a', 'hemiI': 1.4, 'sunI': 3.0, 'exposure': 1.08}}
    L = lambda a, b, **o: {'fromM': a, 'toM': b, 'to': o}
    S['rideLight'] = [L(4000, 9000, elev=12, az=284, sun='#ffbe78', horizon='#d8a888', top='#455577', sunI=3.0), L(10500, 14000, elev=9, az=287, sun='#ffac60', horizon='#cc9680', top='#3e4a6a', sunI=3.0), L(16500, api['END'] - 400, elev=6, az=291, sun='#ff8e4c', horizon='#c97e6a', top='#3a4262', hemiI=1.35, sunI=2.9)]
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Sunset before the storm', 'clouds': 'High cloud at sunset', 'rain': 'The storm breaks'}}
    S['atmosphere'].update(haze=.22)
