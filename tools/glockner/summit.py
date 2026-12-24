"""Where the eye is led: the Grossglockner from the pasture, between the walls and over the cobbles; the Törl; the look back from the tower."""
from . import way
from .ground import PEAK

TOP = 5690


def apply(S, api):
    S['sights'] = [{'name': 'Grossglockner', 'lat': PEAK[0], 'lon': PEAK[1], 'topM': TOP, 'wideM': 2400}]
    S['finishView'].update(bearingDeg=243, side='left', pitchDeg=3)
    S['noGantryM'] = [19990, 19980, 20000]
    S['raceDay']['kom'] = [q for q in S['raceDay'].get('kom', []) if 'Törl' not in str(q)] if S['raceDay'].get('kom') else S['raceDay'].get('kom')
