"""Camps Bay to Green Point: every house from the map in the seaboard's own kinds (js/world/toolbox/city/kinds-cape.js), the plots it leaves empty filled, one house at a time."""
from . import CITY, drop
from .road import at, kerb, walk

Z = [(CITY, 22960, None, 'cpt-villa', None), (22960, 23960, 'right', 'cpt-cafe', None), (22960, 23960, 'left', 'cpt-villa', (5, 8)), (23960, 26880, 'left', 'cpt-villa', (6, 10)), (23960, 26880, 'right', 'cpt-villa', None), (26880, 27980, None, 'cpt-beachflats', (10, 22)), (27980, 29900, 'right', 'cpt-beachflats', None), (27980, 29900, 'left', 'cpt-villa', (4, 7)), (29900, 99999, None, 'cpt-back', (8, 17))]


def apply(S, api):
    M, END, R = api['M'], api['END'], api['R']; street = S['avenue']['streets']; mouth = lambda a, b, sd: any(q['side'] == sd and a - q['hw'] - 1.5 < q['s'] < b + q['hw'] + 1.5 for q in street)
    old = {'za_strooka', 'za_strookb', 'za_strookc', 'za_tuinmuur', 'za_tuinmuurb', 'za_tuinmuurc', 'za_villaa', 'za_villab', 'za_villac', 'za_woonstel', 'za_woonstelb', 'za_reling', 'za_lamp', 'za_palmrock', 'za_sambreel', 'za_benk', 'za_speelplek', 'za_kar', 'za_karb', 'za_bakkie', 'za_kraam', 'za_vlag'}
    drop(S, lambda a, m, sd: m > CITY and a in old)
    import finish; finish.HOMES_ON.add('chapmans'); S['homes'] = {'set': 'cape', 'map': [[0, CITY]], 'seed': 843}
    fill = []
    def houses(a, b, sd, kind, widths, gap, back):      # one after another, none over a street's mouth
        s, k = a, 0
        while s < b:
            w = widths[k % len(widths)]; k += 1; e = s + w + 1
            if e > b: break
            if not mouth(s, e, sd): fill.append({'fromM': round(s, 1), 'toM': round(e + 7, 1), 'side': 'left' if sd < 0 else 'right', 'lat': round(kerb(s, sd) + walk(s, sd) + back(k), 1), 'kind': kind, 'widths': [w, 99]})
            s = e + gap(k)
    houses(22965, 23950, 1, 'cpt-cafe', [13, 17, 11, 19, 14], lambda k: 0 if k % 4 else 3, lambda k: .5)
    houses(24300, 26860, 1, 'cpt-villa', [15, 19, 13, 17, 21], lambda k: (4, 9, 5, 16, 6)[k % 5], lambda k: (4.5, 6, 5)[k % 3])
    houses(26890, 27970, 1, 'cpt-beachflats', [18, 14, 24, 16], lambda k: (0, 3, 0, 5)[k % 4], lambda k: (.6, 3.2)[k % 3 == 2]); houses(26890, 27950, -1, 'cpt-beachflats', [16, 22, 14, 19], lambda k: (3, 0, 6, 0)[k % 4], lambda k: (.6, 3)[k % 3 == 1])
    houses(27990, 29890, 1, 'cpt-beachflats', [26, 20, 32, 22, 28], lambda k: (3, 0, 4)[k % 3], lambda k: (.8, 4.2, 2.4)[k % 3])
    for q in fill: q['toM'] = round(q['fromM'] + q['widths'][0] + .5 + 7, 1)
    S['cityBlocks'] = {'fromM': CITY, 'seat': True, 'fine': True, 'keepStreets': True, 'boards': 'en', 'reliefM': 40, 'chunkM': 420, 'reachM': 900, 'sky': {'top': '#4a78b4', 'horizon': '#f3cda4'}, 'otherwise': 'cpt-back',
                       'zones': [{'fromM': a, 'toM': b, 'kind': k, **({'side': sd} if sd else {}), **({'minM': h[0], 'maxM': h[1]} if h else {})} for a, b, sd, k, h in Z], 'split': [{'fromM': 22960, 'toM': 23960, 'widthM': 15}, {'fromM': 26880, 'toM': 27980, 'widthM': 17}], 'infill': fill, 'areas': [],
                       'open': [{'fromM': 22960, 'toM': 23940, 'side': 'left', 'outM': 75}, {'fromM': 27985, 'toM': 29900, 'side': 'left', 'outM': 60}],
                       'sights': [{'atM': m, 'lat': -33.8947, 'lon': 18.4545, 'halfDeg': h, 'underDeg': 2.6} for m, h in ((29980, 9), (30180, 13), (30330, 16))]}
    S['frontRow'] = {'skip': [*S['frontRow']['skip'], [CITY, 99999]]}
