"""Colour beside the road, a kind to each height: heliconias in the gorge, pink orchids and ferns on the first bends, fire-coloured ones in the thick of the cloud, bromeliads and lilac above it, yellow slippers up at the moss; ferns lean over the wall."""
import random
from . import fall, stairs, way
from .bends import BENDS, FINDS, VIEWS
from .forest import valley
from .town import item
BY = [(470, 1740, ('heliconia', 'heliconia', 'mata', 'orqrosa'), 21), (1830, 3300, ('heliconia', 'orqrosa', 'mata', 'mata'), 24), (3300, 4600, ('orqrosa', 'orqlila', 'bromelia', 'mata'), 19), (4600, 5900, ('orqfuego', 'bromelia', 'mata', 'orqfuego'), 19), (5900, 7150, ('bromelia', 'orqlila', 'mata', 'orqrosa'), 23), (7150, 8470, ('zapatito', 'bromelia', 'zapatito', 'mata'), 23), (8568, 8740, ('zapatito', 'orqrosa'), 16)]


def apply(S, api):
    it = item(S); R = random.Random(5); keep = [(m, 7) for _, _, m in stairs.CROSS] + [(c[2], 14) for c in fall.CROSS] + [(m, 9) for m, _ in FINDS.values()] + [(1752, 60), (1552, 14)]
    for a, b, kinds, every in BY:
        m = a + 5.; k = 0
        while m < b:
            ok = all(abs(m - q) > r for q, r in keep); up = ('left' if valley(m) > 0 else 'right') if m > 1830 else 'left'
            if ok:      # in twos and threes, as things seed themselves
                for j in range(R.choice((1, 2, 3))):
                    q = kinds[(k + (j == 2)) % len(kinds)]; lat = R.uniform(5.7, 6.8) + .9 * (j % 2) + (.8 if m < 1740 else 0); it(q, m + j * R.uniform(1.3, 2.1), up, lat, scale=round(R.uniform(.8, 1.25), 2), rot=R.randrange(360), face='road')
                if m > 1830 and k % 2 == 0 and m < 8470: it('mata', m + 6, 'right' if up == 'left' else 'left', R.uniform(6.1, 6.7), scale=round(R.uniform(.7, 1.0), 2), rot=R.randrange(360), face='road')
            k += 1; m += every * R.uniform(.6, 1.5)
    for m in BENDS[1:]:      # a bed of them where every bend is looked into
        o = 'left' if (way.head(m + 9) - way.head(m - 9)) % 360 < 180 else 'right'; kinds = next(q[2] for q in BY if q[0] <= m < q[1])
        for j in range(7): it(kinds[j % 2 if j < 5 else 2], m - 9 + j * 3, o, 6.0 + .7 * (j % 2), scale=1.15, rot=j * 50, face='road')
