"""What lives and stands along the ride: cattle, the barge on the Scheldt, the draught horse, the giant bicycle, bales."""


import json, os


def apply(S, api):
    W, END, put, pinned = (api[k] for k in ('way', 'END', 'put', 'pinned')); P = S['place']
    S['life']['cows'] = [{'atM': m, 'radiusM': r, 'count': n, 'lateralM': l} for m, r, n, l in ((3700, 90, 9, 46), (6750, 90, 9, 44), (9900, 100, 10, -48), (14900, 110, 10, 50), (17200, 90, 9, -44), (21450, 90, 8, 40), (26300, 90, 8, -44), (29150, 100, 10, 46))]
    S['bridges'] = [{'fromM': 1345, 'toM': 1442, 'name': 'Scheldt'}, {'fromM': END - 1442, 'toM': END - 1345, 'name': 'Scheldt'}]
    # the Scheldt, from the map (OpenStreetMap): 45 m wide, ridden beside at km 3.2–4.3 and over at km 1.4; barges on it
    S['streams'] = [{'name': 'Schelde', 'path': json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'schelde.json'))), 'widthM': 44, 'minRoadM': 12, 'belowRoadM': 1.9, 'bedM': 2.2, 'color': '#5d7468'}]
    P += [put('vl_trekpaard', 16120, 'left', 13, facing='along', rot=0, clearM=4), put('vl_reuzenfiets', 28150, 'left', 24, facing='along', rot=12, clearM=6), put('vl_trekpaard', 9020, 'left', 14, facing='along', clearM=4)]
    S['kits'] = ['models/flanders/kit.json', 'models/france/nord.json']
