"""Where the eye is led: the Grossglockner from the pasture, between the walls and over the cobbles; the Törl; the look back from the tower."""
from . import way
from .ground import PEAK

TOP = 5690


def apply(S, api):
    S['sights'] = [{'name': 'Grossglockner', 'lat': PEAK[0], 'lon': PEAK[1], 'topM': TOP, 'wideM': 2400}]
    S['finishView'].update(bearingDeg=228, side='left', pitchDeg=-2, liftM=34)
    for b in S['boards']: b['front'] = True      # (else the rider sees their blank backs)
    for z in S['road']['zones']: z['edges'] = False      # (a country road has its middle line only)
    S['noGantryM'] = [19990, 20990]
    S['raceDay']['kom'] = []      # (GIPFEL twice inside the arch at the line, and once with a kilometre still to climb)
