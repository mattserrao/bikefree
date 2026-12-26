"""Luz-Saint-Sauveur under its slates, the Templars' walled church beside the street, Sainte-Marie's castle on its hill; Barèges, one tight street with its baths. Houses wall to wall, stone pavements, market stalls, flowers, tables."""
import json, math, os
import numpy as np
from . import plan, way
KIT = 'models/tourmalet/street.json'; WIDTH = (8.6, 7.4, 9.4, 7.6, 8.8, 8.2, 8.0, 9.0, 8.0, 7.8, 9.6); F = 8.3


def kit(S): return S.setdefault('roadKit', {'kit': KIT, 'walls': True, 'lie': {'tm_muret': 4, 'tm_parapet': 4, 'tm_paravalanche': 22, 'tm_ratelier': 16, 'sv_wimpel': 8}, 'shadow': {'none': ['tm_trottoir', 'sv_kuebel']}, 'items': []})['items']
def adder(S):
    T = kit(S); return lambda a, m, sd, lat, **o: T.append({'asset': a, 'atM': round(float(m), 2), 'side': sd, 'lat': round(float(lat), 1), **o})
def people(S, *Q):      # (metre, side, lat [from, to], along, how many, pose, face)
    S.setdefault('roadsidePeople', []).extend({'atM': m, 'side': sd, 'lat': l, 'alongM': a, 'count': n, 'pose': p, 'face': f, **({'roadYM': .125} if m < 470 or 6930 < m < 7470 else {}), 'look': {'shorts': .6, 'caps': .5, 'packs': .35 if m > 9000 else .05}} for m, sd, l, a, n, p, f in Q)
def wall(it, a, b, sd, l): [it('tm_muret', m + 2, sd, l, foot=False) for m in range(int(a), int(b) - 3, 4)]
def on(m, sd, lat, width):      # the metre at which `width` metres of front, lat from the road's middle, are used up
    sg = 1 if sd == 'right' else -1; p = plan.xy(*way.at(m, sg * lat)); d = 0; m0 = m
    while d < width and m < m0 + 60: m += .04; q = plan.xy(*way.at(m, sg * lat)); d += math.hypot(q[0] - p[0], q[1] - p[1]); p = q
    return m


