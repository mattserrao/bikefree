"""Up from Atrani through the lemons: chestnut pergolas on dry-stone terraces where the slope allows, olives and cypresses between them, chestnut wood in the hollow, the gardens below Ravello."""
from . import way as W
from .villages import ground_at, level


def apply(S, api):
    put, RAV, FIN, END = (api[k] for k in ('put', 'RAV', 'FIN', 'END')); P = S['place']; n = 0
    # pergolas stand in runs of four or five, beside the road where the ground is level enough, never on both sides of one bend
    for m0 in range(17960, RAV - 560, 62):
        for sd in (('left', 'right') if (m0 // 62) % 2 else ('right', 'left')):
            ms = [m for m in range(m0, m0 + 31, 6) if max(ground_at(m, sd, l) for l in (6.5, 9, 13)) < 1.3 and min(ground_at(m, sd, l) for l in (6.5, 9, 13)) > -1.3 and min(W.near(*W.at(m, (l if sd == 'right' else -l)))[0][0] for l in (7, 9.4, 12)) > 6.6 and abs(W.head(m + 3) - W.head(m - 3)) < 9]
            if len(ms) >= 3: P += [put('am_pergola', m, sd, 9.4, facing='along', rot=90, lean=True, keep=True, y=round(max(-.6, min(.6, ground_at(m, sd, 9) * 0)), 2)) for m in ms]; n += 1; break
    S['homes'] = {**S['homes'], 'yards': False, 'fields': [{'fromM': a, 'toM': b, 'side': sd, 'offM': [14, 52], 'asset': ['fm_fascia', 'fm_agrumi']} for a, b, sd in ((18560, 19300, 'left'), (19500, 20000, 'right'), (20250, 20900, 'left'), (21200, 21560, 'left'), (22120, 22420, 'right'))]}
    S['treeRows'] = S['treeRows'] + [{'fromM': a, 'toM': b, 'everyM': e, 'lateralM': l, 'sides': [sd], 'species': sp, 'scale': k, 'gap': .2} for a, b, e, l, sd, sp, k in ((18200, 18700, 17, 11, 'right', ['olivo0', 'olivo1'], 1.1), (19980, 20600, 13, 12, 'left', ['castagno0', 'castagno1'], 1.1), (20600, 21100, 15, 11, 'left', ['olivo0', 'olivo1'], 1.1), (21560, 22100, 12, 12, 'left', ['castagno0', 'castagno1'], 1.15), (22420, 22700, 9, 7.6, 'left', ['cipresso0', 'cipresso1'], .85))]
    from .coast import put_villas
    put_villas(S, api, [(17960, 22650, 480)], 'both')
    P += [put('am_limoni_stall', 19130, 'left', 6.8, keep=True), put('it_ape', 19144, 'left', 6.6, facing='along', keep=True)]
