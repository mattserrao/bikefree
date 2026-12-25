"""The light: late gold in the gates, the sun gone at Gion, the blue hour, lanterns and a moon (the engine's side: routes.js, ENGINE_ROUTES.kyoto)."""
from . import land, plan
from .plan import KIN1, KINB, POND, QUAY, END, TEA


def apply(S, api):
    m = api['m']
    S['cityBlocks'] = {'dusk': 1, 'streetLight': 1, 'live': True, 'zones': [], 'areas': [], 'lightHighM': [38, 120], 'lightCellM': 3.3, 'lightSpots': []}
    LL = lambda x, y: dict(zip(('lat', 'lon'), api['ll']((x, y))))
    NEAR = ['Cherry', 'Spectators', 'Barrier', 'rider', 'bike', 'Fallen petals', 'Street people', 'Shoreline', 'Engine shrubs', 'Engine ferns']      # (on the rider's side of the water)
    S['stillLake'] = [{**LL(-2110, 6330), 'fromM': m(KINB - 330), 'toM': m(KIN1 + 60), 'easeM': 40, 'ripple': .7, 'strong': .92}, {**LL(-3000, 5250), 'fromM': m(POND[0] - 260), 'toM': m(POND[1] + 40), 'easeM': 50, 'ripple': .8, 'strong': .9, 'hide': NEAR[3:]}, {**LL(*plan.river(-120, -80)), 'fromM': m(QUAY[0] - 60), 'toM': m(END + 60), 'easeM': 40, 'ripple': 1, 'strong': .85, 'whole': True, 'hide': NEAR}]
