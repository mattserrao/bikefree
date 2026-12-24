#!/usr/bin/env python3
"""Old streets for any route's scene script: the houses of a region closed on both sides of the road, its paints, and the low sun that shows them. [colombia finish, 19 Dec 2026]

    from old_town import old_town
    old_town(S, [(40, 606)], region='co', seed=5, sun=(17, 106), baked='morning', colours={…})      # last, just before "return S": it takes the scene's own things out of the way

region: one of REGIONS below (which Blender kit, wall colours, pairs of paint, what shows under fallen plaster). stretches: (fromM, toM), (fromM, toM, [house names]) or (fromM, toM, names or None, {walkM, walls, sides, gaps …}).
sun: (height, azimuth) in degrees, best 12–24° high and within 40° of the way the street runs. The kits: tools/blender/town/ → models/town/. Drawn by js/world/toolbox/city/old-town.js. A new region: add its houses to
tools/blender/town/town_andes.py or town_medi.py and a line here.
"""
CAL = ['#ece6d8', '#f0eadc', '#e4dccc', '#ede2cc', '#e2e2da', '#f1e6d0', '#e6dcc4', '#e9e6e0']      # limewash
REGIONS = {
    # an Italian town, earth colours
    'it': {'kit': 'it'},
    # Colombia's coffee towns: white walls, bright pairs of paint on doors and frames
    'co': {'kit': 'co', 'walls': CAL, 'trims': [['#1f5a9c', '#d9a632'], ['#a8322a', '#2f6f4a'], ['#2c6e4c', '#cf7a30'], ['#1f7a78', '#b8402e'], ['#7a3a2c', '#3a74a0'], ['#c9692a', '#24597a']], 'wear': .12, 'walkM': 2.6},
    # Santander: the same carpentry in green and brown, mud wall under the lime
    'santander': {'kit': 'co', 'houses': ['casabaja', 'ventanales', 'corredor', 'tienda', 'solar', 'estrecha', 'cafe'], 'walls': ['#ece4d4', '#e8dcc6', '#e2d2b4', '#efe6d6', '#d9c4a0', '#e6dfd2'],
                  'trims': [['#2f5f44', '#4a3222'], ['#5a3a26', '#8a7a5c'], ['#2a5a6a', '#6b4a33'], ['#3f6a4a', '#b08a4a'], ['#6b2f26', '#5a4a3a'], ['#35607a', '#7a5a3c']], 'under': {'color': '#b98a68', 'surface': 8}, 'wear': .3, 'walkM': 2.6},
    # Cartagena's walled town
    'cartagena': {'kit': 'ct', 'walls': ['#d9a441', '#c4674a', '#5f86a8', '#e6d8bc', '#d08a5a', '#7fa08a', '#e0bf86', '#b5574a', '#8fa9ba', '#ead9c4', '#c98f7a', '#d9b36a'],
                  'trims': [['#4a3222', '#6b4a33'], ['#2f5f4a', '#5a3a26'], ['#5a3a26', '#e6dcc8'], ['#2a4a6a', '#6b4a33'], ['#6b2f26', '#4a3222'], ['#3a5a44', '#e6dcc8']], 'wear': .55, 'walkM': 2.2},
    # a hillside barrio: hollow block, bare concrete, painted fronts
    'barrio': {'kit': 'ba', 'walls': ['#d9cfae', '#8fae9a', '#d9a884', '#e6dcc4', '#a9b8c0', '#d9b96a', '#c98f7a', '#e2d6c0', '#9ab0a0', '#d0c4b0'],
               'trims': [['#3a5f7a', '#e0dccf'], ['#4a5a50', '#c9463a'], ['#6b2f26', '#d9b04a'], ['#2f6a5a', '#e0dccf'], ['#5a5f66', '#3a5f7a'], ['#8a4a2c', '#4a5a50']], 'under': {'color': '#b8876a', 'surface': 10}, 'wear': .6, 'walkM': 2.3},
    # the Sacred Valley: Inca stone at the foot, adobe and lime above
    'valle': {'kit': ['pe', 'ba'], 'houses': ['casainca', 'adobe_', 'posada', 'chicheria', 'celeste', 'cancha'], 'walls': ['#e9e2d2', '#d9b98a', '#e6dcc8', '#c99a6a', '#dfd2ba', '#d0a884', '#ece6da', '#c8a27a'],
              'trims': [['#2a5f9a', '#2a5f9a'], ['#2f6f86', '#8a3a2c'], ['#3a6a4a', '#3a6a4a'], ['#5a3a26', '#8a3a2c'], ['#3f7aa8', '#e6dcc8'], ['#6b4a33', '#6b4a33']], 'under': {'color': '#b08c68', 'surface': 8}, 'wear': .75, 'walkM': 2.5},
    # [spain finish] the Basque coast: white walls, timber and balconies in one strong paint
    'euskadi': {'kit': 'eu', 'walls': ['#efe9dc', '#e9e2d2', '#f1ece2', '#e6dcc6', '#ece4d6', '#e2d9c4'], 'trims': [['#8a2a24', '#c9463a'], ['#24563e', '#d9d2c0'], ['#1f4a78', '#d9d2c0'], ['#6b2f26', '#2f6a4a'], ['#2f5f5a', '#c9463a'], ['#7a3a22', '#d9b04a']], 'wear': .12, 'walkM': 2.6},
    'asturias': {'kit': ['as', 'eu'], 'houses': ['casona_as', 'galeria', 'caserioa', 'horreo', 'casona_as', 'estrechaeu', 'galeria'], 'walls': ['#ece6d8', '#e0d2b4', '#e6dfd0', '#d9c7a0', '#efe9dc'], 'trims': [['#5a3a26', '#8a6a4a'], ['#2f5a44', '#c9b890'], ['#6b3a26', '#b08a5a'], ['#3a5a6a', '#d9d2c0']], 'wear': .3, 'walkM': 2.4},
    # a city of 1900: San Sebastián in sandstone, Madrid in stone, ochre and rose, Paris in cream stone
    'donostia': {'kit': 'bc', 'houses': ['ensanche', 'cafegran', 'hotelito', 'ensanche', 'balcones'], 'walls': ['#d9c8a4', '#d3c09a', '#dccdae', '#cdb88f', '#e0d4ba'], 'trims': [['#3a2a22', '#e6e0d2'], ['#24433a', '#24433a'], ['#5a2a26', '#8a2f2a'], ['#2a3a4a', '#2f5f86']], 'wear': .1, 'walkM': 3.4},
    'madrid': {'kit': 'bc', 'houses': ['granvia', 'balcones', 'cafegran', 'granvia', 'hotelito', 'balcones', 'ensanche'], 'walls': ['#dccdb0', '#d9b98f', '#e2d6c0', '#cf9f80', '#d8c49c', '#e6dcc8', '#c98f74', '#d3c3a6'], 'trims': [['#3a2a22', '#8a2f2a'], ['#2a3f38', '#2f6a4a'], ['#4a3226', '#b5862e'], ['#22303f', '#24507a']], 'wear': .14, 'walkM': 4},
    'paris': {'kit': 'bc', 'houses': ['ensanche', 'cafegran', 'ensanche', 'hotelito', 'cafegran'], 'walls': ['#ddd3bd', '#d6cab1', '#e2d9c6', '#d0c2a6', '#e6dfd0'], 'trims': [['#24332e', '#8a2a2a'], ['#3a2420', '#2f4f3f'], ['#1f2d3f', '#24486f'], ['#4a2a24', '#b5862e']], 'wear': .06, 'walkM': 4},
    # Montmartre: lower houses, plaster among the cut stone
    'montmartre': {'kit': ['mm', 'bc'], 'houses': ['immeuble', 'etroite', 'bistrot', 'rapport', 'montmartroise', 'immeuble', 'etroite'], 'walls': ['#e4dccb', '#d9cdb5', '#e9e3d6', '#d6c6a8', '#ddd3bd', '#cfc0a4'], 'trims': [['#3f5a50', '#8a2a2a'], ['#5f6a6a', '#2f4f3f'], ['#6b2f26', '#b5862e'], ['#2f4a6a', '#24486f'], ['#7a8a80', '#6b2f3a']], 'wear': .07, 'walkM': 2.6},
    # [new routes, 21 Dec] the Amalfi coast: stacked pastel houses — pink, peach, lemon, white — with green shutters
    'costiera': {'kit': 'it', 'houses': ['alta', 'stretta', 'bottega', 'osteria', 'alta', 'loggia', 'stretta', 'giardino'], 'walls': ['#efc9b8', '#f1dca0', '#f3e6d0', '#e9b39a', '#f6f0e4', '#e8c27e', '#f0d2c4', '#dcb08e'], 'trims': [['#3f6a4a', '#b5862e'], ['#2f5a6a', '#c96a3a'], ['#4a6f52', '#8a3a2c'], ['#5f7f86', '#d9a632'], ['#3a5a40', '#24486f']], 'wear': .14, 'walkM': 2.0},
    # [new regions 2, 22 Dec] the Bay of Kotor: cut honey stone and cream lime, green shutters
    'boka': {'kit': 'it', 'houses': ['alta', 'stretta', 'bottega', 'osteria', 'loggia', 'stretta', 'giardino', 'alta'], 'walls': ['#d9cbae', '#cfc0a2', '#e2d6bc', '#d4c4a4', '#e6dcc6', '#dccaa8'], 'trims': [['#2f5a40', '#b5862e'], ['#3a5a4a', '#24486f'], ['#2f4f5f', '#8a3a2c'], ['#4a6a50', '#c96a3a']], 'under': {'color': '#b8a888', 'surface': 2}, 'wear': .3, 'walkM': 1.8},
    # [new routes, 21 Dec] Transylvania's Saxon villages: gable-end houses wall to wall, painted ochre, green, blue and rose, a farm gate between
    'saxon': {'kit': ['al', 'it'], 'houses': ['dauphine', 'grange', 'stretta', 'dauphine', 'rimessa', 'bottega', 'grange'], 'walls': ['#d9b45c', '#9fbf8a', '#9fb8cf', '#e2a894', '#e6dcc4', '#c9a06a', '#b8c98f'], 'trims': [['#5a3a26', '#7a3a2a'], ['#3f5a44', '#5a3a26'], ['#2f4a6a', '#8a5a2a'], ['#6b2f26', '#3f5a44']], 'wear': .3, 'walkM': 2.0},
    # Provence: ochre and rose walls, pale blue and grey-green shutters
    'provence': {'kit': 'it', 'houses': ['bottega', 'stretta', 'osteria', 'alta', 'rimessa', 'giardino', 'stretta', 'loggia'], 'walls': ['#d9b376', '#e0c08a', '#d8a67c', '#e6d3ac', '#cf9a6a', '#e9dcc0', '#d9c19a', '#c98f6a'], 'trims': [['#7f9fae', '#b5862e'], ['#8fa08a', '#8a3a2c'], ['#6f8fa8', '#c9a24a'], ['#a8a890', '#5f7a6a'], ['#8a5a4a', '#6f8fa8'], ['#5f7f86', '#c96a3a']], 'wear': .35, 'walkM': 2.7},
    # the north: brick terraces
    # [flanders treatment, 24 Dec 2026] Oudenaarde: stepped gables in brick and pale stone; a hill village: low white houses, a few of brick
    'vlaanderen': {'kit': 'vl', 'houses': ['trapgevel', 'stadshuis', 'trapgevelsteen', 'brouwershuis', 'krulgevel', 'trapgevel', 'gildehuis', 'stadshuis', 'krulgevel', 'trapgevelsteen'], 'walls': ['#efe7d4', '#e8dcc0', '#f1ebdd', '#e3d3ae', '#eee3cd', '#d9c9a8'], 'trims': [['#2f5a42', '#b5862e'], ['#7a2a24', '#8a2a2a'], ['#24486f', '#2f4f6a'], ['#3a3f3c', '#2f5a42'], ['#5a3a26', '#b5862e']], 'under': {'color': '#a5614a', 'surface': 1}, 'wear': .08, 'walkM': 2.4},
    'vlaamsdorp': {'kit': 'vl', 'houses': ['dorpshuis', 'dorpssteen', 'dorpswit', 'dorpshuis', 'dorpscafe', 'dorpswit', 'dorpssteen'], 'walls': ['#f6f3ea', '#f3eee0', '#f7f4ee'], 'trims': [['#2f5a42', '#b5862e'], ['#7a2a24', '#8a2a2a'], ['#24486f', '#2f4f6a'], ['#3a3f3c', '#2f5a42']], 'under': {'color': '#a5614a', 'surface': 1}, 'wear': .08, 'walkM': 1.5},
    'nord': {'kit': 'nb', 'houses': ['brique', 'bourgeois', 'brique', 'estaminet', 'brique', 'bourgeois', 'filature'], 'walls': ['#e6ded0', '#d8cdb8', '#e9e4da'], 'trims': [['#24443a', '#8a2a2a'], ['#2a3f5a', '#2f4f3f'], ['#6b2f26', '#b5862e'], ['#e0dccf', '#24486f'], ['#3a2a22', '#6b2f3a']], 'wear': .2, 'walkM': 2.2},
    # the valleys under the Écrins, and the ski village at the top
    'dauphine': {'kit': ['al', 'it'], 'houses': ['dauphine', 'stretta', 'grange', 'dauphine', 'bottega', 'rimessa', 'chalet'], 'walls': ['#ddd2bc', '#d9bf95', '#e6dfd0', '#cfae88', '#d8cdb8', '#c9a27c', '#e2d6c0'], 'trims': [['#5a3a26', '#8a2a2a'], ['#6f7f86', '#2f4f3f'], ['#7a4a30', '#b5862e'], ['#4a6052', '#24486f'], ['#8a6a4a', '#8a3a2c']], 'wear': .3, 'walkM': 2.4},
    'station': {'kit': 'al', 'houses': ['chalet', 'hotelalp', 'dauphine', 'hotelalp', 'chalet'], 'walls': ['#e6dfd0', '#ddd2bc', '#d8cdb8', '#e9e4da'], 'trims': [['#8a2a24', '#8a2a24'], ['#2f5a44', '#2f5a44'], ['#5a3a26', '#b5862e'], ['#2f4f7a', '#2f4f7a']], 'wear': .1, 'walkM': 2.8},
    # [morocco finish] Marrakech and the valleys of the south: rose and ochre earth, studded doors, souk stalls; a stretch may name its walls: ['rempart', 'bastion']
    'medina': {'kit': 'mc', 'houses': ['riad', 'souk', 'dar', 'riad', 'jnane', 'dar', 'souk', 'arcades'], 'walls': ['#c99476', '#bf8768', '#d3a587', '#c68d6c', '#d8b294', '#b98464', '#cda083'], 'trims': [['#2f5a52', '#8a5a36'], ['#5a3826', '#2f5f7a'], ['#26466a', '#8a5a36'], ['#6b4a2c', '#2f5a44'], ['#3f6a5a', '#b5862e']], 'under': {'color': '#b08060', 'surface': 8}, 'wear': .6, 'walkM': 2.4},
    'atlas': {'kit': 'mc', 'houses': ['dar', 'tighremt', 'souk', 'riad', 'dar', 'jnane'], 'walls': ['#c29a78', '#b58a68', '#ceac8a', '#bb8f6c', '#d6bb9c', '#a98062'], 'trims': [['#5a3826', '#3f6a8a'], ['#2f5a52', '#6b4a2c'], ['#6b4a2c', '#2f5f7a'], ['#3f6a8a', '#e0d4c0']], 'under': {'color': '#a87c58', 'surface': 8}, 'wear': .75, 'walkM': 2.2},
    # [kyoto finish] Kyoto: clay walls, indigo and rust curtains
    'kyoto': {'kit': 'ky', 'houses': ['machiya', 'ochaya', 'machiya', 'omise', 'machiya', 'kura', 'hei', 'omise', 'kissa'], 'walls': ['#c9b48e', '#b99c74', '#d8ccb4', '#b08a66', '#cfc0a0', '#a98e70', '#ddd4c2'], 'trims': [['#22355a', '#c9402e'], ['#6b2f26', '#c9402e'], ['#2f4f42', '#d9632e'], ['#e0d8c6', '#c9402e'], ['#5a3a5e', '#c9402e'], ['#8a5a2e', '#d9632e']], 'under': {'color': '#9a7a58', 'surface': 8}, 'wear': .12, 'walkM': 1.9},
    # [south africa finish] the Cape: white gables and thatch, iron lace; Simon's Town's seafront; the dry Karoo
    'kaap': {'kit': 'za', 'houses': ['opstal', 'winkel', 'gewel', 'broekie', 'tuinmuur', 'gewel', 'winkel'], 'walls': ['#eeeade', '#e9e3d4', '#f0ece2', '#e6dcc6', '#ece0cc'], 'trims': [['#24503c', '#e9e4d6'], ['#2a3f55', '#e0dccf'], ['#5a2e24', '#7a3a2e'], ['#3a2e26', '#4a6a5a'], ['#24503c', '#5f6f74']], 'wear': .1, 'walkM': 4.6},
    'simonstad': {'kit': 'za', 'houses': ['admiral', 'winkel', 'admiral', 'broekie', 'gewel', 'winkel'], 'walls': ['#ece6d8', '#d9c49a', '#c9d2cc', '#e6cfae', '#dcd8cc', '#cfa98a', '#b9c8cc'], 'trims': [['#24503c', '#f0ece0'], ['#26466a', '#f0ece0'], ['#6b2a26', '#e0dccf'], ['#2f3f46', '#7a9aa0'], ['#5a3a26', '#24503c']], 'wear': .2, 'walkM': 3.4},
    # [run 2] Athens: the polykatoikia rows of the avenues, white and cream with striped awnings; Marathon and Nea Makri, lower and older
    'athens': {'kit': 'gr', 'houses': ['polykatoikia5', 'polykatoikia6', 'stenokatoikia', 'kafeneio', 'polykatoikia5', 'megaro', 'stenokatoikia', 'neoklassiko', 'polykatoikia6', 'archontiko'], 'walls': ['#efece4', '#ebe4d4', '#f1eee8', '#e6dccb', '#e9e6de', '#e4d6bc', '#ece6dc', '#ddd7cc'],
               'trims': [['#3f5a46', '#2f6f9a'], ['#5a4030', '#e9e2d0'], ['#2f4f5a', '#3f7a4a'], ['#6b5a44', '#c9672f'], ['#3a4a52', '#2f5f8a'], ['#4a5a3a', '#e0d9c8']], 'wear': .04, 'walkM': 3.4},
    'attiki': {'kit': 'gr', 'houses': ['spiti', 'kafeneio', 'stenokatoikia', 'spiti', 'neoklassiko', 'polykatoikia5', 'spiti', 'kafeneio'], 'walls': ['#efe9dc', '#e9dcc0', '#f0ece2', '#e6cfae', '#ece4d2', '#dcc6a4'],
               'trims': [['#3f6a4a', '#2f6f9a'], ['#5a3a26', '#e9e2d0'], ['#2f5f7a', '#3f7a4a'], ['#6b4a33', '#c9672f']], 'wear': .1, 'walkM': 2.8},
    # [run 2] Sydney's Victorian city: sandstone, cast-iron balconies, deep green and oxblood paint
    'sydney': {'kit': 'sy', 'houses': ['sandstone', 'victorian', 'woolstore', 'cornerpub', 'sandstone', 'block70', 'victorian'], 'walls': ['#d9b98a', '#cfa877', '#e0c49a', '#c99f6e', '#dcc8a2', '#e6d4b0', '#d4b48a'],
               'trims': [['#24402e', '#6b2a24'], ['#4a2420', '#24402e'], ['#2a3a36', '#c9a24a'], ['#3a2a22', '#e6dcc8']], 'wear': .03, 'walkM': 3.6},
    'karoo': {'kit': 'za', 'houses': ['karoo_', 'broekie', 'gewel', 'karoo_', 'winkel', 'tuinmuur', 'opstal'], 'walls': ['#ece4d2', '#e0cfae', '#f0eadc', '#d9bf9a', '#e6d8c0'], 'trims': [['#24503c', '#7a3a2e'], ['#3a5a7a', '#e0dccf'], ['#5a3a26', '#8a8f90'], ['#6b2f26', '#24503c']], 'wear': .3, 'walkM': 5},
    # [toolbox regions, 21 Dec 2026] the regions the toolbox lacked: composed from the kits there are (paints and which houses), and the weatherboard
    # towns of the new world and the north (tools/blender/town/town_timber.py, kit "wb")
    'cyclades': {'kit': ['gr', 'mc'], 'houses': ['spiti', 'dar', 'kafeneio', 'dar', 'spiti', 'jnane'], 'walls': ['#ffffff', '#fbfaf4', '#f6f2e6', '#ffffff', '#f2ece0'],
                 'trims': [['#2f6aa8', '#2f6aa8'], ['#1f5a9a', '#e0dccf'], ['#3a8a6a', '#2f6aa8'], ['#a83a2a', '#2f6aa8']], 'under': {'color': '#d8d0c0', 'surface': 2}, 'wear': .05, 'walkM': 2.2},
    'horio': {'kit': ['gr', 'it'], 'houses': ['spiti', 'archontiko', 'kafeneio', 'stretta', 'spiti', 'rimessa', 'neoklassiko'], 'walls': ['#c8bca8', '#b8ac98', '#f2ece0', '#e8dcc8', '#d8c8b0'],
              'trims': [['#6b4a30', '#7a3a2a'], ['#3a5a6a', '#6b4a30'], ['#7a2a20', '#5a3a26']], 'under': {'color': '#a8a090', 'surface': 2}, 'wear': .4, 'walkM': 2.4},
    'mallorca': {'kit': ['it', 'eu'], 'houses': ['stretta', 'bottega', 'alta', 'solariega', 'rimessa', 'osteria'], 'walls': ['#c8b08a', '#d8c09a', '#b8a080', '#e0d0b0', '#cfb48e'],
                 'trims': [['#3f6a3a', '#5a3a26'], ['#4a6a4a', '#6b4a30'], ['#5a7a5a', '#5a3a26']], 'under': {'color': '#a89880', 'surface': 2}, 'wear': .5, 'walkM': 2.4},
    'pyrenees': {'kit': ['al', 'it'], 'houses': ['grange', 'dauphine', 'stretta', 'bottega', 'dauphine', 'rimessa'], 'walls': ['#a8a296', '#9a9488', '#e8e2d4', '#b8b0a2', '#d8d0c0'],
                 'trims': [['#4a3a2a', '#5a6a5a'], ['#5a6a5a', '#4a3a2a'], ['#7a3a2a', '#6b4a30']], 'under': {'color': '#8f8a80', 'surface': 2}, 'wear': .35, 'walkM': 2.4},
    'tirol': {'kit': 'al', 'houses': ['chalet', 'hotelalp', 'chalet', 'dauphine', 'grange', 'hotelalp'], 'walls': ['#f4f0e6', '#f2ece0', '#ece4d4', '#f6f2e8'],
              'trims': [['#6b4a30', '#7a2a20'], ['#3f5a3a', '#6b4a30'], ['#7a2a20', '#3f5a3a']], 'wear': .12, 'walkM': 2.8},
    'manx': {'kit': 'im', 'houses': ['terrace', 'bwaane', 'siop', 'terrace', 'thie_oast', 'terrace', 'chapel', 'siop', 'bwaane'], 'walls': ['#f6f3ea', '#f2ede2', '#ece4d4', '#e8dcc0', '#dfe6e2', '#f0e0d0', '#e2e6ec'],      # (tools/blender/town/town_manx.py)
             'trims': [['#2a2a28', '#3f5a3a'], ['#3f5a3a', '#2a2a28'], ['#7a2a20', '#2a2a28']], 'under': {'color': '#8f8a80', 'surface': 2}, 'wear': .25, 'walkM': 2.2},
    'taiwan': {'kit': ['gr', 'ba'], 'houses': ['stenokatoikia', 'polykatoikia5', 'ladrillo', 'escalera', 'stenokatoikia', 'azulejo'], 'walls': ['#e8e4dc', '#d8d4cc', '#c8c4bc', '#e0d8c8', '#b8c8d0'],
               'trims': [['#3a3a38', '#5a7a9a'], ['#6a6a66', '#9a9f9e'], ['#2a4a6a', '#5a7a9a']], 'under': {'color': '#9a9690', 'surface': 2}, 'wear': .3, 'walkM': 2.4},
    'fjord': {'kit': 'wb', 'houses': ['fjordhus', 'fjordhus', 'cottage', 'fjordhus', 'kirke', 'gablehouse'], 'walls': ['#9a3428', '#f2efe6', '#e8d490', '#a83a2a', '#ece8dd', '#d8c088'],
              'trims': [['#f2efe6', '#3a3c3e'], ['#f2efe6', '#5a2a22'], ['#2a2a28', '#3a3c3e']], 'wear': .08, 'walkM': 2.2},
    'kiwi': {'kit': 'wb', 'houses': ['cottage', 'gablehouse', 'falsefront', 'hotel', 'cottage', 'kirke', 'falsefront'], 'walls': ['#f2efe6', '#e8e4d8', '#d8dcd4', '#c8d4d8', '#e8dcc4', '#b8c0b0'],
             'trims': [['#2a2a28', '#8a3a2e'], ['#3f5a4a', '#f2efe6'], ['#7a2a20', '#9a9f9e']], 'wear': .1, 'walkM': 2.6},
    'bush': {'kit': 'wb', 'houses': ['cottage', 'hotel', 'falsefront', 'cottage', 'gablehouse', 'falsefront'], 'walls': ['#f2ead8', '#e8dcc0', '#d8d0bc', '#f0e8d8', '#c8d4c8', '#e0d0b8'],
             'trims': [['#2e4a3a', '#a8aca8'], ['#7a2a20', '#3f5a4a'], ['#2a2a28', '#8a3a2e']], 'under': {'color': '#a86a50', 'surface': 2}, 'wear': .3, 'walkM': 3.0},
    'mainstreet': {'kit': ['wb', 'nb'], 'houses': ['falsefront', 'gablehouse', 'brique', 'cottage', 'falsefront', 'kirke', 'estaminet'], 'walls': ['#f2efe6', '#e8e0c8', '#c8d0c8', '#d8c0a8', '#b8c4cc'],
                   'trims': [['#2a2a28', '#4a4e52'], ['#3f5a3a', '#f2efe6'], ['#7a2a20', '#4a4e52']], 'wear': .12, 'walkM': 3.0},
    'western': {'kit': ['wb', 'nb'], 'houses': ['falsefront', 'brique', 'falsefront', 'cottage', 'falsefront', 'falsefront', 'gablehouse'], 'walls': ['#e8dcc0', '#d8b898', '#c8a080', '#e0d0b0', '#b8a890'],      # [grid replacements, 24 Dec 2026] a small town of the red-rock country: false fronts, no steeples
                'trims': [['#4a3024', '#6a4a34'], ['#7a2a20', '#4a3a30'], ['#2f4a4a', '#5a4030']], 'wear': .2, 'walkM': 3.0},
    'paniolo': {'kit': 'wb', 'houses': ['falsefront', 'cottage', 'falsefront', 'gablehouse', 'cottage'], 'walls': ['#f2efe6', '#c8d8c0', '#e8d8a8', '#b8d0d8', '#e8c8b8', '#d8d8d0'],
                'trims': [['#f2efe6', '#8a3a2e'], ['#2e4a3a', '#3f5a4a'], ['#f2efe6', '#9a9f9e']], 'wear': .2, 'walkM': 2.6},
    'austral': {'kit': 'wb', 'houses': ['cottage', 'gablehouse', 'falsefront', 'fjordhus', 'kirke', 'cottage'], 'walls': ['#e8c04a', '#c84a3a', '#5a8ab0', '#f2efe6', '#8ab06a', '#e0a070'],
                'trims': [['#f2efe6', '#9a9f9e'], ['#2a2a28', '#8a3a2e'], ['#f2efe6', '#3a3c3e']], 'wear': .25, 'walkM': 2.4},
}


