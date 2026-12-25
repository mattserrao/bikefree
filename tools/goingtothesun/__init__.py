"""Going-to-the-Sun Road's own parts (24 Dec 2026): each has apply(S, api) and is called from tools/goingtothesun_scenes.py."""
# metres along the ride (tools/goingtothesun/road.py draws it)
LODGE, AVALANCHE, LOOP, WEST, HAYSTACK, WEEPING, BIGBEND, ARCHES = 4160, 7210, 13790, (14430, 14490), 16947, 17550, 17807, 18158
OBERLIN, PASS, EAST, SIYEH, JACKSON, SUNPOINT, BARING, GOOSE, RISING, FOOT, FINISH = 20117, 20610, (21630, 21705), 22800, 24670, 25836, 26236, 27960, 28400, 32060, 32930
TEXT = ('Glacier’s great road on a clear July morning, all its sights in one ride. From the boats at Apgar along Lake McDonald to the old lodge, up the turquoise creek through the cedars, round the Loop and onto the Garden Wall, '
        'where the road is cut into the cliff and the Weeping Wall comes down over it in flood. Over Logan Pass among snowfields and mountain goats, then down past Jackson Glacier to St. Mary Lake, Wild Goose Island, and a finish on the shore that looks back at every peak you have passed.')


def dress(S, api):
    from . import base, west, wall, summit, east, finish, life
    for p in (base, west, wall, summit, east, finish, life): p.apply(S, api)
    # a boulder lies at the foot of its bank, not in it
    for q in S['place']:
        if q['asset'].startswith('gs_wornrock') and not q.get('overRoad'):
            while q['lateralM'] > (9.4 if q['asset'][-1] == 'c' and q.get('scale', 1) > .7 else 7.9) and west.rel(q['atM'], q['side'], q['lateralM']) > 1.2: q['lateralM'] = round(q['lateralM'] - .4, 1)
    # what stands on a parking yard stands on its paving, at the road's height (the ground under a yard lies lower)
    for l in S['lookouts']:
        for q in S['place']:
            if q.get('side') == l['side'] and q.get('atM') is not None and abs(q['atM'] - l['atM']) < l['lengthM'] / 2 and 3.4 < q['lateralM'] < 3.6 + l['widthM'] and not q['asset'].startswith(('gs_store', 'gs_cottage')): q.pop('y', None); q['roadYM'] = .1
        for c in S['roadsidePeople']:
            if c.get('side') == l['side'] and c.get('atM') is not None and abs(c['atM'] - l['atM']) < l['lengthM'] / 2 and c['lat'][0] < 3 + l['widthM']: c['lat'] = [min(c['lat'][0], 6 + l['widthM'] * .2), 2.7 + l['widthM']]; c['roadYM'] = .1
        if l['style'] == 'gravel': l['color'] = '#8c8374'
        if l['atM'] < JACKSON: l['benches'] = False
        if l['side'] == 'left': l['side'] = 'inland'      # (the yards' own word for it)
    return S
