"""Who is about: people in Yaiza, pickers and visitors, the driver of the camels, those who came to see the fire; gulls at El Golfo."""
from timanfaya import stretches as M


def apply(S, api):
    G = lambda m, s, lat, al, n, pose, face, kids=.12: {'atM': m, 'side': s, 'lat': lat, 'alongM': al, 'count': n, 'pose': pose, 'face': face, 'kids': kids}
    S['roadsidePeople'] = [G(731, 'right', [11, 30], 22, 22, 'mixed', 'around', .2), G(420, 'left', [6.4, 7.6], 9, 4, 'mixed', 'around'), G(560, 'right', [6.4, 7.6], 9, 5, 'talk', 'around'), G(905, 'left', [6.4, 7.6], 9, 5, 'cheer', 'road'), G(1080, 'right', [6.4, 7.6], 9, 5, 'cheer', 'road'), G(M.BODEGA + 4, 'left', [8, 15], 16, 12, 'mixed', 'around', .1), G(2305, 'right', [8, 14], 9, 4, 'talk', 'around'),
        G(5955, 'right', [9, 17], 14, 7, 'photo', 'around'), G(8190, 'right', [9, 13], 14, 9, 'photo', 'away', .3), G(8640, 'right', [8, 12], 14, 8, 'photo', 'away', .2), G(9330, 'left', [8, 12], 9, 5, 'photo', 'around'), G(10795, 'left', [6.6, 7.6], 16, 7, 'photo', 'away'), G(11260, 'left', [8, 13], 10, 7, 'photo', 'road', .1),
        G(13085, 'left', [6.0, 7.0], 12, 11, 'photo', 'away', .2), G(13230, 'left', [6.0, 6.9], 18, 8, 'photo', 'away', .2), G(13560, 'left', [6.0, 6.9], 12, 6, 'photo', 'away'), G(13940, 'left', [8, 18], 24, 14, 'mixed', 'around', .2), G(14075, 'left', [8, 18], 20, 10, 'talk', 'around'),
        G(11955, 'left', [7.8, 9.5], 20, 8, 'photo', 'away', .2), G(1668, 'right', [7, 12], 12, 6, 'photo', 'around', .2), G(15560, 'right', [8, 13], 12, 8, 'photo', 'around'), G(14850, 'right', [7, 11], 10, 7, 'photo', 'around'), G(16300, 'right', [7, 10], 10, 6, 'photo', 'around'), G(17650, 'right', [7, 10], 12, 9, 'photo', 'around'), G(18400, 'right', [7, 10], 10, 7, 'photo', 'around'), G(19250, 'right', [7, 11], 16, 14, 'photo', 'around'), G(19600, 'right', [7, 11], 16, 14, 'cheer', 'road')]
    S['life'].update(ravens=0, eagles=1, gulls=14); S['company'] = 4
    S['finishView'] = {**{k: v for k, v in S['finishView'].items() if k != 'viewDeg'}, 'bearingDeg': 53, 'side': 'right', 'pushM': 3, 'liftM': 8, 'pitchDeg': 9}      # (into the burning crater)
