"""Linn Cove Viaduct's own parts (24 Dec 2026): each has apply(S, api) and is called at the end of linncove() in tools/blueridge_scenes.py."""

# metres along the ride (measured on the map; the road is fixed, everything stands by these)
US321, CONE, MANOR, US221, SIMS, POND, DAM, BOATS = (2368, 2446), 4922, 5100, (6759, 6793), (7921, 8061), 8650, (10024, 10057), 10915
BOONE, GREEN, PILOT, WILSON, BOULDER = (13132, 13187), 16600, 18787, 19456, 19686
ROUGH, RIDGE, CREEK, YONA, LINN = 20683, (21110, 21226), (22138, 22289), 22610, (22904, 23287)
BRIDGES = [US321, US221, SIMS, DAM, BOONE, (15603, 15672), (16247, 16364), (20038, 20132), (20293, 20438), RIDGE, (21892, 22019), CREEK, LINN]


def dress(S, api):
    from . import light, forest, hero, chapters, life
    for p in (light, forest, hero, chapters, life): p.apply(S, api)
    return S
