"""The three great moments the owner chose: a carnival street party on the Ipanema front, hang gliders over the last bends, New Year's fireworks over the bay from the finish."""
import math
from .road import kerb

PARTY = (3760, 4060)


def apply(S, api):
    M, END, R, stand = api['M'], api['END'], api['R'], api['stand']; a, b = PARTY
    # the street party: an arch at each end, bunting over the road, the band's truck, giants among the dancers
    stand('rj_arco', a, .001, face='along', foot=False); stand('rj_arco', b, .001, face='along', foot=False)
    for i, s in enumerate(range(a + 16, b - 8, 16)): stand(f'rj_bandeiras{i % 2}', s, .001, face='along', foot=False)
    stand('rj_trio', a + 150, -(4.8 + 4.4), face='along'); stand('rj_trio', a + 232, -(4.8 + 4.4), face='along')
    for i, (s, l) in enumerate(((a + 40, -8.4), (a + 66, 9.0), (a + 96, -8.8), (a + 122, 9.0), (a + 182, 9.2), (a + 206, -8.2), (a + 262, 8.8), (a + 280, -8.6))): stand(f'rj_boneco{i % 4}', s, l, turn=R.uniform(-25, 25))
    for i, s in enumerate(range(a + 24, b - 6, 34)): stand('rj_tambor', s, -(7.2 if i % 2 else 10.5), turn=R.randrange(360))
    for i, s in enumerate(range(a + 6, b + 4, 6)): stand('rj_confete', s, R.uniform(-.8, .8), turn=R.choice((0, 180)), foot=False, up=.02)
    here = []      # rings of dancers on the promenade, a line of drummers before each truck
    for i, (s, l, n, r) in enumerate(((a + 28, -9.5, 7, 1.9), (a + 58, -10.5, 8, 2.2), (a + 84, -9.0, 6, 1.7), (a + 112, -10.6, 8, 2.2), (a + 196, -10.8, 8, 2.3), (a + 254, -10.4, 7, 2.0), (a + 290, -9.6, 7, 1.9))):
        x, z = (float(v) for v in M.off(s, l)); here += [{'x': round(x, 2), 'z': round(z, 2), 'r': r, 'w': .38 * (1 if i % 2 else -1), 'a': round(6.283 * k / n, 3), 'turn': 90, 'clip': 'cheer' if k % 2 else 'jump'} for k in range(n)]
    S['streetPeople']['here'] = here
    S['raceDay']['crowd'] += [{'fromM': u, 'toM': v, 'perM': 1.0, 'rows': 3, 'flags': .22, 'orange': .1, 'cheer': .97, 'name': 'Carnival'} for u, v in ((a + 8, a + 146), (a + 158, b - 9))]
    S['petals'] = {'zones': [{'fromM': a - 10, 'toM': b + 25, 'k': 1}], 'colors': ['#f7cf2c', '#e8559a', '#24a7ae', '#d8332e', '#f0802a', '#1f9a4c', '#ffffff'], 'count': 900}
    S['fireworks'] = {'atM': END - 10, 'side': 'left', 'lat': 60, 'reachM': 420, 'seconds': 40}
