"""Le Bourg-d'Oisans: one street from end to end, a square with a market in the middle of it, bunting; then the left-hand side falls away and the whole wall of bends stands at the end of it."""
from . import plan, way
from .base import adder, crowd, kit, people
CLOSED = [(111030, 111560), (111700, 112126)]; SQUARE = (111560, 111700); OPEN = (112160, 112720); LAST = (112800, 113190)
NAMES = ['dauphine', 'stretta', 'bottega', 'dauphine', 'rimessa', 'chalet', 'stretta', 'bottega', 'grange']


def apply(S, api):
    it = adder(S); O = S['oldTown']; base = {'roadM': 3.5, 'walkM': 2.6, 'slabs': False, 'houses': NAMES}
    O['stretches'] = [q for q in O['stretches'] if not 111000 < q['fromM'] < 113300] + [{'fromM': a, 'toM': b, **base} for a, b in CLOSED] + [{'fromM': SQUARE[0], 'toM': SQUARE[1], **base, 'sides': ['left']}, {'fromM': OPEN[0], 'toM': OPEN[1], **base, 'houses': NAMES[2:] + NAMES[:2], 'sides': ['right']}, {'fromM': LAST[0], 'toM': LAST[1], **base}]; O['stretches'].sort(key=lambda q: q['fromM'])
    O['strings'] = [q for q in O['strings'] if q[0] < 111000] + [[111060, 111540, 26], [111720, 112110, 26], [112830, 113160, 28]]; O['wear'] = .16
    S['paving'] = [q for q in S['paving'] if not 111000 < q['fromM'] < 113300] + [{'fromM': a, 'toM': b, 'reachM': 11, 'color': '#a09584', 'pattern': 'slab'} for a, b in (*CLOSED, (112126, 112160), (112720, 112800), LAST)] + [{'fromM': SQUARE[0], 'toM': SQUARE[1], 'reachM': 24, 'color': '#aaa08e', 'pattern': 'slab'}]; S['paving'].sort(key=lambda q: q['fromM'])
    Z = S['road']['zones']; S['road']['zones'] = [z for z in Z if z['toM'] <= 111000 or z['fromM'] >= 113400]; S['road']['zones'] += [{'fromM': 111000, 'toM': 113200, 'surface': 'fresh', 'tone': .95, 'warm': .1}, {'fromM': 113200, 'toM': 113400, 'surface': 'fresh', 'tone': 1.15, 'warm': .1}]
    late = [z for z in S['road']['zones'] if z['fromM'] < 113400 < z['toM']]; have = min((z['fromM'] for z in S['road']['zones'] if z['fromM'] >= 113400), default=127000); S['road']['zones'].append({'fromM': 113400, 'toM': have, 'surface': 'fresh', 'tone': 1.2, 'warm': .12}); S['road']['zones'].sort(key=lambda z: z['fromM'])
    # the square, on the right: a fountain, stalls, the band's tent, tables
    m = (SQUARE[0] + SQUARE[1]) / 2; it('sv_brunnen', m, 'right', 15); [it('tf_taraba', SQUARE[0] + 14 + 13 * i, 'right', 22) for i in range(9) if abs(14 + 13 * i - 70) > 9]; [it('rc_table', m + e, 'right', l, rot=r) for e, l, r in ((-34, 12, 5), (-26, 15.5, 20), (-18, 12.5, -10), (18, 12.5, 12), (26, 15.5, -8), (35, 12, 15))]; people(S, (m - 30, 'right', [10, 19], 18, 16, 'talk', 'around'), (m + 30, 'right', [10, 19], 18, 16, 'mixed', 'around'), (m, 'right', [18, 21], 26, 10, 'mixed', 'away'))
    [it('tw_lamp', a, 'right', 9.4) for a in range(SQUARE[0] + 8, SQUARE[1], 24)]
    # the open side: a low promenade, benches and flower tubs, flags, the mountain behind
    for i, a in enumerate(range(OPEN[0] + 10, OPEN[1], 26)): it('tw_tub' if i % 2 else 'tw_bench', a, 'left', 7.4); i % 4 == 0 and it(f'rc_flag{(i // 4) % 4}', a + 13, 'left', 8.4)
    [it('tw_bunting', a, 'right', 0, y=round(way.h(a) + 7.2, 2), foot=False) for a in range(CLOSED[0][0] + 24, CLOSED[1][1], 32) if not SQUARE[0] - 6 < a < SQUARE[1] + 6]
    crowd(S, 111040, 111556, .7, 2, name="Le Bourg-d'Oisans"); crowd(S, 111704, 112120, .8, 2); crowd(S, 112166, 112420, .5, 2); crowd(S, 112840, 113170, .9, 3)
    S['raceDay']['barriers'] += [{'fromM': 112840, 'toM': 113170}]
    crowd(S, 112724, 112796, .7, 2); [it('tw_tub' if i % 2 else 'tw_lamp', a, sd, 6.6) for sd in ('left', 'right') for i, a in enumerate((112130, 112142, 112154, 112728, 112742, 112756, 112770, 112784))]
    [it('ah_balles', a, sd, l) for a, sd, l in ((113262, 'left', 13), (113330, 'right', 14))]; it('ah_strawman', 113300, 'left', 16)
    S['treeRows'] = S.get('treeRows', []) + [{'fromM': a, 'toM': b, 'everyM': 7, 'lateralM': 9, 'latToM': 15, 'sides': sd, 'species': ['ash0', 'ash1'], 'scale': .8, 'gap': 0} for a, b, sd in ((112132, 112156, 'right'), (112726, 112790, 'right'), (113196, 113225, 'left'))]
    p = way.at(OPEN[0] - .35, 11.2); kit(S).append({'asset': 'ah_fresque', 'atM': OPEN[0], 'll': list(p), 'yaw': round(-(way.head(OPEN[0]) + 180), 1), 'y': round(way.h(OPEN[0]) + 1.7, 2), 'foot': False})      # (on the first gable one rides up to)


def gables(S):      # the first house ends one rides up to, in every village street: ivy and roses, or an old painted advertisement
    for i, q in enumerate(q for q in S['oldTown']['stretches'] if not 111400 < q['fromM'] < 112500 and q['fromM'] not in (125990, 126560)):
        for k, sd in enumerate(('left', 'right')):
            if sd not in q.get('sides', ('left', 'right')): continue
            m = q['fromM']; p = way.at(m - .35, plan.sign(sd) * 11.2); kit(S).append({'asset': f'ah_pignon{(i * 2 + k) % 5}', 'atM': m, 'll': list(p), 'yaw': round(-(way.head(m) + 180), 1), 'y': round(way.h(m) + .2, 2), 'foot': False})
