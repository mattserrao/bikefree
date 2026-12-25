"""The pass: a small busy place, bigger than in life (the owner's choice): shops and a tea house in a row, the pass's stone, flags, the peak behind, cloud pouring over the ridge beside it."""
import math
from tichka.ground import PEAK
from tichka.land import LOOK


def apply(S, api):
    R, W, END, FIN = api['R'], api['W'], api['END'], api['FIN']; items = S['roadKit']['items']; it = lambda a, m, sd, lat, **o: items.append({'asset': a, 'atM': round(m, 1), 'side': sd, 'lat': round(lat, 1), **o})
    for sd in ('left', 'right'): it('arche', 30572, sd, 9.4, foot=False)
    for k, m in enumerate(range(30590, 30940, 24)): it(f'fanion{k % 3}', m, ('left', 'right')[k % 2], 8.6)
    for m, a in zip((30602, 30614, 30627, 30647), ('hanut0', 'hanut1', 'dar3', 'hanut2')): it(a, m, 'left', 14, foot=False)
    for m, a in zip((30690, 30701, 30712, 30722, 30732), ('dar1', 'hanut6', 'hanut4', 'dar0', 'hanut5')): it(a, m, 'left', 14.5, foot=False)
    for m, a in zip((30606, 30617, 30628), ('dar4', 'hanut5', 'hanut1')): it(a, m, 'right', 14, foot=False)
    for m, a in zip((30822, 30834, 30846), ('hanut4', 'dar7', 'hanut5')): it(a, m, 'right', 15, foot=False)
    m = 30650      # the outer side of the bend: the row the road runs straight at
    for a, w in (('hanut0', 8.0), ('dar5', 7.4), ('hanut3', 9.6), ('dar2', 10.0), ('hanut6', 8.2), ('dar0', 8.6), ('hanut2', 8.8), ('dar6', 9.2)): it(a, m + w / 2, 'right', 15.5, foot=False); m += w + 2.6
    for m, a in zip((30806, 30818, 30830, 30842, 30854), ('dar4', 'hanut1', 'dar3', 'hanut6', 'dar1')): it(a, m, 'left', 15, foot=False)
    it('auberge', 30880, 'right', 17, foot=False); it('borne', 31006, 'left', 11.5, face='along', rot=172, foot=False)
    [it('ligne', 30652 + 8 * k, 'left', 13) for k in range(3)]; [it('potrow', 30640 + 4.4 * k, 'right', 13) for k in range(7)]; it('ammonite', 30680, 'left', 13, rot=16); [it(f'stall{k % 4}', 30744 + 7 * k, 'left', 13.5) for k in range(5)]; it('khaima', 30900, 'left', 18, rot=6)
    # where the ride looks
    la, lo = W.ll(W.pos(W.end)[0] + math.sin(math.radians(PEAK[0])) * PEAK[1], W.pos(W.end)[1] + math.cos(math.radians(PEAK[0])) * PEAK[1])
    S['sights'] = [{'name': 'The peak behind the pass', 'lat': round(float(la), 6), 'lon': round(float(lo), 6), 'topM': PEAK[2], 'wideM': 3200}, {'name': 'The bends of Tichka', 'lat': round(float(W.at(24200)[0]), 6), 'lon': round(float(W.at(24200)[1]), 6), 'topM': 1950, 'wideM': 500}]
    # the cloud: it banks up behind the ridges past the last bends and pours over the saddle between the two snow mountains, and over the long ridge left of it
    ex, ey = W.pos(30500); at = lambda deg, d: [round(float(v), 5) for v in W.ll(ex + math.sin(math.radians(deg)) * d, ey + math.cos(math.radians(deg)) * d)]
    S['cloudFall'] = [{'path': [at(252, 3300), at(248, 2700), at(245, 2150), at(242, 1700), at(239, 1300), at(234, 950), at(228, 720)], 'widthM': [800, 760], 'count': 520, 'sizeM': [130, 300], 'mps': 12, 'deepM': 120, 'seed': 153, 'keys': [[27600, 0], [28600, 1]]},
                      {'path': [at(196, 2300), at(198, 1850), at(200, 1450), at(202, 1150), at(204, 900), at(207, 700)], 'widthM': [1100, 1000], 'count': 420, 'sizeM': [130, 280], 'mps': 11, 'deepM': 90, 'seed': 911, 'keys': [[28300, 0], [29300, 1]]}]
    S['raceDay'].update(look=LOOK, mild=True, ownLook=True, trousers=True, hats=.12, tops=LOOK['shirts'] + ['#e8d8b8', '#f4f2ea', '#8a6a4a', '#6a4a36']); S['raceDay'].pop('winter', None); S['raceDay']['kom'] = [{**S['raceDay']['kom'][0], 'atM': 30575}]      # (its gate stands between the two towers: nothing before the peak at the finish)
    for c in S['raceDay']['crowd']:
        if c['fromM'] > 30000: c.update(rows=2, perM=.8)
    S['noGantryM'] = [*S.get('noGantryM', []), 30990]
    for m in range(30586, 31004, 5):      # among them the people of the mountain in their long coats
        for sd in ('left', 'right'):
            if R.random() < .72: it(f'gens{R.randrange(8)}', m + R.uniform(-2, 2), sd, R.uniform(6.7, 7.8), rot=R.randrange(-25, 26), scale=round(R.uniform(1.0, 1.1), 2)); S['people'] = {'region': 'maghreb', 'tempC': 12}
    S['finishView'].update(bearingDeg=PEAK[0], side='right', liftM=4, pitchDeg=5, pushM=4)
    from tichka.land import clear; clear(S, W)
    # trodden ground: no bush grows up through a floor, a stall or a house
    WIDE = {'dar': 5.2, 'han': 5.6, 'sta': 3.6, 'kas': 13, 'aub': 11, 'azi': 4, 'moi': 6, 'kha': 5.4, 'air': 5.8, 'the': 1.6, 'ass': 1.8, 'org': 2.6, 'pot': 2.4, 'ban': 0, 'ruc': 4.6, 'fou': 4, 'pui': 1.6}
    bare = [[10583 + d, l, 5.6] for d in (-13, -4.5, 4.5, 13) for l in (16.5, 27)] + [[10583, 22, 7]]
    for q in S['roadKit']['items']:
        r = WIDE.get(q['asset'][:3], 0)
        if r and 'll' not in q: sg = -1 if q['side'] == 'left' else 1; bare.append([q['atM'], round(sg * (q['lat'] + (r * .55 if q['asset'][:3] in ('dar', 'han', 'kas', 'aub', 'azi') else 0)), 1), round(r * q.get('scale', 1), 1)])
    S['roadKit']['bare'] = bare
