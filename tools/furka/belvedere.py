"""The bend at the ice (km 13.1) with its grotto, the Hôtel Belvédère in the hairpin above, and what stands on the terraces of the bends."""
import math
from . import ice, plan, way
from .things import beside, folk, item, people, spot, stand

AT = (5.5, -4.5)      # the hotel's middle, from the old model's place, metres east and north
BASE = ((8.388364 - way.LO0) * way.KX, (46.576667 - way.LA0) * way.K)


def rim(x, y, look, gap):      # from a place in the ice outward along its look until the ice ends, `gap` metres further (minus: inside)
    a = math.radians(look); r = -40.
    while r < 60 and ice.surface('Lappen', *[[v] for v in (x + math.sin(a) * r, y + math.cos(a) * r)])[1][0] > 5: r += .5
    return x + math.sin(a) * (r + gap), y + math.cos(a) * (r + gap)


def apply(S, api):
    it = lambda *a, **o: item(S, *a, **o); foot = plan.FOOT['Lappen'] + .55
    # ---- the grotto and the fallen ice
    gx, gy = rim(*plan.GROTTO['at'], plan.GROTTO['look'], 9.5); a = math.radians(plan.GROTTO['look']); spot(S, 'fu_grotte', gx, gy, plan.GROTTO['look'], y=round(foot + 2.7, 2), foot=False, scale=1.75)
    for d, s, f in ((7, .9, 330), (16, -.9, 150), (26, .8, 330)): folk(S, gx + math.sin(a) * d + math.cos(a) * s, gy + math.cos(a) * d - math.sin(a) * s, foot + 3.05, f, 1, 'talk', .3)
    bx, by = rim(*plan.BREAK['at'], 160, 8.5); S['iceBreaks'] = [{'at': [*way.ll(bx, by)], 'footM': round(foot, 2), 'highM': 32, 'wideM': 15, 'headDeg': plan.BREAK['head'], 'fromM': plan.BREAK['fromM'], 'toM': plan.BREAK['toM'], 'blocks': 30, 'spreadM': 16, 'seed': 3}]
    R = api.random.Random(1856); L = []
    for k in range(120):      # blocks that fell earlier, along the wall's foot
        look = R.uniform(60, 260); q = rim(2560 + R.uniform(-20, 50), 4900 + R.uniform(-30, 25), look, R.uniform(1.5, 13) ** 1.0); x, y = q
        if way.metre(*way.ll(x, y))[1] < 17 or math.hypot(x - gx - math.sin(a) * 9, y - gy - math.cos(a) * 12) < 17 or len(L) > 54: continue
        L.append([round(x, 1), round(y, 1), round(.7 + 3.2 * R.random() ** 2.6, 1), R.choice((6, 6, 0, 3)), R.randrange(360), round(R.uniform(.3, 1), 2), 0, None])
    S['icebergs'] = {'origin': [way.LA0, way.LO0], 'list': L}
    side = 'left'; people(S, (13112, side, [6.4, 8.2], 12, 6, 'cheer', 'road'), (13134, side, [6.6, 8.6], 10, 5, 'talk', 'away')); it('sv_fernrohr', 13126, side, 8.4, rot=180)
    # ---- the hotel: its long front over the valley and the ice, its end to whoever comes up
    x, y = BASE[0] + AT[0], BASE[1] + AT[1]; stand(S, 'fu_belvedere', x, y, 228, 2253.2, clearM=14); stand(S, 'fu_belvedere', x, y, 228, 2231.5, clearM=14, scale=3.5, rideM=[5500, 8236]); stand(S, 'fu_belvedere', x, y, 228, 2237.1, clearM=14, scale=2.7, rideM=[8236, 10720])      # (from the valley, one to three kilometres off, it stands larger than it is: the goal above the ice)
    [it('sv_trog', m, 'right', 5.6) for m in (13806, 13816, 13856, 13864)]; [it('sv_laterne', m, 'left', 5.4) for m in (13900, 13924, 13948)]
    # across the road above it: the terrace with its tables, the yellow bus of the post, the stall
    up = 'left'; [it('fu_schirm', 13908 + 6 * k, up, l) for k, l in enumerate((11, 14, 11.5, 14.5, 11, 14, 11.6))]; people(S, (13926, up, [9.5, 15], 26, 14, 'talk', 'around'), (13896, up, [7.5, 9.5], 6, 4, 'cheer', 'road'))
    [beside(S, a, m, r, 0, round(min(0, way.beside(m, r)) - .55, 2)) for a, m, r in (('al_stand', 13966, -14), ('al_alphorn', 13980, -12), ('al_flaggch', 13902, -8.6), ('al_flaggch', 13956, -8.6))]
    # the bends: a thing or two on each, on the hill's side or outside the tip
    for m, sd, l, n, s in ((7825, 'left', 9.5, 'fu_buckel1', 1.), (8225, 'right', 10, 'fu_buckel0', .9), (11730, 'left', 10, 'fu_buckel1', 1.1), (12240, 'right', 10, 'fu_buckel0', 1.), (13520, 'right', 10, 'fu_buckel1', 1.), (14335, 'right', 10, 'fu_buckel0', 1.05), (14560, 'left', 10, 'fu_buckel1', 1.)): it(n, m, sd, l, face='along', rot=(m // 10) % 50, scale=s, up=-.25, foot=False)
    for m, sd, l in ((7836, 'left', 7), (12228, 'right', 7), (14322, 'right', 7)): it('sv_fernrohr', m, sd, l, rot=180)
    people(S, (7815, 'left', [6.6, 8.4], 8, 5, 'cheer', 'road'), (8236, 'right', [6.6, 8.4], 8, 4, 'cheer', 'road'), (11742, 'left', [6.6, 8.4], 8, 5, 'cheer', 'road'), (12252, 'right', [6.6, 8.4], 8, 5, 'cheer', 'road'), (13530, 'right', [6.6, 8.4], 8, 6, 'cheer', 'road'), (14346, 'right', [6.6, 8.4], 8, 6, 'cheer', 'road'), (14550, 'left', [6.6, 8.4], 8, 5, 'cheer', 'road'))
