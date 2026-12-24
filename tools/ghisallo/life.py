"""The storm of leaves in the hairpins (the owner's set piece, 24 Dec 2026), the woods' colours, what the eye is led to, the view over the chapel at the end."""
import finish

CHAPEL = (45.924442, 9.268243)      # east of the line, thirty metres from where it stands: the square, the chapel and the lake below in one view (the owner: larger and closer)


def apply(S, api):
    END, FIN = api['END'], api['FIN']
    # chestnut gold, but not alone: beech copper, maple red, ash and oak still half green
    Z = S['vegetation']['zones']; Z['bands'][1].update(mix={'castagno': .46, 'beech': .30, 'fieldmaple': .24}, sunny={'castagno': .62, 'fieldmaple': .38}, shady={'castagno': .40, 'beech': .60})
    Z['bands'][2]['mix'] = {'beech': .44, 'castagno': .34, 'fieldmaple': .22}; Z['broadleaf'] = {'castagno': .4, 'beech': .35, 'fieldmaple': .25}
    T = S['suite']['trees']; T.update(castagno1='castagnoF', beech1='faggioF', ash0='frassinoF', ash1='frassinoF', roverella0='frassinoF', roverella1='frassinoF', cipresso1='cipresso', leccio1='leccio')      # (fewer kinds near each other: each costs draws in the picture and twice in the shadows)
    Z['bands'][0].update(mix={'cipresso': .28, 'castagno': .46, 'fieldmaple': .26}, shady={'castagno': .62, 'fieldmaple': .38}); Z['town'] = {'cipresso': .40, 'castagno': .28, 'fieldmaple': .32}
    Z['conifer'] = {'aspruce': 1}; Z['roles'] = {**Z['roles'], 'regrowth': ['castagno0', 'fieldmaple0'], 'snag': ['castagno0', 'castagno0'], 'creekShrub': 'hazel', 'chute': ['hazel', 'hazel']}
    S['treeTileM'] = 1400; S['placeLodM'] = [90, 320]; S['buildings'] = {**S['buildings'], 'chunkM': 3000}; S['buildingKit'] = {**S['buildingKit'], 'chunkM': 700}
    S['leafStorm'] = {'zones': [{'fromM': 5650, 'toM': 6470, 'k': .10}, {'fromM': 6430, 'toM': 7160, 'k': 1}, {'fromM': 7100, 'toM': 8650, 'k': .10}, {'fromM': 11850, 'toM': 12700, 'k': .07}], 'carpet': [{'fromM': 5700, 'toM': 6420, 'perM': 14}, {'fromM': 6420, 'toM': 7380, 'perM': 38}, {'fromM': 7380, 'toM': 8640, 'perM': 16}, {'fromM': 11900, 'toM': 12700, 'perM': 14}],
                      'count': 7500, 'windDeg': 236, 'windMps': 8}
    for c in S['raceDay']['crowd']:      # the last kilometre fills up towards the line
        if c['name'] == 'Ultimo chilometro': c.update(fromM=FIN - 420, perM=.45)
        if c['name'] == 'Madonna del Ghisallo': c.update(perM=.8)
    S['raceDay']['crowd'] += [{'fromM': a, 'toM': b, 'perM': .16, 'rows': 1, 'flags': .03, 'orange': .1, 'cheer': .4, 'name': n} for a, b, n in ((2990, 3205, 'Guggiate'), (3680, 3870, 'Verso Bellagio'), (8810, 9040, 'Guello'), (11320, 11630, 'Civenna, il corso'))]      # (villagers at their doors)
    S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 260}, {'fromM': 13010, 'toM': END}]      # (after the last hairpin: in it they crossed the wall)
    S['life']['eagles'] = 0; S['scrub'] = {**(S.get('scrub') or {}), 'stones': 0}
    for b in S['boards']: b['front'] = True
    # where the lake shows: the trees stand back, and the eye goes there
    S['viewLanes'] = (S.get('viewLanes') or []) + [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((1420, 2000, 60), (3225, 3560, 60), (9720, 9960, 70), (10120, 10560, 150), (12180, 12380, 90))]
    W = api['way']; at = W.at
    G = lambda n, a, b, la, lo, t, d: dict(name=n, fromM=a, toM=b, lat=la, lon=lo, topM=t, maxDeg=d, backM=4, wideDeg=5, easeM=80)
    finish.glances()['ghisallo'] = [G('The villages across the lake', 560, 960, 45.9800, 9.2050, 420, 26), G('Bellagio’s lake', 1980, 2300, 45.9900, 9.2310, 380, 18), G('The Grigne', 10160, 10520, 45.9550, 9.3870, 2400, 34), G('Madonna del Ghisallo', 13130, 13330, *CHAPEL, 775, 16)]
    S['finishView'] = {**S['finishView'], 'bearingDeg': 70, 'side': 'left', 'clearM': 430, 'pushM': 10, 'liftM': 15, 'pitchDeg': -7}
