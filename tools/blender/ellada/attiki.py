"""The marathon road's second kit (models/ellada/attiki.json): what stands between Marathon and Athens. [numbers-first polish, 18 Dec 2026]
Built on ellada.py's helpers; front +Y, metres, two levels of detail.

  gr_ktima (a winery of the Mesogeia: stone hall, arches, barrels), gr_ampelia (bush vines turned gold, 22 m), gr_venzinadiko (a petrol station), gr_dromeis (eight
  runners in the marathon's blue), gr_xenia (a curved hotel of the sixties), gr_pyrgos (a glass office tower), gr_sintrivani (a round fountain), gr_mnimeio (a memorial
  with wreaths), gr_laiki (market stalls), gr_elaiotriveio (an olive mill, nets and sacks), gr_nosokomeio (a neoclassical hospital front), gr_kentro (a garden centre)

    /tmp/x/venv/bin/python tools/blender/ellada/attiki.py"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ellada as EL
from ellada import K, arch, bar, bx, cyl, gable, hip, dome, seg, DARK, GLASS, IRON, MAR, MAR_S, MAR_D, KER, KER_D, PET, PET_D, PET_L, XY, XY_D, BLE, BLE_D, FOS, ASP
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'aotearoa'))
import aotearoa as NZ

pane = EL.pane
def new(n, lod): return K.Mesh(f'{n}-{lod}')
def glow(*a): EL.G is not None and bx(EL.G, *a)
def cyp(M, x, y, h, lod): n = seg(lod, 8, 6, 5); cyl(M, x, y, -.4, h * .12, .2, XY_D, 5); cyl(M, x, y, h * .08, h * .5, h * .07, '#3f5634', n, h * .115); cyl(M, x, y, h * .5, h, h * .115, '#364b2e', n, .04)
def oil(M, x, y, r, lod, sd=0):
    R = random.Random(sd); bar(M, (x, y, -.3), (x + .2, y, r * 1.1), .22, '#6e6250', 5); [dome(M, x + R.uniform(-.5, .5) * r, y + R.uniform(-.5, .5) * r, r * .8, [(r * .6, 0), (r * .85, r * .4), (r * .5, r * .9), (0, r * 1.05)], c, seg(lod, 7, 6, 5)) for c in ('#7c8a62', '#8c9a70', '#6d7b55')[:(3, 2, 1)[lod]]]
def ktima(lod):
    M = new('ktima', lod); bx(M, -11, 11, -6, 4, -1.2, 4.6, PET_L); gable(M, -11, 11, -6, 4, 4.6, 2.6, .5, KER, PET_L, 'x'); bx(M, 8, 13, -5, 1, -1.2, 8.2, PET); hip(M, 8, 13, -5, 1, 8.2, 1.8, .4, KER_D)
    for x in (-8.5, -5, -1.5, 2, 5.5): arch(M, x, 4, 0, 2.2, 3.2, '#5a3a26', lod); lod < 2 and bx(M, x - 1.35, x + 1.35, 4, 4.07, 3.35, 3.6, MAR_S)
    glow(-9.3, -7.7, 4.06, 4.1, .4, 2.2, FOS); n = seg(lod, 10, 7, 5)
    for k in range((7, 5, 3)[lod]): x = -9 + 1.3 * k; bar(M, (x, 6.2, .5), (x, 7.5, .5), .5, '#8a5f3a', n); lod < 2 and [bar(M, (x, y, .5), (x, y + .08, .5), .52, '#3a3430', n) for y in (6.45, 7.15)]
    bx(M, 3.5, 7.8, 6.2, 6.35, .6, 2.1, XY); bx(M, 3.8, 7.5, 6.35, 6.38, .8, 1.9, '#efe6d0'); [bx(M, x - .1, x + .1, 6.2, 6.4, -.3, 2.3, XY_D) for x in (3.6, 7.7)]; [cyp(M, x, y, h, lod) for x, y, h in ((-13, 2, 9), (-13, -2, 10.5), (15, 3, 9.5))]; oil(M, 11, 8, 2, lod, 3); return M
def ampelia(lod):
    """Low bush vines in November: gold and rust leaves on black stocks, no ground of their own (they stand on slopes)."""
    M = new('ampelia', lod); R = random.Random(8); nx, ny = ((11, 8), (8, 6), (5, 4))[lod]
    for i in range(nx):
        for j in range(ny):
            x, y = -10 + 20 * i / (nx - 1) + R.uniform(-.2, .2), -7 + 14 * j / (ny - 1); cyl(M, x, y, -1.1, .5, .07, '#3a2c22', 4); dome(M, x, y, .35, [(.35, 0), (.72 * (1, 1.2, 1.5)[lod], .28), (.4, .66), (0, .78)], R.choice(('#c89a3a', '#b8802e', '#a85a2a', '#d4ac4c', '#8f8a42')), seg(lod, 6, 5, 4))
    return M
def venzinadiko(lod):
    M = new('venzinadiko', lod); bx(M, -10, 10, -7, 6, -1.2, .1, '#a8a49a'); bx(M, -8, 8, -3, 5, 4.6, 5.5, '#f0ede4'); bx(M, -8.05, 8.05, -3.05, 5.05, 4.85, 5.2, BLE); [bx(M, x - .2, x + .2, .8, 1.2, 0, 4.6, '#d8d6ce') for x in (-5, 5)]; glow(-6, 6, -1, 3, 4.55, 4.6, '#fff4d8')
    for x in (-5, 5): bx(M, x - 1.6, x + 1.6, .4, 1.6, .1, .3, '#c9c5ba'); [(bx(M, x + a - .3, x + a + .3, .75, 1.25, .3, 1.8, '#f0ede4'), bx(M, x + a - .31, x + a + .31, .74, 1.26, 1.3, 1.65, BLE_D)) for a in (-1, 1)]
    bx(M, -6, 6, -11, -7, -1.2, 3.4, '#e6e2d6'); bx(M, -6.2, 6.2, -11.2, -6.7, 3.4, 3.7, BLE); glow(-5, 5, -7, -6.94, .8, 2.7, FOS); bx(M, 9.2, 9.6, 5, 7, 0, 6.2, '#d8d6ce'); bx(M, 9.1, 9.7, 4.8, 7.2, 3.4, 6.4, BLE); return M
def dromeis(lod):
    """Eight runners strung out along the verge, mid-stride, numbers on their chests. They run along +X."""
    M = new('dromeis', lod); n = seg(lod, 7, 5, 4); R = random.Random(5)
    for k in range(8):
        x, y = -8.5 + 2.4 * k + R.uniform(-.4, .4), R.uniform(-.8, .8); c, s = R.choice(((BLE, '#22304a'), ('#f2f0e8', BLE_D), ('#5fa8d8', '#2a2a30'), ('#e8c23c', '#22304a'))); sk = R.choice(('#c99a78', '#b98460', '#d9a883')); a = 1 if k % 2 else -1
        bar(M, (x, y - .1, .92), (x + .34 * a, y - .1, .5), .085, sk, n); bar(M, (x + .34 * a, y - .1, .5), (x + .12 * a - .22, y - .1, .1 + .22 * (a < 0)), .065, sk, n); bar(M, (x, y + .1, .92), (x - .3 * a, y + .1, .52), .085, sk, n); bar(M, (x - .3 * a, y + .1, .52), (x - .34 * a - .2, y + .1, .12 + .22 * (a > 0)), .065, sk, n)
        bar(M, (x, y, .82), (x + .03, y, 1.02), .18, s, n); bar(M, (x + .03, y, 1.0), (x + .1, y, 1.48), .19, c, n); dome(M, x + .13, y, 1.52, [(.07, 0), (.115, .1), (.1, .2), (0, .28)], sk, n); dome(M, x + .11, y, 1.64, [(.12, 0), (.1, .1), (0, .16)], R.choice(('#2c2420', '#5a4030', '#b09060')), n)
        [(bar(M, (x + .08, y + b * .2, 1.42), (x + .08 - .16 * a * b, y + b * .26, 1.12), .05, sk, 4), bar(M, (x + .08 - .16 * a * b, y + b * .26, 1.12), (x + .3 - .05 * a * b, y + b * .2, 1.24), .045, sk, 4)) for b in (-1, 1)]; lod < 1 and bx(M, x + .27, x + .3, y - .11, y + .11, 1.12, 1.32, '#f7f5ee')
    return M
def xenia(lod):
    """A twelve-floor hotel bent in a shallow bow, balconies in long white lines."""
    M = new('xenia', lod); m = (14, 8, 4)[lod]; P = []
    for k in range(m + 1): t = -.6 + 1.2 * k / m; P.append((math.sin(t) * 44, math.cos(t) * 44 - 44))
    for (a, b), (c, d) in zip(P, P[1:]):
        for off, s in ((0, 1), (-13, -1)): q = [(a, b + off, -1), (c, d + off, -1), (c, d + off, 40), (a, b + off, 40)]; M.face(q[::-1] if s > 0 else q, '#d9d2c2')
        M.face([(a, b, 40), (a, b - 13, 40), (c, d - 13, 40), (c, d, 40)][::1], '#c9c2b2')
        for f in range(12):
            z = 3.6 + 3 * f; q = [(a, b + .05, z + .9), (c, d + .05, z + .9), (c, d + .05, z + 2.5), (a, b + .05, z + 2.5)]; M.face(q[::-1], ('#4a5a66', '#3f4e5a')[f % 2])
            lod < 2 and [M.face(r, '#f2eee2') for r in ([(a, b + 1.2, z), (a, b + 1.2, z + .9), (c, d + 1.2, z + .9), (c, d + 1.2, z)], [(a, b, z), (a, b + 1.2, z), (c, d + 1.2, z), (c, d, z)], [(a, b, z + .9), (c, d, z + .9), (c, d + 1.2, z + .9), (a, b + 1.2, z + .9)][::-1])]
    for k in (0, -1): x, y = P[k]; s = -1 if k == 0 else 1; q = [(x, y, -1), (x, y - 13, -1), (x, y - 13, 40), (x, y, 40)]; M.face(q if s < 0 else q[::-1], '#cfc7b6'); M.face(q[::-1] if s < 0 else q, '#cfc7b6')
    bx(M, -14, 14, 0, 6, -1, 3.4, MAR_S); glow(-12, 12, 6, 6.05, .5, 2.8, FOS); bx(M, -9, 9, -10, -3, 40, 43, '#d9d2c2'); return M
def pyrgos(lod):
    M = new('pyrgos', lod); bx(M, -12, 12, -9, 9, -1, 88, '#3a444c'); bx(M, -20, 20, -14, 14, -1, 6, MAR_S); f = (27, 14, 7)[lod]; [bx(M, -12.1, 12.1, -9.1, 9.1, 8 + 80 * k / f, 8.7 + 80 * k / f, '#59666e') for k in range(f)]; lod < 2 and [bx(M, x - .2, x + .2, s * 9.1 - .15, s * 9.1 + .15, 6, 88, '#8a949a') for x in (-12, -8, -4, 0, 4, 8, 12) for s in (-1, 1)]; R = random.Random(3); [glow(x, x + 3, 9.12, 9.16, 8.8 + 80 * k / 27, 11 + 80 * k / 27, FOS) for k, x in [(R.randrange(26), R.choice((-11, -7, -3, 1, 5, 8.5))) for _ in range(26)]]; return M
def sintrivani(lod):
    M = new('sintrivani', lod); n = seg(lod, 22, 14, 9); EL.ring(M, 6.4, 7, -.4, .7, n, MAR); cyl(M, 0, 0, -.2, .45, 6.4, '#6fa6b8', n); EL.ring(M, 2.2, 2.5, .4, 1.3, n, MAR_S); cyl(M, 0, 0, .4, 1.15, 2.2, '#82b6c4', n); cyl(M, 0, 0, 1, 2.2, .35, MAR, n)
    for k in range((12, 8, 5)[lod]): t = math.tau * k / (12, 8, 5)[lod]; c, s = math.cos(t), math.sin(t); P = [(c * r, s * r, z) for r, z in ((5.6, .5), (4.6, 2.3), (3.4, 2.9), (2.4, 1.3))]; [bar(M, a, b, .05, '#e8f4f6', 3) for a, b in zip(P, P[1:])]
    bar(M, (0, 0, 2), (0, 0, 5.2), .13, '#eef7f8', 5); dome(M, 0, 0, 4.6, [(.1, 0), (.5, .4), (.2, .9), (0, 1)], '#eef7f8', 6); return M
def mnimeio(lod):
    M = new('mnimeio', lod); [bx(M, -3.6 + .5 * k, 3.6 - .5 * k, -2.4 + .4 * k, 2.4 - .4 * k, .2 * k - (.8 if k == 0 else 0), .2 * k + .2, (MAR, MAR_S)[k % 2]) for k in range(3)]; bx(M, -1.1, 1.1, -.5, .5, .6, 4.4, MAR); gable(M, -1.3, 1.3, -.6, .6, 4.4, .6, .1, MAR_S, MAR, 'y'); bx(M, -.7, .7, .5, .54, 2.2, 3.6, MAR_D); n = seg(lod, 10, 7, 5)
    for x, c in ((-1.8, '#4f6a38'), (1.8, '#4f6a38'), (0, '#5a7440')): [bar(M, (x + math.cos(t) * .5, 1.1, 1.2 + math.sin(t) * .5), (x + math.cos(t + math.tau / n) * .5, 1.1, 1.2 + math.sin(t + math.tau / n) * .5), .13, c, 4) for t in [math.tau * k / n for k in range(n)]]
    [cyp(M, x, -2.8, 6.5, lod) for x in (-4.4, 4.4)]; return M
def laiki(lod):
    """Three stalls under striped awnings: oranges, greens, olives; four people buying."""
    M = new('laiki', lod); R = random.Random(9)
    for i, (x, c) in enumerate(((-4.2, '#e8862a'), (0, '#6f9a3e'), (4.2, '#5a5238'))):
        [bar(M, (x + a, b, 0), (x + a, b, 2.5), .04, '#c9c5ba', 4) for a in (-1.8, 1.8) for b in (-.9, 1.1)]; w = 8
        for k in range(w): a, b = x - 2 + 4 * k / w, x - 2 + 4 * (k + 1) / w; q = [(a, -1.1, 2.9), (b, -1.1, 2.9), (b, 1.5, 2.35), (a, 1.5, 2.35)]; col = ((BLE, '#c8382c', '#3f8a4a')[i], '#f4f0e4')[k % 2]; M.face(q, col); M.face(q[::-1], col)
        bx(M, x - 1.8, x + 1.8, -.6, .8, 0, .85, XY); [dome(M, x - 1.5 + .6 * (k % 6), -.3 + .65 * (k // 6), .85, [(.28, 0), (.24, .16), (0, .3)], c if k % 3 else R.choice(('#d8b23c', '#c8382c', '#8fae4a')), 5) for k in range((12, 6, 3)[lod])]; NZ.person(M, x + .4, -1.3, lod, '#e9e4d8')
    [NZ.person(M, x, 1.9, lod, c) for x, c in ((-4.6, '#8a3a3a'), (-.6, '#3f5f8a'), (.5, '#6a5a3a'), (3.8, '#4a7a5a'))]; return M
def elaiotriveio(lod):
    M = new('elaiotriveio', lod); bx(M, -8, 8, -5, 3, -1, 4.2, '#e6ddc8'); gable(M, -8, 8, -5, 3, 4.2, 2.1, .4, KER, '#e6ddc8', 'x'); bx(M, 5, 6.2, -3, -1.8, 4, 9, PET); arch(M, -3, 3, 0, 3, 3.4, '#5a3a26', lod); [pane(M, x, 3, 1.2, 1, 1.3, True, 1, BLE) for x in (1.5, 4.5)]; n = seg(lod, 12, 8, 5); cyl(M, 2.6, 5.6, 0, .9, 1.5, PET, n); bar(M, (1.9, 5.6, 1.5), (2.5, 5.6, 1.5), .75, PET_D, n); bar(M, (2.6, 5.6, .9), (2.6, 5.6, 2.6), .09, XY_D, 5)
    R = random.Random(2); [dome(M, -6.5 + .7 * k, 4.4 + .3 * (k % 2), 0, [(.34, 0), (.38, .35), (.2, .75), (0, .85)], R.choice(('#c9b184', '#bba274', '#a8b48a')), 6) for k in range((7, 5, 3)[lod])]; oil(M, -10.5, 4, 2.3, lod, 4); oil(M, 10.8, 3, 2.1, lod, 5); bx(M, -12.6, -8.4, 2.2, 6, .02, .06, '#5f7a4a'); return M
def nosokomeio(lod):
    """A long neoclassical front: ochre walls, marble quoins, a porch of four columns."""
    M = new('nosokomeio', lod); bx(M, -20, 20, -8, 4, -1.2, 10, '#dcb878'); bx(M, -20.3, 20.3, -8.3, 4.3, 10, 10.7, MAR); bx(M, -20.1, 20.1, -8.1, 4.1, 5, 5.3, MAR); bx(M, -5, 5, 4, 8, -.6, .6, MAR_S); n = seg(lod, 10, 7, 5); [cyl(M, x, 7.2, .6, 9, .5, MAR, n, .42) for x in (-4.2, -1.4, 1.4, 4.2)]; bx(M, -5, 5, 4, 8, 9, 9.9, MAR); gable(M, -5, 5, 4, 8, 9.9, 2, .2, MAR_S, MAR, 'y')
    for x in (-18, -15, -12, -9, 9, 12, 15, 18)[:: (1, 1, 2)[lod]]: [pane(M, x, 4, z, 1.3, 2.4, (x + z) % 4 < 1.6, 1, MAR) for z in (1.4, 6.4)]
    pane(M, 0, 4, .6, 2.2, 3.6, True, 1, MAR); [cyp(M, x, 8, 9, lod) for x in (-13, 13)]; return M
def kentro(lod):
    """A roadside garden centre: rows of potted trees, clay pots, a shade roof."""
    M = new('kentro', lod); R = random.Random(6); n = seg(lod, 7, 6, 5)
    for k in range((22, 13, 7)[lod]): x, y, h = R.uniform(-10, 10), R.uniform(-1, 6), R.uniform(.9, 2.8); cyl(M, x, y, 0, .5, .24, KER, n, .34); (cyp if k % 3 == 0 else lambda M, x, y, h, l: dome(M, x, y, .45, [(h * .2, 0), (h * .34, h * .25), (h * .2, h * .55), (0, h * .65)], R.choice(('#5a7a3e', '#7c8a52', '#c83a7a', '#e8a02a')), n))(M, x, y, h + .8, lod)
    bx(M, -7, 7, -6, -2, 2.9, 3.05, '#6f8a68'); [bx(M, x - .07, x + .07, y - .07, y + .07, -.3, 2.9, XY_D) for x in (-6.8, 0, 6.8) for y in (-5.8, -2.2)]; [cyl(M, -8 + 1.5 * k, 7.4, 0, .9, .3, (KER, '#c98a5a')[k % 2], n, .45) for k in range((11, 7, 4)[lod])]; return M
FNS = [ktima, ampelia, venzinadiko, dromeis, xenia, pyrgos, sintrivani, mnimeio, laiki, elaiotriveio, nosokomeio, kentro]
def main():
    assets = {}
    for f in FNS:
        L = []
        for l in (0, 1, 2):
            EL.G = K.Mesh('g'); L.append([f(l).obj()])
            if l == 0: g = EL.G
        EL.G = None; assets[f'gr_{f.__name__}'] = tuple(L)
        if g.f: assets[f'gr_{f.__name__}-glow'] = ([g.obj()],)
    K.export_lods('models/ellada/attiki.json', assets, scale=50, note='The marathon road’s second kit — tools/blender/ellada/attiki.py')
if __name__ == '__main__': main()
