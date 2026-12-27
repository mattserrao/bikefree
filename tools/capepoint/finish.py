"""Where the land runs out: from the line the camera climbs a hundred metres and looks at the light between its two seas, False Bay left, the Atlantic right. Boards, sights, words."""
from . import plan as P, way as W


def apply(S, api):
    END, FIN, info, town, alt = (api[k] for k in ('END', 'FIN', 'info', 'town', 'alt')); a, b = P.COVE
    S['finishView'] = {**S['finishView'], 'coastM': 24, 'bearingDeg': 113, 'side': 'right', 'pushM': 60, 'pushDeg': 293, 'liftM': 96, 'pitchDeg': -7, 'viewDeg': 74, 'arcM': 8, 'arcUpM': 5, 'holdS': 8, 'swingS': 9, 'clearM': 0}
    S['roadStub'] = {**(S.get('roadStub') or {}), 'lengthM': 4}
    S['sights'] = [{'name': 'Cape Point lighthouse', 'lat': P.LIGHT[0], 'lon': P.LIGHT[1], 'topM': 362, 'footM': 268, 'wideM': 26}, {'name': 'Dias Cross', **dict(zip(('lat', 'lon'), W.at(*P.CROSS))), 'topM': round(float(W.ground(*W.pos(*P.CROSS))) + 19), 'wideM': 5}]
    S['boards'] = [info(50, 'Cape Doctor Classic', f'Cape Point {END / 1000:.1f} km'), town(260, 'Simon’s Town'), alt(a - 60, 'Boulders', 0, 'African penguins'), info(5640, 'Miller’s Point'), alt(P.WALL[0] - 90, 'Baboons', 0, 'Do not feed'), info(9970, 'Smitswinkel Bay'), alt(P.GATE - 90, 'Cape of Good Hope', 0, 'Nature reserve'), alt(P.CREST - 80, 'Smitswinkel', 190), info(P.FARM[0] - 120, 'Buffelsfontein'), info(P.CROSS[0] - 130, 'Dias Cross'), info(FIN - 420, 'Cape Point', '0.4 km')]
    for q in S['boards']: q['front'] = True
    S['raceDay'].pop('flammeRouge', None); S['noGantryM'] = [8200, 12700, 22700, FIN - 1000]; S['noStartGantryM'] = [9350, 22915]
    S['description'] = ('To the end of the Peninsula on a bright, windy morning. Out of Simon’s Town to the cove where penguins stand among the boulders and cross in front of your wheel, along the rocky edge of False Bay, under the cliff where baboons run on the sea wall, and in at the white gate of the reserve. '
                        'Then sandstone towers and proteas, ostriches that race you, and a lighthouse that grows ahead for the last seven kilometres. A steamer lies on the sand, something pale sails out of the fog, and at the line two seas meet under the light.')
    S['preview'] = {'positionM': 2700, 'camera': 'chase'}
