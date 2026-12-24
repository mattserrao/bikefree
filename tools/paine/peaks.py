"""The mountains, and where the ride looks at them. The Towers and the Horns are one model (kit.py crag) on the land that ground.py raised for them."""
from paine import massif


def apply(S, api):
    S['place'] += [api['pinned']('pn_crag', *massif.HORNS, 0, yAbs=0, scale=20, clearM=0)]
    S['palette'].update(grass='#b89c6c', meadow='#c4a877', hay='#c8b080', farmland='#bba072', shrub='#8c7c54')      # (the phones' version: straw, not lawn)
    names = {'The Towers of Paine': (*massif.TOWERS, 4300, 3000), 'The Horns of Paine': (*massif.HORNS, 3980, 3800)}
    S['suite']['trees'] = {**S['suite']['trees'], 'lengaoro0': 'snag'}      # (the phones' version: a grey dead tree there too)
    for q in S['sights']:
        if 'inn' in q['name']: q['lat'], q['lon'] = -51.06232, -72.99136
        if q['name'] in names: q['lat'], q['lon'], q['topM'], q['wideM'] = names[q['name']]
