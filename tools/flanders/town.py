"""Oudenaarde (ridden out and home on the same street: one set of houses for both), its town hall over the finish, and the villages: Melden, Berchem, the hamlet under the Koppenberg, Etikhove."""
import json, os
TOWN = ['trapgevel', 'stadshuis', 'trapgevelsteen', 'brouwershuis', 'krulgevel', 'trapgevel', 'gildehuis', 'krulgevel', 'trapgevelsteen', 'stadshuis']
DORP = ['dorpshuis', 'dorpssteen', 'dorpswit', 'dorpshuis', 'dorpswit', 'dorpscafe', 'dorpssteen']
OUT = 640      # (where the town's houses end)
VILLAGES = [(5210, 5800), (9560, 9740), (11085, 11282), (11335, 11490, None, {'sides': ['right']}), (11505, 11680, None, {'sides': ['right']}), (11715, 11930), (18345, 18560), (27190, 28070)]


def apply(S, api):
    W, END, put, pinned, old_town = api['way'], api['END'], api['put'], api['pinned'], api['old_town']
    S['paving'] = [q for q in S['paving'] if False]; S['road']['zones'] = [z for z in S['road']['zones']]
    dorp = [(a, b, DORP[i % 3:] + DORP[:i % 3], *(r[1:] or ({},))) for i, (a, b, *r) in enumerate(VILLAGES)]
    old_town(S, [(112, OUT, TOWN), (2, 108, ['gildehuis', 'trapgevelsteen', 'krulgevel', 'trapgevel', 'trapgevelsteen', 'stadshuis'], {'walkM': 11.5})] + dorp, region='vlaanderen', seed=73, sun=(13, 238), baked='golden', strings=False,
             colours={'top': '#4a86c8', 'horizon': '#dcd8cc', 'sun': '#ffd8a4', 'hemiSky': '#e8e8e6', 'hemiGround': '#929070'}, hemiI=1.6, sunI=3.1, exposure=1.08, saturation=.98, air=.4, lines=True, bounce=.26)
    for q in S['oldTown']['stretches']:
        if q['fromM'] > 1000: q['walkM'] = 1.6
        if 11000 < q['fromM'] < 12000: q['kerb'] = False      # (cobbles with earth beside them, no concrete strip)
    S['oldTown']['strings'] = [[20, 100, 16], [150, 600, 38]]; S['oldTown']['thinShadow'] = True; S['oldTown']['trims'] = [[a, c] for (a, _), c in zip(S['oldTown']['trims'], ('#e8b52e', '#c23a30', '#e8b52e', '#3a6fa8', '#f0ead8'))]
    home = [(END - m1, END - m0) for m0, m1 in ((0, OUT),)]; S['lighting']['fine']['zones'] += [[home[0][0] - 40, home[0][1] + 40]]
    # the same street on the way home: its road and paving as on the way out
    S['paving'] = [{**q, 'pattern': 'sett', 'color': '#9a9184'} if q['fromM'] < 1000 else {**q, 'reachM': 8.5, 'pattern': 'sett', 'color': '#8f8678'} for q in S['paving']]
    for q in S['paving']:
        if q['fromM'] == 8: q['reachM'] = 34
    for q in S['paving']:
        if q['fromM'] in (11335, 11505): q['reachM'] = 4      # (green inside the ring of the road)
    S['frontRow'] = {'sets': []}      # (houses the region's set has no model for: the map's own walls, not the neighbours')
    S['paving'] += [{'fromM': END - 108, 'toM': END, 'reachM': 44, 'color': '#9a9184', 'pattern': 'sett'}, {'fromM': END - OUT, 'toM': END - 108, 'reachM': 13, 'color': '#9a9184', 'pattern': 'sett'}, {'fromM': 0, 'toM': 8, 'reachM': 44, 'color': '#9a9184', 'pattern': 'sett'}]
    Z = S['road']['zones']; sq = {'surface': 'fresh', 'tone': .92, 'warm': .1, 'centre': .9}; Z = [z for z in Z if z['fromM'] < END - OUT]; Z[-1]['toM'] = END - OUT; Z.append({**sq, 'fromM': END - OUT, 'toM': END}); S['road']['zones'] = Z
    # the Markt: the town hall straight ahead of the finish, the great church's tower over the roofs beside it
    h = (W.head(20) + 180) % 360; k = W.kx; import math; a = math.radians(h); la, lo = W.at(0)
    spot = lambda f, r: (round(la + (math.cos(a) * f - math.sin(a) * r) / 111319.49, 6), round(lo + (math.sin(a) * f + math.cos(a) * r) / k, 6))
    S['place'] += [pinned('vl_stadhuis', *spot(54, 1), (h + 180) % 360, clearM=30, scale=1.12), pinned('vl_walburga', *spot(118, -78), (h + 200) % 360, clearM=40, scale=1.7)]
    S['place'].append(pinned('vl_podium', *spot(1.2, 0), (h + 180) % 360, y=.64, clearM=0))      # (where the road ends)
    api['spot'] = spot; api['markt'] = h
    S['places']['none'] = [[*spot(66, 0), 46], [*spot(130, -78), 44], *[[*W.at(m, r), 28] for m in (4, 40, 76, 106) for r in (-32, 32)], [*spot(14, -34), 30], [*spot(14, 34), 30], *[[*spot(f, r), q] for f, r, q in ((66, -80, 42), (66, 80, 46), (120, 20, 60), (120, 100, 50), (150, -110, 50), (20, -72, 34), (20, 74, 34))], [*W.at(11385, 14), 34], [*W.at(11440, -34), 40], [*W.at(11610, -30), 30], [*W.at(18668, 14), 13], [*W.at(11802, 12), 10], [*W.at(10452, -24), 20], [*W.at(5520, -24), 18], [*W.at(5709, 9), 9]]
    S['places']['none'] += json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'none.json')))      # (works, halls and blocks of flats close to the road in the valley and at Kwaremont, each by its middle)
    S['places']['lanes'] = False
    S['sights'] = [dict(name='Oudenaarde’s town hall', lat=spot(62, 0)[0], lon=spot(62, 0)[1], heightM=55, wideM=32, minDeg=3), dict(name='St Walburga’s tower', lat=spot(118, -78)[0], lon=spot(118, -78)[1], heightM=156, wideM=16, minDeg=1.5)]
    S['finishView'] = {**S['finishView'], 'bearingDeg': round(h), 'side': 'left', 'liftM': 4, 'pushM': 0, 'pitchDeg': -9, 'coastM': 14}
    S['roadStub'] = {'lengthM': 4, 'markings': 'fr'}
    # what stands on the Markt and at the kerb
    P = S['place']; P += [put('vl_vaten', m, sd, l, clearM=2, rot=r) for m, sd, l, r in ((30, 'left', 9.5, 0), (52, 'right', 9.8, 30), (78, 'left', 9.6, 70), (96, 'right', 9.4, 10))]
    P += [put('vl_vlaggenlijn', m, 'right', 0, facing='along', overRoad=True, pinned=True, clearM=0) for m in (128, 262, 372, 470, 560)]
