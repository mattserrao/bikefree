"""Airolo: one street of granite houses from the start to the last fountain, the church tower over it; then hay meadows between dry walls, each house with a wall and a garden of its own."""
from . import pave, way
from .things import item, kit, people
WIDE = {'tr_casa0': 9.4, 'tr_casa1': 8.2, 'tr_casa2': 11.2, 'tr_casa3': 7.6, 'tr_casa4': 8.8, 'tr_osteria': 12.4, 'tr_forno': 8.6, 'tr_posta': 11.0, 'tr_casa5': 7.4, 'tr_casa6': 9.0}
RIGHT = [(4, ['tr_casa6', 'tr_casa0', 'tr_casa1', 'tr_casa3', 'tr_casa2', 'tr_casa4', 'tr_casa5', 'tr_casa0', 'tr_casa6', 'tr_casa1']), (112, ['tr_casa2', 'tr_posta', 'tr_casa3', 'tr_casa6', 'tr_casa4', 'tr_casa1']), (252, ['tr_casa5', 'tr_casa0', 'tr_forno', 'tr_casa3', 'tr_casa6', 'tr_casa2', 'tr_casa1']), (330, ['tr_casa4', 'tr_casa5', 'tr_casa6', 'tr_casa0', 'tr_casa3', 'tr_casa1', 'tr_casa2', 'tr_casa5']), (470, ['tr_casa1', 'tr_casa6', 'tr_casa4', 'tr_casa3', 'tr_casa5', 'tr_casa0']), (610, ['tr_casa6', 'tr_casa1', 'tr_casa5'])]
LEFT = [(6, ['tr_casa1', 'tr_casa4', 'tr_casa2', 'tr_casa5', 'tr_casa3', 'tr_casa6', 'tr_casa1', 'tr_casa0', 'tr_casa4']), (100, ['tr_casa3', 'tr_casa6', 'tr_casa2', 'tr_casa5', 'tr_casa1']), (164, ['tr_casa0', 'tr_osteria', 'tr_casa4', 'tr_casa3']), (262, ['tr_casa6', 'tr_casa1', 'tr_casa2', 'tr_casa5', 'tr_casa4', 'tr_casa0', 'tr_casa3']), (376, ['tr_casa1', 'tr_casa3', 'tr_casa6', 'tr_casa4', 'tr_casa5']), (500, ['tr_casa2', 'tr_casa1', 'tr_casa5', 'tr_casa6', 'tr_casa3', 'tr_casa4']), (640, ['tr_casa5', 'tr_casa6'])]
# nothing built here: the squares, the church, gardens
OPEN = {'right': [(92, 112), (196, 252), (432, 470), (552, 610)], 'left': [(84, 100), (146, 164), (208, 262), (330, 376), (432, 500), (556, 640)]}


def front(m): return 8.9 if m < 176 else 6.9


