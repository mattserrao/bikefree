"""[pittsburgh showcase, second polish, 22 Dec 2026] The decorations and the surprises, the whole lap. apply(S, api) after the area files: S the scene so far, api as theirs (tools/pittsburgh_oakland_scenes.py).
Its things: magic_kit.py; the great tree js/world/toolbox/city/great-tree.js, fireworks and the sleigh in js/world/toolbox/effects."""


def apply(S, api):
    T = S['street']; T.setdefault('kits', []).append('models/pittsburgh/magic.json'); items = T['items']; LAP = api['END']
    # ---- the great tree on PPG Place, and its younger sisters at Penn Avenue, on the lawns, on the North Shore, at Station Square: full firs in place of the kit's
    trees = []
    for q in [q for q in items if q['asset'] == 'greattree']:
        items.remove(q); k = q.get('scale', 1); at_ = {'xz': q['xz']} if q.get('xz') else {'atM': q['atM'], 'side': q['side'], 'lat': q['lat']}
        if q['atM'] < 100: trees.insert(0, {**at_, 'h': 36, 'r': 9.4, 'up': .06, 'seed': 7, 'moment': {'wakeM': LAP - 50, 'topM': LAP + 14, 'holdM': 330, 'seconds': 7}})
        else: trees.append({**at_, 'h': round(20 * k + 2, 1), 'r': round(5.6 * k + .4, 1), 'seed': 11 + len(trees) * 3, 'k': .5, 'gifts': k > .6})
    S['greatTrees'] = trees
    # nothing hangs before the tree from the last corner on
    F = S['festive']; items[:] = [q for q in items if not (q['asset'] == 'mk_canopy' and (q['atM'] > LAP - 44 or q['atM'] < 100))]
    F['zones'] = [q for q in F['zones'] if not (q['dress'] == 'plaza' and q['fromM'] < 60)] ; F['zones'] = [{**q, 'toM': LAP - 40} if q['dress'] == 'plaza' and q['toM'] > LAP - 40 else q for q in F['zones']]
    S['fireworks'] = {'atM': 58, 'side': 'right', 'lat': 21.5, 'reachM': 220, 'seconds': 26}
    S['skySleigh'] = {'fromM': 18338, 'atM': 18340, 'path': [[188, -215, 25], [204, -95, 27], [216, 30, 31], [190, 200, 38]], 'seconds': 12.5, 'scale': 4.4}      # (off past the last truss, low over the far bank: in the frame at 8 m/s and at 11)
    for q in items:      # (a few of the market's and the North Shore's things stood in the walls behind)
        if q['atM'] > LAP - 220 and q['asset'] in ('firepit', 'mk_hut') and q['lat'] > 8: q['lat'] = 7.7
        if q['asset'] == 'mk_table' and 1660 < q['atM'] < 1730: q['lat'] = min(q['lat'], 8.1)
    scenes(S, api); wonders(S, api); over(S, api)


OWN = ('nutcracker', 'sleigh', 'bauble1', 'bauble2', 'gifts', 'shokasen', 'candycane', 'penguins', 'santamail', 'starpost', 'snowheap')      # what stood on a fixed beat all the way


def halves(S, m):
    q = next((q for q in S['avenue']['stretches'] if q['fromM'] <= m < q['toM']), None); return (q['left'], q['right'], q.get('walkL', 0), q.get('walkR', 0)) if q else (5.6, 5.6, 3, 3)


