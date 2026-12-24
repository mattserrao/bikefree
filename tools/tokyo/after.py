"""[tokyo, round 2, 24 Dec 2026] What the second review found from the saddle: the palace as one view, the station's forecourt, the grove's floor and back, the pagoda's foot, thicker petals, more to see at km 0.33, 1.45 and 4.4-4.9, crowds that differ by place."""
import math, random
import numpy as np
from . import C, M
from .oldtown import G0, G1, PAGODA, U, unit, yaw
from .sights import KEEP


def apply(S, api):
    T, CB, AV = S['street'], S['cityBlocks'], S['avenue']; R = random.Random(909)
    put = lambda a, m, sd, l, r=.3, **o: T['items'].append({'asset': a, 'atM': round(float(m), 1), 'side': 'left' if sd < 0 else 'right', 'lat': round(float(l), 2), 'r': r, 'foot': False, **o})
    light = lambda m, l, r, k, col='#ffdba8': CB['lightSpots'].append({'atM': round(float(m), 1), 'side': 'left' if l < 0 else 'right', 'lat': round(abs(float(l)), 1), 'r': r, 'p': k, 'color': col})
    cherry = lambda m, l, k=1.0: S['sakura']['rows'].append({'fromM': round(float(m), 1), 'toM': round(float(m) + 2, 1), 'side': 'left' if l < 0 else 'right', 'lateralM': round(abs(float(l)), 1), 'everyM': 12, 'jitterM': 0, 'scale': k})
    drop = lambda pts: CB['areas'].insert(0, {'drop': True, 'pts': [M.ll(*p) for p in pts]})
    # ---- the palace, km 5.65-6.05: the keep stands alone: no lit tower behind it as one comes up the road; pines at its back; the gate and the wall in the lamps' light
    k = np.array(M.off(*KEEP), float)
    for m in (5700, 5850, 5930):
        e = np.array(M.off(m, 0), float); d = unit(k - e); t = np.array([-d[1], d[0]]); L = np.hypot(*(k - e)); drop([e + d * (L + a) + t * b for a, b in ((36, -34), (560, -120), (560, 120), (36, 34))])
    e = unit(k - np.array(M.off(5900, 0), float)); t = np.array([-e[1], e[0]])
    for i, b in enumerate((-46, -34, -22, 22, 34, 46)):
        m, l = M.find(*(k + e * (34 - abs(b) * .25) + t * b))[:2]; S['treeRows'].append({'fromM': round(float(m), 1), 'toM': round(float(m) + 1, 1), 'lateralM': round(abs(float(l)), 1), 'sides': 'left' if l < 0 else 'right', 'everyM': 9, 'species': ['kuromatsu0' if i % 2 else 'kuromatsu1'], 'scale': round(1.0 + .15 * (i % 3), 2)})
    for m in range(5740, 5850, 14): light(m, -20, 20, .7, '#ffd9a2'); light(m, -32, 22, .55, '#ffd9a2')
    for m in (5752, 5772, 5792, 5812): put('tk_andon', m, -1, 13.2, scale=1.3)
    for l in (-20, -36, -54): light(5985, l, 24, .5, '#ffe2b4')
    # ---- the station's forecourt, km 1.18-1.25 and 1.35-1.42 right: avenues of cherries and lamps up to its wings
    for a in (1192, 1214, 1236, 1366, 1388, 1408):
        for l in (24, 46, 68): cherry(a, l + (a % 3), .8); light(a, l, 24, .5); put('tk_bed%d' % (a % 3), a + 10, 1, l + 11, 3, rot=90) if l < 60 else None
        for l in (18, 35, 57): put('tk_andon', a + 5, 1, l, scale=1.2)
    # ---- km 0.33: straight ahead where Ginza turns: three cherries in lamps on the far corner
    q, d = np.array(M.off(300, 0), float), unit(np.array(M.off(300, 0), float) - np.array(M.off(255, 0), float)); t = np.array([-d[1], d[0]])
    for a, b, s in ((44, -9, 1.0), (47, 3, 1.15), (43, 14, .95), (56, -3, 1.1)):
        m, l = M.find(*(q + d * a + t * b))[:2]
        if abs(l) > 13.2: cherry(m, l, s); light(m, l * .92, 18, .75, '#ffd6c4'); put('tk_andon', m, 1 if l > 0 else -1, abs(l) - 1.6)
    # ---- km 1.40-1.49: the festival is heard from afar: strings of lanterns, posts along the kerbs
    for i, m in enumerate((1436, 1450, 1478, 1490)): put(f'tk_lanterns{i % 3}', m, 1, 0, .1, face='along', keep=True)
    # ---- km 4.30-4.95: the moat's promenade in blossom, a pink lamp between two trees; stalls on the broad pavement across
    for i, m in enumerate(range(4310, 4950, 30)):
        if not any(z['s'] - 12 < m < z['s'] + 12 for z in AV['streets'] if z['side'] == -1) and not any(abs(m - c) < 9 for c in AV['crossings']): put('bonbori', m, -1, 8.3)
    S['sakura']['rows'] = [q for q in S['sakura']['rows'] if not (4290 < q['fromM'] < 4950 and q['side'] == 'left' and q['lateralM'] < 14)]
    for m in range(4325, 4950, 40):
        if not any(z['s'] - 12 < m < z['s'] + 12 for z in AV['streets'] if z['side'] == -1) and not any(abs(m - c) < 9 for c in AV['crossings']): cherry(m, -8.7, 1.0)
    n = 0; here = S['streetPeople']['here']
    for m in (4600, 4618, 4636, 4720, 4738, 4840):
        if any(z['s'] - 14 < m < z['s'] + 14 for z in AV['streets'] if z['side'] == 1): continue
        p = np.array(M.off(m, 10.9), float); f = -unit(np.array(M.off(m, 8), float) - M.off(m, 0)); put(f'ot_stall{n % 4}', m, 1, 10.9, 1.5); n += 1; T['items'] = [z for z in T['items'] if z['asset'].startswith('ot_') or 'xz' in z or not (z['side'] == 'right' and abs(z['atM'] - m) < 3.4 and (z.get('lat') or 20) < 13)]
        for j in range(2): q = p + f * (1.7 + .3 * j) + np.array([-f[1], f[0]]) * (j - .5) * .8; here.append({'x': round(float(q[0]), 2), 'z': round(float(q[1]), 2), 'yaw': round(math.atan2(-f[0], -f[1]), 2), 'clip': ('look', 'idle')[j]})
    from .road import cut
    T['cars'] = cut(T['cars'], [(4575, 4655), (4705, 4755), (4825, 4855)])
    # ---- the grove: moss and leaves in place of paving, a thicket at its back that hides the houses
    for sd in (-1, 1):
        for m in np.arange(G0 - 4, G1 + 5, 5.0):
            for l in (8.7, 13.9) if sd > 0 else (8.7,): put('ot_moss', m, sd, l + R.uniform(-.1, .1), .1, rot=R.choice((0, 90, 180, 270)))
    for m in np.arange(G0 - 2, G1 + 4, 5.4): put('ot_thicket', m, 1, 17.4 + R.uniform(-.5, .5), .2, rot=R.choice((0, 180)))
    # ---- the pagoda's foot stays open: no post, no roof before it
    T['items'] = [z for z in T['items'] if not (z['asset'] == 'ot_post' and 2030 < z['atM'] < 2066 and z['side'] == 'right' and 'xz' not in z)]
    # ---- the gust: twice as thick, near the eye too; the road white with petals where it blows
    S['petals']['storm'].update(count=15000, size=1.1, calm=.55, nearM=2.0, base=.5); S['sakura']['carpet'] = [{'fromM': 2950, 'toM': 4035, 'k': .8}, {'fromM': 3340, 'toM': 3830, 'k': 1}]
    T['items'] = [z for z in T['items'] if not (z['asset'] == 'koban' and 5820 < z['atM'] < 5880)]      # (a police box that showed the road its blank side)
    # ---- herons as tall as herons
    for z in T['items']:
        if z['asset'] == 'tk_heron': z['scale'] = 1.0
    # ---- who stands where: commuters in dark coats at the station, blossom watchers under the cherries, dark suits at the palace, everyone at the finish; fewer hats; no grey heads in grey coats (they looked like statues)
    DARK, SPRING, PALACE = ['#1f2c46', '#23262c', '#3c3f45', '#4a505a', '#6b5a4c', '#8f9aa8', '#e9e6de'], ['#e79ab0', '#f0c8d0', '#e8e2d4', '#27407a', '#5a86b8', '#2f7a78', '#b8344a', '#8a6fb0'], ['#1f2c46', '#7a2f36', '#e9e6de', '#5f6b52', '#c9b697', '#34506b', '#b3262e']
    for q in S['raceDay']['crowd']:
        t_ = {'Tokyo Station': DARK, 'Chidorigafuchi': SPRING, 'Sakuradamon': PALACE, 'Nij\u016bbashi': PALACE}.get(q['name'])
        if t_: q['tops'] = t_
    S['raceDay']['hats'] = .22; S['streetPeople']['look']['hairs'] = [0, 0, 0, 0, 1, 1]; S['streetPeople']['hereLook']['hairs'] = [0, 0, 0, 1]
