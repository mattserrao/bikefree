"""The game's shared vehicles, rebuilt with the vehicle library: the parked-car kit's kinds (life/figures/cars.js) and the traffic's (vehicles.js).
[vehicles and people plan, V2, 21 Dec 2026] (owner: "cars, vehicles tend to be blocky and not well defined"; approved style sheet: tools/blender/vehicles/style.py)

    python3.11 tools/blender/vehicles/shared.py        → js/world/toolbox/life/figures/vehicle-data.js

Kinds: hatch, sedan, wagon, suv, pickup, van, farmtruck (an older square pickup, chrome bumpers, a stake bed), and for traffic taxi, bus, rv (a motorhome),
camper (a high-roof camper van); hatch, wagon and suv again with a roof rack (<kind>+rack). The paint is the instance's (vehlib.PAINT marks it);
motorbikes and the Red Jammer keep vehicles.js's own builders (they carry posed riders).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vehlib as V
from vehlib import Parts, PAINT, BLACK, CHROME, GLASS, LAMP, RED, car, fittings


def build(fn):
    out = []
    for l in range(3): m = Parts('v'); fn(m, l); out.append(m)
    return tuple(out)


def rack(m, lod, L, W, z, y0, y1):
    if lod == 2: return
    for s in (1, -1): m.box(*sorted((s * (W / 2 - .16), s * (W / 2 - .22))), y0, y1, z, z + .06, BLACK)
    for y in (y0 + .25, (y0 + y1) / 2, y1 - .25): m.box(-W / 2 + .16, W / 2 - .16, y, y + .05, z + .05, z + .09, BLACK)


def stakes(m, lod, y0, y1, w):
    if lod == 2: return
    for s in (1, -1):
        for k in range(5): y = y0 + (y1 - y0) * k / 4; m.box(*sorted((s * (w / 2 + .02), s * (w / 2 + .1))), y - .04, y + .04, 1.05, 1.75, '#6a5236')
        m.box(*sorted((s * (w / 2 + .02), s * (w / 2 + .1))), y0, y1, 1.6, 1.68, '#6a5236')


def rv(m, lod, paint=PAINT):
    """a motorhome: a van's cab and a tall box body, the bed over the cab"""
    L, W, H = 8.4, 2.3, 3.15; h = L / 2
    top = car(m, lod, L, W, [(-h, .55), (-h, H - .12), (-h + .15, H), (h - 1.7, H), (h - 1.2, H - .2), (h - .95, 2.0), (h - .4, 1.25), (h - .05, .95), (h, .6)],
              [(-h, 1.25), (h - 1.4, 1.25), (h - .9, 1.12), (h, .6)], .42, (h - 1.25, -h + 1.6), .38, paint, tumble=.03, plan=.04, round_=.18,
              pillars=(-h + 1.5, -h + 2.6, -.2, 1.0, h - 1.75, h - .9), side_glass=None)
    fittings(m, lod, L, W, .72, .95, top, wide=.32, h=.15, hr=.34, mirror_y=h - 1.05, mirror_z=1.55)
    if lod < 2:
        m.box(-W / 2 - .01, -W / 2 + .004, -.6, .4, .52, 2.3, '#e8e4da'); m.box(-W / 2 - .02, -W / 2, -.5, .3, .6, 2.15, GLASS)   # the habitation door (left)
        for s in (1, -1): m.box(*sorted((s * (W / 2 - .002), s * (W / 2 + .012))), -h + .3, h - 1.6, .95, 1.05, '#7a8a96')   # the decal stripe
        m.box(-.6, .6, -h * .5, 0, H, H + .25, '#e0ddd2')                                                                 # a roof vent box


def camper(m, lod, paint=PAINT):
    """a high-roof camper van, two-tone: the paint below, white above"""
    V.van(m, lod, paint=paint, L=4.9, W=1.9, high=True)
    if lod < 2:
        for s in (1, -1): m.box(*sorted((s * (1.9 / 2 - .003), s * (1.9 / 2 + .012))), -2.2, 1.0, 1.85, 2.05, '#f2efe6')
        m.box(-.55, .55, -1.6, .3, 2.24, 2.36, '#2a2c2e')                                                                 # a roof rack


M = {
    'hatch': build(lambda m, l: V.hatch(m, l, paint=PAINT, L=4.0, W=1.74)),
    'sedan': build(lambda m, l: V.sedan(m, l, paint=PAINT, L=4.6, W=1.78)),
    'wagon': build(lambda m, l: V.wagon(m, l, paint=PAINT, L=4.7, W=1.78, rails=False)),
    'suv': build(lambda m, l: V.suv(m, l, paint=PAINT, L=4.7, W=1.88)),
    'pickup': build(lambda m, l: V.pickup(m, l, paint=PAINT, L=5.5, W=1.96, double=True)),
    'van': build(lambda m, l: V.van(m, l, paint=PAINT, L=5.1, W=1.96, windows=False)),
    'farmtruck': build(lambda m, l: V.pickup(m, l, paint=PAINT, L=5.3, W=1.92, bumper=CHROME, grille=CHROME, load=stakes)),
    'taxi': build(lambda m, l: (V.sedan(m, l, paint=PAINT, L=4.5, W=1.78), V.taxi_sign(m, l, z=1.44, col='#f4f4ee'))),
    'bus': build(lambda m, l: V.bus(m, l, body=PAINT, band='#2f5f8a', L=12, W=2.5, H=3.1)),
    'rv': build(lambda m, l: rv(m, l)),
    'camper': build(lambda m, l: camper(m, l)),
    'hatch+rack': build(lambda m, l: (V.hatch(m, l, paint=PAINT, L=4.0, W=1.74), rack(m, l, 4.0, 1.74, 1.51, -1.1, .6))),
    'wagon+rack': build(lambda m, l: V.wagon(m, l, paint=PAINT, L=4.7, W=1.78, rails=True)),
    'suv+rack': build(lambda m, l: V.suv(m, l, paint=PAINT, L=4.7, W=1.88, rack=True)),
}
V.write_js('js/world/toolbox/life/figures/vehicle-data.js', M)