def old_town(S, stretches, *, seed, sun, baked, colours, hemiI=1.95, sunI=3.5, exposure=1.12, saturation=.9, air=.3, strings=True, region=None, walls=None, busy=(), slabs=False, walkM=None, kit=None, tone=.92, lines=False, grade=None, bounce=.36, light=True, **town):
    """[finish pilot, 19 Dec 2026] The old street and its low light, as on Siena: stretches [(fromM, toM)] closed on both sides by the town houses; the scene's own things, pavements and trees there give way. A stretch may name its houses: (fromM, toM, [names]).
    kit: which of models/town/town-<kit>.json (a list: several); town: anything else of scene "oldTown" (trims, under, wear …).
    light=False [toolbox regions, 21 Dec 2026]: the houses and the street only — the route keeps its own time of day, light and grade."""
    g = REGIONS[region or 'it']; kit = kit or g['kit']; walls = walls or g.get('walls'); walkM = walkM or g.get('walkM', 2.9); town = {**{k: g[k] for k in ('trims', 'under', 'wear') if k in g}, **town}; names = g.get('houses'); stretches = [(*q[:2], (q[2] if len(q) > 2 else None) or names, *q[3:]) if names or len(q) > 2 else q for q in stretches]
    own = {(q[0], q[1]): {**({'houses': q[2]} if q[2] else {}), **(q[3] if len(q) > 3 else {})} for q in stretches if len(q) > 2}; stretches = [(q[0], q[1]) for q in stretches]
    inside = lambda m: any(a - 4 <= m <= b + 4 for a, b in stretches); elev, az = sun
    if light:
        S['timeOfDay'] = baked; S['lighting'] = {**{k: v for k, v in S['lighting'].items() if k == 'windowM'}, 'baked': baked, 'sun': {'elev': elev, 'az': az}, 'shade': [1, .62], 'fine': {'spanM': 170, 'aheadM': 45, 'zones': [[max(0, a - 40), b + 40] for a, b in stretches]},
                                                 'tune': {'elev': elev, 'az': az, **colours, 'hemiI': hemiI, 'sunI': sunI, 'exposure': exposure}}
        S['grade'] = {'contact': 0, 'bloom': .12, 'temperature': .02, 'saturation': saturation, 'highlights': [.53, .51, .48]}; S['sky'] = {'shafts': 1, 'flare': 2}
        S['effects']['grade'] = grade or {'saturation': .92, 'contrast': .07, 'warm': .2, 'lift': .02, 'sun': 1.14, 'sky': .95}
        S['effects']['sky'] = {'clouds': .22, 'glow': .42, 'burst': 1}; S['atmosphere']['air'] = air
    S['oldTown'] = {'kit': [f'models/town/town-{k}.json' for k in ([kit] if isinstance(kit, str) else kit)] + ['models/town/town-things.json'], **town, 'seed': seed, 'stretches': [{'fromM': a, 'toM': b, 'roadM': 3.5, 'walkM': walkM, **({} if slabs else {'slabs': False}), **own.get((a, b), {})} for a, b in stretches], 'busy': [list(q) for q in busy], 'bounce': {'color': '#d0ab86', 'k': bounce}, **({'walls': walls} if walls else {})}
    if strings: S['oldTown']['strings'] = [[a + 30, b - 20, 28] for a, b in stretches if b - a > 90]
    S.setdefault('andenes', {}).setdefault('zones', []); S.setdefault('mountainRoad', {}); S.setdefault('place', [])      # [toolbox regions] (a route with no terraces, mountain road or placed models yet)
    S['place'] = [p for p in S['place'] if not ('atM' in p and inside(p['atM']) and abs(p.get('lateralM', 0)) < 18 and not p.get('overRoad'))]
    S['mountainRoad']['guardwalls'] = [{**g, 'fromM': a, 'toM': b} for g in S['mountainRoad'].get('guardwalls', []) for a, b in cut(g['fromM'], g['toM'], stretches)]
    old = S.get('paving') or []; S['paving'] = sorted([{**q, 'fromM': a, 'toM': b} for q in old for a, b in cut(q['fromM'], q['toM'], stretches)] + [{'fromM': a, 'toM': b, 'reachM': max([13] + [q['reachM'] for q in old if q['fromM'] < b and q['toM'] > a]), 'color': '#a09584', 'pattern': 'slab'} for a, b in stretches], key=lambda q: q['fromM'])   # (paved ground under the houses: no verge flowers come up through the pavement)
    if S['andenes'].get('forecourts'): S['andenes']['forecourts'] = [[a, b] for q in S['andenes']['forecourts'] for a, b in cut(*q, stretches, 6)]
    S['andenes']['zones'] = [[a, b] for q in S['andenes']['zones'] for a, b in cut(*q, stretches, 6)]
    Z = []
    for z in S['road']['zones']:      # (in the old street: the whole width, darker, no repairs)
        for a, b in cut(z['fromM'], z['toM'], stretches): Z.append({**z, 'fromM': a, 'toM': b})
        for a, b in stretches:
            lo, hi = max(a, z['fromM']), min(b, z['toM'])
            if hi > lo and z.get('surface') == 'cobble': Z.append({**z, 'fromM': lo, 'toM': hi}); continue      # (a stone street stays one)
            if hi > lo: Z.append({**{k: v for k, v in z.items() if k not in (('pavedM', 'patches') if lines else ('pavedM', 'centre', 'patches'))}, 'fromM': lo, 'toM': hi, 'surface': 'fresh', 'tone': tone, 'warm': .1})
    S['road']['zones'] = sorted(Z, key=lambda z: z['fromM'])


