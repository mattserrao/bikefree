"""Two streams in the valley, with bamboo wheels that lift their water to the fields."""
from . import layout, way


def apply(S, api):
    S['streams'] = [{'name': n, 'path': [list(way.at(*p)) for p in P], 'widthM': 5.2, 'minRoadM': 9, 'belowRoadM': 2.0, 'bedM': .7, 'color': '#1f5a50', 'riffle': .3, 'mirror': '#2f4a2c', 'bank': False, 'foam': 0, 'roadKeepM': 9} for n, P in layout.STREAMS.items()]
    I = S['roadKit']['items']
    for k, (m, l) in enumerate(layout.WHEELS):
        sd = 'left' if l < 0 else 'right'; I.append({'asset': 'gia', 'atM': m, 'side': sd, 'lat': abs(l) - 3.2, 'foot': False}); I.append({'asset': 'guong', 'atM': m, 'side': sd, 'lat': abs(l) - 3.2, 'foot': False, 'spin': {'rpm': 2.2 + .3 * k, 'up': 3.7}})
