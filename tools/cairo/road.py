"""[cairo, 25 Dec 2026] The batch of street things, the light on the ground, what lies under the lanes."""
from . import plan as P


def apply(S, api):
    m = api['m']; S['street'] = {'name': 'City houses', 'kit': 'models/cairo/town.json', 'kits': [f'models/cairo/{k}.json' for k in ('river', 'desert', 'giza', 'ways')], 'fade': True, 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'every': [], 'fences': [], 'cars': [], 'movers': [], 'items': []}
    S['bridges'] = [{'fromM': m(P.BR0 - 4), 'toM': m(P.BR1 + 2), 'name': 'The Nile Bridge', 'style': 'placed', 'halfM': 5}]
    S['paving'] = [{'fromM': 0, 'toM': m(P.BR0), 'reachM': 26, 'color': '#bfa27c', 'pattern': 'plain', 'cellM': 5, 'mesh': False}, {'fromM': m(P.TEMPLE0 - 30), 'toM': api['END'], 'reachM': 25, 'town': False, 'color': '#cdb287', 'pattern': 'plain', 'cellM': 5, 'mesh': False}]
    S['cityBlocks'] = {'dusk': .3, 'streetLight': 1, 'live': True, 'zones': [], 'areas': [], 'treeLight': .8, 'lightHighM': [-2, 130], 'roadFill': {'min': .10, 'r': 13, 'color': '#ffd6a4'}, 'lightSpots': []}
    # (the batch of street things wants an avenue: only its kerb stones show, our own floors lie over its walks)
    S['avenue'] = {'smooth': 1, 'openEnd': 1, 'asphalt': '#8a8680', 'walk': '#c9b190', 'kerb': '#e2d2b0', 'stone': '#c9b190', 'junctions': [], 'crossings': [], 'streets': [], 'stretches': [{'fromM': a, 'toM': b, 'left': 3.6, 'right': 3.6, 'walkL': 1.2, 'walkR': 1.2, 'beyond': 'none'} for a, b in ((0, 5 * round(m(P.BR0 - 8) / 5)), (5 * round(m(P.TEMPLE0 - 36) / 5), api['END']))]}