def apply(S, api):
    it = lambda *a, **o: item(S, *a, **o); lv = lambda m, up=.09: round(way.h(m) + up, 2)
    for sd, rows in (('right', RIGHT), ('left', LEFT)):
        for m0, names in rows:
            m = float(m0); stop = next((a for a, b in sorted(OPEN[sd]) if a >= m0), 700)
            for k, n in enumerate(names):
                w = WIDE[n]
                if m + w > stop + 1.5: break
                c = m + w / 2; it(n, round(c, 1), sd, round(front(c) + (.0, .35, .1)[k % 3], 2), y=lv(c), foot=False); m += w + .12
    for n, a, b, sd, _ in pave.sections(): m = (a + b) / 2; kit(S).append({'asset': n, 'atM': round(m, 1), 'll': list(way.at(m)), 'yaw': 0, 'y': round(way.h(m), 3), 'foot': False})
    for n, m in pave.SILLS.items(): kit(S).append({'asset': n, 'atM': m, 'll': list(way.at(m)), 'yaw': 0, 'y': round(way.h(m), 3), 'foot': False})
    S['raceDay']['floors'] = [[0, 178, g, pave.TOP, True] for g in (-1, 1)]
    # the church stands back on its own square, its tower seen from the start
    it('tr_chiesa', 226, 'right', 15.5, y=lv(226), foot=False); it('tr_fontana', 208, 'right', 8.6, y=lv(208), rot=0, foot=False); [it('fu_schirm', m, 'left', l, y=lv(m), foot=False) for m, l in ((214, 9), (221, 11.5), (229, 9.2), (237, 11.4), (245, 9))]; [it('sv_trog', m, 'left', 5.6, y=lv(m)) for m in (211, 219, 241, 251)]
    people(S, (222, 'left', [8, 13], 26, 11, 'talk', 'around'), (234, 'right', [6.5, 12], 18, 8, 'talk', 'around'))
    it('tr_fontana', 452, 'right', 8.2, y=lv(452), foot=False); it('tr_madonna', 588, 'right', 8.5, y=lv(588), foot=False); it('tr_fontana', 352, 'left', 8.0, y=lv(352), foot=False)
    for a, b, sd, l in ((432, 470, 'right', 12), (552, 610, 'right', 11), (330, 376, 'left', 13), (432, 500, 'left', 6.2), (556, 640, 'left', 6.2), (92, 112, 'right', 9), (84, 100, 'left', 9), (146, 164, 'left', 9)):      # garden walls close the gaps
        n = int((b - a) / 5); [it('tr_secco', round(a + 2.5 + (b - a - 5) * k / max(1, n - 1), 1), sd, l, y=lv(a + 2.5 + (b - a - 5) * k / max(1, n - 1)), foot=False) for k in range(n)]
    for k, m in enumerate(range(188, 700, 17)): it(('sv_trog', 'sv_kuebel', 'sv_trog')[k % 3], m, ('left', 'right')[k % 2], 5.75, y=lv(m))
    for k, m in enumerate(range(24, 700, 34)): it('sv_laterne', m, ('left', 'right')[k % 2], 4.55, y=lv(m))
    for m, sd in ((40, 'left'), (132, 'right'), (300, 'left'), (402, 'right'), (540, 'left'), (668, 'right')): it('tr_vessilli', m, sd, front(m) - .9, y=lv(m))
    S['paving'] = [{'fromM': 0, 'toM': 176, 'reachM': 8.4, 'color': '#97948c', 'pattern': 'slab', 'mesh': False}, {'fromM': 176, 'toM': 704, 'reachM': 7.6, 'color': '#97948c', 'pattern': 'slab', 'mesh': False}, {'fromM': 200, 'toM': 256, 'reachM': 24, 'color': '#97948c', 'pattern': 'slab', 'mesh': False}]
    # the village behind the street: a second row and a third, up the hill and down it, each house at an angle of its own
    import random; R = random.Random(1178); N = [n for n in WIDE if n not in ('tr_osteria', 'tr_forno', 'tr_posta')]
    for sd, l0, step in (('right', 25, 17), ('left', 26, 17), ('right', 42, 21), ('left', 43, 21)):
        m = 14. + R.uniform(0, 8)
        while m < 640:
            l = l0 + R.uniform(-2, 3); sg = 1 if sd == 'right' else -1
            if not (sd == 'right' and 196 < m < 250 and l0 < 40): low = max(way.ground(*way.at(m, sg * (l + d))) for d in (0, 5)); it(R.choice(N), round(m, 1), sd, round(l, 1), rot=round(R.uniform(-13, 13), 1), y=round(low - .2, 2), foot=False)
            m += step + R.uniform(-1.5, 7)
    people(S, (296, 'right', [5.2, 6.2], 10, 4, 'cheer', 'road'), (384, 'left', [5.2, 6.2], 12, 5, 'cheer', 'road'), (456, 'right', [6.4, 10], 14, 6, 'talk', 'around'), (524, 'right', [5.2, 6.2], 10, 4, 'cheer', 'road'), (596, 'left', [5, 5.8], 10, 4, 'cheer', 'road'), (660, 'right', [5.2, 6.2], 12, 5, 'cheer', 'road'))
    # ---- the meadows
    for a, b, sd, l in ((712, 900, 'left', 5.6), (706, 860, 'right', 5.8), (940, 1090, 'right', 5.8), (1330, 1480, 'left', 5.6), (1500, 1640, 'right', 5.8), (1830, 1980, 'left', 5.7), (2080, 2240, 'right', 5.8), (2400, 2560, 'left', 5.7)): [it('tr_secco', m + 2.5, sd, l, up=-.12, foot=False) for m in range(a, b - 4, 5)]
