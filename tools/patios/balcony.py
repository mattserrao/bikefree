"""[patios treatment, 23 Dec 2026] The balcony over Bogotá, km 2.6–3.45: the reason for this climb. Seen three times: a first look on the bend at 2.7, the terrace of La Paloma at 2.9 (its doves go up as you come), and at 3.3, where the
road runs straight at the city, the great one: the name in letters, telescopes, stalls, balloons over the plain. No house or tree stands before it. The city: pk_ciudad's streets to the edge of the plain, and in front of them the towers
of Avenida Chile, Chicó, Santa Bárbara and the centre, taller and closer than they are."""
import json, math, os
from patios import lap

FAR = 'routes/scenes/patios-farcity.json'
# lat, lon, how many, storeys from–to, spread m: the real districts
TOWERS = [(4.6575, -74.0560, 18, 22, 50, 260), (4.6690, -74.0535, 14, 20, 44, 260), (4.6775, -74.0490, 26, 26, 62, 300), (4.6830, -74.0455, 18, 24, 56, 240), (4.6900, -74.0425, 18, 22, 50, 260), (4.6970, -74.0400, 18, 20, 48, 300), (4.7050, -74.0400, 14, 18, 40, 360), (4.7120, -74.0370, 12, 16, 34, 380), (4.6850, -74.0600, 16, 18, 40, 480), (4.6150, -74.0705, 16, 24, 60, 280), (4.6350, -74.0660, 10, 18, 40, 300)]


def skyline(ROOT):
    out, k = [], 0
    for la, lo, n, a, b, r in TOWERS:
        for i in range(n):
            k += 1; t = i * 2.39996 + k; q = r * math.sqrt((i + .5) / n); u = (k * 73 % 97) / 97; w = 18 + 12 * ((k * 31 % 17) / 17)
            out.append([round(la + q * math.sin(t) / 111320, 6), round(lo + q * math.cos(t) / 110950, 6), round(w, 1), round(a + (b - a) * u * (1.15 - .6 * q / r))])
    for i in range(340):      # brick blocks of four to eleven floors between them
        t = (i * .61803) % 1; u = (i * .75488 + .3) % 1; la = 4.650 + .066 * t; out.append([round(la, 6), round(-74.0475 - .024 * u - (4.712 - la) * .28, 6), 26 + i % 5 * 5, 4 + i * 7 % 8])
    out.sort(key=lambda q: -q[3]); json.dump({'format': 'bikefree-farcity-1', 'note': 'Bogotá from the hills: tools/patios/balcony.py', 'blocks': out}, open(os.path.join(ROOT, FAR), 'w'), separators=(',', ':'))


