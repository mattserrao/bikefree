"""The vehicle style sheet: one of each type from the new library, for the owner's approval before the regions are rebuilt. [V1, 21 Dec 2026]
    python3.11 tools/blender/vehicles/style.py      → models/vehicles/style.json   (look: node tools/vehicles/look.mjs out.png "kits=models/vehicles/style.json")
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vehlib as V
K = V.K


def crates(m, lod, y0, y1, w):
    for i, (y, c) in enumerate(((y0 + .35, '#c98a3a'), (y0 + .95, '#7a9a4a'), (y0 + 1.55, '#b85a3a'))):
        if y + .3 < y1: m.box(-w / 2 + .1 + (i % 2) * .5, -w / 2 + .7 + (i % 2) * .5, y - .28, y + .28, 1.06, 1.46, c, bevel=.02)


def sacks(m, lod, y0, y1, w):
    for k in range(int((y1 - y0) / .7)):
        for j in (-1, 0, 1): m.ball((j * w * .3, y0 + .35 + k * .7, 1.2), .32, '#d9cdaa', sq=(1, 1.1, .55), sub=1)


K.reset()
A = {
    'vx_sedan': V.build(lambda m, l: V.sedan(m, l, paint='#a8402f'), 'sedan'),
    'vx_hatch': V.build(lambda m, l: V.hatch(m, l, paint='#e0d6b8'), 'hatch'),
    'vx_suv': V.build(lambda m, l: V.suv(m, l, paint='#506048', spare=True, rack=True), 'suv'),
    'vx_taxi': V.build(lambda m, l: (V.sedan(m, l, paint='#f0c419'), V.taxi_sign(m, l, z=1.45, col='#f4f4ee')), 'taxi'),
    'vx_pickup': V.build(lambda m, l: V.pickup(m, l, paint='#e6e6e2', load=crates), 'pickup'),
    'vx_van': V.build(lambda m, l: V.van(m, l, paint='#f2f0ea', stripe='#2f6aa8'), 'van'),
    'vx_bus': V.build(lambda m, l: V.bus(m, l, body='#f2c32c', band='#c0392b', coach=True, roof='#e8e4d8'), 'bus'),
    'vx_truck': V.build(lambda m, l: V.truck(m, l, cab='#2f62a8', load=sacks), 'truck'),
    'vx_scooter': V.build(lambda m, l: V.scooter(m, l, paint='#9fd0c0'), 'scooter'),
    'vx_moto': V.build(lambda m, l: V.moto(m, l, paint='#2a2c2e', tank_col='#b32a24'), 'moto'),
    'vx_mototaxi': V.build(lambda m, l: V.mototaxi(m, l, paint='#c62d2d', canopy='#2f6aa8'), 'mototaxi'),
    'vx_ape': V.build(lambda m, l: V.ape(m, l, paint='#4f7f9a'), 'ape'),
}
V.export('models/vehicles/style.json', A, note='the vehicle library\'s style sheet (tools/blender/vehicles/style.py)')