def over(S, api):
    """What hangs over the street, a kind to each district, on posts of its own at the kerb: uneven steps, nothing before a view or by a traffic light."""
    at, it, B = api['at'], api['it'], api['B']; items, F = S['street']['items'], S['festive']; F['over'] = True; F.pop('zones_over', None)
    glance = [(g['fromM'] - 6, g['toM'] + 24) for g in S.get('glances', [])]; ends = [(a - 46, b + 46) for a, b in B.values()]; stay = [(6880, 7600), (17900, 18044), (18560, 18640), (3694, 3760)] + glance + ends + [(a + 2, b + 16) for a, b in F.get('clear', []) if b - a < 60]      # (nor just behind a signal's arm)
    solid = [q['atM'] for q in items if q['asset'] in ('lightarch', 'mk_gate', 'xarch', 'mk_canopy') or q['asset'].startswith('gate-')]
    R = [(160, 1100, ('ov_bells', 'ov_star'), (58, 84, 66, 96)), (1478, 1880, ('ov_canopy',), (52, 70, 61)), (2262, 3690, ('ov_star', 'ov_bells', 'ov_bells'), (62, 92, 70, 104, 78)), (3790, 5640, ('ov_bulbs', 'ov_lanterns', 'ov_bulbs', 'ov_bulbs', 'ov_lanterns'), (54, 88, 66, 47, 97, 72)), (6330, 6880, ('ov_flakes',), (58, 76, 66)), (8424, 8790, ('ov_flakes',), (64, 82)), (8890, 9130, ('ov_flakes',), (70, 80)), (11360, 11530, ('ov_flakes',), (70,)), (11790, 12350, ('ov_flakes',), (74, 96, 82)),
         (12410, 13620, ('ov_firs',), (60, 86, 72, 98)), (14600, 15520, ('ov_neon1', 'ov_neon2'), (62, 84, 70, 96)), (15560, 16340, ('ov_ice',), (56, 80, 66, 92)), (16390, 17280, ('ov_candy',), (62, 88, 70, 98)), (17380, 17900, ('ov_star', 'ov_bells'), (96, 120)), (18650, 19030, ('ov_bells', 'ov_star'), (54, 68))]
    have = {'ov_bells': (6.4, 7.8), 'ov_star': (6.4, 7.8), 'ov_canopy': (6.4,), 'ov_bulbs': (6.4,), 'ov_lanterns': (6.4,), 'ov_flakes': (6.4, 7.4), 'ov_firs': (5.6, 6.6), 'ov_neon1': (7.4,), 'ov_neon2': (7.4,), 'ov_ice': (7.4,), 'ov_candy': (7.4,)}; n = 0
    for a, b, kinds, step in R:
        m, k = a, 0
        while m < b:
            bad = next((q for q in stay if q[0] < m < q[1]), None); near = next((q for q in solid if abs(q - m) < 22), None)
            if bad: m = bad[1] + 3; continue
            if near is not None: m = near + 23; continue
            l, r, wl, wr = halves(S, m); W = (l + r) / 2 + .72; kind = kinds[k % len(kinds)]; w = min(have[kind], key=lambda q: abs(q - W) + (3 if q < W - .55 else 0)); c = (r - l) / 2
            items.append(it(f'{kind}{round(w * 10)}', round(m, 1), 'left' if c < 0 else 'right', lat=round(abs(c), 2), face='along', r=.1)); m += step[k % len(step)]; k += 1; n += 1
    S['festive']['note'] = f'{n} pieces over the street'


# small set pieces: (thing, metres along, metres out, turn, scale)
SETS = {
    'guard': [('nutcracker', -1.3, 0, 0, 1), ('spruce3', 0, .15, 0, 1.0), ('nutcracker', 1.3, 0, 0, 1), ('gifts', .2, -.75, 10, .75)],
    'sleigh': [('sleigh', 0, 0, 78, 1), ('spruce3', -2.6, .5, 0, 1), ('gifts', 1.9, -.2, 20, .8)],
    'baubles': [('ln_baubles', 0, 0, 0, 1), ('spruce3', 1.7, .5, 0, 1.15)],
    'post': [('santamail', 0, 0, 0, 1), ('parkbench', 2.1, .1, 0, 1), ('spruce3', -1.5, .1, 0, .95)],
    'sweets': [('candycane', -.8, .1, 8, 1), ('candycane', .1, .4, -10, 1.25), ('candycane', .9, 0, 0, .9), ('snowman', 2.3, .2, -15, .95)],
    'family': [('snowman', 0, .2, 0, 1), ('snowman', 1.3, 0, 12, .78), ('snowman', 2.2, .1, 20, .55), ('spruce3', -1.6, .5, 0, 1)],
    'fire': [('firepit', 0, -.1, 0, 1), ('parkbench', -2.1, .3, 0, 1), ('parkbench', 2.1, .3, 0, 1)],
    'trees': [('spruce2', 0, .6, 0, .62), ('spruce3', -1.6, 0, 0, 1), ('spruce3', 1.5, .1, 0, .85), ('gifts', .3, -.7, 0, .7)],
}


