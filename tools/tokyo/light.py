"""[tokyo treatment, 24 Dec 2026] The evening after the shower: every sign, shop front and lamp mirrored in the wet road in its own colour. (The sky is js/engine/routes.js "tokyo"; the older look that phones draw keeps the scene's own.)"""


def apply(S, api):
    CB = S['cityBlocks']; CB['mirror'] = {'signs': 1.1, 'shops': .55, 'lamps': .8, 'things': .6}; CB['treeLight'] = .7
    CB['evenRoad'] = [{'fromM': 0, 'toM': api['END'], 'min': .3, 'r': 13, 'color': '#ffcf9c'}]      # (no black holes between two lamps)
