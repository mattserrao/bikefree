"""What stands beside Denali's road: the bridges where the survey has the rivers, no houses from the Alps, the park's own things."""
from . import rivers


def apply(S, api):
    put, along, zones = api['put'], api['along'], api['zones']; P = S['place']; TEKB, IGLB, EFB = rivers.TEKB, rivers.IGLB, rivers.EFB; PRB = api['PRB']
    # the bridges stand where the water is: the Teklanika had none, Igloo Creek's and the East Fork's stood 1.6 km and 100 m off
    P[:] = [q for q in P if q['asset'] not in ('dn_girder', 'dn_plank')]
    P += [along('dn_girder', TEKB[0] + 6 + 12 * k) for k in range(12)] + [along('dn_girder', EFB[0] + 6 + 12 * k) for k in range(10)] + [along('dn_plank', sum(IGLB) / 2 + 9.3 * k) for k in (-1, 0, 1)]
    S['bridges'] = [{'fromM': a, 'toM': b, 'name': n, 'style': 'placed', 'halfM': h} for (a, b), n, h in ((TEKB, 'Teklanika River', 5), (IGLB, 'Igloo Creek', 5), (EFB, 'East Fork', 5), (PRB, 'Pretty Rocks', 6))]
    for q in S['boards']:
        if q['title'] == 'Igloo Creek': q['atM'] = IGLB[0] - 70
        if q['title'] == 'East Fork Toklat River': q['atM'] = EFB[0] - 90
    S['boards'].append({**next(q for q in S['boards'] if q['title'] == 'Igloo Creek'), 'atM': TEKB[0] - 90, 'title': 'Teklanika River'}); S['boards'].sort(key=lambda q: q['atM'])
    for q in S['boards']: q['front'] = True
    S['noGantryM'] = [EFB[0], EFB[1], 22850]      # (nothing across the road where the East Fork opens)
    S['homes']['map'] = False; S['places']['buildingsM'] = 0      # (the park's few huts are models of its own; the map's plain ones came out as chalets)
