"""The road and what lies at its edge: KM18's own metres taken out, a middle line only past the town, views opened where the land falls away."""


def before(S, api):
    S.pop('paving', None)      # (km 1.4–1.9, 4.3–4.5 and 5.5–5.9 were paved for San Ignacio, Terrón Colorado and Vista Hermosa: the streets of KM18, at KM18's kilometres. 1,040 m of slabs along a forest road)
    S['vegetation']['windows']['at'] = [5050, 8250, 9250, 11600, 12960]
    for z in S['road']['zones']:
        if z['fromM'] >= 4000: z['edges'] = False


def apply(S, api):
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((8060, 8500, 34), (9060, 9430, 34), (11340, 11880, 30), (12870, 13060, 26), (13470, 13718, 46))]
    # what a camera would turn to: the valley from the first bend that hangs over it, then from above El Jardín, the eagle at the top
    S['glances'] = [{'name': 'Valle del Cauca', 'fromM': 8190, 'toM': 8380, 'lat': 3.372, 'lon': -76.562, 'topM': 10, 'maxDeg': 30, 'backM': 4, 'easeM': 50}, {'name': 'Cali', 'fromM': 11480, 'toM': 11700, 'lat': 3.345, 'lon': -76.545, 'topM': 10, 'maxDeg': 30, 'backM': 4, 'easeM': 50}]
