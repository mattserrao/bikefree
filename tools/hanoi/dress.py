"""[hanoi treatment, 23 Dec 2026] Hanoi: what stands in the streets, and who. A chapter each its own things (kit.py); scooters stand in ranks, none on the move (owner)."""
import random
from hanoi.road import TWICE, at
from old_town import cut

OLD = ((330, 1240), (17690, 18980))      # the old quarter, out and home
LIFE = ['xemay5', 'trada', 'xemay4', 'quanpho', 'xemay3', 'chau', 'ganh', 'xemay5', 'hotoc', 'trada', 'cayquat', 'xemay4', 'bikes']


def apply(S, api):
    END = api['END']; R = random.Random(1010); T = S['street'] = {'kit': 'models/hanoi/street.json', 'signals': False, 'roofs': {'nearM': 70, 'maxH': 40}, 'zones': [], 'lamps': [], 'cars': [], 'fences': [], 'items': [], 'every': [], 'movers': []}; items, every = T['items'], T['every']
    streets = S['avenue']['streets']; mouth = lambda s, sd, pad=3: any(q['side'] == sd and abs(q['s'] - s) < q['hw'] + pad for q in streets); name = {1: 'right', -1: 'left'}
    kerb = lambda s, sd: at(s)[2] if sd < 0 else at(s)[5]; walk = lambda s, sd: at(s)[3] if sd < 0 else at(s)[6]
    from hanoi import lap
    M = lap()      # (nothing nearer than 4 m to the road's middle on any pass)
    twice = lambda s: any(a - 2 < s < b + 2 for a, b in TWICE)
    it = lambda a, s, sd, lat, **o: None if twice(s) or abs(M.find(*M.off(s, sd * lat))[1]) < 4.0 else items.append({'asset': a, 'atM': round(s, 1), 'side': name[sd], 'lat': round(lat, 2), 'r': .5, **o})
    ev = lambda a, b, things, sd, lat, step, **o: every.extend({'fromM': u, 'toM': v, 'assets': list(things), 'side': name[sd], 'lat': lat, 'everyM': step, **o} for u, v in cut(a, b, TWICE, 4))
    def lamps(a, b, kind, step, sides, off=.55):
        s = a + step * .4; k = 0
        while s < b:
            sd = sides[k % len(sides)]; d = next((d for d in (0, 4, -4, 8) if not mouth(s + d, sd, 1.5)), 0); it(kind, s + d, sd, kerb(s, sd) + off, rot=90 if kind == 'dencao' else 0); s += step; k += 1
    for a, b, kind, step, sides in ((8, 330, 'denpho', 17, (1, -1)), (330, 1250, 'denpho', 21, (1, -1)), (1250, 2560, 'denpho', 22, (1, -1)), (2560, 3440, 'denpho', 16, (1, -1)), (3440, 11000, 'dencao', 34, (1, -1)), (11000, 12080, 'denpho', 22, (1, -1)), (12080, 15840, 'denpho', 24, (1,)), (12080, 15770, 'denpho', 31, (-1,)), (15840, 16840, 'denpho', 22, (1, -1)), (16840, 17680, 'dencao', 28, (1, -1)), (17680, 19170, 'denpho', 21, (-1, 1))): lamps(a, b, kind, step, sides)
    # ---- the old quarter: silk lanterns over the street from house to house, poles and their wires down one side
    for a, b in OLD:
        k = 0
        for s in range(a + 14, b - 6, 24): items.append({'asset': f'denlong{k % 3}', 'atM': s, 'side': 'right', 'lat': 0, 'r': .1, 'face': 'along', 'foot': False}); k += 1
    for a, b, sd in ((345, 1230, -1), (1270, 2080, -1), (3700, 5900, -1), (11020, 12060, 1), (16260, 16820, -1), (17700, 18960, 1)):
        for s in range(a, b, 30): it('cotdien', s, sd, kerb(s, sd) + .5, face='along')
    for a, b in (*OLD, (1270, 2080), (11020, 12060), (16260, 16820)):
        for sd in (1, -1):
            ev(a + 6, b, R.sample(LIFE, len(LIFE)), sd, kerb(b - 1, sd) + 1.5, 9.5, spread=.4, turn=14, r=1.1)      # (b − 1: a street that begins without a pavement of its own had its pots on the road, 16.65)
            ev(a + 11, b, ['denchum', 'chau', 'denchum', 'cayquat'], sd, kerb(b - 1, sd) + walk(b - 1, sd) - .35, 14, r=.4)
    # ---- the avenues: ranks of scooters by the shops, tea under the lamps
    for a, b, sides in ((260, 330, (1,)), (3450, 5950, (-1,)), (4900, 5950, (1,)), (6840, 7940, (-1,)), (7960, 8410, (1, -1)), (8970, 9790, (-1,)), (9810, 10990, (1, -1)), (12100, 15830, (1,)), (15850, 16230, (1,))):
        for sd in sides: ev(a, b, ['xemay5', 'trada', 'xemay4', 'cayquat', 'xemay5', 'quanpho', 'bikes', 'xemay3', 'chau'], sd, kerb(a, sd) + 1.6, 15, spread=.4, turn=14, r=1.1)
    for s in (420, 700, 1120, 2300, 6250, 8900, 13350, 15300, 18330, 18820): it('xehoa', s, 1, kerb(s, 1) + 1.1, face='along', rot=20)      # (the flower bicycles: found by whoever looks)
    # ---- the dyke: the mosaic wall on the right, a lamp to each picture; the flower market and the gardens of peach and kumquat
    for a, b in ((3560, 4890), (6000, 7950)):
        k, s = 0, a
        while s < b:
            if not mouth(s, 1, 5): it(f'gomsu{k % 3}', s, 1, kerb(s, 1) + walk(s, 1) + .55); it('denhat', s, 1, kerb(s, 1) + walk(s, 1) - .35)
            s += 6.05; k += 1
    for s in range(6010, 6830, 13):
        if s % 3: it(f'hoa{s % 3}', s, -1, kerb(s, -1) + walk(s, -1) + 1.4)
        else: it('caphe', s, -1, kerb(s, -1) + walk(s, -1) + 1.4)
        it(('cayhoa', 'cayquat')[s % 2], s + 6.5, -1, kerb(s, -1) + 2.3)
    for l in (13, 17, 21, 26): ev(6010, 6830, ['cayhoa', 'cayhoa', 'cayquat'], -1, l, 4.6, spread=1, r=.8, turn=90, scales=[1.5, 2.1])
    for l in (10.5, 14.5, 19, 24, 30): ev(8975, 9790, ['cayhoa', 'cayhoa', 'cayhoa', 'cayquat'], 1, l, 4.4 + l * .06, spread=1.4, r=.8, turn=90, scales=[1.6, 2.4], flatM=2)      # Nhật Tân: peach trees in rows to the end of the light
    for s in range(8990, 9790, 40): items.append({'asset': f'denlong{s // 40 % 3}', 'atM': s, 'side': 'right', 'lat': 0, 'r': .1, 'face': 'along', 'foot': False}); it('hoa%d' % (s % 3), s + 17, 1, 9.6)
    # ---- the houses' bare ends towards the rider: street paintings, or a vine where there is less room (walls.json: from the drawn city; make it again when a row of houses moves)
    import json, os
    for k, (s, l, w, h, xz, yaw) in enumerate(json.load(open(os.path.join(api['ROOT'], 'tools/hanoi/walls.json')))['walls']):
        if h < 7.6: continue
        a = f'tranh{k % 4}' if w >= 5.4 else f'tranhh{k % 4}' if w >= 2.9 else 'hoagiay'
        items.append({'asset': a, 'atM': s, 'side': 'right' if l > 0 else 'left', 'lat': abs(l), 'r': .1, 'xz': xz, 'yaw': yaw, 'foot': False, 'scale': round(min(1.2, w / 5.4, (h - .6) / 7), 2) if w >= 5.4 else 1})
    # ---- Lạc Long Quân: a night market behind its gate, footbridges with flowers, lanterns by the hotels
    for s in (8424, 8912): items.append({'asset': 'congcho', 'atM': s, 'side': 'right', 'lat': 0, 'r': .1, 'face': 'along', 'foot': False})
    for i, s in enumerate(range(8436, 8906, 11)):
        for sd in (1, -1):
            if not mouth(s, sd, 4): it(('sapden', 'hoa0', 'quanpho', 'hoa1', 'sapden', 'quanpho', 'hoa2')[(i * 2 + (sd > 0)) % 7], s + (3 if sd > 0 else 0), sd, kerb(s, sd) + 2.3)
    for s in range(8446, 8900, 22): items.append({'asset': f'denlong{s // 22 % 3}', 'atM': s, 'side': 'right', 'lat': 0, 'r': .1, 'face': 'along', 'foot': False})
    for s in (7560, 10290): items.append({'asset': 'cauvuot', 'atM': s, 'side': 'right', 'lat': 0, 'r': .1, 'face': 'along', 'foot': False})
    # ---- company, and people on the pavements
    S['company'] = 5
    look = {'hairs': [0, 0, 0, 1, 1, 2], 'skin': ['#e6b98c', '#dcab7c', '#efc79c', '#c98f5e', '#d6a070'], 'jackets': .12, 'sleeves': .4, 'skirts': .22, 'caps': .12, 'packs': .10, 'shirts': ['#f4f1e8', '#c23b2e', '#e9c04c', '#5b8f7a', '#7fa6c9', '#e79aa6', '#2b4a78', '#23262d', '#d97a3a']}
    S['streetPeople'] = {'seed': 36, 'smooth': 1, 'look': look, 'zones': [{'fromM': a, 'toM': b, 'per100': n, 'walk': w, **o} for a, b, n, w, o in ((210, 330, 14, [1.4, 3], {}), (335, 925, 15, [2.0, 3.1], {}), (1100, 1245, 15, [2.0, 3.1], {}), (1255, 2085, 7, [1.6, 3.2], {}), (2570, 3010, 9, [1.5, 3.6], {}), (3190, 3430, 7, [1.5, 3.6], {}), (3450, 5950, 3.5, [1.4, 2.6], {}),
                             (6010, 6820, 13, [1.4, 2.8], {'side': 'left'}), (7960, 8420, 4, [1.4, 3.2], {}), (8430, 8905, 17, [.6, 1.6], {}), (8970, 9790, 10, [1.4, 3.2], {}), (9810, 10990, 4, [1.4, 3.2], {}), (11010, 12060, 6, [1.3, 2], {}), (12100, 15820, 6, [1.2, 2.2], {'side': 'right'}), (16460, 16830, 6, [1.5, 3], {}), (16850, 17670, 5, [1.6, 4.6], {}), (17690, 18900, 14, [2.0, 3.1], {}))]}
    # ---- trees: great rain trees along the shore road and Phan Đình Phùng, smaller ones between
    row = lambda a, b, l, sd, sp, e, **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .06, **({} if sd == 'both' else {'sides': sd}), **o}
    S['treeRows'] = [row(20, 250, 8.4, 'right', ('guamo0', 'saman0'), 26), row(1280, 2080, 6.6, 'right', ('guamo0', 'almendro0'), 34), row(2580, 2790, 7.6, 'right', ('guamo0', 'guamo1'), 19), row(3130, 3430, 7.6, 'right', ('guamo0', 'guamo1'), 19), row(2580, 2790, 8.6, 'left', ('guamo0', 'guamo1'), 24), row(3230, 3430, 8.6, 'left', ('guamo0', 'guamo1'), 24), row(3470, 5950, 6.6, 'left', ('almendro0', 'guamo0'), 38), row(7000, 8400, 7.2, 'both', ('almendro0', 'guamo0'), 34), row(8970, 9790, 7.2, 'left', ('almendro0', 'guamo0'), 30), row(9890, 10980, 7.4, 'both', ('saman0', 'guamo0'), 24), row(12100, 15820, 5.4, 'right', ('almendro0', 'guamo1'), 34), row(16860, 17670, 8.6, 'left', ('saman0', 'guamo0'), 19), row(16860, 17050, 8.6, 'right', ('saman0', 'guamo0'), 19), row(17262, 17670, 8.6, 'right', ('saman0', 'guamo0'), 19)]
    for b in S['boards']: b['front'] = True
