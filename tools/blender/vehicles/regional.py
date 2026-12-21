"""Every region's own vehicles, built with the vehicle library. [vehicles and people plan, V3, 21 Dec 2026]
(owner: "cars, vehicles tend to be blocky and not well defined"; his choice: each region keeps its own vehicles; the approved style: tools/blender/vehicles/style.py)

A region's kit script ends with
    import regional; regional.swap(globals())
which puts the table's builders in the place of that script's own vehicle functions (by module and function name; the asset names don't change,
so the scenes place them as before). Each builder returns a vehlib.Parts: its .obj() is a list of objects (kitlib.export_lods takes the list).
Local specials (mototaxis, the Ape and the Vespa, trams, trains, carriages and carts, tractors, scooter rows) are V4: regional_specials.py.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vehlib as V
from vehlib import Parts, BLACK, CHROME, GLASS, LAMP, RED, TYRE


class Model(Parts):
    extra = None
    def merge(s, mesh):
        """a kit script's own mesh (its glass glow, a sign) carried alongside"""
        s.extra = (s.extra or []) + [mesh]
    def obj(s): return s.objects() + [x.obj() for x in (s.extra or [])]


# ---------------------------------------------------------------- loads and extras
def luggage(m, lod, y0, y1, w, z, cols=('#3a5f8a', '#c9a24a', '#7a3a2a', '#2f4a3a')):
    """bags and a tarp-wrapped bundle on a roof rack at height z"""
    if lod == 2: return
    for s in (1, -1): m.box(*sorted((s * (w / 2 - .02), s * (w / 2 - .08))), y0, y1, z, z + .05, BLACK)
    for y in (y0 + .1, y1 - .1): m.box(-w / 2 + .02, w / 2 - .02, y - .03, y + .03, z + .04, z + .08, BLACK)
    k, y = 0, y0 + .15
    while y < y1 - .35:
        L = .45 + .25 * ((k * 37) % 3) / 2; c = cols[k % len(cols)]; x0 = -w / 2 + .1 + (k % 2) * .1
        m.box(x0, x0 + w * .55, y, y + L, z + .07, z + .38 + .08 * (k % 2), c, bevel=.06 if V.LOD[lod]['fine'] else 0, seg=2, smooth=V.LOD[lod]['fine']); y += L + .06; k += 1


def tarp_load(m, lod, y0, y1, w, z0=1.0, h=1.6, col='#3f6f9a', ropes='#d8c89a'):
    """a load under a tarp, roped (the Andes' and Morocco's lorries)"""
    if lod == 2: m.box(-w / 2, w / 2, y0, y1, z0, z0 + h, col); return
    m.box(-w / 2 + .02, w / 2 - .02, y0 + .05, y1 - .05, z0, z0 + h, col, bevel=.22, seg=3 if V.LOD[lod]['fine'] else 1, smooth=True)
    if lod == 0:
        for k in range(4):
            y = y0 + (y1 - y0) * (k + .5) / 4
            for s in (1, -1): m.box(*sorted((s * (w / 2 - .01), s * (w / 2 + .01))), y - .02, y + .02, z0, z0 + h - .15, ropes)
            m.box(-w / 2 + .1, w / 2 - .1, y - .02, y + .02, z0 + h - .02, z0 + h + .01, ropes)


def salt(m, lod, y0, y1, w):
    """the Salar's salt in blocks, stacked on the deck"""
    for i, y in enumerate(i for i in [y0 + .3 + .62 * k for k in range(int((y1 - y0 - .3) / .62))]):
        for j in (-1, 0, 1):
            if (i + j) % 3 == 2 and lod == 2: continue
            m.box(j * w * .3 - .26, j * w * .3 + .26, y - .27, y + .27, 1.0, 1.0 + .3 + .22 * ((i * 3 + j) % 2), '#eeebe4')


