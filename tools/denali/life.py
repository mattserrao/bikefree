"""The animals: few, near enough to know what they are at riding speed, each where it would be. Spots only, no herds by chance (js/world/toolbox/life/regional-herds.js has none for this road any more)."""


def spot(m, side, lat, kind, n, spread, **o): return {'atM': m, 'side': side, 'lat': lat, 'kind': kind, 'count': n, 'spreadM': spread, 'walk': 0, **o}


CARIBOU = ['caribouCow', 'caribouBull', 'caribouBull']
CROSS = 17470      # (where the herd goes over the road, Denali ahead on the left)


def apply(S, api):
    S['herdSpots'] = [
        spot(1130, 'right', 78, CARIBOU, 7, 16, walk=.3, scale=1.25),                     # on the Teklanika's gravel, below the road
        spot(4960, 'right', 18, 'moose', 1, 1, scale=1.15), spot(4972, 'right', 15.5, 'mooseCalf', 1, 1),      # by the beaver pond
        spot(6340, 'left', 13, ['caribouBull'], 3, 6, scale=1.15),
        spot(9330, 'right', 15, 'dallSheep', 5, 9, scale=1.2), spot(9385, 'left', 17, 'dallSheep', 4, 7, scale=1.2),      # white sheep in Igloo Canyon
        spot(12640, 'right', 15, 'dallSheep', 6, 9, scale=1.2),
        spot(14620, 'right', 7.2, 'ptarmigan', 8, 3, scale=1.7),
        spot(16250, 'right', 15.5, 'grizzly', 1, 1, scale=1.15), spot(16261, 'right', 13.5, 'grizzlyCub', 2, 3.2, walk=.5, scale=1.15),      # the bears of Sable Pass, in the berries
        spot(18760, 'left', 15, CARIBOU, 4, 9, scale=1.1), spot(20820, 'right', 16, CARIBOU, 6, 11, walk=.2, scale=1.1),
        spot(21450, 'right', 7.6, 'wolf', 1, .5, faceDeg=95, scale=1.4),                    # a wolf at the road's edge, watching you come
        spot(24330, 'right', 13, 'dallSheep', 5, 8, scale=1.2), spot(25560, 'right', 12, 'dallSheep', 4, 7, scale=1.2)]
    S['herdCrossing'] = [{'atM': CROSS, 'from': 'left', 'kind': CARIBOU, 'count': 18, 'fromLat': 17, 'toLat': 12, 'leadM': 135, 'clearM': 16, 'fileM': 22, 'slantM': 9, 'scale': 1.25}]
    S['life'].pop('goats', None); S['life'].pop('bears', None); S['life'].pop('soft', None)
    S['life']['squirrels'] = [{'atM': m, 'radiusM': 40, 'count': 4} for m in (4600, 15970, 19600, 26590)]
    S['groundFlocks'] = [{'atM': 11050, 'side': 'left', 'lat': 9, 'count': 9, 'spreadM': 5, 'riseM': 34, 'span': .6, 'body': '#efece4', 'back': '#8a5f3c', 'wing': '#f6f4ee'}]      # ptarmigan that go up as you come
    # Denali stands in cloud until the herd is over the road
    S['summitCloud'] = {'lat': 63.4026, 'lon': -150.11, 'fromM': 16950, 'toM': 17560, 'baseM': 1900, 'topM': 5200, 'wideM': 8500, 'count': 54, 'sizeM': [1500, 3400], 'left': .22}
