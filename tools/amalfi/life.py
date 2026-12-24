"""What moves and what shines: sails and the ferry on the gulf, the lights that come on along the coast as the ride climbs to Ravello, the garden at the finish, the words."""
import json, math, os
import numpy as np
from . import way as W, towns
from .coast import HERE


FIN_M = 23180
def lights():
    """Windows of the three towns and lamps along the shore road, as seen from Ravello: [lat, lon, m over the ground]."""
    R = np.random.default_rng(21); out = []; T, _ = towns.chosen()
    for name, k in (('amalfi', 2), ('ravello', 3)):
        la0, lo0, put = T[name]
        for i, x, z, turn, w, d in put:
            if W.near(la0 - z / W.R, lo0 + x / W.KX)[0][0] < 130 or W.off(la0 - z / W.R, lo0 + x / W.KX, FIN_M)[0] < 750: continue      # (next to the road a lamp on a wall is not a point of light)
            for _ in range(k): out.append([round(la0 - (z + R.uniform(-.5, .5) * d) / W.R, 6), round(lo0 + (x + R.uniform(-.5, .5) * w) / W.KX, 6), round(R.uniform(3, 12), 1)])
    from citylib.grid_edit import Grid; from . import ground; h = ground.sampler(Grid(os.path.join(towns.ROOT, ground.GRID))); n = 0      # (the towns round the next bay, thickest by the water)
    for la1, lo1, r, k in ((40.6500, 14.6275, 420, 150), (40.6490, 14.6405, 520, 170), (40.6440, 14.6200, 380, 60), (40.6420, 14.6560, 700, 60)):
        for _ in range(4000):
            if n >= k: break
            a, d = R.uniform(0, 6.283), r * R.random() ** .7; la, lo = la1 + math.cos(a) * d / W.R, lo1 + math.sin(a) * d / W.KX; z = h(la, lo)
            if 2 < z < 130 and R.random() < 1.1 - z / 140: out.append([round(la, 6), round(lo, 6), round(R.uniform(3, 9), 1)]); n += 1
        n = 0
    return out + [[*[round(v, 6) for v in W.at(m, 5)], 5] for m in range(16300, 19300, 60)]


def apply(S, api):
    put, pinned, FIN, END = api['put'], api['pinned'], api['FIN'], api['END']; P = S['place']
    S['life'] = {**S['life'], 'movers': [{'kind': 'boats', 'kit': 'mv_sailboat', 'label': 'sails off the coast', 'center': {'atM': m, 'side': 1, 'lateralM': l}, 'count': n, 'r': [90, 330], 'when': 'day'} for m, l, n in ((900, 520, 4), (4300, 620, 4), (8300, 560, 4), (13300, 640, 4), (16500, 560, 5))]}
    p = os.path.join(HERE, 'lights.json')
    if not os.environ.get('BIKEFREE_OFFLINE') or not os.path.exists(p): json.dump(lights(), open(p, 'w'), separators=(',', ':'))
    S['coastLights'] = {'fromM': 20400, 'fullM': 22900, 'points': json.load(open(p)), 'sizeM': 2.6, 'k': 2.6}
    for q in S['raceDay']['crowd']: q['perM'] = {1.2: .82, .8: .72}.get(q['perM'], q['perM'])      # (as full to the eye, a third fewer: the heaviest thing at the finish)
    S['oldTown'].update(thinShadow=True)
    S['raceDay']['kmToGo'] = [10, 4, 3, 2]      # (the arch for 5 km stood with one leg in the hairpin below it)
    S['niches'] = [{'atM': q['atM'], 'side': q['side'], 'halfM': 12.6, 'deepM': 21.5} for q in P if q['asset'].startswith('am_villa')] + [{'atM': m, 'side': 'left', 'halfM': 6.4, 'deepM': 17} for m in S.pop('bars')] + [{'atM': a + 6 * (k - 1), 'side': sd, 'halfM': 6 * k + .8, 'deepM': 17.5} for a, k, sd in [q for q in S['fasce'] if len(q) == 3]] + [{'atM': 22666, 'side': q[2], 'halfM': 59, 'deepM': 7.6} for q in S.pop('fasce') if len(q) == 4]
    S['oldTown']['stretches'][-1]['gaps'] = [[23008, 23062, 'left']]      # (open towards the gulf at the finish)
    S['cables'] = {**(S.get('cables') or {}), 'power': False}      # (a power line hung across the fjord like a black bar)
    # the finish looks over Ravello's garden to the gulf: the terrace stands below the last houses, a wedding on it
    v, br = towns.VIEW; at = lambda d, a=0.: (lambda la, lo, t: (round(la + math.cos(t) * d / W.R, 7), round(lo + math.sin(t) * d / W.KX, 7)))(*W.at(v), math.radians(br + a)); floor = round(W.ele(v) - 7, 1)
    P += [pinned('am_rufolo', *at(99, -6), br, yAbs=floor, keep=True), pinned('am_sposi', *at(95.5, -6), br + 180, yAbs=floor + .05, keep=True)]; S['placeReachM'] = {**S['placeReachM'], 'am_rufolo': 2500}
    S['finishView'].update(bearingDeg=br, liftM=17, pitchDeg=-10, pushM=40)
    S['weather'] = {**S['weather'], 'labels': {'clear': 'Gold, then sunset over the gulf', 'clouds': 'Clouds off the sea', 'rain': 'A wet classic'}}
    S['description'] = 'The coast road that hangs over the sea, ridden into the evening. Out of Positano’s stacked pastel houses, along the cliffs past Praiano and its watchtowers, over the bridge of the Fiordo di Furore while the divers leap, and down into Amalfi under its cathedral. Then the climb: through Atrani’s one square and up the valley in lemon terraces to Ravello, as the sun goes down and the lights come on along the gulf.'
