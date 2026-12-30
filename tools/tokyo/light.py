"""[tokyo treatment, 24 Dec 2026] The evening after the shower: every sign, shop front and lamp mirrored in the wet road in its own colour, and the street itself upside down in it (view: js/engine/road-mirror.js) [fidelity budget, 30 Dec 2026]. (The sky is js/engine/routes.js "tokyo"; the older look that phones draw keeps the scene's own.)"""


def apply(S, api):
    CB = S['cityBlocks']; CB['mirror'] = {'signs': 1.1, 'shops': .55, 'lamps': .8, 'things': .6, 'view': {'k': .9, 'soft': True, 'damp': True, 'samples': 2, 'keep': 'City blocks|City signs|Movers|Barrier|Race kit|Spectators|Street people|Cherry|^rider|^Race rider|Fireworks'}}; CB.update(live=True, treeLight=.38, litK=1.1, spreadNames=True, downtown={'at': [35.6832, 139.7625], 'rM': 1500, 'plain': True}, nightGlow=.3, roadFill={'min': .32, 'r': 13, 'color': '#ffcf9c'})      # (no black holes between two lamps)

    CB['riverLights'] = {'box': [35.6925, 139.7425, 35.6705, 139.7665], 'cellM': 6, 'level': 3, 'sky': ['#1b2f5a', '#6f5a78'], 'k': 1, 'soft': True}      # (the moats hold the towers' lights)


def weight(S, api):
    """the same city in fewer, larger pieces (it drew 404 things at once by the palace); no shadows from the houses: the sun has set"""
    CB = S['cityBlocks']; CB.update(chunkM=520, oneSigns=True, shadows=False); CB['far'] = {**CB['far'], 'tileM': 1900, 'grain': 2.3}; S['avenue']['chunkM'] = 640; S['treeTileM'] = 512
