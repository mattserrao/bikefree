"""The edge: at the last bend the snow stops and the ground goes; the finish straight runs towards the drop, the fans on the hill's side only, a steel deck out over the valley at the road's end, paragliders below and above it."""
import math
from . import way

END, FIN = way.END, 19930


def apply(S, api):
    P = S['place']; put = api['put']; P[:] = [q for q in P if not (q['asset'] in ('no_skywalk',) or (q.get('atM', 0) > 19600 and q['asset'] in ('no_vaffel', 'no_benk', 'no_flagg', 'no_bil', 'no_bilb', 'no_bobil', 'no_varde')))]
    b = 306; r = math.radians(b); la, lo = way.at(END); far = 13.5; P.append({'asset': 'db_dekk', 'lat': round(la + far * math.cos(r) / way.K, 7), 'lon': round(lo + far * math.sin(r) / way.KX, 7), 'pinned': True, 'overRoad': True, 'rot': -b, 'yAbs': round(way.h(END) - .12, 2), 'clearM': 0, 'keep': True}); S['placeReachM']['db_dekk'] = 1500
    pin = lambda a, m, rt, up=0., rot=0., **o: P.append({'asset': a, 'lat': way.at(m, rt)[0], 'lon': way.at(m, rt)[1], 'pinned': True, 'overRoad': True, 'unlessBuilt': 0, 'clearM': 0, 'keep': True, 'rot': round(-way.head(m) + rot, 1), 'yAbs': round(way.h(m) + up, 2), **o})
    [pin('no_flagg', m, -12.5, .0) for m in (19932, 19954, 19976)]
    over = lambda bear, d: [round(la + d * math.cos(math.radians(bear)) / way.K, 6), round(lo + d * math.sin(math.radians(bear)) / way.KX, 6)]
    S['life']['movers'] = S['life'].get('movers', []) + [{'kind': 'gliders', 'kit': 'mv_paraglider', 'label': 'paragliders off the summit', 'center': over(bear, d), 'altAbs': h, 'count': n, 'alt': list(al), 'r': list(rr), 'spread': sp, 'speed': 8, 'bob': 8, 'bank': .3, 'scale': k, 'when': 'day'}
                                                         for bear, d, h, n, al, rr, sp, k in ((318, 190, 1452, 3, (-14, 22), (40, 70), 50, 1.5), (332, 420, 1400, 3, (-30, 40), (60, 110), 90, 1.6), (322, 900, 1250, 3, (-60, 60), (90, 150), 160, 2.2))]
    S['paving'] = [{**q, 'toM': min(q['toM'], 85)} if q['fromM'] < 85 < q['toM'] else q for q in S['paving'] if q['toM'] < 15000] + [{'fromM': 19918, 'toM': END, 'reachM': 10, 'color': '#8b8c8a', 'pattern': 'plain', 'mesh': False, 'town': False}]
    S['finishView'] = {**{k: v for k, v in S['finishView'].items() if k != 'viewDeg'}, 'coastM': 26, 'bearingDeg': 324, 'side': 'right', 'pushM': 6, 'liftM': 5.5, 'pitchDeg': -9, 'wideDeg': -20, 'arcM': 5, 'arcUpM': 3}
    R = S['raceDay']; C = {c['name']: c for c in R['crowd']}; base = C['Geiranger']; mk = lambda a, z, per, rows, cheer, name, **o: {**base, 'fromM': a, 'toM': z, 'perM': per, 'rows': rows, 'cheer': cheer, 'name': name, **o}
    R['crowd'] = [mk(4, 27, .8, 2, .82, 'Geiranger'), mk(116, 200, .7, 2, .82, 'Geiranger', sides='left'), mk(950, 1060, .5, 2, .85, 'Hotel Union'), mk(3352, 3474, .7, 2, .90, 'Flydalsjuvet', sides='left'), mk(9940, 10082, .4, 2, .84, 'Halvvegs'), mk(15680, 15802, .4, 2, .86, 'Djupvatnet', sides='left'), mk(19916, END, 1.5, 3, .98, 'Mål', sides='left')]
    R['barriers'] = [{'fromM': 0, 'toM': 27}, {'fromM': 114, 'toM': 200, 'sides': 'left'}, {'fromM': 19914, 'toM': END, 'sides': 'left'}]
    S['terraceWalls'] = [{'fromM': 19908, 'toM': END, 'side': 'right', 'offM': 4.9, 'parapetM': .34, 'thickM': .5, 'minDropM': -9, 'maxM': 9, 'pierM': 0, 'color': '#6f7375', 'cope': '#9a9ea0', 'verge': '#7d7f7d'}]      # (a low coping: over it lies the fjord)
    S['roadsidePeople'] = S.get('roadsidePeople', []) + [{'atM': 70, 'side': 'right', 'lat': [8.6, 11], 'alongM': 26, 'count': 22, 'pose': 'cheer', 'face': 'road'}]; S['noGantryM'] = [16180, 19990]
    S['mountainRoad']['guardwalls'] = [{'fromM': 640, 'toM': 3340, 'dropM': 2.4, 'openAtBuildingsM': 14}, {'fromM': 3480, 'toM': 16300, 'dropM': 3, 'openAtBuildingsM': 14}, {'fromM': 16360, 'toM': 19330, 'dropM': 2.5}, {'fromM': 3340, 'toM': 3480, 'dropM': 1.2, 'side': 'right', 'style': 'wbeam'}]
    for q in S['mountainRoad']['guardwalls']: q['footFlush'] = True
    S['andenes']['toM'] = 420; S['life'].update(goats=[])
    for q in S['boards']: q['front'] = True
    fly = next(q for q in S['boards'] if q['title'] == 'Flydalsjuvet'); fly['atM'] = 3250; S['boards'].sort(key=lambda q: q['atM'])
    S['preview'] = {'positionM': 19922, 'camera': 'chase'}
