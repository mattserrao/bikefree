"""The avalanche galleries of km 16.0–17.6 stand open to the sea: a roof on pillars, the mountain's snow on it, lamps under it (js/world/toolbox/structures/open-gallery.js)."""


def apply(S, api):
    for t in S['mountainRoad']['tunnels']: t.update(name='Avalanche gallery', open={'snow': '#dfe7f1', 'rock': '#4d545f'})
    S['place'][:] = [p for p in S['place'] if p['asset'] != 'no_snowport']      # (the closed arches that stood before them)
