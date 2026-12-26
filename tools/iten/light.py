"""Dawn in the dust at the bottom, thin clear light at the top: what phones see (js/engine/routes.js has the engine's own keys), and the road's surface. Camera turns: tools/sights/glances.json."""


def apply(S, api):
    END = api['END']; Lt = S['lighting']; Lt.pop('baked', None); Lt.pop('windowM', None); Lt['sun'] = {'elev': 9, 'az': 100}; Lt['tune'] = {'elev': 9, 'az': 100, 'top': '#6f93bc', 'horizon': '#f2d2a6', 'sun': '#ffcf94', 'hemiSky': '#ecdcc8', 'hemiGround': '#b08a66', 'hemiI': 1.35, 'sunI': 1.9, 'exposure': 1.06}
    S['rideLight'] = [{'fromM': 1500, 'toM': 7600, 'to': {'elev': 24, 'az': 116, 'top': '#4583c4', 'horizon': '#e6dcc8', 'sun': '#ffe6bc', 'hemiSky': '#eae6dc', 'sunI': 2.3}}, {'fromM': 9000, 'toM': 17500, 'to': {'elev': 42, 'az': 150, 'top': '#2468bc', 'horizon': '#d3e3f0', 'sun': '#fff2dc', 'hemiSky': '#eceff4', 'hemiGround': '#a39c8c', 'hemiI': 1.3, 'sunI': 2.3, 'exposure': 1.06}}]
    S['weather']['labels'] = {'clear': 'Dawn dust to thin air', 'clouds': 'Clouds over the Rift', 'rain': 'A shower off the highlands'}
    S['road']['zones'] = [{'fromM': 0, 'toM': S['road']['zones'][0]['toM'], 'surface': 'patched', 'tone': 1.12, 'warm': .22, 'pavedM': 6.2, 'centre': .7, 'patches': .4, 'edges': False}]
    S['palette'].update(grass='#9a8c4c', meadow='#a8965a', sand='#b06a48', cutRock='#a65a40', cliff='#8f523c', rock='#8a5a44')
    # what the ride is for, for whoever counts the sights
    from . import plan, way
    A = lambda m, r: dict(zip(('lat', 'lon'), way.at(m, r))); S['sights'] = [{'name': 'The Kerio Valley', **A(24760, 5200), 'topM': 1230, 'wideM': 9000}, {'name': 'The waterfall', **A(plan.FALL, -plan.FALL_LAT), 'topM': 2285, 'wideM': 60}, {'name': 'The great wall', **A(20500, -230), 'topM': 2340, 'wideM': 900}, {'name': 'Tambach’s track', **A(plan.TRACK['m'], plan.TRACK['right']), 'heightM': 7, 'wideM': 140}]