def flat(it, a, m, sd, lat, up=0., **o): it(a, m, sd, lat, foot=False, y=round(way.h(m) + up, 3), lean=round((way.h(m + 3) - way.h(m - 3)) / 6 * (1 if sd == 'right' else -1), 4), **o)
def row(it, a, b, sd, k, gaps=()):
    """houses wall to wall from metre a to b; gaps: [(from, to)] left open"""
    m = a; doors = []
    while m < b - 7:
        g = next((q for q in gaps if q[0] - 8 < m < q[1]), None)
        if g: m = g[1]; continue
        c = (k * 4 + k // 11) % 11; e = on(m, sd, F, WIDTH[c] + .03); it(f'tm_maison{c}', (m + e) / 2, sd, F, foot=False, y=round(way.h((m + e) / 2) + .02, 3)); doors.append(((m + e) / 2, c)); m = e; k += 1
    return doors
def pavement(it, a, b, sd, lat=6.05):      # each slab on the chord between its own two ends, in height too
    m = a
    while m < b: e = on(m, sd, lat, 3.5); it('tm_trottoir', (m + e) / 2, sd, lat, foot=False, y=round((way.h(m) + way.h(e)) / 2, 3), lean=round((way.h(e) - way.h(m)) / 3.5 * (1 if sd == 'right' else -1), 4)); m = e


CHURCH, SQUARE, BATHS = (250, 300), (120, 146), (7296, 7336)


def apply(S, api):
    it = adder(S)
    for k in ('oldTown', 'andenes', 'treeRows'): S.pop(k, None)
    S['places']['none'] = json.load(open(os.path.join(way.HERE, 'none.json'))); S['places']['lanes'] = False; S['keepClear'] = True; S['paving'] = [{'fromM': a, 'toM': b, 'reachM': 8.4, 'color': '#a09a8d', 'pattern': 'plain', 'mesh': False, 'town': False} for a, b in ((0, 470), (6930, 7470))]; S['homes'].update(wear=0, slate=True)
    L = row(it, 6, 470, 'left', 0, [CHURCH, (176, 190), (398, 412)]); R = row(it, 98, 470, 'right', 3, [SQUARE, (322, 338)]); it('tm_eglise', sum(CHURCH) / 2, 'left', 12.5, foot=False, y=round(way.h(275), 2))
    for sd, a, b in (('left', 4, 470), ('right', 98, 470), ('left', 6930, 7470), ('right', 6930, 7470)): pavement(it, a, b, sd)
    for a, b in ((8, 466), (6934, 7466)):      # round slabs close the pavement where the street turns within a few metres
        for m in range(a, b, 2):
            if abs((way.head(m + 3) - way.head(m - 3) + 180) % 360 - 180) > 9: [it('tm_dalle', m, sd, l, foot=False, y=round(way.h(m), 3)) for sd in ('left', 'right') if sd == 'left' or m > 98 for l in (6.08, 7.4)]
    B = row(it, 6936, 7466, 'left', 1, [(7060, 7092), (7380, 7396)]); C = row(it, 6936, 7466, 'right', 5, [BATHS, (7366, 7394)]); it('tm_thermes', sum(BATHS) / 2, 'right', 12, foot=False, y=round(way.h(7316), 2))
    [pavement(it, a, b, sd, l) for a, b, sd, n in ((*SQUARE, 'right', 5), (7060, 7092, 'left', 4), (BATHS[0], BATHS[1], 'right', 1), (CHURCH[0], CHURCH[1], 'left', 1)) for l in [6.05 + 4.68 * (i + 1) for i in range(n)]]
    # the squares: a fountain, stalls, tables
    it('sv_brunnen', 133, 'right', 14, y=round(way.h(133) + .1, 2)); [it('tm_buvette', m, 'right', l, rot=r, y=round(way.h(m) + .1, 2)) for m, l, r in ((123, 11.5, 4), (142, 11.5, -5), (127, 21, 12), (140, 22, -9))]; [it('sv_tisch', m, sd, l, rot=30 * i, y=round(way.h(m) + .1, 2)) for i, (m, sd, l) in enumerate(((131, 'right', 19), (136, 'right', 20), (7066, 'left', 11), (7072, 'left', 14), (7079, 'left', 11.5), (7085, 'left', 14.5), (7302, 'right', 9.6), (7330, 'right', 9.6)))]; it('sv_brunnen', 7074, 'left', 19, y=round(way.h(7074) + .1, 2))
    row_ = row(it, 116, 150, 'right', 6) if False else None
    for k, (m, c) in enumerate([*[(m, 'left') for m, _ in L], *[(m, 'right') for m, _ in R], *[(m, 'left') for m, _ in B], *[(m, 'right') for m, _ in C]]):
        if k % 2 == 0: it('sv_trog', m + 1.5, c, 7.75, y=round(way.h(m + 1.5) + .1, 2), foot=False)
        if k % 5 == 3 and not (m < 200 or 7110 < m < 7350): it('sv_tisch', m - 2, c, 6.9, y=round(way.h(m - 2) + .1, 2), rot=40 * k)
    [it('sv_wimpel', m, sd, 7.2, y=round(way.h(m) + .1, 2)) for m, sd in ((210, 'left'), (330, 'right'), (420, 'left'), (6950, 'right'), (7120, 'left'), (7250, 'right'), (7430, 'left'))]
    people(S, (133, 'right', [9.5, 20], 16, 12, 'talk', 'around'), (275, 'left', [7, 11], 24, 9, 'mixed', 'road'), (360, 'left', [5.6, 7.4], 26, 9, 'cheer', 'road'), (410, 'right', [5.6, 7.4], 26, 8, 'mixed', 'road'), (6990, 'left', [5.6, 7.4], 30, 9, 'cheer', 'road'), (7074, 'left', [9, 16], 18, 11, 'talk', 'around'), (7316, 'right', [6, 11], 26, 13, 'mixed', 'road'), (7420, 'left', [5.6, 7.4], 30, 9, 'talk', 'around'), (7040, 'right', [5.6, 7.4], 30, 8, 'mixed', 'road'))
    [it('sv_trog', m, sd, l, y=round(way.h(m) + .1, 2), foot=False, rot=90) for m in (468, 6932, 7468) for sd in ('left', 'right') for l in (5.2, 7.4)]
    # the castle on its hill (ground.py raises it), orchards and garden walls between the town and Esterre
    x, y, z = plan.CASTLE; r = way.row(1000); S['roadKit']['items'].append({'asset': 'tm_chateau', 'atM': 1000, 'side': 'left', 'lat': 100, 'll': list(plan.ll(x, y)), 'yaw': plan.CASTLE_YAW, 'y': z, 'foot': False})
    wall(it, 484, 640, 'left', 6.6); wall(it, 484, 700, 'right', 6.6); wall(it, 760, 900, 'left', 6.6); it('tm_ferme', 930, 'right', 16)
    S['treeRows'] = [{'fromM': a, 'toM': b, 'everyM': 12, 'lateralM': 10, 'latToM': 26, 'sides': sd, 'species': ['oak0', 'ash0'], 'scale': .5, 'gap': .15, 'note': 'orchards behind the garden walls'} for a, b, sd in ((490, 720, 'both'), (770, 890, 'left'))]
