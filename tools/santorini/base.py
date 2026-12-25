"""What goes: the map's lone houses and lanes, the older kits' things that sank or floated, loose paving, palms on bare lava. What stays of the older scene: the race, the boards, the sea. The light for phones (the engine's is in js/engine/routes.js "santorini")."""


def apply(S, api):
    END = api['END']; S['places'].update(none=[[36.42, 25.42, 40000]], lanes=False); S['homes'] = {'set': 'cyclades', 'map': False, 'place': [], 'seed': 983}
    S['place'] = []; S['paving'] = [{'fromM': a, 'toM': b, 'reachM': 62, 'color': '#cbbfab', 'pattern': 'plain', 'mesh': False, 'town': False} for a, b in ((7400, 11700), (17780, 19100), (19100, END))]; S['treeRows'] = []; S['andenes'] = {'zones': []}; S['frontRow'] = {'sets': []}; S['keepClear'] = True; S['coastRocks'] = False
    S['vegetation'].update(forestDensity=0, coverBoost=.9); Z = S['vegetation']['zones']; Z['town'] = {}; [b.update(mix={}, sunny=None, shady=None, wet=None) if False else None for b in Z.get('bands', [])]
    S.pop('poles', None); S['reflectorPosts'] = False
    white = ['#f4f0e6', '#ebe5d8', '#f8f4ea']
    S['mountainRoad'].update(guardwalls=[{'fromM': 300, 'toM': 4100, 'dropM': 2.2, 'openAtBuildingsM': 0, 'stones': white, 'mortar': '#dcd3c2'}, {'fromM': 4980, 'toM': 7350, 'dropM': 2.2, 'openAtBuildingsM': 0, 'stones': white, 'mortar': '#dcd3c2'}, {'fromM': 11760, 'toM': 17600, 'dropM': 2.4, 'openAtBuildingsM': 0, 'stones': white, 'mortar': '#dcd3c2'}])
    # Oia's lane: one surface of pale marble from wall to wall
    LANE = 18650; w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.24, 'warm': .08, 'edges': False, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'one': 1, 'oneFromM': LANE, 'summer': 1, 'marble': 1, 'wear': 1.1, 'zones': [w(0, 4200, pavedM=6.6, centre=.6, patches=.2), w(4200, 7400, pavedM=6.6, centre=.8), w(7400, 11700, surface='fresh', tone=1.2, pavedM=7, centre=.5), w(11700, 17760, pavedM=6.6, centre=.7, patches=.2), w(17760, LANE, pavedM=7, centre=0, surface='fresh', tone=1.22), {'fromM': LANE, 'toM': END, 'surface': 'cobble', 'tone': 1, 'warm': 0, 'edges': False, 'centre': 0}]}
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'openEnd': 1, 'chunkM': 640, 'asphalt': '#c9c0b0', 'walk': '#cfc6b6', 'kerb': '#efeae0', 'stone': '#cfc6b6', 'junctions': [], 'crossings': [], 'streets': [], 'stops': [LANE, 19570], 'stretches': [{'fromM': LANE, 'toM': END, 'left': 4.6, 'right': 4.6, 'walkL': 0, 'walkR': 0, 'beyond': 'none'}]}
