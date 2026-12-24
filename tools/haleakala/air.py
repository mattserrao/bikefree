"""Cloud and light: grey at the gate, out of it at km 1.8, the white floor left farther and farther below; the river of cloud over the crater's northern wall; the rider's shadow in its ring."""


def apply(S, api):
    S['cloudSea'] = {**S['cloudSea'], 'topM': 1990, 'reliefM': 150, 'aboveM': [2118, 2182], 'nearGround': True, 'cover': 1}
    S['weather'] = {**S['weather'], 'labels': {'clear': 'Out of the cloud, into the sunrise', 'clouds': 'High cloud, red sun', 'rain': 'Cloud over the rim'}, 'mist': {'fromM': -2000, 'rampM': 900, 'toM': 900, 'fadeM': 1000, 'amount': .8, 'closeM': 120, 'grey': .5}}
    S['cloudShreds'] = {'fromM': 1150, 'toM': 1950, 'windDeg': 235, 'mps': 7, 'amount': .55, 'count': 90, 'sizeM': [16, 46], 'highM': [.5, 26], 'acrossM': 300}
    S['landPaint'] = {'file': 'textures/land/haleakala.webp', 'box': [20.77, 20.70, -156.26, -156.17]}
    S['cloudFall'] = [{'path': [[20.7640, -156.2290], [20.7575, -156.2225], [20.7530, -156.2170], [20.7480, -156.2120], [20.7410, -156.2115], [20.7340, -156.2140], [20.7280, -156.2190], [20.7230, -156.2225]], 'widthM': [1100, 1000], 'count': 460, 'sizeM': [110, 260], 'mps': 11, 'deepM': 60},
                      {'path': [[20.7430, -156.1700], [20.7385, -156.1770], [20.7350, -156.1840], [20.7310, -156.1900], [20.7265, -156.1960], [20.7225, -156.2010]], 'widthM': [850, 1500], 'count': 380, 'sizeM': [130, 300], 'mps': 11, 'deepM': 70, 'seed': 911, 'keys': [[14300, 0], [15000, 1]]}]
    S['glory'] = {'zones': [[12380, 13230]], 'ringDeg': 7.5, 'downDeg': 8}
    S['description'] = 'House of the Sun. The gate stands in grey cloud among tall wet trees. Then the cloud is below you, white to the horizon, and there are walls of lava stone, cattle, a rider in a straw hat. A black flow lies across the slope; above it only silver shrubs, a red cone, ribs of old lava. At Leleiwi the ground on the right falls away and you look into the crater for the first time. Look left at Kalahaku and your own shadow rides on the cloud in a ring of colours. The last three kilometres run along the rim, with the great red hole beside you and cloud pouring into it, up to ten thousand feet.'
