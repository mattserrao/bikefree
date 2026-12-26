"""Who is about: horses that run beside the rider, sheep under the cliffs, puffins by the columns, people wherever there is something to stop for."""


def apply(S, api):
    END, DYR = api['END'], api['DYR']; S['noHerds'] = True
    run = lambda a, b, s, lat, k, n, lead: {'fromM': a, 'toM': b, 'side': s, 'lat': lat, 'outLat': lat + 48, 'kind': k, 'count': n, 'leadM': lead, 'spreadM': 9, 'scale': 1.1}
    S['herdRun'] = [run(1300 + 2 * i, 1700, 'right', 19 + 2 * i, k, n, lead) for i, (k, n, lead) in enumerate((('tolterFlaxen', 4, 15), ('tolterDun', 3, 12), ('tolterBlack', 3, 19), ('tolterPinto', 2, 22)))]
    S['herdSpots'] = [{'atM': m, 'side': s, 'lat': l, 'kind': k, 'count': n, 'spreadM': r, 'walk': w, **({'scale': 1.5} if k == ['puffin'] else {})} for m, s, l, k, n, r, w in ((880, 'left', 28, ['sheep', 'sheepSuffolk'], 12, 18, .3), (1378, 'right', 15.2, ['tolterDun', 'tolterFlaxen'], 2, 2.2, 0), (2480, 'left', 34, ['sheep'], 12, 20, .3), (3420, 'right', 26, ['tolterFlaxen', 'tolterGrey', 'tolterBlack', 'tolterPinto'], 7, 13, .2), (3960, 'right', 28, ['sheep', 'sheepSuffolk'], 12, 18, .3),
        (7300, 'right', 30, ['tolterDun', 'tolterPinto', 'tolterGrey'], 6, 12, .2), (8480, 'right', 40, ['sheep'], 14, 22, .3), (8840, 'left', 36, ['sheep', 'sheepSuffolk'], 22, 11, .2), (9268, 'right', 14.5, ['tolterPinto', 'tolterFlaxen', 'tolterBlack'], 3, 2.6, 0), (9330, 'right', 34, ['tolterDun', 'tolterGrey', 'tolterSilver'], 7, 14, .2), (12260, 'left', 24, ['gooseGrey'], 14, 12, .4), (9420, 'left', 28, ['sheep', 'sheepSuffolk'], 12, 18, .3), (12700, 'left', 26, ['tolterFlaxen', 'tolterBlack'], 5, 10, .2),
        (10866, 'left', 12.5, ['puffin'], 9, 4, .1), (11240, 'left', 12.5, ['puffin'], 12, 5, .1), (11300, 'right', 12, ['puffin'], 10, 5, .1), (14700, 'left', 30, ['sheep'], 8, 14, .3), (16300, 'left', 26, ['sheep'], 10, 16, .3), (18360, 'left', 24, ['sheep'], 7, 10, .2))]
    G = lambda m, s, lat, al, n, pose, face, kids=.12: {'atM': m, 'side': s, 'lat': lat, 'alongM': al, 'count': n, 'pose': pose, 'face': face, 'kids': kids}
    S['roadsidePeople'] = [G(560, 'left', [9, 18], 14, 9, 'photo', 'away'), G(640, 'left', [9, 26], 26, 20, 'photo', 'away', .2), G(690, 'left', [30, 70], 24, 12, 'photo', 'away'), G(1110, 'right', [12, 18], 9, 6, 'mixed', 'road', .3), G(1384, 'right', [10, 12], 4, 2, 'mixed', 'away', .5), G(2052, 'right', [8, 10], 10, 6, 'photo', 'around'), G(2196, 'right', [8, 12], 12, 8, 'mixed', 'road', .2),
        G(3085, 'right', [12, 18], 8, 3, 'mixed', 'road', .3), G(4215, 'left', [9, 13], 14, 8, 'photo', 'away', 0), G(4300, 'left', [9, 16], 9, 4, 'talk', 'around', 0), G(5450, 'right', [8, 12], 8, 4, 'photo', 'away', 0), G(6262, 'right', [24, 38], 20, 11, 'photo', 'away', .1), G(6200, 'right', [9, 12], 8, 4, 'mixed', 'around'), G(7130, 'left', [12, 20], 9, 5, 'talk', 'around', .2), G(7780, 'right', [9, 14], 10, 5, 'photo', 'away', .3),
        G(8836, 'left', [16, 22], 12, 6, 'talk', 'away', .3), G(12040, 'right', [30, 80], 40, 18, 'mixed', 'around', .4), G(10330, 'right', [9, 13], 9, 5, 'photo', 'away'), G(10960, 'right', [10, 24], 18, 12, 'photo', 'away', .2), G(11180, 'right', [12, 40], 26, 16, 'mixed', 'around', .2), G(11240, 'left', [9, 11], 9, 4, 'photo', 'away'), G(11680, 'right', [26, 60], 30, 14, 'mixed', 'around', .2), G(12480, 'right', [12, 26], 14, 5, 'photo', 'away'), G(15240, 'right', [8, 12], 10, 7, 'mixed', 'road', .1), G(18330, 'left', [8, 12], 8, 4, 'photo', 'away'), G(19250, 'left', [10, 14], 9, 5, 'mixed', 'road', .3), G(19640, 'right', [10, 15], 14, 9, 'mixed', 'around', .2), G(19960, 'left', [9, 14], 12, 7, 'mixed', 'road', .3)]
    S['life'].update(ravens=2, eagles=0, gulls=18)
    S['skein'] = [{'atM': 8900, 'side': 'right', 'lat': 70, 'waterM': 24, 'count': 22, 'spreadM': 24, 'riseM': 90, 'size': 1.7}]
    S['company'] = 4
    S['kites'] = [{'atM': m, 'side': 'right', 'lat': l, 'upM': u, 'awayM': a, 'toDeg': d, 'sizeM': 1.5} for m, l, u, a, d in ((11980, 52, 26, 30, 60), (12050, 64, 36, 34, 75), (12100, 46, 22, 24, 50), (12140, 70, 31, 30, 80))]
    # surf against the headland, the arch and the stacks
    from vik import plan, way as W
    from vik.squeeze import ll
    from vik.places import spot
    B = []
    for i, (x, y, h, w) in enumerate(((-5250, 2520, 26, 26), (-5560, 2590, 30, 26), (-5650, 2570, 22, 18), (-5480, 2620, 18, 20), (-3240, 2900, 26, 26), (-3090, 2300, 34, 34), (-2990, 1650, 30, 34), (290, -850, 22, 26), (200, -870, 20, 20), (420, -905, 22, 22), (330, -845, 16, 18), (-620, -520, 24, 28), *((x - 6, y + 4, h * .5, r * 1.4) for x, y, r, h in plan.SKERRIES))):
        m, s, r = spot(x, y); B.append({'atM': round(m, 1), 'right': round(r if s == 'right' else -r, 1), 'y': 0, 'highM': h, 'wideM': w, 'everyS': 8 + i * .7 % 4, 'phase': round(i * .37 % 1, 2), 'puffs': 70, 'sizeM': 5.5})
    S['swellBursts'] = B
