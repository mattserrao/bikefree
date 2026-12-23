#!/usr/bin/env python3
"""[pittsburgh showcase, second polish, 22 Dec 2026] What stands at the lap's corners: signals on their masts, the streets' own name signs. Same format as tools/pittsburgh_kit.py (its helpers, two levels each).
  python3 tools/pghoakland/road_kit.py      → models/pittsburgh/road.json (the names: junctions.json)"""
import base64, gzip, json, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pittsburgh_kit import M, P, SNOW, rgb, two
A, GLOW, SEEN, FOOT = {}, {}, {}, {}
STEEL, HEAD = '#2b3a34', '#14181a'
slug = lambda n: 'sn-' + re.sub('[^a-z0-9]+', '-', n.lower()).strip('-')


def head(m, x, y, z, far, go=True):      # a signal's three lamps under their hoods, the green one lit; its front −z
    m.box(x, y, z, .36, 1.08, .2, HEAD, snow=.07); m.box(x, y - .06, z + .06, .5, 1.2, .03, '#0d1011')
    for k, (c, dim) in enumerate((('#35ffa6', '#123a2a'), ('#ffb52e', '#3a2a0c'), ('#ff3b30', '#3a1210'))):
        lit = k == 0 if go else k == 2; cy = y + .2 + k * .34; m.lathe(x, cy, z - .1, [(.125, 0), (.11, .02), (.001, .035)], 10 if not far else 6, c if lit else dim, glow=1 if lit else 0, axis=(0, 0, -1))
        if not far:
            for a in np.linspace(.2, 2.94, 6): b = a + .55; m.quad((x + np.cos(a) * .15, cy + np.sin(a) * .15, z - .1), (x + np.cos(b) * .15, cy + np.sin(b) * .15, z - .1), (x + np.cos(b) * .15, cy + np.sin(b) * .15 - .02, z - .3), (x + np.cos(a) * .15, cy + np.sin(a) * .15 - .02, z - .3), HEAD, both=True)
def mast(far):      # a tapered pole and its arm out over the lanes (towards +x), two heads hung from it, clear of a rider and under the garlands
    m = M(301); s = 10 if not far else 5; m.lathe(0, 0, 0, [(.24, 0), (.24, .25), (.14, .4), (.125, 3), (.105, 6.7), (.07, 7.9), (.02, 7.95)], s, STEEL); m.rod((0, 7.6, 0), (1.5, 8.1, 0), .05, .04, 5 if not far else 4, STEEL); m.box(1.8, 8.02, 0, .78, .13, .3, STEEL, snow=.05); m.box(1.82, 7.97, 0, .62, .05, .24, '#fff0cf', glow=1); m.rod((0, 6.25, 0), (6.5, 6.6, 0), .085, .045, 6 if not far else 4, STEEL)
    for x, y in ((3.9, 6.46), (5.9, 6.57)): head(m, x, y - 1.2, -.02, far)
    m.box(3.25, 6.5, 0, 6.3, .03, .09, SNOW, yaw=0) if not far else None; m.lathe(0, .4, 0, [(.2, 0), (.16, .12), (.12, .13)], s, SNOW); m.box(0, 2.5, -.16, .24, .34, .12, '#c9a227')
    return m
A['sig_mast'] = two(mast); SEEN['sig_mast'] = 260; FOOT['sig_mast'] = .12; GLOW['sig_mast'] = [17, '#ffd9a6', 1.05]


def boxes(text, px=15):      # a word as few rectangles: [(x0, y0, x1, y1)] with its height 1, from the drawing library's own plain letters
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.load_default(px); w = int(f.getlength(text)) + 3; im = Image.new('L', (w, px * 2), 0); ImageDraw.Draw(im).text((1, 2), text, fill=255, font=f); a = np.array(im) > 105; ys = np.where(a.any(1))[0]; xs = np.where(a.any(0))[0]; a = a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1].copy(); h, w = a.shape; out = []
    for j in range(h):
        for i in range(w):
            if not a[j, i]: continue
            def grow(first):
                x, y = i + 1, j + 1
                for wide in ((True, False) if first else (False, True)):
                    if wide:
                        while x < w and a[j:y, x].all(): x += 1
                    else:
                        while y < h and a[y, i:x].all(): y += 1
                return x, y
            x, y = max(grow(True), grow(False), key=lambda q: (q[0] - i) * (q[1] - j)); a[j:y, i:x] = False; out.append((i / h, 1 - y / h, x / h, 1 - j / h))
    return out, w / h
def name(text):      # a street's name on a blue plate over its post, a cap of snow on it: read from the ride
    B, w = boxes(text); k = .27; W = w * k + .3
    def f(far):
        m = M(302); m.lathe(0, 0, 0, [(.06, 0), (.045, .1), (.045, 3.35), (.01, 3.4)], 7 if not far else 4, '#59635f'); c = W / 2 - .12; m.box(c, 2.82, 0, W, .46, .035, '#164a86', snow=.055); m.box(c, 2.845, 0, W - .05, .41, .041, '#e9eef2'); m.box(c, 2.865, 0, W - .09, .37, .046, '#164a86')
        if far: m.quad((c + w * k / 2, 2.98, -.03), (c - w * k / 2, 2.98, -.03), (c - w * k / 2, 3.12, -.03), (c + w * k / 2, 3.12, -.03), '#9fb4cc', both=True)
        else:
            for x0, y0, x1, y1 in B: X = c + w * k / 2; m.quad((X - x0 * k, 2.92 + y0 * k, -.03), (X - x1 * k, 2.92 + y0 * k, -.03), (X - x1 * k, 2.92 + y1 * k, -.03), (X - x0 * k, 2.92 + y1 * k, -.03), '#ffffff', glow=.28, both=True)
        return m
    return f


def main():
    for n in sorted({q['name'] for q in json.load(open(P('tools/pghoakland/junctions.json'))) if q.get('sign')}): A[slug(n)] = two(name(n)); SEEN[slug(n)] = 120; FOOT[slug(n)] = 0
    fmt = json.load(open(P('models/pittsburgh/street.json')))['format']; out = P('models/pittsburgh/road.json'); json.dump({'format': fmt, 'note': "The lap's corners: tools/pghoakland/road_kit.py", 'assets': A, 'strings': {}, 'glow': GLOW, 'reach': SEEN, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'))
    b = open(out, 'rb').read(); print(len(A), 'things,', len(b) // 1024, 'KB,', len(gzip.compress(b, mtime=0)) // 1024, 'KB gzipped', sum(len(base64.b64decode(q[0]['i'])) // 6 for q in A.values()), 'triangles')


if __name__ == '__main__': main()
