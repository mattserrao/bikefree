#!/usr/bin/env python3
"""A route to the toolbox's finish in one command. [run 1, 20 Dec 2026]

    python3 tools/finish.py <route> [<route> …]        writes the scene (its script's, or the file itself), cuts the mountains, says what the checks say
    python3 tools/finish.py <route> --scene            only the scene

One line a route in FINISH: its climate, its light, and what differs. The climate brings the plants past the verge and how the land is cut; the light brings sun,
shade, sky and colour; every route gets the fine trees. Then:  node tools/polish/strip.mjs <route> out.jpg  (a picture a kilometre) and put right by hand what is wrong.
A new map: its rock in tools/rocks.py, one line here. Fields: js/world/toolbox/landscape/scrub.js, tools/relief.py, js/world/toolbox/atmosphere/.
The scene scripts call apply() themselves (italy_scenes.main); what a script sets on purpose for scrub, relief or rocks wins, light and trees are set here.
"""
import json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from scrub import G, M, GREEN, GREY, STRAW

EDGE = {'bush': 3, 'sapling': 2, 'bracken': 3}
OLIVE, MOSS, TAN = (.64, .74, .38), (.5, .72, .3), (.84, .74, .5)
# a climate: plants (scrub), the land's cut (relief)
CLIMATE = {
    'alp': (G({'bracken': 2, 'tussock': 2, 'bush': 1}, 130, .5, .9, GREEN, (1600, {'alpenrose': 4, 'juniper': 2, 'tussock': 2}), edge=EDGE), M(1, .3, 1, 460, .24)),
    'fjord': (G({'heather': 4, 'bracken': 2, 'juniper': 2, 'tussock': 1}, 170, .8, .8, MOSS, edge={'bush': 2, 'sapling': 3, 'bracken': 3}), M(1, .25, .9, 420, .22)),
    'tussockland': (G({'tussock': 6, 'thorn': 2, 'bracken': 1}, 190, .6, .7, TAN, edge=EDGE), M(1, .3, 1, 440, .24)),
    'rainforest': (G({'bracken': 4, 'bush': 3, 'holly': 1}, 190, .5, .8, MOSS, edge={'bush': 3, 'bracken': 5, 'sapling': 2}), M(1.1, .3, 1, 420, .25)),
    'steppe': (G({'thorn': 4, 'tussock': 4, 'sage': 1}, 190, .6, .6, STRAW, edge=EDGE), M(1, .3, 1, 480, .22)),
    'maquis': (G({'garrigue': 4, 'thorn': 2, 'tussock': 2, 'lavender': 1}, 170, .7, .7, OLIVE, edge={'bush': 3, 'holly': 2, 'bracken': 1}), M(.9, .25, .9, 400, .2)),
    'cloudforest': (G({'bracken': 4, 'bush': 4}, 190, .3, .8, MOSS, edge={'bush': 4, 'bracken': 4, 'sapling': 1}), M(1, .25, .9, 400, .24)),
    'drycanyon': (G({'thorn': 3, 'karoo': 3, 'sage': 2}, 160, .9, .4, STRAW, edge={'bush': 2, 'karoo': 2}), M(1.1, .3, 1, 420, .24)),
    'paramo': (G({'tussock': 5, 'bush': 1, 'bracken': 1}, 180, .4, .8, TAN, edge=EDGE), M(.9, .25, .9, 420, .2)),
    'sierra': (G({'garrigue': 3, 'sage': 2, 'tussock': 2, 'bracken': 1}, 140, .9, .6, OLIVE, edge={'bush': 2, 'sapling': 2, 'garrigue': 2}), M(.8, .25, .9, 440, .2)),
    'pacific': (G({'sage': 4, 'garrigue': 3, 'tussock': 3, 'lavender': 1}, 190, .5, .7, TAN, edge=EDGE), M(.9, .2, .9, 380, .2)),
    'outback': (G({'karoo': 4, 'sage': 4, 'tussock': 2}, 170, .9, .4, STRAW), M(.8, .25, .9, 420, .2)),
    'eucalypt': (G({'tussock': 4, 'bracken': 2, 'garrigue': 2}, 150, .5, .8, OLIVE, edge={'bush': 2, 'bracken': 4, 'sapling': 2}), M(.8, .25, .8, 420, .18)),
    'lava': (G({'thorn': 2, 'tussock': 2, 'sage': 2}, 60, 1.4, .15, STRAW), M(.6, .1, .7, 420, .14)),
    'moor': (G({'gorse': 4, 'heather': 4, 'bracken': 2}, 190, .4, .9, GREEN, edge=EDGE), M(.7, .25, .8, 420, .16)),
    'eastwoods': (G({'bracken': 3, 'bush': 2, 'tussock': 2}, 150, .3, .9, GREEN, edge=EDGE), M(.9, .25, .9, 420, .2)),
    'hills': (G({'tussock': 2, 'bush': 1, 'garrigue': 2}, 80, .2, .8, OLIVE, edge=EDGE), M(.5, .15, .6, 380, .12)),
}
# a light: name of the bake, sun's height, sky, horizon, sun, sky's light, strengths (sky, sun), exposure, haze of the air
LIGHT = {
    'morning': ('morning', 27, '#3f80cc', '#d3dfe4', '#ffe4bc', '#e8edf0', 1.55, 2.9, 1.08, .35),
    'day': ('midday', 46, '#3577c6', '#d2e0e8', '#fff0d6', '#e9eef2', 1.6, 2.6, 1.06, .3),
    'afternoon': ('afternoon', 28, '#3f7cc6', '#dfe0da', '#ffe0b2', '#e9edf0', 1.55, 2.9, 1.08, .35),
    'late': ('afternoon', 19, '#4a80c2', '#e6dccb', '#ffd6a2', '#e8ebf0', 1.6, 3.1, 1.1, .4),
}


