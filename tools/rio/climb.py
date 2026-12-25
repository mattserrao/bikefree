"""From Horto into the Atlantic forest, in chapters: the last houses, a tunnel of bamboo, wet rock with a waterfall and an old spring, tree ferns in the mist, the open bends."""
from . import BAMBOO, FERNS, HORTO, OPEN, SPRING, VISTA, WOODS

VIEWS = [13760, 14080, 14420, 14700]
CUTS = [(11560, 11860), (11990, 12062), (12098, 12174), (12236, 12330), (13380, 13640), (13980, 14170), (14470, 14700)]


def apply(S, api):
    M, END, R, stand = api['M'], api['END'], api['R'], api['stand']; V = S['vegetation']; Z = V['zones']
    # what grows by height: the town's, the foot of the hill, the wet belt, the ridge
    foot = {'guamo': .34, 'mango': .20, 'platano': .14, 'yarumo': .18, 'palma': .06, 'encenillo': .08}; wet = {'roble': .32, 'guamo': .24, 'sarro': .20, 'yarumo': .12, 'encenillo': .12}; high = {'roble': .30, 'guamo': .26, 'yarumo': .16, 'guayacan': .10, 'sarro': .10, 'encenillo': .08}; town = {'almendro': .5, 'mango': .3, 'cocotero': .2}
    Z.update(bands=[{'maxM': 24, 'mix': town}, {'maxM': 150, 'mix': foot}, {'maxM': 330, 'mix': wet}, {'mix': high}], town=town); mix = {**town, **foot, **wet, **high}; Z['broadleaf'] = Z['conifer'] = Z['alpine'] = mix
    Z['roles'].update(giants='|'.join(mix), broadCrowns='roble|guamo|mango', snag=['guamo0', 'roble0'], regrowth=['platano0', 'sarro0'])
    tree = lambda s, sd, l, sp, k=1.0: S['treeRows'].append({'fromM': round(s, 1), 'toM': round(s + .5, 1), 'lateralM': round(l, 1), 'everyM': 5, 'species': [sp], 'sides': 'right' if sd > 0 else 'left', 'scale': round(k, 2)})
    cut = lambda s, sd: sd > 0 and any(a - 4 < s < b + 4 for a, b in CUTS); bamboo = lambda s, p=8: BAMBOO[0] - p < s < BAMBOO[1] + p; view = lambda s, sd: sd < 0 and any(abs(s - q) < 42 for q in VIEWS) or s > VISTA - 40
    S['rockCuts'] = [dict(fromM=a, toM=b, side='right', color='#14180f', color2='#2a3020', deepM=1.1, bedM=1.7, jointM=4.6, backM=6, maxM=7, wet=.85, seed=31 + i) for i, (a, b) in enumerate(CUTS)]
    # the bamboo tunnel: clumps on both sides leaning over the road until they meet
    s, k = BAMBOO[0], 0
    while s < BAMBOO[1]: sd = 1 if k % 2 else -1; stand(f'rj_bambu{k % 3}', s, sd * (R.uniform(6.6, 7.6) + (1.6 if s > 11460 else 0)), turn=R.uniform(-14, 14), foot=False); s += R.uniform(3.4, 5.0); k += 1
    # beside the road all the way: a wall of forest, one kind leading in each chapter
    lead = lambda s: ('platano0', 'encenillo0', 'mango0', 'yarumo0') if s < 11600 else ('encenillo0', 'roble0', 'sarro0', 'encenillo1') if s < FERNS[0] else ('sarro0', 'sarro1', 'encenillo0', 'sarro0', 'roble0') if s < FERNS[1] else ('guayacan0', 'encenillo0', 'yarumo0', 'roble0', 'encenillo1')
    for sd in (1, -1):
        s, k = WOODS + (12 if sd > 0 else 18), 0
        while s < END:
            if not cut(s, sd) and not bamboo(s) and not view(s, sd) and abs(s - SPRING) > 9 and not (sd > 0 and 12172 < s < 12238): L = lead(s); sp = L[k % len(L)]; tree(s, sd, {'e': 7.6, 's': 7.4, 'p': 7.8}.get(sp[0], 9.2) + R.uniform(0, 2.4), sp, R.uniform(.75, 1.1))
            s += R.uniform(8, 13) * (1 if s < 14450 else 2.6); k += 1
        s, k = WOODS + 20, 0
        while s < VISTA - 30:
            if not cut(s, sd) and not bamboo(s) and abs(s - SPRING) > 6: [stand(f'rj_heliconia{(k + q) % 3}', s + q * 1.3, sd * (R.uniform(6.6, 7.6) + (q % 2) * .8), turn=R.randrange(360), foot=False, up=-.15) for q in range(2 + k % 3)]
            s += R.uniform(15, 30) if not FERNS[0] < s < FERNS[1] else R.uniform(26, 50); k += 1
    s, k = WOODS + 14, 0      # ferns up the bank
    while s < VISTA - 40:
        if not cut(s, 1) and not bamboo(s, 0): stand(f'rj_samambaia{k % 2}', s, R.uniform(7.6, 9), foot=False, turn=R.uniform(-20, 20)); [stand(f'rj_samambaia{(k + q) % 2}', s + 2.4 * q, R.uniform(*l), foot=False, turn=R.uniform(-30, 30), scale=1.3) for q, l in ((1, (10, 13)), (2, (13, 17)), (0, (17, 21)))]
        if cut(s, 1): stand(f'rj_samambaia{k % 2}', s, 6.7, foot=False, scale=.9); stand(f'rj_heliconia{k % 3}', s + 2, 6.9, foot=False, scale=.8) if k % 3 == 0 else None
        s += R.uniform(4.6, 7.2) * (1 if s < 14450 else 2); k += 1
    # the roof of the forest: great crowns that reach over the road from both sides, and a second row up the bank
    for sd in (1, -1):
        s, k = WOODS + (10 if sd > 0 else 24), 0
        while s < VISTA - 60:
            if not bamboo(s, 0) and not view(s, sd) and not (sd > 0 and 12150 < s < 12262): tree(s, sd, (8.6 if not cut(s, sd) else 15) + R.uniform(0, 1.2), ('roble0', 'roble1', 'guamo0')[k % 3], R.uniform(.95, 1.22)); tree(s + 11, sd, R.uniform(14.5, 19), ('guamo1', 'yarumo1', 'roble0')[k % 3], R.uniform(.9, 1.15))
            s += R.uniform(19, 27) * (1 if s < 14450 else 1.9); k += 1
    stand('rj_bica', SPRING, 6.4, foot=False)
    # the forest's gate: a stone pier and a curved wall on each side where the street ends, the first trees close behind
    for sd in (1, -1): stand(f'rj_entrada{int(sd > 0)}', WOODS + 4, sd * 6.7, foot=False, turn=0 if sd > 0 else 180)
    for sd in (1, -1):
        for i in range(18): s_ = WOODS + 10 + 11 * (i % 9) + R.uniform(-3, 3); tree(s_, sd, (11 if i < 9 else 19) + R.uniform(0, 4), ('encenillo0', 'roble0', 'sarro0', 'guayacan0', 'guamo0', 'encenillo1', 'platano0')[i % 7], R.uniform(.8, 1.1))
    # the valley side: ferns and heliconias on the open grass, tree ferns in the mist
    s, k = WOODS + 22, 0
    while s < VISTA - 60:
        if not bamboo(s, 0): stand(f'rj_samambaia{k % 2}' if k % 3 else f'rj_heliconia{k % 3}', s, -R.uniform(6.9, 8.6), foot=False, turn=R.uniform(150, 210), scale=1.2); stand(f'rj_samambaia{(k + 1) % 2}', s + 3, -R.uniform(9.5, 13), foot=False, turn=R.uniform(150, 210), scale=1.4)
        if FERNS[0] - 80 < s < FERNS[1] and k % 2 == 0: tree(s + 2, -1, R.uniform(8, 13), ('sarro0', 'sarro1')[k % 4 // 2], R.uniform(.9, 1.2))
        s += R.uniform(8, 13); k += 1
    # the pool under the waterfall, its boulders, the beck that slips under the road
    stand('rj_poco', 12205, 17.5, foot=False)
    for s, sd, l, k, sc in ((11050, 1, 9.5, 0, .9), (11900, 1, 9, 2, 1.2), (11960, -1, 9, 0, .8), (12186, 1, 8.4, 1, .8), (12222, 1, 8.6, 0, .9), (12700, 1, 10, 2, 1.3), (13050, 1, 9.5, 1, 1.0), (13800, 1, 9.5, 2, 1.2)): stand(f'rj_rocha{k}', s, sd * l, turn=R.randrange(360), foot=False, scale=sc, up=-.5 * sc)
    for s, sd in ((WOODS + 45, 1), (OPEN - 30, -1)): stand('rj_placa', s, sd * 6.4)
    # the finds: monkeys on the wall, a toucan over the road, a kite in a palm by the sea
    for i in range(5): stand('rj_mico', 13583 + i * 2.3, -5.35, turn=R.uniform(-65, 25), up=.95, scale=2.3)
    stand("rj_tucano", 12460, 4.6, turn=0, up=3.3, foot=False, scale=2.5); stand('rj_pipa', 3385, -12.4, turn=90, up=6.6, foot=False, scale=2.8)
    g = S['mountainRoad']['guardwalls'][0]; S['mountainRoad']['guardwalls'] = [{**g, 'fromM': a, 'toM': b, 'dropM': d, 'footRock': True, 'minRunM': 16} for a, b, d in ((11162, 11590, 1.9), (11590, 11880, 3.2), (11880, 14760, 1.9))]      # (its foot dark like the bank, and it goes on where the slope is gentler)
    S['streams'] = []; V['forestDensity'] = 1.25; V['windows'] = {**V['windows'], 'everyM': 99999, 'at': VIEWS}
    # the map's houses that would stand in the forest or before its views
    S['places']['none'] = [[-22.965323, -43.218364, 9]] + [[*M.spot(s, l), 26] for s in range(10986, 15060, 30) for l in (-95, -55, -18, 18, 55)] + [[*M.spot(10223, -13), 4]]

