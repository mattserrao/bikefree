"""What moves beside the ride: the Apostle that falls, humpbacks that leap close under the cliff, people at the edges and on the decks, muttonbirds coming home at dusk, the camera's own looks at all of it."""
import json, os
from apostles import fall, rock_kit
HERE = os.path.dirname(os.path.abspath(__file__))

EDGES = [(4890, 6, 20), (5660, 6, 19), (7470, 5, 17), (8140, 6, 17), (9930, 12, 17), (11470, 6, 19), (12480, 9, 21), (12975, 6, 21), (13530, 6, 20), (14350, 6, 18), (15210, 7, 17), (16010, 7, 17), (16790, 6, 17)]      # (metre, how many, metres left)
WHALES = [(10690, -168, 3.4, 2.0, 13), (10775, -215, 2.8, 7.5, 13), (16700, -262, 4.0, 2.2, 13), (16800, -330, 3.2, 8.4, 13)]      # (metre, right, scale, its first leap so many seconds after the ride has come near, the next so many later)


def apply(S, api, decks):
    W, put = api['way'], api['put']; END = api['END']; fall.base(S); h = rock_kit.ground(); P = S['place']
    S['landPaint'] = {'file': 'textures/land/apostles.webp', 'box': json.load(open(os.path.join(HERE, 'paint.json'))), 'dry': True}
    S['breach'] = [{'asset': 'ap_leaper', 'atM': m, 'right': r, 'headDeg': round(W.head(m) + 8), 'scale': k, 'highM': round(6.2 * k), 'fromM': m - (240 if m < 16000 else 140), 'toM': m + 130, 'firstS': first, 'everyS': every, 'splashM': round(5.4 * k), 'airS': 4.4, 'restM': 1.2, **({'glow': ['#ffd9a8', .42]} if m > 16000 else {})} for m, r, k, first, every in WHALES]
    people = [dict(atM=m, side='left', lat=[l, l + 4], alongM=7, count=n, pose='mixed', face='away') for m, n, l in EDGES]
    for m, l in decks:
        x, z = W.xz(m, -l - 4); people.append(dict(at=list(W.at(m, -l - 4)), yM=round(float(h([x], [z])[0]) + .4, 1), faceDeg=round(W.head(m) + 270) % 360, lat=[0, 3], alongM=3.5, count=6, pose='mixed', face='road', atM=m, side='left'))
    from apostles.coast import STAIR
    people += [dict(at=list(W.ll(STAIR[0] + dx, STAIR[1] + 4)), yM=round(1.2 + 44 * k, 1), faceDeg=156, lat=[0, 1.5], alongM=1.6, count=3, pose='mixed', face='road', atM=6033, side='left') for dx, k in ((-9.6, 1 / 6), (9.6, 2 / 6), (-9.6, 3 / 6), (9.6, 4 / 6))]
    S['roadsidePeople'] = S.get('roadsidePeople', []) + people
    # the marsh: reed along the water, birds that go up as the ride comes, still water without surf
    import random; R = random.Random(28); height = lambda m, r: float(h([W.xz(m, r)[0]], [W.xz(m, r)[1]])[0]); reed = [(m, sd, l) for m in range(360, 4120, 9) for sd in ('left', 'right') for l in range(11, 34, 2) if (sd == 'right' or m < 860) and R.random() < (.62 if (m // 130) % 3 else .16) and -.5 < height(m, l if sd == 'right' else -l) < .9]
    P += [put('ap_reeds', m, sd, round(l, 1), scale=round(R.uniform(.8, 1.35), 2), rot=R.randrange(360), clearM=0, keep=True) for m, sd, l in reed]
    S['groundFlocks'] = [{'atM': m, 'side': sd, 'lat': l, 'count': n, 'spreadM': 9, 'riseM': 17, 'span': sp, 'body': b, 'back': k, 'wing': w} for m, sd, l, n, sp, b, k, w in ((640, 'right', 19, 14, 2.3, '#f4f1ea', '#22201f', '#efece6'), (1330, 'right', 19, 16, 1.9, '#232226', '#1a191c', '#e9e6e0'), (2050, 'right', 19, 14, 2.3, '#f4f1ea', '#22201f', '#efece6'), (3080, 'right', 19, 18, 1.4, '#f4f1ea', '#ddd9d0', '#f6f4ef'), (6060, 'left', 40, 18, 1.2, '#f2f0ea', '#a9afb3', '#dfe2e2'), (11080, 'left', 40, 22, 1.2, '#f2f0ea', '#a9afb3', '#dfe2e2'))]
    S['stillWater'] = [dict(zip(('lat', 'lon'), W.at(m, r)), r=q) for m, r, q in ((520, 0, 440), (1260, 262, 395), (1900, 262, 395), (2540, 262, 395), (3180, 262, 395), (3820, 262, 395))]
    # behind the dunes, two finds: a boardwalk to a hide in the marsh, the surf patrol's beach in the widest gap
    P += [put('ap_marshwalk', 2170, 'right', 9.5, clearM=2, keep=True), put('ap_surfpost', 3392, 'left', 58, clearM=9, keep=True), put('ap_surfpost', 1962, 'left', 60, clearM=9, keep=True)] + [put(k, m, 'left', l, rot=q, clearM=2) for k, m, l, q in (('au_van', 3372, 13, 80), ('au_van', 3379, 13.4, 84), ('au_kar', 3400, 13, 95), ('au_van', 1975, 13, 86))]
    P += [dict(asset='au_surfers', atM=m, side='left', lateralM=l, yAbs=0, rot=round(W.head(m) + 90) % 360, clearM=0, overRoad=True) for m, l in ((3405, 158), (3350, 172), (1955, 168), (2010, 180))]
    S['roadsidePeople'] += [dict(atM=m, side='left', lat=[a, b], alongM=c, count=n, pose=p, face='away') for m, a, b, c, n, p in ((3390, 40, 72, 26, 14, 'mixed'), (3380, 16, 22, 8, 5, 'talk'), (1965, 44, 74, 24, 12, 'mixed'))] + [dict(atM=2170, side='right', lat=[24, 40], alongM=.5, count=5, pose='mixed', face='away', roadYM=0)]
    e = lambda m, r, up: [*W.at(m, r), up]
    S['eveningFlight'] = {'fromM': 15900, 'toM': END, 'path': [e(17300, -900, 20), e(17480, -520, 34), e(17560, -260, 46), e(17620, -60, 50), e(17600, 160, 58), e(17480, 420, 70)], 'count': 420, 'wingM': 1.05, 'mps': 13, 'spreadM': [60, 16], 'beat': 3.4, 'color': '#1c1a1e'}
    import finish; at = lambda m, r: dict(zip(('lat', 'lon'), W.at(m, r)))
    G = [('The Gellibrand marsh', 700, 960, 900, 120, 8, 30, {}), ('The beach', 1800, 1960, 1962, -110, 6, 44, {}), ('The hide in the marsh', 2010, 2190, 2172, 46, 4, 40, {}), ('The surf beach', 3230, 3410, 3398, -110, 6, 48, {}), ('Gog and Magog', 4660, 4960, 5000, -195, 44, 26, {}), ('Gibson Steps', 5590, 5900, 6040, -120, 14, 26, {}), ('The Twelve Apostles', 6110, 6420, 6610, -210, 70, 30, {}), ('An Apostle falls', 7110, 7370, 7318, -138, 70, 56, {}), ('The Twelve Apostles', 7860, 8130, 8220, -215, 80, 34, {}), ('The last Apostles', 8590, 8830, 8900, -215, 74, 34, {}),
         ('Loch Ard Gorge', 9700, 10060, 9905, -120, 24, 66, dict(liftM=7, downDeg=6)), ('Whales', 10500, 10780, 10740, -160, 16, 46, {}), ('The arch', 11660, 11930, 11960, -215, 36, 38, {}), ('The Loch Ard', 12330, 12590, 12500, -186, 20, 56, dict(liftM=5, downDeg=6)), ('Rutledge Creek', 12800, 13000, 13050, -230, 40, 36, {}), ('Rutledge Hill', 13330, 13570, 13530, -210, 60, 38, {}), ('The farms\' cove', 14130, 14370, 14400, -215, 60, 36, {}), ('Sentinel Rock', 15020, 15250, 15230, -210, 66, 36, {}), ('Sentinel Rock', 15760, 16010, 16010, -210, 66, 36, {}), ('Whales at sunset', 16520, 16780, 16740, -270, 20, 50, {})]
    finish.glances()['apostles'] = [dict(name=n, fromM=a, toM=b, **at(m, r), topM=t, maxDeg=d, backM=4, wideDeg=6, easeM=70, **{'liftM': 3.4, 'downDeg': 3, **o}) for n, a, b, m, r, t, d, o in G]