# a sight that stands at a height of its own (place.yAbs, or a model with its own mountain in it): the land under it keeps the shape the model was made on, this many
# metres round it. The relief had grown over them: Machu Picchu 49 m under the hill, Trollstigen's peaks and Cerro Castillo's turrets inside their mountains. [sights, 23 Dec 2026]
HOLD = {
    'vallesagrado': {'an_fortaleza': 260, 'an_colcas': 90},
    'olympus': {'gr_koryfes': 1350}, 'chapmans': {'za_apostelpeaka': 520, 'za_apostelpeakb': 520, 'za_peakrock': 800},
    'meteora': {'gr_megalo': 170, 'gr_varlaam': 150, 'gr_triada': 130, 'gr_stefanos': 200},
}


def F(climate, light, az=None, *, ground='#8f9674', elev=None, sat=1.0, scrub=None, relief=None, high=None, trees=None, haze=None, snow=None, no=(), **also):
    """az: where the sun stands (None: where it is now); ground: the light the ground gives back; high: treeline plants from this height; haze: scene vista.haze; snow: how white the tops are (0–1); no: 'scrub', 'relief', 'light'; also: whole scene keys."""
    return dict(climate=climate, light=light, az=az, ground=ground, elev=elev, sat=sat, scrub=scrub or {}, relief=relief or {}, high=high, trees=trees or {}, haze=haze, snow=snow, no=no, also=also)


