"""[athens treatment, 24 Dec 2026] The hour, last (owner: "Gold to blue hour"): clear afternoon at Marathon, low gold on the hills, the sun down behind the Acropolis on the avenues, lamps at the stadium. The sky is js/engine/ride-light.js
(js/engine/routes.js "athens"); here is what the city does with it, and the older look that phones draw."""


def apply(S, api):
    CB = S['cityBlocks']; END = api['END']
    CB.update(nightGlow=.42, treeLight=.6, litK=1.35, lightCellM=5, lightHighM=[90, 60], roadFill={'min': .30, 'r': 13, 'color': '#ffd9ac', 'zones': [[29000, END]]}); CB['lightSpots'] = [{'atM': 39850, 'side': 'right', 'lat': 20, 'r': 34, 'p': .6}, {'atM': 40500, 'side': 'left', 'lat': 27, 'r': 24, 'p': .7}, {'atM': 41990, 'side': 'right', 'lat': 0, 'r': 90, 'p': .8}, {'atM': 42080, 'side': 'right', 'lat': 0, 'r': 90, 'p': .8}]
    S['effects']['grade'] = {'saturation': 1.0, 'contrast': .07, 'warm': .2, 'lift': .02, 'sun': 1.12, 'sky': .98}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Gold to lamplight', 'clouds': 'Cloud over Hymettus', 'rain': 'November rain'}}
    S['lighting']['fine'] = {'spanM': 170, 'aheadM': 45, 'zones': [[0, 260], [8800, 10380], [20900, 22440], [25950, 27960], [29000, END]]}
    S['fireworks'] = {'atM': 42000, 'side': 'left', 'lat': 0, 'reachM': 420, 'seconds': 28}; S['treeTileM'] = 512
    S['finishView'].update(liftM=24, pitchDeg=2, bearingDeg=286)
    S['description'] = 'The road the messenger ran, all forty-two kilometres, on a clear November afternoon. Past the soldiers’ mound and along the sea, up through the vines to the pass at Stavros, then down the great avenues as the sun sets behind the Acropolis. Its lamps come on as you ride towards it; torches light the last street to the marble stadium.'
