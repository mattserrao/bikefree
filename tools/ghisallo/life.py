"""The storm of leaves in the hairpins (the owner's set piece, 24 Dec 2026), the woods' colours, what the eye is led to, the view over the chapel at the end."""
import finish

CHAPEL = (45.924442, 9.268243)      # east of the line, thirty metres from where it stands: the square, the chapel and the lake below in one view (the owner: larger and closer)


def apply(S, api):
    END, FIN = api['END'], api['FIN']
    # chestnut gold, but not alone: beech copper, maple red, ash and oak still half green
    Z = S['vegetation']['zones']; Z['bands'][1].update(mix={'castagno': .36, 'ash': .14, 'beech': .22, 'fieldmaple': .20, 'roverella': .05, 'cipresso': .03}, sunny={'castagno': .42, 'roverella': .12, 'fieldmaple': .26, 'ash': .20}, shady={'castagno': .24, 'beech': .40, 'ash': .24, 'fieldmaple': .12})
    Z['bands'][2]['mix'] = {'beech': .42, 'castagno': .16, 'ash': .14, 'fieldmaple': .16, 'aspruce': .07, 'alarch': .05}; Z['broadleaf'] = {'castagno': .3, 'beech': .3, 'ash': .2, 'fieldmaple': .2}
    T = S['suite']['trees']; T.update(castagno1='castagnoF', beech1='faggioF', ash1='frassinoF')
    S['leafStorm'] = {'zones': [{'fromM': 5650, 'toM': 6470, 'k': .10}, {'fromM': 6430, 'toM': 7160, 'k': 1}, {'fromM': 7100, 'toM': 8650, 'k': .10}, {'fromM': 11850, 'toM': 12700, 'k': .07}], 'carpet': [{'fromM': 5700, 'toM': 6420, 'perM': 14}, {'fromM': 6420, 'toM': 7380, 'perM': 46}, {'fromM': 7380, 'toM': 8640, 'perM': 16}, {'fromM': 11900, 'toM': 12700, 'perM': 14}],
                      'count': 2600, 'windDeg': 236, 'windMps': 6}
    S['raceDay']['paintWords'] = [w for w in S['raceDay']['paintWords']]
    for b in S['boards']: b['front'] = True
    # where the lake shows: the trees stand back, and the eye goes there
    S['viewLanes'] = (S.get('viewLanes') or []) + [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((1420, 2000, 60), (3225, 3560, 60), (9700, 9960, 90), (10120, 10560, 150), (12180, 12380, 90))]
    W = api['way']; at = W.at
    G = lambda n, a, b, la, lo, t, d: dict(name=n, fromM=a, toM=b, lat=la, lon=lo, topM=t, maxDeg=d, backM=4, wideDeg=5, easeM=80)
    finish.glances()['ghisallo'] = [G('The villages across the lake', 560, 960, 45.9800, 9.2050, 420, 26), G('Bellagio’s lake', 1980, 2300, 45.9900, 9.2310, 380, 18), G('The Grigne', 10160, 10520, 45.9550, 9.3870, 2400, 34), G('Madonna del Ghisallo', 13130, 13330, *CHAPEL, 775, 16)]
    S['finishView'] = {**S['finishView'], 'bearingDeg': 70, 'side': 'left', 'clearM': 260, 'pushM': 10, 'liftM': 7, 'pitchDeg': -3}
