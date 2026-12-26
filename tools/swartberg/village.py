"""Prince Albert: whitewash, shade and water. The old street in white, then cottages in their gardens; oaks and olives over both pavements, a furrow of clear water running down each side."""
import math
from . import way as W
sg = lambda s: -1 if s == 'left' else 1


def tool(S, api):
    """short hands every part uses: it() a thing by the road, big() the same with its place on the map (so that the measuring tools count it)"""
    items = S['roadKit']['items']

    def it(a, m, s, lat, **o): items.append({'asset': a, 'atM': round(float(m), 1), 'side': s, 'lat': round(float(lat), 1), **o})
    def big(a, m, s, lat, rot=0, **o):
        h = math.radians(W.head(m)); q = sg(s); fx, fz = math.sin(h), -math.cos(h); nx, nz = fz * q, -fx * q; it(a, m, s, lat, ll=list(W.at(m, q * lat)), yaw=round(math.degrees(math.atan2(-nx, -nz)) + rot, 1), **o)
    return it, big


def folk(S, m, s, lat, n, along=5, pose='mixed', **o): S.setdefault('roadsidePeople', []).append({'atM': m, 'side': s, 'lat': lat, 'alongM': along, 'count': n, 'pose': pose, 'kids': .15, **o})


def apply(S, api):
    R, row = api['R'], api['row']; it, big = tool(S, api); T = S['oldTown']; END, FIN = api['END'], api['FIN']
    T['walls'] = ['#f6f2e8', '#f2ecdf', '#f7f4ec', '#efe7d6', '#f4efe4']; T['wear'] = .05; T['dressed'] = True; T['bounce'] = {'color': '#d8bd9a', 'k': .28}; T['trims'] = [['#24503c', '#7a3a2e'], ['#3a5a7a', '#e0dccf'], ['#2f5a44', '#8a8f90'], ['#6b2f26', '#24503c']]
    for q in T['stretches']: q['houses'] = ['karoo_', 'gewel', 'karoo_', 'broekie', 'karoo_', 'gewel']
    S['paving'] = [q for q in S['paving'] if q['fromM'] < 800]; S['andenes'] = {**S['andenes'], 'toM': 800}
    # on from the old street: cottages, each in a garden behind a low wall
    kinds = ('huis0', 'huis2', 'huis1', 'huis3', 'huis4', 'huis0', 'huis3', 'huis2', 'huis1', 'huis4')
    for s, a in (('left', 826), ('right', 838)):
        for k in range(10):
            m = a + 53 * k
            if m > 1340: break
            big(kinds[(k + 4 * (s == 'right')) % 10], m, s, 13.5 + 1.5 * (k % 2), foot=False)
            for d in range(-22, 23, 4):
                if abs(d) > 2: it(f'klip{k % 2}', m + d, s, 9.2, foot=False)
            k % 2 == 0 and folk(S, m + 3, s, [7.6, 8.8], 3, 3); (k % 3 == 1) and big(f'turksvy{k % 2}', m + 19, s, 12); (k % 3 == 2) and it('garing2', m - 14, s, 11.2)
    # water: a stone furrow down both sides of the street, a slab over it before a door here and there
    for s in ('left', 'right'):
        for k in range(int((1392 - 172) / 4)):
            m = 172 + 4 * k; it('leivoor', m, s, 6.3 if m > 797 else 4.35, foot=False, **({'up': .17} if m < 797 else {'up': .02}))
            if k % 7 == 3: it('plank', m, s, 6.3 if m > 797 else 4.35, foot=False, **({'up': .25} if m < 797 else {'up': .12}))
    S['roadKit']['lie'] = {'leivoor': 4, 'klip0': 4, 'klip1': 4}
    # shade: oaks and wild olives whose crowns meet over the pavement, a cypress now and then
    S['treeRows'] += [row(176, 790, 15, 'both', ('roverella0', 'roverella1'), 40, scale=.62), row(806, 1390, 7.8, 'both', ('roverella0', 'olivo0', 'roverella1'), 40, scale=.66)]
    for q in S['treeRows'][-2:]: q['lateralM'] = 7.4 if q['fromM'] < 800 else 8.0; q['everyM'] = 17 if q['fromM'] < 800 else 21; q['sides'] = ['left', 'right']
    for m, s in ((240, 'left'), (330, 'right'), (412, 'left'), (505, 'right'), (590, 'left'), (668, 'right'), (742, 'left')): folk(S, m, s, [5.4, 7.6], 5, 7, roadYM=.25)
    S['place'] += [api['put']('za_donkiekar', 1452, 'right', 8.5, facing='along', rot=90, clearM=4)]
