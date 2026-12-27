"""Every place and measure of the ride, in metres ridden and metres right of the road (minus: left); ground.py shapes the land to it, rock_kit.py the rock, the other files dress it."""
from . import way as W

VEGA = (0, 470)                     # the street
VIAP = 5520                         # the picnic meadow
SUN = 8600                          # here the rider comes out of the cloud
CUENA = (10352, 10760)              # the ramp of 23.5 %, between its hairpin and the first easing
LOOK = (10440, 10610)               # from here one looks down on the road just climbed (8.7 to 10.3)
GATE = 11262                        # El Aviru: the rock one rides through
TOP = 12420
END, FIN = W.END, W.FIN
BENDS = (1825, 2192, 2394, 3134, 3196, 3302, 3706, 3921, 4525, 6727, 6861, 7025, 7082, 7145, 7325, 8456, 9556, 9917, 10295, 10960, 11027, 11420, 11611, 11821, 11937, 12344, 12440)

# towers of limestone beside the upper road: name, metre, metres right of it, radius of the foot, height, seed, spires round the great one
TOWERS = [('bruxa', 7655, 14, 5.6, 19, 151, 3), ('bruxo', 7702, -13.5, 4.6, 14, 157, 2), ('vieya', 8150, 14.5, 6.2, 22, 163, 4),
          ('picona', 9668, 15.5, 6.5, 24, 11, 4), ('piconb', 9726, 14.5, 5.0, 17, 23, 3), ('piconc', 9612, -17, 5.0, 15, 31, 2),
          ('aguja', 10812, 17, 7.0, 31, 41, 5), ('fraile', 10905, 15, 5.0, 21, 53, 3), ('monja', 11140, 16, 5.6, 24, 61, 3), ('dedo', 11352, -13, 4.6, 19, 71, 2),
          ('torrea', 11510, -15, 6.2, 26, 83, 4), ('torreb', 11690, 15, 6.0, 23, 97, 3), ('torrec', 11884, -14.5, 5.4, 20, 103, 3), ('hermano', 12040, 15, 5.2, 18, 113, 3), ('centinela', 12262, 17, 6.4, 25, 127, 4), ('perro', 12604, -19, 5.0, 12, 131, 4),
          ('fina', 13040, -15.5, 4.6, 21, 137, 3), ('finb', 13046, 17, 5.2, 26, 139, 4)]      # (the last two: needles the road runs out between)

# level ground beside the road: from, to, metres right of it from, to, over the road, how wide its slope
PADS = [(VIAP - 60, VIAP + 130, -34, -4, -.18, 22), (VIAP - 40, VIAP + 90, 4, 30, -.18, 18), (12930, END + 40, -26, 30, -.14, 22)] + [(m - 6, m + 6, *((-20, -8) if g < 0 else (8, 21)), .1, 13) for m, g in ((1860, -1), (2700, -1), (3040, -1), (3340, 1), (3600, -1), (4250, -1))]      # (the last: a granary's own ground)
# lines of sight kept open: the eye (metre, metres over the road), the stretch of road it looks at
EYES = [((9240, 3.2), (10356, 10720)), ((9640, 3.2), (10356, 10720)), ((10470, 6), (8760, 10040)), ((10530, 6), (8760, 10160)), ((10580, 7), (8800, 10160))]
WALL = (10772, 10924)              # the goats' wall over the end of the Cueña: from, to
# the brook in the oak wood: metre, metres right of the road (minus: left), half the bed's width, how far the water lies under the road; it runs down with the road, so against the ride
BROOK = [(3752, -74, 2.0, 11), (3790, -38, 2.2, 5.4), (3840, -19, 2.4, 3.0), (3960, -16.5, 2.4, 2.4), (4048, -16.5, 2.4, 2.4), (4062, -17.5, 1.6, 2.3)]
MILL = 4040; MAJADA = 11990


def brook():
    """[x, z, half width, height] downstream"""
    import numpy as np
    from scipy.ndimage import gaussian_filter1d as g
    r = np.array(BROOK, float); m = np.arange(r[0, 0], r[-1, 0] + 1, 5.); lat, half, deep = (np.interp(m, r[:, 0], r[:, k]) for k in (1, 2, 3)); lat = g(lat + 1.3 * np.sin(m / 31.) + .8 * np.sin(m / 11.), 2); P = np.array([W.plan(a, b) for a, b in zip(m, lat)]); z = np.minimum.accumulate(g(np.array([W.ele(a) for a in m]) - g(deep, 2), 2)[::-1])[::-1]
    return np.c_[g(P[:, 0], 1.5), g(P[:, 1], 1.5), half, z][::-1].round(3)
