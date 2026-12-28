"""Pescadero and Aratoca: a street that lives its day (people at the doors, a market on a small square), and the stone church at the end of the last straight."""
import math
from chicamocha import way
from chicamocha.ground import CHURCH
PLAZA, SQUARE = (694, 734), (26262, 26306)      # a gap in the houses of each old street: Pescadero's on the left, Aratoca's on the left


def apply(S, api):
    put, pinned, R = api['put'], api['pinned'], api['R']; P = S['place']; END, FIN, ARA, PES = api['END'], api['FIN'], api['ARA'], api['PES']
    T = lambda name, spots, **o: P.extend(put(name, m, sd, l, **{'clearM': 2, 'keep': True, **o}) for m, sd, l in spots)
    inside = lambda m: 536 < m < 864 or ARA < m < 26940
    P[:] = [p for p in P if not (p['asset'] in ('co_fruta', 'co_obleas', 'co_chiva', 'as_mesas', 'co_renault', 'co_renaultb', 'co_camioneta', 'as_auto', 'as_moto') and 536 < p.get('atM', 0) < 900) and not (p['asset'].startswith('co_solar') and (536 < p.get('atM', 0) < 900 or ARA < p.get('atM', 0) < 26940)) and not p['asset'] == 'co_iglesiapiedra']
    # the race's crowd keeps to the start, the look-out and the finish; the old streets have their own people
    S['raceDay']['crowd'] = [c for c in S['raceDay']['crowd'] if c.get('name') != 'Pescadero' and c.get('fromM') != ARA + 60]
    for q in S['oldTown']['stretches']: q['gaps'] = (q.get('gaps') or []) + [[*(way.ridden(m) for m in (PLAZA if q['fromM'] < 9000 else SQUARE)), 'left']]
    S['paving'] += [{'fromM': a, 'toM': b, 'reachM': 26, 'color': '#a59683', 'pattern': 'slab'} for a, b in (PLAZA, SQUARE)]
    for (a, b), k in ((PLAZA, 0), (SQUARE, 1)):
        m = (a + b) / 2; T('ch_toldo0', ((m - 13, 'left', 13), (m + 7, 'left', 13))); T('ch_toldo1', ((m - 7.5, 'left', 13),)); T('ch_toldo2', ((m + 12.5, 'left', 13),)); T('ch_fique', ((m - 10.2, 'left', 10.6), (m + 9.8, 'left', 10.4), (m + 1.5, 'left', 12.4)), clearM=1)
        P.append(put('co_solar1', m, 'left', 25, clearM=4, keep=True, scale=1)); P.append(put('co_chiva', m + 17, 'left', 8.4, facing='along', clearM=3, keep=True) if k == 0 else put('co_camioneta', m + 17, 'left', 8.2, facing='along', clearM=2, keep=True)); T('as_moto', ((m - 17, 'left', 7.6), (m - 18.4, 'left', 7.7)), clearM=1, rot=70)
    Q = S.setdefault('roadsidePeople', []); q = lambda m, sd, lat, n, pose='talk', face='around', along=3, **o: Q.append({'atM': m, 'side': sd, 'lat': lat, 'alongM': along, 'count': n, 'pose': pose, 'face': face, **o})
    for a, b in (PLAZA, SQUARE): m = (a + b) / 2; q(m - 10, 'left', [8.6, 10.6], 6, 'mixed', 'around', 5); q(m + 8, 'left', [8.4, 10.8], 7, 'mixed', 'around', 5); q(m, 'left', [15.5, 19], 5, 'talk', 'around', 6); q(m - 1, 'left', [5.2, 5.9], 3, 'mixed', 'road', 5, roadYM=.17)
    for a, b, step in ((546, 860, 8), (25900, 26490, 9)):      # (at the doors, in twos and threes)
        for k, m in enumerate(range(a, b, step)):
            for sd in ('left', 'right'):
                if any(u - 6 < m < v + 6 for u, v in (PLAZA, SQUARE)) and sd == 'left': continue
                if R.random() < .86: q(m + R.randrange(-4, 5), sd, [4.7, 5.7], R.choice((1, 2, 3, 3, 4)), R.choice(('talk', 'mixed', 'mixed')), R.choice(('around', 'road')), 1.4, roadYM=.17)
    # the bare walls at which the rows of houses begin and end
    S['murals'] = [{'ends': True, 'seed': 26}]; S['andenes']['zones'] = [z for z in S['andenes']['zones'] if z[0] > 26000]; S['treeRows'] = [{**v, 'toM': min(v['toM'], END - 150)} if v['fromM'] > 26000 else v for v in S['treeRows']]
    # the inside of the last bend is too tight for barriers and a crowd
    S['raceDay'].setdefault('noCrowd', []).append({'fromM': 26738, 'toM': 26768}); S['raceDay']['barriers'] = [v for b in S['raceDay']['barriers'] for v in ([{**b, 'toM': 26738}, {**b, 'fromM': 26768}] if b['fromM'] < 26738 < b['toM'] else [b])]
    # the last straight points at the church, its front turned a little to the sun
    x, y, look = CHURCH; P.append(pinned('co_iglesiapiedra', *way.geo(x, y), look + 180 + 34, scale=1.2, clearM=34)); S['places']['none'] += [[*[round(v, 6) for v in way.geo(*p[:2])], r] for p, r in ((CHURCH, 40), (way.straight(way.END - 105, 80, 22), 24), (way.straight(way.END - 105, 150, 9), 26))]
    S['paving'].append({'fromM': END - 120, 'toM': END, 'reachM': 24, 'color': '#b89c7a', 'pattern': 'slab'})
    S['finishView'].update({'bearingDeg': round(look + 24), 'side': 'right', 'pushM': -8, 'liftM': 6, 'pitchDeg': 4, 'turnDeg': 14, 'viewDeg': 70})
