"""[pittsburgh showcase, second polish, 22 Dec 2026] The people, the traffic, the camera and the finish, the whole lap. apply(S, api) after the area files: S the scene so far, api as theirs (tools/pittsburgh_oakland_scenes.py)."""
import bisect, json, math, os, random, re
R_ = 6371000 * math.pi / 180
TREE = (58, 21.5)      # the great tree on PPG Place: metre, metres right of the road
TOWER = (40.44430, -79.95320, 163)
COATS = ['#b5303a', '#b5303a', '#2f7d50', '#3f64a8', '#ece4d4', '#dba63a', '#8a5a9c', '#cc6a3c', '#78a6bd', '#d99aa4', '#98a3ad', '#b08a5c', '#4a5568', '#5b7f6a']


def ridden(root):
    """metre → (lat, lon) on the lap as it is ridden."""
    P = [tuple(map(float, m)) for m in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"', open(os.path.join(root, 'routes/parks/pghoakland.gpx')).read())]; k = math.cos(math.radians(P[0][0])) * R_; L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + math.hypot((b[0] - a[0]) * R_, (b[1] - a[1]) * k))
    def at(s): s %= L[-1]; i = max(1, min(len(P) - 1, bisect.bisect(L, s))); t = (s - L[i - 1]) / ((L[i] - L[i - 1]) or 1); return tuple(P[i - 1][j] + (P[i][j] - P[i - 1][j]) * t for j in (0, 1))
    return at


def beside(road, s, d):
    """The place d metres right of metre s, as (lat, lon)."""
    (la, lo), (la2, lo2) = road(s - 2), road(s + 2); k = math.cos(math.radians(la)); n, e = la2 - la, (lo2 - lo) * k; h = math.hypot(n, e); return la - e / h * d / R_, lo + n / h * d / R_ / k


def crossing(road, path, a, b):
    """Where a line of (lat, lon) goes under the road between metres a and b: (metres along the line, the road's metre)."""
    best, run = (1e9, 0, 0), 0; at = [(s, road(s)) for s in range(int(a), int(b), 8)]
    for (la, lo), (la2, lo2) in zip(path, path[1:]):
        k = math.cos(math.radians(la)); L = math.hypot(la2 - la, (lo2 - lo) * k) * R_
        for i in range(int(L // 8) + 1):
            t = min(1, i * 8 / (L or 1)); x, y = la + (la2 - la) * t, lo + (lo2 - lo) * t; best = min(best, min((math.hypot(q[0] - x, (q[1] - y) * k) * R_, run + L * t, s) for s, q in at))
        run += L
    return best[1:]


def apply(S, api):
    LAP = api['END']; LINE = S['raceDay']['finishM']
    # the lap's one line: the gantry a race starts and ends under
    S['raceDay']['labels']['finish'] = 'START · FINISH'; S['raceDay'].pop('startM', None); S['raceDay']['paintMany'] = True      # (eight phrases on the road, not three)
    for q in S['raceDay']['paint']: q['perKm'] = 60
    # ---- the camera's glances: the Cathedral of Learning up Bigelow foot to crown, its shaft from Fifth, the whole of it again down Bellefield; the Monongahela Incline; the great tree from the last corner to the line
    g = lambda a, b, at, deg, back, wide, e, out=None: {'fromM': a, 'toM': b, 'lat': round(at[0], 6), 'lon': round(at[1], 6), 'topM': at[2], 'maxDeg': deg, 'backM': back, 'wideDeg': wide, 'easeM': e, 'outM': out or e}
    tree = (*beside(ridden(api['ROOT']), *TREE), 36)
    up = lambda a, b, deg=3.6: {'fromM': a, 'toM': b, 'upDeg': deg, 'backM': 1.8, 'easeM': 50}      # (between downtown's towers the camera only looks up a little: their crowns were cut)
    S['glances'] = [up(700, 965), up(2530, 2985), up(3052, 3692, 4), g(7524, 7692, TOWER, 22, 7, 8, 56, 76), g(8204, 8324, TOWER, 37, 7, 9, 44, 42), g(17785, 17968, (40.4317, -80.0056, 118), 16, 7, 8, 70, 60), g(LAP - 22, 66, tree, 26, 5, 6, 34, 40)]
    S['finishView'].update(coastM=26, side='right', turnDeg=55, bearingDeg=352, pushM=-7.9, liftM=.0, pitchDeg=16, arcM=4.6, arcUpM=.8, keep=.86, wideDeg=9)      # (stopped past the line the bike turns to the plaza and the camera goes round behind it: rider, rink and tree, foot to star)
    # ---- near and far models dissolve into each other; better far trees and carts (tools/pghoakland/life_kit.py)
    S['street']['fade'] = True; S['street'].setdefault('kits', []).append('models/pittsburgh/life.json')
    # ---- the people: winter coats with some colour in them; each walks where his way is clear and turns about, dogs and prams among them (js/world/toolbox/life/street-people.js "smooth"); skaters round the great tree
    PL = S['streetPeople']; PL.update(smooth=True, skate=[11.8, 14.1]); PL['look'] = {**PL['look'], 'caps': .2, 'beanies': .45, 'packs': .2, 'jackets': .9, 'hoodies': .1, 'skirts': .1, 'shirts': COATS, 'pants': ['#3a4458', '#4a5872', '#5c5048', '#31363f', '#6d6a62', '#3f4a44'], 'skirtCols': ['#5a2f3a', '#3f4a5e', '#5c5048']}
    for q in PL['zones']:
        if q.get('walk') and q['walk'][0] < 1.7 and not (q['fromM'] > 19000): q['walk'] = [min(1.7, q['walk'][1] - .4), q['walk'][1]]
    for q in S['street']['items']:
        if q['asset'] == 'rink' and q['atM'] < 100: q.update(asset='rink2', up=.06)
    # ---- the snow in the air: bright, small, warm under the lamps
    S['petals'].update(snow='lit', count=5200, colors=['#ffffff', '#f3f6ff', '#fbfcff'])
    # ---- what moves: the freight on the river line; a bus on Carson Street and on Forbes, on the other side
    T = S['street']; it = api['it']; HERE = os.path.dirname(os.path.abspath(__file__))
    T['items'][:] = [q for q in T['items'] if not (q['asset'] in ('loco', 'boxcar', 'hopper', 'track') and 13700 < q['atM'] < 13900)]
    # (it ran along the bank under the Hot Metal Bridge, where the bank hid it from the saddle at any pace: now down the river side of Station Square, level with the road and clear of it, coming to meet you with its lamp lit;
    #  until you are near it stands and waits by the bridge)
    road = ridden(api['ROOT']); ease = lambda t: max(0, min(1, t)) ** 2 * (3 - 2 * max(0, min(1, t))); out = lambda m: 26 + 7.5 * ease((m - 17950) / 40) + 22 * ease((17715 - m) / 125)
    line = [(m, out(m)) for m in range(18032, 17190, -12)]; FM, V = 146, 8
    T['movers'].append({'kind': 'line', 'path': [[round(v, 7) for v in beside(road, m, d)] for m, d in line], 'upM': .34, 'cars': ['nightloco', 'nightbox1', 'nighthop', 'nightbox2', 'nighthop', 'nightbox1', 'nighthop', 'nightbox2', 'nighthop', 'nightbox1'], 'gapM': 14.6, 'speed': V, 'trainM': 0, 'meet': {'atM': 17852, 'fromM': 17000, 'pathM': 18032 - 17852 - FM, 'stand': True}})
    for m in range(18026, 17560, -12): T['items'].append(it('track', m, 'right', lat=round(out(m), 2), face='along', rot=round(90 + math.degrees(math.atan((out(m - 6) - out(m + 6)) / 12)), 1), up=.02, r=.1))
    T['movers'] += [{'kind': 'line', 'asset': a, 'fromM': m0, 'toM': m1, 'side': 'left', 'lat': 2.35, 'upM': .09, 'reverse': True, 'speed': v, 'restM': r, 'offsetM': o} for a, m0, m1, v, r, o in (('citybus', 14500, 17270, 7.5, 60, 900), ('citybus', 14500, 17270, 7, 200, 2300), ('citybus', 3730, 7690, 8, 60, 1500))]
    # the city's plough stands at the far kerb of Grant Street, blade down, lamps lit, its nose to you (it drove up and down here; owner, 23 Dec 2026: "make these stationary"): tools/blender/pittsburgh/snowplough.py
    T['kits'].append('models/pittsburgh/snowplough.json'); T['items'].append(it('snowplough', 3160, 'left', lat=6.0, face='along', rot=180, r=4.5))
    # the river's boats come by as you cross: under the Smithfield Street and Hot Metal Bridges, whose rails you see through, close and slow; the incline's two cars pass each other as you look up at them (js/world/toolbox/city/street-movers.js "meet")
    boats = [q for q in T['movers'] if q.get('asset') == 'towboat']
    for q, (a, b, m0, m1) in zip(boats[1:], ((18060, 18530, 18388, 17320), (13826, 14150, 14010, 13150))): q.pop('offsetM', None); q['asset'] = 'nightboat'; q['meet'] = {'atM': m0, 'fromM': m1, 'pathM': round(crossing(road, q['path'], a, b)[0])}
    pair = [q for q in T['movers'] if q.get('asset') in ('incline2', 'incline3')]; one = {'atM': 17905, 'fromM': 17150}
    for q, rot in zip(pair, (0, 180)): q.update(asset='incline3', rot=rot, scale=2.5, trackM=4.4, upM=4.2, meet=one)
    # the children on Flagstaff Hill are children: a wooden sledge each, and one of the street's own small figures on it
    for q in T['movers']:
        if q['kind'] == 'sled': q.update(asset='sledge', rider=True)
    for q in T['items']:
        if q['asset'] in ('sled1', 'sled2'): q['asset'] = 'sledge'
    for q in T['every']:      # (the benches at the gate of Phipps stood where the ground still rises to the glass house)
        if q['fromM'] in (11321, 11326): q['fromM'] += 24
    # ---- parked cars, by twos and fives, both sides where the street is wide enough for them; none at a street's mouth, where someone else's things stand, or where the camera swings out over the right-hand kerb
    T['every'][:] = [q for q in T['every'] if 'sedan' not in (q.get('assets') or [])]; J = [(q['s'], -1 if q['side'] < 0 else 1) for q in json.load(open(os.path.join(HERE, 'junctions.json')))]; R = random.Random(1912)
    PAINT = ['#a3252f', '#23262c', '#d9dcde', '#2f4a7d', '#6c7a5c', '#f0f1ef', '#7d5a44', '#8fa3b0', '#c9a24a', '#23262c', '#d9dcde']; busy = [(q['atM'], q.get('side', 'right')) for q in T['items'] if q.get('lat') and 3 < q['lat'] < 7]
    for a, b, sides in ((3718, 6292, (('left', 6.2),)), (6330, 7680, (('left', 6.6), ('right', 6.6))), (12384, 12941, (('left', 5.6),)), (14500, 17290, (('left', 6.6), ('right', 6.6))), (17320, 17960, (('left', 6.2), ('right', 6.2)))):
        for sd, h in sides:
            s = a + R.uniform(4, 30)
            while s < b - 6:
                for _ in range(R.choice((1, 2, 2, 3, 3, 4, 5))):
                    if s < b - 6 and not any(abs(s - m) < 13 for m, _ in J) and not any(abs(s - m) < 5.5 and q == sd for m, q in busy) and abs(s - 4042) > 9 and not (sd == 'right' and (7370 < s < 7690 or 17770 < s < 17970)): T['items'].append(it(R.choice(('sedan', 'suv', 'hatch', 'sedan')), round(s, 1), sd, lat=round(h - 1.22 + R.uniform(-.06, .08), 2), face='along', r=2.4, paint=R.choice(PAINT), rot=R.uniform(-1.5, 1.5) + (180 if sd == 'left' else 0)))
                    s += R.uniform(5.5, 6.6)
                s += R.choice((14, 22, 30, 44, 60)) * R.uniform(.8, 1.3)
    S['weather']['labels'].update(clear='Blue hour on fresh snow')
    for q in S.get('glasshouses', []): q['people'] = {**q.get('people', {}), **PL['look'], 'jackets': .8, 'kids': .14}      # (in the glass rooms too)
