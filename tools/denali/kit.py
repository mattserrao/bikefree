#!/usr/bin/env python3
"""Denali's own models, in numpy: the park's bus and ranger truck in clean paint, grey boulders, the huts and shelters with cedar roofs, a beaver lodge.
Three levels each, in the placed models' format.   python3 tools/denali/kit.py      → models/denali/park.json
Names matter to the engine (js/engine/adopt.js): _coach and _truck are painted metal, _stone wears the ground's own rock. The first kit's green roofs and buses were taken for leaves."""
import base64, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'falls'))
from pittsburgh_kit import M
from kit import lump, cards, pack, hexed, mix, SCALE, b64      # Falls Creek's helpers (tools/falls/kit.py)

GLASS, TYRE, TRIM, GREEN, CREAM, ROCK, LICH = '#1c2730', '#1a1a1b', '#8f9496', '#2f5344', '#e9e2cf', '#7d7a75', '#8f8f78'


def wheel(m, x, y, z, r, w, far):
    s = (18, 12, 8)[far]; a = 1 if x > 0 else -1; m.rod((x - a * w, y, z), (x, y, z), r, r, s, TYRE); m.lathe(x, y, z, [(r, 0), (r * .62, .012), (.001, .02)], s, TYRE, axis=(a, 0, 0)); m.lathe(x + a * .012, y, z, [(r * .56, 0), (r * .5, .03), (.001, .035)], s, '#c9ccca', axis=(a, 0, 0))


def coach(far):      # front −z: the park's old school-bus shape, green under a cream roof, 10.6 m
    m = M(2); W, y0, y1, zf, zb = 1.22, .62, 2.86, -3.9, 5.2
    prof = [(-W, y0), (-W, 1.62), (-W, 2.42), (-W * .97, 2.62), (-W * .82, 2.80), (-W * .5, 2.89), (0, y1 + .06), (W * .5, 2.89), (W * .82, 2.80), (W * .97, 2.62), (W, 2.42), (W, 1.62), (W, y0)]; cols = [GREEN, GREEN, CREAM, CREAM, CREAM, CREAM, CREAM, CREAM, CREAM, CREAM, GREEN, GREEN]
    for (a, b), (c, d), col in zip(prof, prof[1:], cols): m.quad((a, b, zf), (c, d, zf), (c, d, zb), (a, b, zb), col, gloss=.35, both=True)
    for z, n in ((zf, -1), (zb, 1)):      # its ends
        P = [(x, y, z) for x, y in prof]; c = (0, 1.7, z)
        for a, b in zip(P, P[1:] + P[:1]): V = [c, a, b]; m.add(V, [(0, 0, n)] * 3, np.array([[int(GREEN[i:i + 2], 16) for i in (1, 3, 5)]] * 3), [0, 1, 2] if n < 0 else [0, 2, 1], gloss=.35)
    m.quad((-W, y0, zf), (W, y0, zf), (W, y0, zb), (-W, y0, zb), '#26282a', both=True)
    k = 9
    for s in (-1, 1):
        for i in range(k): z = zf + .42 + i * (zb - zf - .6) / k; m.box(s * (W + .004), 1.70, z + .42, .03, .66, .80, GLASS, gloss=.9)
        m.box(s * (W + .012), 1.46, (zf + zb) / 2, .03, .09, zb - zf - .1, CREAM, gloss=.3); m.box(s * (W + .012), .98, (zf + zb) / 2, .03, .05, zb - zf - .1, '#24443a')
    m.box(0, 1.62, zf - .012, 2.05, .82, .04, GLASS, gloss=.9); m.box(0, 1.60, zb + .012, 1.7, .74, .04, GLASS, gloss=.9); m.box(0, 2.52, zf - .015, 1.5, .24, .05, '#20282c'); m.box(0, .66, zb + .06, 2.36, .22, .14, '#2a2d2f')
    # the bonnet and its wings
    m.box(0, .72, zf - .72, 1.62, .78, 1.44, GREEN, gloss=.35); m.box(0, 1.44, zf - .70, 1.34, .12, 1.38, GREEN, gloss=.35); m.box(0, .80, zf - 1.45, 1.05, .56, .04, '#22282a'); m.box(0, .46, zf - 1.52, 2.30, .22, .16, '#c6c9c6', gloss=.6)
    for s in (-1, 1):
        m.box(s * .98, .74, zf - .74, .42, .46, 1.12, GREEN, gloss=.35); m.lathe(s * .70, 1.02, zf - 1.47, [(.11, 0), (.09, .03), (.001, .04)], 10 if far < 2 else 6, '#f4f0dc', gloss=.8, axis=(0, 0, -1)); m.box(s * .70, .72, zf - 1.47, .16, .08, .03, '#e08a2a')
        m.rod((s * 1.2, 1.9, zf - .02), (s * 1.52, 2.0, zf - .35), .018, .018, 4, '#2a2d2f'); m.box(s * 1.55, 1.78, zf - .36, .05, .34, .20, '#2a2d2f'); wheel(m, s * 1.17, .48, zf - .72, .48, .28, far); wheel(m, s * 1.20, .48, zb - 2.1, .48, .5, far); m.box(s * .92, 1.18, zb + .02, .18, .16, .04, '#a82a22')
    m.box(-W - .012, .74, zf + .50, .035, 1.62, .78, '#26343a', gloss=.6); return m.shade(1.0, .78)


