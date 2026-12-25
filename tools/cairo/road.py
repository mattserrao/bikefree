"""[cairo, 25 Dec 2026] The batch of street things, the light on the ground, what lies under the lanes."""
from . import plan as P


def apply(S, api):
    m = api['m']; S['street'] = {'name': 'City houses', 'kit': 'models/cairo/town.json', 'kits': [f'models/cairo/{k}.json' for k in ('river', 'desert', 'giza', 'ways')], 'fade': True, 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'every': [], 'fences': [], 'cars': [], 'movers': [], 'items': []}
    S['bridges'] = [{'fromM': m(P.BR0 - 4), 'toM': m(P.BR1 + 2), 'name': 'The Nile Bridge', 'style': 'placed', 'halfM': 5}]
    S['paving'] = [{'fromM': 0, 'toM': m(P.BR0), 'reachM': 26, 'color': '#bfa27c', 'pattern': 'plain', 'cellM': 5, 'mesh': False}, {'fromM': m(P.TEMPLE0 - 30), 'toM': api['END'], 'reachM': 22, 'color': '#cdb287', 'pattern': 'plain', 'cellM': 5, 'mesh': False}]
    S['cityBlocks'] = {'dusk': .3, 'streetLight': 1, 'live': True, 'zones': [], 'areas': [], 'treeLight': .8, 'lightHighM': [-2, 130], 'roadFill': {'min': .10, 'r': 13, 'color': '#ffd6a4'}, 'lightSpots': []}
