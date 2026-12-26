"""Something of size every few hundred metres of the road to the climb, each country its own: hay barns in the Champsaur, stone huts, cairns and boulders on the bare Noyer, felled larch and fir in the woods, walnut houses in the Beaumont and the Oisans, wayside crosses, bales and carts between."""
import functools, math
from . import plan, way
from .base import adder, houses, kit
# (from, to, every so many metres, what in turn)
WAYS = [(700, 4800, 620, ('ah_grange', 'ah_calvaire', 'ah_velo', 'hayrack')), (13300, 18700, 560, ('ah_grange', 'fd_tractor', 'ah_calvaire', 'ah_balles')), (18900, 22500, 520, ('ah_grumes', 'rock', 'ah_calvaire', 'ah_cabane', 'ah_grumes')), (22600, 26400, 430, ('rock', 'ah_cairn', 'ah_cabane', 'rock', 'ah_cairn')), (28300, 32000, 560, ('ah_grange', 'rock', 'ah_calvaire', 'hayrack')),
        (35500, 40700, 560, ('ah_grumes', 'rock', 'ah_grange', 'ah_calvaire')), (43500, 46300, 520, ('rock', 'ah_grumes', 'ah_calvaire')), (49000, 54900, 560, ('ah_sechoir', 'ah_calvaire', 'ah_grumes', 'ah_grange')), (57800, 67600, 580, ('ah_sechoir', 'ah_velo', 'ah_grange', 'ah_calvaire', 'fd_tractor')), (69200, 77300, 560, ('ah_grange', 'ah_grumes', 'ah_calvaire', 'ah_sechoir', 'rock')),
        (82700, 88800, 540, ('ah_grumes', 'rock', 'ah_grange', 'sv_wasserrad')), (90000, 96700, 500, ('rock', 'ah_grumes', 'ah_calvaire', 'rock', 'ah_cabane', 'ah_grange')), (95900, 98200, 520, ('ah_cairn', 'ah_grange', 'rock')), (98900, 104900, 540, ('ah_grange', 'rock', 'ah_grumes', 'ah_calvaire')), (105500, 110900, 540, ('ah_sechoir', 'rock', 'ah_grange', 'ah_drapeau2', 'ah_calvaire'))]
SIZE = {'ah_grange': (6.5, 14), 'ah_sechoir': (6.5, 13), 'ah_grumes': (5, 11.5), 'ah_calvaire': (2, 8.5), 'ah_cabane': (3.5, 10.5), 'ah_cairn': (2.2, 9), 'rock': (4, 11), 'ah_velo': (5, 13), 'hayrack': (2.5, 10), 'fd_tractor': (3, 10), 'ah_balles': (4, 11), 'sv_wasserrad': (3.5, 11), 'ah_drapeau2': (1.5, 9)}

SMALL = ('ah_drapeau1', 'ah_ruches', 'sv_brunnen', 'ah_cloche', 'ah_drapeau3', 'ah_charrette', 'ah_drapeau0', 'rc_flag2')


@functools.lru_cache(None)
def built(): return [((lo - way.LO0) * way.KX, (la - way.LA0) * way.K, r) for la, lo, r in houses()['near']]
def free(m, sd, lat, r):
    la, lo = way.at(m, plan.sign(sd) * lat); x, y = (lo - way.LO0) * way.KX, (la - way.LA0) * way.K; return all(math.hypot(x - u, y - v) > r + q + 1.5 for u, v, q in built())


