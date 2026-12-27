#!/usr/bin/env python3
"""What the shared checks don't see here: how near each thing of the road kit, each rock and each animal comes to the road's middle on any leg of it, and how far out of level the ground is under each house.      python3 tools/lemmon/check.py"""
import base64, gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lemmon import way as W
from lemmon.squeeze import ROOT
from lemmon.kit import EXTRA
S = json.load(open(os.path.join(ROOT, 'routes/scenes/lemmon.json'))); ACROSS = {'arch'}; bad = 0; box = {}
for q in S['roadKit']['items']:
    n = q['asset']
    if n in ACROSS or 'll' in q: continue
    if n not in box: V = np.array(EXTRA[n](1).V); V = V[V[:, 1] < 3]; box[n] = V[:, [0, 2]]
    sd = -1 if q['side'] == 'left' else 1; m, l = q['atM'], q['lat'] * sd; la, lo = W.at(m, l); x, y = W.xy(la, lo); hd = math.radians(W.head(m)); f = np.array([math.sin(hd), math.cos(hd)]); r = np.array([f[1], -f[0]]); front = {'along': f, 'away': r * sd}.get(q.get('face'), -r * sd); a = math.radians(q.get('rot', 0)); front = np.array([front[0] * math.cos(a) - front[1] * math.sin(a), front[0] * math.sin(a) + front[1] * math.cos(a)]); side = np.array([front[1], -front[0]])
    P = np.array([x, y]) + (-box[n][:, 1:2] * front + box[n][:, :1] * side * -1) * q.get('scale', 1); d = W.near(P[:, 1] / W.R, P[:, 0] / W.KX)[0].min(); z = [W.ground(b / W.R, a_ / W.KX) for a_, b in P[:: max(1, len(P) // 40)]]
    if d < 4.9: bad += 1; print(f'{m:8.0f} {q["side"]:5} {n:10} {d:.1f} m from the middle of the road')
    if n in ('lodge', 'aframe', 'chapel', 'firehouse', 'mission', 'store', 'cookies', 'cafe', 'fudge', 'books', 'bikes', 'maps') or n.startswith(('cabin', 'adobe')):
        if max(z) - min(z) > 1.5: bad += 1; print(f'{m:8.0f} {q["side"]:5} {n:10} the ground under it differs by {max(z) - min(z):.1f} m')
b = gzip.decompress(open(os.path.join(ROOT, S['sculptedRock']['file']), 'rb').read()); k = int.from_bytes(b[:4], 'little'); J = json.loads(b[4:4 + k]); body = b[4 + k:]
for r in J['rocks']:
    o, n = r['levels'][0]['v']; d = np.frombuffer(body, '<i2', n * 3, o).reshape(3, n).astype(np.int64); V = ((np.cumsum(d, 1) + 32768) % 65536 - 32768).T * J['scale']; x, y = W.xy(*r['at']); X, Y, Z = x + V[:, 0], y - V[:, 2], V[:, 1] + r['y']; e, m, _, h = W.near(Y / W.R, X / W.KX); on = (Z > h - .6) & (Z < h + 4.5)
    if on.any() and e[on].min() < 5.0: bad += 1; print(f'{m[on][e[on].argmin()]:8.0f} rock {r["name"]:22} {e[on].min():.1f} m from the middle of the road')
print(bad, 'to look at')