def crates(m, lod, y0, y1, w, cols=('#c98a3a', '#7a9a4a', '#b85a3a', '#d8c08a'), z=1.04):
    k, y = 0, y0 + .32
    while y < y1 - .3:
        for j in (-1, 1): m.box(j * w * .25 - .3, j * w * .25 + .3, y - .27, y + .27, z, z + .44 + .1 * ((k + j) % 2), cols[(k + j) % len(cols)], bevel=.02 if lod == 0 else 0)
        y += .62; k += 1


def dog(m, lod, y, z, col='#2a2420'):
    """a farm dog on the deck (New Zealand's ute)"""
    if lod == 2: return
    m.ball((0, y, z + .32), .17, col, sq=(.75, 1.6, .75)); m.ball((0, y + .34, z + .5), .1, col, sq=(.85, 1.3, .9))
    for dy in (-.18, .18):
        for s in (1, -1): m.cyl((s * .07, y + dy, z), (s * .07, y + dy, z + .28), .025, col, 5)


def chairs(m, lod, x, y):
    """two folding chairs by the camper"""
    if lod == 2: return
    for k, c in enumerate(('#2f6aa8', '#c8452e')):
        cx = x + k * .7; m.box(cx - .25, cx + .25, y - .22, y + .22, .42, .47, c); m.box(cx - .25, cx + .25, y + .2, y + .25, .45, .9, c)
        for dx in (-.22, .22):
            for dy in (-.18, .18): m.cyl((cx + dx, y + dy, 0), (cx + dx, y + dy, .45), .015, '#8a8f92', 4)


def stripe(m, lod, W, y0, y1, z0, z1, col):
    if lod == 2: return
    for s in (1, -1): m.box(*sorted((s * (W / 2 - .004), s * (W / 2 + .012))), y0, y1, z0, z1, col)


def band(m, lod, W, y0, y1, z, col, tilt=.6):
    """a diagonal band on the doors (the Madrid taxi's)"""
    if lod == 2: return
    for s in (1, -1):
        q = [(s * (W / 2 + .013), y0, z), (s * (W / 2 + .013), y0 + .3, z), (s * (W / 2 + .013), y0 + .3 + tilt, z + .5), (s * (W / 2 + .013), y0 + tilt, z + .5)]
        m.mesh(q, [(0, 1, 2, 3)], col); m.mesh(q, [(3, 2, 1, 0)], col)


def ribs(m, lod, W, y0, y1, z0, z1, col, step=.11):
    """the corrugated sides of an old French van"""
    if lod != 0: return
    y = y0
    while y < y1:
        for s in (1, -1): m.box(*sorted((s * (W / 2 - .005), s * (W / 2 + .02))), y, y + .035, z0, z1, col)
        y += step


def three_in_file(fn, gap):
    """a tour's vehicles in file: fn(m, lod) builds one, nose +Y; this sets three, gap metres apart"""
    def f(m, lod):
        for k in range(3):
            n0 = len(m.parts); fn(m, lod, k); m.shift(n0, dy=-k * gap)
    return f


def scooters_in_row(paints, gap=.8):
    """scooters parked side by side, each on its stand leaning a little, a helmet on every other seat"""
    def f(m, lod):
        for k, c in enumerate(paints):
            n0 = len(m.parts); V.scooter(m, lod, paint=c)
            if k % 2 == 0 and lod < 2: m.ball((0, -.35, .86), .14, ('#f3efe4', '#2a2c2e', '#d8432f')[k % 3], sq=(1, 1.1, .85), sub=2 if lod == 0 else 1)
            m.shift(n0, dx=(k - (len(paints) - 1) / 2) * gap)
    return f

def bikes_in_row(n, paints, gap=.9):
    def f(m, lod):
        for k in range(n):
            n0 = len(m.parts); V.moto(m, lod, paint=paints[k % len(paints)], tank_col=paints[(k + 1) % len(paints)]); m.shift(n0, dx=(k - (n - 1) / 2) * gap)
    return f