FINISH = {
    # Switzerland, Austria, the Dolomites, the Stelvio
    'stelvio': F('alp', 'morning', high=1900, snow=.95, scrub={'tuftMaxM': 2450, 'maxM': 2600}), 'furka': F('alp', 'afternoon', high=1500, snow=.8, scrub={'tuftMaxM': 2400}), 'tremola': F('alp', 'morning', high=1500), 'glockner': F('alp', 'morning', high=1750, snow=.85, scrub={'stoneColor': '#85888a', 'tuftMaxM': 2350}),
    'lavaux': F('hills', 'late', ground='#a89a78', scrub={'perHa': 60}, no=('light',)), 'trecime': F('alp', 'day', high=1850, elev=38, sat=.94, relief={'drama': .35, 'gullyM': 360, 'depth': .28, 'hold': [{'lat': 46.6179, 'lon': 12.3016, 'radiusM': 750}]}),      # (where the old towers stood when the land was cut; tools/trecime/ground.py lays the new ones' scree over it)
   
    # Patagonia
    'paine': F('steppe', 'late', 76, snow=.85, elev=11), 'chalten': F('steppe', 'morning', 60, snow=.85), 'castillo': F('steppe', 'afternoon', 310, snow=.8, high=900), 'ushuaia': F('fjord', 'late', 300, snow=.85),
    # the United States
    'bigsur': F('pacific', 'afternoon', 235, no=('relief',), rocks={'kind': 'granite', 'amount': .8, 'sizeM': 10, 'veg': .6, 'crags': .7, 'clear': [[14950, 15420], [17250, 17600]]}, ground='#9a9c78', elev=36, sat=.9, palette={'meadow': '#b3aa7c', 'grass': '#74824f'}), 'goingtothesun': F('alp', 'morning', 110, high=1600, snow=.8), 'hetchhetchy': F('sierra', 'day', 150, ground='#a09c84', elev=40),
    'haleakala': F('lava', 'morning', 95, ground='#93856f'),
    # Norway, New Zealand (the sun in the north there)
    'atlantic': F('fjord', 'afternoon', 246, snow=.5), 'dalsnibba': F('fjord', 'morning', 118, high=900, snow=.85), 'lofoten': F('fjord', 'day', no=('light',), scrub={'kinds': {'juniper': 3, 'heather': 1}, 'perHa': 45, 'stones': 1.1, 'tufts': 0, 'edge': {}}), 'trollstigen': F('fjord', 'late', 300, relief={'hold': [{'lat': 62.4618, 'lon': 7.65, 'radiusM': 420}, {'lat': 62.4726, 'lon': 7.6396, 'radiusM': 480}, {'lat': 62.4858, 'lon': 7.7176, 'radiusM': 520}, {'lat': 62.481, 'lon': 7.7306, 'radiusM': 520}, {'lat': 62.4726, 'lon': 7.6994, 'radiusM': 520}, {'lat': 62.4618, 'lon': 7.7514, 'radiusM': 520}, {'lat': 62.4498, 'lon': 7.7072, 'radiusM': 520}]}, snow=.8),
    'aoraki': F('tussockland', 'day', 30, snow=1.2, snowLineM=1500), 'crownrange': F('tussockland', 'afternoon', 318, snow=.8), 'milford': F('rainforest', 'day', 335, snow=.75), 'queenstown': F('tussockland', 'afternoon', 330, snow=.85),
    # the Andes and Colombia (the old streets keep their own light)
    'deathroad': F('cloudforest', 'afternoon', no=('light',)), 'machupicchu': F('cloudforest', 'morning', no=('light',), relief={'hold': [{'lat': -13.16365, 'lon': -72.545, 'radiusM': 330}]}), 'uyuni': F('lava', 'day', no=('light', 'scrub', 'relief')), 'vallesagrado': F('drycanyon', 'late', no=('light',), snow=.6),
    'chicamocha': F('drycanyon', 'late', no=('light',)), 'cocora': F('cloudforest', 'morning', no=('light',)), 'letras': F('paramo', 'morning', no=('light',), snow=.95), 'km18': F('cloudforest', 'morning', no=('light',)), 'picodeaguila': F('cloudforest', 'morning', no=('light',)),
    # Italy (the old streets keep their light), Greece, Australia
    'cipressapoggio': F('maquis', 'late', no=('light',)), 'ghisallo': F('eastwoods', 'late', no=('light',)), 'siena': F('hills', 'morning', no=('light',), scrub={'perHa': 50}),
    'meteora': F('maquis', 'morning', 128, ground='#9c9474'), 'olympus': F('alp', 'morning', 132, high=1500, snow=.75), 'santorini': F('maquis', 'late', 275, ground='#a8997c', trees={}, scrub={'perHa': 90, 'tufts': .35}),
    'apostles': F('eucalypt', 'afternoon', 292, ground='#a2946c'), 'falls': F('eucalypt', 'morning', 62), 'silverton': F('outback', 'late', 285, no=('light',), ground='#a07a58', sat=.95),
    # Japan, Taiwan, the Isle of Man, the Cape, the Sahara
    'fuji': F('eastwoods', 'morning', 112, snow=1), 'shimanami': F('eastwoods', 'morning', 92, elev=30, no=('light',)), 'wuling': F('cloudforest', 'afternoon', 255), 'snaefell': F('moor', 'afternoon', 235, ground='#8c9468'),
    'chapmans': F('maquis', 'late', 285, ground='#a0927a'), 'merzouga': F('outback', 'late', ground='#b08a5c', sat=.95, scrub={'perHa': 30, 'stones': .25, 'tufts': .12, 'edge': {}}, no=('relief',)),
}
FINISH['castillo'] = F('steppe', 'morning', 68, snow=.8, high=900)      # [castillo treatment, 24 Dec 2026] (a line of its own: other sessions change the row above)


# [run 2, 20 Dec 2026] each route's own house set (models/homes, the building-sets branch's 42 regions): in place of the map's buildings near the road. The big cities keep their blocks
HOMES = {r: k for k, rs in {
    'patagonia': 'paine chalten castillo ushuaia', 'dolomites': 'stelvio trecime', 'swissalps': 'furka', 'ticino': 'tremola', 'salzburg': 'glockner', 'lavaux': 'lavaux',
    'fjords': 'trollstigen dalsnibba atlantic', 'lofoten': 'lofoten', 'southisland': 'aoraki crownrange milford queenstown', 'victoria': 'apostles falls', 'outback': 'silverton',
    'cyclades': 'santorini', 'greekvillage': 'meteora olympus', 'attica': 'athens', 'manx': 'snaefell', 'taiwan': 'wuling', 'japan': 'fuji shimanami', 'california': 'bigsur hetchhetchy',
    'rockies': 'goingtothesun', 'sydney': 'sydney', 'hawaii': 'haleakala', 'cauca': 'km18 picodeaguila', 'coffee': 'cocora letras', 'caribbean': 'cartagena', 'santander': 'chicamocha', 'yungas': 'deathroad',
    'sacredvalley': 'vallesagrado machupicchu', 'altiplano': 'uyuni', 'cape': 'chapmans capepoint franschhoek', 'karoo': 'swartberg', 'flanders': 'roubaix', 'provence': 'ventoux',
    'dauphine': 'alpedhuez', 'tuscany': 'siena', 'liguria': 'cipressapoggio', 'lakes': 'ghisallo', 'mallorca': 'sacalobra', 'basque': 'jaizkibel', 'asturias': 'angliru', 'atlas': 'tichka dades',
    'sahara': 'merzouga'}.items() for r in rs.split()}
