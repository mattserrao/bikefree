"""Race day: people where the race has always drawn them, five deep in the wood and at the crossroads; boards, names, the race's words. No real race, no sponsor."""
from . import plan
from .plan import C, CH, FIN, GATE_M, IN, SECT
FLAGS = [['v', '#22408c', '#f4f5f0', '#c8283a']] * 4 + [['h', '#f2cf1c', '#2d4a9a'], ['h', '#c8283a', '#f4f5f0'], ['v', '#2f6fc0', '#f4f5f0'], ['h', '#f2cf1c']]


def apply(S, api):
    from france_scenes import race, info, town
    m, END = api['m'], api['END']; FINM = m(FIN); s = SECT
    c = lambda a, b, per, rows, cheer, name, **o: (m(a), m(b), per, rows, cheer, name)
    A0, A1 = s['arenberg']; X0, X1 = 13640, 14900
    K = [c(6, 290, .8, 2, .7, 'Wallers-Arenberg'), c(430, 640, .7, 2, .7, 'La fosse'), c(1090, 1230, .8, 2, .7, 'Wallers-Arenberg'), c(s['haveluy'][0] + 20, s['haveluy'][0] + 260, .6, 2, .8, 'Secteur d’Haveluy'),
         c(A0 + 20, A0 + 830, 1.2, 4, .95, 'Trouée d’Arenberg'), c(A0 + 836, A0 + 1600, 1.15, 4, .95, 'Trouée d’Arenberg'), c(A0 + 1606, A1 - 40, 1.2, 4, .95, 'Trouée d’Arenberg'), c(s['mons'][0] + 20, s['mons'][0] + 310, .7, 2, .85, 'Secteur de Mons-en-Pévèle'), c(9560, 9720, .8, 2, .85, 'Mons-en-Pévèle'),
         c(11880, 12180, .7, 2, .8, 'Camphin-en-Pévèle'), c(X0, X0 + 420, 1.4, 4, .97, 'Carrefour de l’Arbre'), c(X0 + 426, X1, 1.4, 4, .97, 'Carrefour de l’Arbre'), c(s['hem'][0] + 30, s['hem'][0] + 300, .7, 2, .85, 'Secteur de Hem'), c(17000, 17190, .6, 2, .85, 'Secteur de Hem'),
         c(19660, 19722, .8, 2, .8, 'Le pont'), c(20260, 20480, .8, 2, .9, 'Roubaix'), c(20800, GATE_M - 14, 1.15, 3, .95, 'Boulevard du Vélodrome')]
    R = S['raceDay'] = race(FINM, END, K, ['PAVÉS ♥', 'LE CARREFOUR', 'PLEIN NORD', 'ROUBAIX !'], 81, kom=[])
    A = {k: m(v) for k, v in dict(a0=A0, a1=A1).items()}
    for q in R['crowd']:
        if q['name'] == 'Trouée d’Arenberg': q['barrier'] = not (m(A0 + 800) < q['fromM'] < m(A0 + 1500))
        if q['name'].startswith('Secteur') or q['name'] == 'Mons-en-Pévèle': q['barrier'] = False
    R.update(barriers=[{'fromM': 0, 'toM': m(290)}, {'fromM': A['a0'], 'toM': m(A0 + 760)}, {'fromM': m(A0 + 1640), 'toM': A['a1']}, {'fromM': m(X0), 'toM': m(X1)}, {'fromM': m(20800), 'toM': m(GATE_M - 12)}], noCrowd=[{'fromM': m(GATE_M - 10), 'toM': END}], bankM=1.0, ownArch=True, flags=FLAGS, startM=22, kmToGo=[20, 15, 10, 5, 3, 2], flammeRouge=True, helicopter=True, hats=.3, mild=True,
             cheers=['ALLEZ ALLEZ', 'VIVE LE VÉLO', 'COURAGE', 'À BLOC', 'CHAPEAU'], labels={'finish': 'ARRIVÉE', 'flamme': 'DERNIER KM', 'km': '{n} KM', 'start': 'DÉPART'},
             paint=[{'fromM': m(a), 'toM': m(b), 'perKm': 24, 'words': .85} for a, b in ((60, 420), (11600, 11900), (20820, 21500))])
    S['streetPeople'] = {'seed': 1896, 'smooth': True, 'kerbM': .5, 'zones': [{'fromM': m(a), 'toM': m(b), 'per100': n} for a, b, n in ((300, 1080, 5), (1240, 2060, 4), (11350, 11870, 7), (12190, 12950, 6), (19830, 20250, 9), (20490, 20780, 9))], 'look': {'caps': .2, 'jackets': .45, 'sleeves': .8, 'skirts': .1}}
    S['boards'] = [info(40, 'Classique des Pavés', 'Roubaix, vélodrome', '22 km · 5 secteurs'), *town(26, 'Wallers-Arenberg', m(2120)), info(m(s['haveluy'][0]) - 30, 'Secteur 5', 'Haveluy', '1 300 m · ★★★'), info(m(A0) - 60, 'Secteur 4', 'Trouée d’Arenberg', '2 400 m · ★★★★★'), info(m(s['mons'][0]) - 40, 'Secteur 3', 'Mons-en-Pévèle', '2 900 m · ★★★★★'), *town(m(11310), 'Camphin-en-Pévèle', m(12985)),
                   info(m(s['arbre'][0]) - 34, 'Secteur 2', 'Carrefour de l’Arbre', '2 100 m · ★★★★★'), info(m(s['hem'][0]) - 40, 'Secteur 1', 'Hem', '1 700 m · ★★'), *town(m(19800), 'Roubaix'), info(m(20790), 'Vélodrome', 'Arrivée', '1 300 m')]
    for b in S['boards']: b['front'] = True
