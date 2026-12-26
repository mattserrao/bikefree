"""The built places: the pit town at dawn, the village, the canal's mills, Roubaix's street and boulevard."""
import math
import numpy as np
from shapely.geometry import Point
from . import houses, plan, way
from .houses import SIZE
from .lay import Yard, beside_line, foot, row, street
from .plan import C, CANAL_M, CH, H, IN, LEGS, at, off


def ahead(i, d): return np.array(plan._CORNER[i]) + H(LEGS[i - 1][0]) * d      # a place straight on where leg i − 1 ends and the road turns away
def apply(S, api):
    m = api['m']; Y = Yard(); api['yard'] = Y; ST = S['avenue']['streets']; import numpy as np
    from . import arena; Y.add(Point(0, 0).buffer(112).union(foot(plan.at(arena.gate_at()), -plan.way(arena.gate_at()), 26, 12, 4)))
    def big(a, p, f, W, D, grow=1.0, **o): Y.put(a, p, f, **o); Y.add(foot(p, f, W, D, grow))
    def cross(m_, side, L_, houses_=None, both=True, turn=0, hw=2.8, front=5.2, seed=0, name='Rue'):
        st, ln = street(m_, side, L_, hw, turn, name); ST.append(st); Y.add(ln.buffer(hw + 2.2, cap_style=2)); lines.append((ln, houses_, front, seed)); return ln
    lines = []
    # ---- the pit town. The winding tower stands straight ahead for the first half kilometre, its wheels turning; the pit's hall beside it
    h1 = -H(LEGS[0][0]); p = ahead(1, 66); Y.put('mn_tower', p, h1, m=520); Y.add(foot(p + h1 * 7, h1, 15, 34, 3))
    for x, tw in ((-1.75, 1), (1.75, -1)): t = np.array((h1[1], -h1[0])); q = p + t * x; Y.items.append({'asset': 'mn_wheel', 'atM': m(520), 'll': way.ll(*q), 'yaw': round(math.degrees(math.atan2(-t[0], t[1])), 1), 'y': round(plan.height(520) + 38.0, 2), 'spin': {'rpm': 9 * tw}, 'foot': False})
    r = np.array((h1[1], -h1[0])); big('mn_hall', off(392, 21), off(392, 0) - off(392, 21), 41, 15); big('mn_stack', p + r * 38 - h1 * 14, h1, 7, 7); big('rx_shed', p - r * 40 - h1 * 8, h1, 34, 20)
    for i, (m_, sd, L_) in enumerate(((330, -1, 110), (760, -1, 130), (905, 1, 120), (1290, -1, 120), (1455, 1, 130), (1880, -1, 110), (1930, 1, 90))): cross(m_, sd, L_, ['mn_row0', 'mn_row1', 'mn_row2'], seed=i, front=8.6, name='Rue de la Fosse')
    q = ahead(2, 74); f = -H(LEGS[1][0]); big('vl_church', q, f, 16, 36, 2)      # the miners' church, straight ahead for the second straight
    MN = ['mn_row0', 'mn_row1', 'mn_row2']; n = {}
    n['pit'] = sum(row(Y, beside_line(a, b, sd * 10.3), -sd, MN + ['mn_semi0', 'mn_semi1'], SIZE, gap=2.6, seed=70 + k) for k, (a, b, sd) in enumerate(((24, 300, -1), (24, 330, 1), (352, 1180, -1), (560, 1130, 1), (1190, 2080, -1), (1180, 2080, 1))))
    # ---- the village: a tight street; the church stands where the first straight ends; a square farm before it, barns after it
    q = ahead(13, 34); f = -H(LEGS[12][0]); big('vl_church', q, f, 16, 36, 2)
    big('vl_cense', off(11215, 30), off(11215, 0) - off(11215, 30), 54, 50, 3); big('vl_barn', off(11190, -24), off(11190, 0) - off(11190, -24), 22, 11, 2); big('vl_barn', off(13010, 22), off(13010, 0) - off(13010, 22), 22, 11, 2); big('vl_cense', off(13030, -34), off(13030, 0) - off(13030, -34), 54, 50, 3)
    VL = ['vl_h1', 'vl_h3', 'vl_h0', 'vl_h2', 'vl_h1', 'vl_h4', 'vl_h3', 'vl_h5']
    for i, (m_, sd, L_, tn) in enumerate(((11560, -1, 100, 0), (11700, 1, 90, 0), (12030, -1, 110, 8), (12250, 1, 100, -6), (12560, -1, 90, 0), (12740, 1, 100, 0))): cross(m_, sd, L_, VL, seed=20 + i, front=5.6, turn=tn, name='Rue de l’Église')
    n['village'] = sum(row(Y, beside_line(a, b, sd * 6.95), -sd, VL, SIZE, gap=.05, seed=80 + k) for k, (a, b, sd) in enumerate(((11330, 12975, -1), (11330, 12965, 1))))
    # ---- the canal: mills along its far bank, their chimneys over them, sheds behind; cottages of the lock on this side
    far = 31 + plan_cw() / 2 + 9; seq = [('rx_mill0', 18030, 0), ('rx_shed', 18082, 0), ('rx_mill1', 18134, 0), ('rx_shed', 18186, 0), ('rx_mill0', 18246, 0), ('rx_mill1', 18480, 0), ('rx_shed', 18530, 0), ('rx_mill0', 18590, 0), ('rx_mill1', 18655, 0), ('rx_shed', 18720, 0), ('rx_mill0', 18790, 0), ('rx_mill1', 18930, 0)]
    for a, m_, _ in seq: W, D = SIZE[a]; p = off(m_, far); g = foot(p, off(m_, 0) - p, W, D); (not Y.hit(g)) and big(a, p, off(m_, 0) - p, W, D, .5)
    for m_, d, a in ((18058, 30, 'rx_stack'), (18215, 34, 'rx_stack2'), (18505, 32, 'rx_stack2'), (18622, 30, 'rx_stack'), (18765, 32, 'rx_stack2'), (18860, 28, 'rx_stack')): p = off(m_, far + d); big(a, p, off(m_, 0) - p, 7, 7)
    for m_, d, a in ((18100, 62, 'rx_mill1'), (18300, 70, 'rx_shed'), (18560, 64, 'rx_mill0'), (18820, 66, 'rx_shed')): p = off(m_, far + d); W, D = SIZE[a]; big(a, p, off(m_, 0) - p, W, D)
    # ---- Roubaix: a narrower street up from the canal, the town hall at its end, then the boulevard straight at the gate
    q = ahead(23, 104) + np.array((-H(LEGS[22][0])[1], H(LEGS[22][0])[0])) * -8; f = -H(LEGS[22][0]); big('rx_hall', q, f, 47, 18, 2)
    RX = [f'rx_h{k}' for k in range(8)]; api['streets_town'] = []
    for i, (m_, sd, L_, tn) in enumerate(((19905, -1, 120, 0), (20030, 1, 120, 0), (20290, -1, 130, 0), (20440, 1, 130, 0), (20620, -1, 130, 0), (20760, 1, 120, 0), (20985, -1, 130, 0), (21060, 1, 130, 0), (21240, -1, 130, 0), (21300, 1, 110, 0))): cross(m_, sd, L_, RX, seed=40 + i, front=6.2, turn=tn, hw=3.0, name='Rue des Filatures')
    n['town'] = sum(row(Y, beside_line(a, b, sd * d), -sd, RX, SIZE, gap=.05, seed=90 + k) for k, (a, b, sd, d) in enumerate(((19822, 20770, -1, 6.95), (19822, 20770, 1, 6.95), (20792, 21490, -1, 10.3), (20792, 21490, 1, 10.3))))
    big('rx_mill1', off(19660, -34), off(19660, 0) - off(19660, -34), 36, 16); big('rx_shed', off(19615, -34), off(19615, 0) - off(19615, -34), 34, 20); big('rx_stack', off(19640, -62), (0, 1), 7, 7); big('rx_shed', off(19240, -34), off(19240, 0) - off(19240, -34), 34, 20); [big(a, off(q, 17), off(q, 0) - off(q, 17), *SIZE[a]) for a, q in (('mn_row0', 19585), ('mn_semi0', 19610))]; big('rx_mill0', off(20930, -72), off(20930, 0) - off(20930, -72), 46, 17); big('rx_stack', off(20880, -96), (0, 1), 7, 7); big('rx_stack2', off(20480, 88), (0, 1), 7, 7); big('rx_stack', off(20100, -90), (0, 1), 7, 7)
    # ---- both sides of every side street, then a second row behind the first
    for ln, hs, front, seed in lines:
        P = np.array(ln.coords); u = np.gradient(P, axis=0); u /= np.hypot(*u.T)[:, None]; nn = np.c_[u[:, 1], -u[:, 0]]; k0 = 3 if hs is RX else 4
        for sd in (-1, 1): n['side'] = n.get('side', 0) + row(Y, [tuple(v) for v in (P + nn * sd * (front if hs is not None else 9))[k0:]], -sd, hs, SIZE, gap=.05 if hs is not MN else 2.0, seed=200 + seed + sd, road=6.0)
    for k, (a, b, d, hs) in enumerate(((560, 2060, 47, MN), (30, 300, -47, MN), (350, 2060, -47, MN), (11360, 12950, 36, VL), (11360, 12950, -36, VL), (19830, 21480, 46, RX), (19830, 21480, -46, RX))): n['behind'] = n.get('behind', 0) + row(Y, beside_line(a, b, d, 6), int(np.sign(d)), hs, SIZE, gap=.1 if hs is not MN else 6, seed=300 + k, road=14)
    # ---- a painted name on the gable a rider sees where a row begins (at the edge of town, after a side street)
    ends = {}; k = 0
    for q in Y.items:
        if q['asset'][:4] not in ('vl_h', 'rx_h') or q['asset'] == 'rx_hall' or 'm_' not in q: continue
        m0 = q['m_']; u = plan.way(m0); d = (np.array(q['p_']) - plan.at(m0)) @ np.array((u[1], -u[0])); abs(d) < 12.5 and ends.setdefault(int(np.sign(d)), []).append((m0, abs(d), q['asset']))
    for sd, R_ in ends.items():
        R_.sort()
        for (m1, _, a1), (m2, d2, a2) in zip([(R_[0][0] - 99, 0, R_[0][2])] + R_, R_):
            W1, (W2, D2) = SIZE[a1][0], SIZE[a2]
            if m2 - m1 - (W1 + W2) / 2 < 5 or D2 < 7.6: continue
            e = m2 - W2 / 2 - .10; Y.put(f'tw_ad{k % 4}', off(e, sd * (d2 + D2 / 2)), -plan.way(m2), m=e, up=3.4 if a2[0] == 'r' else .9, scale=min(1.15, D2 / 8.4)); k += 1
    for q in Y.items: q.pop('m_', None), q.pop('p_', None)
    print('  houses', n, 'items', len(Y.items))


def plan_cw(): from .ground import CW; return CW
