"""The Fifth Station: the last straight on the spur's crest, the cone ahead, cloud on both sides; lodges on the left, the small shrine on the right, and past the line the climbers' gate and their path."""
import random
from . import GAL, HOME, SPUR, way
from .build import kit, lean, put


def apply(S, api):
    H = api['H']; P = S['place']; mput = H['put']; END, FIN = api['END'], api['FIN']; R = random.Random(41)
    for a, b in GAL:      # the avalanche galleries, 8 m at a time along the road, and the way in
        P += [mput('jp_sekkaku', m + 4, 'right', 0, facing='along', rot=90, overRoad=True, lean=True, roadYM=0, clearM=15) for m in range(a, b, 8)] + [mput('jp_sekkakuiri', a, 'right', 0, facing='along', rot=90, overRoad=True, roadYM=0, clearM=12)]
    for a, b in GAL: [put(S, 'fg_fuchi', m + 4, 4.55, up=0, lean=lean(m + 4, 4, 1)) for m in range(a, b, 8)]
    # the square: asphalt beside the road, the lodges behind it
    for m in range(26566, END + 26, 12):
        for sd in (1, -1): put(S, 'fg_hiroba', min(m, END + 40), sd * 9.7, up=.03, lean=lean(min(m, END - 7), 6, sd))
    for k, m, l in (('fg_koya3', 26578, 17), ('fg_koya0', 26598, 17.5), ('fg_koya2', 26622, 17), ('fg_koya1', 26645, 18), ('fg_koya0', 26670, 17.5)): put(S, k, m, -l, up=.05)
    put(S, 'fg_torii', 26596, 13.5, up=.03); put(S, 'fg_yashiro', 26596, 25, up=.9)
    put(S, 'fg_koya3', 26628, 17, up=.05); put(S, 'fg_koya2', 26648, 17.5, up=.05)
    for m in range(26470, 26560, 14): [put(S, 'fg_nobori', m, sd * 5.4) for sd in (1, -1)]
    for m in range(26680, END - 6, 10): put(S, 'fg_rope', m, 17.5)
