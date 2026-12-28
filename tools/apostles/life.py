"""What moves beside the ride: the Apostle that falls, humpbacks that leap close under the cliff, people at the edges and on the decks, muttonbirds coming home at dusk, the camera's own looks at all of it."""
import json, os
from apostles import fall, rock_kit
HERE = os.path.dirname(os.path.abspath(__file__))

EDGES = [(4890, 6, 20), (5660, 6, 19), (7470, 5, 17), (8140, 6, 17), (9930, 12, 17), (11470, 6, 19), (12975, 6, 21), (14350, 6, 18), (15210, 7, 17), (16010, 7, 17), (16790, 6, 17)]      # (metre, how many, metres left)
WHALES = [(10690, -168, 3.4, 2.0, 13), (10775, -215, 2.8, 7.5, 13), (16610, -262, 4.0, 2.2, 13), (16690, -318, 3.2, 8.4, 13)]      # (metre, right, scale, its first leap so many seconds after the ride has come near, the next so many later)


def apply(S, api, decks):
    W, put = api['way'], api['put']; END = api['END']; fall.base(S); h = rock_kit.ground(); P = S['place']
    S['landPaint'] = {'file': 'textures/land/apostles.webp', 'box': json.load(open(os.path.join(HERE, 'paint.json'))), 'dry': True}
    S['breach'] = [{'asset': 'ap_leaper', 'atM': m, 'right': r, 'headDeg': round(W.head(m) + 8), 'scale': k, 'highM': round(6.2 * k), 'fromM': m - 240, 'toM': m + 130, 'firstS': first, 'everyS': every, 'splashM': round(5.4 * k), 'airS': 4.4, 'restM': 1.2} for m, r, k, first, every in WHALES]
    people = [dict(atM=m, side='left', lat=[l, l + 4], alongM=7, count=n, pose='mixed', face='away') for m, n, l in EDGES]
    for m, l in decks:
        x, z = W.xz(m, -l - 4); people.append(dict(at=list(W.at(m, -l - 4)), yM=round(float(h([x], [z])[0]) + .4, 1), faceDeg=round(W.head(m) + 270) % 360, lat=[0, 3], alongM=3.5, count=6, pose='mixed', face='road', atM=m, side='left'))
    S['roadsidePeople'] = S.get('roadsidePeople', []) + people
    e = lambda m, r, up: [*W.at(m, r), up]
    S['eveningFlight'] = {'fromM': 15900, 'toM': END, 'path': [e(17300, -900, 20), e(17480, -520, 34), e(17560, -260, 46), e(17620, -60, 50), e(17600, 160, 58), e(17480, 420, 70)], 'count': 420, 'wingM': 1.05, 'mps': 13, 'spreadM': [60, 16], 'beat': 3.4, 'color': '#1c1a1e'}
    import finish; at = lambda m, r: dict(zip(('lat', 'lon'), W.at(m, r)))
    G = [('The Gellibrand marsh', 700, 960, 900, 120, 8, 30, {}), ('The beach', 1880, 2060, 2010, -150, 8, 44, {}), ('The Gellibrand marsh', 2380, 2620, 2560, 130, 8, 40, {}), ('The beach', 3300, 3480, 3440, -150, 8, 44, {}), ('Gog and Magog', 4660, 4960, 5000, -195, 44, 26, {}), ('The Twelve Apostles', 6110, 6420, 6610, -210, 70, 30, {}), ('An Apostle falls', 7110, 7370, 7318, -138, 70, 56, {}), ('The Twelve Apostles', 7860, 8130, 8220, -215, 80, 34, {}), ('The last Apostles', 8590, 8830, 8900, -215, 74, 34, {}),
         ('Loch Ard Gorge', 9700, 9950, 9905, -120, 24, 66, dict(liftM=7, downDeg=6)), ('Whales', 10500, 10780, 10740, -160, 16, 46, {}), ('The arch', 11660, 11930, 11960, -215, 36, 38, {}), ('Rutledge Creek', 12760, 13000, 13050, -230, 40, 36, {}), ('The farms\' cove', 14130, 14370, 14400, -215, 60, 36, {}), ('Sentinel Rock', 15020, 15250, 15230, -210, 66, 36, {}), ('Sentinel Rock', 15760, 16010, 16010, -210, 66, 36, {}), ('Whales at sunset', 16430, 16680, 16640, -260, 20, 48, {})]
    finish.glances()['apostles'] = [dict(name=n, fromM=a, toM=b, **at(m, r), topM=t, maxDeg=d, backM=4, wideDeg=6, easeM=70, **{'liftM': 3.4, 'downDeg': 3, **o}) for n, a, b, m, r, t, d, o in G]
