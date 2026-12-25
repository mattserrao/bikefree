"""What stands beside the road, from Hof's turf church to the café at the finish: houses, fences, bridges, rocks, boards, boats, and what of it is meant to be found."""
import math, random
from jokulsarlon import plan, way as W
from jokulsarlon.squeeze import ll
from jokulsarlon.ice import CAVE, ROLL

STIGA, HRUTA, FJALLSA = (2528, 2592), (8944, 9016), (10536, 10584)      # the river bridges, by the ride's metres
SVARTA = (4180, 4200)
LAG = (18416, 18534)      # the lagoon's

TURN = -33      # how far the black fall's wall is turned from the road, towards the rider who comes
ROWS = ((8.6, 11), (13, 12), (19, 14), (27, 17), (38, 22), (54, 30))
LUPINS = [(13220, 14680, 'left', ROWS), (13220, 14680, 'right', ROWS), (4240, 4460, 'right', ROWS[:4]), (3960, 4170, 'left', ROWS[:3])]
GATE = [(m, s, l, k, r) for m, s, l, k, r in ((8588, 'left', 24, .75, -14), (8606, 'right', 25, .8, 16), (8618, 'left', 18, 1.15, -6), (8636, 'right', 19, 1.2, 8), (8645, 'left', 16.5, 1.45, 0), (8662, 'right', 17, 1.5, -4), (8674, 'left', 17, 1.35, 6), (8690, 'right', 18, 1.25, -8), (8702, 'left', 20, 1.0, 12), (8716, 'right', 23, .85, -16))]      # Dverghamrar, the dwarfs' cliffs: the road goes between two walls of basalt


