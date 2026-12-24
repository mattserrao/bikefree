"""[shimanami treatment, 24 Dec 2026] Who is out, and what stands in the streets of the town: lamps, a few cars at the kerb of the wide stretches, people on the pavements, boats at the quay; the storm of petals at the castle (owner, 24 Dec: "Both")."""
from shimanami import CASTLE, QUAY, frame, lap, yaw
from shimanami.road import ROWS, kerb, walk

PALE = ['#f9dbe3', '#fdeef1', '#f3c5d1', '#ffffff', '#f6d0da']


def apply(S, api):
    M = lap(); T = S['street']; items = T['items']; END = api['END']; P, d, r = frame()
    it = lambda a, s, sd, lat, rot=0, **o: items.append({'asset': a, 'atM': round(s, 1), 'side': sd, 'lat': round(lat, 2), 'r': .5, 'rot': rot, **o})
    # lamps: at the crossings of the old rows, along the basin, down the last straight
    for (a, b), (c, _) in zip(ROWS, ROWS[1:]):
        if c - b < 40: [it('andon', b + 5.6, sd, 4.3) for sd in ('left', 'right')]; [it('andon', c - 5.6, sd, 4.3) for sd in ('left', 'right')]
    for k in range(9): it('andon', QUAY[0] + 6 + k * 26, 'left', 11.2)
    for s in range(27716, 28020, 26): it('andon', s, 'left', 4.9); it('andon', s + 13, 'right', 4.9)
    for s in range(28078, 28386, 26): it('andon', s, 'left', 4.9); it('andon', s + 13, 'right', 11.4)
    # fishing boats at the town's quay, one behind another
    from italy_scenes import put
    S['place'] = [q for q in S['place'] if not (q['asset'] in ('jp_jihan', 'jp_kuruma', 'jp_kei', 'jp_yatai', 'jp_nobori', 'jp_hanami') and q.get('atM', 0) > 25000) and not (q['asset'] == 'jp_tera' and 26500 < q.get('atM', 0) < 26900)]
    for k in range(6): s = QUAY[0] + 24 + k * 31; la, lo = M.spot(s, -20.5)[:2]; S['place'].append(api['pinned']('jp_gyosen', la, lo, round((yaw(M.dir(s)) * -1) % 360 + (180 if k % 2 else 0), 1) % 360, yAbs=.1, clearM=0, scale=1.15))
    for s, sd in ((27020, 'left'), (25773, 'right'), (26403, 'left')): it('jihans', s + 9, sd, 6.2 if sd == 'left' else 6.2)
    # people: on the pavements where no crowd stands
    S['streetPeople'] = {'seed': 81, 'oldTown': True, 'zones': [{'fromM': a, 'toM': b, 'per100': n} for a, b, n in ((25180, 25960, 8), (26216, 26916, 8), (27134, 27440, 7))] + [{'fromM': QUAY[0], 'toM': QUAY[1], 'side': 'left', 'per100': 16, 'walk': [7.6, 10.8]}, {'fromM': 26920, 'toM': 27130, 'per100': 10}]}
    # the storm of petals, from the turn to the finish; petals lie along the kerbs and drift on the moat
    S['petals']['zones'] = [q for q in S['petals']['zones'] if q['toM'] < 24000] + [{'fromM': 24930, 'toM': 25160, 'k': .6}, {'fromM': QUAY[0] - 20, 'toM': QUAY[1] + 20, 'k': .7}, {'fromM': 26900, 'toM': 27140, 'k': .35}, {'fromM': 27660, 'toM': END, 'k': 1}]; S['petals']['count'] = 760
    S['leafGust'] = {'zones': [{'fromM': 27930, 'toM': 28700, 'k': 1}, {'fromM': 5080, 'toM': 5400, 'k': .35}, {'fromM': 26000, 'toM': 26200, 'k': .3}], 'colors': PALE, 'windDeg': 250, 'mps': 7.5, 'count': 2600, 'sizeM': .062}
    R = S['raceDay']; R['crowd'] = [q for q in R['crowd'] if q['fromM'] < 1000] + [{**R['crowd'][0], 'fromM': a, 'toM': b, 'perM': p, 'rows': n, 'cheer': c, 'name': name} for a, b, p, n, c, name in ((27700, 28022, .55, 2, .85, 'Imabari'), (28024, 28170, .7, 2, .92, 'Imabari-jō'), (28210, 28392, 1.0, 2, .97, 'Finish'))]
    R['barriers'] = [{'fromM': 0, 'toM': 160}, {'fromM': 27960, 'toM': 28420}]
