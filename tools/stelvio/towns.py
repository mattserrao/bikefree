"""Prato at first light (a closed street of the valley's houses, lamps still on, flower boxes, a fountain and a maypole on its square), Gomagoi under its grey fort, Trafoi with the Ortler over the roofs."""
import json, os
from . import way
KIT = 'models/stelvio/street.json'; HERE = os.path.dirname(os.path.abspath(__file__))


def kit(S):
    K = S.setdefault('roadKit', {'kit': KIT, 'lie': {'sv_zaun': 4, 'sv_wimpel': 8}, 'items': []}); return K['items']
def people(S, *Q):      # (metre, side, lat [from, to], along, how many, pose, face)
    S.setdefault('roadsidePeople', []).extend({'atM': m, 'side': sd, 'lat': l, 'alongM': a, 'count': n, 'pose': p, 'face': f, 'look': {'shorts': .15 if m < 12000 else .05, 'caps': .3, 'packs': .3}} for m, sd, l, a, n, p, f in Q)


def apply(S, api):
    from old_town import old_town
    T = kit(S); it = lambda a, m, sd, lat, **o: T.append({'asset': a, 'atM': m, 'side': sd, 'lat': lat, **o})
    S['places']['none'] = S['places'].get('none', []) + json.load(open(os.path.join(HERE, 'none.json')))
    gone = ('al_flaggat', 'al_stand', 'ic_maglie', 'al_bus', 'al_brunnen', 'al_bobil'); S['place'] = [p for p in S['place'] if not (p['asset'].startswith(gone) and p.get('atM', 99999) < 12000)]
    S['place'] = [p for p in S['place'] if not (p['asset'] in ('al_bil', 'al_bilb') and not 10000 < p['atM'] < 10700)]      # (no cars left on the verge)
    old_town(S, [(58, 760), (6440, 6640), (10130, 10436)], region='tirol', seed=48, sun=(0, 0), baked='', colours={}, light=False, lit=.55, litBy='lamps', dressed=True, thinShadow=True, without=['vespa', 'limoni'], wear=.03)
    A, B, C = S['oldTown']['stretches']; C.update(sides=['right'], gaps=[[10290, 10302, 'right']]); A.update(gaps=[[322, 372, 'left'], [520, 532, 'right'], [614, 628, 'left']], walkM=2.9); B.update(gaps=[[6500, 6512, 'left']]); S['oldTown']['strings'] = []
    S['andenes']['zones'] = []; S['paving'] = [q for q in S['paving'] if not (q['fromM'] < 58 or 760 <= q['fromM'] < 7000 and q['fromM'] != 6440)]
    S['paving'] = [q for q in S['paving'] if q['toM'] <= 760 or q['fromM'] >= 760] + [{'fromM': 0, 'toM': 60, 'reachM': 9, 'color': '#a49d90', 'pattern': 'slab'}]; S['raceDay']['cheers'] = ['DAI DAI DAI', 'HOPP HOPP', 'VAI!', 'STELVIO', 'SU SU SU']; S['paving'].sort(key=lambda q: q['fromM']); S['places']['lanes'] = False      # (the map's lanes lay as pale strips across the meadows)
    [q.update(reachM=6.6, mesh=False) for q in S['paving'] if q['fromM'] == 10130]      # (one side is open meadow: the houses bring their own pavement)
    # ---- Prato
    it('sv_brunnen', 347, 'left', 14.5); it('sv_maibaum', 334, 'left', 15.5); it('sv_baecker', 362, 'left', 14, rot=-20)
    for m, sd, l in ((326, 'left', 9.5), (368, 'left', 9.5), (341, 'left', 19), (354, 'left', 19)): it('sv_trog', m, sd, l)
    for k, m in enumerate(range(74, 752, 27)):
        for sd in ('left', 'right'):
            if 318 < m < 376 and sd == 'left' or (m * 7 + (sd == 'left') * 3) % 5 == 0: continue
            it(('sv_trog', 'sv_kuebel')[k % 2], m + (9 if sd == 'left' else 0), sd, 5.9)
    for k, m in enumerate(range(66, 1000, 34)): it('sv_laterne', m, ('left', 'right')[k % 2], 4.7)
    for m in (120, 262, 452, 676): it('sv_wimpel', m, 'right', 6.3, face='road', up=1.2)
    people(S, (352, 'left', [9, 13], 14, 7, 'talk', 'around'), (180, 'right', [5, 6.4], 6, 3, 'mixed', 'road'), (436, 'left', [5, 6.4], 6, 4, 'cheer', 'road'), (590, 'right', [5, 6.4], 6, 3, 'talk', 'around'), (720, 'left', [5, 6.4], 6, 4, 'cheer', 'road'))
    # the way out: gardens, fences, fruit trees in flower, houses that stand free
    H = S.setdefault('homes', {'set': 'dolomites', 'map': True, 'seed': 774}); H['villages'] = [{'fromM': 790, 'toM': 1240, 'setbackM': 8, 'houses': ['dl_casa', 'dl_stube', 'dl_maso', 'dl_casa']}, {'fromM': 6240, 'toM': 6400, 'setbackM': 8, 'houses': ['dl_stube', 'dl_casa']}, {'fromM': 6690, 'toM': 6860, 'setbackM': 8, 'houses': ['dl_casa', 'dl_maso']}, {'fromM': 9890, 'toM': 10060, 'setbackM': 8, 'houses': ['dl_stube', 'dl_casa', 'dl_maso']}]; H.update(wear=0, dressed=True); H['place'] = [{'asset': 'dl_hotel', 'atM': 10410, 'side': 'left', 'offM': 15}, {'asset': 'dl_casa', 'atM': 9660, 'side': 'right', 'offM': 15}]
    fence = lambda a, b, sd, l: [it('sv_zaun', m + 2, sd, l, foot=False) for m in range(a, b - 3, 4)]
    for a, b, sd, l in ((790, 1130, 'left', 5.8), (800, 1010, 'right', 5.8), (1330, 1500, 'left', 5.6), (2010, 2230, 'left', 5.6), (2960, 3240, 'left', 5.6), (4980, 5160, 'right', 5.6), (6700, 6830, 'right', 5.6), (7240, 7480, 'right', 5.6), (8560, 8790, 'left', 5.6), (9150, 9420, 'left', 5.6), (9560, 9640, 'left', 5.6), (11080, 11200, 'right', 5.6)): fence(a, b, sd, l)
    S['place'] = [p for p in S['place'] if p['asset'] != 'al_zaun']
    for m, sd in ((806, 'right'), (880, 'left'), (952, 'right'), (1040, 'left')): it('sv_trog', m, sd, 5.0)
    # ---- Gomagoi: the fort is its sight
    for m, sd, l in ((6456, 'left', 5.9), (6490, 'right', 5.9), (6530, 'left', 5.9), (6566, 'right', 5.9), (6604, 'left', 5.9)): it('sv_trog', m, sd, l)
    for k, m in enumerate(range(6330, 6660, 36)): it('sv_laterne', m, ('left', 'right')[k % 2], 4.8)
    it('sv_brunnen', 6660, 'left', 9.5); people(S, (6420, 'left', [5, 6.4], 8, 5, 'cheer', 'road'), (6556, 'right', [5, 6.4], 6, 4, 'cheer', 'road'))
    # ---- Trafoi
    for k, m in enumerate(range(10050, 10540, 34)): it('sv_laterne', m, ('left', 'right')[k % 2], 4.9)
    for k, m in enumerate(range(10066, 10530, 38)): it(('sv_trog', 'sv_kuebel')[k % 2], m, ('left', 'right')[k // 2 % 2], 5.6)
    it('sv_brunnen', 10396, 'right', 8.6); it('sv_maibaum', 10020, 'right', 11)
    for m in range(10126, 10370, 4): it('sv_zaun', m, 'left', 5.7, foot=False)
    for m in (10110, 10220, 10440): it('sv_wimpel', m, 'right', 6.2, up=1.2)
    people(S, (10040, 'right', [5.2, 7], 8, 6, 'cheer', 'road'), (10180, 'left', [5.2, 6.6], 8, 5, 'cheer', 'road'))
