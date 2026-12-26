"""The Fifth Station: the last straight on the spur's crest, the cone ahead, cloud on both sides; lodges on the left, the small shrine on the right, and past the line the climbers' gate and their path."""
import math, random
import numpy as np
from . import GAL, HOME, SPUR, way
from .build import kit, lean, put


def apply(S, api):
    H = api['H']; P = S['place']; mput = H['put']; END, FIN = api['END'], api['FIN']; R = random.Random(41)
    for a, b in GAL:      # the avalanche galleries, 8 m at a time along the road, and the way in
        P += [mput('jp_sekkaku', m + 4, 'right', 0, facing='along', rot=90, overRoad=True, lean=True, roadYM=0, clearM=15) for m in range(a, b, 8)] + [mput('jp_sekkakuiri', a, 'right', 0, facing='along', rot=90, overRoad=True, roadYM=0, clearM=12)]
    for a, b in GAL: [put(S, 'fg_fuchi', m + 4, 4.55, up=0, lean=lean(m + 4, 4, 1)) for m in range(a, b, 8)]
    # a wing of stone at each mouth, from the gallery to the hill, with fallen lava at its foot
    for a, b in GAL:
        for m, r in ((a - 2.5, 180), (b + .7, 0)): put(S, 'fg_sodekabe', m, 9.55, up=0, face='along', rot=r); put(S, 'fg_yogan0', m + (-3.2 if r else 3.2), 7.3, scale=1.35, rot=m % 360); put(S, 'fg_yogan2', m + (-3 if r else 3), 12.6, scale=1.1, rot=50)
    # the square: asphalt beside the road, the lodges behind it
    for m in range(26566, END + 26, 12):
        for sd in (1, -1): put(S, 'fg_hiroba', min(m, END + 40), sd * 9.7, up=.03, scale=1.015, lean=lean(min(m, END - 7), 6, sd))
    for k, m, l in (('fg_koya3', 26578, 17), ('fg_koya0', 26598, 17.5), ('fg_koya2', 26622, 17), ('fg_koya1', 26645, 18), ('fg_koya3', 26664, 17)): put(S, k, m, -l, up=.05)
    put(S, 'fg_torii', 26596, 13.5, up=.03); put(S, 'fg_yashiro', 26596, 25, up=.9)
    put(S, 'fg_koya3', 26628, 17, up=.05); put(S, 'fg_koya2', 26648, 17.5, up=.05)
    for m in range(26470, 26560, 14): [put(S, 'fg_nobori', m, sd * 5.4) for sd in (1, -1)]
    for m in range(26680, END - 6, 10): put(S, 'fg_rope', m, 17.5)
    # past the line: the square goes on to the climbers' gate, lodges on both sides of it, and from the gate the path between its ropes up the red slope, the cone over everything
    m0 = END - 2; x0, z0 = way.plan(m0); h = way.head(m0 - 20); a = math.radians(h); fx, fz = math.sin(a), -math.cos(a); y0 = way.ele(m0)
    def on(asset, d, r, up=.075, turn=0, **o): x, z = x0 + fx * d - fz * r, z0 + fz * d + fx * r; kit(S)['items'].append({'asset': asset, 'atM': END, 'side': 'right', 'lat': 1, 'll': list(way.latlon(x, z)), **({'y': round(y0 + up, 3)} if up is not None else {}), 'yaw': round(-h + turn, 2), **o})
    for d in np.arange(7.0, 57, 12):
        for r in range(-24, 25, 12): on('fg_hiroba', d, r)
    on('fg_ootorii', 50, 0, -.05, 180); [on('fg_dan', 50, r, .1) for r in (-20, -14, 14, 20)]; [on('fg_toro', 46, r, .04) for r in (-9, 9)]
    on('fg_koya0', 26, -31, .05, -90); on('fg_koya1', 24, 31, .05, 90); on('fg_koya2', 47, -31, .05, -90); on('fg_koya0', 44, 31, .05, 90)
    for d in (14, 24, 34, 44): [on('fg_nobori', d, r, .03) for r in (-10.5, 10.5)]
    for i, d in enumerate((60, 69.4, 78.8, 88.2, 97.6)): [on('fg_rope', d, r + 1.5 * i, None, 90) for r in (-3.2, 3.2)]
    for d, r in ((66, 12), (72, -13), (88, 16), (94, -9)): on(f'fg_yogan{d % 3}', d, r, None, d * 7, scale=1.4)
    on('fg_kerun', 64, -8, None, 0, scale=1.4); on('fg_kerun', 64, 8, None, 40, scale=1.3)
