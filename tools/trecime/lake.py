"""Km 0–3: Lake Misurina with the towers mirrored in it, the grand hotel, larches with a first look between them, the small Lago d'Antorno with a painter at it, the first hay meadows."""
from trecime import way


def people(S, *G): S.setdefault('roadsidePeople', []).extend({'atM': m, 'side': sd, 'lat': l, 'alongM': al, 'count': n, 'pose': p, 'face': f, 'kids': k} for m, sd, l, al, n, p, f, k in G)


def hay(put, m, sd, l):
    """Three hay poles about one place."""
    return [put(a, m + dm, sd, l + dl, clearM=2, rot=(m * 7 + dm * 31) % 180) for a, dm, dl in (('tc_covone', -3, 0), ('tc_covoneb', 1, 2.6), ('tc_covone', 4, .4))]


def apply(S, api):
    put, along, END, R = api['put'], api['along'], api['END'], api['R']; P = S['place']; W = way()
    gone = ('it_staccionata', 'it_malga', 'it_utilitaria', 'it_tavolini', 'it_vaso', 'it_croce', 'it_panchina', 'it_fontana', 'it_rifugio'); P[:] = [p for p in P if p['asset'] not in gone]
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((0, 960, 70), (960, 2160, 17), (2160, 2760, 46), (2760, 3920, 34), (3920, 5380, 13), (5380, END, 60))]
    S['places'] = {**S['places'], 'lanes': False, 'none': [[*map(float, W.at(m, d)), r] for m, d, r in ((681, -38, 34), (690, -16, 26), (741, -62, 16), (640, 22, 24), (760, 30, 40), (700, 160, 60), (0, 67, 46), (60, 40, 30), (730, 34, 30), (790, 40, 34), (850, 36, 30), (900, 50, 30), (2105, -14, 24), (2130, -16, 22), (7564, 10, 24), (7479, 107, 70), (7440, 60, 40), (7520, 60, 60), (7560, 130, 90), (7400, 140, 70), (7330, 70, 50))]}; S['cables'] = {**S['cables'], 'power': False, 'lifts': False}; S.pop('hairpinWalls', None); S['places']['powerM'] = 0; S['placeReachM'] = {'tc_cime': 20000}
    for b in S['boards']:
        if b['kind'] == 'info': b['front'] = True
        if b.get('atM', 999) < 300: b['side'] = 'left'
    S['noGantryM'] = [{'start': m} for m in (900, 1080, 2260, 3820, 3960, 6300)] + [1080, 2260, 3820, 3960, 6300, 6560, 7580]
    # the lake
    P += [put('tc_hotel', 706, 'left', 24, clearM=14, unlessBuilt=0, keep=True)]
    water = 1741.0
    for a, m, d, rot in (('tc_barca', 128, 62, 20), ('tc_barcab', 176, 88, 100), ('tc_barcac', 232, 58, 160), ('tc_barca', 330, 74, 60), ('tc_barcab', 122, 44, 75), ('tc_barcac', 640, 88, 40)): P.append(put(a, m, 'right', d, yAbs=water + .1, rot=rot, scale=1.35, clearM=0))
    P += [put('tc_rimessa', 292, 'right', 40, yAbs=water + .45, rot=150, clearM=4), put('tc_rimessa', 606, 'right', 62, yAbs=water + .45, rot=190, clearM=4)]
    P += [put('it_panchina', m, 'right', 6.4, rot=0, clearM=1) for m in (92, 214, 268, 366, 560)] + [put('it_lampione', m, 'left', 5.6, clearM=1) for m in (640, 664, 688, 724, 748, 772)] + [put('it_tavolini', 676, 'left', 9, clearM=4, unlessBuilt=0), put('it_ombrelloni', 734, 'left', 11, clearM=4, unlessBuilt=0), put('it_fontana', 800, 'right', 7, clearM=2), put('tc_segnavia', 908, 'right', 5.6, clearM=1)]
    P += along('it_staccionata', 60, 200, 'right', 7.6, 6.0, R, .02, .1) + along('it_staccionata', 700, 890, 'right', 6.4, 6.0, R, .04, .15)
    people(S, (92, 'right', [5.6, 7], 3, 2, 'sit', 'away', 0), (150, 'left', [5, 7], 9, 5, 'cheer', 'road', .2), (268, 'right', [5.4, 7.2], 5, 4, 'talk', 'around', .2), (560, 'right', [5.4, 7], 4, 3, 'mixed', 'away', .3), (676, 'left', [7, 10], 8, 8, 'mixed', 'around', .15), (734, 'left', [7, 10], 8, 7, 'mixed', 'around', .15))
    S['herdSpots'] = [{'atM': 176, 'side': 'right', 'lat': 27, 'kind': 'duckMallard', 'count': 5, 'spreadM': 4, 'walk': .1}, {'atM': 880, 'side': 'right', 'lat': 30, 'kind': 'horseChestnut', 'count': 3, 'spreadM': 8, 'walk': .1}]
    # larches, a stack of trunks, the wayside cross, a first look at the towers over a clearing
    P += [put('tc_legna', 1236, 'right', 8.5, facing='along', rot=90, clearM=4), put('it_edicola', 1052, 'left', 7, clearM=3), put('tc_fienile', 1130, 'right', 24, clearM=8, rot=20), *hay(put, 1168, 'right', 17), put('tc_fienileb', 1640, 'right', 17, clearM=7, rot=-15), put('tc_legna', 1905, 'left', 9, facing='along', rot=90, clearM=4)]
    P += along('it_staccionata', 1090, 1215, 'right', 6.2, 6.0, R, .04, .15) + along('it_staccionata', 1590, 1720, 'right', 6.2, 6.0, R, .04, .15)
    S['herdSpots'] += [{'atM': 1190, 'side': 'right', 'lat': 32, 'kind': 'brownSwiss', 'count': 6, 'spreadM': 15, 'walk': .1}, {'atM': 1700, 'side': 'right', 'lat': 27, 'kind': 'brownSwiss', 'count': 4, 'spreadM': 10, 'walk': .1}]
    P += [put('tc_fienile', 1812, 'right', 19, clearM=8, rot=12), *hay(put, 1846, 'right', 14), *hay(put, 1872, 'left', 15), put('tc_fienileb', 1968, 'left', 18, clearM=7, rot=-10), *hay(put, 2006, 'right', 14), put('it_edicola', 2084, 'left', 7, clearM=3), *hay(put, 2050, 'left', 17)] + along('it_staccionata', 1790, 2100, 'right', 6.2, 6.0, R, .05, .15)
    S['herdSpots'] += [{'atM': 1900, 'side': 'right', 'lat': 24, 'kind': 'brownSwiss', 'count': 6, 'spreadM': 12, 'walk': .1}, {'atM': 1400, 'side': 'left', 'lat': 19, 'kind': 'muleDeer', 'count': 3, 'spreadM': 6, 'walk': .05}]; people(S, (1846, 'right', [10.5, 13], 4, 4, 'talk', 'around', .2))
    # Lago d'Antorno: a painter, a boat, benches; the chalet stands across the road
    P += [put('tc_cavalletto', 2248, 'right', 13, rot=200, clearM=2), put('tc_barcab', 2262, 'right', 62, yAbs=1866.6, rot=30, scale=1.35, clearM=0), put('tc_barca', 2316, 'right', 70, yAbs=1866.6, rot=110, scale=1.35, clearM=0), put('it_panchina', 2226, 'right', 6.6, clearM=1), put('it_panchina', 2296, 'right', 6.6, clearM=1), put('tc_segnavia', 2196, 'left', 5.8, clearM=1), put('it_croce', 2480, 'right', 6.6, clearM=2)]
    people(S, (2248, 'right', [12.2, 13.4], 1.6, 1, 'talk', 'away', 0), (2226, 'right', [5.6, 7.4], 3, 3, 'mixed', 'away', .3), (2300, 'left', [6, 8], 7, 5, 'cheer', 'road', .2)); S['herdSpots'].append({'atM': 2280, 'side': 'right', 'lat': 38, 'kind': 'duckMallard', 'count': 4, 'spreadM': 4, 'walk': .1})
