"""Who is there: crowds at Padua, Mesones, Delgaditas and the top only; the view of the Ruiz, with its thin plume of steam."""


def apply(S, api):
    R = S['raceDay']; R['crowd'] = [c for c in R['crowd'] if c.get('name') != 'La Libia']
    S['sights'] = [{'name': 'Nevado del Ruiz', 'lat': 4.892, 'lon': -75.324, 'topM': 7600, 'wideM': 9000}]