HOMES_ON = {'alpedhuez', 'angliru', 'aoraki', 'apostles', 'athens', 'atlantic', 'bigsur', 'capepoint', 'cartagena', 'castillo', 'chalten', 'chapmans', 'chicamocha', 'cipressapoggio', 'cocora', 'crownrange', 'dades', 'dalsnibba', 'deathroad', 'falls', 'franschhoek', 'fuji', 'furka', 'ghisallo', 'glockner', 'goingtothesun', 'haleakala', 'hetchhetchy', 'jaizkibel', 'km18', 'letras', 'lofoten', 'machupicchu', 'merzouga', 'meteora', 'milford', 'olympus', 'paine', 'picodeaguila', 'queenstown', 'roubaix', 'sacalobra', 'santorini', 'shimanami', 'siena', 'silverton', 'snaefell', 'stelvio', 'swartberg', 'tichka', 'trecime', 'tremola', 'trollstigen', 'ushuaia', 'uyuni', 'vallesagrado', 'ventoux', 'wuling'}      # (the routes switched on so far: one region a branch)


# [run 3] farmland in the set's own crops, plot by plot (homes.js fields): the famous terraces and the stretches where nothing changes
FIELDS = {'lavaux': [{'fromM': 11000, 'toM': 11800, 'side': 'right', 'offM': [9, 60]}, {'fromM': 11900, 'toM': 15400, 'side': 'right', 'offM': [9, 60]}, {'fromM': 15500, 'toM': 19100, 'side': 'right', 'offM': [9, 60]}, {'fromM': 19400, 'toM': 20100, 'side': 'right', 'offM': [9, 60]}, {'fromM': 20500, 'toM': 21200, 'side': 'right', 'offM': [9, 60]}, {'fromM': 21300, 'toM': 21700, 'side': 'right', 'offM': [9, 60]}]}      # (the uphill side between Lutry and Rivaz: italy_scenes.uphill)


def homes(rid, S):
    if rid in HOMES_ON and 'homes' not in S and S.get('placesFile'): S['homes'] = {'set': HOMES[rid], 'map': True, 'seed': sum(map(ord, rid)), **({'fields': FIELDS[rid]} if rid in FIELDS else {})}
    return S


# [run 3, 20 Dec 2026] the great sights a rider comes for (scene "sights", measured by tools/polish/ride_check.mjs: how big, how clear, how long in view). From general
# knowledge, not a survey: topM a summit's height, heightM what stands above its foot, wideM its width. A route's own list in its script wins.
def g(name, lat, lon, top=None, h=None, w=1500, **k): return {'name': name, 'lat': lat, 'lon': lon, **({'topM': top} if top else {'heightM': h}), 'wideM': w, **k}
SIGHTS = {
    'stelvio': [g('Ortler', 46.5086, 10.5447, 3905, w=3000)],
    'furka': [g('The Rhone Glacier', 46.575, 8.385, 2700, w=1500), g('Galenstock', 46.594, 8.402, 3586, w=2000), g('Hotel Belvédère', 46.5755, 8.3778, h=15, w=40, minDeg=3)],
    'tremola': [g('Pizzo Lucendro', 46.556, 8.533, 2963)],
    'glockner': [g('Edelweissspitze', 47.1235, 12.8306, 2571, w=600)],
    'trecime': [g('Tre Cime di Lavaredo', 46.620577, 12.305012, 3080, w=1300), g('Cadini di Misurina', 46.59, 12.27, 2839, w=2000)],
    'bigsur': [g('Bixby Creek Bridge', 36.3715, -121.9017, h=85, w=200, minDeg=4), g('Point Sur', 36.3066, -121.9013, h=110, w=300, minDeg=4)],
    'goingtothesun': [g('Mount Jackson', 48.617, -113.668, 3064, w=3000), g('Clements Mountain', 48.693, -113.737, 2670, w=1500)],
    'hetchhetchy': [g('Wapama Falls', 37.957, -119.75, h=400, w=120, minDeg=4), g('Kolana Rock', 37.94, -119.74, h=600, w=800)],
    'haleakala': [g('The summit', 20.7098, -156.2533, 3055, w=600)],
    'trollstigen': [g('Stigfossen', 62.453, 7.672, h=240, w=60, minDeg=4), g('Bispen', 62.462, 7.64, 1462, w=1200)],
    'dalsnibba': [g('Dalsnibba', 62.0447, 7.2722, 1476, w=1500)],
    'atlantic': [g('Storseisundet Bridge', 63.017, 7.355, h=23, w=260, minDeg=3)],
    'lofoten': [g('Olstind', 67.948, 13.141, 674, w=800), g('Reinebringen', 67.93, 13.07, 448, w=1000)],
    'aoraki': [g('Aoraki / Mount Cook', -43.5950, 170.1418, 3724, w=4000), g('Mount Sefton', -43.67, 170.05, 3151, w=3000)],
    'crownrange': [g('The Remarkables', -45.05, 168.81, 2319, w=6000)],
    'queenstown': [g('The Remarkables', -45.05, 168.81, 2319, w=6000), g('Cecil Peak', -45.1, 168.62, 1978, w=3000), g('Walter Peak', -45.12, 168.55, 1800, w=3000)],
    'apostles': [g('The Twelve Apostles', -38.665, 143.104, h=45, w=600, minDeg=3), g('Loch Ard Gorge', -38.646, 143.07, h=30, w=200, minDeg=3)],
    'fuji': [g('Mount Fuji', 35.3606, 138.7274, 3776, w=25000)],
    'wuling': [g('Hehuanshan', 24.14, 121.27, 3422, w=3000)],
    'shimanami': [g('Kurushima-Kaikyō Bridge', 34.12, 132.99, h=180, w=4000, minDeg=4)],
    'snaefell': [g('Snaefell', 54.263, -4.462, 621, w=2500)],
    'machupicchu': [g('Huayna Picchu', -13.156086, -72.545535, 2806, w=260), g('The citadel', -13.16185, -72.5451, 2452, w=220), g('Putucusi', -13.153, -72.53, 2560, w=600)],
    'vallesagrado': [g('Ollantaytambo', -13.258, -72.265, h=60, w=300, minDeg=3)],
    'meteora': [g('Varlaam', 39.7246, 21.6296, h=230, w=130), g('The Great Meteoron', 39.7258, 21.6257, h=250, w=170)],
    'siena': [g('Torre del Mangia', 43.318, 11.3317, h=102, w=12, minDeg=3)],
    'ventoux': [g('The summit', 44.1739, 5.2785, 1909, w=3000)],
    'merzouga': [g('Erg Chebbi', 31.15, -3.99, h=150, w=8000, minDeg=3)],
    'chapmans': [g("Chapman's Peak", -34.08, 18.36, 593, w=1200), g('The Sentinel', -34.06, 18.35, 331, w=800)],
    'capepoint': [g('Cape Point lighthouse', -34.3523, 18.4964, h=240, w=200, minDeg=3)],
}