# ---------------------------------------------------------------- the regions: module → function name → builder(m, lod)
def taxi_sign(col='#f4f4ee', w=.5, z=1.42):
    return lambda m, l: V.taxi_sign(m, l, z=z, col=col, w=w)


T = {
    'espana': {   # Spain: a small Iberian saloon, a hatch, a Madrid taxi (white, the red band, the green light), a white coach, a work van
        'coche': lambda m, l: V.sedan(m, l, paint='#c9b184', L=4.25, W=1.68),
        'cocheb': lambda m, l: V.hatch(m, l, paint='#5f7f8c', L=3.9, W=1.66),
        'taxi': lambda m, l: (V.sedan(m, l, paint='#f2f1ec', L=4.55, W=1.78), band(m, l, 1.78, -.6, .1, .55, '#c8283a'), V.taxi_sign(m, l, z=1.44, col='#3f9a5a', w=.32)),
        'autocar': lambda m, l: V.bus(m, l, body='#f2f2ee', band='#2f5f9a', L=12, coach=True, roof='#e4e4de'),
        'furgo': lambda m, l: V.van(m, l, paint='#e6e1d4', L=4.6, W=1.84, windows=False, stripe='#8c3a30'),
    },
    'alpen': {   # Switzerland and Austria: an estate, a silver SUV, a motorhome, the yellow PostBus, touring motorbikes
        'bil': lambda m, l: V.wagon(m, l, paint='#7a2a28', L=4.65, W=1.8, rails=True),
        'bilb': lambda m, l: V.suv(m, l, paint='#c4cace', L=4.5, W=1.84),
        'bobil': lambda m, l: (V.van(m, l, paint='#f4f2ec', L=5.6, W=2.1, high=True, stripe='#4a6a8a'), stripe(m, l, 2.1, -2.6, 1.4, 1.6, 1.68, '#c8a04a')),
        'bus': lambda m, l: V.bus(m, l, body='#f6c400', band='#c8102e', L=11.8, coach=True, roof='#efe8d0'),
        'motorrad': bikes_in_row(3, ['#2a2c2e', '#b32a24', '#e8e6e0', '#3a5f8a']),
    },
    'aotearoa': {   # New Zealand: a white hatch, a teal SUV, the farm ute (a flat steel deck, a headboard, the dog), the hire camper (a jade stripe, chairs out)
        'waka': lambda m, l: V.hatch(m, l, paint='#dfe3e4', L=4.3, W=1.76),
        'wakab': lambda m, l: V.suv(m, l, paint='#4f7f74', L=4.6, W=1.85),
        'ute': lambda m, l: (V.pickup(m, l, paint='#f0efea', L=5.3, W=1.86, bed='#9aa0a4'), dog(m, l, -1.6, 1.06)),
        'camper': lambda m, l: (V.van(m, l, paint='#f6f6f2', L=5.3, W=1.94, high=True, stripe='#3fa07a'), chairs(m, l, 1.6, -.6)),
    },
    'austral': {   # Patagonia: a red 4×4 double cab, spare and rack; a saloon; an overland camper; the tour coach
        'camioneta': lambda m, l: (V.pickup(m, l, paint='#b8322a', L=5.35, W=1.88, double=True), luggage(m, l, -.2, 1.0, 1.7, 1.8)),
        'auto': lambda m, l: V.sedan(m, l, paint='#b9c4c8', L=4.5, W=1.76),
        'camper': lambda m, l: (V.van(m, l, paint='#e8e2d2', L=5.4, W=2.0, high=True, stripe='#6a7a4a'), luggage(m, l, -2.2, .9, 1.8, 2.27)),
        'autobus': lambda m, l: V.bus(m, l, body='#f2f2ee', band='#1f5fa8', L=12.4, coach=True, roof='#e6e6e0'),
    },
    'colombia': {   # Colombia: the boxy little R4 in red and cream, a yellow taxi, a Chevrolet camioneta, a painted stake truck
        'renault': lambda m, l: V.hatch(m, l, paint='#b8453a', L=3.7, W=1.56),
        'renaultb': lambda m, l: V.hatch(m, l, paint='#d8d2c2', L=3.7, W=1.56),
        'taxi': lambda m, l: (V.hatch(m, l, paint='#f0bc1e', L=3.6, W=1.6), V.taxi_sign(m, l, z=1.5, col='#f4f4ee', w=.4)),
        'camioneta': lambda m, l: (V.pickup(m, l, paint='#e9e6de', L=4.9, W=1.72), crates(m, l, -2.2, .1, 1.5)),
        'camion': lambda m, l: (V.truck(m, l, cab='#d8282e', body='flat', body_col='#f2c818', L=7.0), tarp_load(m, l, -3.4, 1.4, 2.1, 1.0, 1.4, '#2f6f9a')),
    },
    'ellada': {   # Greece: two small hatches, the Athens yellow taxi with its roof sign
        'amaxi': lambda m, l: V.hatch(m, l, paint='#e9e7e0', L=3.7, W=1.62),
        'amaxib': lambda m, l: V.hatch(m, l, paint='#6f9ab8', L=3.9, W=1.68),
        'taxi': lambda m, l: (V.sedan(m, l, paint='#f0c21e', L=4.5, W=1.76), V.taxi_sign(m, l, z=1.44, col='#f6f2e0')),
    },
    'icone': {   # the classic climbs: Haleakalā's rental SUVs and saloon and its tour bus; Wuling's yellow taxi, blue light truck, cars, coach; the Isle of Man's small cars and VW camper
        'suv': lambda m, l: V.suv(m, l, paint='#5f7482', L=4.7, W=1.88, spare=True),
        'suvb': lambda m, l: V.suv(m, l, paint='#a83a2c', L=4.7, W=1.88, spare=True),
        'car': lambda m, l: V.sedan(m, l, paint='#dfe2e0', L=4.8, W=1.84),
        'carb': lambda m, l: V.sedan(m, l, paint='#3f5f6f', L=4.8, W=1.84),
        'bus': lambda m, l: V.bus(m, l, body='#f4f4f0', band='#3f7f6a', L=11, coach=True),
        'truck': lambda m, l: (V.truck(m, l, cab='#3f7fae', body='flat', body_col='#3f7fae', L=5.8, W=1.9, cab_h=2.3), crates(m, l, -2.8, .5, 1.6, ('#e8d8a0', '#7a9a4a', '#c8452e'))),
        'coach': lambda m, l: V.bus(m, l, body='#e8eef2', band='#c8282e', L=12, coach=True, roof='#dfe4e8'),
        'kar': lambda m, l: V.hatch(m, l, paint='#eeeeea', L=4.1, W=1.72),
        'karb': lambda m, l: V.sedan(m, l, paint='#8a9298', L=4.6, W=1.78),
        'taxi': lambda m, l: (V.wagon(m, l, paint='#f0b81e', L=4.6, W=1.76, rails=False), V.taxi_sign(m, l, y=-.6, z=1.5, col='#f3efe4')),
        'carm': lambda m, l: V.hatch(m, l, paint='#2f5f44', L=3.7, W=1.64),
        'carn': lambda m, l: V.hatch(m, l, paint='#b8bfc4', L=4.0, W=1.7),
        'carr': lambda m, l: V.sedan(m, l, paint='#a8322c', L=4.4, W=1.74),
        'camperm': lambda m, l: (V.van(m, l, paint='#5f9aa8', L=4.6, W=1.8, high=True), stripe(m, l, 1.8, -2.1, 1.1, 1.2, 2.2, '#f2efe6')),
        'scooters': scooters_in_row(('#d8432f', '#f3efe4', '#2f7a74', '#3a3f44', '#f0c23a')),   # ([step 3] Wuling's five scooters in a row)
    },
    'kaap': {   # South Africa: a white saloon, a blue one, the bakkie
        'kar': lambda m, l: V.sedan(m, l, paint='#e8e6df', L=4.5, W=1.76),
        'karb': lambda m, l: V.sedan(m, l, paint='#2f5f86', L=4.5, W=1.76),
        'bakkie': lambda m, l: V.pickup(m, l, paint='#f2f1ec', L=5.3, W=1.86, bed='#4a4c4e'),
    },
    'maghreb': {   # Morocco: the cream grand taxi (a long old Mercedes-shaped saloon, chrome), two saloons, a desert 4×4, the tour coach, the painted lorry loaded twice its height
        'kar': lambda m, l: V.sedan(m, l, paint='#d9d2bf', L=4.4, W=1.74),
        'karb': lambda m, l: V.hatch(m, l, paint='#8f9ea4', L=4.0, W=1.7),
        'taxi': lambda m, l: (V.sedan(m, l, paint='#d8c69a', L=4.75, W=1.78, rim=CHROME), V.taxi_sign(m, l, z=1.43, col='#f4efe2', w=.42)),
        'quatre': lambda m, l: (V.suv(m, l, paint='#e8e2d2', L=4.9, W=1.94, spare=True), luggage(m, l, -1.6, .7, 1.7, 1.78)),
        'coach': lambda m, l: V.bus(m, l, body='#f2efe6', band='#c1272d', L=12, coach=True, roof='#e6e2d8'),
        'lorry': lambda m, l: (V.truck(m, l, cab='#2f6aa8', body='flat', body_col='#e0a030', L=7.4), tarp_load(m, l, -3.6, 1.6, 2.3, 1.0, 2.4, '#5a6a4a')),
    },
    'norge': {   # Norway: a dark estate, a silver electric hatch, a motorhome
        'bil': lambda m, l: V.wagon(m, l, paint='#3f4a52', L=4.8, W=1.84, rails=True),
        'bilb': lambda m, l: V.hatch(m, l, paint='#b8c2c6', L=4.3, W=1.8),
        'bobil': lambda m, l: (V.van(m, l, paint='#f2f2ee', L=6.0, W=2.2, high=True, stripe='#3a5f7a'), stripe(m, l, 2.2, -2.8, 1.6, 1.7, 1.78, '#c84a3a')),
    },
    'southern': {   # Australia: two saloons, the ute (car-based, low), a high-roof camper (luggage up top), the city bus
        'kar': lambda m, l: V.sedan(m, l, paint='#d8d6cc', L=4.8, W=1.84),
        'karb': lambda m, l: V.sedan(m, l, paint='#7a2f2a', L=4.8, W=1.84),
        'ute': lambda m, l: V.pickup(m, l, paint='#f0efe8', L=5.0, W=1.86, bed='#3a3c3e'),
        'van': lambda m, l: (V.van(m, l, paint='#e0d6bc', L=5.2, W=1.9, high=True, stripe='#8a5a2a'), luggage(m, l, -2.0, .9, 1.7, 2.27)),
        'bus': lambda m, l: V.bus(m, l, body='#f2f2ee', band='#1f5fa8', L=12),
    },
    'andes': {   # Peru and Bolivia: the Hilux with its load, the salt truck, the Yungas lorry (tarp, roped), the white minibus (stripes, bundles up top), the Machu Picchu bus
        'camioneta': lambda m, l: (V.pickup(m, l, paint='#f2f1ec', L=5.3, W=1.86, double=True), crates(m, l, -2.5, -.5, 1.6, ('#d8282e', '#2f6aa8', '#f2c818'))),
        'camionsal': lambda m, l: (V.truck(m, l, cab='#7a3a2a', body='flat', body_col='#6a5a4a', L=7.0), salt(m, l, -3.3, 1.4, 2.1)),
        'camion': lambda m, l: (V.truck(m, l, cab='#2f6a3a', body='flat', body_col='#c8452e', L=7.6), tarp_load(m, l, -3.7, 1.7, 2.2, 1.0, 1.9, '#3f4a8a')),
        'minibus': lambda m, l: (V.van(m, l, paint='#e9e6df', L=5.2, W=1.9, high=True, stripe='#c8282e'), stripe(m, l, 1.9, -2.4, 1.6, 1.2, 1.28, '#2f6aa8'), luggage(m, l, -2.0, 1.0, 1.7, 2.27, ('#c8452e', '#3f6f3a', '#d8a83a', '#5a3a7a'))),
        'bus': lambda m, l: V.bus(m, l, body='#f2f2ee', band='#2f7a4a', L=10.5, coach=True, roof='#e6e6e0'),
        'mototaxi': lambda m, l: V.mototaxi(m, l, paint='#b3262e', canopy='#b3262e'),   # ([step 3] the Sacred Valley's red mototaxi)
    },
    'salar': {
        'jeeps': three_in_file(lambda m, l, k: (V.suv(m, l, paint=('#e8e6e0', '#d8d2c2', '#b8c0c4')[k], L=4.9, W=1.94, spare=True), luggage(m, l, -1.7, .7, 1.7, 1.78)), 6.2),
    },
    'ascenso': {   # Cali: a small hatch, a 125 cc motorbike, a saloon
        'auto': lambda m, l: V.hatch(m, l, paint='#c8282e', L=3.7, W=1.6),
        'moto': lambda m, l: V.moto(m, l, paint='#1f5fae', tank_col='#1f5fae'),
        'carro': lambda m, l: V.sedan(m, l, paint='#1f5fae', L=4.4, W=1.72),
    },
    'italia': {   # Italy: the small boxy utility car (cream)
        'utilitaria': lambda m, l: V.hatch(m, l, paint='#d9cfb4', L=3.4, W=1.5),
        'vespa': lambda m, l: V.scooter(m, l, paint='#9fc5b4', seat='#5b3a28'),   # ([step 3] the local specials)
        'ape': lambda m, l: (V.ape(m, l, paint='#7f9f6c'), crates(m, l, -1.3, .15, 1.1, ('#e08a2a', '#d8432a', '#7fa042', '#e8c23a'), z=.55)),
    },
    'france': {   # France: a small rounded old car, a ribbed old van
        'voiture': lambda m, l: V.hatch(m, l, paint='#8aa3a8', L=3.8, W=1.56),
        'fourgon': lambda m, l: (V.van(m, l, paint='#a8b0b0', L=4.3, W=1.9, high=True, windows=False), ribs(m, l, 1.9, -2.0, 1.0, .6, 1.9, '#a8b0b0')),
        'tracteur': lambda m, l: V.tractor(m, l, paint='#2f6fae'),   # ([step 3] the Nord's blue tractor by the beet clamp)
    },
}


def swap(g):
    """Put the table's builders in place of a kit script's vehicle functions (g: the script's globals), in its lists and dicts too."""
    mod = os.path.splitext(os.path.basename(g.get('__file__', '')))[0]
    table = T.get(mod, {}); done = {}
    for name, b in table.items():
        old = g.get(name)
        if not callable(old): continue
        def make(b=b, name=name):
            def f(lod, *a, **k): m = Model(f'{name}-{lod}'); b(m, lod); return m
            f.__name__ = name; f.orig = old; return f   # (orig: the old builder, for a script that draws on top of one — icone's ice-cream van)
        done[old] = g[name] = make()
    if not done: return
    def walk(x):
        if isinstance(x, list):
            for i, v in enumerate(x):
                if callable(v) and v in done: x[i] = done[v]
                else: walk(v)
        elif isinstance(x, dict):
            for k, v in list(x.items()):
                if callable(v) and v in done: x[k] = done[v]
                else: walk(v)
        elif isinstance(x, tuple):
            for v in x: walk(v)
    for k, v in list(g.items()):
        if not k.startswith('__') and isinstance(v, (list, dict, tuple)): walk(v)
