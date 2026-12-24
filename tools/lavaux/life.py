"""[lavaux treatment, 24 Dec 2026] What stands on the quays, in the streets and in the vines, and who walks there. No cattle: js/world/toolbox/life/regional-herds.js."""
import random
from lavaux import QUAYS, VINES
from old_town import cut
from lavaux.towns import CHARACTER, CLOSED, EVENTS, WALK, villas


def street(S):
    S['street'] = {'kit': 'models/lavaux/street.json', 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'cars': [], 'fences': [], 'items': [], 'every': [], 'movers': []}


def apply(S, api):
    END = api['END']; R = random.Random(2412); T = S['street']; items = T['items']; from lavaux import way; W = way()
    it = lambda a, s, sd, lat, **o: items.append({'asset': a, 'atM': round(s, 1), 'side': sd, 'lat': round(lat, 2), 'r': .4, **o})
    for a, b, e in QUAYS:      # the balustrade end to end, lamps, palms and beds in turn, benches looking at the water
        b = min(b, END - 4); s = a + 3; k = 0
        while s < b: it('balustre', s, 'left', e - .35, foot=False, rot=180); s += 6.0; k += 1
        s = a + 8; k = 0
        while s < b - 4:
            it(('palmier', 'quailampe', 'palmier2', 'quailampe')[k % 4], s, 'left', e - (2.1 if k % 2 else 3.4)); it(('massif', 'bancquai', 'massif2', 'bancquai')[k % 4], s + 5.5, 'left', e - (3.4 if k % 2 == 0 else 1.9), rot=0 if k % 2 == 0 else 180); s += 11; k += 1
        for s in range(int(a) + 40, int(b) - 10, 95): it(('mat', 'match')[s // 95 % 2], s, 'left', 5.0, foot=False)
    it('halle', 2958, 'left', 22.5, foot=False)
    it('kiosque', 3560, 'left', 9.0); [it('etal', s, 'left', l) for s in range(9940, 10170, 15) for l in (13.5, 20.5)]; [it('parasols', s, 'left', 8.0) for s in (9905, 9921)]
    [it('parasols', s, 'left', 8.4) for s in (2800, 2816, 3110, 3126, 3400, 28140, 28156, 28172)]; [it('massif', s, 'left', 11.5) for s in (2800, 2830, 2860, 3060, 3090, 3120)]
    for m, l in ((5180, 44), (28240, 60)):
        if l: it('port', m, 'left', l, y=371.15, foot=False, rot=180)
    for m, l in ((3480, 26), (3900, 24), (5180, 24), (6600, 23), (24600, 23), (26480, 24), (10330, 25), (28080, 27), (28520, 26)): it('cygnes', m, 'left', l, y=371.1, foot=False)
    # the streets: lamps at the kerb, the café's tables
    for a, b, sides, names, w in CLOSED:
        for sd in sides:
            if w > 2: [it('quailampe', s, sd, 3.5 + .55) for s in range(a + (12 if sd == 'left' else 28), min(b, END) - 6, 34)]
    for a, b, l, r in WALK: [it('quailampe', s, ('left', 'right')[s // 42 % 2], 4.0) for s in range(a + 20, b - 10, 42)]
    # the gardens' edge along the pavement: hedges end to end, a gate before each villa
    V = villas()
    for a, b, l, r in WALK:
        for sd, w in (('left', l), ('right', r)):
            if not w: continue
            s = a + 2.6
            while s < b - .5:
                g = any(v[2] == sd and abs((v[0] + v[1]) / 2 - s) < 2.6 for v in V); kind = 'blanche' if any(q[1] == sd and -28 < s - q[0] < 20 for q in EVENTS) else next(q[3] for q in CHARACTER if q[0] <= s < q[1]); it('portail' if g else 'haiefleurie' if kind == 'haie' and int(s * 7) % 3 == 0 else kind, s, sd, 3.5 + w + .35, foot=False); s += 5.0
    from lavaux.vines import STEEP
    from lavaux.towns import COUNTRY
    homes = lambda sd, s: any(q == sd and abs(m - s) < 14 for m, q, *_ in COUNTRY)
    for s in range(256, 1200, 6): homes('right', s) or it('murette', s, 'right', 7.4, foot=False)
    for m, sd, n, f in COUNTRY:      # a garden hedge before the houses along the lake and in the vines, open at the door
        if f >= 10 and n != 'manoirlac': [it('haie', m + d, sd, 7.0, foot=False) for d in (-7.6, 7.6)]
    for a, b in STEEP:      # a dry-stone wall along the road where the modelled terraces give way to the painted ones
        for s in range(a + 3, b, 6): it('murette', s, 'right', 8.4, foot=False)
    for m in range(1206, 1500, 6): homes('right', m) or it('murette', m, 'right', 8.0, foot=False)      # the bank before Montreux
    for a, b, sds in ((13950, 13984, ('right',)),):      # the way into a village runs between garden hedges
        for sd in sds: [it(('haie', 'haiefleurie')[s // 5 % 3 == 0], s, sd, 7.0, foot=False) for s in range(a, b, 5) if not homes(sd, s)]
    for m, sd, n, l in EVENTS: it(n, m, sd, l + 1, scale=1.25)
    from lavaux.vines import STEEPER
    n = {round(p['atM'] / 12) for p in S['place'] if p['asset'] == 'al_rebe'}
    for lat in (11.5, 15.2, 18.9, 22.6, 26.3, 30.0, 33.7, 37.4):      # rows of real vines up the slopes too steep for the modelled terraces, breaking off here and there
        for a, b in (STEEP if lat < 18 else STEEPER):
            for s in range(a + 3, b, 6): (int(s / 12) * 7 + int(lat)) % 11 and it('rang', s, 'right', lat, foot=False, rot=0)
    # the vines: huts, the rack train on its rail, a table with glasses, crates in the rows
    for m in (12150, 13300, 15900, 16900, 17900, 19000, 21000, 22500): it('cabane', m, 'right', 58 + 17 * R.random())
    for m, k in ((12320, ''), (18330, '2'), (21460, '')): it('cremaillere' + k, m, 'right', 18, foot=False, scale=1.7)
    TV, VD = (13500, 17350, 21700, 22900), (11700, 15600, 16050, 18200, 20800, 23100)
    for m in TV: it('tablevin', m, 'right', 6.5, scale=1.25)
    for m in VD: it('vendange', m, 'right', 6.4, scale=1.25)
    S['roadsidePeople'] = [{'atM': m, 'side': 'right', 'lat': [7.0, 8.2], 'alongM': 2.4, 'count': 4, 'pose': 'talk', 'face': 'around', 'kids': 0} for m in TV] + [{'atM': m + 2.5, 'side': 'right', 'lat': [6.6, 7.6], 'alongM': 1.6, 'count': 2, 'pose': 'mixed', 'face': 'road', 'kids': 0} for m in VD]
    it('tonneau', 22100, 'right', 9.5); it('tonneau', 12900, 'right', 9.5); it('manege', 6600, 'left', 10.5); it('manege', 24640, 'left', 10.5); it('vapeur', 26560, 'left', 36, y=371.15, foot=False, rot=0)
    # people: many on the quays, a few in the villages
    look = {'hairs': [0, 1, 2, 2, 3], 'jackets': .12, 'sleeves': .5, 'skirts': .25, 'caps': .2, 'packs': .1, 'shirts': ['#f4f0e4', '#c8433a', '#3f6f9a', '#e6bd55', '#6d9a72', '#e2a3a8', '#2f3f5a', '#d9d4c4']}
    S['streetPeople'] = {'seed': 24, 'smooth': 1, 'look': look, 'zones': [{'fromM': a, 'toM': min(b, END), 'per100': n, 'walk': [1.2, 3.0], **o} for a, b, n, o in ((2200, 2760, 7, {}), (2775, 3145, 12, {}), (3155, 3365, 8, {}), (3375, 4025, 9, {}), (5090, 5470, 4, {}), (6430, 6830, 4, {}), (24430, 24750, 4, {}), (26350, 26730, 5, {}), (8070, 8460, 5, {}), (8970, 9880, 7, {}), (9895, 10450, 11, {}), (10470, 10680, 5, {}), (14070, 14180, 4, {}), (19780, 20220, 5, {}), (23650, 24180, 6, {}), (27940, 28380, 10, {}))]}
    row = lambda a, b, l, sd, sp, e, **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .08, 'sides': sd, **o}
    S['treeRows'] = [row(u, v, 8.6, sd, sp, e) for a, b, l, r in WALK for c, d, sp, _, e in CHARACTER if min(b, d) - max(a, c) > 60 for sd in ('left', 'right') if l or sd == 'right' for u, v in cut(max(a, c) + 10, min(b, d) - 10, [(q[0] - 55, q[0] + 18) for q in EVENTS if q[1] == sd]) if v - u > 20]
    S['treeRows'] += [row(a + 12, b - 12, 47, 'right', ('platane1', 'platane0'), 33) for a, b, l, r in WALK if b - a > 150]      # behind the villas, before the map's far blocks
    S['treeRows'] += [row(28060, 28640, l, 'right', ('tilleul0',), 26) for l in (44, 66)] + [row(11190, 11300, l, sd, ('platane0', 'platane1'), 19) for sd, l in (('left', 17), ('right', 24), ('right', 40))]      # the courts behind Ouchy's street; the last gardens before the vines
    S['packs'] = [*S['packs'], *(p for p in ('france', 'italia') if p not in S['packs'])]
    S['treeTileM'] = 512; S['company'] = 4
    for b in S['boards']: b['front'] = True
