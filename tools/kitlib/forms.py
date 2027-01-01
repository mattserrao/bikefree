"""Flat forms for street kits, on tools/pittsburgh_kit.py's M: a colour made lighter or darker, words as rectangles, a face, a box without back and foot, a part turned about the middle. A front looks along −z."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pittsburgh_kit import rgb


def tint(c, k): return '#%02x%02x%02x' % tuple(int(max(0, min(255, v * k))) for v in rgb(c))


FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
_T = {}
def runs(t, px=11):
    """a word as few rectangles: [(x0, x1, y0, y1)] in units of its height, and its width"""
    if (t, px) in _T: return _T[t, px]
    f = ImageFont.truetype(FONT, px * 4); w = int(f.getlength(t)) + 8; im = Image.new('L', (w, px * 6), 0); ImageDraw.Draw(im).text((4, 0), t, fill=255, font=f); a = np.array(im); rows = np.nonzero(a.max(1) > 90)[0]; a = a[rows[0]:rows[-1] + 1]; H = max(px, round(a.shape[0] / 4)); a = np.array(Image.fromarray(a).resize((max(1, round(w / 4)), H), Image.BOX)) > 105; out, used = [], np.zeros_like(a)
    for x in range(a.shape[1]):
        for y in range(H):
            if not a[y, x] or used[y, x]: continue
            y1 = y
            while y1 + 1 < H and a[y1 + 1, x] and not used[y1 + 1, x]: y1 += 1
            x1 = x
            while x1 + 1 < a.shape[1] and a[y:y1 + 1, x1 + 1].all() and not used[y:y1 + 1, x1 + 1].any(): x1 += 1
            used[y:y1 + 1, x:x1 + 1] = 1; out.append((x / H, (x1 + 1) / H, 1 - (y1 + 1) / H, 1 - y / H))
    _T[t, px] = out, a.shape[1] / H; return _T[t, px]
def write(m, t, x, y, z, h, col, glow=0, most=9, px=11):
    """letters on a face looking along −z, their middle at x (seen from the front, left is +x)"""
    B, w = runs(t, px); k = min(1, most / (w * h)); o = x + w * h * k / 2; c = rgb(col)
    for a, b, lo, hi in B: m.add([(o - a * h * k, y + lo * h, z), (o - b * h * k, y + lo * h, z), (o - b * h * k, y + hi * h, z), (o - a * h * k, y + hi * h, z)], [(0, 0, -1)] * 4, c, [0, 1, 2, 0, 2, 3], glow)
def face(m, x0, x1, y0, y1, z, col, glow=0, gloss=0):      # a plane looking along −z
    m.add([(x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z)], [(0, 0, -1)] * 4, rgb(col) if isinstance(col, str) else col, [0, 1, 2, 0, 2, 3], glow, gloss)
def tbox(m, x, y, z, w, h, d, col, glow=0, gloss=0):      # a box without its back and foot
    X0, X1, Z0, Z1 = x - w / 2, x + w / 2, z - d / 2, z + d / 2; face(m, X0, X1, y, y + h, Z0, col, glow, gloss); c = rgb(col)
    m.add([(X0, y, Z0), (X0, y, Z1), (X0, y + h, Z1), (X0, y + h, Z0)], [(-1, 0, 0)] * 4, c * .9, [0, 1, 2, 0, 2, 3], glow, gloss); m.add([(X1, y, Z1), (X1, y, Z0), (X1, y + h, Z0), (X1, y + h, Z1)], [(1, 0, 0)] * 4, c * .9, [0, 1, 2, 0, 2, 3], glow, gloss)
    m.add([(X0, y + h, Z0), (X0, y + h, Z1), (X1, y + h, Z1), (X1, y + h, Z0)], [(0, 1, 0)] * 4, c, [0, 1, 2, 0, 2, 3], glow, gloss)


def turned(m, f, yaw):      # what f draws, turned about the middle
    k = len(m.V); f(); c, s = math.cos(yaw), math.sin(yaw)
    for L in (m.V, m.N):
        for i in range(k, len(L)): x, y, z = L[i]; L[i] = np.array([x * c + z * s, y, z * c - x * s])
