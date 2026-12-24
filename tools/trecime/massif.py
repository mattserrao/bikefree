"""[trecime treatment, 24 Dec 2026] The Tre Cime as the ride sees them: their famous side, all three apart (the owner's choice; in life it faces north, away from this road), 280 m farther off than life so that they fit into the finish picture.
From the lake and from the finish the eye goes the same way, 40° east of north, so one front serves the whole ride.
Metres: u to the right and v away, as the rider sees them; z above the sea. scree(u, v) is the land they stand on (ground.py lays it, kit.py stands the rock in it)."""
import math
import numpy as np

K = 6378137 * math.pi / 180; FINISH = (46.611967, 12.294488); BEAR = math.radians(40); KX = K * math.cos(math.radians(46.615)); DIST = 1250
F_, R_ = (math.sin(BEAR), math.cos(BEAR)), (math.cos(BEAR), -math.sin(BEAR))      # (east, north) of straight ahead and of right
HERE = (FINISH[0] + DIST * F_[1] / K, FINISH[1] + DIST * F_[0] / KX); BASE, TOP = 2530, 3050
xy = lambda la, lo: ((lo - HERE[1]) * KX, (la - HERE[0]) * K)
latlon = lambda x, y: (HERE[0] + y / K, HERE[1] + x / KX)
uv = lambda x, y: (x * R_[0] + y * R_[1], x * F_[0] + y * F_[1])
en = lambda u, v: (u * R_[0] + v * F_[0], u * R_[1] + v * F_[1])
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

# each tower: where it stands, half its width and depth, its outline against the sky (u from its middle, height), how much wider its foot is
TOWERS = {
    'grande': dict(u=0, v=0, a=212, b=165, foot=1.10, seed=4, sky=((-240, 2690), (-214, 2880), (-200, 2934), (-168, 2940), (-160, 2976), (-118, 2984), (-108, 3018), (-76, 3024), (-64, 3052), (-18, 3056), (-8, 3030), (40, 3024), (52, 2984), (100, 2976), (112, 2926), (158, 2912), (170, 2846), (202, 2828), (212, 2730), (244, 2620))),
    'ovest': dict(u=520, v=45, a=228, b=170, foot=1.08, seed=9, sky=((-256, 2690), (-232, 2900), (-222, 2952), (-176, 2958), (-168, 2988), (-120, 2994), (-108, 3016), (-52, 3012), (-40, 2978), (-22, 2976), (-10, 2998), (34, 2990), (46, 2938), (92, 2928), (104, 2870), (148, 2856), (160, 2790), (200, 2772), (214, 2690), (258, 2600))),
    'piccola': dict(u=-440, v=25, a=122, b=112, foot=1.18, seed=15, sky=((-146, 2600), (-118, 2716), (-108, 2752), (-84, 2758), (-74, 2838), (-52, 2850), (-44, 2912), (-24, 2920), (-12, 2966), (6, 2964), (18, 2898), (38, 2890), (50, 2816), (76, 2804), (88, 2716), (112, 2700), (134, 2600))),
    'frida': dict(u=-276, v=-20, a=52, b=60, foot=1.5, seed=21, sky=((-60, 2590), (-34, 2735), (-8, 2806), (10, 2790), (34, 2700), (62, 2580))),
    'piccolissima': dict(u=-612, v=-10, a=42, b=52, foot=1.6, seed=26, sky=((-50, 2570), (-26, 2700), (-4, 2752), (14, 2730), (30, 2650), (52, 2560))),
    'spalla': dict(u=250, v=60, a=46, b=70, foot=1.7, seed=31, sky=((-56, 2570), (-28, 2650), (0, 2700), (22, 2664), (56, 2560))),
    # (buttresses that lean on the great walls and end in points of their own)
    'spigolo': dict(u=-146, v=-92, a=44, b=60, foot=1.35, seed=41, sky=((-52, 2560), (-34, 2760), (-12, 2838), (8, 2824), (24, 2740), (52, 2560))),
    'pilastro': dict(u=122, v=-100, a=38, b=56, foot=1.4, seed=43, sky=((-46, 2550), (-22, 2690), (2, 2752), (20, 2700), (46, 2550))),
    'scoiattoli': dict(u=362, v=-58, a=46, b=62, foot=1.35, seed=47, sky=((-54, 2560), (-36, 2800), (-14, 2874), (10, 2852), (28, 2750), (54, 2570))),
    'demuth': dict(u=606, v=-74, a=42, b=58, foot=1.4, seed=53, sky=((-50, 2550), (-26, 2700), (-4, 2778), (18, 2720), (50, 2550))),
    'gialla': dict(u=-392, v=-58, a=36, b=46, foot=1.4, seed=59, sky=((-44, 2550), (-22, 2720), (-2, 2806), (16, 2744), (44, 2550))),
    'mulo': dict(u=812, v=40, a=70, b=80, foot=1.5, seed=37, sky=((-80, 2570), (-44, 2650), (-10, 2676), (30, 2640), (80, 2545)))}


def noise(x, y, cell, seed):
    """smooth noise, −1 to 1        pure"""
    x, y = np.asarray(x, float), np.asarray(y, float); i, j = np.floor(x / cell), np.floor(y / cell); f, g = x / cell - i, y / cell - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    def h(a, b): n = (a.astype(np.int64) * 374761393 + b.astype(np.int64) * 668265263 + seed * 1442695041) & 0x7fffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff; return ((n ^ (n >> 16)) & 0xffff) / 32767.5 - 1
    return (h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g


def scree(u, v):
    """The land under the towers: cones of scree that lean against the walls and run out into the high pasture, a gully below every gap; behind the towers it falls away."""
    u, v = np.asarray(u, float), np.asarray(v, float); d = np.maximum(0, -v - 120); gap = sum(np.exp(-((u - c) / w) ** 2) for c, w in ((-205, 60), (262, 70), (-545, 50), (780, 80)))
    h = BASE + 10 - .62 * np.minimum(d, 190) - .30 * np.clip(d - 190, 0, 260) - .085 * np.maximum(0, d - 450); fan = S(0, 120, d) * S(620, 260, d); h = h + fan * (11 * noise(u, v * .12, 90, 3) + 5 * noise(u, v * .2, 34, 5)) + gap * (22 - 34 * fan)
    side = np.maximum(0, np.maximum(-690 - u, u - 900)); h = h - .42 * side + 14 * noise(u, v, 240, 7) * S(200, 700, d + side); return h - .30 * np.maximum(0, v - 190)


# taller and slimmer than life, the feet as they stand
for _n, _q in TOWERS.items(): _k = .87 if _q['a'] > 100 else .92; _q['a'] *= _k; _q['sky'] = tuple((u * _k, BASE + (z - BASE) * 1.05) for u, z in _q['sky'])
