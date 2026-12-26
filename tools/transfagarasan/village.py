"""Cârțișoara: a Saxon street, long low houses with their gables to it, high gates between them, a walled church; a strip of grass with fruit trees and benches before the doors."""
import json, math, os
from . import plan, way
KIT = 'models/transfagarasan/street.json'


def kit(S): return S.setdefault('roadKit', {'kit': KIT, 'walls': True, 'lie': {'tf_gard': 4, 'tf_nuiele': 4, 'tf_tarc': 4, 'tf_trotuar': 7, 'tf_zid': 9, 'tf_podul': 4, 'tf_scara': 4, 'tf_trunchi': 14, 'sv_wimpel': 8}, 'shadow': {'none': ['tf_trotuar', 'tf_pod']}, 'items': []})['items']
def adder(S):
    T = kit(S); return lambda a, m, sd, lat, **o: T.append({'asset': a, 'atM': round(m, 1), 'side': sd, 'lat': round(lat, 1), **o})
def people(S, *Q):      # (metre, side, lat [from, to], along, how many, pose, face)
    S.setdefault('roadsidePeople', []).extend({'atM': m, 'side': sd, 'lat': l, 'alongM': a, 'count': n, 'pose': p, 'face': f, 'look': {'shorts': .05, 'caps': .3, 'packs': .3 if m > 6000 else .05}} for m, sd, l, a, n, p, f in Q)
def fence(it, a, b, sd, l, kind='tf_gard'): [it(kind, m + 2, sd, l, foot=False) for m in range(a, b - 3, 4)]


def on(m, sd, lat, width):      # the metre at which `width` metres of front, lat from the road's middle, are used up
    sg = 1 if sd == 'right' else -1; p = plan.xy(*way.at(m, sg * lat)); d = 0
    while d < width: m += .5; q = plan.xy(*way.at(m, sg * lat)); d += math.hypot(q[0] - p[0], q[1] - p[1]); p = q
    return m


CHURCH = (668, 742)      # an opening in the right-hand row
LANES = [(300, 309, 'right'), (512, 521, 'left'), (930, 939, 'right'), (1092, 1101, 'left')]


def street(it):
    A, B = plan.VILLAGE; F = 11.0; W = (8.6, 8.0, 9.0, 8.3); gates = []
    for sd in ('left', 'right'):
        m, k = A + (78 if sd == 'left' else 6), 0 if sd == 'left' else 3      # (on the left the street bends back on itself first)
        while m < B - 12:
            stop = next((b for a, b, s in [*LANES, (*CHURCH, 'right')] if s == sd and a - 13 < m < b), None)
            if stop: m = stop
            c = (k * 5 + (k // 3)) % 8; w = W[c % 4] + .1; e = on(m, sd, F, w); it(f'tf_casa{c}', (m + e) / 2, sd, F, foot=False); g = on(e, sd, F, 5.4)
            it(f'tf_poarta{(k * 3 + 1) % 4}', (e + g) / 2, sd, F + .25, foot=False); gates.append(((e + g) / 2, sd))
            if k % 3 != 1: it('tf_sura', (m + g) / 2, sd, F + 27, rot=(k * 7) % 5 - 2)
            m, k = g, k + 1
        m = A + (78 if sd == 'left' else 0)
        while m < B - 8: e = on(m, sd, 9.9, 7.0); it('tf_trotuar', (m + e) / 2, sd, 9.9, foot=False, up=.045); m = e
    return gates


def apply(S, api):
    it = adder(S); S['kits'] = ['models/newfive/romania.json']; S['place'] = [p for p in S['place'] if p['asset'] == 'ro_caruta'][:3]      # (one placed model keeps people and beasts in the scene)
    for k in ('oldTown', 'andenes'): S.pop(k, None)
    S['places']['none'] = json.load(open(os.path.join(way.HERE, 'none.json'))); S['places']['lanes'] = False; S['keepClear'] = True; S['paving'] = [q for q in S['paving'] if q['fromM'] > 2000]; S['homes'].update(wear=0)
    gates = street(it); R = S['raceDay']; crowded = lambda m: m < 200
    for k, (m, sd) in enumerate(gates):
        it('tf_pod', m + (.6 if sd == 'right' else -.6), sd, 7.4, up=.09, foot=False)
        if crowded(m): continue
        if k % 3 == 0: it('tf_banca', m + 8.5, sd, 9.0)
        if k % 5 == 2: it('tf_dovleci', m - 5.5, sd, 8.2)
        if k % 7 == 4: it('sv_kuebel', m + 4, sd, 8.8)
    it('tf_biserica', 705, 'right', 38, rot=90); m = CHURCH[0] + 1
    for a, w in (('tf_zid', 9.), ('tf_zid', 9.), ('tf_poarta0', 5.4), ('tf_zid', 9.), ('tf_zid', 9.), ('tf_zid', 9.), ('tf_zid', 9.), ('tf_zid', 9.)):      # (the ring wall, joined along the street)
        e = on(m, 'right', 14.5, w)
        if e > CHURCH[1] + 1: break
        it(a, (m + e) / 2, 'right', 14.5, foot=False); m = e
    it('tf_barza', 428, 'left', 7.2); it('tf_barza', 866, 'right', 7.3)
    S['treeRows'] = [{'fromM': a, 'toM': b, 'everyM': 17, 'lateralM': 7.6, 'sides': sd, 'species': ['oak0', 'ash0'], 'scale': .5, 'gap': .22, 'note': 'pears and walnuts before the doors'} for a, b, sd in ((212, 660, 'right'), (760, 1290, 'right'), (208, 1290, 'left'))]
    people(S, (252, 'right', [7.5, 9.5], 8, 4, 'talk', 'around'), (356, 'left', [7.5, 9.5], 6, 3, 'cheer', 'road'), (470, 'right', [7.4, 9.4], 8, 5, 'mixed', 'road'), (560, 'left', [7.5, 9.5], 6, 4, 'talk', 'around'), (704, 'right', [8, 13], 16, 12, 'cheer', 'road'), (820, 'left', [7.5, 9.5], 8, 4, 'cheer', 'road'), (980, 'right', [7.5, 9.5], 8, 4, 'talk', 'around'), (1150, 'left', [7.5, 9.5], 6, 4, 'cheer', 'road'))
    fence(it, 1300, 1420, 'left', 8.5); fence(it, 1300, 1380, 'right', 8.5)
