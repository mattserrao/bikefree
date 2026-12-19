// Regional packs: what each procedural pack provides, as plain data (no three.js), so the build, the scene
// linter, the asset gallery and the docs can all read it in Node. The geometry itself is in the pack's own
// module (registered in ./index.js). test/toolbox.test.mjs checks that every list here matches what the
// pack really builds.
//
// A scene turns packs on with  "packs": ["northeast"]  (the old "kitExtensions": ["adirondack"] still works).
// A pack is a region's look: its tree species in three levels of detail (name, name-lod, name-far), its
// ground cover and its built world. Models are low-poly, vertex-coloured, metres, Y up, +Z along the road.

const lods = (names) => names.flatMap((n) => [n, `${n}-lod`, `${n}-far`]);

export const PACK_META = {
  northeast: {
    aliases: ['adirondack'],
    name: 'Northeast forest and lake country',
    region: 'Adirondacks / northern New England',
    firstUsedBy: 'route28',
    description: 'Northern hardwood–conifer forest (white pine, red spruce, hemlock, sugar maple, paper birch) with fall colour, forest-edge plants, boulders, and the lakeside built world: houses, camps, store, church, motel, boathouses, docks, canoes, motorboats, utility poles, mailboxes, guardrail.',
    // tree species → number of variants (each variant has three levels of detail)
    variants: { maple: 2, spruce: 2, hemlock: 1, birch: 2, whitepine: 2 },
    groundcover: ['goldenrod', 'blueberry'],
    models: {
      trees: lods(['whitepine0', 'whitepine1', 'spruce0', 'spruce1', 'hemlock0', 'maple0', 'maple1', 'birch0', 'birch1']),
      plants: ['sapling0', 'sapling1', 'goldenrod', 'blueberry'],
      rocks: ['boulder0', 'boulder1'],
      buildings: ['house0', 'house1', 'house2', 'house3', 'house4', 'house5', 'camp0', 'camp1', 'camp2', 'store0', 'church0', 'motel0', 'boathouse0'],
      water: ['dock0', 'canoe0', 'canoe1', 'canoe2', 'motorboat0'],
      roadside: ['pole0', 'mailbox0', 'guardrail0'],
    },
    options: { fall: 'season "fall": maples and birches turn' },
  },
  'northern-rockies': {
    aliases: ['glacier'],
    name: 'Northern Rockies mountain forest',
    region: 'Glacier National Park / northern Rockies',
    firstUsedBy: 'goingtothesun',
    description: 'Mountain forest by elevation zone (western red cedar and hemlock in the valleys, Engelmann spruce, subalpine fir and larch higher, lodgepole and aspen on the dry side, krummholz at treeline, burned snags), forest floor (logs, stumps, moss, branches, stones), shrubs, bunch grasses and subalpine wildflowers in single clumps and drifts, alder chutes and talus. Near trees carry the bark/foliage/moss surface shader.',
    variants: { cedar: 3, whemlock: 2, espruce: 3, subfir: 3, lodgepole: 3, larch: 1, aspen: 2, snag: 2 },
    // flower drifts by vegetation zone (vegetation.rich): the planner picks one flower per patch
    flowerZones: {
      valley: ['arnica', 'aster', 'arnica', 'fireweed', 'paintbrush'],
      subalpine: ['beargrass', 'lupine', 'paintbrush', 'arnica', 'alpineflowers', 'beargrass'],
      alpine: ['glacierlily', 'paintbrush', 'alpineflowers', 'glacierlily'],
      east: ['aster', 'lupine', 'paintbrush', 'arnica'],
      creek: ['monkeyflower', 'monkeyflower', 'arnica'],
    },
    drifts: ['lupine', 'arnica', 'aster', 'monkeyflower', 'paintbrush', 'glacierlily', 'beargrass', 'fireweed'],
    groundcover: ['lupineD', 'arnicaD', 'asterD', 'monkeyflowerD', 'paintbrushD', 'glacierlilyD', 'beargrassD', 'fireweedD', 'bunchgrass', 'sedge', 'meadowgrass', 'drygrass', 'tuft0', 'tuft1', 'lupine', 'arnica', 'aster', 'monkeyflower', 'fireweed', 'beargrass', 'paintbrush', 'glacierlily', 'huckleberry'],
    models: {
      trees: lods(['cedar0', 'cedar1', 'cedar2', 'whemlock0', 'whemlock1', 'espruce0', 'espruce1', 'espruce2', 'subfir0', 'subfir1', 'subfir2', 'lodgepole0', 'lodgepole1', 'lodgepole2', 'larch0', 'aspen0', 'aspen1', 'snag0', 'snag1']),
      floor: ['log0', 'log1', 'stump0', 'stump1', 'mossmat0', 'mossmat1', 'branch0', 'branch1', 'stone0', 'stone1'],
      grasses: ['bunchgrass', 'sedge', 'meadowgrass', 'drygrass', 'tuft0', 'tuft1'],
      shrubs: ['thimbleberry', 'willow', 'juniper', 'serviceberry', 'huckleberry', 'alder0', 'alder1', 'krummholz0', 'krummholz1'],
      flowers: ['lupine', 'arnica', 'aster', 'monkeyflower', 'fireweed', 'beargrass', 'paintbrush', 'glacierlily',
        'lupineD', 'arnicaD', 'asterD', 'monkeyflowerD', 'paintbrushD', 'glacierlilyD', 'beargrassD', 'fireweedD'],
      rocks: ['talus0', 'talus1'],
    },
    options: { fall: 'season "fall": larch and aspen turn', decorate: 'near trees get the bark/foliage surface shader' },
  },
  alps: {
    aliases: ['western-alps', 'french-alps'],
    name: 'Western Alps forest, meadow and farm edge',
    region: 'French Alps (Hautes-Alpes, Isère, Savoie)',
    firstUsedBy: 'alpedhuez',
    description: 'Alpine forest by elevation and aspect (walnut, ash, field maple and downy oak in the valleys; beech and silver fir on the shady side; Scots and Austrian black pine on the dry sunny slopes; Norway spruce and European larch higher; Swiss stone pine and dwarf mountain pine at the treeline), hazel, green alder, juniper, alpine rose, broom and lavender; hay meadows and alpine flowers (gentian, arnica, campanula, ox-eye daisy, martagon lily, umbellifers, willowherb) in clumps and drifts; pale limestone and dark gneiss boulders and scree; the farm edge: round hay bales (straw and wrapped), post-and-rail fence, dry-stone wall, wayside cross, fountain trough.',
    variants: { aspruce: 3, afir: 2, alarch: 2, scots: 2, blackpine: 2, arolle: 2, beech: 2, ash: 2, walnut: 1, fieldmaple: 1, oak: 1 },
    flowerZones: {
      valley: ['marguerite', 'umbels', 'campanula', 'marguerite', 'aarnica'],
      subalpine: ['aarnica', 'campanula', 'martagon', 'marguerite', 'umbels', 'gentian'],
      alpine: ['gentian', 'aarnica', 'alpenrose', 'gentian', 'campanula'],
      east: ['lavender', 'broom', 'marguerite', 'campanula'],
      creek: ['willowherb', 'umbels', 'willowherb'],
    },
    drifts: ['gentian', 'aarnica', 'campanula', 'marguerite', 'willowherb', 'umbels', 'martagon', 'lavender'],
    groundcover: ['gentianD', 'aarnicaD', 'campanulaD', 'margueriteD', 'willowherbD', 'umbelsD', 'martagonD', 'lavenderD',
      'haygrass', 'shortgrass', 'adrygrass', 'gentian', 'aarnica', 'campanula', 'marguerite', 'willowherb', 'martagon', 'umbels', 'lavender', 'alpenrose'],
    models: {
      trees: lods(['aspruce0', 'aspruce1', 'aspruce2', 'afir0', 'afir1', 'alarch0', 'alarch1', 'scots0', 'scots1', 'blackpine0', 'blackpine1',
        'arolle0', 'arolle1', 'beech0', 'beech1', 'ash0', 'ash1', 'walnut0', 'fieldmaple0', 'oak0']),
      shrubs: ['hazel', 'alpenrose', 'broom', 'lavender', 'pinmugo0', 'pinmugo1', 'greenalder0', 'greenalder1', 'ajuniper', 'awillow'],
      grasses: ['haygrass', 'shortgrass', 'adrygrass'],
      flowers: ['gentian', 'aarnica', 'campanula', 'marguerite', 'willowherb', 'martagon', 'umbels',
        'gentianD', 'aarnicaD', 'campanulaD', 'margueriteD', 'willowherbD', 'umbelsD', 'martagonD', 'lavenderD'],
      rocks: ['limestone0', 'limestone1', 'gneiss0', 'gneiss1', 'ascree0', 'ascree1'],
      floor: ['alog0', 'alog1', 'astump', 'amoss', 'abranch', 'astone'],
      farm: ['haybale0', 'haybale1', 'fence0', 'stonewall0', 'cross0', 'trough0'],
    },
    options: { fall: 'season "fall": larch, beech, ash, maple, walnut and oak turn', decorate: 'near trees get the bark/foliage surface shader' },
  },
  // [km18, 12 Dec] the Valle del Cauca (KM 18, Cali's west hills)
  andes: {
    aliases: ['valle', 'valle-del-cauca', 'colombia'],
    name: 'Andean slopes of the Valle del Cauca',
    region: 'Western Cordillera above Cali, Colombia',
    firstUsedBy: 'km18',
    description: 'The dry west hills (guinea-grass pasture, guamo and samán, guadua in the gullies), the cloud forest from ~1,700 m (roble andino, encenillo, yarumo, tree ferns, eucalyptus plantations) and the town and finca edge (royal palms, plantain, guayacán and gualanday in flower); heliconia, bracken, elephant ear, fique and coffee in the understory; andesite boulders; a Virgin\'s grotto, living-post fences and black water tanks by the road. The trees are stand-ins for the grown species of upstate-trees.js ({ andes: true }), swapped in by a scene\'s suite.trees.',
    variants: { saman: 1, guamo: 2, mango: 1, guayabo: 1, roble: 2, encenillo: 2, eucalipto: 1, guayacan: 1, gualanday: 1, palma: 2, sarro: 2, guadua: 2, platano: 2, yarumo: 2, pino: 2 },   // ([km18 realism] no pines; [km18 feel] pine back for Los Pinos only: vegetation.zones.stands)
    flowerZones: {
      valley: ['botoncillo', 'lirio', 'margarita', 'botoncillo'],
      subalpine: ['besito', 'lirio', 'margarita', 'besito'],
      alpine: ['besito', 'margarita'],
      east: ['botoncillo', 'margarita', 'lirio'],
      creek: ['besito', 'besito', 'lirio'],
    },
    groundcover: ['guinea', 'guineaseca', 'pastocorto', 'helecho', 'lirio', 'besito', 'margarita', 'botoncillo', 'bromelia', 'musgo'],
    models: {
      trees: lods(['saman0', 'guamo0', 'guamo1', 'mango0', 'guayabo0', 'roble0', 'roble1', 'encenillo0', 'encenillo1', 'eucalipto0', 'guayacan0', 'gualanday0',
        'palma0', 'palma1', 'sarro0', 'sarro1', 'guadua0', 'guadua1', 'platano0', 'platano1', 'yarumo0', 'yarumo1', 'pino0', 'pino1']),
      shrubs: ['heliconia', 'bore', 'fique', 'cafeto'],
      grasses: ['guinea', 'guineaseca', 'pastocorto', 'helecho'],
      flowers: ['lirio', 'besito', 'margarita', 'botoncillo'],
      rocks: ['andesita0', 'andesita1'],
      floor: ['tronco0', 'tronco1', 'tocon', 'rama', 'bromelia', 'musgo'],   // ([km18 realism] bromeliads and moss)
      roadside: ['gruta0', 'cerca0', 'tanque0', 'pole0', 'guardrail0'],
    },
    options: { decorate: 'near trees get the bark/foliage surface shader' },
  },
  // [colombia 2, 17 Dec] the canyon, the wax palms, the páramo, the Caribbean
  cordillera: {
    aliases: ['chicamocha', 'quindio', 'paramo', 'caribe'],
    name: 'Colombia: canyon, wax palms, páramo and Caribbean shore',
    region: 'Santander, Quindío, Tolima and Cartagena, Colombia',
    firstUsedBy: 'chicamocha',
    description: 'Quindío wax palms, frailejones of the páramo, candelabra cactus, dry-forest acacia, coconut palms, tropical almonds; prickly pear, melon cactus, thorn scrub, St John’s wort, hydrangea, bougainvillea; tussock grass, dry canyon grass; red sandstone, limestone, lava boulders.',
    variants: { palmacera: 3, frailejon: 3, cardon: 2, trupillo: 2, cocotero: 2, almendro: 2 },
    flowerZones: {
      valley: ['geranio', 'botonoro'], subalpine: ['botonoro', 'lupino'], alpine: ['botonoro', 'lupino'], east: ['botonoro'], creek: ['geranio', 'botonoro'],
    },
    groundcover: ['pajonal', 'secano', 'paja', 'cespedon', 'palito', 'cojin', 'geranio', 'botonoro', 'lupino'],
    models: {
      trees: lods(['palmacera0', 'palmacera1', 'palmacera2', 'frailejon0', 'frailejon1', 'frailejon2', 'cardon0', 'cardon1', 'trupillo0', 'trupillo1', 'cocotero0', 'cocotero1', 'almendro0', 'almendro1']),
      shrubs: ['tuna0', 'tuna1', 'melon', 'zarza', 'palito', 'chite', 'cojin', 'mortino', 'hortensia', 'bugambil0', 'bugambil1'],
      grasses: ['pajonal', 'secano', 'paja', 'cespedon'],
      flowers: ['geranio', 'botonoro', 'lupino'],
      rocks: ['arenisca0', 'arenisca1', 'caliza0', 'lava0', 'lava1'],
    },
    options: { decorate: 'near trees get the bark/foliage surface shader' },
  },
  // [italy, 15 Dec] the Italy slice
  italia: {
    aliases: ['mediterraneo', 'toscana', 'liguria'],
    name: 'Mediterranean Italy: coast, Crete and lake hills',
    region: 'Liguria, Tuscany and the Lario, Italy',
    firstUsedBy: 'cipressapoggio',
    description: 'Olives, Italian cypresses, umbrella pines, holm and downy oak, sweet chestnut, date palms and mimosa; macchia, rosemary, oleander, broom and agave; dry and spring grasses, poppies, daisies, mallow, dandelion; tufa boulders, logs and stumps.',
    variants: { olivo: 2, leccio: 2, roverella: 2, castagno: 2, mimosa: 1, cipresso: 3, pinodom: 2, palmizio: 1 },
    flowerZones: {
      valley: ['margherita', 'tarassaco', 'papavero', 'malva'], subalpine: ['margherita', 'tarassaco', 'malva'], alpine: ['margherita', 'tarassaco'],
      east: ['papavero', 'malva', 'margherita'], creek: ['malva', 'margherita'],
    },
    groundcover: ['erbasecca', 'erbaverde', 'pratino', 'papavero', 'margherita', 'malva', 'tarassaco'],
    models: {
      trees: lods(['olivo0', 'olivo1', 'leccio0', 'leccio1', 'roverella0', 'roverella1', 'castagno0', 'castagno1', 'mimosa0', 'cipresso0', 'cipresso1', 'cipresso2', 'pinodom0', 'pinodom1', 'palmizio0']),
      shrubs: ['macchia', 'rosmarino', 'oleandro', 'ginestra', 'agave'],
      grasses: ['erbasecca', 'erbaverde', 'pratino'],
      flowers: ['papavero', 'margherita', 'malva', 'tarassaco'],
      rocks: ['tufo0', 'tufo1'],
      floor: ['itronco0', 'itronco1', 'iceppo', 'iramo'],
    },
    options: { decorate: 'near trees get the bark/foliage surface shader' },
  },
  france: {
    aliases: ['provence-nord', 'paris'],
    name: 'France: avenues, the North\'s fields, lavender',
    region: 'Paris, Nord and Vaucluse, France',
    firstUsedBy: 'roubaix',
    description: 'London planes, limes, horse chestnuts, Lombardy poplars and pollard willows; hedges, lavender, thyme; young and ripe wheat, beet, oilseed rape, field poppies and cornflowers.',
    variants: { platane: 2, tilleul: 1, marronnier: 1, peuplier: 2, saule: 2 },
    flowerZones: {
      valley: ['coquelicot', 'bleuet'], subalpine: ['coquelicot', 'bleuet'], alpine: ['bleuet'], east: ['coquelicot'], creek: ['bleuet', 'coquelicot'],
    },
    groundcover: ['ble', 'bleblond', 'betterave', 'colza', 'coquelicot', 'bleuet', 'thym', 'lavandin'],
    models: {
      trees: lods(['platane0', 'platane1', 'tilleul0', 'marronnier0', 'peuplier0', 'peuplier1', 'saule0', 'saule1']),
      shrubs: ['haie', 'lavandin', 'thym'],
      grasses: ['ble', 'bleblond', 'betterave'],
      flowers: ['colza', 'coquelicot', 'bleuet'],
    },
    options: { decorate: 'near trees get the bark/foliage surface shader' },
  },
  japan: {
    aliases: ['honshu', 'shikoku'],
    name: 'Japan in cherry season',
    region: 'Ehime, Kyōto, Yamanashi and Tōkyō, Japan',
    firstUsedBy: 'shimanami',
    description: 'Cherries in flower (Somei-Yoshino, mountain, weeping), cedar, red and black pine, timber bamboo, camphor, zelkova, oak and maple in young leaf; clipped azaleas, camellia, dwarf bamboo, pampas; rape flower, violets, milk vetch, fallen petals; grey stone and lava.',
    variants: { sakura: 2, yamazakura: 1, kusu: 1, keyaki: 1, konara: 1, icho: 1, momiji: 1, sugi: 2, akamatsu: 1, kuromatsu: 2, madake: 2, shidare: 2 },
    flowerZones: {
      valley: ['nanohana', 'sumire', 'renge'], subalpine: ['sumire'], alpine: ['sumire'], east: ['nanohana', 'renge'], creek: ['nanohana', 'sumire'],
    },
    groundcover: ['shibakusa', 'kayakusa', 'susuki', 'sasa', 'nanohana', 'sumire', 'renge', 'hanabira'],
    models: {
      trees: lods(['sakura0', 'sakura1', 'yamazakura0', 'kusu0', 'keyaki0', 'konara0', 'icho0', 'momiji0', 'sugi0', 'sugi1', 'akamatsu0', 'kuromatsu0', 'kuromatsu1', 'madake0', 'madake1', 'shidare0', 'shidare1']),
      shrubs: ['tsutsuji', 'karikomi', 'tsubaki'],
      grasses: ['sasa', 'shibakusa', 'kayakusa', 'susuki'],
      flowers: ['nanohana', 'sumire', 'renge', 'hanabira'],
      rocks: ['iwa0', 'iwa1', 'yogan0', 'yogan1'],
    },
    options: { decorate: 'near trees get the bark/foliage surface shader' },
  },
  norge: {
    aliases: ['norway', 'vestlandet'],
    name: 'Norway\'s fjords and islands',
    region: 'Møre og Romsdal and Lofoten, Norway',
    firstUsedBy: 'atlantic',
    description: 'Downy birch, rowan, grey alder, Scots pine; juniper, willow, heather, bilberry; meadow grass, lyme grass, cotton grass, fireweed, harebells, buttercups, bracken; gneiss and smooth shore rock; for winter, bare birches, frosted grass and snow drifts.',
    variants: { bjork: 2, rogn: 1, older: 1, furu: 3, vinterbjork: 2 },
    flowerZones: {
      valley: ['smorblomst', 'geitrams', 'blaklokke'], subalpine: ['blaklokke', 'myrull'], alpine: ['myrull'], east: ['smorblomst'], creek: ['myrull', 'geitrams'],
    },
    groundcover: ['gress', 'eng', 'strandrug', 'bregne', 'myrull', 'geitrams', 'blaklokke', 'smorblomst', 'frostgress', 'sno0', 'lyng', 'blabar'],
    models: {
      trees: lods(['bjork0', 'bjork1', 'rogn0', 'older0', 'furu0', 'furu1', 'furu2', 'vinterbjork0', 'vinterbjork1']),
      shrubs: ['einer', 'vier', 'lyng', 'blabar'],
      grasses: ['gress', 'eng', 'strandrug', 'bregne', 'frostgress'],
      flowers: ['myrull', 'geitrams', 'blaklokke', 'smorblomst'],
      rocks: ['stein0', 'stein1', 'svaberg', 'sno0', 'sno1'],
    },
    options: { decorate: 'near trees get the bark/foliage surface shader' },
  },
  maghreb: {
    aliases: ['morocco', 'atlas', 'sahara-edge'],
    name: 'The High Atlas and the edge of the Sahara',
    region: 'Drâa-Tafilalet and Marrakech, Morocco',
    firstUsedBy: 'merzouga',
    description: 'Date palms, street oranges, almonds in blossom, walnuts, tamarisks, junipers; Damask roses, oleander, prickly pear, esparto, thorn cushions, broom; green barley, poppies, marigolds, asphodels; red sandstone, black desert gravel, grey schist.',
    variants: { dattier: 2, oranger: 2, amandier: 2, noyer: 2, tamaris: 2, genevrier: 2 },
    flowerZones: {
      valley: ['coquelicot', 'souci'], subalpine: ['asphodele', 'souci'], alpine: ['asphodele'], east: ['souci', 'coquelicot'], creek: ['coquelicot', 'asphodele'],
    },
    groundcover: ['alfa', 'herbe', 'orge', 'seche', 'buisson', 'coussin', 'coquelicot', 'souci', 'asphodele'],
    models: {
      trees: lods(['dattier0', 'dattier1', 'oranger0', 'oranger1', 'amandier0', 'amandier1', 'noyer0', 'noyer1', 'tamaris0', 'tamaris1', 'genevrier0', 'genevrier1']),
      shrubs: ['rosier', 'laurier', 'figuier0', 'figuier1', 'coussin', 'genet', 'buisson', 'jujubier'],
      grasses: ['alfa', 'herbe', 'orge', 'seche'],
      flowers: ['coquelicot', 'souci', 'asphodele'],
      rocks: ['gres0', 'gres1', 'hamada0', 'hamada1', 'schiste0', 'schiste1'],
    },
    options: { decorate: 'near trees get the bark/foliage surface shader' },
  },
  pacific: {
    aliases: ['hawaii', 'maui'],
    name: 'Haleakalā above the clouds',
    region: 'Maui, Hawaii, United States',
    firstUsedBy: 'haleakala',
    description: 'Subalpine shrubland and alpine desert: māmane in flower, pūkiawe, ʻōhelo, kūpaoa, silverswords and one in bloom; bunch grasses; red cinder and black lava.',
    variants: {},
    flowerZones: {
      valley: ['cinderbits'], subalpine: ['cinderbits'], alpine: ['cinderbits'], east: ['cinderbits'], creek: ['cinderbits'],
    },
    groundcover: ['pili', 'hairgrass', 'cinderbits', 'ahinahina', 'ahinahinapua'],
    models: {
      trees: [],
      shrubs: ['mamane', 'pukiawe', 'ohelo', 'kupaoa'],
      grasses: ['pili', 'hairgrass'],
      flowers: ['ahinahina', 'ahinahinapua', 'cinderbits'],
      rocks: ['cinder0', 'cinder1', 'aa0', 'aa1'],
    },
    options: {},
  },
  formosa: {
    aliases: ['taiwan', 'hehuanshan'],
    name: 'The high ridges of central Taiwan',
    region: 'Nantou and Hualien, Taiwan',
    firstUsedBy: 'wuling',
    description: 'Yushan cane knee and chest high, rhododendron in flower, dwarf juniper, barberry; short alpine grass, silvergrass; gentian, cinquefoil, lilies; dark slate.',
    variants: {},
    flowerZones: {
      valley: ['baihe', 'jinmei'], subalpine: ['jinmei', 'longdan'], alpine: ['longdan', 'jinmei'], east: ['jinmei'], creek: ['baihe'],
    },
    groundcover: ['jianzhu', 'jianzhu1', 'gaoshancao', 'mangcao', 'longdan', 'jinmei', 'baihe'],
    models: {
      trees: [],
      shrubs: ['dujuan', 'yuanbai', 'xiaobo', 'gaoliang'],
      grasses: ['jianzhu', 'jianzhu1', 'gaoshancao', 'mangcao'],
      flowers: ['longdan', 'jinmei', 'baihe'],
      rocks: ['banyan0', 'banyan1', 'shale0'],
    },
    options: {},
  },
  manx: {
    aliases: ['isle-of-man', 'ellan-vannin'],
    name: 'The Isle of Man: glens and mountain moor',
    region: 'Isle of Man',
    firstUsedBy: 'snaefell',
    description: 'Gorse and heather in flower, bracken, rushes, hawthorn; sheep-cropped turf and pale moor grass; thrift, daisies, foxgloves; slate and white quartz.',
    variants: {},
    flowerZones: {
      valley: ['noinyn', 'meinn'], subalpine: ['noinyn'], alpine: ['thrift'], east: ['thrift', 'noinyn'], creek: ['meinn'],
    },
    groundcover: ['faiyr', 'moor', 'leaghyr', 'rennagh', 'thrift', 'noinyn', 'meinn'],
    models: {
      trees: [],
      shrubs: ['aittin', 'freoagh', 'freoaghglas', 'jialg'],
      grasses: ['faiyr', 'moor', 'leaghyr', 'rennagh'],
      flowers: ['thrift', 'noinyn', 'meinn'],
      rocks: ['slate0', 'slate1', 'quartz0'],
    },
    options: {},
  },
  austral: {
    aliases: ['patagonia', 'fireland'],
    name: 'Southern Patagonia and Tierra del Fuego',
    region: 'Magallanes and Aysén, Chile; Santa Cruz and Tierra del Fuego, Argentina',
    firstUsedBy: 'paine',
    description: 'Lenga beech, green and in autumn red and gold, coihue, ñirre, wind-combed flag trees, Lombardy poplars; calafate, neneo, mata guanaco, mata negra, notro, chaura; coirón tussocks, peat moss; lupins, topa-topa, anemones; granite.',
    variants: { lenga: 2, lengaroja: 2, lengaoro: 2, coihue: 2, alamo: 2, bandera: 2, nire: 2 },
    flowerZones: {
      valley: ['topatopa', 'anemona', 'lupino'], subalpine: ['anemona', 'topatopa', 'chaura'], alpine: ['chaura', 'anemona'], east: ['topatopa', 'mataguanaco'], creek: ['lupino', 'anemona'],
    },
    groundcover: ['coiron', 'coironalto', 'pastoverde', 'turba', 'matabarrosa', 'chaura', 'lupino', 'topatopa', 'anemona'],
    models: {
      trees: lods(['lenga0', 'lenga1', 'lengaroja0', 'lengaroja1', 'lengaoro0', 'lengaoro1', 'coihue0', 'coihue1', 'alamo0', 'alamo1', 'bandera0', 'bandera1', 'nire0', 'nire1']),
      shrubs: ['neneo', 'mataguanaco', 'calafate', 'matanegra', 'notro', 'chaura', 'matabarrosa'],
      grasses: ['coiron', 'coironalto', 'pastoverde', 'turba'],
      flowers: ['lupino', 'topatopa', 'anemona'],
      rocks: ['granito0', 'granito1', 'canto'],
    },
    options: { decorate: 'near trees get the bark/foliage surface shader' },
  },
  parkland: {
    aliases: ['city-park', 'central-park'],
    name: 'A city park in peak fall',
    region: 'New York City, United States',
    firstUsedBy: 'centralpark',
    description: 'American elm, London plane, pin oak, red oak, sugar maple, red maple, tupelo, ginkgo and late green hardwoods in fall colour; hydrangea, viburnum, azalea, witch hazel, yew, ferns, asters; mown lawn, fallen leaves; Manhattan schist.',
    variants: { elm: 2, plane: 2, pinoak: 2, redoak: 2, sugar: 2, scarlet: 2, tupelo: 1, ginkgo: 1, late: 2 },
    flowerZones: { valley: ['leaffall'], subalpine: ['leaffall'], alpine: ['leaffall'], east: ['leaffall'], creek: ['leaffall', 'fernb'] },
    groundcover: ['parklawn', 'meadowgrass', 'leaffall', 'aster'],
    models: {
      trees: lods(['elm0', 'elm1', 'plane0', 'plane1', 'pinoak0', 'pinoak1', 'redoak0', 'redoak1', 'sugar0', 'sugar1', 'scarlet0', 'scarlet1', 'tupelo0', 'ginkgo0', 'late0', 'late1']),
      shrubs: ['hydrangea', 'viburnumb', 'azaleab', 'witchhazel', 'fernb', 'yew'],
      grasses: ['parklawn', 'meadowgrass', 'leaffall'],
      flowers: ['aster'],
      rocks: ['schist0', 'schist1', 'cobblestone'],
    },
    options: { decorate: 'near trees get the bark/foliage surface shader' },
  },
  southern: {
    aliases: ['australia', 'outback', 'high-country'],
    name: 'South-east Australia: coast, outback and High Country',
    region: 'Victoria and New South Wales, Australia',
    firstUsedBy: 'apostles',
    description: 'Alpine ash, river red gum, snow gum, tree ferns; mulga, saltbush, bluebush, spinifex; coast tea-tree and banksia; Norfolk Island pines, Moreton Bay figs; wattle, bottlebrush, waratah, everlastings, desert pea; kangaroo grass; limestone, ironstone, granite tors.',
    variants: { alpineash: 2, redgum: 2, snowgum: 2, mulga: 2, norfolk: 2, fig: 2, ponga2: 2 },
    flowerZones: {
      valley: ['everlasting', 'paperdaisy'], subalpine: ['paperdaisy', 'everlasting', 'heath'], alpine: ['paperdaisy', 'heath'], east: ['desertpea', 'everlasting'], creek: ['paperdaisy', 'heath'],
    },
    groundcover: ['kangaroograss', 'tussock', 'lawn', 'drygrass', 'bluebush', 'heath', 'everlasting', 'desertpea', 'paperdaisy'],
    models: {
      trees: lods(['alpineash0', 'alpineash1', 'redgum0', 'redgum1', 'snowgum0', 'snowgum1', 'mulga0', 'mulga1', 'norfolk0', 'norfolk1', 'fig0', 'fig1', 'ponga20', 'ponga21']),
      shrubs: ['wattle', 'banksia', 'bottlebrush', 'waratah', 'teatree', 'coastbush', 'saltbush', 'bluebush', 'spinifex0', 'spinifex1', 'heath'],
      grasses: ['kangaroograss', 'tussock', 'lawn', 'drygrass'],
      flowers: ['everlasting', 'desertpea', 'paperdaisy'],
      rocks: ['limestone0', 'limestone1', 'ironstone0', 'ironstone1', 'tor0', 'tor1'],
    },
    options: { decorate: 'near trees get the bark/foliage surface shader' },
  },
  kaap: {
    aliases: ['western-cape', 'fynbos', 'karoo'],
    name: 'The Western Cape and the Karoo',
    region: 'Western Cape, South Africa',
    firstUsedBy: 'capepoint',
    description: 'Blue gums, sweet thorn, silver trees, milkwoods; fynbos: proteas, sugarbush, pincushions, restios, heaths, buchu; spekboom, bitter aloes, grey Karoo bush; arums, agapanthus, vygies, gousblom; red grass; sandstone, red quartzite, granite.',
    variants: { bloekom: 2, soetdoring: 2, silwerboom: 2, melkhout: 2 },
    flowerZones: {
      valley: ['varklelie', 'agapant', 'botterblom'], subalpine: ['protea', 'speldekussing', 'erica'], alpine: ['erica', 'ericawit'], east: ['vygie', 'botterblom'], creek: ['varklelie', 'agapant'],
    },
    groundcover: ['rooigras', 'kweek', 'geelgras', 'dekriet', 'besemriet', 'karoobos', 'varklelie', 'agapant', 'vygie', 'botterblom', 'erica', 'ericawit'],
    models: {
      trees: lods(['bloekom0', 'bloekom1', 'soetdoring0', 'soetdoring1', 'silwerboom0', 'silwerboom1', 'melkhout0', 'melkhout1']),
      shrubs: ['protea', 'suikerbos', 'speldekussing', 'kreupelhout', 'erica', 'ericawit', 'boegoe', 'renosterbos', 'spekboom', 'karoobos', 'brakbos', 'dekriet', 'besemriet', 'aalwyn0', 'aalwyn1', 'aalwyn2'],
      grasses: ['rooigras', 'kweek', 'geelgras'],
      flowers: ['varklelie', 'agapant', 'vygie', 'botterblom'],
      rocks: ['sandklip0', 'sandklip1', 'rooiklip0', 'rooiklip1', 'graniet0', 'graniet1'],
    },
    options: { decorate: 'near trees get the bark/foliage surface shader' },
  },
  aotearoa: {
    aliases: ['new-zealand', 'southland'],
    name: 'New Zealand\'s South Island',
    region: 'Canterbury, Otago and Fiordland, New Zealand',
    firstUsedBy: 'aoraki',
    description: 'Silver and mountain beech, rimu, tree ferns, cabbage trees; gold poplars, willows and maples; tussock, flax, toetoe, matagouri, ferns; lupins in flower, mountain daisies; greywacke and wet granite.',
    variants: { tawhai: 1, tawhairiki: 1, maplegold: 1, maplered: 1, wiro: 1, tikouka: 3, rimu: 2, poplar: 2, ponga: 2 },
    flowerZones: {
      valley: ['rupi', 'rupimix', 'rupikowhai'], subalpine: ['tikumu', 'rupi'], alpine: ['tikumu'], east: ['rupi', 'rupimix'], creek: ['rupimix', 'rupikowhai'],
    },
    groundcover: ['wi', 'wikura', 'karaehe', 'patiti', 'piupiu', 'kiokio', 'rupi', 'rupimix', 'rupikowhai', 'tikumu'],
    models: {
      trees: lods(['tawhai0', 'tawhairiki0', 'maplegold0', 'maplered0', 'wiro0', 'tikouka0', 'tikouka1', 'tikouka2', 'rimu0', 'rimu1', 'poplar0', 'poplar1', 'ponga0', 'ponga1']),
      shrubs: ['matagouri', 'koromiko', 'tarata', 'harakeke', 'toetoe'],
      grasses: ['wi', 'wikura', 'karaehe', 'patiti', 'piupiu', 'kiokio'],
      flowers: ['rupi', 'rupimix', 'rupikowhai', 'tikumu'],
      rocks: ['toka0', 'toka1', 'karaka0', 'karaka1'],
    },
    options: { decorate: 'near trees get the bark/foliage surface shader' },
  },
};

/** Every model name a pack builds. */
export const packModels = (id) => Object.values(PACK_META[id]?.models || {}).flat();

/** Canonical pack id for a name or alias ('adirondack' → 'northeast'), or null. */
export function packId(name) {
  if (PACK_META[name]) return name;
  for (const [id, m] of Object.entries(PACK_META)) if (m.aliases.includes(name)) return id;
  return null;
}
