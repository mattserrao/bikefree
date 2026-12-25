"""One golden morning for the whole ride (js/engine/routes.js has the engine's own light; this is what phones see), red dirt in both, camera turns come from tools/sights/glances.json."""


def apply(S, api):
    END = api['END']; S['lighting']['sun'] = {'elev': 13.5, 'az': 88}; S['lighting']['tune'].update(sun='#ffd49a', horizon='#f0d8b8', top='#3f7cc0')
    S['road']['surface'] = 'tierra'; S['road'].update(earth='#a0623f', soil='#c4764c', tint=[1.75, 1.0, .62]); S['road']['zones'] = [{'fromM': 0, 'toM': S['road']['zones'][0]['toM'], 'surface': 'tierra', 'wear': .04, 'tone': 1.0, 'warm': .5, 'pavedM': 5.2, 'centre': 0, 'patches': 0, 'edges': False}]
    S['weather']['labels'] = {'clear': 'A golden morning', 'clouds': 'Clouds over the Rift', 'rain': 'A shower off the Mau'}
    V = S['vegetation']; V['cover'] = ['geelgras', 'rooigras', 'geelgras', 'karoobos', 'geelgras', 'rooigras', 'geelgras', 'geelgras']; Z = V['zones']
    # (no Cape flowers on the phones' savanna: dry grasses instead)
    for f in ('alpineflowers', 'paintbrush', 'glacierlily', 'lupine', 'arnica', 'aster', 'fireweed', 'monkeyflower', 'beargrass', 'huckleberry', 'agapant', 'varklelie', 'botterblom', 'vygie', 'erica', 'ericawit'): Z['swap'][f] = 'geelgras'
    Z['flowers'] = {z: ['geelgras', 'rooigras'] for z in ('valley', 'subalpine', 'alpine', 'east', 'creek')}
    Z['roles'].update(fireweed='geelgras', krummholz=['karoobos', 'geelgras'], chute=['karoobos', 'geelgras'])
    S['scrub'] = {'kinds': {'thorn': 2, 'sage': 1}, 'perHa': 34, 'stones': .5, 'tufts': .7, 'tuftTint': [.95, .76, .42]}; S['palette'].update(grass='#a8914e', meadow='#b69c58', forest='#6a6e38', canopy='#626a34', rock='#8a5540', cliff='#7a4636', sand='#a8714c')
    S['verge']['markers'] = {}
    S['landPaint'] = {'file': 'textures/land/hellsgate.webp', 'box': [-0.8515, -0.9045, 36.3165, 36.3835]}
    S['water'] = {'lakeReachM': 14000}; S['terrainBuild'].update(lakes=True)
