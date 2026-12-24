"""The evening, the glances, what is seen from where. The sky itself is js/engine/routes.js "chapmans" (ride-light.js)."""


def apply(S, api):
    M, END = api['M'], api['END']; CB = S['cityBlocks']; at = lambda s, l: dict(zip(('lat', 'lon'), M.spot(s, l)))
    CB.update(live=True, dusk=.3, streetLight=1, nightGlow=.42, lightHighM=[0, 90], treeLight=.6, litK=1.35, roadFill={'min': .3, 'r': 13, 'color': '#ffd2a2'})
    S['sights'] = [{'name': "Chapman's Peak", 'lat': -34.088575, 'lon': 18.359747, 'topM': 782, 'footM': 40, 'wideM': 1500}, {'name': 'The Sentinel', 'lat': -34.06, 'lon': 18.35, 'topM': 331, 'wideM': 800}, {'name': 'Table Mountain', 'lat': -33.8947, 'lon': 18.4545, 'topM': 902, 'footM': 5, 'wideM': 3000}]
    import finish
    PK = dict(lat=-34.088575, lon=18.359747, topM=782)
    finish.glances()['chapmans'] = [dict(name="Chapman's Peak", fromM=760, toM=960, **PK, maxDeg=36, upDeg=7, backM=5, wideDeg=5, easeM=70), dict(name="Under Chapman's Peak", fromM=2440, toM=2640, **PK, maxDeg=26, backM=5, wideDeg=7, upDeg=9, easeM=70), dict(name='The Atlantic below', fromM=3560, toM=3720, **at(3660, -120), topM=0, maxDeg=40, backM=3, wideDeg=5, liftM=5, downDeg=7, easeM=55),
                                    dict(name="Chapman's Peak across the bay", fromM=10530, toM=10700, **PK, maxDeg=66, backM=3, wideDeg=-14, clearM=900, liftM=1.5, easeM=80), *finish.glances()['chapmans'], dict(name='The whale', fromM=20255, toM=20420, **at(20440, -84), topM=12, maxDeg=21, backM=3, wideDeg=-2, easeM=60)] if len(finish.glances()['chapmans']) == 1 else finish.glances()['chapmans']
    S['finishView'] = {**S['finishView'], 'bearingDeg': 77, 'pitchDeg': 3.5, 'liftM': 5, 'viewDeg': 46, 'arcUpM': 2, 'turnDeg': 0, 'wideDeg': -16}; S['finishView'].pop('coastM', None)
    S['noGantryM'] = [20440]
    S['weather'] = {**S['weather'], 'labels': {'clear': 'Gold, then lamplight', 'clouds': 'The tablecloth', 'rain': 'A north-wester'}}
    S['description'] = ('One of the great coast roads, in the last hour of the day. From Noordhoek the road goes under Chapman’s Peak, cut into its cliff between granite and sandstone, a hundred and sixty metres over the Atlantic, through a half-tunnel and round more than a hundred bends to Hout Bay. '
                        'Over Suikerbossie, past the boulders of Llandudno and down under the Twelve Apostles to the surf, where whales come close in. Then the palms of Camps Bay as the sun goes into the sea, the hill houses of Clifton, and flat out along the Sea Point promenade as the lamps come on, with Table Mountain over the finish.')
    for b in S['boards']: b['front'] = True
    S.pop('sakura', None)
