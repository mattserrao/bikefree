"""A clear, golden July evening all the way (the owner's choice). The engine's side: js/engine/routes.js "skaneateles"."""


def apply(S, api):
    S['treeTileM'] = 640; S['company'] = 5
    US = {'edges': False, 'centre': 1, 'patches': .08, 'surface': 'worn'}; END = api['END']; api['zones'](S, (0, 1480, {'edges': True, 'centre': 1, 'surface': 'fresh', 'tone': 1.08, 'pavedM': 8.4, 'patches': 0}), (1480, 9600, {**US, 'tone': 1.12, 'pavedM': 7}), (9600, 13090, {**US, 'tone': 1.16, 'pavedM': 6.8}), (13090, 13360, {**US, 'tone': 1.1, 'pavedM': 7.4}), (13360, END, {**US, 'tone': 1.16, 'pavedM': 6.8}))
    S['poles'].update(side='left', gaps=[[0, 1500], [1500, 9480], [13360, 16430], [16420, 21900]])
    # lower and warmer than the late afternoon it was: the sun over the far shore, long shadows, a cream band along the horizon
    S['lighting']['sun'] = {'elev': 14, 'az': 284}; S['lighting']['tune'].update(elev=14, sun='#ffcb87', horizon='#f0d6ac', hemiSky='#ece6dc', hemiGround='#9a9462', hemiI=1.7, sunI=3.4)
