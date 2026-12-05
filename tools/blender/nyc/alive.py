"""NYC alive pass (user, 5 Dec 2026) — the props and the life's models along Central Park's drive (models/nyc/alive.json).
Z up, metres, the foot at the origin. Movers face −Y (three's +Z after the kit's axis swap: a yaw of atan2(fx, fz)).
  nyc_bench        the 1939 World's Fair settee: cast-iron ends, wooden seat and back slats, a small brass name plaque on
                   the back's top rail (the Conservancy's Adopt-a-Bench plaques) — its seat faces −Y. 1.9 m.
  nyc_bin          the park's black steel litter basket (open mesh: bars and rings), nyc_bin_rec its green recycling twin.
  nyc_sign         a Conservancy wayfinding post: a dark green post and its map panel (the cream map, the green header).
  nyc_dock         a Citi Bike station: the blue kiosk, the docks' rail and eight docked bikes (Citi Bike blue), 11 m along +X.
  nyc_cart_*       a food cart and its umbrella: pretzel (blue / yellow Sabrett), hot dog (red / yellow), ice cream (white /
                   pink / blue). Front −Y.
  nyc_carriage     a Victorian vis-à-vis carriage: black lacquered body, burgundy seats, the folded hood, red spoked wheels,
                   the driver's box, the shafts reaching forward (−Y) to the horse.
  nyc_horse        a carriage horse's body (barrel, neck, head, ears, tail, harness), nyc_horse_b chestnut; nyc_horse_leg one
                   leg, its pivot (the shoulder / hip) at the origin, hanging to the hoof at z = −1.0 (the walk cycle turns it).
  nyc_pedicab      a pedicab's cab: a padded bench in a shell, the folding hood on its ribs, the two rear wheels, the frame
                   reaching forward to the rider's seat post (+ the rider's bike is the figure's own). Front −Y.
  nyc_parkscart    a Parks Department utility cart (green, the white cab roof, a little bed). nyc_scooter an NYPD three-wheel
                   stand-up scooter (white and blue, the light bar).
  nyc_erratic_a..c glacial erratics: rounded, lichen-grey gneiss and granite boulders, half sunk, moss on the north side.
  nyc_leafpile     a raked pile of leaves (oak brown, maple orange, elm yellow).
  nyc_blower       a backpack leaf blower and its tube (worn by the park worker: its origin at his back, 1.3 m up).
  nyc_hawk         a red-tailed hawk gliding (wings out, 1.2 m span, the rusty tail); nyc_pigeon a feral pigeon standing.
  nyc_tavern       Tavern on the Green (1870 sheepfold, Victorian Gothic: polychrome brick, slate roofs, gables, the
                   green awnings and its sign): 44 × 26 m footprint, front −Y.
  nyc_sherman      the Sherman Monument (Saint-Gaudens, 1903): the gilded general on horseback led by Victory, on its
                   granite pedestal.
  nyc_engineers    Engineers' Gate (90th St): two granite piers with their caps and the low wall stubs, 9 m apart on X.
  nyc_lebow        Fred Lebow (the Marathon's founder) in bronze, checking his watch.
  nyc_maine        the USS Maine National Monument (1913): the pylon, the gilded Columbia Triumphant in her shell chariot
                   drawn by three hippocampi, the prow and its fountain basin, the bronze figures each side. Front −Y.
    $BLENDER_PY tools/blender/nyc/alive.py
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K

IRON = '#1f2a24'; WOOD = '#7a5c3e'; WOOD2 = '#6d5238'; BRASS = '#b9a05a'; STEEL = '#1c1e1f'; GRANITE = '#9a958c'
GILT = '#c9a03a'; BRONZE = '#4f6a5c'; BRICK = '#8a5643'; SLATE = '#4a4d52'; CREAM = '#e6dcc4'; PG = '#2f4a38'


def bench():
    o = []
    for x in (-.88, .88):   # the cast-iron ends: a leg front and back, the arm, the back support
        o.append(K.beam((x, -.28, 0), (x, -.24, .44), .06, .05, IRON, 'legF'))
        o.append(K.beam((x, .22, 0), (x, .16, .44), .06, .05, IRON, 'legB'))
        o.append(K.beam((x, -.3, .44), (x, .22, .44), .06, .06, IRON, 'rail'))
        o.append(K.beam((x, .2, .44), (x, .3, .86), .06, .05, IRON, 'back'))
        o.append(K.beam((x, -.3, .44), (x, -.3, .66), .05, .05, IRON, 'armpost'))
        o.append(K.beam((x, -.32, .66), (x, .12, .66), .06, .05, IRON, 'arm'))
    for k in range(5):   # the seat's slats
        y = -.26 + k * .11; c = WOOD if k % 2 else WOOD2
        o.append(K.box((0, y, .47), (1.86, .085, .035), c, 'slat'))
    for k in range(3):   # the back's slats, leaning back
        z = .56 + k * .11; y = .21 + (z - .5) * .22
        o.append(K.box((0, y, z), (1.86, .03, .085), WOOD if k % 2 else WOOD2, 'bslat'))
    o.append(K.box((0, .245, .84), (1.9, .04, .05), IRON, 'toprail'))
    o.append(K.box((0, .222, .79), (.16, .006, .045), BRASS, 'plaque'))   # the name plaque, on the back's face
    for ob in o: K.dirt(ob, .3)
    return o


def litter(col, lid=None):
    o = [K.cylinder((0, 0, 0), .29, .04, col, 16, name='base'), K.cylinder((0, 0, .8), .31, .05, col, 16, name='rim')]
    for z in (.22, .5): o.append(K.cylinder((0, 0, z), .3, .025, col, 16, name='ring'))
    for k in range(16):
        a = 2 * math.pi * k / 16
        o.append(K.beam((.29 * math.cos(a), .29 * math.sin(a), .02), (.31 * math.cos(a), .31 * math.sin(a), .82), .02, .02, col, 'bar'))
    o.append(K.cylinder((0, 0, .04), .27, .05, '#3a3a36', 12, name='bag'))   # (the liner's bottom, seen through)
    if lid: o.append(K.cylinder((0, 0, .85), .32, .05, lid, 16, r_top=.2, name='lid'))
    return o


def sign():
    o = [K.box((0, 0, 1.1), (.08, .08, 2.2), PG, 'post'), K.box((0, 0, 2.22), (.12, .12, .04), PG, 'cap')]
    o.append(K.box((0, -.05, 1.55), (.62, .03, .82), PG, 'frame'))
    o.append(K.box((0, -.068, 1.47), (.54, .006, .58), CREAM, 'map'))
    o.append(K.box((0, -.068, 1.86), (.54, .006, .12), '#3e6a48', 'header'))
    for k in range(5): o.append(K.box((-.12 + (k % 2) * .2, -.072, 1.3 + k * .08), (.18, .004, .02), '#7a8a6a', 'route'))
    return o


def citibike(x, y=0, rot=0):
    """A docked Citi Bike, its front toward −Y (into the dock)."""
    B = '#1f6fb5'; o = []
    for yy in (-.5, .5):
        w = K.cylinder((0, 0, -.025), .33, .05, '#202020', 16, name='wheel'); w.rotation_euler = (0, math.pi / 2, 0); w.location = (x, y + yy, .33); o.append(w)
        o.append(K.cylinder((0, 0, -.035), .06, .07, '#9aa0a5', 8, name='hub')); o[-1].rotation_euler = (0, math.pi / 2, 0); o[-1].location = (x, y + yy, .33)
    o.append(K.beam((x, y - .5, .33), (x, y + .05, .55), .05, .05, B, 'down'))
    o.append(K.beam((x, y + .05, .55), (x, y + .5, .33), .05, .05, B, 'stay'))
    o.append(K.beam((x, y + .05, .55), (x, y + .12, .92), .04, .04, B, 'seatpost'))
    o.append(K.box((x, y + .12, .95), (.12, .26, .05), '#151515', 'saddle'))
    o.append(K.beam((x, y - .5, .33), (x, y - .42, 1.0), .04, .04, B, 'fork'))
    o.append(K.box((x, y - .48, 1.02), (.56, .04, .04), '#202020', 'bars'))
    o.append(K.box((x, y - .62, .82), (.32, .22, .2), B, 'basket'))
    return o


def dock():
    o = [K.box((5.5, 0, .04), (11.6, .5, .08), '#6d7277', 'plate'), K.box((-.4, 0, 1.0), (.55, .45, 2.0), '#1f6fb5', 'kiosk'),
         K.box((-.4, -.24, 1.35), (.4, .02, .45), '#d9e6ef', 'screen'), K.box((-.4, 0, 2.05), (.62, .52, .08), '#f2f2f2', 'kcap')]
    for k in range(9):
        x = .9 + k * 1.2
        o.append(K.box((x, -.55, .45), (.18, .14, .9), '#8a9096', 'dockpost'))
        o.append(K.box((x, -.62, .78), (.12, .04, .1), '#2f8a3e' if k % 3 else '#c83a2a', 'led'))
        if k < 8 and k != 3 and k != 6: o += citibike(x, .1)
    return o


def cart(umb, umb2, body='#c9ccce', trim='#2a4f8a'):
    o = [K.box((0, 0, .75), (1.7, .95, .7), body, 'box'), K.box((0, 0, 1.12), (1.8, 1.0, .05), '#9fa4a8', 'counter'),
         K.box((0, -.48, .75), (1.72, .02, .5), trim, 'panel'), K.box((.55, 0, 1.3), (.5, .5, .3), '#b4b8bb', 'steamer'),
         K.box((-.45, 0, 1.28), (.6, .55, .26), '#e9e3d0', 'glass')]
    for x in (-.65, .65):
        w = K.cylinder((0, -.03, 0), .2, .06, '#1b1b1b', 12, name='wheel'); w.rotation_euler = (math.pi / 2, 0, 0); w.location = (x, .45, .2); o.append(w)
    o.append(K.beam((-.95, 0, .9), (-1.35, 0, .95), .05, .05, '#7a7e82', 'handle'))
    o.append(K.cylinder((0, 0, 1.15), .025, 1.45, '#d8d8d8', 6, name='pole'))
    seg = 8
    for k in range(seg):   # the umbrella: eight gores, two colours
        a0 = 2 * math.pi * k / seg; a1 = 2 * math.pi * (k + 1) / seg; R = 1.25; top = (0, 0, 2.78)
        p0 = (R * math.cos(a0), R * math.sin(a0), 2.38); p1 = (R * math.cos(a1), R * math.sin(a1), 2.38)
        o.append(K.from_pydata([top, p0, p1], [(0, 1, 2)], umb if k % 2 else umb2, 'gore'))
        o.append(K.from_pydata([top, p1, p0], [(0, 1, 2)], umb if k % 2 else umb2, 'gore_u'))
    return o


def wheel(c, r, w, col, spokes=10, hub='#2a2a2a', axis='x'):
    o = []
    t = K.lathe((0, 0, 0), [(r, -w / 2), (r, w / 2), (r * .86, w / 2), (r * .86, -w / 2), (r, -w / 2)], col, 18, 'tyre')
    o.append(t)
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        o.append(K.beam((0, 0, 0), (r * .88 * math.cos(a), r * .88 * math.sin(a), 0), .025, .025, col, 'spoke'))
    o.append(K.cylinder((0, 0, -w * .8), r * .14, w * 1.6, hub, 10, name='hub'))
    for ob in o:
        ob.rotation_euler = (0, math.pi / 2, 0) if axis == 'x' else (math.pi / 2, 0, 0)
        ob.location = c
    return o


def carriage():
    BLK = '#141414'; RED = '#8c1c22'; o = []
    o.append(K.box((0, .35, .95), (1.25, 1.9, .55), BLK, 'body'))                 # the body, low between the axles
    o.append(K.box((0, .35, 1.25), (1.18, 1.8, .06), '#2a2a2a', 'floor'))
    o.append(K.box((0, .95, 1.5), (1.1, .5, .3), RED, 'seatR'))                     # the passengers' seats face each other
    o.append(K.box((0, 1.17, 1.85), (1.1, .1, .6), RED, 'backR'))
    o.append(K.box((0, -.15, 1.45), (1.1, .4, .22), RED, 'seatF'))
    o.append(K.box((0, -.33, 1.75), (1.1, .08, .45), BLK, 'backF'))
    for k in range(5):   # the folded hood behind the rear seat
        a = .2 + k * .3
        o.append(K.beam((-.6, 1.2 + math.cos(a) * .25, 1.9 + math.sin(a) * .35), (.6, 1.2 + math.cos(a) * .25, 1.9 + math.sin(a) * .35), .12, .1, BLK, 'hood'))
    o.append(K.box((0, -.75, 1.6), (1.0, .45, .7), BLK, 'box'))                     # the driver's box, high at the front
    o.append(K.box((0, -.72, 2.0), (.9, .45, .1), RED, 'cushion'))
    o.append(K.box((0, -1.0, 1.25), (.9, .2, .05), '#2a2a2a', 'footboard'))
    for x in (-.45, .45): o.append(K.beam((x, -.95, 1.05), (x, -3.1, 1.0), .06, .06, BLK, 'shaft'))   # the shafts to the horse
    for x in (-.72, .72):
        o += wheel((x, 1.15, .62), .62, .09, '#9e1f26')
        o += wheel((x, -.55, .46), .46, .08, '#9e1f26')
    for x in (-.66, .66): o.append(K.cylinder((x, -.75, 2.35), .07, .2, '#e0d6a8', 8, name='lamp'))
    return o


def horse(coat, mane, legs=False):
    o = []
    o.append(K.sphere((0, 0, 1.38), .5, coat, 2, (.55, 1.05, .52), 'barrel'))
    o.append(K.sphere((0, -.62, 1.42), .42, coat, 2, (.5, .55, .55), 'chest'))
    o.append(K.sphere((0, .6, 1.42), .42, coat, 2, (.52, .5, .5), 'rump'))
    o.append(K.beam((0, -.75, 1.5), (0, -1.12, 2.08), .3, .34, coat, 'neck'))
    o.append(K.beam((0, -1.12, 2.1), (0, -1.55, 1.78), .22, .24, coat, 'head'))
    o.append(K.box((0, -1.6, 1.74), (.17, .14, .16), '#3a2e28', 'muzzle'))
    for x in (-.07, .07): o.append(K.beam((x, -1.12, 2.2), (x, -1.08, 2.38), .05, .04, coat, 'ear'))
    o.append(K.beam((0, -.75, 1.75), (0, -1.12, 2.24), .06, .12, mane, 'mane'))
    o.append(K.beam((0, .98, 1.55), (0, 1.12, .95), .13, .1, mane, 'tail'))
    o.append(K.box((0, -.25, 1.42), (.6, .14, .58), '#1a1512', 'girth'))          # the harness: the collar, the girth, the breeching
    o.append(K.sphere((0, -.72, 1.72), .28, '#1a1512', 1, (.6, .35, .5), 'collar'))
    o.append(K.box((0, .7, 1.4), (.58, .08, .4), '#1a1512', 'breech'))
    o.append(K.box((0, -1.3, 1.98), (.25, .03, .03), '#c9b46a', 'bridle'))
    if legs:
        for x in (-.18, .18):
            for y in (-.6, .55): o += leg(coat, (x, y, 1.15))
    return o


def leg(coat, at=(0, 0, 0)):
    x, y, z = at
    return [K.beam((x, y, z + .05), (x, y + .02, z - .5), .16, .18, coat, 'upper'), K.beam((x, y + .02, z - .5), (x, y, z - .92), .09, .1, coat, 'cannon'),
            K.box((x, y - .02, z - .97), (.14, .17, .09), '#2a2420', 'hoof')]


def pedicab():
    SHELL = '#1d1d1f'; o = []
    o.append(K.box((0, .3, .72), (1.2, .7, .1), SHELL, 'floor'))
    o.append(K.box((0, .45, .98), (1.12, .52, .2), '#8d1c24', 'seat'))
    o.append(K.box((0, .74, 1.35), (1.12, .1, .62), '#8d1c24', 'back'))
    for x in (-.6, .6): o.append(K.box((x, .45, 1.05), (.06, .75, .7), SHELL, 'side'))
    o.append(K.box((0, -.08, .68), (1.12, .1, .3), SHELL, 'footwell'))
    for k in range(6):   # the folding hood: ribs from the back over the seat
        a = k / 5 * 1.25
        y = .78 - math.sin(a) * .62; z = 1.62 + math.cos(a) * .5 - .1 * (k == 5)
        o.append(K.beam((-.62, y, z), (.62, y, z), .14, .05, '#c0392b' if k < 5 else '#a52f23', 'hood'))
    for x in (-.6, .6):
        for k in range(6):
            a0 = k / 6 * 1.25; a1 = (k + 1) / 6 * 1.25
            o.append(K.from_pydata([(x, .8, 1.52), (x, .78 - math.sin(a0) * .62, 1.62 + math.cos(a0) * .5), (x, .78 - math.sin(a1) * .62, 1.62 + math.cos(a1) * .5)], [(0, 1, 2)], '#a52f23', 'hoodside'))
            o.append(K.from_pydata([(x, .8, 1.52), (x, .78 - math.sin(a1) * .62, 1.62 + math.cos(a1) * .5), (x, .78 - math.sin(a0) * .62, 1.62 + math.cos(a0) * .5)], [(0, 1, 2)], '#a52f23', 'hoodside2'))
    for x in (-.7, .7):
        o += wheel((x, .45, .34), .34, .06, '#1a1a1a', 12, '#9a9a9a')
        o.append(K.beam((x * .93, .2, .72), (x * .93, .7, .72), .08, .02, SHELL, 'fender'))
    o.append(K.beam((0, -.1, .72), (0, -1.05, .95), .07, .07, '#2b2b2b', 'frame'))      # forward to the rider's seat post
    o.append(K.box((0, .76, .78), (1.1, .06, .2), '#f0c419', 'plate'))                    # the licence plate band
    return o


def parkscart():
    G = '#2e5e3a'; o = [K.box((0, 0, .55), (1.35, 2.7, .35), G, 'chassis'), K.box((0, -.7, 1.05), (1.25, .9, .65), G, 'cowl'),
                        K.box((0, -.05, .95), (1.1, .5, .2), '#2a2a2a', 'seat'), K.box((0, .1, 1.2), (1.1, .08, .5), '#2a2a2a', 'seatback'),
                        K.box((0, -.3, 2.02), (1.3, 1.3, .06), '#f1f1ee', 'roof'), K.box((0, .85, .9), (1.3, 1.0, .35), '#3d6e48', 'bed'),
                        K.box((0, -1.2, 1.25), (1.1, .04, .3), '#9fc7d8', 'screen'), K.box((-.5, -1.36, .8), (.1, .02, .26), '#f2f2f2', 'logo')]
    for x in (-.63, .63):
        for y in (-.48, .48): o.append(K.beam((x, y - .25, 1.15), (x, y - .25, 2.0), .05, .05, '#d8d8d8', 'post'))
    for x in (-.66, .66):
        for y in (-.85, .85): o += wheel((x, y, .26), .26, .18, '#1a1a1a', 6, '#888888')
    return o


def scooter():
    W = '#f2f2f2'; B = '#1f3f8c'; o = [K.box((0, 0, .22), (.62, .95, .16), W, 'deck'), K.box((0, 0, .32), (.6, .9, .04), '#2a2a2a', 'mat'),
                                       K.box((0, -.52, .7), (.36, .16, .9), W, 'stem'), K.box((0, -.58, .75), (.37, .02, .3), B, 'stripe'),
                                       K.box((0, -.48, 1.18), (.62, .08, .06), '#222222', 'bars'), K.box((0, -.52, 1.3), (.3, .1, .1), '#d42a2a', 'lightR'),
                                       K.box((0, -.52, 1.3), (.31, .09, .09), '#2a52d4', 'lightB')]
    o[-1].location = (.1, 0, 0); o[-2].location = (-.1, 0, 0)
    o += wheel((0, -.55, .18), .18, .12, '#1a1a1a', 5, '#888888')
    for x in (-.28, .28): o += wheel((x, .38, .18), .18, .12, '#1a1a1a', 5, '#888888')
    return o


def erratic(seed, s, tone):
    random.seed(seed)
    o = K.sphere((0, 0, .1 * s), s, tone, 3, (1.0 + random.random() * .3, .85 + random.random() * .3, .62 + random.random() * .2), 'erratic')
    K.displace(o, s * .16, s * .9, seed)
    K.displace(o, s * .05, s * .25, seed + 3)
    def col(p, n):
        base = K.rgb(tone); f = .92 + .12 * math.sin(p.x * 3.1 + p.y * 2.3) * math.sin(p.z * 4.7)
        c = [v * f for v in base]
        if n.y > .35 and n.z > -.2: c = [c[0] * .82, c[1] * .92, c[2] * .72]          # moss on the north side
        if n.z > .7: c = [min(1, v * 1.08) for v in c]                                  # the top paler (lichen, weathered)
        if p.z < .05 * s: c = [v * .7 for v in c]                                       # the foot darker, in the soil
        return c
    K.tint_by(o, col); K.dirt(o, .35)
    o['flat'] = False
    return [o]


def leafpile():
    o = K.sphere((0, 0, 0), .9, '#8a5a2a', 2, (1.0, .8, .35), 'pile')
    K.displace(o, .12, .4, 7)
    tones = [K.rgb(h) for h in ('#8a5a2a', '#b8742a', '#c9a43a', '#9a4a24', '#d8892a', '#7a5a3a')]
    K.tint_by(o, lambda p, n: tones[int(abs(math.sin(p.x * 17.1 + p.y * 9.3 + p.z * 13.7)) * 6) % 6])
    return [o]


def blower():
    return [K.box((0, .12, 0), (.36, .26, .45), '#d8661a', 'motor'), K.cylinder((0, .14, -.05), .14, .2, '#2a2a2a', 10, name='fan'),
            K.beam((.15, .05, -.2), (.3, -.55, -.55), .07, .07, '#f0f0f0', 'tube'), K.beam((.3, -.55, -.55), (.35, -.95, -.85), .06, .06, '#e8e8e8', 'nozzle'),
            K.beam((-.15, .0, .15), (-.15, .0, -.15), .04, .04, '#202020', 'strap')]


def hawk():
    BR = '#5a3f2c'; o = [K.sphere((0, 0, 0), .12, BR, 1, (.8, 2.0, .7), 'body'), K.sphere((0, -.24, .03), .07, '#6a4a34', 1, (1, 1.1, 1), 'head'),
                         K.from_pydata([(0, -.1, 0), (.62, .02, .04), (.55, .14, .03), (0, .1, 0)], [(0, 1, 2, 3)], '#6b4b33', 'wingR'),
                         K.from_pydata([(0, -.1, 0), (0, .1, 0), (-.55, .14, .03), (-.62, .02, .04)], [(0, 1, 2, 3)], '#6b4b33', 'wingL'),
                         K.from_pydata([(-.08, .18, 0), (.08, .18, 0), (.12, .38, 0), (-.12, .38, 0)], [(0, 1, 2, 3)], '#a5512a', 'tail')]
    for ob in o[2:]: ob['flat'] = True
    return o


def pigeon():
    G = '#7c8088'; return [K.sphere((0, 0, .12), .09, G, 1, (.8, 1.4, .8), 'body'), K.sphere((0, -.1, .2), .045, '#5b6070', 1, (1, 1, 1), 'head'),
                           K.box((0, .14, .12), (.07, .1, .02), '#4e5258', 'tail'), K.beam((0, 0, .06), (0, 0, 0), .02, .02, '#b0583a', 'legs')]


def tavern():
    o = []
    W, D, H = 44, 26, 7.5
    # the main block and its wings: polychrome brick, a stone base course, banded
    o.append(K.box((0, 0, H / 2), (W, D, H), BRICK, 'block'))
    o.append(K.box((0, 0, .5), (W + .3, D + .3, 1.0), '#8f8778', 'base'))
    for z in (2.6, 5.2): o.append(K.box((0, 0, z), (W + .12, D + .12, .22), '#c9b48c', 'band'))
    # slate hip roof and the gables along the front (−Y), each with a pointed window and a finial
    o.append(K.from_pydata([(-W / 2, -D / 2, H), (W / 2, -D / 2, H), (W / 2, D / 2, H), (-W / 2, D / 2, H), (-W / 2 + 6, 0, H + 6), (W / 2 - 6, 0, H + 6)],
                           [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], SLATE, 'roof'))
    for k, x in enumerate((-15, -5, 5, 15)):
        o.append(K.from_pydata([(x - 3.2, -D / 2 - .05, H), (x + 3.2, -D / 2 - .05, H), (x, -D / 2 - .05, H + 4.2), (x - 3.2, -D / 2 + 3, H), (x + 3.2, -D / 2 + 3, H), (x, -D / 2 + 3, H + 4.2)],
                               [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], BRICK, 'gable'))
        o.append(K.from_pydata([(x - 3.6, -D / 2 - .4, H - .1), (x, -D / 2 - .4, H + 4.5), (x, -D / 2 + 3.2, H + 4.5), (x - 3.6, -D / 2 + 3.2, H - .1)], [(0, 1, 2, 3)], SLATE, 'groof'))
        o.append(K.from_pydata([(x + 3.6, -D / 2 - .4, H - .1), (x + 3.6, -D / 2 + 3.2, H - .1), (x, -D / 2 + 3.2, H + 4.5), (x, -D / 2 - .4, H + 4.5)], [(0, 1, 2, 3)], SLATE, 'groof2'))
        o.append(K.box((x, -D / 2 - .1, H + 1.4), (1.2, .1, 2.0), '#2a2c30', 'gwin'))
        o.append(K.cylinder((x, -D / 2 - .2, H + 4.3), .08, .9, '#2a2a2a', 6, name='finial'))
    # the ground floor's tall windows and doors, white-trimmed, the iconic green awnings over them
    for k in range(-9, 10):
        x = k * 2.2
        if abs(x) > W / 2 - 1: continue
        o.append(K.box((x, -D / 2 - .06, 2.8), (1.2, .1, 2.6), '#24282c', 'win'))
        o.append(K.box((x, -D / 2 - .1, 4.25), (1.5, .14, .2), '#e8e2d2', 'lintel'))
        o.append(K.box((x, -D / 2 - .1, 5.9), (.9, .1, 1.3), '#24282c', 'win2'))
    o.append(K.from_pydata([(-14, -D / 2, 4.7), (14, -D / 2, 4.7), (14, -D / 2 - 2.6, 3.8), (-14, -D / 2 - 2.6, 3.8)], [(0, 1, 2, 3)], '#2e6b3a', 'awning'))
    o.append(K.from_pydata([(-14, -D / 2, 4.7), (-14, -D / 2 - 2.6, 3.8), (14, -D / 2 - 2.6, 3.8), (14, -D / 2, 4.7)], [(0, 1, 2, 3)], '#2e6b3a', 'awning_u'))
    o.append(K.box((0, -D / 2 - 2.62, 3.6), (28, .06, .4), '#2e6b3a', 'valance'))
    # the sign over the entrance: green board, cream letters (bars)
    o.append(K.box((0, -D / 2 - .3, 6.9), (9, .2, 1.1), '#1f5a32', 'signboard'))
    for k in range(14): o.append(K.box((-3.9 + k * .6, -D / 2 - .42, 6.9), (.38, .04, .55), CREAM, 'letter'))
    # chimneys
    for x, y in ((-12, 4), (12, 4), (0, 8)): o.append(K.box((x, y, H + 5), (1.2, 1.2, 4), BRICK, 'chimney'))
    for ob in o: K.dirt(ob, .25)
    return o


def sherman():
    o = [K.box((0, 0, 1.6), (4.2, 8.0, 3.2), '#b7b0a4', 'pedestal'), K.box((0, 0, 3.3), (4.6, 8.4, .25), '#c4bdb1', 'cornice'),
         K.box((0, 0, .2), (5.4, 9.2, .4), '#a59f94', 'step')]
    hz = 3.45
    o += [ob for ob in horse(GILT, GILT, legs=True)]
    for ob in o[3:]: ob.location = (0, .6, hz); ob.scale = (1.15, 1.15, 1.15)
    o.append(K.sphere((0, .55, hz + 2.75), .32, GILT, 2, (1, .8, 1.3), 'rider'))
    o.append(K.sphere((0, .45, hz + 3.25), .14, GILT, 1, (1, 1, 1), 'head'))
    o.append(K.from_pydata([(0, .9, hz + 2.3), (.9, 1.6, hz + 2.6), (0, 1.5, hz + 3.3)], [(0, 1, 2)], GILT, 'cape'))
    # Victory striding ahead, one arm raised with the palm, wings behind
    o.append(K.cylinder((.95, -1.4, hz), .28, 1.7, GILT, 10, r_top=.18, name='victory'))
    o.append(K.sphere((.95, -1.4, hz + 1.9), .13, GILT, 1, (1, 1, 1), 'vhead'))
    o.append(K.beam((.95, -1.4, hz + 1.6), (1.1, -1.9, hz + 2.6), .07, .07, GILT, 'arm'))
    for sx in (-1, 1): o.append(K.from_pydata([(.95, -1.25, hz + 1.5), (.95 + sx * .7, -.8, hz + 2.4), (.95 + sx * .3, -.9, hz + 1.0)], [(0, 1, 2)], GILT, 'wing'))
    return o


def engineers():
    o = []
    for x in (-4.5, 4.5):
        o.append(K.box((x, 0, 1.6), (1.1, 1.1, 3.2), '#a6a196', 'pier'))
        o.append(K.box((x, 0, 3.3), (1.35, 1.35, .3), '#b3ada2', 'cap'))
        o.append(K.cylinder((x, 0, 3.45), .45, .35, '#b3ada2', 12, r_top=.15, name='finial'))
        o.append(K.box((x, -.56, 2.2), (.75, .02, .35), '#8e887d', 'inscription'))
        o.append(K.box((x + (1 if x > 0 else -1) * 3.2, 0, .5), (5.4, .6, 1.0), '#76716a', 'wall'))
        o.append(K.box((x + (1 if x > 0 else -1) * 3.2, 0, 1.04), (5.5, .72, .1), '#8a6a55', 'coping'))
    for ob in o: K.dirt(ob, .3)
    return o


def lebow():
    return [K.box((0, 0, .25), (.9, .9, .5), '#8e887d', 'base'), K.cylinder((0, 0, .5), .2, .85, BRONZE, 8, r_top=.22, name='legs'),
            K.cylinder((0, 0, 1.35), .24, .55, BRONZE, 8, r_top=.2, name='torso'), K.sphere((0, 0, 2.02), .12, BRONZE, 1, (1, 1, 1.1), 'head'),
            K.cylinder((0, 0, 2.1), .14, .05, BRONZE, 8, name='cap'), K.beam((-.2, -.05, 1.75), (-.05, -.28, 1.6), .07, .07, BRONZE, 'armL'),
            K.beam((.2, -.05, 1.75), (-.02, -.3, 1.62), .07, .07, BRONZE, 'armR')]


def maine():
    STONE = '#cbbba8'; o = [K.box((0, 0, .3), (11, 12, .6), '#a8a091', 'plinth')]
    o.append(K.lathe((0, -4.8, .6), [(4.2, 0), (4.2, .55), (3.9, .55), (3.9, .1), (0, .1)], STONE, 28, 'basin'))
    o.append(K.box((0, 0, 7.5), (4.6, 5.2, 13.8), STONE, 'pylon'))
    o.append(K.box((0, 0, .9), (6.4, 7.0, .6), STONE, 'pbase'))
    o.append(K.box((0, 0, 14.6), (5.2, 5.8, .6), STONE, 'pcornice'))
    o.append(K.box((0, -2.65, 3.2), (2.6, .5, 2.4), STONE, 'prow'))
    o.append(K.from_pydata([(-1.3, -2.9, 2.0), (1.3, -2.9, 2.0), (0, -4.6, 1.3), (0, -4.6, 4.2), (-1.3, -2.9, 4.4), (1.3, -2.9, 4.4)], [(0, 1, 2), (3, 5, 4), (0, 2, 3, 4), (2, 1, 5, 3)], STONE, 'bow'))
    # the gilded group on top: Columbia in the shell, three hippocampi leaping forward
    o.append(K.sphere((0, .3, 15.8), 1.3, GILT, 2, (1.0, 1.1, .55), 'shell'))
    o.append(K.cylinder((0, .4, 16.0), .45, 2.1, GILT, 10, r_top=.25, name='columbia'))
    o.append(K.sphere((0, .4, 18.3), .25, GILT, 1, (1, 1, 1), 'chead'))
    o.append(K.beam((.2, .4, 17.6), (.5, .1, 19.0), .1, .1, GILT, 'carm'))
    for k, x in enumerate((-1.3, 0, 1.3)):
        o.append(K.sphere((x, -1.6, 15.6), .5, GILT, 1, (.6, 1.4, .8), 'hippo'))
        o.append(K.beam((x, -2.1, 15.8), (x, -2.6, 16.7), .25, .3, GILT, 'hneck'))
        o.append(K.beam((x, -1.0, 15.4), (x, -.2, 15.1), .2, .2, GILT, 'htail'))
    for sx in (-1, 1):   # the bronze figures each side of the pylon
        o.append(K.box((sx * 3.0, -.5, 1.6), (1.4, 1.6, 1.4), STONE, 'fplinth'))
        o.append(K.cylinder((sx * 3.0, -.5, 2.3), .42, 1.6, BRONZE, 10, r_top=.3, name='fig'))
        o.append(K.sphere((sx * 3.0, -.5, 4.1), .2, BRONZE, 1, (1, 1, 1), 'fhead'))
    o.append(K.cylinder((0, -2.9, 5.4), .5, 1.6, BRONZE, 10, r_top=.35, name='prowfig'))
    for ob in o: K.dirt(ob, .25)
    return o


if __name__ == '__main__':
    K.reset()
    assets = {
        'nyc_bench': bench(), 'nyc_bin': litter('#202322'), 'nyc_bin_rec': litter('#2f5a3a', '#2e6fa8'), 'nyc_sign': sign(), 'nyc_dock': dock(),
        'nyc_cart_pretzel': cart('#f2c21b', '#1f5fb0'), 'nyc_cart_hotdog': cart('#f2c21b', '#c9302c', trim='#c9302c'), 'nyc_cart_icecream': cart('#f4f1ea', '#e06a9a', body='#eeeeea', trim='#3b78c2'),
        'nyc_carriage': carriage(), 'nyc_horse': horse('#d9d4ca', '#ece8e0'), 'nyc_horse_b': horse('#7a4a2c', '#2a1e16'), 'nyc_horse_c': horse('#2b2522', '#1a1512'),
        'nyc_horse_leg': leg('#d9d4ca'), 'nyc_horse_leg_b': leg('#7a4a2c'), 'nyc_horse_leg_c': leg('#2b2522'),
        'nyc_pedicab': pedicab(), 'nyc_parkscart': parkscart(), 'nyc_scooter': scooter(),
        'nyc_erratic_a': erratic(11, 1.1, '#8f8e88'), 'nyc_erratic_b': erratic(23, .8, '#9c968c'), 'nyc_erratic_c': erratic(37, 1.6, '#86847f'),
        'nyc_leafpile': leafpile(), 'nyc_blower': blower(), 'nyc_hawk': hawk(), 'nyc_pigeon': pigeon(),
        'nyc_tavern': tavern(), 'nyc_sherman': sherman(), 'nyc_engineers': engineers(), 'nyc_lebow': lebow(), 'nyc_maine': maine(),
    }
    K.export('models/nyc/alive.json', assets, lods=(1.0, .45, .15), scale=100, note="NYC alive kit: benches, bins, signs, Citi Bike dock, carts, carriage and horses, pedicab, park vehicles, erratics, leaf piles, hawk, pigeon, Tavern on the Green, Sherman, Engineers' Gate, Lebow, the Maine (tools/blender/nyc/alive.py)")