def apply(S, api):
    ROOT, END = api['ROOT'], api['END']; M = lap(); CB, T = S['cityBlocks'], S['street']; items = T['items']; skyline(ROOT)
    CB['far'] = {'file': FAR, 'kind': 'co-offices', 'storeys': [12, 30], 'floorM': 3.3, 'maxBlocks': 800, 'tileM': 2400}; CB['open'] = [{'fromM': 2330, 'toM': 3470, 'side': 'left', 'outM': 120}]
    S['cables'] = {**S.get('cables', {}), 'power': False}      # (a line of the map's hung across the valley)
    # the towers that stood in the view, and the old look-outs' own things
    S['place'] = [p for p in S['place'] if not p['asset'].startswith('pk_torre') and not ('atM' in p and 2300 < p['atM'] < 3480)]
    for p in S['place']:
        if p['asset'].startswith('pk_ciudad'): p['y'] = 11      # (the plain that phones draw lies some metres over the surveyed one: the streets were under it)
    it = lambda a, m, sd, lat, **o: items.append({'asset': a, 'atM': m, 'side': 'left' if sd < 0 else 'right', 'lat': lat, 'r': .5, 'keep': True, **o})
    # railings along the open side, on the terrace's edge
    import numpy as np
    from patios.road import outer
    def rail(a, b):      # pieces of 3 m end to end just inside the pavement's edge
        m = a
        while m < b:
            p = M.off(m, -outer(m, -1) + .22); k = float(np.hypot(*(M.off(m + 1, -outer(m + 1, -1) + .22) - p))) or 1; e = m + 3 / k; q = M.off(e, -outer(e, -1) + .22); c, u = (p + q) / 2, (q - p) / np.hypot(*(q - p)); mid = (m + e) / 2
            it('baranda', round(mid, 2), -1, round(outer(mid, -1) - .22, 2), xz=[round(float(c[0]), 2), round(float(c[1]), 2)], yaw=round(math.degrees(math.atan2(u[1], -u[0])), 1), foot=False); m = e
    for a, b in ((2644, 2800), (2852, 3022), (3212, 3448), (4500, 4604)): rail(a, b)
    for a, b in ((2700, 2730),): it('banca', 2706, -1, 6.4, rot=180); it('catalejo', 2716, -1, 6.6, rot=180); it('jugos', 2728, -1, 6.1); it('bicisuelo', 2738, -1, 6.4)
    # La Paloma
    for m, a, lat, o in ((2868, 'maceta0', 8.9, {}), (2874, 'jugos', 8.4, {}), (2881, 'mesas0', 8.0, {}), (2888, 'maceta1', 9.2, {}), (2894, 'mesas1', 8.0, {}), (2901, 'catalejo', 9.3, {'rot': 180}), (2906, 'placa', 9.1, {'rot': 180}), (2911, 'catalejo', 9.3, {'rot': 180}), (2917, 'banca', 9.0, {'rot': 180}), (2923, 'maceta2', 9.2, {}), (2930, 'mesas2', 8.0, {}), (2937, 'arepas', 8.3, {}), (2944, 'bicis', 8.6, {}), (2952, 'mesas0', 8.0, {}), (2959, 'chaza', 8.6, {}), (2966, 'maceta0', 9.2, {}), (2973, 'mesas1', 8.0, {}), (2980, 'banca', 9.0, {'rot': 180}), (2987, 'piedra', 8.6, {}), (2995, 'maceta1', 9.0, {}), (4508, 'piedra', 6.3, {}), (4518, 'banca', 6.6, {'rot': 180}), (4527, 'catalejo', 6.8, {'rot': 180}), (4537, 'jugos', 6.0, {}), (4547, 'bicisuelo', 6.4, {}), (4556, 'mesas2', 5.9, {}), (4567, 'placa', 6.7, {'rot': 180}), (4577, 'banca', 6.6, {'rot': 180}), (4588, 'maceta2', 6.6, {})): it(a, m, -1, lat, **o)
    # the great one: what stands high keeps to its two ends
    for m, a, lat, o in ((3229, 'jugos', 5.9, {}), (3246, 'banca', 6.3, {'rot': 180}), (3262, 'catalejo', 6.5, {'rot': 180}), (3280, 'banca', 6.3, {'rot': 180}), (3296, 'catalejo', 6.5, {'rot': 180}), (3312, 'maceta0', 6.2, {}),
                         (3340, 'placa', 12.0, {'rot': 180}), (3350, 'letras', 10.6, {}), (3361, 'catalejo', 12.2, {'rot': 180}), (3368, 'bicis', 7.6, {}), (3376, 'jugos', 11.2, {}), (3385, 'mesas0', 9.8, {}), (3394, 'arepas', 11.0, {}), (3403, 'mesas2', 9.8, {}), (3412, 'chaza', 11.2, {}), (3420, 'maceta1', 8.0, {})): it(a, m, -1, lat, **o)
    S['groundFlocks'] = [{'atM': 2925, 'side': 'left', 'lat': 8.2, 'count': 34, 'spreadM': 4.5, 'riseM': 62, 'span': .62, 'body': '#f4f2ec', 'back': '#e9e6df', 'wing': '#dfe1e2'}]
    # balloons over the plain, slow, each at its own height
    for k, (m, out, up, along) in enumerate(((3290, 420, 60, 0), (3290, 760, 120, -260), (3290, 980, 40, 330), (3290, 1350, 170, 60), (3290, 1700, 95, -520), (2740, 620, 85, 120))):
        a, b = M.off(m, -out, along), M.off(m, -out - 90, along + 700); T['movers'].append({'kind': 'shuttle', 'asset': f'globo{k % 5}', 'path': [M.ll(*a), M.ll(*b)], 'y': 2755 + up - 40, 'speed': .9, 'waitS': 6, 'phase': .13 * k})
    # the city's own heads over the rest: a dark ribbed tower with white ribs in the centre, twin stepped towers of glass, the great round theatre of brick between them
    for a, la, lo, k in (('torrealta', 4.6675, -74.0600, 1.25), ('gemelas', 4.6790, -74.0535, 1.2), ('torrealta', 4.6930, -74.0450, 1.0), ('coso', 4.6715, -74.0500, 1.5), ('gemelas', 4.6600, -74.0600, 1.0)):
        x, z = M.xy(la, lo); items.append({'asset': a, 'atM': 3300, 'side': 'left', 'lat': 900, 'r': .1, 'xz': [round(float(x), 1), round(float(z), 1)], 'yaw': -60, 'y': 2551, 'scale': k, 'foot': False, 'keep': True})
    # nothing grows before the view
    S['viewLanes'] = [{'fromM': 0, 'toM': 2160, 'widthM': 11}, {'fromM': 4980, 'toM': END, 'widthM': 10}, {'fromM': 2300, 'toM': 2620, 'widthM': 14}, {'fromM': 2620, 'toM': 3450, 'widthM': 17}]
    for m in range(2350, 3460, 24):
        for lat, r in ((36, 22), (72, 30), (120, 38), (180, 44)): la, lo = M.spot(m, -lat); S['viewLanes'].append({'lat': la, 'lon': lo, 'widthM': r})
    # (the camera's two slow turns to the city: tools/sights/glances.json; the finish looks back over the cafés: FINISH_LOOK in tools/finish.py)
    # …nor before the finish, whose camera rises over the cafés and looks back over the ridge at the city
    F = M.at(api['END'] - 10)
    for d in range(60, 1560, 62):
        n = max(1, round(d * .54 / 62))
        for i in range(n + 1): t = math.radians(311 + 30 * i / n); la, lo = M.ll(F[0] + math.sin(t) * d, F[1] - math.cos(t) * d); S['viewLanes'].append({'lat': round(la, 6), 'lon': round(lo, 6), 'widthM': 46 if d > 200 else 30})
    S['sights'][0] = {'name': 'Bogotá below, from the look-out', 'lat': 4.6860, 'lon': -74.0450, 'wideM': 900, 'heightM': 110}
    S['mountainRoad']['guardwalls'] = [{'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 12} for a, b in ((2240, 2630), (2800, 2850), (3024, 3210), (3449, 4495), (4606, 4970))]
    S['noGantryM'] = [2720, 2930, 3310]
    for z in S['raceDay']['crowd']:
        if z.get('name') == 'El mirador': z.update(fromM=3300, toM=3420, side='right')
