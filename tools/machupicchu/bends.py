"""The fourteen bends: living rock on the hill's side, a low wall on the other, a numbered stone at each, and at every one of them something of its own."""
from . import fall, way
from .town import item
BENDS = [1800, 2006, 2456, 2851, 3511, 4131, 4719, 5269, 5819, 6279, 6614, 7114, 7559, 8019]; TURN = {m: (1 if (way.head(m + 34) - way.head(m - 34)) % 360 < 180 else -1) for m in BENDS}      # +1: to the right
VIEWS = [(2640, 2830), (4360, 4540), (5500, 5650), (6420, 6590), (7380, 7545)]      # where one looks straight down on the bridge and the river
OPEN = [(7000, 7100), (7880, 8010), (8290, 8330)]      # where the citadel shows for the first time


def apply(S, api):
    it = item(S); out = lambda m: 'left' if TURN[m] > 0 else 'right'; ins = lambda m: 'right' if TURN[m] > 0 else 'left'
    for k, m in enumerate(BENDS): it(f'curva{k + 1}', m - 14, out(m), 6.0, face='road', rot=(-38 if out(m) == 'right' else 38), scale=1.15)
    # rock and ferns
    legs = [(a + 30, b - 30) for a, b in zip([1822] + BENDS[1:], BENDS[1:] + [8560])]; S['ledgeRock'] = {'spans': [[a, b] for a, b in legs if b - a > 60], 'footM': 5.5, 'edgeM': 4.2, 'maxM': 7.5, 'tall': [[3130, 3420, 12], [4180, 4300, 11], [5000, 5100, 13], [5880, 6200, 11], [6660, 6900, 12], [8090, 8250, 11]], 'level': [[0, way.END]],
                       'gaps': [[m - 21, m + 21] for m in (c[2] for c in fall.CROSS)], 'color': '#3b3e37', 'color2': '#6b685c', 'green': ['#2a4716', '#6c8c32'], 'plants': 1, 'lip': 1.2,
                       'chapters': [[0, {'tint': '#d8c8a4', 'grow': -.05, 'plants': .8, 'vines': .14}], [3300, {'tint': '#c2c8b4', 'grow': .10, 'plants': 1.3, 'vines': .3, 'red': .10}], [5100, {'tint': '#a9b0a4', 'grow': .24, 'plants': 1.5, 'vines': .42, 'red': .22}], [6900, {'tint': '#d6d2c2', 'grow': -.06, 'plants': .8, 'vines': .12, 'red': .30}]]}
    # the water goes under the road between low walls
    for s, y, m in fall.CROSS: [it('pretil', m, sd, 5.0, face='road') for sd in ('left', 'right')]
    g = lambda a, m, sd, l, **o: it(a, m, sd, l, **{'face': 'road', **o})
    g('carreta', 2442, out(2456), 7.2, rot=20); g('frutas', 2470, out(2456), 8.4); g('escobar', 2700, 'right' if way.X[2700] else 'right', 5.6) if False else None
    g('orquideas', 3492, out(3511), 9.2, rot=(-28 if out(3511) == 'right' else 28)); g('gallito', 4112, out(4131), 6.6, rot=20); g('nicho', 4702, out(4719), 8.0, rot=(-28 if out(4719) == 'right' else 28)); g('gigante', 5800, out(5819), 8.6, face='along', rot=24)
    g('llama', 7988, 'right', 1.9, rot=0, face='along') if False else None
    # a boulder or two inside most bends, so that each turns round something
    for k, m in enumerate(BENDS[1:]): it(f'canto{(k * 2) % 3}', m, ins(m), 8.6, rot=k * 77 % 360, scale=(.62, .9, .7)[k % 3])
