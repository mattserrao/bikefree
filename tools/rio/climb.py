"""From Horto into the Atlantic forest, in chapters: the last houses, a tunnel of bamboo, wet rock and a spring, tree ferns in the mist, the open bends."""
from . import BAMBOO, FERNS, HORTO, OPEN, SPRING, VISTA, WOODS


def apply(S, api):
    M, END, R, stand = api['M'], api['END'], api['R'], api['stand']; V = S['vegetation']; Z = V['zones']
    # what grows by height: the town's, the foot of the hill, the wet belt, the ridge
    foot = {'guamo': .34, 'mango': .22, 'platano': .12, 'yarumo': .18, 'palma': .14}; wet = {'roble': .34, 'guamo': .26, 'sarro': .20, 'yarumo': .14, 'encenillo': .06}; high = {'roble': .32, 'guamo': .28, 'yarumo': .18, 'guayacan': .10, 'sarro': .12}; town = {'almendro': .5, 'mango': .3, 'cocotero': .2}
    Z.update(bands=[{'maxM': 24, 'mix': town}, {'maxM': 150, 'mix': foot}, {'maxM': 330, 'mix': wet}, {'mix': high}], town=town); mix = {**town, **foot, **wet, **high}; Z['broadleaf'] = Z['conifer'] = Z['alpine'] = mix
    Z['roles'].update(giants='|'.join(mix), broadCrowns='roble|guamo|mango', snag=['guamo0', 'roble0'], regrowth=['platano0', 'sarro0'])
    tree = lambda s, sd, l, sp, k=1.0: S['treeRows'].append({'fromM': round(s, 1), 'toM': round(s + .5, 1), 'lateralM': round(l, 1), 'everyM': 5, 'species': [sp], 'sides': 'right' if sd > 0 else 'left', 'scale': round(k, 2)})
    # the bamboo tunnel: clumps on both sides leaning over the road until they meet
    s, k = BAMBOO[0], 0
    while s < BAMBOO[1]: sd = 1 if k % 2 else -1; stand(f'rj_bambu{k % 3}', s, sd * R.uniform(6.2, 7.4), turn=R.uniform(-14, 14), foot=False); s += R.uniform(4.2, 6.0); k += 1
    # tree ferns close to the road, big leaves at the bank's foot
    s, k = FERNS[0], 0
    while s < FERNS[1]: tree(s, 1 if k % 2 else -1, 7.6 + R.uniform(0, 3), 'sarro0' if k % 3 else 'sarro1', R.uniform(.75, 1.1)); s += R.uniform(9, 16); k += 1
    s, k = WOODS + 20, 0
    while s < VISTA - 60:
        if not BAMBOO[0] - 8 < s < BAMBOO[1] + 8: stand('rj_heliconia', s, (1 if k % 3 else -1) * R.uniform(6.6, 7.8), turn=R.randrange(360))
        s += R.uniform(17, 34); k += 1
    stand('rj_bica', SPRING, 6.6, foot=False)
    for s, sd, l, k, sc in ((11050, 1, 9, 0, .9), (11680, 1, 9.5, 1, 1.1), (11900, 1, 9, 2, 1.2), (11960, -1, 9, 0, .8), (12180, 1, 10, 1, 1.4), (12330, 1, 9, 0, 1.0), (12700, 1, 10, 2, 1.3), (13050, 1, 9.5, 1, 1.0), (13420, 1, 10, 0, 1.4), (13800, 1, 9.5, 2, 1.2), (14150, 1, 10, 1, 1.5), (14500, 1, 9.5, 0, 1.1)): stand(f'rj_rocha{k}', s, sd * l, turn=R.randrange(360), foot=False, scale=sc, up=-.5 * sc)
    for s, sd in ((WOODS + 45, 1), (OPEN - 30, -1)): stand('rj_placa', s, sd * 6.4)
    # the finds: monkeys on the wall, a toucan over the road, a kite in a palm by the sea
    for i in range(5): stand('rj_mico', 13585 + i * 1.7, -5.05, turn=180 + R.uniform(-60, 60), up=.75)
    stand('rj_tucano', 12460, 4.9, turn=0, up=3.6, foot=False); stand('rj_pipa', 3385, -16.2, turn=180, up=9.5, foot=False)
    S['streams'] = []; V['windows'] = {**V['windows'], 'everyM': 620, 'lengthM': 120, 'keep': .1, 'at': [13760, 14080, 14420, 14700]}
