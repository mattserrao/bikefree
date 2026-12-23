"""[paris treatment, 23 Dec 2026] Paris: the light part. apply(S, api): S the scene so far; api: END, FIN, z(a, b, **o), it(asset, m, side, lat=…, **o), put, at, pinned, R, ROOT (tools/france_scenes.py, end of paris()).
One lap from late sun to the blue hour: the sky is js/engine/ride-light.js (js/engine/routes.js "paris"); here is what the city does with it: lamps that come on, a set piece over the last straight, fireworks at the line."""


def apply(S, api):
    END = api['END']
    CB = S['cityBlocks']
    # the lamps' and shop fronts' light on the street, all following one evening (toolbox/city/live-light.js); lightHighM: the Butte stands 100 m over the river
    CB.update(live=True, streetLight=1.0, nightGlow=.42, lightHighM=[25, 112], treeLight=.62, roadFill={'min': .34, 'r': 12, 'color': '#ffcb92'})
    S['description'] = S['description'].replace('A gold July evening.', 'It sets out in late gold, the sun goes down on the Butte, and the last kilometres are ridden under the lamps.')
    # nine jets over the last straight, from behind the rider to the Arc and beyond, their colours left hanging over the finish
    S['flypast'] = {'fromM': 15540, 'atM': 15700, 'path': [[-900, 60, 210], [-250, 14, 118], [250, 4, 92], [900, 0, 118], [2300, -40, 300], [3400, -120, 520]], 'mps': 92, 'lingerS': 75, 'scale': 1.7, 'gapM': 12}
    S['fireworks'] = {'atM': 16130, 'side': 'right', 'lat': 0, 'reachM': 260, 'seconds': 28}
    S['finishView'].pop('viewDeg', None)