# [batch 4, fog-and-air] the hand-kept country routes the air rule did not reach (ride_check air3km .25–.61): the far view
# opened, the place's mood kept — a softer step than the finished routes' (their own light was tuned with the haze in it).
#   rid: (fogNearM, fogFarM, airDensity, haze strength, haze rangeM) — floors for the distances, ceilings for the thickness
AIR_SOFT = {r: (4500, 45000, 1.4e-4, .36, 10000) for r in ('ventoux', 'alpedhuez', 'km18', 'picodeaguila', 'cocora', 'cipressapoggio', 'siena', 'ghisallo', 'sacalobra')}
AIR_SOFT['sacalobra'] = (5500, 55000, 1e-4, .2, 12000)      # (by the sea, the air low and thick: a little more)
AIR_SOFT['roubaix'] = (3200, 32000, 2.2e-4, .34, 7000)      # (the north's grey morning stays grey, but the next village shows)
# [visual review, 21 Dec 2026] (owner: clearer air in the cities: a thing 3 km off keeps two thirds of itself)
AIR_SOFT.update({'tokyo': (2200, 13000, 1.1e-4, .3, 7000), 'kyoto': (2200, 24000, 2e-4, .2, 7000), 'centralpark': (2600, 14000, 1e-4, .2, 9000)})


def air_soft(S, near, far, dens, hs, hr):
    A = S.get('atmosphere') or {}
    S['atmosphere'] = {**A, 'fogNearM': max(A.get('fogNearM', 0), near), 'fogFarM': max(A.get('fogFarM', 0), far), 'airDensity': min(A.get('airDensity', dens), dens)}
    H = (S.get('vista') or {}).get('haze')
    if H: S['vista']['haze'] = {**H, 'strength': min(H.get('strength', hs), hs), 'rangeM': max(H.get('rangeM', 0), hr)}
    return S


# [visual review, round 3, 21 Dec 2026] snowfields near the road (js/world/toolbox/materials/snowfield.js) on the snowy passes
SNOWFIELD = {'stelvio': {'amount': 1}, 'glockner': {'amount': 1}}


