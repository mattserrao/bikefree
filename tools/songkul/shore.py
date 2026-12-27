"""The bay beside the road: a storm over its far side, camps across the road from the water, a tongue of land with yurts, horses in the shallows, a landing stage, boats drawn up."""
from . import plan, way
from .steppe import adder, herd, horses, kit, people, thing, yurt


def apply(S, api):
    it = adder(S); E = way.END; e = plan.xy(E); a, b = plan.ll(e[0] - 6500, e[1] + 12500), plan.ll(e[0] + 2300, e[1] + 12800); shore = lambda m: float(__import__('numpy').interp(m, *plan.EDGE))
    S['farStorm'] = {'from': list(a), 'to': list(b), 'keys': [[24800, 0], [26600, .85], [27800, 1], [round(E), 1]], 'groundM': plan.LEVEL, 'baseM': 1750, 'topM': 6400, 'wideM': 22000, 'bow': .3, 'shadeM': 3200}
    S['vista'] = {**S['vista'], 'clouds': {**S['vista']['clouds'], 'minM': 12000, 'maxM': 26000}}
    # across the road from the water
    for m, l, k, smoke in ((28470, 22, 'sk_boz', 1), (28488, 29, 'sk_boz2', 0), (28540, 21, 'sk_boz', 1), (28596, 24, 'sk_boz', 0), (29726, 22, 'sk_boz', 1), (29745, 29, 'sk_boz', 0), (29800, 21, 'sk_boz2', 1)): yurt(S, api, m, 'right', l, k, smoke)
    [thing(S, api, q, m, 'right', l, clearM=c) for q, m, l, c in (('sk_at', 28440, 14, 5), ('sk_dasturkon', 28512, 11, 3), ('sk_kashaa', 28650, 26, 9), ('sk_vagon', 29690, 17, 5), ('sk_dasturkon', 29768, 11, 3), ('sk_at', 29838, 14, 5))]; it('ks_kilem', 28570, 'right', 14); it('ks_kazan', 28526, 'right', 14); people(S, (28514, 'right', [9, 13], 9, 6, 'sit', 'around'), (29770, 'right', [9, 13], 9, 6, 'sit', 'around'))
    for m, q in ((28120, 1), (28320, 2), (28860, 0), (29120, 3), (29560, 1), (29960, 2), (30180, 0), (30420, 3)): it(f'ks_kesek{q}', m, 'right', 14, rot=(m * 7) % 360, up=-.8); it('ks_tash2', m + 12, 'right', 17, rot=m % 360, up=-.4)
    horses(S, 28980, 'right', 24, 12, 20, 3); horses(S, 30300, 'right', 24, 9, 15, 2)
    # in the water and at its edge
    horses(S, 28930, 'left', shore(28930) - 7, 8, 7, walk=0); horses(S, 30080, 'left', shore(30080) - 7, 7, 7, 2, walk=0)
    for m in range(28060, round(E) + 40, 26): it(f'ks_tash{(m // 26) % 3}', min(m, E - 2), 'left', shore(m) + ((m // 26) % 4) * 1.6 - 3, rot=m % 360, scale=.8 + .3 * ((m // 26) % 3))
    # reeds in stands along the edge, with open water between; geese on the bank; horses that run between road and water; boats out on the lake
    import random; R = random.Random(28)
    for a, n in ((28060, 9), (28330, 7), (28620, 10), (28860, 8), (29080, 9), (29240, 12), (29520, 8), (29800, 7), (30000, 9), (30180, 6), (30340, 9), (30560, 7), (30700, 8), (30900, 6)):
        for i in range(n): m = a + i * 5.5 + R.uniform(-2, 2); it('ks_kamysh', m, 'left', shore(m) + 7 * __import__('math').sin(m / 63.) + 4 * __import__('math').sin(m / 21. + 1) + R.uniform(-1, 4), rot=R.randrange(360), y=round(plan.LEVEL - .1, 2), scale=round(R.uniform(.9, 1.4), 2), foot=False)
    S['herdRun'] += [{'fromM': 29030 + 8 * i, 'toM': 29560, 'side': 'left', 'lat': 13 + 4 * i, 'outLat': 34, 'kind': k, 'count': n, 'leadM': 18 + 6 * i, 'spreadM': 12, 'scale': 1.16} for i, (k, n) in enumerate((('atDun', 6), ('atBay', 6), ('atGrey', 4)))]
    herd(S, 29870, 'left', shore(29870) - 12, ['gooseShore'], 16, 10, scale=1.3); herd(S, 28400, 'left', shore(28400) - 13, ['gooseShore'], 12, 8, scale=1.3)
    for m, l, r_ in ((29340, 74, 30), (29372, 82, 140), (29760, 78, 60), (30250, 92, 200)): it('ks_kayik', m, 'left', l, rot=r_, y=round(plan.LEVEL - .12, 2), foot=False)
    it('ks_prichal', 29930, 'left', shore(29930) - 5, face='away', y=round(plan.LEVEL + .62, 2)); it('ks_kilem', 29905, 'left', 17, rot=0); people(S, (29918, 'left', [14, 18], 12, 5, 'talk', 'away'))
    s = shore(28780); q = way.at(28780, -s + 5); it('ks_prichal', 28780, 'left', s - 5, face='away', y=round(plan.LEVEL + .62, 2)); it('ks_kayik', 28766, 'left', s - 5, rot=70); it('ks_kayik', 28757, 'left', s - 6, rot=55)
    # the tongue of land
    m, r, la, wi = plan.SPIT
    for du, dv, k, smoke in ((-56, 2, 'sk_boz', 1), (-36, -6, 'sk_boz', 0), (-14, 4, 'sk_boz', 1), (8, -6, 'sk_boz2', 0), (30, 3, 'sk_boz', 1), (50, -3, 'sk_boz', 0)): yurt(S, api, m + du, 'left', -r - dv, k, smoke)
    horses(S, m + 10, 'left', -r - 26, 7, 14, 2, walk=0); it('ks_kayik', m - 4, 'left', -r - 31, rot=80)
    horses(S, E - 14, 'left', shore(E) - 14, 7, 8, 2, walk=0)
    # the last camp and the line
    for dm, l, k, smoke in ((-470, 24, 'sk_boz', 1), (-452, 29, 'sk_boz2', 0), (-400, 22, 'sk_boz', 1), (-318, 23, 'sk_boz', 0), (-302, 30, 'sk_boz', 1), (-236, 22, 'sk_boz', 1), (-160, 27, 'sk_boz2', 0), (-142, 34, 'sk_boz', 1)): yurt(S, api, E + dm, 'right', l, k, smoke)
    it('ks_altybakan', E - 355, 'right', 18); it('ks_kilem', E - 270, 'right', 14); [thing(S, api, q, E + dm, 'right', l, clearM=c) for q, dm, l, c in (('sk_at', -430, 13, 5), ('sk_dasturkon', -384, 11, 3), ('sk_kashaa', -540, 27, 9), ('sk_dasturkon', -216, 11, 3), ('sk_gaz', -196, 13, 4))]
    people(S, (E - 355, 'right', [10, 14], 16, 8, 'cheer', 'away'), (E - 214, 'right', [9, 13], 9, 6, 'sit', 'around')); herd(S, E - 190, 'left', 13, ['chabanBay', 'chabanBlack', 'chabanGrey', 'chabanDun'], 6, 8, walk=0); it('ks_kayik', E - 90, 'left', shore(E - 90) - 5, rot=80)
    S['raceDay']['flammeRouge'] = False
    for q in S['streams']: q.update(beck=.5, riffle=.6); q.pop('color', None)
