"""The great bent bridge: cast in one curve over open water (js/world/toolbox/structures/box-girder.js), what stood in front of its view gone, the camera's three looks at it."""
from atlantic.ground import PIERS

FROM, TO = 19390, 19780


def apply(S, api):
    W = api['way']; S['bridges'][0] = {'fromM': FROM, 'toM': TO, 'style': 'haunch', 'piers': PIERS, 'mainPiers': [19525, 19650], 'girder': {'midM': 2.4, 'pierM': 8.5, 'sidePierM': 3.6, 'wideM': 10.4, 'footM': 5}}
    S['bridgeColors'] = {'structure': '#b9b9b2', 'rail': '#c4c9c9'}; S['verge']['markers']['climbs'] = [{'name': 'Storseisundet', 'fromM': FROM - 60, 'toM': 19590}]
    for g in S['mountainRoad']['guardwalls']:
        if g['toM'] == 19446: g['toM'] = FROM - 4
        if g['fromM'] == 19724: g['fromM'] = TO + 4
    for g in S['mountainRoad']['guardwalls']: g['joined'] = True
    for c in S['raceDay']['crowd']:
        if c['name'] == 'Storseisundet': c.update(fromM=TO + 14, toM=TO + 150)
    S['place'] = [p for p in S['place'] if not (p.get('atM') is not None and FROM - 230 < p['atM'] < TO + 12 and p['asset'] in ('no_svarock', 'no_flagg'))]
    for b in S['boards']:
        if b['title'] == 'Storseisundbrua': b.update(atM=19165, side='right', lines=['390 m'])      # (it stood before the bridge)
    S['noGantryM'] = [{'start': 19220}]      # (it stood in the first side view of the bridge)
    at = lambda m, r=0: W.at(m, r)
    import finish
    finish.glances()['atlantic'] = [dict(name=n, fromM=a, toM=b, lat=at(m, r)[0], lon=at(m, r)[1], topM=t, maxDeg=d, backM=k, wideDeg=w, easeM=e, clearM=110) for n, a, b, m, r, t, d, k, e, w in (
        ('The harbour at Hustad', 3190, 3325, 3340, -150, 2, 38, 2, 45, 0), ('The long inlet', 4808, 4985, 4960, -420, 2, 54, 2, 50, 0), ('The sands at Farstad', 8130, 8440, 8560, -520, 2, 40, 2, 70, 0), ('The harbour at Skotten', 10460, 10640, 10680, -170, 2, 42, 2, 50, 0), ('The fjord', 13260, 13560, 13700, 420, 2, 34, 2, 80, 0),
        ('Storseisundet Bridge', 18380, 18650, 19570, 0, 30, 26, 1, 70, -14), ('Storseisundet Bridge', 18840, 19140, 19570, 0, 30, 34, 1, 80, -12), ('Storseisundet Bridge', 19190, 19385, 19560, 0, 30, 24, 1, 60, -8))]
    S['sights'] = [dict(name='Storseisundet Bridge', lat=at(19585)[0], lon=at(19585)[1], heightM=32, wideM=390, minDeg=3)]
