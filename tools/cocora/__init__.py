"""Valle de Cocora's own parts (23 Dec 2026): each has apply(S, api) and is called at the end of cocora() in tools/colombia_scenes.py.
Not to be touched here: Salento's street, and the palms from km 7.6 on (their number, height and rows)."""
from . import land, life


def dress(S, api):
    life.apply(S, api); api['spots'] = [(q['atM'], q['side'], q['lateralM']) for q in S['place'] if q['asset'].startswith('cc_')]; land.apply(S, api)
    return S
