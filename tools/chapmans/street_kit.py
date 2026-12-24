#!/usr/bin/env python3
"""What stands on Cape Town's sea front, for the street kit: the shapes a beach city shares come from Cartagena's kit in colours of their own, the rest is this place's.
  python3 tools/chapmans/street_kit.py      → models/chapmans/street.json"""
import gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pittsburgh_kit import M, two
import cartagena.kit as C
P = C.P; OWN, GLOW, REACH, FOOT = {}, {}, {}, {}
WHITE, STEEL, STONE, CONC = '#f3efe4', '#8d9496', '#c2b7a2', '#b9b2a4'


def thing(name, reach=120, foot=.6, glow=None):
    def f(fn): OWN[name] = fn; REACH[name] = reach; FOOT[name] = foot; glow and GLOW.__setitem__(name, glow); return fn
    return f


for a, b in {'cp_lamp': 'ct_poste', **{f'cp_parasol{k}': f'ct_sombrilla{k}' for k in range(3)}, **{f'cp_tent{k}': f'ct_carpa{k}' for k in range(2)}, 'cp_guard': 'ct_salvavidas', 'cp_goal': 'ct_porteria', 'cp_ball': 'ct_balon', **{f'cp_rocks{k}': f'ct_rocas{k}' for k in range(3)}, 'cp_sail': 'ct_sail', 'cp_yacht': 'ct_velero0', 'cp_launch': 'ct_lancha',
             **{f'cp_wall{k}': f'ct_verja{k}' for k in range(3)}, 'cp_gate': 'ct_porton', 'cp_pots': 'ct_materas', 'cp_bench': 'ct_banca', 'cp_tables': 'ct_mesas', 'cp_stop': 'ct_parada', **{f'cp_bed{k}': f'ct_arbusto{k}' for k in range(3)}, 'cp_cart': 'ct_carrito1', 'cp_cart2': 'ct_carrito2'}.items():
    OWN[a] = C.EXTRA[b]; REACH[a] = C.REACH[b]; FOOT[a] = C.FOOT[b]
    if b in C.GLOW: GLOW[a] = C.GLOW[b]


@thing('cp_seawall', 420, 0)
def seawall(far):      # 12 m of the promenade's wall: concrete with a rounded coping, a rail over it, its face down to the rocks
    m = M(31); m.box(0, -3.4, .1, 12.04, 3.75, .5, CONC); m.box(0, .35, .06, 12.04, .16, .66, WHITE)
    if far: m.box(0, 1.02, .1, 12, .06, .06, WHITE); return m
    for i in range(7): x = -6 + i * 2; m.rod((x, .5, .1), (x, 1.12, .1), .035, .035, 5, WHITE)
    for y in (.8, 1.1): m.rod((-6, y, .1), (6.02, y, .1), .03, .03, 5, WHITE)
    return m


@thing('cp_kiosk', 260, .6, [11, '#ffd096', .8])
def kiosk(far):      # an ice cream and coffee hatch: a white box, a striped awning, its counter lit
    m = M(32); m.box(0, 0, 0, 3.6, 2.7, 2.4, WHITE); m.box(0, 2.7, 0, 4.0, .16, 2.8, '#2f9fb4'); m.box(0, 1.05, -1.22, 2.8, 1.15, .06, '#ffdca6', glow=.8); m.box(0, .95, -1.42, 3.0, .08, .5, '#8a5a36')
    for i in range(6): x = -1.5 + i * .6; m.quad((x - .3, 2.55, -1.2), (x + .3, 2.55, -1.2), (x + .3, 2.15, -2.2), (x - .3, 2.15, -2.2), '#e2433a' if i % 2 else WHITE, both=True)
    if not far: m.lathe(1.2, 2.86, 0, [(.02, 0), (.30, .75), (.36, .8)], 9, '#c98f5e'); m.ball(1.2, 3.85, 0, .4, '#f3dfe0', 9); m.ball(1.2, 4.25, 0, .28, '#e9a9b8', 8)
    return m


@thing('cp_hut', 260, .6)
def hut(k=0):
    def f(far):      # a bathing hut on a low deck
        m = M(33 + k); c = ('#e2433a', '#f2b92e', '#2f9fb4', '#6fae6a', '#e78a3a')[k]; m.box(0, 0, 0, 2.3, .4, 2.6, '#9a7a58'); m.box(0, .4, 0, 2.1, 2.1, 2.2, c); m.box(0, .5, -1.12, .85, 1.8, .06, WHITE)
        for s in (-1, 1): m.quad((s * 1.3, 2.35, -1.35), (s * 1.3, 2.35, 1.3), (0, 3.25, 1.3), (0, 3.25, -1.35), WHITE, both=True)
        for z in (-1.1, 1.1): m.quad((-1.05, 2.5, z), (1.05, 2.5, z), (0, 3.2, z), (0, 3.2, z), c, both=True)
        if not far: [m.box(x, .4, -1.13, .06, 2.1, .05, WHITE) for x in (-1.0, 1.0)]
        return m
    return f
