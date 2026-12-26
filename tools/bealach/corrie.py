"""The corrie: the sculpted rock of both walls (rock_kit.py), Skye in the same file, the four hairpins held up by pale coped walls, fallen rock along the ramp."""
import random
from . import plan as P, way


def apply(S, api):
    L = lambda x, z: [round(float(v), 6) for v in way.latlon(x, z)]
    S['sculptedRock'] = {'file': 'models/bealach/rock.bin.gz', 'nearM': 230, 'farM': 800, 'reachM': 4200, 'phone': {'_vrachosbeds': .3, '_skye': .6}}
    S['place'] = [q for q in S['place'] if q['asset'] not in ('gb_buttress', 'gb_grid', 'gb_kerb', 'gb_snowpole', 'gb_passing', 'gb_boat', 'gb_phone', 'gb_toposcope')]
    c, s_ = L(1900, 700), L(-14090, -300); S['sights'] = [{'name': 'Sgùrr a’ Chaorachain', 'lat': c[0], 'lon': c[1], 'topM': 760, 'wideM': 1300}, {'name': 'Skye', 'lat': s_[0], 'lon': s_[1], 'topM': 1010, 'wideM': 8000, 'minDeg': 3}]
    a, b = P.STACK; wall = {'color': '#8d8074', 'cope': '#d8cdbb', 'offM': 5.3, 'parapetM': .62, 'leanM': .20, 'maxM': 9, 'pierM': 0, 'minDropM': .7, 'verge': '#77695a', 'earth': True, 'coursesM': .62, 'nearM': 4.6, 'closeM': 16}
    S['terraceWalls'] = [{'fromM': a, 'toM': b, 'side': sd, **wall} for sd in ('left', 'right')]
    marks = [a - 7, *P.TIPS, b + 7]; S['groundMesh'] = {**S['groundMesh'], 'easeM': [5.4, 14], 'terraces': [[p + 7, q - 7] for p, q in zip(marks, marks[1:]) if q - p > 24], 'wallFeet': True}
    S['hairpinWalls'] = {'minDropM': 1.2, 'parapetM': .10, 'color': '#8d8074', 'courses': True, 'skip': [[a - 60, b + 60]]}
    # ---- crags and fallen blocks: the ramp's hill side above all, then the high moor
    S['kits'].append('models/britain/rocks.json'); R = random.Random(77); put = lambda k, m, sd, l, rot, sc: S['place'].append({'asset': k, 'atM': m, 'side': sd, 'lateralM': round(l, 1), 'facing': 'road', 'turn': rot, 'scale': sc, 'clearM': 0, 'pinned': True})
    ok = lambda m, sd, l, need=6.8: way.near(*way.plan(m, l if sd == 'right' else -l))[0] > need
    for i, m in enumerate(range(5040, 9440, 118)):
        m += R.randrange(-30, 30); sd = 'right' if m > 6500 or i % 3 else 'left'; j = R.randrange(4); sc = round(R.uniform(1.0, 1.55), 2); l = (10., 13., 16., 9.)[j] * sc ** .8 + R.uniform(-.5, 4)
        if ok(m, sd, l, 9): put('br_crag' + 'abcd'[j], m, sd, l, round(R.uniform(-14, 14), 1), sc)
        for _ in range(R.randrange(3, 7)):
            s = R.uniform(.5, 1.9) if m > 6800 else R.uniform(.45, 1.2); o = 5.6 + 1.9 * s + R.uniform(0, 14); q = round(m + R.uniform(-34, 34), 1)
            if ok(q, sd, o, 5.4 + 1.7 * s): put('br_rock' + 'abc'[R.randrange(3)], q, sd, o, R.randrange(360), round(s, 2))
    for m in range(10480, 17100, 62):
        for sd in ('left', 'right'):
            if R.random() < .62:
                s = R.uniform(.4, 1.25); o = R.uniform(7.5, 34)
                if ok(m, sd, o, 5.4 + 1.7 * s): put('br_rock' + 'abc'[R.randrange(3)], round(m + R.uniform(-28, 28), 1), sd, o, R.randrange(360), round(s, 2))
        if R.random() < .30:
            sd = R.choice(('left', 'right')); j = R.randrange(4); sc = round(R.uniform(.75, 1.15), 2); l = (10., 13., 16., 9.)[j] * sc + 2.5
            if ok(m, sd, l, 9): put('br_crag' + 'abcd'[j], m, sd, l, round(R.uniform(-14, 14), 1), sc)
