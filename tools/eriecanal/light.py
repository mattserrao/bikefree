"""One October day: mist on the canal at sunrise, clear over the farm hills, low gold on the hilltop at the finish (the owner's choice). The engine's side: js/engine/routes.js "eriecanal"."""


def apply(S, api):
    S['treeTileM'] = 640; S['company'] = 5; END = api['END']
    US = {'edges': False, 'centre': 1, 'patches': .08, 'surface': 'worn'}; tow = {'surface': 'gravel', 'tone': 1.2, 'warm': .14, 'pavedM': 4.6, 'centre': 0, 'patches': 0, 'edges': False}
    api['zones'](S, (0, 1480, {**US, 'surface': 'fresh', 'tone': 1.08, 'pavedM': 7, 'patches': 0}), (1480, 1900, {**US, 'tone': 1.12, 'pavedM': 6.6}), (1900, 5290, tow), (5290, 8000, {**US, 'tone': 1.12, 'pavedM': 7}), (8000, 13980, {**US, 'tone': 1.15, 'pavedM': 6.6}), (13980, 15810, {**US, 'tone': 1.12, 'pavedM': 7}), (15810, 18960, tow), (18960, 22090, {**US, 'tone': 1.15, 'pavedM': 6.6}), (22090, END, {**tow, 'warm': .28, 'pavedM': 4.2}))
    S['roadStub'] = {'lengthM': 4}; S['poles'].update(side='left', gaps=[[0, 5420], [6480, 6620], [15760, 24060]])
