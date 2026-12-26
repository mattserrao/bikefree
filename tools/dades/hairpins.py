"""The stack of hairpins: a coped wall of red stone under every leg, so that from below and from above the whole zigzag reads as one sight; the café and its terrace over it, the finish that looks back down."""
from . import plan as P, way as W


def apply(S, api):
    END, FIN = api['END'], api['FIN']; R = api['R']; items = S['roadKit']['items']; it = lambda a, m, s, lat, **o: items.append({'asset': a, 'atM': round(float(m), 1), 'side': s, 'lat': round(float(lat), 1), **o})
    A, B = 27380, 29040; wall = {'color': '#a87a5e', 'cope': '#dcb796', 'offM': 4.5, 'parapetM': .7, 'leanM': .22, 'maxM': 4, 'pierM': 0, 'minDropM': 1.0, 'verge': '#a5714f', 'nearM': 4.0}
    S['terraceWalls'] = [{'fromM': A, 'toM': B, 'side': 'left', **wall, 'minDropM': .3}, {'fromM': 28110, 'toM': 28500, 'side': 'right', **wall}, {'fromM': 28622, 'toM': 28720, 'side': 'right', **wall, 'maxM': 10}, {'fromM': 28720, 'toM': B, 'side': 'right', **wall}]
    marks = [A, *P.TIPS, B]; S['groundMesh'].update(easeM=[6.5, 14], terraces=[[28626, 28720]])
    S['hairpinWalls'] = {**S['hairpinWalls'], 'skip': [[27300, 29100]]}; S['mountainRoad']['chevrons'] = {'fromM': 1500, 'chevronDeg': 95}
    S['noGantryM'] = [27150, 28100, FIN - 1000, FIN - 2000]
    # ---- fans where there is ground to stand on: at the bends and along the last hundred metres; no boards over the walls
    C = S['raceDay']['crowd']; base = C[-1]; mk = lambda a, b, per, rows, cheer, name, **o: {**base, 'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'cheer': cheer, 'name': name, **o}
    S['raceDay']['crowd'] = [c for c in C if c['toM'] < 28000] + [mk(q - 9, q + 9, .8, 1, .95, 'Les lacets', barrier=False) for q in (28290, 28622)] + [mk(29020, 29062, .9, 1, .95, 'Les lacets', barrier=False), mk(FIN - 70, END, 1.2, 2, .98, 'Arrivée')]
    S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 140}, {'fromM': FIN - 70, 'toM': END}]
    S['raceDay'].pop('flammeRouge', None)      # (its arch stood before the hairpins)
    it('khaima', 28612, 'left', 13.5, rot=8); it('the', 28602, 'left', 9.6); it('mule3', 28596, 'left', 9.5, rot=60); it('gens5', 28606, 'left', 8.6, rot=20)      # (a tent and tea in the third bend)
    # ---- the café and its terrace beside the last bend, over the drop
    it('cafe', FIN + 34, 'left', 15, foot=False)
    S['finishView'] = {**S['finishView'], 'coastM': 26, 'bearingDeg': 187, 'pushDeg': 241, 'side': 'left', 'pushM': 112, 'liftM': 31, 'pitchDeg': -15, 'arcM': 8, 'arcUpM': 4, 'clearM': 60}
    S['preview'] = {'positionM': 27150, 'camera': 'chase'}
    for b in S['boards']: b['front'] = True
    from .villages import pinned, tidy; tidy(S); pinned(S)
    # no tree of a row stands in an outcrop
    row = lambda q: any(q['side'] in (r['sides'] if isinstance(r.get('sides'), list) else [r.get('sides', q['side'])]) and r['fromM'] - 8 < q['atM'] < r['toM'] + 8 and abs(r['lateralM'] - q['lateralM']) < 5.4 * q.get('scale', 1) + 3 for r in S['treeRows'])
    S['place'] = [q for q in S['place'] if not ('_vrachos' in q['asset'] and (row(q) or 24820 < q['atM'] < 24945))]
    S['place'].append(api['put']('dd_banca_vrachosbeds', 24943, 'right', 13.4, rot=6, scale=1.05, clearM=4, unlessBuilt=0)); [it(f'roc{j}', 24931 + 5 * j, 'right', 9.4 + (j == 1), scale=(1.5, 1.1, 1.3)[j], rot=80 * j, up=-.4) for j in range(3)]      # (rock where the stream comes in under the bridge)
    # ---- fantasia: horsemen in white robes that gallop beside the rider on the level ground over the river, and turn off into the hills
    S['stampede'] = [{'fromM': 4862, 'toM': 5310, 'side': 'left', 'kind': ['horsemanBay', 'horsemanWhite', 'horsemanBlack', 'horsemanChestnut', 'horsemanBay', 'horsemanBlack', 'horsemanWhite'], 'count': 18, 'lat': 8.6, 'wideM': 11, 'longM': 34, 'leadM': 16, 'awayM': 130, 'dust': '#c99a78', 'scale': 1.14, 'stays': True}]
    S['roadKit']['items'] = [q for q in items if not (q['side'] == 'left' and 4815 < q['atM'] < 5325 and q['lat'] < 26)]; S['treeRows'] = [r for r in S['treeRows'] if not (r.get('sides') == 'left' and r['fromM'] < 5320 and r['toM'] > 4820 and r['lateralM'] < 26)]
    S['placeReachM'] = {**S.get('placeReachM', {}), **{f'dd_banc{k}_vrachosbeds': 1500 for k in 'abcde'}}
    S['roadKit']['lie'] = {'seguia': 4, 'murette': 4, 'roses': 4, 'mur': 4}; S['noHerds'] = True
