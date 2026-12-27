"""The stone that holds the bends up: under every leg a wall of pale granite in courses, level with the road, and on it the old guard stones in place of a parapet, so that the staircase reads as twenty-four lines one above another."""
import math
import numpy as np
from . import plan, way
from .ground import hill
from .things import item
STEP, FLOAT, MESH = 'verge-step', 'road-floating', 'mesh-coarse'
A, B = 7612, 10700; T = [m for m in way.BENDS if plan.STACK[0] < m < plan.STACK[1]]
turn = lambda m: (way.head(m + 14) - way.head(m - 14) + 540) % 360 - 180


def fall(m): return 'left' if hill(m) > 0 else 'right'
def uphill_runs(side):      # where the mountain is on this side: no wall there
    out = []
    for m in range(A, B, 5):
        if fall(m) != side and not (side == 'right' and m > 10600) and min(abs(m - q) for q in T) > 26:
            if out and m - out[-1][1] <= 5: out[-1][1] = m
            else: out.append([m, m])
    return [[p - 4, q + 4] for p, q in out if q - p > 12]


def tips(side): return [[m - 8, m + 8] for m in T if ('right' if turn(m) > 0 else 'left') == side]      # round the inside of a bend's tip it would fold up on itself
def legs(): return [(A, B)]      # (one piece, the bends' tips too: cut there, the land stood up as a ridge before the wall's corner)


def apply(S, api):
    W = {'color': '#77736a', 'cope': '#dcd8cc', 'offM': 4.35, 'parapetM': .16, 'thickM': .62, 'leanM': .16, 'verge': '#8d8a80', 'maxM': 16, 'pierM': 0, 'minDropM': 1.1, 'coursesM': .62, 'blunt': True, 'leastM': 20}
    S['terraceWalls'] = [{'fromM': A, 'toM': B, **W, 'side': sd, 'gaps': sorted(uphill_runs(sd) + tips(sd))} for sd in ('left', 'right')]
    S['qcAccept'] = S['qcAccept'] + [{'check': c, 'fromM': a, 'toM': b, 'why': 'the road is cut into the hill: a bank of bare granite well clear of the shoulder (looked at from the saddle)'} for a, b in ((2230, 2300), (2630, 2690), (3750, 3820)) for c in ('verge-wall', MESH)]
    S['groundMesh'].update(abreast=True, wallFeet=True, easeM=[5.4, 22], terraces=[[a, b] for a, b in legs()])
    S['qcAccept'] += [{'check': c, 'fromM': A - 20, 'toM': B + 20, 'why': 'the outer edge of a leg stands on a coped wall (scene "terraceWalls"): the land drops right behind it (looked at from above, from below and from the saddle: no gap, nothing through the road)'} for c in (STEP, FLOAT, MESH)] + [{'check': c, 'fromM': 7560, 'toM': 10760, 'why': 'twenty-four bends of ten to eleven metres in radius, as the old road has them'} for c in ('heading-sharp', 'heading-jitter')]
    # the guard stones: on the wall, two to a rider's length and a half; none on the hill's side
    m = A + 6.
    while m < B - 4:
        sd = fall(m); inner = any(abs(m - t) < 10 and ('right' if turn(t) > 0 else 'left') == sd for t in T)
        if not inner: item(S, 'tr_paracarro', round(m, 1), sd, 4.66, face='along', y=round(way.h(m) + .12, 2), foot=False, rot=0)
        m += 4.6
    for a, b, sd in ((7090, 7600, None), (10712, 11740, None)):
        m = float(a)
        while m < b: s = sd or way.downhill(m); item(S, 'tr_paracarro', round(m, 1), s, 4.75, face='along', up=-.10, foot=False); m += 7.4
