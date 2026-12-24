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
    out.sort(key=lambda q: -q[3]); json.dump({'format': 'bikefree-farcity-1', 'note': 'Bogotá from the hills: tools/patios/balcony.py', 'blocks': out}, open(os.path.join(ROOT, FAR), 'w'), separators=(',', ':'))


def apply(S, api):
    ROOT, END = api['ROOT'], api['END']; M = lap(); CB, T = S['cityBlocks'], S['street']; items = T['items']; skyline(ROOT)
    CB['far'] = {'file': FAR, 'kind': 'co-offices', 'storeys': [12, 30], 'floorM': 3.3, 'maxBlocks': 400}; CB['open'] = [{'fromM': 2330, 'toM': 3470, 'side': 'left', 'outM': 120}]
    # the towers that stood in the view, and the old look-outs' own things
    S['place'] = [p for p in S['place'] if not p['asset'].startswith('pk_torre') and not ('atM' in p and 2300 < p['atM'] < 3480)]
    for p in S['place']:
        if p['asset'].startswith('pk_ciudad'): p['y'] = 11      # (the plain that phones draw lies some metres over the surveyed one: the streets were under it)
    it = lambda a, m, sd, lat, **o: items.append({'asset': a, 'atM': m, 'side': 'left' if sd < 0 else 'right', 'lat': lat, 'r': .5, 'keep': True, **o})
    # railings along the open side, on the terrace's edge
    for a, b, lat in ((2648, 2788, 7.35), (2862, 3004, 13.1), (3222, 3318, 7.15), (3334, 3424, 13.1)):
        m = a
        while m < b: it('baranda', round(m, 2), -1, lat, foot=False); m += 3.0
    for a, b in ((2700, 2730),): it('banca', 2706, -1, 6.4, rot=180); it('catalejo', 2716, -1, 6.6, rot=180); it('jugos', 2728, -1, 6.1); it('bicisuelo', 2738, -1, 6.4)
    # La Paloma
    for m, a, lat, o in ((2872, 'maceta0', 8.2, {}), (2880, 'jugos', 11.4, {}), (2889, 'mesas0', 10.6, {}), (2897, 'mesas1', 10.8, {}), (2905, 'catalejo', 12.2, {'rot': 180}), (2911, 'placa', 12.0, {'rot': 180}), (2917, 'catalejo', 12.2, {'rot': 180}), (2926, 'banca', 11.8, {'rot': 180}), (2936, 'arepas', 11.2, {}), (2944, 'bicis', 8.0, {}), (2954, 'chaza', 11.2, {}), (2964, 'mesas2', 10.6, {}), (2974, 'banca', 11.8, {'rot': 180}), (2986, 'maceta2', 8.2, {}), (2994, 'piedra', 10.4, {})): it(a, m, -1, lat, **o)
    # the great one: what stands high keeps to its two ends
    for m, a, lat, o in ((3229, 'jugos', 5.9, {}), (3246, 'banca', 6.3, {'rot': 180}), (3262, 'catalejo', 6.5, {'rot': 180}), (3280, 'banca', 6.3, {'rot': 180}), (3296, 'catalejo', 6.5, {'rot': 180}), (3312, 'maceta0', 6.2, {}),
                         (3340, 'placa', 12.0, {'rot': 180}), (3350, 'letras', 10.6, {}), (3361, 'catalejo', 12.2, {'rot': 180}), (3368, 'bicis', 7.6, {}), (3376, 'jugos', 11.2, {}), (3385, 'mesas0', 9.8, {}), (3394, 'arepas', 11.0, {}), (3403, 'mesas2', 9.8, {}), (3412, 'chaza', 11.2, {}), (3420, 'maceta1', 8.0, {})): it(a, m, -1, lat, **o)
    S['groundFlocks'] = [{'atM': 2925, 'side': 'left', 'lat': 9.6, 'count': 34, 'spreadM': 5.5, 'riseM': 62, 'span': .62, 'body': '#f4f2ec', 'back': '#e9e6df', 'wing': '#dfe1e2'}]
    # balloons over the plain, slow, each at its own height
    for k, (m, out, up, along) in enumerate(((3290, 420, 60, 0), (3290, 760, 120, -260), (3290, 980, 40, 330), (3290, 1350, 170, 60), (3290, 1700, 95, -520), (2740, 620, 85, 120))):
        a, b = M.off(m, -out, along), M.off(m, -out - 90, along + 700); T['movers'].append({'kind': 'shuttle', 'asset': f'globo{k % 5}', 'path': [M.ll(*a), M.ll(*b)], 'y': 2755 + up - 40, 'speed': .9, 'waitS': 6, 'phase': .13 * k})
    # nothing grows before the view
    S['viewLanes'] = [{'fromM': 0, 'toM': 2160, 'widthM': 11}, {'fromM': 4980, 'toM': END, 'widthM': 10}, {'fromM': 2300, 'toM': 2620, 'widthM': 14}, {'fromM': 2620, 'toM': 3450, 'widthM': 17}]
    for m in range(2350, 3460, 24):
        for lat, r in ((36, 22), (72, 30), (120, 38), (180, 44)): la, lo = M.spot(m, -lat); S['viewLanes'].append({'lat': la, 'lon': lo, 'widthM': r})
    # (the camera's two slow turns to the city: tools/sights/glances.json; the finish looks back over the cafés: FINISH_LOOK in tools/finish.py)
    S['sights'][0] = {'name': 'Bogotá below, from the look-out', 'lat': 4.6860, 'lon': -74.0450, 'wideM': 900, 'heightM': 110}
    S['mountainRoad']['guardwalls'] = [{'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 12} for a, b in ((2240, 2630), (2800, 2845), (3020, 3210), (3440, 4970))]
    S['noGantryM'] = [2720, 2930, 3310]
    for z in S['raceDay']['crowd']:
        if z.get('name') == 'El mirador': z.update(fromM=3300, toM=3420, side='right')
