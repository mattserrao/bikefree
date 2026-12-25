"""The Botanical Garden beside the street: its iron fence, the gate, the avenue of royal palms brought to the road (it stands 350 m off in truth), a lily pond, the orchid house."""
from . import GATE, WALL, WALL_END
from .road import edge


def apply(S, api):
    M, R, stand = api['M'], api['R'], api['stand']; T = S['street']; e = edge(GATE, -1)
    for a, b in ((WALL + 4, GATE - 11), (GATE + 11, WALL_END - 4)): T['fences'].append({'fromM': a, 'toM': b, 'side': 'left', 'asset': 'rj_muro0', 'back': .2, 'stepM': 4})
    stand('rj_portao', GATE, -(e + .8), foot=False)
    tree = lambda s, l, sp, k=1.0: S['treeRows'].append({'fromM': round(s, 1), 'toM': round(s + .5, 1), 'lateralM': round(l, 1), 'everyM': 5, 'species': [sp], 'sides': 'left', 'scale': round(k, 2)})
    # the double row beside the street, behind the fence, and the avenue that leads in from the gate
    for i, s in enumerate(range(WALL + 14, WALL_END - 6, 13)):
        if abs(s - GATE) > 13: tree(s, e + 3.4, 'palma0', R.uniform(.62, .70)); tree(s + 6.5, e + 13.5, 'palma1', R.uniform(.82, .92))
    for l in range(24, 190, 12): [tree(GATE + q, l, 'palma0', R.uniform(.96, 1.04)) for q in (-6.5, 6.5)]
    stand('rj_lago', GATE + 52, -31, foot=False); stand('rj_lago', GATE - 74, -34, foot=False, scale=.8); stand('rj_estufa', GATE + 96, -36, foot=False); stand('rj_estufa', GATE - 130, -40, foot=False, scale=1.1)
    for i, s in enumerate(range(WALL + 10, WALL_END - 8, 9)):
        if abs(s - GATE) > 12: stand(f'rj_heliconia{i % 3}', s + R.uniform(-2, 2), -(e + 1.9 + R.uniform(0, .8)), turn=R.randrange(360)) if i % 2 else stand(f'rj_canteiro{i % 3}', s, -(e + 7.5), turn=R.uniform(-8, 8))
    for i, (s, l, sp) in enumerate([(WALL + 24 + 31 * i + R.uniform(-6, 6), 26 + 17 * (i % 3) + R.uniform(-3, 3), ('sarro0', 'mango0', 'guayacan0', 'guadua0', 'sarro1', 'guamo0')[i % 6]) for i in range(20)]):
        if abs(s - GATE) > 14 and not any(abs(s - q) < 15 and 20 < l < 48 for q in (GATE + 52, GATE - 74, GATE + 96, GATE - 130)): tree(s, l, sp, .85)
    # the small round garden inside the loop at the corner of Rua Jardim Botânico
    X, Z = (float(v) for v in (M.at(8700) + M.at(8740) + M.at(8725)) / 3); put = lambda a, dx, dz, **o: T['items'].append({'asset': a, 'atM': 8715, 'side': 'left', 'lat': 9, 'r': .1, 'xz': [round(X + dx, 2), round(Z + dz, 2)], 'yaw': o.pop('yaw', 0), **o})
    for i, (dx, dz) in enumerate(((-3.2, 0), (1.6, 2.6), (1.4, -2.8), (-1, .4))): put(f'rj_heliconia{i % 3}', dx, dz, foot=False)
    put('rj_canteiro0', -.5, 4.6, yaw=10); put('rj_canteiro2', .5, -4.8, yaw=-10)
    S['paving'] += [{'fromM': WALL + 6, 'toM': GATE - 9, 'reachM': 42, 'color': '#6f9a48', 'pattern': 'plain', 'cellM': 5, 'side': 'left', 'mesh': False}, {'fromM': GATE + 9, 'toM': WALL_END - 6, 'reachM': 42, 'color': '#6f9a48', 'pattern': 'plain', 'cellM': 5, 'side': 'left', 'mesh': False}]
