"""Morning fog for the first chapter, and once more before Founders Grove; the rest of the day's light is the engine's (js/engine/routes.js "giants": rideLight). Beams between the boles: sunBeams; the evening's fireflies: fireflies."""


def apply(S, api):
    S['weather'] = {**S.get('weather', {}), 'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Fog to lantern light', 'clouds': 'Grey over the river', 'rain': 'Rain in the redwoods'}, 'mist': {'fromM': 0, 'rampM': 1, 'toM': 1750, 'fadeM': 900, 'amount': .9, 'grey': .5}}
    S['sunBeams'] = {'zones': [[1900, 4050, 1.3], [5950, 7850, 1.5], [7950, 9800, .45], [9900, 10800, .7], [14080, 14460, .5], [15010, 15590, .8], [15900, 17950, .8]], 'everyM': 6, 'acrossM': 30, 'highM': 42, 'wideM': [.9, 3.6], 'k': 1}
    S['fireflies'] = {'zones': [{'fromM': 17950, 'toM': 18600, 'perM': 1.2, 'rise': 2.5, 'swarm': .3}, {'fromM': 18600, 'toM': 19860, 'perM': 4.5, 'rise': 8, 'swarm': .65}], 'colors': ['#e4ff72', '#ffe07a'], 'sizeM': .10}