# where the camera turns at the finish: (compass bearing, side, more). The ones here looked at a wall, a roof, a tree or a bank (tools/sights/finish.mjs finds the bearings). [sights, 23 Dec 2026]
FINISH_LOOK = {
    'deathroad': (250, 'left', {'pushM': 24}), 'patios': (331, 'left', {'clearM': 300, 'liftM': 42, 'pushM': 14, 'pitchDeg': -9}), 'nuwaraeliya': (25, 'left', {'clearM': 90}), 'flanders': (195, 'left', {'liftM': 15}), 'haivan': (26, 'left', {'liftM': 6, 'pushM': 9}), 'jaizkibel': (80, 'right', {'liftM': 12}),
    'paris': (295, 'left', {'turnDeg': 14, 'liftM': 1, 'pushM': -7, 'pitchDeg': 6, 'arcM': 3, 'arcUpM': .5, 'swingS': 5}), 'jebeljais': (90, 'right', {'liftM': 26, 'pitchDeg': -6}),
    'dades': (345, 'left', {}), 'letras': (183, 'left', {}),
<<<<<<< HEAD
    'tourmalet': (195, 'right', {}), 'icefields': (5, 'right', {'clearM': 150}), 'hanoi': (272, 'right', {'clearM': 150, 'pushM': 14, 'liftM': 7}),
=======
    'tourmalet': (195, 'right', {}), 'hanoi': (258, 'right', {'clearM': 150}),
>>>>>>> origin/main
    'hardknott': (46, 'right', {'liftM': 26, 'clearM': 240, 'pushM': 6, 'pitchDeg': 0, 'wideDeg': -27}), 'lemmon': (280, 'left', {'clearM': 90}), 'cocora': (320, 'left', {'clearM': 110}),
    'rastro': (30, 'right', {'clearM': 110}),
}


# [route audit, 23 Dec 2026] Houses from another country (17 routes named). Two causes: a building plan carried over from the route a script was copied from
# (Tourmalet and Tokyo still had the whole Provence → Isère list), and Italian town houses filling the Alpine and Greek streets.
SHUT = [{'wall': '#ece6da', 'trim': '#5a4a3e', 'frame': '#f0ead8', 'accent': '#cfc6b4'}, {'wall': '#dfd8c9', 'trim': '#46584c', 'frame': '#f0ead8', 'accent': '#c4baa6'}, {'wall': '#d3cabb', 'trim': '#6a3a2e', 'frame': '#f0ead8', 'accent': '#b8ad9a'}, {'wall': '#f0ece2', 'trim': '#4a4f54', 'frame': '#f0ead8', 'accent': '#d2cabb'}]
PYR = {'preset': 'dauphine', 'stone': '#8f8c86', 'schemes': [{'wall': '#d9d5cb', 'trim': '#5a4a3e', 'frame': '#efeae0', 'accent': '#a8a49a'}, {'wall': '#c2beb4', 'trim': '#6a3a2e', 'frame': '#efeae0', 'accent': '#a09c92'}, {'wall': '#e6e2d8', 'trim': '#4a5a50', 'frame': '#f2ede4', 'accent': '#b0aca2'}, {'wall': '#a9a59b', 'trim': '#5b6470', 'frame': '#efeae0', 'accent': '#8f8b82'}],
       'walls': {'render': .4, 'rough': .15, 'rubble': .45}, 'roofs': {'slate': 1}, 'forms': {'gable': .7, 'halfHip': .3}, 'pitch': 47, 'shutters': .5}
HOUSES = {      # route → the preset stretches: a list (all of them) or a dict (added to each stretch)
    'tourmalet': [PYR], 'tokyo': [{'preset': 'toshi'}], 'vallesagrado': {'shutters': 0}, 'capepoint': {'shutters': .08}, 'wuling': {'walls': {'render': 1}, 'shutters': 0},
    'milford': {'schemes': [{'wall': '#5f6a5c', 'trim': '#3c4144', 'frame': '#e8e4d8', 'accent': '#8f877a'}, {'wall': '#6a5644', 'trim': '#3c3028', 'frame': '#e8e4d8', 'accent': '#8f877a'}, {'wall': '#7c7468', 'trim': '#4a3f34', 'frame': '#e8e4d8', 'accent': '#6a6256'}], 'blockFrom': 0, 'maxBlockFloors': 2},
    'queenstown': {'maxFloors': 3, 'maxBlockFloors': 3, 'tallTownHouses': False}, 'flanders': {'shutters': .25, 'walls': {'brick': .95, 'render': .05}},
}
STREET = {'stretta': 'dauphine', 'bottega': 'grange', 'rimessa': 'grange', 'alta': 'dauphine'}      # (in a street of the Alps, the Pyrenees or the Carpathians)
GREEK = {'stretta': 'archontiko', 'rimessa': 'spiti'}


def houses(rid, S):
    K, h = S.get('buildingKit'), HOUSES.get(rid)
    if K and h: h = {k: v for k, v in h.items() if k != 'blockFrom'} if isinstance(h, dict) else h; K['styles'] = json.loads(json.dumps(h)) if isinstance(h, list) else [{**q, **h} for q in K.get('styles') or [{}]]
    swap = STREET if rid in ('tourmalet', 'transfagarasan', 'alpedhuez') else GREEK if rid in ('meteora', 'olympus') else None
    for q in (S.get('oldTown') or {}).get('stretches', []) if swap else []:
        if q.get('houses'): q['houses'] = [swap.get(n, n) for n in q['houses']]
    if rid == 'santorini' and isinstance(S.get('homes'), dict): S['homes'].update({'walls': ['#ffffff', '#fbfbf6', '#f8f6ee', '#ffffff', '#f4f1e6'], 'trims': [['#2f66b0', '#2f66b0'], ['#3f7fb8', '#f4f1e8'], ['#4f8f9a', '#4f8f9a']], 'wear': .02})      # (Fira is whitewashed, its doors blue)
    if rid == 'tourmalet': S['place'] = [p for p in S.get('place', []) if p['asset'] not in ('fr_borie', 'fr_mas', 'fr_ruches')]      # (Provence's dry-stone domes, farm and hives)
    return S