def scenes(S, api):
    """The props on a fixed beat go; small set pieces stand here and there against the walls, with calm between. Yards keep a snowman, a deer, a small fir."""
    at, z, it = api['at'], api['z'], api['it']; T = S['street']; items = T['items']; out = []
    for q in T['every']:
        A = q.get('assets') or []
        if 'penguins' in A: out.append({**q, 'assets': ['snowman', 'spruce3', 'reindeer', 'spruce1', 'spruce3', 'reindeer', 'spruce3'], 'everyM': 21})
        elif any(a in OWN for a in A): out.append({**q, 'assets': ['parkbench', 'spruce3', 'spruce3'], 'everyM': 41})
        else: out.append(q)
    T['every'] = out
    for q in [q for q in items if q['asset'] in ('bauble1', 'bauble2')]: q['asset'] = 'ln_baubles'
    P = [(206, 'right', 'guard'), (398, 'left', 'baubles'), (604, 'left', 'post'), (842, 'right', 'sleigh'), (1052, 'left', 'sweets'), (2306, 'right', 'trees'), (2436, 'left', 'guard'), (2604, 'right', 'post'), (2790, 'left', 'sleigh'), (2962, 'right', 'baubles'), (3104, 'right', 'sweets'), (3318, 'right', 'family'), (3508, 'left', 'fire'), (3642, 'right', 'guard'),
         (6420, 'right', 'post'), (6588, 'left', 'baubles'), (6742, 'right', 'family'), (6858, 'left', 'trees'), (7602, 'left', 'fire'), (8590, 'left', 'sleigh'), (8958, 'right', 'post'), (12020, 'left', 'family'), (12250, 'right', 'trees'),
         (14640, 'right', 'post'), (14812, 'left', 'guard'), (15010, 'right', 'baubles'), (15246, 'left', 'fire'), (15472, 'right', 'sleigh'), (15690, 'left', 'family'), (15904, 'right', 'trees'), (16118, 'left', 'post'), (16302, 'right', 'baubles'), (16520, 'left', 'sweets'), (16744, 'right', 'guard'), (16962, 'left', 'sleigh'), (17186, 'right', 'sweets'), (17520, 'left', 'trees'), (18690, 'right', 'sleigh'), (18838, 'left', 'guard'), (18958, 'right', 'baubles')]
    for m, sd, name in P:
        l, r, wl, wr = halves(S, m); h, w = (l, wl) if sd == 'left' else (r, wr); q0 = h + max(1.5, w - 1.15); s = 1 if sd == 'right' else -1
        items += [it(a, round(m + dx * s, 2), sd, lat=round(q0 + dy, 2), r=.75, rot=rot, **({'scale': k} if k != 1 else {})) for a, dx, dy, rot, k in SETS[name]]


def bare(T, cuts):
    """Rows of trees stop where the ground beside the road is too steep for them, or something stands there."""
    for a, b, sd, lat in cuts:
        out = []
        for q in T['every']:
            if q['side'] != sd or q['lat'] < lat or q['toM'] <= a or q['fromM'] >= b or not any('tree' in s or 'spruce' in s or 'cm_lamp' in s for s in (q.get('assets') or [q.get('asset') or ''])): out.append(q); continue
            if q['fromM'] < a: out.append({**q, 'toM': a})
            if q['toM'] > b: out.append({**q, 'fromM': b})
        T['every'] = out


