"""The stack of hairpins: a coped wall of red stone under every leg, so that from below and from above the whole zigzag reads as one sight; the café and its terrace over it, the finish that looks back down."""
from . import plan as P, way as W


def apply(S, api):
    END, FIN = api['END'], api['FIN']; R = api['R']; items = S['roadKit']['items']; it = lambda a, m, s, lat, **o: items.append({'asset': a, 'atM': round(float(m), 1), 'side': s, 'lat': round(float(lat), 1), **o})
    A, B = 27380, 29040; wall = {'color': '#a87a5e', 'cope': '#dcb796', 'offM': 4.5, 'parapetM': .7, 'leanM': .22, 'maxM': 4, 'pierM': 0, 'minDropM': 1.0, 'verge': '#a5714f', 'nearM': 4.0}
    S['terraceWalls'] = [{'fromM': A, 'toM': 28080, 'side': 'left', **wall}, {'fromM': 28080, 'toM': B, 'side': 'left', **wall}, {'fromM': 28080, 'toM': B, 'side': 'right', **wall}]
    marks = [A, *P.TIPS, B]; S['groundMesh'].update(easeM=[6.5, 14])
    S['hairpinWalls'] = {**S['hairpinWalls'], 'skip': [[27300, 29100]]}; S['mountainRoad']['chevrons'] = {'fromM': 1500, 'chevronDeg': 95}
    S['noGantryM'] = [27150, 28100, FIN - 1000, FIN - 2000]
    # ---- fans where there is ground to stand on: at the bends and along the last hundred metres; no boards over the walls
    C = S['raceDay']['crowd']; base = C[-1]; mk = lambda a, b, per, rows, cheer, name, **o: {**base, 'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'cheer': cheer, 'name': name, **o}
    S['raceDay']['crowd'] = [c for c in C if c['toM'] < 28000] + [mk(q - 9, q + 9, .8, 1, .95, 'Les lacets', barrier=False) for q in (28290, 28622)] + [mk(29020, 29062, .9, 1, .95, 'Les lacets', barrier=False), mk(FIN - 70, END, 1.2, 2, .98, 'Arrivée')]
    S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 140}, {'fromM': FIN - 70, 'toM': END}]
    S['raceDay'].pop('flammeRouge', None)      # (its arch stood before the hairpins)
    # ---- the café and its terrace beside the last bend, over the drop
    it('cafe', FIN + 34, 'left', 15, foot=False)
    S['finishView'] = {**S['finishView'], 'coastM': 26, 'bearingDeg': 187, 'pushDeg': 241, 'side': 'left', 'pushM': 112, 'liftM': 31, 'pitchDeg': -15, 'arcM': 8, 'arcUpM': 4, 'clearM': 60}
    S['preview'] = {'positionM': 27150, 'camera': 'chase'}
    for b in S['boards']: b['front'] = True
    from .villages import pinned, tidy; tidy(S); pinned(S)
    # no tree of a row stands in an outcrop
    row = lambda q: any(q['side'] in (r['sides'] if isinstance(r.get('sides'), list) else [r.get('sides', q['side'])]) and r['fromM'] - 8 < q['atM'] < r['toM'] + 8 and abs(r['lateralM'] - q['lateralM']) < 5.4 * q.get('scale', 1) + 3 for r in S['treeRows'])
    S['place'] = [q for q in S['place'] if not ('_vrachos' in q['asset'] and row(q))]
    S['placeReachM'] = {**S.get('placeReachM', {}), **{f'dd_banc{k}_vrachos': 1500 for k in 'abcde'}}
    S['roadKit']['lie'] = {'seguia': 4, 'murette': 4, 'roses': 4, 'mur': 4}; S['noHerds'] = True
