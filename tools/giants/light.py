"""Morning fog for the first chapter, and once more before Founders Grove; the rest of the day's light is the engine's (js/engine/routes.js "giants": rideLight). Beams between the boles: sunBeams; the evening's fireflies: fireflies."""


def apply(S, api):
    S['weather'] = {**S.get('weather', {}), 'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Fog to lantern light', 'clouds': 'Grey over the river', 'rain': 'Rain in the redwoods'}, 'mist': {'fromM': 0, 'rampM': 1, 'toM': 1750, 'fadeM': 900, 'amount': .9, 'grey': .5}}
