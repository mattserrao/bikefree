"""One golden morning for the whole ride (js/engine/routes.js has the engine's own light; this is what phones see), red dirt in both, camera turns come from tools/sights/glances.json."""


def apply(S, api):
    END = api['END']; S['lighting']['sun'] = {'elev': 13.5, 'az': 88}; S['lighting']['tune'].update(sun='#ffd49a', horizon='#f0d8b8', top='#3f7cc0')
    S['road']['surface'] = 'sterrato'; S['road']['zones'] = [{'fromM': 0, 'toM': S['road']['zones'][0]['toM'], 'surface': 'sterrato', 'tone': .74, 'warm': 1.35, 'pavedM': 5.2, 'centre': 0, 'patches': 0, 'edges': False}]
    S['weather']['labels'] = {'clear': 'A golden morning', 'clouds': 'Clouds over the Rift', 'rain': 'A shower off the Mau'}
    V = S['vegetation']; V['cover'] = ['geelgras', 'rooigras', 'geelgras', 'karoobos', 'geelgras', 'rooigras', 'renosterbos', 'geelgras']
    S['landPaint'] = {'file': 'textures/land/hellsgate.webp', 'box': [-0.8515, -0.9045, 36.3165, 36.3835]}
    S['water'] = {'lakeReachM': 14000}; S['terrainBuild'].update(lakes=True)
