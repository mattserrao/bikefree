"""What the park is for on a fine day, all of it off the course: the Reservoir's gate house and its fountain, tennis, lunch on the grass, a pianist under the trees, rowers on the Lake, kites over the meadow. [second round, 24 Dec 2026]"""
from . import sights


def apply(S, api):
    W, pad, pinned, shift, lanes, R = (api[k] for k in ('W', 'pad', 'pinned', 'shift', 'lanes', 'R')); P = S['place']; V = S['viewLanes']; head = lambda m, lat: W.head(m) + (90 if lat < 0 else -90)
    put = lambda a, m, lat, turn=0, **o: P.append(pinned(a, *W.at(m, lat), head(m, lat) + turn, **{'clearM': 6, **o}))
    # the Reservoir: the gate house on its wall over the water, and the great jet playing far out, seen along the whole shore
    put('cq_gatehouse', 3516, -47, 14, yAbs=30.0, scale=1.25, clearM=16); V += lanes(*W.at(3516, -47), (3330, 3365, 3400, 3440, 3480), 13)
    m, lat = 3650, -112; S['jets'] = [{'lat': W.at(m, lat)[0], 'lon': W.at(m, lat)[1], 'waterM': 29.4, 'highM': 31, 'ring': 8, 'ringM': 10, 'ringHighM': 8, 'drops': 6000, 'reachM': 1300}]
    # tennis at the head of the Reservoir
    m, lat = 4040, -53; S['sites'].append(pad('view', *W.at(m, lat - 6), 70, 70, angle=round(W.head(m) % 180, 1), levelM=30.3)); put('cq_tennis', m, lat, yAbs=30.35, clearM=44, boxM=[62, 62]); V += lanes(*W.at(m, lat), (3960, 3985, 4010, 4040, 4070), 15)
    # tables in the grass, and the board beside a ball game
    for i, (m, lat, t) in enumerate(((4152, -19, 30), (4168, -26, -50), (4183, -18, 80), (4462, -19, 20), (4478, -25, 100), (6872, -19, 60), (6846, -26, 0), (2168, 17, 40), (2152, 23, -20), (9356, -17, 30))): put('cq_picnic' + 'ab'[i % 2], m, lat, t, clearM=5, y=.02)
    for m, h in S.pop('_h').items(): put('cq_scoreboard', m + 44, -62, 26, clearM=6, yAbs=h)
    # the pianist, on the grass by the boathouse, a ring of people round him
    put('cq_piano', 2106, -16.5, 12, clearM=8, y=.03, scale=1.12)
    # rowers on the Lake
    S['afloat'] = [{'asset': 'cq_rowboat' + 'abc'[i % 3], 'kind': 'boat', 'lat': W.at(m, lat)[0], 'lon': W.at(m, lat)[1], 'y': sights.LAKE + .06, 'headDeg': h, 'scale': 1.5, 'phase': round(i * .29 % 1, 2), 'heaveM': .03, 'pitchDeg': .8, 'rollDeg': 1.6, 'everyS': 4.6, 'goM': 15}
                   for i, (m, lat, h) in enumerate(((9128, -46, 200), (9170, -38, 150), (9185, -74, 60), (9215, -40, 215), (9240, -96, 120), (9150, -118, 20), (9330, -62, 250)))]
    # kites over the meadow
    S['kites'] = [{'atM': m, 'side': 'left', 'lat': l, 'upM': u, 'awayM': 16, 'toDeg': 70, 'sizeM': 3.4, 'paints': c} for m, l, u, c in ((4212, 46, 26, ['#e2453a', '#f6c53a']), (4240, 60, 34, ['#2f6fc4', '#f4f0e2']), (4292, 52, 30, ['#f6c53a', '#2f6fc4']), (4490, 50, 28, ['#e07a2c', '#7a3fa0']))]
    # leaves blown against the kerbs; the fans' paint at each place where they stand
    S['avenue'].update(leaves=1.9, leafFrom=3.9); S['raceDay'].update(paintMany=True, paint=[{'fromM': a, 'toM': b, 'perKm': 24, 'words': .8} for a, b in ((150, 330), (500, 600), (1330, 1410), (2300, 2600), (3560, 3660), (5600, 5880), (8390, 8470), (9390, 9560))])
    # along Fifth Avenue and Central Park West no two neighbours alike
    for z in S['cityBlocks']['zones']:
        if z['kind'] in ('fifth', 'prewar'): z['kind'] = 'parkside'
    # where a path comes down a steep bank to the road its last metres lie level
    S['sites'] += [pad('view', *W.at(m, lat), 13, 15, angle=round((W.head(m) + 90) % 180, 1), levelM=round(W.ele(m) - .15, 2)) for m, lat in ((9143, 14.5),)]
    # the ends of the arches' walls
    S['street']['items'] += [{'atM': round(m, 1), 'side': f['side'], 'asset': 'archpier', 'back': f['back']} for f in S['street']['fences'] if f['asset'] == 'archwall' for m in (f['fromM'], f['toM'])]