def truck(far):      # a ranger's pickup, white with a green stripe, front −z
    m = M(3); w = '#eceae3'; m.box(0, .52, 0, 1.86, .52, 5.1, w, gloss=.4); m.box(0, 1.04, .62 - 1.0, 1.70, .10, 1.9, w, gloss=.4); m.quad((-.80, 1.10, -1.42), (.80, 1.10, -1.42), (.68, 1.70, -.92), (-.68, 1.70, -.92), GLASS, gloss=.9, both=True); m.quad((-.80, 1.10, .46), (-.68, 1.70, .36), (.68, 1.70, .36), (.80, 1.10, .46), GLASS, gloss=.9, both=True); m.box(0, 1.69, -.28, 1.40, .07, 1.32, w, gloss=.4)
    for s in (-1, 1): m.quad((s * .80, 1.10, -1.42), (s * .68, 1.70, -.92), (s * .68, 1.70, .36), (s * .80, 1.10, .46), GLASS, gloss=.9, both=True); m.rod((s * .80, 1.10, -1.44), (s * .69, 1.71, -.92), .035, .035, 4, w); m.rod((s * .80, 1.10, .47), (s * .69, 1.71, .36), .045, .045, 4, w); m.rod((s * .80, 1.10, -.40), (s * .69, 1.71, -.36), .035, .035, 4, w); m.box(s * .925, .52, -1.62, .05, .40, 1.02, '#3a3c3c'); m.box(s * .925, .52, 1.55, .05, .40, 1.02, '#3a3c3c')
    m.box(0, 1.02, -1.78, 1.72, .12, 1.4, w, gloss=.4); m.box(0, 1.03, 1.55, 1.46, .04, 1.86, '#2a2d2e')
    for s in (-1, 1):
        m.box(s * .86, 1.02, 1.55, .12, .30, 2.0, w, gloss=.4); m.box(s * .935, .78, 0, .02, .13, 5.0, GREEN); m.box(s * .70, .74, -2.56, .30, .15, .04, '#f2eedc', gloss=.8); m.box(s * .80, .74, 2.56, .20, .20, .04, '#a82a22'); [wheel(m, s * .95, .39, z, .39, .24, far) for z in (-1.62, 1.55)]
    m.box(0, .60, -2.57, .96, .24, .04, '#24292b'); m.box(0, .40, -2.60, 1.84, .16, .12, TRIM, gloss=.6); m.box(0, .40, 2.58, 1.84, .16, .12, TRIM, gloss=.6); m.box(0, 1.74, -.30, .95, .11, .24, '#c8952c', gloss=.5); return m.shade(.8, .8)