def glances(_c={}):
    if not _c: _c.update(json.load(open(os.path.join(ROOT, 'tools', 'sights', 'glances.json'))))
    return _c


def apply(rid, S):
    if rid in SNOWFIELD: S['snowfield'] = SNOWFIELD[rid]
    if S.get('place'): S['place'] = [p for p in S['place'] if not re.search(r'camper|_rv|bobil', p['asset'])]      # (the owner's rule: no parked camper vans)
    S = homes(rid, S); S = houses(rid, S)
    if rid in SIGHTS and not S.get('sights'): S['sights'] = SIGHTS[rid]
    if not rid.startswith('pgh'):      # (the slow camera turns to the route's sights: tools/sights/; Pittsburgh's are its own script's)
        S.pop('glances', None); G = glances().get(rid)
        if G: S['glances'] = G
    if rid in FINISH_LOOK and S.get('finishView'): b, side, more = FINISH_LOOK[rid]; S['finishView'] = {**{k: v for k, v in S['finishView'].items() if k != 'viewDeg'}, 'bearingDeg': b, 'side': side, **more}
    q = FINISH.get(rid)
    if not q:      # (finished by hand before, or a city: the fine trees only — the owner's word, 20 Dec 2026: "approved")
        if isinstance(S.get('trees'), dict) and (S.get('suite') or {}).get('trees'): S['trees'] = {'look': 'fine', 'trunks': 'v2', **S['trees']}
        T = (S.get('suite') or {}).get('trees') or {}
        if T.get('oak0') == 'gambel' and S.get('season') != 'fall': T['oak0'] = 'roverella'      # [toolbox regions, 21 Dec] (the same as below, for the routes finished by hand: the desert oak's autumn red in summer)
        if rid in AIR_SOFT: S = air_soft(S, *AIR_SOFT[rid])
        return S
    sc, rl = CLIMATE[q['climate']]
    if 'scrub' not in S and 'scrub' not in q['no']:
        S['scrub'] = {**json.loads(json.dumps(sc)), **q['scrub']}
        if q['high'] and 'high' in S['scrub']: S['scrub']['high']['fromM'] = q['high']
    if 'relief' not in S and 'relief' not in q['no']: S['relief'] = {**rl, **q['relief']}
    if rid in HOLD and S.get('relief'): S['relief']['hold'] = [{'lat': p['lat'], 'lon': p['lon'], 'radiusM': HOLD[rid][p['asset']]} for p in S.get('place', []) if p['asset'] in HOLD[rid] and 'lat' in p]
    if 'light' not in q['no']:
        baked, el, top, hor, sun, sky, hemi, si, ex, air = LIGHT[q['light']]; L = S.get('lighting') or {}; el = q['elev'] or el; az = q['az'] if q['az'] is not None else (L.get('sun') or {}).get('az', 140)
        S['timeOfDay'] = baked; S['lighting'] = {'windowM': 6000, **{k: v for k, v in L.items() if k in ('windowM', 'fine')}, 'baked': baked, 'sun': {'elev': el, 'az': az}, 'shade': [1, .62],
                                                 'tune': {'elev': el, 'az': az, 'top': top, 'horizon': hor, 'sun': sun, 'hemiSky': sky, 'hemiGround': q['ground'], 'hemiI': hemi, 'sunI': si, 'exposure': ex}}
        S['grade'] = {'contact': 0, 'bloom': .12, 'temperature': .02, 'saturation': q['sat'], 'highlights': [.53, .51, .48]}; S['sky'] = {'shafts': 1, 'flare': 2}
        S['effects'] = {**(S.get('effects') or {}), 'grade': {'saturation': .92, 'contrast': .07, 'warm': .2, 'lift': .02, 'sun': 1.14, 'sky': .95}, 'sky': {'clouds': .22, 'glow': .42, 'burst': 1}}; S['atmosphere'] = {**(S.get('atmosphere') or {}), 'air': air}
    # [run 3] the far view stays: fog that began 1.5 km out and thick air hid what people ride to see (ride_check: air3km under .7 on Big Sur, Machu Picchu, Death Road)
    A = S.get('atmosphere') or {}
    if 'light' not in q['no'] and (A.get('fogNearM', 99999) < 6000 or A.get('airDensity', 0) > 8e-5):
        S['atmosphere'] = {**A, 'fogNearM': max(A.get('fogNearM', 0), 7000), 'fogFarM': max(A.get('fogFarM', 0), 70000), 'airDensity': min(A.get('airDensity', 6e-5), 6e-5)}
        if S.get('vista', {}).get('haze'): S['vista']['haze'] = {**S['vista']['haze'], 'strength': min(S['vista']['haze'].get('strength', .2), .22), 'rangeM': max(S['vista']['haze'].get('rangeM', 0), 14000)}
    elif rid in AIR_SOFT: S = air_soft(S, *AIR_SOFT[rid])      # (a light kept by hand: the softer step)
    if q['haze'] and S.get('vista'): S['vista']['haze'] = {**(S['vista'].get('haze') or {}), **q['haze']}
    if isinstance(S.get('trees'), dict) and S.get('suite', {}).get('trees'):
        S['trees'] = {'look': 'fine', 'trunks': 'v2', **S['trees']}; T = S['suite']['trees']      # (trunks v2: the owner, 20 Dec 2026, "on everywhere")
        for k in ('blackpine0', 'blackpine1'):
            if T.get(k) == 'whitepine': T[k] = 'pino'
        if T.get('oak0') == 'gambel' and S.get('season') != 'fall': T['oak0'] = 'roverella'      # (a desert oak in its autumn red, in an alpine June)
        T.update(q['trees'])
    # the asphalt: grey in this light (the old browns and the photo-measured factors of road-balance.js were against the old light)
    if 'light' not in q['no']:
        for z in S.get('road', {}).get('zones', []):
            if z.get('surface') in ('fresh', 'worn', 'alpine', 'patched', 'chipseal', None): z['warm'] = min(z.get('warm', .06), .08); z['tone'] = min(z.get('tone', 1.16), 1.24)
    # snow: a steeper mountain sheds what lay on its smooth old self; it is held in the gullies and laid over the tops again
    if q['snow'] and S.get('vista'): S['vista']['snow'] = {**(S['vista'].get('snow') or {}), 'gullies': 1, 'ledges': .8, 'blanket': q['snow']}
    if S.get('assets') == 'models/scenery/coastal.json' and S.get('vegetation', {}).get('layout') != 'forest-edge': S['vegetation'] = {**S.get('vegetation', {}), 'rocks': False}      # (that kit's faceted stones)
    if S.get('rocks'): S.pop('cliffRocks', None)      # (the shared rocks stand there)
    for k, v in q['also'].items(): S[k] = {**S[k], **v} if isinstance(v, dict) and isinstance(S.get(k), dict) else v
    return S