def wonders(S, api):
    """One thing worth looking at every few hundred metres where the lap was plain, and what is only there for whoever looks."""
    at, z, it, B = api['at'], api['z'], api['it'], api['B']; T = S['street']; items, ev = T['items'], T['every']; frew, tech, sch, bates, second = at('Frew Street'), at('Tech Street'), at('Schenley Drive'), at('Bates Street'), at('Second Avenue'); edge = lambda m, sd: sum(halves(S, m)[i] for i in ((0, 2) if sd == 'left' else (1, 3)))
    folk = lambda a, b, sd, n, lo, hi: S['streetPeople']['zones'].append(z(a, b, side=sd, per100=n, walk=[lo, hi]))
    # ---- Uptown: a wall of lanterns, a flower seller's glasshouse, a tunnel of light where the houses stop, a fire at the look-out over the valley
    items += [it('ln_glass', 3866, 'right', lat=edge(3866, 'right') + 2.6, r=3), it('ln_wall', 4300, 'right', lat=edge(4300, 'right') + 1.1, r=8), it('ln_wall', 4318, 'right', lat=edge(4318, 'right') + 1.1, r=8)]
    items += [it('lightarch', 5759 + k * 7, 'right', lat=0, face='along', r=.1) for k in range(15)]      # (past the Birmingham Bridge's deck)
    items += [it('firepit', 6085, 'right', lat=8.1, r=.6), it('parkbench', 6081.5, 'right', lat=8.3, r=1, rot=180), it('parkbench', 6088.5, 'right', lat=8.3, r=1, rot=180)]
    # ---- Flagstaff Hill: a bonfire you can see from the top of the Mall, lights on poles round it, sledges stood in the snow; further on a pond for skaters
    items[:] = [q for q in items if not (q['asset'] == 'firepit' and q['atM'] == 9890)]
    items += [it('ln_bonfire', 9812, 'right', lat=16.5, r=5, scale=1.3), it('ln_glass', 9832, 'right', lat=12.8, r=3)] + [it('sled1' if k % 2 else 'sled2', 9812 + dx, 'right', lat=16.5 + dy, r=.6, rot=k * 70) for k, (dx, dy) in enumerate(((-6.6, -3), (7, -2.4), (5, 6), (-7, 4)))]
    items += [it('tp_pond', 9724, 'right', lat=17.5, r=7, scale=1.25, up=.25), it('ln_wall', 9726, 'right', lat=26.5, r=8)] + [it('tp_skater', 9724 + a, 'right', lat=17.5 + b, r=.5, scale=k, rot=c, up=.36) for a, b, c, k in ((-2.2, -1.4, 40, .9), (2.8, 1.4, 200, .6), (1.4, -3.0, 110, .5))]
    folk(9800, 9824, 'right', 90, 11, 14); folk(9712, 9738, 'right', 50, 9.2, 10.6)
    bare(T, ((9585, 9690, 'right', 12), (9704, 9742, 'right', 8), (9796, 9842, 'right', 8), (12005, 12320, 'right', 14.5), (12200, 12225, 'left', 21), (6436, 6494, 'right', 15), (6340, 6396, 'left', 21), (5836, 6060, 'left', 11), (4528, 4552, 'left', 9)))
    T['every'] = [q for q in T['every'] if not (q.get('asset') == 'cm_lamp' and q['lat'] > 20 and 9830 < q['fromM'] < 9850)]; items += [it('cm_lamp', 9842 + k * 20 + (lat > 30) * 9, 'right', lat=lat, r=.5, up=-.6) for lat in (21, 36) for k in range(11)]      # (up the sledge run: set in the slope, not on it)
    items[:] = [q for q in items if not (q['asset'].startswith('spruce') and 4532 < q['atM'] < 4550 and q['side'] == 'left')]
    for q in T['every']:      # (a fir's skirt is level: on a steep bank its lower side hung in the air)
        if q['lat'] > 10 and 'flatM' not in q and any('spruce' in s for s in q.get('assets') or ()): q['flatM'] = .85
    # ---- down Bates Street to the river: deer of light on the slope, a tunnel through the ravine, a mill at work across the yard
    items += [it('reindeer', 13012 + k * 4.6, 'left', lat=9.8 + (k * 7 % 5) * .6, r=1, rot=k * 53, scale=1.5) for k in range(9)] + [it('lightarch', 13176 + k * 7, 'right', lat=0, face='along', r=.1) for k in range(18)]
    items += [it('ln_wall', 12700, 'left', lat=edge(12700, 'left') + 1.0, r=8), it('ln_mill', 13742, 'left', lat=64, r=34)] + [it('firepit', second + 60, 'right', lat=10.5, r=.6)]
    # ---- for whoever looks: a kitchen chair keeps a dug-out space; three snowmen wait for a bus; a long-necked friend in a scarf by the museum; a cookie table, as at every wedding here; the glass pickle hidden in the tree
    items += [it('dugout', 4042, 'left', lat=round(halves(S, 4042)[0] - 1.12, 2), face='along', r=3), it('chair', 4041, 'left', lat=round(halves(S, 4042)[0] - 1.12, 2), r=.6, rot=90), it('snowbus', 6540, 'right', lat=edge(6540, 'right') - 1.5, r=1.6), it('dino', 8496, 'right', lat=22, r=7, rot=-28), it('cookies', 19160, 'left', lat=6.6, r=1.4), it('pickle', 53.2, 'right', lat=16.6, r=.1, up=6.4)]
