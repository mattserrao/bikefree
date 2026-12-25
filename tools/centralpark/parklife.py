"""What the park is for on a fine day, all of it off the course: the Reservoir's gate house and its fountain, tennis, lunch on the grass, a pianist under the trees, rowers on the Lake, kites over the meadow. [second round, 24 Dec 2026]"""
from . import sights


def apply(S, api):
    W, pad, pinned, shift, lanes, R = (api[k] for k in ('W', 'pad', 'pinned', 'shift', 'lanes', 'R')); P = S['place']; V = S['viewLanes']; head = lambda m, lat: W.head(m) + (90 if lat < 0 else -90)
    put = lambda a, m, lat, turn=0, **o: P.append(pinned(a, *W.at(m, lat), head(m, lat) + turn, **{'clearM': 6, **o}))
    # small things stand on the flattest ground near their place: (metre, m from the drive), looked for up to 14 m along and 5 m out
    from polish.banks import Banks
    B = Banks('centralpark')
    def flat(m, lat, r=2.4):
        sd = 1 if lat > 0 else -1; g = lambda a, b: W.ele(a) + float(B.off(a, b)); best = None
        for dm in range(-14, 15, 2):
            for dl in (0, 1, 2, 3, 4, 5):
                a, b = m + dm, lat + sd * dl; h = [g(a + u, b + v) for u in (-r, 0, r) for v in (-r, 0, r)]; c = max(h) - min(h) + abs(dm) * .012 + dl * .03
                if best is None or c < best[0]: best = (c, a, b)
        return best[1:]
    # the Reservoir: the gate house on its wall over the water, and the great jet playing far out, seen along the whole shore
    put('cq_gatehouse', 3516, -47, 14, yAbs=30.0, scale=1.25, clearM=16); V += lanes(*W.at(3516, -47), (3330, 3365, 3400, 3440, 3480), 13)
    m, lat = 3650, -112; S['jets'] = [{'lat': W.at(m, lat)[0], 'lon': W.at(m, lat)[1], 'waterM': 29.4, 'highM': 31, 'ring': 8, 'ringM': 10, 'ringHighM': 8, 'drops': 6000, 'reachM': 1300}]
    # tennis at the head of the Reservoir
    m, lat = 4040, -40; S['sites'].append(pad('view', *W.at(m, lat - 6), 70, 70, angle=round(W.head(m) % 180, 1), levelM=30.3)); put('cq_tennis', m, lat, yAbs=30.35, clearM=44, boxM=[62, 62]); V += lanes(*W.at(m, lat), (3960, 3985, 4010, 4040, 4070), 15)
    # tables in the grass, and the board beside a ball game
    for i, (m, lat, t) in enumerate(((4128, -15, 30), (4146, -21, -50), (4168, -15, 80), (4244, 15.5, 60), (4400, 15.5, 20), (4415, 21, -40), (4452, -15, 20), (4468, -20, 100), (4486, -14.5, 60), (4622, -15, 70), (4636, -21, 0), (4672, -14.5, 10), (4694, 15.5, 50), (4776, 16, -20), (6872, -16, 60), (6850, -22, 0), (2212, 17, 40), (8772, 15.5, 30), (9356, -16, 30))): put('cq_picnic' + 'ab'[i % 2], *flat(m, lat), t, clearM=5, y=.02, scale=1.25)
    for m, h in S.pop('_h').items(): put('cq_scoreboard', m + 44, -62, 26, clearM=6, yAbs=h)
    # the pianist, on the grass by the boathouse, a ring of people round him
    put('cq_piano', 2097, -13.2, 6, clearM=9, y=.03, scale=1.35)
    # a jazz band by the Mall, snack carts where people stop, painters before the waters  [third round]
    [put('cq_band', *flat(m, lat, 3.8), t, clearM=9, y=.02, scale=1.3) for m, lat, t in ((1716, 14.5, -14), (7070, 15, -14))]; [put('cq_chess', *flat(m, lat, 3), t, clearM=7, y=.0, scale=1.25) for m, lat, t in ((988, -14.5, 14), (3836, -14, 16), (7332, -15, 16))]; V += lanes(*W.at(1716, 14.5), (1640, 1660, 1680, 1700), 9, start=11, step=6)
    for a, m, lat, t in (('cq_carta', 1262, 13.4, -22), ('cq_cartb', 3240, -13.6, 20), ('cq_cartb', 6466, 13.6, -20), ('cq_carta', 7236, 13.6, -20), ('cq_cartb', 8690, -13.8, 20)): put(a, *flat(m, lat), t, clearM=6, y=.0, scale=1.25)
    for m, lat, t in ((5372, 15, 150), (6618, 14.5, 160), (3905, -14, 160), (7850, -13.5, 170), (9330, -14, 170)): put('cq_easel', *flat(m, lat, 1.2), t, clearM=4, scale=1.25)
    V += [{'lat': a, 'lon': o, 'widthM': 13} for m in (6596, 6610, 6624, 6638, 6652) for r in (15, 26) for a, o in [W.at(m, r)]]      # (no wild willow before the Pool)
    # rowers on the Lake
    S['afloat'] = [{'asset': 'cq_sail' + ('', 'b', 'c')[i % 3], 'kind': 'boat', 'lat': q[0], 'lon': q[1], 'y': y, 'headDeg': h, 'scale': 1.0, 'phase': round(i * .37 % 1, 2), 'heaveM': .02, 'pitchDeg': 1, 'rollDeg': 5, 'everyS': 3.8, 'goM': 3.2} for i, (q, h, y) in enumerate(S.pop('_boats'))] + [{'asset': 'cq_rowboat' + 'abc'[i % 3], 'kind': 'boat', 'lat': W.at(m, lat)[0], 'lon': W.at(m, lat)[1], 'y': sights.LAKE + .06, 'headDeg': h, 'scale': 1.5, 'phase': round(i * .29 % 1, 2), 'heaveM': .03, 'pitchDeg': .8, 'rollDeg': 1.6, 'everyS': 4.6, 'goM': 15}
                   for i, (m, lat, h) in enumerate(((9128, -46, 200), (9170, -38, 150), (9185, -74, 60), (9215, -40, 215), (9240, -96, 120), (9150, -118, 20), (9330, -62, 250)))]
    # kites over the meadow
    S['kites'] = [{'atM': m, 'side': sd, 'lat': l, 'upM': u, 'awayM': 12, 'toDeg': d, 'sizeM': 4.6, 'paints': c} for m, sd, l, u, d, c in ((4262, 'left', 22, 13, 20, ['#e2453a', '#f6c53a']), (4318, 'left', 30, 17, 10, ['#2f6fc4', '#f4f0e2']), (4352, 'right', 20, 15, -10, ['#f6c53a', '#e07a2c']), (4690, 'left', 19, 13, 15, ['#f6c53a', '#2f6fc4']), (4722, 'right', 19, 16, -10, ['#e2453a', '#f4f0e2']), (4760, 'left', 24, 18, 5, ['#e07a2c', '#7a3fa0']))]
    # leaves blown against the kerbs; the fans' paint at each place where they stand
    S['avenue'].update(leaves=1.9, leafFrom=3.9); S['raceDay'].update(paintMany=True, paint=[{'fromM': a, 'toM': b, 'perKm': 24, 'words': .8} for a, b in ((150, 330), (500, 600), (1330, 1410), (2300, 2600), (3560, 3660), (5600, 5880), (8390, 8470), (9390, 9560))])
    # along Fifth Avenue and Central Park West no two neighbours alike
    for z in S['cityBlocks']['zones']:
        if z['kind'] in ('fifth', 'prewar'): z['kind'] = 'parkside'
    # where a path comes down a steep bank to the road its last metres lie level
    S['sites'] += [pad('view', *W.at(m, lat), 13, 15, angle=round((W.head(m) + 90) % 180, 1), levelM=round(W.ele(m) - .15, 2)) for m, lat in ((9143, 14.5),)]
    # nothing stands in an outcrop: no fence, bench or heap of leaves
    for q in P:
        if q['asset'] in ('cq_wornrockcat', 'cq_wornrockoa', 'cq_wornrockob', 'cq_wornrockoc', 'cq_wornrockod'): S.setdefault('_rocks', []).append(q)
    api['clear'](S, S.pop('_rocks'))
    # the ends of the arches' walls
    S['street']['items'] += [{'atM': round(m, 1), 'side': f['side'], 'asset': 'archpier', 'back': f['back']} for f in S['street']['fences'] if f['asset'] == 'archwall' for m in (f['fromM'], f['toM'])]
