"""The fourteen bends: living rock on the hill's side, a low wall on the other, a numbered stone at each, and at every one of them something of its own."""
from . import fall, way
from .forest import valley
from .town import item, rock
FINDS = {}      # (name: its metre and side)
BENDS = [1800, 2006, 2456, 2851, 3511, 4131, 4719, 5269, 5819, 6279, 6614, 7114, 7559, 8019]; TURN = {m: (1 if (way.head(m + 9) - way.head(m - 9)) % 360 < 180 else -1) for m in BENDS}      # +1: to the right
VIEWS = [(2640, 2830), (4360, 4540), (5500, 5650), (6420, 6590), (7380, 7545)]      # where one looks straight down on the bridge and the river
OPEN = [(7000, 7100), (7880, 8010)]      # where the citadel shows for the first time


def apply(S, api):
    P, put = S['place'], api['put']; it = item(S); out = lambda m: 'left' if TURN[m] > 0 else 'right'; ins = lambda m: 'right' if TURN[m] > 0 else 'left'
    up = lambda m: 'left' if valley(m) > 0 else 'right'
    for k, m in enumerate(BENDS): it(f'curva{k + 1}', m - 15, out(m) if k else 'left', 5.6, face='along', rot=180 + (12 if out(m) == 'right' else -12), scale=1.1)      # (its number to whoever comes)
    # rock and ferns
    legs = [(a + 30, b - 15) for a, b in zip([1880] + BENDS[1:], BENDS[1:] + [8560])]; S['ledgeRock'] = {'spans': [[a, b] for a, b in legs if b - a > 60], 'footM': 5.5, 'edgeM': 4.2, 'maxM': 7.5, 'minM': .35, 'tall': [[3130, 3420, 12], [4180, 4300, 11], [5000, 5100, 13], [5880, 6200, 11], [6660, 6900, 12], [8090, 8250, 11]], 'level': [[0, way.END]],
                       'gaps': [[m - 21, m + 21] for m in (c[2] for c in fall.CROSS)], 'color': '#3b3e37', 'color2': '#6b685c', 'green': ['#2a4716', '#6c8c32'], 'plants': 0, 'lip': 0,
                       'chapters': [[0, {'tint': '#d8c8a4', 'grow': -.05, 'plants': .8, 'vines': .14}], [3300, {'tint': '#c2c8b4', 'grow': .10, 'plants': 1.3, 'vines': .3, 'red': .10}], [5100, {'tint': '#a9b0a4', 'grow': .24, 'plants': 1.5, 'vines': .42, 'red': .22}], [6900, {'tint': '#d6d2c2', 'grow': -.06, 'plants': .8, 'vines': .12, 'red': .30}]]}
    S['mountainRoad'].pop('chevrons', None); S['boards'] = [b for b in S['boards'] if b['kind'] not in ('warn', 'limit')]; S['hairpinWalls'] = {'minDropM': 3, 'parapetM': .5, 'color': '#8f897b', 'courses': True}
    # the water goes under the road between low walls
    for s, y, m in fall.CROSS: [it('pretil', m, sd, 5.0, face='road') for sd in ('left', 'right')]
    g = lambda a, m, sd, l, **o: it(a, m, sd, l, **{'face': 'road', **o})
    FINDS.update(pena=(3398, up(3398)), nicho=(4640, up(4640)), gigante=(5742, up(5742)), oso=(6712, up(6712)))
    g('carreta', 2446, out(2456), 6.6, face='along', rot=160); g('frutas', 2438, ins(2456), 7.4, rot=0)
    m, sd = FINDS['pena']; P.append(put('mp_pena_wornrock', m, sd, 7.4, facing='road', clearM=7, keep=True, y=-.3)); g('orquideas', m, sd, 7.4)
    g('gallito', 4106, 'left' if valley(4106) < 0 else 'right', 5.9, rot=-20); g('nicho', FINDS['nicho'][0], FINDS['nicho'][1], 7.7, scale=1.45, tilt=False); g('gigante', FINDS['gigante'][0], FINDS['gigante'][1], 7.6, rot=4); S['roadKit']['lie'] = {**S['roadKit'].get('lie', {}), 'gigante': 13}
    m, sd = FINDS['oso']; rock(P, put, 2, m, sd, 8.6, 20, .62); P.append(put('mp_oso', m, sd, 7.6, y=1.35, rot=60, scale=1.35, clearM=3, keep=True, overRoad=True))
    for m in (6398, 7356): it('escobar', m, 'right' if valley(m) > 0 else 'left', 5.0, face='away')
    S['ledgeRock']['gaps'] += [[m - h, m + h] for (m, _), h in ((FINDS['pena'], 7), (FINDS['nicho'], 4.5), (FINDS['gigante'], 9), (FINDS['oso'], 6))]; S['ledgeRock']['bare'] = [[2650, 2795], [7000, 7100], [7880, 8010]]      # (no leaves before the raised camera)
    # a boulder or two inside most bends, so that each turns round something
    for k, m in enumerate(BENDS[1:]): rock(P, put, (k * 3) % 4, m, ins(m), 8.8, k * 77 % 360, (.7, .95, .62, .8)[k % 4])
    # the cut rock begins behind a boulder with ferns round it, not with a sawn end
    for k, (a, b) in enumerate(S['ledgeRock']['spans']):
        m = a + 1; sd = up(a + 12); rock(P, put, (0, 2, 1)[k % 3], m, sd, 8.2, k * 61 % 360, .8 + .15 * (k % 3)); [it('mata', m + d, sd, l, rot=d * 40 + k * 50, face='road') for d, l in ((-3.2, 6.6), (2.4, 6.0))]
    # what grows on the rock: ferns and rosettes in its cracks, thicker where the cloud hangs
    import random; R = random.Random(21)
    for a, b in S['ledgeRock']['spans']:
        m = a + 6.
        while m < b - 4:
            wet = 1 - min(1, abs(m - 4700) / 2600)
            if not any(p - 2 < m < q + 2 for p, q in S['ledgeRock']['gaps']):
                y = R.choice((.5, 1.0, 1.7, 2.6, 3.4)); tall = any(p < m < q for p, q, _ in S['ledgeRock']['tall']); y += 2.5 * R.random() if tall else 0
                it('bromelita' if R.random() < .22 + .2 * wet else 'mata', m, up(m) if m < 8200 else 'left', 5.75 + .19 * y, up=round(y, 1), scale=round(R.uniform(.55, .95), 2), rot=R.randrange(360), face='road')
            m += R.uniform(3.2, 7.5) - 1.6 * wet
    # the small steps of the fall come out between boulders and ferns; the spring's wall leans on the bank
    for k, (_, _, m) in enumerate(fall.CROSS):
        if m in fall.BIG: continue
        for d in (-1, 1): rock(P, put, (k + (d > 0)) % 4, m + d * 6.6, up(m) if m < 8200 else 'left', 8.4, k * 71 + d * 40, .62 + .1 * (k % 3)); [it('mata', m + d * e, up(m) if m < 8200 else 'left', l, rot=k * 50 + e * 20, scale=.9, face='road') for e, l in ((4.6, 6.4), (8.8, 6.6))]
    m, sd = FINDS['nicho']
    for d, a, s in ((-3.6, 1, .72), (3.7, 2, .66)): rock(P, put, a, m + d, sd, 8.3, d * 50, s)
    for d in (-2.9, -4.6, 3.0, 4.8): it('mata', m + d, sd, 7.0, rot=d * 60, scale=.95, face='road')
