"""What the ride had before and no longer needs: the lone chalets, loose stones and flat white waterfalls, the houses the map puts on the new road."""
from . import plan, way


def apply(S, api):
    S['place'] = []; S['kits'] = ['models/tremola/tremola.json']; S['extraAssets'] = []; E = way.END
    M = S['mountainRoad']; M.update(waterfalls=[], snowbanks=[], culverts={'fromM': 1200, 'toM': 6900, 'minDepthM': 2, 'maxCount': 16}, chevrons={'fromM': 900, 'chevronDeg': 55, 'toM': 6900})
    M['guardwalls'] = [{'fromM': 1900, 'toM': 6880, 'style': 'wbeam', 'dropM': 4, 'openAtBuildingsM': 14, 'tidy': True}]; S['verge']['rails'] = False
    S['hairpinWalls'] = {**S['hairpinWalls'], 'skip': [[0, E]]}; S['switchbacks'] = False      # (its stubs lay across the gravel inside the bends)
    c = lambda x, y, r: [*[round(v, 6) for v in way.ll(x, y)], r]; at = lambda m, r, k: c(*way.xy(m, r), k)
    S['places']['none'] = [at(m, 0, 62) for m in range(0, 781, 60)] + [at(m, 0, 60) for m in range(6900, 11000, 80)] + [at(m, 0, 110) for m in range(11000, int(E) + 1, 90)] + [at(E, 0, 420), at(5420, 0, 60), at(2020, 0, 26), at(6030, 0, 26)] + [[46.528201, 8.589215, 90], [46.529378, 8.589583, 26], [46.529663, 8.590149, 24], [46.528799, 8.588712, 75], [46.529795, 8.587966, 40], [46.529776, 8.587551, 34]]      # (the last: blocks of flats, eight floors high over the hay meadows)
    S['places']['lanes'] = False
    S['andenes']['zones'] = []; S['paving'] = []; S['verge']['markers']['climbs'] = [{'name': 'Tremola', 'fromM': plan.PON, 'toM': plan.FIN}]
    w = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'worn', 'tone': 1.10, 'warm': .02, **o}
    S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [{'fromM': 0, 'toM': 745, 'surface': 'cobble', 'tone': 1.42, 'warm': .2, 'pavedM': 6.4, 'edges': False, 'centre': 0}, w(745, 5380, pavedM=6.6, centre=.85, patches=.25), w(5380, plan.SETT, pavedM=6.2, centre=0, patches=.4), {'fromM': plan.SETT, 'toM': E + 60, 'surface': 'cobble', 'tone': 1.5, 'warm': .22, 'pavedM': 6.2, 'edges': False, 'centre': 0}]}
    S['qcAccept'] = []; S['roadStub'] = {'lengthM': 4, 'markings': 'none'}; S['bridges'] = [{'fromM': 7040, 'toM': 7075, 'joined': True}]
