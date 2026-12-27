"""The staircase: at every second or third of the twenty-four bends one thing no other bend has, on the level ground inside the turn; kilometre stones; nothing that stands before the walls."""
import math
from . import plan, way
from .things import folk, item, people
from .walls import T, turn

N = {24 - k: m for k, m in enumerate(T)}      # 24 at the foot, 1 at the top


def inside(n, d, l): m = N[n] + d; return m, ('right' if turn(N[n]) > 0 else 'left'), l


def apply(S, api):
    it = lambda *a, **o: item(S, *a, **o)
    def put(n, a, d, l, rot=0., seat=0, **o): m, sd, l = inside(n, d, l); it(a, round(m, 1), sd, l, y=round(way.h(m) + (min(0, way.beside(m, l * (1 if sd == 'right' else -1))) if seat else -.1), 2), foot=False, rot=rot, **o)
    def crowd(n, k, pose='cheer', a=9): m, sd, l = inside(n, -15, 6.4); people(S, (m, sd, [5.4, 7.6], a, k, pose, 'road'))
    put(23, 'tr_madonna', -17, 6.8); put(22, 'tr_vessilli', -14, 5.6); put(22, 'tr_vessilli', -9, 5.9); crowd(22, 7); put(20, 'tr_selciatore', -20, 7.0, scale=1.25); put(18, 'al_benk'.replace('al_benk', 'sv_tisch'), -17, 6.8); crowd(18, 5, 'talk'); put(16, 'fu_murmel0', -14, 6.0, scale=1.25, seat=1); put(16, 'fu_murmel1', -12, 6.8, rot=60, scale=1.25, seat=1); put(16, 'fu_murmel0', -10.4, 6.2, rot=-40, scale=1.15, seat=1)
    put(14, 'tr_vessilli', -14, 5.6); put(14, 'tr_vessilli', -10, 5.9); crowd(14, 8); put(12, 'sv_bachfels1', -17, 7.2, rot=40, scale=.9); put(12, 'sv_bachfels0', -13, 6.6, rot=150); put(11, 'sv_fernrohr', -14, 6.0); crowd(11, 4, 'talk'); put(9, 'tr_madonna', -17, 6.8); put(7, 'tr_vessilli', -14, 5.6); crowd(7, 9); put(5, 'tr_catasta', -20, 8.4, rot=90, scale=.7); put(3, 'tr_vessilli', -15, 5.6); put(3, 'tr_vessilli', -9, 5.9); crowd(3, 10); crowd(1, 8); put(1, 'tr_vessilli', -13, 5.6)
    for k in range(6): m = 6962 + 860 * k; sd = way.uphill(m); it(f'tr_km{122 + k}', m, sd, 4.9, up=-.05, foot=False, scale=1.25)
    for m, l, z, r in ((7049, 9.6, .8, 20), (7053, 8.6, .6, 80), (7058, 9.2, .75, 140), (7063, 9.9, .9, 200), (7046, 11.5, 1.0, 260), (7067, 12, 1.05, 330)): it(f'sv_bachfels{int(m) % 3}', m, 'right', l, y=round(way.h(m) - 1.0, 2), foot=False, scale=round(z * .5, 2), rot=r)      # (boulders at the foot of the fall)
    # the old bridge over the brook: low walls of granite; its keeper's hut and a shrine further up, where the hill leaves room
    for sd in ('left', 'right'): [it('tr_secco', round(7042 + 4.9 * k, 1), sd, 4.7, up=-.12, foot=False) for k in range(7)]
    for a, m, l in (('tr_fienile', 8230, 12), ('tr_casa5', 9000, 13), ('tr_cappella', 9790, 13), ('tr_fienile', 10460, 12)):
        for sd in (way.uphill(m), way.downhill(m)):
            q = way.level(m, sd, l, 4.5, 90, 4.2, 14, wide=5.5)
            if q and way.metre(*way.at(q[0], q[1] * (1 if sd == 'right' else -1)))[1] > 10.8: it(a, q[0], sd, round(q[1], 1), foot=False); break
    # the foot of the setts: the road-mender's house, its wood stacked beside it
    q = way.level(7190, 'right', 13, 5, 60, 4, 14, wide=6)
    if q: it('tr_casa1', q[0], 'right', round(q[1], 1), foot=False); it('tr_catasta', q[0] + 10, 'right', round(q[1], 1), foot=False); [it('tr_secco', round(q[0] + d, 1), 'right', 6.2, up=-.12, foot=False) for d in (-7, -2, 3, 8)]
