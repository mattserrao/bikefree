"""The race's people, boards, road, sights and the view from the end."""
from . import plan as P, way as W


def apply(S, api):
    END, FIN = api['END'], api['FIN']; C = S['raceDay']['crowd']; base = C[-1]; mk = lambda a, b, per, rows, cheer, name, **o: {**base, 'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'cheer': cheer, 'name': name, **o}
    S['raceDay']['crowd'] = [mk(4, 152, .5, 2, .85, 'The wadi'), mk(5346, 5368, .8, 1, .9, 'First hairpin', barrier=False), mk(FIN - 86, END + 3, 1.3, 2, .98, 'The top')]
    S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 156}, {'fromM': FIN - 90, 'toM': END + 4}]; S['raceDay'].pop('flammeRouge', None); S['raceDay']['fanShirts'] = ['#f4f2ec', '#f4f2ec', '#e6e0d2', '#c8202a', '#00732f', '#1d2430']; S['raceDay']['paintWords'] = [w for w in S['raceDay']['paintWords'] if w != 'ALLEZ!']; S['raceDay']['paint'] = [{'fromM': q['fromM'], 'toM': q['toM'], 'perKm': 22, 'words': .85} for q in S['raceDay']['crowd']]; S['noGantryM'] = [FIN - 1000, FIN - 2000, FIN - 5000]
    B = S['boards']
    for b in B:
        b['front'] = True
        if b['title'].endswith('Viewing Deck Park'): b.update(atM=19262, alt=1255, side='right')
        elif b['atM'] == 19780: b['atM'] = 20020; b['side'] = 'left'
    S['road'] = {**S['road'], 'markings': 'fr', 'zones': [{'fromM': 0, 'toM': END, 'surface': 'fresh', 'tone': .86, 'warm': 0, 'pavedM': 6.9, 'centre': 1, 'patches': 0, 'edges': False}]}
    s = lambda name, m, top, wide, lat=0: {'name': name, 'lat': W.at(m, lat)[0], 'lon': W.at(m, lat)[1], 'topM': top, 'wideM': wide}
    S['sights'] = [s('The bends stacked on the mountain, from the wadi', 12350, 900, 700), s('The bends stacked below, from the viewing decks', 15690, 1070, 700), s('The dark wall', 21380, 1450, 160, -20), s('The zip line’s tower', 25098, 1604, 20, 17)]
    S['finishView'] = {'coastM': 24, 'brakeMps2': 3.0, 'side': 'right', 'bearingDeg': P.VIEW, 'pushDeg': P.VIEW, 'pushM': 40, 'liftM': 12, 'pitchDeg': -7, 'arcM': 10, 'arcUpM': 5, 'clearM': 60}
    S['preview'] = {'positionM': 19300, 'camera': 'chase'}; S['viewLanes'] = []; S['qcAccept'] = [{'check': c, 'fromM': a - 14, 'toM': b + 14, 'why': 'the outer edge of a leg stands on a coped wall (scene "terraceWalls"): the land drops right behind it (looked at from the saddle, from below and from above: no gap)'} for a, _, b in P.STACK for c in ('road-floating', 'mesh-coarse', 'verge-step')]; S['places'].pop('trimM', None)
    S['description'] = ('The road to the roof of the Emirates, on a morning after winter rain. Along a wadi where a clear stream runs under date palms and ghaf trees, then through a gate of grey rock, and there it stands above you: the whole road, leg over leg, pale walls stacked up the mountain. '
                        'Smooth new asphalt climbs through grey steps, folded ochre and a sheer dark wall. From the viewing decks you look down on every bend you have ridden, people fly past on the zip line, and at 1,740 metres the road ends over ridge behind blue ridge.')
