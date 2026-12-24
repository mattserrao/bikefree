"""The mountains, and where the ride looks at them. The Towers and the Horns are one model (kit.py crag) on the land that ground.py raised for them."""
from paine import massif


def apply(S, api):
    S['place'] += [api['pinned']('pn_crag', *massif.HORNS, 0, yAbs=0, scale=20, clearM=0)]
    names = {'The Towers of Paine': (*massif.TOWERS, 4300, 3000), 'The Horns of Paine': (*massif.HORNS, 3980, 3800)}
    for q in S['sights']:
        if q['name'] in names: q['lat'], q['lon'], q['topM'], q['wideM'] = names[q['name']]
