"""Philadelphia's rowhouses, wall to wall: red brick (the wall takes the scene's colour, street.skin lays the bricks), white marble steps, painted cornices, aluminium awnings, one odd front in every row; and the side streets that open between them. A front looks along -z at z 0, y 0 is the pavement. [philadelphia, 30 Dec 2026]"""
from .forms import *
from .houses import body, wall
ROWS = []
PAINT = ['#d8d2c2', '#3c5247', '#6a2c26', '#444b4e', '#7d7258', '#20262a', '#a8a08a', '#66706c']


def door(m, x, far, col, y=0, top=2.55, fan=True, h0=.54, lit=False):
    """a panelled door in a white frame over its marble steps"""
    m.F(x - .60, x + .60, h0, top + .42, -.02, '#e2dccd'); m.F(x - .46, x + .46, h0, top - .14, -.035, col); fan and m.F(x - .44, x + .44, top - .06, top + .28, -.035, LIT if lit else '#2c3840', .75 if lit else 0, 0 if lit else .4)
    if far: return
    for a in (-.24, .24): [m.F(x + a - .15, x + a + .15, h0 + .2 + q, h0 + .2 + q + hh, -.045, tint(col, 1.25)) for q, hh in ((0, .55), (.72, .9))]
    m.ball(x + .36, h0 + .95, -.07, .035, '#c8a84a', 5); m.box(x, top + .40, -.10, 1.36, .12, .24, '#ece6d8')
def awning(m, x, w, y, far, a, b):
    """a striped aluminium awning, the pride of the fifties"""
    n = 2 if far else 8
    for i in range(n): x0, x1 = x - w / 2 + w * i / n, x - w / 2 + w * (i + 1) / n; c = a if i % 2 else b; m.quad((x1, y, -.82), (x0, y, -.82), (x0, y + .55, -.02), (x1, y + .55, -.02), c); m.quad((x1, y - .14, -.82), (x0, y - .14, -.82), (x0, y, -.82), (x1, y, -.82), tint(c, .9)); far or m.quad((x0, y - .02, -.82), (x1, y - .02, -.82), (x1, y + .53, -.02), (x0, y + .53, -.02), tint(c, .6))
def house(n, W, floors, seed, trim, door_=2, odd=None, bay=False, aw=None, lit=(), D=10.0, base=MARBLE, flip=False):
    ROWS.append(f'ro_{n}')
    @thing(f'ro_{n}', W, D, 1100, foot=0)
    def f(far):
        m = V(3000 + seed); fl = 2.95; g = 3.45; H = g + fl * (floors - 1) + .95; a, b = -W / 2, W / 2; T = PAINT[trim]; body(m, W, D, H, far); sx = -1 if flip else 1; xd, xw = sx * (W / 2 - .95), sx * -.72
        if odd == 'stone':      # a front of cast stone, stuck on by a salesman
            m.F(a, b, .5, H, 0, '#a7a297')
            if not far:
                y, r = .5, 0
                while y < H - .8:
                    h = m.R.uniform(.24, .40); x = a
                    while x < b - .05: w = min(b - x, m.R.uniform(.35, .8)); m.F(x + .012, x + w - .012, y + .012, min(H, y + h) - .012, -.012, tint(['#a9a498', '#9a9488', '#b5aea0', '#8f8c86'][m.R.integers(4)], m.R.uniform(.92, 1.06))); x += w
                    y += h
        elif odd == 'paint': m.F(a, b, .5, H, 0, '#b9c0bd')
        else: wall(m, a, b, .5, H)
        m.F(a, b, -.6, .5, -.04, base); m.box(0, .46, -.05, W, .10, .12, tint(base, 1.03)); far or m.F(xw - .42, xw + .42, .08, .36, -.055, '#20262a', 0, .3)
        door(m, xd, far, PAINT[door_], lit=0 in lit); steps(m, xd, 1.25, 3, far, snow=True)
        if bay:      # a tin bay over the parlour
            zz = -.72; w = W * .62; y0, y1 = g - .1, H - 1.0; [m.quad(*q, T) for q in (((xw + w / 2 - .4, y0, zz), (xw - w / 2 + .4, y0, zz), (xw - w / 2 + .4, y1, zz), (xw + w / 2 - .4, y1, zz)), ((xw + w / 2, y0, 0), (xw + w / 2 - .4, y0, zz), (xw + w / 2 - .4, y1, zz), (xw + w / 2, y1, 0)), ((xw - w / 2 + .4, y0, zz), (xw - w / 2, y0, 0), (xw - w / 2, y1, 0), (xw - w / 2 + .4, y1, zz)))]
            m.quad((xw + w / 2 - .4, y1, zz), (xw - w / 2 + .4, y1, zz), (xw - w / 2, y1 + .1, 0), (xw + w / 2, y1 + .1, 0), SNOW)
            for q in range(floors - 1): sash(m, xw, g + .5 + q * fl, 1.0, 1.55, far, .62 if q + 2 in lit else 0, z=zz, head_=tint(T, 1.2))
        sash(m, xw, 1.18, 1.25, 1.75, far, .62 if 1 in lit else 0, head_=LIME if odd != 'stone' else '#c5beb0'); aw and awning(m, xw, 1.75, 2.72, far, *aw); aw and awning(m, xd, 1.35, 2.98, far, *aw)
        xs = (xd,) if bay else (a + W * .27, b - W * .27)
        for q in range(floors - 1):
            for i, x in enumerate(xs): sash(m, x, g + .55 + q * fl, .88, 1.65, far, .62 if 2 + q * 2 + i in lit and not bay else 0, head_=LIME if seed % 3 else MARBLE2)
        cornice(m, W, H, far, T, big=.5 + .1 * (seed % 3)); chimney(m, a + .5, 3 + seed % 4, H, far, 1.0 + .3 * (seed % 2)); seed % 2 and aerial(m, sx * (W / 2 - 1.1), H, 4.5, far, 1.8 + .4 * (seed % 3))
        if not far: m.rod((-sx * (W / 2 - .06), 0, -.07), (-sx * (W / 2 - .06), H - .8, -.07), .045, .045, 5, '#5a5a56'); seed % 4 == 1 and [m.lathe(xw + sx * .75, 0, -.42, [(.20, 0), (.25, .58), (.26, .62), (.22, .68), (0, .72)], 9, '#8a9092', 0, .3)]
        return m