def balance():
    """A finished route's road needs no factor of its own."""
    import re
    p = os.path.join(ROOT, 'js/world/toolbox/road-balance.js'); T = open(p).read().split('\n'); names = {json.load(open(os.path.join(ROOT, f'routes/scenes/{r}.json'))).get(k) for r, q in FINISH.items() if 'light' not in q['no'] for k in ('title', 'region')}
    keep = [l for l in T if not ((m := re.match(r'  "([^"]+)": \[', l)) and m[1] in names)]; len(keep) < len(T) and (open(p, 'w').write('\n'.join(keep)), print(f'road-balance.js: {len(T) - len(keep)} factors gone'))


def script_of(rid):
    import re
    for n in sorted(os.listdir(os.path.join(ROOT, 'tools'))):
        if n.endswith('_scenes.py') and re.search(rf"['\"]{rid}['\"]\s*:\s*\w+", open(os.path.join(ROOT, 'tools', n)).read()): return n
    return {'km18': 'km18_scene.py', 'picodeaguila': 'picodeaguila_scene.py'}.get(rid)


def write(rid):
    n = script_of(rid)
    if n: return print(subprocess.run([sys.executable, f'tools/{n}', *([] if n.endswith('_scene.py') else [rid])], cwd=ROOT, capture_output=True, text=True).stdout.strip().split('\n')[-1])
    p = os.path.join(ROOT, f'routes/scenes/{rid}.json'); S = json.load(open(p)); rid in FINISH and [S.pop(k, None) for k in ('scrub', 'relief')]; S.pop('sights', None); S = apply(rid, S); items = list(S.items())      # (kept by hand: one key a line from now on)
    open(p, 'w').write('\n'.join(['{'] + [f'  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' + (',' if i < len(items) - 1 else '') for i, (k, v) in enumerate(items)] + ['}']) + '\n'); print(f'wrote routes/scenes/{rid}.json (by hand)')


if __name__ == '__main__':
    ids = [a for a in sys.argv[1:] if not a.startswith('-')]
    for rid in ids:
        if rid not in FINISH: sys.exit(f'{rid}: give it a line in FINISH first')
        write(rid); balance()
        if '--scene' not in sys.argv and json.load(open(os.path.join(ROOT, f'routes/scenes/{rid}.json'))).get('relief'): import relief; relief.relief(rid)
    if '--scene' not in sys.argv: subprocess.run(['node', 'tools/polish/ride_check.mjs', *ids, '--brief'], cwd=ROOT)
