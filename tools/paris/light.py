"""[paris treatment, 23 Dec 2026] Paris: the light part. apply(S, api): S the scene so far; api: END, FIN, z(a, b, **o), it(asset, m, side, lat=…, **o), put, at, pinned, R, ROOT (tools/france_scenes.py, end of paris()).
One lap from late sun to the blue hour: the sky is js/engine/ride-light.js (js/engine/routes.js "paris"); here is what the city does with it: lamps that come on, a set piece over the last straight, fireworks at the line."""


def apply(S, api):
    END = api['END']
    CB = S['cityBlocks']
    # the lamps' and shop fronts' light on the street, all following one evening (toolbox/city/live-light.js); lightHighM: the Butte stands 100 m over the river
    CB.update(live=True, streetLight=1.0, nightGlow=.42, lightHighM=[25, 112], treeLight=.7, litK=1.7, roadFill={'min': .4, 'r': 13, 'color': '#ffcb92'})
    CB['lightSpots'] = [{'lat': 48.86103, 'lon': 2.33585, 'r': 95, 'p': .75}, {'lat': 48.8616, 'lon': 2.3345, 'r': 60, 'p': .5}, {'lat': 48.86547, 'lon': 2.32113, 'r': 105, 'p': .5}, {'lat': 48.87378, 'lon': 2.29504, 'r': 90, 'p': .55}]
    CB['lightSpots'] += [{'atM': m, 'side': 'right', 'lat': l, 'r': 30, 'p': .5} for m in range(11940, 12240, 45) for l in (26, 62)]      # (the gardens' edge by the Concorde)
    S['noGantryM'] = [*S.get('noGantryM', []), 15800]      # (nothing between the sprint and the Arc but the line itself)
    # the Tower glitters as the ride turns into the Concorde: stars over all of it, at its own place and size (models/paris/champs.json ch_sparkle)
    T = [q for q in S['street']['items'] if q['asset'] == 'ch_eiffel']
    if T: S['street']['items'].append({**T[0], 'asset': 'ch_sparkle'}); CB['sparkle'] = {'asset': 'ch_sparkle', 'fromM': 14690, 'toM': 15040, 'aboveM': 62}
    CB.update(reachM=600, reachFree=[[3500, 5450]])      # (blocks off the ride are drawn 600 m away, those along it 1,200; everything from the Butte)
    S['description'] = S['description'].replace('A gold July evening.', 'It sets out in late gold, the sun goes down on the Butte, and the last kilometres are ridden under the lamps.')
    # nine jets over the last straight, from behind the rider to the Arc and beyond, their colours left hanging over the finish
    S['flypast'] = {'fromM': 15540, 'atM': 15700, 'path': [[-900, 40, 170], [-250, 8, 84], [250, 2, 66], [900, 0, 104], [2000, -30, 235], [3400, -120, 520]], 'mps': 92, 'lingerS': 75, 'scale': 1.7, 'gapM': 12}
    S['fireworks'] = {'atM': 16130, 'side': 'right', 'lat': 0, 'reachM': 260, 'seconds': 28}
    S['finishView'].pop('viewDeg', None); S['avenue']['link'] = {'left': 7.6, 'right': 7, 'walkL': 0, 'walkR': 34}; CB['lightSpots'] += [{'lat': a, 'lon': b, 'r': 27, 'p': .8} for a, b in [(48.871455, 2.302888), (48.87163, 2.302334), (48.871805, 2.301781), (48.871981, 2.301227)]]      # (the avenue between the line and the start, 170 m, which the finish looks up: a road of its own, not a bulge of the lanes coming down)
    for q in S['avenue']['stretches']:
        if q['fromM'] >= 10480 and q['toM'] <= 10660 and q['left'] > 15: q.update(left=7.1, walkL=0, beyondL='none')
    # riders of the city's own evening club beside you when no race is on; the boards' lettering turned to the rider, with this lap's own numbers
    S['company'] = 5
    for b in S['boards']:
        b['front'] = True; b['lines'] = [{'16,3 km · Butte Montmartre': '16,2 km · Butte Montmartre', '1,1 km · 5,5 %': '1,3 km · 4,5 %'}.get(q, q) for q in b.get('lines', [])]