# [toolbox regions, 21 Dec 2026] old streets added to routes that had none, in the route's own light (owner: "follow your suggestions"): the stretches where the
# map's buildings line the road (counted from the footprint plan). The rows' scene writer calls towns() last (tools/italy_scenes.py main).
TOWNS = {
    'meteora': ('horio', [(20, 950), (1500, 2450), (12850, 13480)]),      # Kalambaka, Kastraki, Kalambaka again at the lap's end
    'olympus': ('horio', [(100, 500)]),                                     # Litochoro
    'glockner': ('tirol', [(20, 700)]),                                     # Fusch
    'furka': ('tirol', [(20, 300)]),                                        # Oberwald
    'snaefell': ('manx', [(20, 1100), (20100, 21100)]),                     # Ramsey, Onchan
}


def towns(rid, S):
    if rid in TOWNS and not S.get('oldTown'):
        region, st = TOWNS[rid]; old_town(S, st, region=region, seed=sum(map(ord, rid)) % 97, sun=(0, 0), baked='', colours={}, light=False)
    return S


def cut(a, b, holes, pad=0):
    out = [(a, b)]
    for c, d in holes: out = [q for x, y in out for q in ((x, min(y, c - pad)), (max(x, d + pad), y)) if q[1] - q[0] > 1]
    return out
