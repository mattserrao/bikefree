"""February on everything: snow on every roof, a lamp behind every window, no summer gardens, no sheep out at night, a crowd dressed for it."""

ROOF = ['#e9eff6', '#e1e9f2', '#eff4f9']


def apply(S, api):
    S['noHerds'] = True      # (the sheep are indoors)
    S['homes'] = {'set': 'lofoten', 'map': True, 'seed': 759, 'snow': 1, 'lit': .92, 'core': {'lf_hus': [.2, 5.3], 'lf_rorbu': [1.7, 4.1], 'lf_brygge': [1.5, 7.0], 'lf_naust': [.2, 2.7]}, 'without': ['yd_seto', 'yd_macetas', 'yd_huerta', 'yd_verja', 'yd_piedra', 'yd_murete', 'yd_banco', 'yd_cubos', 'yd_perro']}
    for q in S['buildingKit']['styles']: q['roofColors'] = {k: ROOF for k in ('seam', 'corrugated', 'flat', 'slate', 'tile')}
    S['frontRow'] = {'sets': []}      # (the painted houses of the summer coast, bare roofs and dark windows)
    S['buildingKit']['litShare'] = .94
    S['raceDay']['winter'] = True
    for c in S['raceDay']['crowd']:
        if (c['toM'] - c['fromM']) % 6 == 0: c['toM'] += 2      # (a stretch whose length divides by six shows nobody: js/engine/route-race.js)
    S['people'] = {'region': 'norway', 'tempC': -4}
