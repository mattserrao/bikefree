"""NYC — the drive-edge kit (models/nyc/edges.json), user 5 Dec 2026 (item 4, "Central Park's drive edges"):
  nyc_lamp        the Central Park "Bacon" lamp post (Henry Bacon's 1911 design): a cast-iron post with a fluted flared
                  base and its brass number plate, collars, a slim fluted shaft, an acorn globe in a cap and finial. 3.45 m.
  nyc_fence_rail  2.4 m of low black steel post-and-rail (posts at both ends, a flat top rail and a round middle rail), 0.92 m.
  nyc_fence_hoop  2.4 m of the hoop-top fence round the lawns: a low bottom bar, end posts and six bowed hoops, 0.55 m.
  nyc_fence_post  a lone end post.
Z up, metres; the lamp's foot at the origin; the fences run along +X from the origin (a post there), foot at z = 0.
    $BLENDER_PY tools/blender/nyc/edges.py
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K

IRON = '#2a312e'; STEEL = '#1d2022'; BRASS = '#b49a52'; GLOBE = '#fff1cf'


def fluted(base, prof, n, depth, tint, name='fluted'):
    """A turned solid with n flutes (radius alternating r, r·(1-depth)): profile [(r, h)…]."""
    v, f = [], []
    for r, h in prof:
        for k in range(n):
            a = 2 * math.pi * k / n; rr = r * (1 if k % 2 == 0 else 1 - depth)
            v.append((base[0] + rr * math.cos(a), base[1] + rr * math.sin(a), base[2] + h))
    for j in range(len(prof) - 1):
        for k in range(n):
            a, b = j * n + k, j * n + (k + 1) % n
            f.append((a, b, b + n, a + n))
    if prof[-1][0] > 1e-3: f.append(tuple(range((len(prof) - 1) * n, len(prof) * n)))
    return K.from_pydata(v, f, tint, name)


def lamp():
    o = []
    o.append(fluted((0, 0, 0), [(.20, 0), (.19, .06), (.16, .12), (.15, .5), (.135, .9), (.115, 1.0), (.0, 1.0)], 16, .14, IRON, 'base'))   # the flared fluted base
    o.append(K.cylinder((0, 0, 0), .215, .05, IRON, 12, name='plinth'))
    o.append(K.box((0, -.145, .62), (.17, .02, .22), BRASS, 'plate'))    # the number plate (faces -Y, the lamp's front)
    o.append(fluted((0, 0, 1.0), [(.12, 0), (.1, .08), (.075, .18), (.065, .4), (.06, 1.6), (.055, 1.72), (.0, 1.72)], 12, .1, IRON, 'shaft'))   # the shaft: slim, fluted
    o.append(K.cylinder((0, 0, 1.0), .135, .035, IRON, 12, name='collar'))
    o.append(K.cylinder((0, 0, 2.35), .1, .04, IRON, 12, name='collar2'))
    o.append(K.cylinder((0, 0, 2.7), .13, .05, IRON, 12, r_top=.095, name='seat'))                                               # the lantern's seat
    o.append(K.lathe((0, 0, 2.74), [(.0, 0), (.1, .03), (.17, .16), (.19, .3), (.17, .45), (.1, .55), (.0, .58)], GLOBE, 12, 'globe'))   # the acorn globe
    o[-1]['flat'] = False
    o.append(K.cylinder((0, 0, 3.3), .2, .045, IRON, 12, r_top=.16, name='cap'))                                                  # the cap
    o.append(K.lathe((0, 0, 3.345), [(.1, 0), (.07, .04), (.035, .07), (.0, .1)], IRON, 10, 'finial'))
    return o


def rail_run(L=2.4, h=.92):
    o = []
    for x in (0, L):
        o.append(K.box((x, 0, h / 2 - .02), (.075, .075, h + .02), STEEL, 'post'))
        o.append(K.cylinder((x, 0, h), .05, .05, STEEL, 8, r_top=.03, name='cap'))
    o.append(K.box((L / 2, 0, h - .04), (L, .06, .035), STEEL, 'top'))
    o.append(K.cylinder((0, 0, .46), .018, L, STEEL, 6, name='mid'))
    o[-1].rotation_euler = (0, math.pi / 2, 0)
    # a cylinder lies on Z: lay it along X by rebuilding it as a beam instead
    o.pop(); o.append(K.beam((0, 0, .46), (L, 0, .46), .035, .035, STEEL, 'mid'))
    return o


def hoop_run(L=2.4, h=.55):
    o = []
    for x in (0, L): o.append(K.box((x, 0, h / 2 - .02), (.04, .04, h), STEEL, 'post'))
    o.append(K.beam((0, 0, .13), (L, 0, .13), .028, .028, STEEL, 'bar'))
    n = 6
    for i in range(n):
        x0 = L * (i + .5) / n; w = L / n * .42
        pts = [(x0 - w, .13), (x0 - w, .30), (x0 - w * .55, h * .86), (x0 + w * .55, h * .86), (x0 + w, .30), (x0 + w, .13)]
        for a, b in zip(pts, pts[1:]): o.append(K.beam((a[0], 0, a[1]), (b[0], 0, b[1]), .022, .022, STEEL, 'hoop'))
    return o


if __name__ == '__main__':
    K.reset()
    assets = {'nyc_lamp': lamp(), 'nyc_fence_rail': rail_run(), 'nyc_fence_hoop': hoop_run(), 'nyc_fence_post': [K.box((0, 0, .45), (.075, .075, .94), STEEL, 'post'), K.cylinder((0, 0, .92), .05, .05, STEEL, 8, r_top=.03, name='cap')]}
    K.export('models/nyc/edges.json', assets, lods=(1.0, .5, .2), scale=100, note='NYC drive-edge kit: Bacon lamp, black steel fences (tools/blender/nyc/edges.py)')