del OWN['cp_hut']
for k in range(5): thing(f'cp_hut{k}', 280, .6)(hut(k))


@thing('cp_steps', 240, .3, [7, '#ffd096', .4])
def steps(far):      # the head of a stair down to one of Clifton's beaches: two white piers, a lamp on each, a blue board with a wave
    m = M(40); [m.box(s * 1.35, 0, 0, .5, 1.5, .5, WHITE) for s in (-1, 1)]; [m.ball(s * 1.35, 1.72, 0, .2, '#ffe6b8', 8 if not far else 5, glow=.9) for s in (-1, 1)]
    m.rod((2.1, 0, .1), (2.1, 2.7, .1), .05, .05, 6, STEEL); m.box(2.1, 1.9, .02, 1.25, .8, .07, '#2467a0'); m.box(2.1, 2.05, -.03, .95, .08, .03, WHITE); m.box(2.1, 2.3, -.03, .7, .08, .03, WHITE)
    for i in range(6): m.box(0, -.3 - i * .3, .5 + i * .42, 2.3, .3, .44, '#cbbfa9')
    for s in (-1, 1): m.rod((s * 1.25, .9, .2), (s * 1.25, -.9, 3.0), .035, .035, 5, WHITE)
    return m


@thing('cp_boards', 180, .6)
def boards(far):      # surfboards leaning on a rack
    m = M(41); [m.rod((x, 0, .2), (x, 1.2, .2), .04, .04, 5, '#8a5a36') for x in (-1.3, 1.3)]; m.rod((-1.4, 1.15, .2), (1.4, 1.15, .2), .04, .04, 5, '#8a5a36')
    for i, c in enumerate(('#f2b92e', WHITE, '#e2433a', '#2f9fb4', '#f3efe4')):
        x = -1.05 + i * .52; Q = [(-.02, 0), (-.23, .5), (-.25, 1.3), (-.15, 2.0), (0, 2.25), (.15, 2.0), (.25, 1.3), (.23, .5), (.02, 0)]
        for a, b in zip(Q[:4], Q[::-1][:4]): pass
        for j in range(4): a, b, c1, d = Q[j], Q[j + 1], Q[7 - j], Q[8 - j]; m.quad((x + a[0], a[1], -.25 + a[1] * .2), (x + d[0], d[1], -.25 + d[1] * .2), (x + c1[0], c1[1], -.25 + c1[1] * .2), (x + b[0], b[1], -.25 + b[1] * .2), c if j != 1 else ('#2467a0' if i % 2 else c), both=True)
    return m


@thing('cp_gym', 190, .6)
def gym(far):      # the outdoor gym on the promenade lawn: bars and rings
    m = M(42); T = '#2f7f9f'
    for x in (-2.4, -.4, 1.6): [m.rod((x, 0, z), (x, 2.5, z), .06, .06, 6, T) for z in (-.8, .8)]; m.rod((x, 2.5, -.8), (x, 2.5, .8), .05, .05, 6, '#f2b92e')
    for z in (-.8, .8): m.rod((-2.4, 2.5, z), (1.6, 2.5, z), .05, .05, 6, '#f2b92e')
    if not far: [m.rod((-2.4 + i * .5, 2.5, -.8), (-2.4 + i * .5, 2.5, .8), .025, .025, 4, STEEL) for i in range(1, 8)]
    m.box(0, -.02, 0, 6, .07, 3, '#c98f5e'); return m


@thing('cp_art', 320, .7, [10, '#ffe0b0', .4])
def art(far):      # a great pair of sunglasses looking out to sea, on the promenade's lawn
    m = M(43); s = 18 if not far else 10
    for q in (-1, 1): m.ring(q * 1.75, 1.75, 0, 1.45, .15, s, '#22272b', sides=6); m.lathe(q * 1.75, 1.75, 0, [(.01, 0), (1.4, .02)], s, '#4f8fb0', gloss=.8, axis=np.array([0, 0, -1.])); m.lathe(q * 1.75, 1.75, .03, [(.01, 0), (1.4, .02)], s, '#3f7f9f', gloss=.8, axis=np.array([0, 0, 1.])); m.rod((q * 3.15, 2.1, 0), (q * 3.0, .15, 4.6), .13, .13, 6, '#22272b')
    m.rod((-.35, 2.1, 0), (.35, 2.1, 0), .14, .14, 6, '#22272b'); return m