def block(m, at, size, seed, seg, base):
    """A boulder with flat broken faces and worn corners: a ball cut by a dozen planes."""
    r = np.random.default_rng(seed); n = max(6, seg // 2); V = [(math.sin(math.pi * j / n) * math.cos(6.28318 * i / seg), -math.cos(math.pi * j / n), math.sin(math.pi * j / n) * math.sin(6.28318 * i / seg)) for j in range(n + 1) for i in range(seg)]; V = np.array(V); R = np.ones(len(V)) * 1.25
    for _ in range(13): d = r.normal(size=3) * (1, .8, 1); d /= np.linalg.norm(d); c = V @ d; R = np.minimum(R, np.where(c > .05, r.uniform(.72, .98) / np.maximum(c, .05), 9))
    P = V * (R * (1 + .025 * np.sin(V @ np.array([9., 7., 8.]) + seed)))[:, None] * size; I = [t for j in range(n) for i in range(seg) for t in ((j * seg + i, (j + 1) * seg + i, j * seg + (i + 1) % seg), (j * seg + (i + 1) % seg, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg))]
    N = np.zeros_like(P)
    for a, b, c in I: f = np.cross(P[b] - P[a], P[c] - P[a]); N[[a, b, c]] += f
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; C = np.tile([int(base[i:i + 2], 16) for i in (1, 3, 5)], (len(P), 1)) * (.80 + .26 * np.clip(N[:, 1:2], 0, 1) + .08 * np.sin(V @ np.array([5., 11., 6.]) + seed)[:, None]); m.add(P + np.array(at, float), N, C, [x for t in I for x in t])


def stone(far, seed=4):      # an erratic: one weathered block, a few that split from it
    m = M(seed); s = (28, 18, 10)[far]; block(m, (0, .85, 0), (2.0, 1.45, 1.6), seed, s, ROCK); block(m, (2.35, .16, .7), (.72, .48, .60), seed + 30, max(8, s - 12), ROCK); block(m, (-2.0, .10, -1.0), (.52, .36, .46), seed + 36, max(8, s - 12), ROCK); return m.shade(1.1, .70)


def stoneb(far): return stone(far, 11)


def lodge(far):      # a beaver's: a dome of grey sticks and mud
    m = M(6); s = (24, 14, 8)[far]; lump(m, (0, -.1, 0), (2.6, 1.55, 2.3), 24, s, '#6a5a48', '#7d6d58', .16, topfrom=.3)
    if far < 2:
        r = np.random.default_rng(5)
        for k in range(70 if not far else 26): a = r.uniform(0, 6.28); t = r.uniform(.15, .95); x, z = math.cos(a) * 2.6 * t, math.sin(a) * 2.3 * t; y = 1.48 * math.sqrt(1 - t * t * .96); b = a + r.uniform(-.9, .9); L = r.uniform(.5, 1.1); m.rod((x - math.cos(b) * L * .5, y + .06 + L * .12, z - math.sin(b) * L * .5), (x + math.cos(b) * L * .5, y - L * .16, z + math.sin(b) * L * .5), .035, .022, 4, ('#9a8b76', '#837360', '#b3a48c')[k % 3])
    return m.shade(.6, .7)


def span(far, L=4.45):      # four metres of a park road bridge along x, laid end over end so that it can follow a bend: deck, two steel beams, a steel rail either side
    m = M(4); S_, C_, R_ = '#6f7a74', '#a7a195', '#b7bcba'
    m.box(0, -.52, 0, L, .40, 8.3, C_); [m.box(0, -1.75, z, L, 1.24, .30, S_) for z in (-2.7, 2.7)]
    for z in (-3.86, 3.86):
        m.box(0, -.12, z, L, .26, .42, C_)
        for x in ((-1.1, 1.1) if L > 3 else (0,)): m.box(x, .10, z, .14, .98, .14, S_)
        for y in (.46, .84): m.box(0, y, z - .10 * (1 if z > 0 else -1), L, .20, .07, R_, gloss=.4)
    return m


def pier(far): m = M(5); m.box(0, -16, 0, .95, 14.3, 6.2, '#9d978b'); m.box(0, -1.98, 0, 1.25, .30, 7.0, '#a7a195'); return m


def spanb(far): return span(far, 2.3)      # half as long, for the tight bend at Pretty Rocks


KIT = {'dk_spanb': spanb, 'dk_span': span, 'dk_pier': pier, 'dk_coach': coach, 'dk_truck': truck, 'dk_stone': stone, 'dk_crag': stoneb, 'dk_lodge': lodge}


def cedar():      # the first kit's huts again, their green roofs in weathered cedar red-brown
    D = json.load(open(os.path.join(ROOT, 'models/nextregions/denali.json')))['assets']; out = {}
    for k in ('shelter', 'toilets', 'cabin', 'truss', 'trussend', 'plank'):
        for tail in ('', '-lod1', '-lod2'):
            a = D.get(f'dn_{k}{tail}')
            if not a: continue
            c = np.frombuffer(base64.b64decode(a['color']), np.uint8).copy(); n = len(base64.b64decode(a['position'])) // 6; q = c.reshape(n, -1); r, g, b = (q[:, i].astype(float) for i in range(3)); on = (g > r * 1.02) & (g > b * 1.02); l = g[on] / 100; q[on, 0] = np.clip(104 * l, 0, 255); q[on, 1] = np.clip(70 * l, 0, 255); q[on, 2] = np.clip(54 * l, 0, 255); out[f'dk_{k}{tail}'] = {q: v for q, v in {**a, 'color': b64(c)}.items() if q != 'osTrim' or k in ('shelter', 'toilets', 'cabin')}      # (bridges: clean steel and timber, no wall's pattern on them)
    return out


if __name__ == '__main__':
    A = cedar()
    for k, f in KIT.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
    p = os.path.join(ROOT, 'models', 'denali', 'park.json'); os.makedirs(os.path.dirname(p), exist_ok=True); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/nextregions/denali.json')))['format'], 'positionScale': SCALE, 'note': 'Denali: the park’s own things — tools/denali/kit.py', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print({k: A[k].get('triangles') for k in A if '-lod' not in k}, os.path.getsize(p) // 1024, 'KB')
