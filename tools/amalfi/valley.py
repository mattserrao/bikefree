"""Up from Atrani through the lemons: chestnut pergolas on dry-stone terraces where the slope allows, olives and cypresses between them, chestnut wood in the hollow, the gardens below Ravello."""
from . import way as W
from .villages import ground_at, level


def apply(S, api):
    put, RAV, FIN, END = (api[k] for k in ('put', 'RAV', 'FIN', 'END')); P = S['place']; n = 0
    # the lemon terraces: cut into the bank wherever it rises beside the road and the road runs straight enough, two to four in a row
    bend = lambda m, d: abs((W.head(m + d) - W.head(m - d) + 180) % 360 - 180); fits = lambda m, sd: min(ground_at(q, sd, 9) for q in (m - 6, m, m + 6)) > .6 and bend(m, 7) < 7 and all(W.near(*W.at(q, (l if sd == 'right' else -l)))[0][0] > l - 1.2 for q in (m - 7, m, m + 7) for l in (8, 13, 18)); runs = []; m = 17930
    while m < 22560:
        sd = next((s for s in (('left', 'right') if len(runs) % 2 else ('right', 'left')) if fits(m, s) and fits(m + 12, s)), None)
        if not sd: m += 6; continue
        k = 2
        while k < 4 and fits(m + 12 * k, sd): k += 1
        runs.append((m, k, sd)); m += 12 * k + 74
    P += [put('am_fascia', a + 12 * i, sd, 6.1, roadYM=0, rot=0, keep=True, overRoad=True) for a, k, sd in runs for i in range(k)]; S['fasce'] = runs
    # pergolas stand in runs of four or five, beside the road where the ground is level enough, never on both sides of one bend
    for m0 in range(17960, RAV - 560, 62):
        for sd in (('left', 'right') if (m0 // 62) % 2 else ('right', 'left')):
            ms = [m for m in range(m0, m0 + 31, 6) if max(ground_at(m, sd, l) for l in (6.5, 9, 13)) < 1.3 and min(ground_at(m, sd, l) for l in (6.5, 9, 13)) > -1.3 and min(W.near(*W.at(m, (l if sd == 'right' else -l)))[0][0] for l in (7, 9.4, 12)) > 6.6 and abs(W.head(m + 3) - W.head(m - 3)) < 9]
            if len(ms) >= 3 and not any(a - 20 < q < a + 12 * k + 10 for a, k, _ in runs for q in ms): P += [put('am_pergola', m, sd, 9.4, facing='along', rot=90, lean=True, keep=True, y=round(max(-.6, min(.6, ground_at(m, sd, 9) * 0)), 2)) for m in ms]; n += 1; break
    S['homes'] = {**S['homes'], 'yards': False, 'fields': [{'fromM': a, 'toM': b, 'side': sd, 'offM': [14, 52], 'asset': ['fm_fascia', 'fm_agrumi']} for a, b, sd in ((18560, 19300, 'left'), (19500, 20000, 'right'), (20250, 20900, 'left'), (21200, 21560, 'left'), (22120, 22420, 'right'))]}
    S['treeRows'] = S['treeRows'] + [{'fromM': a, 'toM': b, 'everyM': e, 'lateralM': l, 'sides': [sd], 'species': sp, 'scale': k, 'gap': .2} for a, b, e, l, sd, sp, k in ((18200, 18700, 17, 11, 'right', ['olivo0', 'olivo1'], 1.1), (19980, 20240, 13, 12, 'left', ['castagno0', 'castagno1'], 1.1), (20600, 21100, 15, 11, 'left', ['olivo0', 'olivo1'], 1.1), (21560, 22100, 12, 12, 'left', ['castagno0', 'castagno1'], 1.15), (22420, 22700, 9, 7.6, 'left', ['cipresso0', 'cipresso1'], .85))]
    from .coast import put_villas
    put_villas(S, api, [(17960, 22650, 620)], 'both', runs)
    P += [put('am_muro', m, sd, 6.4, keep=True, overRoad=True, roadYM=0) for sd in ('left', 'right') for m in range(22606, 22724, 6) if ground_at(m, sd, 7) > -2.2]
    S['fasce'] = runs + [(22639, 0, sd, 90) for sd in ('left', 'right')]
    P += [put('am_limoni_stall', 19130, 'left', 6.8, keep=True), put('it_ape', 19144, 'left', 6.6, facing='along', keep=True)]
    S['roadsidePeople'] += [{'atM': a + 6 * k - 6, 'side': sd, 'lat': [4.5, 5.1], 'alongM': 9, 'count': 7, 'pose': 'cheer', 'face': 'road', 'roadYM': .05, 'note': 'lemon growers at their wall'} for a, k, sd in runs[::2]]