@thing('cp_bus', 320, .7)
def bus(far):      # an open-topped red sightseeing bus
    m = M(44); R = '#c8322c'; m.box(0, .45, 0, 2.5, 1.9, 10.4, R); m.box(0, 1.2, 0, 2.54, .85, 9.6, '#26323c'); m.box(0, 2.35, 0, 2.5, .95, 10.4, R); m.box(0, 2.7, -.6, 2.2, .7, 9.0, '#3a3f44'); m.box(0, 1.2, -5.22, 2.2, 1.1, .06, '#26323c'); m.box(0, .8, -5.24, 2.2, .16, .05, '#ffe9b8', glow=.5)
    for z in (-3.4, 3.2):
        for q in (-1, 1): m.lathe(q * 1.16, .48, z, [(.02, -.12), (.48, -.12), (.48, .12), (.02, .13)], 10 if not far else 6, '#1d2023', axis=np.array([1., 0, 0]))
    if not far:
        for i in range(8):
            for q in (-.6, .6): m.box(q, 2.75, -4 + i * 1.05, .8, .85, .12, '#2f6f9a')
    return m


@thing('cp_bowl', 1800, 1)
def bowl(far):      # the lit stadium under the mountain: an oval bowl of pale cloth in tall panels, glowing from within, a dark ring of roof, its lamps; 230 x 190 m
    m = M(33); n = (64, 40, 24)[min(far, 2)]; RX, RZ = 115, 95; pt = lambda a, k, y: (math.cos(a) * RX * k, y, math.sin(a) * RZ * k)
    rows = [(.955, 0, '#d98f4a', .75), (.965, 7, '#f3c98c', .95), (1.0, 17, '#ffe6bd', .85), (1.015, 27, '#fff1d8', .62), (.985, 36, '#f4e6d2', .40)]
    for i in range(n):
        a, b = 6.28319 * i / n, 6.28319 * (i + 1) / n; g = .012 if far < 2 else 0
        for (k0, y0, c, w), (k1, y1, _, _2) in zip(rows, rows[1:]): m.quad(pt(a + g, k0, y0), pt(b - g, k0, y0), pt(b - g, k1, y1), pt(a + g, k1, y1), c, glow=w * (1 if i % 2 else .86), both=True)
        m.quad(pt(a, .94, 0), pt(b, .94, 0), pt(b, .97, 36), pt(a, .97, 36), '#8a6a4a', both=True)
        m.quad(pt(a, .985, 36), pt(b, .985, 36), pt(b, .60, 41), pt(a, .60, 41), '#cfd3d6', both=True); m.quad(pt(a, .60, 41), pt(b, .60, 41), pt(b, .60, 38), pt(a, .60, 38), '#fff6e0', glow=1, both=True)
        if i % 2 == 0: p = pt(a, 1.05, -1); m.box(p[0], -1, p[2], 1.2, 9, 1.2, '#e9e2d2')
    return m


@thing('cp_tub', 140, 1.9)
def tub(far):      # a long white planter across the pavement's first end: flowers over a stone rim
    m = M(31); r = m.R; m.box(0, -1.2, 0, 3.7, 1.85, 1.15, '#eee8da'); m.box(0, .62, 0, 3.9, .14, 1.35, '#cfc5b2'); n = (22, 11, 6)[min(far, 2)]
    for i in range(n): x = -1.65 + 3.3 * (i + .5) / n; m.ball(x, .84 + .16 * float(r.random()), float(r.uniform(-.28, .28)), .27, ('#4c6b35', '#3f5c2d', '#5d7a3c')[i % 3], 7 if not far else 5)
    for i in range(n if far else 34): m.ball(float(r.uniform(-1.7, 1.7)), 1.08 + float(r.uniform(-.08, .12)), float(r.uniform(-.46, .46)), .085, ('#e0533a', '#f0a92e', '#f4efe4', '#d0447c')[i % 4], 5)
    return m


def main():
    from pack_kit import pack
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: T['assets'][n] for n in ('sedan', 'hatch', 'suv', 'cafe', 'bikes', 'scooter')}
    for n, f in OWN.items(): A[n] = two(f)
    b = json.dumps({'format': T['format'], 'note': "Chapman's Peak: tools/chapmans/street_kit.py", 'sheet': T['sheet'], 'assets': A, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}, separators=(',', ':'), ensure_ascii=False).encode(); open(P('models/chapmans/street.json'), 'wb').write(b); pack(P('models/chapmans/street.json'))


if __name__ == '__main__': main()
