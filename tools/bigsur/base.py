"""What every part stands on: colours, what is planted, the road, the air, the words. (The engine's own light, ground and undergrowth: js/engine/routes.js "bigsur".)"""

TREES = {'mulga0': 'pefko', 'mulga1': 'pefko', 'leccio0': 'liveoak', 'leccio1': 'liveoak', 'giantredwood0': 'redwood', 'giantredwood1': 'redwood', 'redgum0': 'redgum', 'redgum1': 'redgum', 'pinodom0': 'shorepine', 'pinodom1': 'shorepine'}


def apply(S, api):
    W = api['W']; END = W.END
    S['biome'] = 'coast'; S['season'] = 'summer'; S['kits'] = ['models/bigsur/coast.json']; S['place'] = []; S['placeTrim'] = True; S['placeLodM'] = [110, 340]; S['paving'] = []; S['treeRows'] = []; S['viewLanes'] = []; S['boards'] = []; S['roadStub'] = {'lengthM': 4, 'markings': 'us'}
    S['description'] = ('Highway 1 at its best, there and back. From the granite and cypresses of Carmel Highlands along brown cliffs and turquoise coves, over Rocky Creek and Bixby on their white arches, up to Hurricane Point with the whole coast below, past the lighthouse on its rock and the cattle of the old ranch '
                        'into the redwoods, where the river runs behind the inn. Then home the way you came, but not the same ride: the sea on your left, the sun going down into it at Hurricane Point, fog coming in under Bixby Bridge, and lamps along the last miles.')
    S['palette'] = {'grass': '#8b8a55', 'meadow': '#b3a571', 'rock': '#7d7266', 'cliff': '#80705d', 'argillite': '#8c8679', 'snow': '#f1f4f5', 'water': '#1f6f86', 'shallowWater': '#4fb0b0', 'forest': '#4a5a35', 'canopy': '#435232', 'sand': '#dccaa4', 'farTint': '#94a8ba', 'farTintAmount': .32, 'ice': '#dfe9ef', 'scree': '#a08c70', 'cutRock': '#8a7862', 'burn': '#a6a196',
                    'fireweed': '#c4669c', 'shrub': '#6f7649', 'hay': '#c2ae6c', 'farmland': '#a39c5e', 'village': '#a19a80', 'villageAmount': .3, 'turfNeutral': .4}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Afternoon out, sunset home', 'clouds': 'High cloud off the Pacific', 'rain': 'A late spring shower'}}
    S['timeOfDay'] = 'afternoon'
    V = S['vegetation']; V.update(canopyM=14, treeScale=[.8, 1.2], forestDensity=.8, vergeDensity=.9, coverBoost=1.8, density=1, offRoad=True, windows={'everyM': 900, 'lengthM': 240, 'reachM': 340, 'downhill': True, 'downhillM': 220, 'keep': .1, 'atLengthM': 260, 'at': []}); V['zones'].update(pack='southern', dryBelowM=0, maxSlope=.95, broadleafMaxM=0,
        bands=[{'maxM': 9999, 'mix': {'leccio': .62, 'giantredwood': .30, 'mulga': .08}}], town={'giantredwood': .6, 'leccio': .4}, broadleaf={'leccio': .9, 'mulga': .1}, conifer={'giantredwood': .90, 'leccio': .10}, alpine={'leccio': 1}); V['zones']['crowns'] = {**V['zones']['crowns'], 'giantredwood': [5.2, 14], 'leccio': [5.6, 3.0], 'mulga': [4.4, 3.4]}
    V['zones']['roles'].update(snag=['giantredwood0', 'leccio0'], regrowth=['leccio0', 'leccio1'], giants='giantredwood', broadCrowns='leccio')
    S['suite'] = {**S['suite'], 'note': 'the common suite with California’s grown trees', 'treesNote': 'coast redwoods in the canyons, live oaks in the hollows, Monterey cypresses on the points', 'trees': {**S['suite']['trees'], 'leccio0': 'liveoak', 'leccio1': 'liveoak', 'mulga0': 'cypress', 'mulga1': 'cypress', 'pinodom0': 'shorepine', 'pinodom1': 'shorepine', 'giantredwood0': 'redwood', 'giantredwood1': 'redwood'}, 'clouds': .35, 'vergeCards': {'density': .3, 'outM': 10, 'tint': ['#b9a565', '#a89a58', '#c2ae6e', '#8f9452'], 'flowers': .06}}
    S['scrub'] = {'kinds': {'sage': 4, 'garrigue': 3, 'tussock': 2, 'lavender': 1}, 'perHa': 190, 'stones': .5, 'tufts': .6, 'tuftTint': [.84, .74, .5], 'edge': {'bush': 3, 'bracken': 2, 'sapling': 1}}
    S['rocks'] = {'kind': 'granite', 'amount': 1.0, 'sizeM': 9, 'veg': .3, 'crags': .5}; S['groundMesh'] = {'fineCells': 48, 'easeM': [6.6, 17], 'fineRoad': True}
    S['bridgeColors'] = {'structure': '#d3ccba', 'rail': '#e0d9c8'}
    S['road'] = {'markings': 'us', 'surface': 'worn', 'zones': [{'fromM': 0, 'toM': END, 'surface': 'worn', 'tone': 1.10, 'warm': .04, 'pavedM': 6.8, 'centre': 1, 'edges': False, 'patches': .1}]
                 + [{'fromM': a, 'toM': b, 'surface': s, 'tone': t, 'warm': w, 'pavedM': 6.8, 'centre': 1, 'edges': False, 'patches': p} for a, b, s, t, w, p in ((4700, 7650, 'patched', 1.16, .06, .3), (9900, 12600, 'fresh', .96, .02, 0), (16160, 19600, 'worn', 1.2, .07, .25), (24100, 28900, 'patched', 1.14, .05, .3), (30200, 32990, 'worn', .95, .0, .1))]}
    S['verge'].update(markers={'units': 'mi', 'climbs': [{'name': 'Hurricane Point', 'fromM': 14700, 'toM': 17500}]}, rails=False, poles=[], posts=[], debris=[]); S['mountainRoad'] = {'tunnels': [], 'waterfalls': [], 'guardwalls': [], 'culverts': {'fromM': 1500, 'toM': 31500, 'minDepthM': 2.5, 'maxCount': 14}}
    S['cables'] = {'lifts': False, 'power': False, 'reachM': 4000}; S['switchbacks'] = False; S['noHerds'] = True; S['coastRocks'] = True
