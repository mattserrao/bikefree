"""What moves and what one finds: wild horses that run beside the rider in their dust, a freight train that keeps pace over the plain, cattle, the old carvings, a film crew, a coyote on a rock, a hawk on its post."""
from . import plan as P, way as W


def apply(S, api):
    put = lambda a, m, sd, l, **o: {'asset': a, 'atM': m, 'side': sd, 'lateralM': l, **o}; place = S['place']
    a, b = P.HORSES; S['stampede'] = [{'fromM': a, 'toM': b, 'side': 'right', 'kind': ['mustangBay', 'mustangSorrel', 'mustangBuckskin', 'mustangPinto', 'mustangGrey'], 'count': 34, 'lat': 8.5, 'wideM': 12, 'longM': 52, 'awayM': 150, 'dust': '#8a6c5a', 'scale': 1.12}]
    f = [('by_loco', 19.8), ('by_loco', 19.8)]; c = ['by_boxcar', 'by_boxcar', 'by_tank', 'by_tank', 'by_tank', 'by_flat', 'by_flat', 'by_flat', 'by_boxcarb', 'by_boxcar', 'by_hopper', 'by_hopper', 'by_hopper', 'by_hopper', 'by_flat', 'by_flat', 'by_boxcarb', 'by_boxcarb', 'by_tank', 'by_tank', 'by_boxcar', 'by_flat', 'by_hopper', 'by_hopper']; LEN = {'by_boxcar': 17.0, 'by_boxcarb': 17.0, 'by_tank': 15.8, 'by_hopper': 14.8, 'by_flat': 19.0}
    S['linesideTrain'] = {'fromM': P.RAIL[0][0], 'toM': P.RAIL[-1][0], 'side': 'right', 'lat': 36, 'line': [list(q) for q in P.RAIL], 'gaugeM': 1.5, 'setOutM': 14150, 'standM': 14420, 'leaveM': 16620, 'leadM': 150, 'maxMps': 19, 'cars': [*map(list, f), *([q, LEN[q]] for q in c)], 'chimney': [0, 4.4, 1.5], 'smoke': '#4a4440', 'bed': '#a8785c', 'sleeper': '#4f3c30', 'rail': '#a08a7a'}
    S['herdSpots'] = [q for q in S['herdSpots'] if q['atM'] not in (8450, 10450, 14350, 16500)] + [{'atM': m, 'side': sd, 'lat': l, 'kind': ['jersey', 'brownSwiss'], 'count': n, 'spreadM': 9} for m, sd, l, n in ((5560, 'right', 15, 8), (8450, 'left', 17, 9), (14560, 'left', 16, 9), (16340, 'left', 17, 8), (18420, 'right', 22, 7))]
    m, l = P.CARVED
    place += [put('by_carving', m, 'left', -l, clearM=9, y=round(W.beside(m, l) - .15, 2)), put('by_crew', 18935, 'right', 15.5, clearM=8), put('by_hawk', 7560, 'right', 7.4, clearM=1), put('by_hawk', 15620, 'left', 7.2, clearM=1), put('by_coyote', 9880, 'left', 9.5, clearM=2, scale=1.5, rot=64), put('by_coyote', 12200, 'right', 10, clearM=2, scale=1.5, rot=-70)]
