"""Where the land runs out: from the line the camera climbs a hundred metres and looks at the light between its two seas, False Bay left, the Atlantic right. Boards, sights, words."""
import math
from . import plan as P, way as W


def apply(S, api):
    END, FIN, info, town, alt = (api[k] for k in ('END', 'FIN', 'info', 'town', 'alt')); a, b = P.COVE
    S['finishView'] = {**S['finishView'], 'coastM': 24, 'bearingDeg': 113, 'side': 'right', 'pushM': 60, 'pushDeg': 293, 'liftM': 96, 'pitchDeg': -7, 'viewDeg': 74, 'arcM': 8, 'arcUpM': 5, 'holdS': 8, 'swingS': 9, 'clearM': 0}
    S['roadStub'] = {**(S.get('roadStub') or {}), 'lengthM': 4}
    S['sights'] = [{'name': 'Cape Point lighthouse', 'lat': P.LIGHT[0], 'lon': P.LIGHT[1], 'topM': 362, 'footM': 268, 'wideM': 26}, {'name': 'Dias Cross', **dict(zip(('lat', 'lon'), W.at(*P.CROSS))), 'topM': round(float(W.ground(*W.pos(*P.CROSS))) + 19), 'wideM': 5}]
    # the road ends here for good: a low white-coped wall across it, flowers before and behind, a way through for those who walk up to the light
    h = math.radians(W.head(END - 3)); (x, y), d, n = W.pos(END - .5), (math.sin(h), math.cos(h)), (math.cos(h), -math.sin(h)); yaw = round(math.degrees(math.atan2(d[0], -d[1])), 1)
    def past(k, u, v, turn=0, **o): S['roadKit']['items'].append({'asset': k, 'll': W.ll7(x + d[0] * u + n[0] * v, y + d[1] * u + n[1] * v), 'yaw': round((yaw + turn) % 360, 1), **o})
    for v in (-14, -10, -6, -2, 2, 6, 10): past('muur', 6.5 + .012 * v * v, v, -1.4 * v, foot=False)
    for i, v in enumerate((-13, -10.6, -8, -5.4, -3, -.6, 1.8, 4.2, 6.6, 9)): past(('protea0', 'aronskelk', 'protea1', 'aalwyn1')[i % 4], 4.6 + .012 * v * v, v, 50 * i, scale=1.0); past(('aalwyn0', 'protea0', 'protea2')[i % 3], 8.6 + .012 * v * v, v + 1, 70 * i, scale=1.3)
    S['boards'] = [info(50, 'Cape Doctor Classic', f'Cape Point {END / 1000:.1f} km'), town(260, 'Simon’s Town'), alt(a - 60, 'Boulders', 0, 'African penguins'), info(5640, 'Miller’s Point'), alt(P.WALL[0] - 90, 'Baboons', 0, 'Do not feed'), info(9970, 'Smitswinkel Bay'), alt(P.GATE - 90, 'Cape of Good Hope', 0, 'Nature reserve'), alt(P.CREST - 80, 'Smitswinkel', 190), info(P.FARM[0] - 120, 'Buffelsfontein'), info(P.CROSS[0] - 130, 'Dias Cross'), info(FIN - 420, 'Cape Point', '0.4 km')]
    for q in S['boards']: q['front'] = True
    S['raceDay'].pop('flammeRouge', None); S['noGantryM'] = [8200, 12700, 22700, FIN - 1000]; S['noStartGantryM'] = [9350, 22915]
    S['description'] = ('To the end of the Peninsula on a bright, windy morning. Out of Simon’s Town to the cove where penguins stand among the boulders and cross in front of your wheel, along the rocky edge of False Bay, under the cliff where baboons run on the sea wall, and in at the white gate of the reserve. '
                        'Then sandstone towers and proteas, ostriches that race you, and a lighthouse that grows ahead for the last seven kilometres. A steamer lies on the sand, something pale sails out of the fog, and at the line two seas meet under the light.')
    S['preview'] = {'positionM': 2700, 'camera': 'chase'}
