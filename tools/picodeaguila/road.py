"""The road and what lies at its edge: KM18's own metres taken out, a middle line only past the town, views opened where the land falls away."""


def before(S, api):
    S.pop('paving', None)      # (km 1.4–1.9, 4.3–4.5 and 5.5–5.9 were paved for San Ignacio, Terrón Colorado and Vista Hermosa: the streets of KM18, at KM18's kilometres. 1,040 m of slabs along a forest road)
    S['vegetation']['windows']['at'] = [5050, 8250, 9250, 11600, 12960]
    for z in S['road']['zones']:
        if z['fromM'] >= 4000: z['edges'] = False


def apply(S, api):
    S['andenes'].update(forecourts=[], frontM=10, toM=2600)      # (gravel aprons torn over every bank from km 2.6 up; the houses have their own yards)
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((5030, 5330, 48), (5410, 5620, 48), (5780, 6080, 48), (6230, 6560, 52), (6640, 6930, 48), (8060, 8500, 34), (9060, 9430, 34), (11340, 11880, 30), (12870, 13060, 26), (13470, 13718, 46))]
    S['verge']['rails'] = False      # (a second rail stood behind the first, in pieces: mountainRoad has the climb's)
    S['poles'] = {**S['poles'], 'toM': 9500}      # (none in the bamboo, none in the sky over the summit)
    S['roadStub'] = {'lengthM': 108, 'markings': 'none'}; S['road']['zones'][-1]['toM'] = 14000
    track = lambda m, sd, reach, turn, p: {'atM': m, 'widthM': 3.6, 'reachM': reach, 'roadM': 3.7, 'turn': turn, 'sides': [-1 if sd == 'left' else 1], 'bends': [[2.5, 23, p]], 'color': '#a88a66', 'edge': '#7d6244', 'liftM': .06}
    S['dryCreeks'] = [track(*q) for q in ((4400, 'left', 44, 8, 0), (7632, 'left', 40, -10, 1), (8742, 'left', 40, 10, 2), (9912, 'right', 46, -8, 3), (10282, 'right', 44, 8, 1), (10862, 'right', 44, -10, 0), (12622, 'left', 44, 10, 2), (13222, 'left', 42, -8, 1))]      # (a track in at every farm's gate)
    S['noGantryM'] = [3000, 13700]      # (Pance has its arch, so has the top)
    S['weather']['mist'] = {'fromM': -1, 'rampM': 1, 'toM': 1500, 'fadeM': 3000, 'amount': 1.0, 'closeM': 120, 'grey': .5}      # (it lay on the last kilometre and a half: the wrong end)
    S['boards'].append({'atM': 4880, 'kind': 'info', 'style': 'co', 'title': 'Río Pance', 'lines': ['Zona de baño', 'Sancocho · Frutas'], 'side': 'right'})
    for b in S['boards']: b['front'] = True      # (they showed the rider their blank backs)
    S['cloudSea'] = {'topM': 1165, 'reliefM': 95, 'cover': .62, 'power': .6, 'windMps': 2, 'windDeg': 70, 'lit': '#f6efe6', 'shade': '#9fb0c4', 'rim': '#ffe6c4', 'visibilityM': 52000, 'reachM': 45000, 'nearM': 9000, 'aboveM': [1400, 1560]}      # (the valley's mist from above)
    S['treeTileM'] = 512; S['placeLodM'] = [140, 420, 1300]      # (past it no small thing is drawn: hills and woods stand between)
    S['cables'] = {**S['cables'], 'power': False}      # (the map's high line hung in the sky over the finish without its towers)
    # what a camera would turn to: the valley from the first bend that hangs over it, then from above El Jardín, the eagle at the top
    S['glances'] = [{'name': 'Valle del Cauca', 'fromM': 8190, 'toM': 8380, 'lat': 3.372, 'lon': -76.562, 'topM': 10, 'maxDeg': 30, 'backM': 4, 'easeM': 50}, {'name': 'Cali', 'fromM': 11480, 'toM': 11700, 'lat': 3.345, 'lon': -76.545, 'topM': 10, 'maxDeg': 30, 'backM': 4, 'easeM': 50}]
