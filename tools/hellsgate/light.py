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
    # each stretch its own trees: umbrella thorns on the plain, green-gold fever trees by the gorge and the water, candle trees on the hot hill, thorns again on the rim
    Z['stands'] = [{'fromM': a, 'toM': b, 'reachM': 420, 'share': .96, 'mix': m} for a, b, m in ((2100, 6400, {'umbrellathorn': 1}), (7250, 9300, {'fevertree': .7, 'umbrellathorn': .3}), (9500, 13900, {'euphorbia': .75, 'umbrellathorn': .25}), (14000, 17900, {'umbrellathorn': 1}), (18500, 20500, {'fevertree': 1}))]
    S['landPaint'] = {'file': 'textures/land/hellsgate.webp', 'box': [-0.8515, -0.9045, 36.3165, 36.3835], 'dry': True}
    S['water'] = {'lakeReachM': 14000}; S['terrainBuild'].update(lakes=True)
    S['places']['none'] = [[-0.876993, 36.3502, 60000]]      # (white map houses stood about the empty park: python3 tools/drop_houses.py hellsgate)
