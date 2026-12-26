"""One October day: mist on the canal at sunrise, clear over the farm hills, low gold on the hilltop at the finish (the owner's choice). The engine's side: js/engine/routes.js "eriecanal"."""


def apply(S, api):
    S['treeTileM'] = 640; S['company'] = 5; END = api['END']
    US = {'edges': False, 'centre': 1, 'patches': .08, 'surface': 'worn'}; tow = {'surface': 'gravel', 'tone': 1.2, 'warm': .14, 'pavedM': 4.6, 'centre': 0, 'patches': 0, 'edges': False}
    api['zones'](S, (0, 1480, {**US, 'surface': 'fresh', 'tone': 1.08, 'pavedM': 7, 'patches': 0}), (1480, 1886, {**US, 'tone': 1.12, 'pavedM': 6.6}), (1886, 1900, {**US, 'tone': 1.12, 'pavedM': 6.6, 'centre': 0}), (1900, 5290, tow), (5290, 8000, {**US, 'tone': 1.12, 'pavedM': 7}), (8000, 13980, {**US, 'tone': 1.15, 'pavedM': 6.6}), (13980, 15796, {**US, 'tone': 1.12, 'pavedM': 7}), (15796, 15810, {**US, 'tone': 1.12, 'pavedM': 7, 'centre': 0}), (15810, 18960, tow), (18960, 22076, {**US, 'tone': 1.15, 'pavedM': 6.6}), (22076, 22090, {**US, 'tone': 1.15, 'pavedM': 6.6, 'centre': 0}), (22090, END, {**tow, 'warm': .28, 'pavedM': 4.2}))
    S['roadStub'] = {'lengthM': 4}; S['poles'].update(side='left', gaps=[[0, 5420], [6480, 6620], [15760, 24060]])
    # sunrise: a thin bank over the low ground, gone by Warners, and the canal steaming in the cold
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Canal mist to low gold', 'clouds': 'Grey over the canal', 'rain': 'Autumn rain'}, 'mist': {'fromM': -900, 'rampM': 600, 'toM': 3600, 'fadeM': 3000, 'amount': .5, 'grey': .3}}
    steam = lambda a, b, l0, l1, step=17: [{'atM': m, 'side': 'left', 'lat': round(l0 + (l1 - l0) * ((m * .618) % 1), 1), 'highM': round(2.2 + 2.6 * ((m * .381) % 1), 1), 'wideM': round(3.6 + 1.8 * ((m * .271) % 1), 1), 'thick': .5, 'puffs': 9, 'upM': 3.0} for m in range(a, b, step)]
    S['groundSteam'] = {'vents': steam(1950, 3950, 11, 18) + steam(4090, 4440, 11, 18) + steam(4470, 5150, 14, 54, 13), 'windDeg': 40, 'sunDeg': [9, 106], 'color': '#fff1dc'}
    # phones draw their own trees: October's there too
    S['suite'] = {**S['suite'], 'trees': {**S['suite']['trees'], 'amaple0': 'psugar', 'amaple1': 'pscarlet', 'aoak0': 'predoak', 'aoak1': 'ppinoak', 'tulip0': 'pginkgo', 'tulip1': 'pelm', 'sycamore0': 'pginkgo', 'sycamore1': 'pelm', 'awalnut0': 'pelm', 'awalnut1': 'psugar', 'aredbud0': 'pscarlet', 'aredbud1': 'pginkgo'}}
