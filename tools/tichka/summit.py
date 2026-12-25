"""The pass: a small busy place, bigger than in life (the owner's choice): shops and a tea house in a row, the pass's stone, flags, the peak behind, cloud pouring over the ridge beside it."""
import math
from tichka.ground import PEAK
from tichka.land import LOOK


def apply(S, api):
    R, W, END, FIN = api['R'], api['W'], api['END'], api['FIN']; items = S['roadKit']['items']; it = lambda a, m, sd, lat, **o: items.append({'asset': a, 'atM': round(m, 1), 'side': sd, 'lat': round(lat, 1), **o})
    for sd in ('left', 'right'): it('arche', 30572, sd, 9.4, foot=False)
    for k, m in enumerate(range(30590, 30940, 24)): it(f'fanion{k % 3}', m, ('left', 'right')[k % 2], 8.6)
    for m, a in zip((30606, 30616, 30626.5, 30637), ('hanut0', 'hanut1', 'dar3', 'hanut2')): it(a, m, 'left', 14, foot=False)
    for m, a in zip((30690, 30701, 30712, 30722, 30732), ('dar1', 'hanut6', 'hanut4', 'dar0', 'hanut5')): it(a, m, 'left', 14.5, foot=False)
    for m, a in zip((30606, 30617, 30628), ('dar4', 'hanut5', 'hanut1')): it(a, m, 'right', 14, foot=False)
    for m, a in zip((30776, 30787, 30798), ('hanut0', 'dar7', 'hanut2')): it(a, m, 'right', 15, foot=False)
    it('auberge', 30880, 'right', 17, foot=False); it('borne', 30962, 'left', 13.5, rot=-24, foot=False)
    [it('ligne', 30652 + 8 * k, 'left', 13) for k in range(3)]; [it('potrow', 30640 + 4.4 * k, 'right', 13) for k in range(7)]; it('ammonite', 30680, 'left', 13, rot=16); [it(f'stall{k % 4}', 30744 + 7 * k, 'left', 13.5) for k in range(5)]; it('khaima', 30826, 'left', 21, rot=6)
    # where the ride looks
    la, lo = W.ll(W.pos(W.end)[0] + math.sin(math.radians(PEAK[0])) * PEAK[1], W.pos(W.end)[1] + math.cos(math.radians(PEAK[0])) * PEAK[1])
    S['sights'] = [{'name': 'The peak behind the pass', 'lat': round(float(la), 6), 'lon': round(float(lo), 6), 'topM': PEAK[2], 'wideM': 3200}, {'name': 'The bends of Tichka', 'lat': round(float(W.at(24200)[0]), 6), 'lon': round(float(W.at(24200)[1]), 6), 'topM': 1950, 'wideM': 500}]
    # the cloud: it comes up behind the ridge on the right of the last kilometres and spills down this side
    ex, ey = W.pos(30700); at = lambda deg, d: [round(float(v), 5) for v in W.ll(ex + math.sin(math.radians(deg)) * d, ey + math.cos(math.radians(deg)) * d)]
    S['cloudFall'] = [{'path': [at(176, 3900), at(180, 3300), at(186, 2700), at(194, 2100), at(204, 1650), at(216, 1300)], 'widthM': [900, 1300], 'count': 420, 'sizeM': [110, 270], 'mps': 11, 'deepM': 60, 'seed': 153, 'keys': [[27800, 0], [28800, 1]]}]
    S['raceDay'].update(look=LOOK, winter=True, trousers=True, tops=LOOK['shirts']); S['people'] = {'region': 'maghreb', 'tempC': 12}
    S['finishView'].update(bearingDeg=PEAK[0], side='right', liftM=4, pitchDeg=5, pushM=4)
