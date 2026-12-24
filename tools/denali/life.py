"""The animals: few, near enough to know what they are at riding speed, each where it would be. Spots only, no herds by chance (js/world/toolbox/life/regional-herds.js has none for this road any more)."""


def spot(m, side, lat, kind, n, spread, **o): return {'atM': m, 'side': side, 'lat': lat, 'kind': kind, 'count': n, 'spreadM': spread, 'walk': 0, **o}


CARIBOU = ['caribouCow', 'caribouBull', 'caribouBull']
CROSS = 17470      # (where the herd goes over the road, Denali ahead on the left)


def apply(S, api):
    S['herdSpots'] = [
        spot(1130, 'right', 78, CARIBOU, 7, 16, walk=.3, scale=1.25),                     # on the Teklanika's gravel, below the road
        spot(4952, 'right', 12.5, 'moose', 1, .6, faceDeg=285, scale=1.2), spot(4960, 'right', 10.5, 'mooseCalf', 1, .6),      # by the beaver pond
        spot(6540, 'right', 12, ['caribouBull'], 4, 5, walk=.35, scale=1.2),
        spot(9330, 'right', 11.5, 'dallRam', 5, 9, walk=.4, scale=1.2), spot(9385, 'left', 17, 'dallRam', 4, 7, walk=.4, scale=1.2),      # white sheep in Igloo Canyon
        spot(10930, 'right', 12, 'moose', 2, 5, walk=.4, scale=1.15), spot(23700, 'left', 9.5, CARIBOU, 6, 8, walk=.35, scale=1.15), spot(22000, 'left', 11, CARIBOU, 5, 8, walk=.4, scale=1.15),
        spot(12640, 'right', 10.5, 'dallRam', 6, 9, walk=.4, scale=1.2),
        spot(14620, 'right', 6.7, 'ptarmigan', 9, 2.2, walk=.5, scale=2.4), spot(14985, 'left', 11, ['caribouCow'], 5, 7, walk=.45, scale=1.15),
        spot(16250, 'right', 11.5, 'grizzly', 1, .6, scale=1.2), spot(16259, 'right', 10, 'grizzlyCub', 2, 3.2, walk=.5, scale=1.15),      # the bears of Sable Pass, in the berries
        spot(18760, 'left', 11, CARIBOU, 4, 9, walk=.4, scale=1.1), spot(20820, 'right', 11.5, CARIBOU, 6, 11, walk=.45, scale=1.1),
        spot(21450, 'right', 6.8, 'wolf', 1, .3, faceDeg=95, scale=1.35),                    # a wolf at the road's edge, watching you come
        spot(24330, 'right', 13, 'dallRam', 5, 17, walk=.4, scale=1.2), spot(25560, 'right', 12, 'dallRam', 4, 7, walk=.4, scale=1.2)]
    S['herdCrossing'] = [{'atM': CROSS, 'from': 'left', 'kind': CARIBOU, 'count': 24, 'fromLat': 17, 'toLat': 12, 'leadM': 190, 'clearM': 16, 'fileM': 40, 'slantM': 9, 'scale': 1.25}]
    S['life'].pop('goats', None); S['life'].pop('bears', None); S['life'].pop('soft', None)
    S['life']['squirrels'] = [{'atM': m, 'radiusM': 40, 'count': 4} for m in (4600, 15970, 19600, 26590)]
    S['groundFlocks'] = [{'atM': 11050, 'side': 'left', 'lat': 9, 'count': 9, 'spreadM': 5, 'riseM': 34, 'span': .6, 'body': '#efece4', 'back': '#8a5f3c', 'wing': '#f6f4ee'}]      # ptarmigan that go up as you come
    # Denali stands in cloud until the herd is over the road
    S['summitCloud'] = {'lat': 63.4026, 'lon': -150.11, 'fromM': 16950, 'toM': 17560, 'baseM': 1900, 'topM': 6400, 'wideM': 9500, 'count': 66, 'sizeM': [1500, 3400], 'left': .22}