def apply(S, api):
    put, at, along, END, R, IS, FJA = (api[k] for k in ('put', 'at', 'along', 'END', 'R', 'IS', 'FJA')); P = S['place']; S['kits'] = ['models/nextregions/island.json', 'models/island/land.json']; S['placeReachM'] = {'is_hengibru': 6000, 'is_torfkirkja': 1500, 'is_torfbaer': 1500, 'is_klettur': 2200, 'is_kletturb': 2200, 'is_bru': 900, 'is_stolpi': 900}
    # bridges
    deck = lambda a, b, n: [{**put('is_bru', round(a + (b - a) * (k + .5) / n, 2), 'right', 0, facing='along', overRoad=True, clearM=0), 'rot': 90, 'lean': True, 'roadYM': 0} for k in range(n)]; pier = lambda *M: [{**put('is_stolpi', m, 'right', 0, facing='along', overRoad=True, clearM=0), 'rot': 90, 'roadYM': 0} for m in M]
    for a, b in (STIGA, HRUTA, FJALLSA, SVARTA): P += deck(a, b, round((b - a) / 4)) + pier(*[a + (b - a) * k / 3 for k in ((1, 2) if b - a > 50 else (1.5,) if b - a > 30 else ())])
    P.append({**put('is_hengibru', sum(LAG) / 2, 'right', 0, facing='along', overRoad=True, clearM=0), 'roadYM': 0})
    S['bridges'] = [{'fromM': a, 'toM': b, 'name': n, 'style': 'placed', 'halfM': 5} for (a, b), n in ((STIGA, 'Stigá'), (HRUTA, 'Hrútá'), (FJALLSA, 'Fjallsá'), (SVARTA, 'Svartá'), (LAG, 'Jökulsá'))]
    # Hof: a village street, the turf church and the turf farm across from the mountain, hay
    S['homes']['villages'] = []; S['homes']['place'] = [{'asset': a, 'atM': m, 'side': s, 'offM': o} for a, m, s, o in (('ih_hus', 235, 'left', 20), ('ih_tvilyft', 292, 'left', 24), ('ih_hus', 262, 'right', 22), ('ih_sumarhus', 330, 'right', 21), ('ih_tvilyft', 372, 'right', 26), ('ih_fjos', 640, 'right', 46), ('ih_skemma', 700, 'right', 40),
        ('ih_fjos', 1360, 'left', 60), ('ih_hus', 1420, 'left', 42), ('ih_fjos', 4010, 'right', 44), ('ih_hus', 4075, 'right', 28), ('ih_fjos', 8262, 'left', 46), ('ih_hus', 8318, 'left', 27), ('ih_skemma', 8372, 'left', 42))]
    S['homes']['fields'] = [{'fromM': a, 'toM': b, 'side': s, 'offM': [14, 90], 'asset': ['fm_rullur']} for a, b, s in ((560, 900, 'right'), (1220, 1700, 'right'), (1300, 1620, 'left'), (3880, 4130, 'right'))]
    P += [put('is_torfkirkja', 470, 'left', 25, clearM=9, keep=True), put('is_torfbaer', 905, 'left', 30, clearM=14, keep=True), put('is_hlada', 962, 'left', 26, clearM=7, keep=True), put('is_hlada', 1010, 'left', 31, clearM=7, keep=True, rot=-14)]
    # the foot of the mountains: what the old surf left standing, a fold, cairns that marked the way over the sands
    P += [put(a, m, s, l, scale=k, rot=r, clearM=6, keep=True) for a, m, s, l, k, r in (('is_klettur', 3180, 'left', 34, 1.5, 0), ('is_kletturb', 3225, 'left', 62, 1.9, 60), ('is_kletturb', 3300, 'right', 40, 1.1, 120), ('is_klettur', 3420, 'left', 27, .9, 200), ('is_klettur', 4620, 'left', 44, 1.4, 150), ('is_kletturb', 4700, 'left', 24, .8, 20),
        ('is_klettur', 7240, 'left', 52, 1.7, 240), ('is_kletturb', 13560, 'right', 38, 1.1, 90), ('is_klettur', 14760, 'left', 34, .9, 300))]
    P += at('il_rett', (3700, 'left', 34), clear=12) + at('is_steinmann', (2920, 'right', 9), (4440, 'left', 9), (7200, 'right', 10), (9880, 'left', 10), (13760, 'left', 9), (14600, 'right', 9), (15820, 'right', 9), clear=2)
    # the black fall, its basalt, its water; more basalt by the road before and after it
    la, lo = ll(*plan.FALL['at']); bear = math.degrees(math.atan2(*plan.FALL['look'])) % 360; P.append(put('is_svartifoss', 4250, 'left', 96, rot=TURN, clearM=0, keep=True, unlessBuilt=0)); S['placeReachM'].update(is_svartifoss=5000, is_studlar=1500)
    S['veilFalls'] = [{'at': [round(float(la), 6), round(float(lo), 6)], 'bearing': round(bear, 1), 'sheets': [[0, 27.5, 2.5, 3.6, -6.9, -3.6], [-3.9, 27.2, .3, .7, -6.6, -4.8], [4.8, 27.1, .45, .9, -6.4, -4.4], [7.4, 26.8, .2, .5, -5.8, -4.4]], 'spray': 1}]
    P += [put('is_studlar', m, s, l, scale=k, rot=r, clearM=0, keep=True) for m, s, l, k, r in ((3930, 'left', 21, .8, -8), (4470, 'left', 24, 1., 6), (4502, 'left', 27, .7, 14), (4870, 'right', 20, .7, -10), (7090, 'left', 22, .85, 0), (2870, 'right', 21, .8, 6), *GATE, (13030, 'left', 22, .75, -6))]
    P.append(put('is_flak', 9420, 'right', 40, rot=24, clearM=0, keep=True)); S['placeReachM'].update(is_flak=3000, is_steinmann=420)      # (a trawler the sands took)
    P += [put('is_grettistak_rock', m, s, l, scale=k, rot=r, clearM=0, keep=True) for m, s, l, k, r in ((2260, 'left', 24, 1.0, 20), (6640, 'right', 21, 1.25, 70), (6930, 'left', 24, 1.5, 200), (10020, 'right', 23, 1.15, 130), (10230, 'left', 21, .9, 310), (12830, 'right', 24, 1.1, 40))]; S['placeReachM'].update(is_klettur=2200, is_kletturb=2200, is_grettistak_rock=1500, is_bekkur=260, is_fani=1200)
    P += [put('is_bekkur', m, 'right', l, rot=r, clearM=1, keep=True) for m, l, r in ((18738, 13.5, 8), (18746, 12.6, -6), (18765, 13.0, 12), (18773, 14.2, -10))] + [put('is_fani', 18782, 'right', 11.5, rot=90, clearM=1, keep=True), put('is_fani', FJA - 214, 'right', 12, rot=90, clearM=1, keep=True)]
    # every traveller lays a stone here: a field of cairns on the black gravel
    rg = random.Random(785); cairns = []
    for _ in range(2500):
        if len(cairns) >= 210: break
        m, s, l = rg.uniform(7380, 8060), rg.choice(('left', 'left', 'right')), 7.4 + 30 * rg.random() ** 1.5
        if all(abs(m - q[0]) + abs(l - q[2]) * (s == q[1]) + 9 * (s != q[1]) > 3.0 for q in cairns): cairns.append((m, s, l))
    P += [put('is_steinmann', round(m, 1), s, round(l, 1), scale=round(rg.choice((.8, 1.0, 1.1, 1.3, 1.6, 2.3)), 2), rot=rg.randrange(360), clearM=1, keep=True) for m, s, l in cairns]
    # lupins: blue from the road to the foot of the hills
    for a, b, s, rows in LUPINS:
        for l, every in rows:
            m = a + rg.uniform(0, every)
            while m < b:
                if rg.random() < .9 and min(m - a, b - m) > l * rg.uniform(.2, 1.6): P.append(put('is_lupina', round(m, 1), s, round(max(8.2, l + rg.uniform(-2, 2) * l / 14), 1), scale=round(rg.uniform(.9, 1.35), 2), rot=rg.randint(-14, 14), clearM=0, lean=True, unlessBuilt=2))
                m += every
    # Fjallsárlón: a landing with boats, a hut, cars; Jökulsárlón: the wheeled boats, the café, cars on the gravel
    P += at('il_skilti', (5480, 'right', 7), (FJA - 330, 'left', 7), (16560, 'right', 7), clear=2) + [put(('is_auto', 'is_ute', 'is_bilb')[i % 3], m, s, 14.5, facing='along', rot=0 if s == 'right' else 180, clearM=2, unlessBuilt=0) for i, (m, s) in enumerate(((FJA - 96, 'right'), (FJA - 104, 'right'), (FJA + 104, 'right'), (5560, 'right'), (5568, 'right'), (18660, 'right'), (18669, 'right'), (18678, 'right'), (18690, 'right')))]
    P += [put('il_hjolabatur', m, 'right', l, facing='along', rot=r, clearM=3, keep=True) for m, l, r in ((19010, 20, 8), (19024, 24, -4), (19040, 19, 12))]
    S['homes']['place'] += [{'asset': 'ih_sumarhus', 'atM': FJA - 180, 'side': 'right', 'offM': 20}, {'asset': 'ih_sjoppa', 'atM': 18756, 'side': 'right', 'offM': 22}, {'asset': 'ih_sumarhus', 'atM': 18800, 'side': 'right', 'offM': 26}]
    # what lives on the water
    J, F = plan.LAGOON, plan.FJALLS
    S['afloat'] = [{'asset': a, 'kind': 'boat', 'atM': m, 'right': r, 'headDeg': h, 'y': y - .02, 'heaveM': .05, 'pitchDeg': .5, 'rollDeg': .6, 'everyS': 6, 'goM': g, 'phase': (m * .137) % 1, 'scale': k} for a, m, r, h, y, g, k in (
        ('is_gummibatur', FJA - 60, -62, 330, F, 16, 1.35), ('is_gummibatur', FJA + 150, -120, 250, F, 22, 1.35), ('is_gummibatur', FJA - 260, -210, 290, F, 26, 1.35), ('is_gummibatur', 17240, -150, 60, J, 30, 1.35), ('is_gummibatur', 19260, -92, 340, J, 22, 1.35),
        ('is_jaki', 17060, -47, 40, J, 0, 1.5), ('is_jakib', 17400, -52, 120, J, 0, 1.4), ('is_jaki', 18130, -44, 300, J, 0, 1.5), ('is_jakib', 18330, -34, 80, J, 0, 1.4), ('is_jaki', 18905, -46, 10, J, 0, 1.6), ('is_jakib', 19150, -52, 200, J, 0, 1.4))]
    S['afloat'] += [{'asset': 'is_selhaus', 'kind': 'surface', 'atM': m, 'right': r, 'headDeg': h, 'y': J - .1, 'everyS': e, 'upS': 6, 'deepM': .8, 'goM': 3, 'phase': p, 'scale': 1.9} for m, r, h, e, p in ((17020, -36, 100, 13, 0), (17500, -38, 160, 16, .4), (18200, -36, 190, 12, .2), (18380, -30, 150, 11, .6), (18455, -22, 120, 14, .1), (18470, 26, 330, 12, .5), (18940, -40, 60, 15, .3))]
    for b in S['boards']:
        b['front'] = True
        if b['title'] == 'Hof': b['atM'] = 205
    S['boards'] += [{**next(b for b in S['boards'] if b['kind'] == 'town'), 'atM': m, 'title': n} for m, n in ((5380, 'Kvíárjökull'), (16480, 'Jökulsárlón'))]; S['boards'].sort(key=lambda b: b['atM'])
    S['noGantryM'] = [18500, 6000, {'start': 6000}, {'start': 18500}]
    S['paving'] = [{'fromM': 0, 'toM': 200, 'reachM': 9, 'color': '#8f8a80', 'pattern': 'slab'}]
    S['finishView'] = {**{k: v for k, v in S['finishView'].items() if k != 'viewDeg'}, 'bearingDeg': 282, 'side': 'left', 'pushM': 6, 'liftM': 7, 'pitchDeg': 3}      # (over the lagoon to the ice front)
