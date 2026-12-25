"""The sea on the left: Copacabana, the rocks of Arpoador, Ipanema and Leblon. The promenade's mosaic, kiosks, lifeguards' posts, parasols by the hundred, footvolley, what sails."""
from . import FORT, SEA, BEND
from .road import kerb, walk

FRONTS = ((4, FORT - 6, 'rj_onda'), (SEA + 6, BEND - 14, 'rj_ondab'))
KIOSK = [120, 430, 760, 1080, 1420, 1720, 2790, 3130, 3470, 4260, 4600, 4950, 5290]
POSTO = [250, 900, 1560, 2930, 3700, 4430, 5130]
NETS = [330, 350, 1000, 1240, 2860, 3300, 3320, 4100, 4520, 5060]
GOALS = [(610, 660), (4760, 4808)]
CASTLE = (512, 3560)


def apply(S, api):
    M, END, R = api['M'], api['END'], api['R']; T = S['street']; items, movers = T['items'], T['movers']
    def stand(asset, s, right, y=None, turn=0, **o): items.append({'asset': asset, 'atM': round(s, 1), 'side': 'right' if right > 0 else 'left', 'lat': round(abs(right), 2), 'r': .5, 'rot': round(turn, 1), **({'y': round(y, 2)} if y is not None else {}), **o})
    api['stand'] = stand; K = 4.8; busy = lambda s, L, r: any(abs(s - q) < r for q in L)
    for a, b, wave in FRONTS:
        n = int((b - a) / 12)
        for i in range(n): s = a + (i + .5) * (b - a) / n; stand(wave, s, -(K + .45 + 3.6), foot=False)
        for i in range(n): s = a + (i + .5) * (b - a) / n; stand('rj_ciclovia', s, -(K + 8.35), foot=False)
        s, k = a + 12, 0
        while s < b: stand('rj_poste', s, -(K + 7.45)); s += 36; k += 1
    for s in KIOSK: stand('rj_quiosque', s, -(K + 9.6 + 4.6))
    for s in POSTO: stand('rj_posto', s, -34, turn=180)
    for s in NETS: stand('rj_rede', s, -44, foot=False); stand('rj_bola', s + 1.5, -42)
    for a, b in GOALS: stand('rj_trave', a, -36, face='along', turn=180, foot=False); stand('rj_trave', b, -36, face='along', foot=False)
    for s in CASTLE: stand('rj_castelo', s, -18.2, scale=1.5)
    clear = lambda s, l, r=5: not any(abs(s - q) < 9 + r and l < 24 for q in KIOSK) and not any(abs(s - q) < 5 + r and 28 < l < 41 for q in POSTO) and not any(abs(s - q) < 6 + r and 33 < l < 56 for q in NETS) and not any(a - r - 3 < s < b + r + 3 and 26 < l < 46 for a, b in GOALS) and not any(abs(s - q) < 5 + r and l < 24 for q in CASTLE)
    # the parasols: in camps round each keeper's tent, thinner between them, so that the water always shows past the next gap
    for a, b, _ in FRONTS:
        c, k = a + 60, 0
        while c < b - 20:
            if clear(c, 26): stand('rj_tenda', c, -26, turn=180)
            for row, l0 in enumerate((21, 28.5, 36, 43.5, 51)):
                w = (26, 34, 38, 36, 30)[row]; s = c - w + R.uniform(0, 4)
                while s < c + w:
                    l = l0 + R.uniform(-2.2, 2.2)
                    if a < s < b and clear(s, l, 1) and not (abs(s - c) < 4.5 and abs(l - 26) < 4.5): stand(f'rj_barraca{R.randrange(6)}', s, -l, turn=180 + R.uniform(-35, 35))
                    s += R.uniform(4.6, 8.6)
            c += R.uniform(88, 128); k += 1
    for s in (180, 700, 1330, 3060, 3900, 4690): stand('rj_pranchas', s, -(K + 9.6 + 1.6))
    for s in (520 + 120, 1180, 3420, 4340): stand('rj_ginasio', s, -18.4)
    for s in (90, 480, 860, 1290, 1650, 2700, 3230, 3640, 4180, 4880, 5230): stand('rj_coco', s, -(K + 6.6), turn=180)
    for a, b, _ in FRONTS:
        s, k = a + 24, 0
        while s < b: stand(('rj_banco', 'rj_lixeira', 'bikes')[k % 3], s, -(K + 6.7), turn=180 if k % 3 == 0 else 0); s += 21; k += 1
    # Arpoador: rounded granite out into the water, and at Copacabana's end under the fort
    for s, l, k, sc in ((2590, 40, 0, 1.6), (2604, 52, 1, 2.2), (2596, 68, 2, 2.6), (2612, 82, 0, 2.4), (2590, 92, 1, 3.0), (2640, 88, 2, 1.7), (2604, 108, 0, 2.6), (1838, 40, 1, 1.3), (1842, 54, 0, 1.8), (1836, 68, 2, 2.2), (1826, 82, 1, 2.0), (1840, 90, 0, 2.6), (5474, 60, 1, 1.4), (5482, 74, 2, 2.0)): stand(f'rj_rocha{k}', s, -l, turn=R.randrange(360), foot=False, scale=sc, up=-.6 * sc)
    # where the sand ends against the lawn under the rock, and the promenade at the first corner: boulders, sea almonds and beds along the seam
    for i, l in enumerate(range(24, 96, 8)): stand(f'rj_rocha{i % 3}', 2549 + (i * 5) % 7, -l, turn=R.randrange(360), foot=False, scale=round(R.uniform(.8, 1.35), 2)); S['treeRows'].append({'fromM': 2538 + (i * 3) % 8, 'toM': 2538.5 + (i * 3) % 8, 'lateralM': l + 4, 'everyM': 5, 'species': [('almendro0', 'encenillo0', 'cocotero0', 'encenillo1')[i % 4]], 'sides': 'left', 'scale': round(R.uniform(.7, 1.0), 2)})
    for s, l, k in ((2555, 8.2, 1), (2555, 11.4, 0), (2555, 14.6, 2), (2548, 17.6, 1), (2543, 20.4, 0)): stand(f'rj_canteiro{k}', s, -l, turn=90, scale=1.25)
    # what sails
    for i, (s, l) in enumerate(((160, 210), (420, 330), (700, 250), (1010, 380), (1300, 240), (1560, 300), (2900, 260), (3260, 360), (3600, 230), (3980, 330), (4380, 270), (4760, 390), (5120, 250))): stand(f'rj_vela{i % 3}', s, -l, .1, turn=R.randrange(360), foot=False)
    P = lambda *q: [M.spot(s, l) for s, l in q]
    for pts, v, o in ((((1700, -190), (900, -170), (100, -200)), 7, 60), (((2800, -170), (3900, -160), (5200, -190)), 8, 200), (((5100, -330), (4000, -300), (2800, -340)), 5, 700)): movers.append({'kind': 'line', 'cars': ['rj_lancha'], 'path': P(*pts), 'y': .15, 'speed': v, 'offsetM': o, 'restM': 200})
    palm = lambda a, b, l, e: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': ['cocotero0', 'cocotero1'], 'gap': .1, 'sides': 'left'}
    for a, b, _ in FRONTS:
        s, k = a + 30, 0
        while s < b - 10:
            if not busy(s, KIOSK, 13) and not busy(s, POSTO, 8) and not busy(s, CASTLE, 8): S['treeRows'].append({'fromM': round(s, 1), 'toM': round(s + .5, 1), 'lateralM': round(17.6 + R.uniform(-.6, 1.6), 1), 'everyM': 5, 'species': [('cocotero0', 'cocotero1', 'almendro0')[(k * 5 + k // 4) % 3 if k % 7 == 3 else k % 2]], 'sides': 'left', 'scale': round(R.uniform(.82, 1.12), 2)})
            s += R.uniform(20, 34) if k % 5 else 58; k += 1