def apply(S, api):
    it = adder(S); streets = [(q['fromM'] - 25, q['toM'] + 25) for q in S['oldTown']['stretches']]; had = [(q['atM'], q.get('side')) for q in kit(S) if q['asset'] != 'sunflowers']; n = small = 0; cross = -9000
    for a, b, e, names in WAYS:
        for k in range(int((b - a) / e) + 1):
            name = names[k % len(names)]; r, lat = SIZE[name]; best = None
            for d in range(0, 200, 20):
                for m in ((a + k * e + d, a + k * e - d) if d else (a + k * e,)):
                    if not a <= m <= b or any(p < m < q for p, q in streets): continue
                    for sd in (('left', 'right'), ('right', 'left'))[k % 2]:
                        if any(abs(m - u) < 28 + r and v in (sd, None) for u, v in had): continue
                        q = way.level(m, sd, lat, r, 8, 1.5 if r > 4 else 1.1, 5)
                        if q and free(q[0], sd, q[1], r): best = (*q, sd); break
                    if best: break
                if best: break
            if not best:      # (too steep there for a barn: a boulder come to rest on the slope, or a cross on its own few feet)
                for d in range(0, 160, 20):
                    m = a + k * e + d; sd = way.uphill(m) if way.beside(m, 12) * way.beside(m, -12) < 0 else 'right'
                    if m > b or any(p < m < q for p, q in streets) or any(abs(m - u) < 34 for u, v in had): continue
                    name, r, lat, most = ('rock', 3.4, 9.5, 4.2) if k % 3 else ('ah_calvaire', 1.6, 7.6, 1.8); q = way.level(m, sd, lat, r, 8, most, 5)
                    if q and free(q[0], sd, q[1], r): best = (*q, sd); break
            if not best: continue
            m, l, sd = best; had.append((m, sd)); n += 1
            if name == 'ah_calvaire':      # (a cross every six kilometres at most: something else small of footprint in between)
                if m - cross < 6000: name = SMALL[small % len(SMALL)]; small += 1
                else: cross = m
            if name == 'rock': it(f'tf_stanca{n % 3}', m, sd, l, scale=round(2.4 + .35 * (n % 4), 2), rot=n * 77 % 360, up=-.6); continue
            p = way.at(m, plan.sign(sd) * l); e_ = way.at(m - (30 if name in ('ah_calvaire', 'ah_velo') else 20), 0); look = math.degrees(math.atan2((e_[1] - p[1]) * way.KX, (e_[0] - p[0]) * way.K)); kit(S).append({'asset': name, 'atM': round(m, 1), 'll': list(p), 'yaw': round(-look + (50 if name == 'ah_grumes' else 0), 1)})      # (each turned to whoever comes along)
    # avenues and wood edges close to the road, now on one side, now on both
    S['treeRows'] += [{'fromM': p, 'toM': q, 'everyM': 13 + i % 3 * 3, 'lateralM': 8.6, 'latToM': 12, 'sides': sd, 'species': sp, 'scale': 1, 'gap': .15} for i, (p, q, sd, sp) in enumerate(((700, 1290, 'both', ['ash0', 'oak0']), (16760, 17700, 'left', ['ash0', 'ash1']), (17980, 18190, 'both', ['ash0']), (20000, 21300, 'both', ['alarch0', 'alarch1']), (21300, 22500, 'left', ['alarch0', 'aspruce0']), (37200, 38000, 'both', ['beech0', 'beech1']), (38050, 38850, 'right', ['beech0', 'beech1']), (43700, 45000, 'both', ['aspruce0', 'aspruce1']),
        (49600, 50700, 'both', ['oak0', 'ash0']), (58900, 59700, 'left', ['walnut0']), (60700, 61500, 'right', ['blackpine0', 'blackpine1']), (64200, 64800, 'both', ['beech0', 'beech1']), (71050, 72200, 'both', ['beech0', 'beech1']), (73200, 74500, 'left', ['beech0', 'beech1']), (74500, 75600, 'both', ['beech0', 'aspruce0']), (86420, 87200, 'both', ['aspruce0', 'beech0']), (91600, 92400, 'both', ['aspruce0', 'aspruce1']), (93400, 94300, 'left', ['aspruce0', 'alarch0']), (102000, 102800, 'both', ['beech0', 'beech1']), (103800, 104800, 'left', ['beech0']), (99150, 99700, 'left', ['beech0']), (100250, 100420, 'both', ['ash0']), (28950, 29120, 'right', ['ash0']), (29560, 29700, 'both', ['ash0']), (53560, 53720, 'right', ['oak0']), (106300, 107300, 'both', ['ash0', 'aspruce0']), (107600, 108800, 'right', ['ash0', 'ash1'])))]
    for m, k in ((5060, 0), (24905, 1), (98630, 2)): sd = 'left' if way.uphill(m) == 'right' else 'right'; it(f'ah_borne{k}', m, sd, 8)
    for m, sd in ((63908, 'left'), (82318, 'right'), (94914, 'right')):      # (in the place of three of the map's blank sheds)
        q = way.level(m, sd, 15, 5.5, 12, 2.6, 5) or (m, 15); p = way.at(q[0], plan.sign(sd) * q[1]); e_ = way.at(m - 24, 0); kit(S).append({'asset': 'ah_grange', 'atM': q[0], 'll': list(p), 'yaw': round(-math.degrees(math.atan2((e_[1] - p[1]) * way.KX, (e_[0] - p[0]) * way.K)), 1)})
