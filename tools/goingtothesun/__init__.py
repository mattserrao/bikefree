"""Going-to-the-Sun Road's own parts (24 Dec 2026): each has apply(S, api) and is called from tools/goingtothesun_scenes.py."""
# metres along the ride (tools/goingtothesun/road.py draws it)
LODGE, AVALANCHE, LOOP, WEST, HAYSTACK, WEEPING, BIGBEND, ARCHES = 4160, 7210, 13790, (14430, 14490), 16947, 17550, 17807, 18997
OBERLIN, PASS, EAST, SIYEH, JACKSON, SUNPOINT, BARING, GOOSE, RISING, FOOT, FINISH = 20117, 20610, (21630, 21705), 22800, 24670, 25836, 26236, 28055, 28400, 32060, 32930
TEXT = ('Glacier’s great road on a clear July morning, all its sights in one ride. From the boats at Apgar along Lake McDonald to the old lodge, up the turquoise creek through the cedars, round the Loop and onto the Garden Wall, '
        'where the road is cut into the cliff and the Weeping Wall comes down over it in flood. Over Logan Pass among snowfields and mountain goats, then down past Jackson Glacier to St. Mary Lake, Wild Goose Island, and a finish on the shore that looks back at every peak you have passed.')


def dress(S, api):
    from . import base
    parts = [base]
    for n in ('rock', 'west', 'wall', 'summit', 'east', 'finish', 'woods', 'life'):
        try: parts.append(__import__(f'goingtothesun.{n}', fromlist=['apply']))
        except ModuleNotFoundError: pass
    for p in parts: p.apply(S, api)
    return S