house('a', 4.7, 3, 1, 0, 1); house('b', 4.9, 2, 2, 1, 2, lit=(1,)); house('c', 4.7, 3, 3, 2, 3, aw=('#5a7f63', '#e6e2d6')); house('d', 5.1, 3, 4, 3, 5, bay=True); house('e', 4.6, 2, 5, 4, 2, odd='stone', flip=True)
house('f', 4.9, 3, 6, 0, 6, lit=(3,), flip=True); house('g', 4.7, 2, 7, 6, 3, odd='paint', aw=('#7a2f2a', '#e6e2d6')); house('h', 5.0, 3, 8, 7, 2, bay=True, flip=True, lit=(3,)); house('i', 4.8, 2, 9, 2, 1, flip=True); house('k', 4.8, 3, 10, 5, 0)


@thing('st_side', 9.4, 34, 700, foot=0)
def side_street(far):
    """the first 34 m of a street between the houses, from the pavement's edge on (-z is where it meets ours)"""
    m = V(3100); m.quad((3.1, .0, 0), (-3.1, .0, 0), (-3.1, .0, 34), (3.1, .0, 34), '#3c3c40', 0, .12)
    for s in (-1, 1): x0, x1 = s * 3.1, s * 4.9; m.quad((max(x0, x1), .13, 0), (min(x0, x1), .13, 0), (min(x0, x1), .13, 34), (max(x0, x1), .13, 34), '#86827c'); q = [(x0, 0, 0), (x0, 0, 34), (x0, .13, 34), (x0, .13, 0)]; m.quad(*(q if s < 0 else q[::-1]), '#a8a49c', both=True); m.quad((max(x0, x0 - s * .5), .03, 1), (min(x0, x0 - s * .5), .03, 1), (min(x0, x0 - s * .4), .05, 33), (max(x0, x0 - s * .4), .05, 33), '#c4ccd8')
    return m
@thing('st_plaza', 17, 17, 500, foot=0)
def plaza(far): m = V(3102); m.lathe(0, 0, 0, [(5.2, -.02), (0, 0)], 8 if far else 20, '#86827c'); m.lathe(0, 0, 0, [(.8, 0), (.8, .45), (.6, .5), (0, .52)], 6 if far else 12, '#9a948a'); return m
@thing('st_lampo', .4, .4, 900, foot=1)
def lampo(far): return lamp_(far, 0)
@thing('st_lamp', .4, .4, 900, foot=1, glow=[13, '#ffd6a0', .62, 4.8])
def lamp(far): return lamp_(far, 1.0)
def lamp_(far, on):
    """an iron street lamp with a glass bowl, as the old streets still had"""
    m = V(3101); n = 5 if far else 9; m.lathe(0, 0, 0, [(.17, 0), (.17, .30), (.11, .42), (.075, .9), (.06, 3.9), (.09, 3.95)], n, '#2c3431'); m.lathe(0, 3.98, 0, [(.10, 0), (.24, .22), (.27, .42), (.17, .60)], n, '#ffdca8' if on else '#c9ccc4', on, 0 if on else .3); m.lathe(0, 4.56, 0, [(.30, 0), (.14, .16), (.03, .30), (0, .34)], n, '#2c3431'); return m
