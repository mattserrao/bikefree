#!/usr/bin/env python3
"""[eriecanal treatment, 25 Dec 2026] The land shaped by hand in the baked ground: a valley dug along Nine Mile Creek so that the aqueduct stands on tall arches; the hill's shoulder under the finish let down so that the aqueduct is seen from there; no raw bank
at the road's edge; the festival's meadow, a level seat under each large house and barn. Run once on main's own file (it refuses a second time):   git checkout origin/main -- routes/scenes/eriecanal-terrain.grid.bin.gz && python3 tools/eriecanal/ground.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from eriecanal import AQ, SPAN, ahead, frame, way
from eriecanal.layout import BIG, ENDS, HOMES, SHOPS
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/eriecanal/ground.py'; P = os.path.join(ROOT, 'routes/scenes/eriecanal-terrain.grid.bin.gz')
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); bay = lambda m, a, b, e=40: S(a - e, a + 3, m) * S(b + e, b - 3, m); W = way(); (OX, OY), (UX, UY), (VX, VY) = frame()
CREEK = np.array([W.local(*q) for q in json.load(open(os.path.join(ROOT, 'tools/sources/eriecanal-water.json')))['creek']], float)
FLOOR = 114.2; EYE = 21.; SIGHT = 119.      # the valley's floor at the crossing; the finish camera over the road; how low it is to see


def creek(x, y, _c={}):
    """→ (distance from the creek's line, metres along it from the aqueduct, + downstream)"""
    if not _c:
        from scipy.spatial import cKDTree
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(CREEK, axis=0).T))]; s = np.arange(0, d[-1], 3.); q = np.c_[np.interp(s, d, CREEK[:, 0]), np.interp(s, d, CREEK[:, 1])]; k = 9; pad = np.pad(q, ((k, k), (0, 0)), 'edge'); q = np.c_[[np.convolve(pad[:, i], np.ones(2 * k + 1) / (2 * k + 1), 'valid') for i in (0, 1)]].T
        _c.update(t=cKDTree(q), s=s - s[np.argmin(np.hypot(q[:, 0] - OX, q[:, 1] - OY))])
    r, i = _c['t'].query(np.c_[np.ravel(x), np.ravel(y)]); return r.reshape(np.shape(x)), _c['s'][i].reshape(np.shape(x))


def seats(z):
    """(x, y, unit along, unit out, half along, half out, height): the ground's own height there, near the road's"""
    out = []; sg = lambda sd: 1 if sd == 'right' else -1
    def seat(m, sd, lat, a, b, turn=0, lo=-2.4, hi=2.4): g = float(z(*W.at(m, sg(sd) * lat))); r = W.ele(m); h = np.radians(W.head(m) + turn); out.append((*W.xy(m, sg(sd) * lat), np.sin(h), np.cos(h), a, b, float(np.clip(g, r + lo, r + hi))))
    for n, m, sd, lat, a, b, t, k in BIG: seat(m, sd, lat, a * k + 1.5, b * k + 1.5, -t if sd == 'left' else t, *((-.3, -.05) if n in ('store', 'giantpumpkin', 'marquee', 'lockhouse') else (-.5, 1.2) if n == 'octagon' else (-1.3, 1.6)))
    for m, sd, n, o in HOMES: seat(m, sd, o + 6.5, 8.5, 9, 0, -.9, .9)
    for n, m, sd in SHOPS: seat(m, sd, 15.5, 6, 9.5, 0, -.25, -.15)
    for n, m, d, r, a, b, t, k in ENDS: (la, lo), _ = ahead(m, d, r); x, y = W.local(la, lo); h = np.radians(W.head(m) + 90); out.append((float(x), float(y), np.sin(h), np.cos(h), a, b, W.ele(m + 25) - .2))
    return out


def shape(h, la, lo):
    la, lo = np.broadcast_to(la, h.shape), np.broadcast_to(lo, h.shape); out = np.array(h, float); x, y = W.local(la, lo); r, m, lat, road = (np.asarray(q).reshape(h.shape) for q in W.near(la, lo))
    # the valley of Nine Mile Creek: dug from the plain above the aqueduct down past it, its floor wide under the arches
    d, s = creek(x, y); u, v = (x - OX) * UX + (y - OY) * UY, (x - OX) * VX + (y - OY) * VY; box = (d < 260) & (s > -420) & (s < 760)
    if box.any():
        o, dd, ss, uu, vv, rr, ll, rd, mm = out[box], d[box], s[box], u[box], v[box], r[box], lat[box], road[box], m[box]
        half = 13 + 31 * S(120, 34, np.abs(ss)); floor = FLOOR + (124 - FLOOR) * np.maximum(S(-90, -360, ss), S(470, 720, ss)) - .002 * np.maximum(ss, 0); side = np.where(vv > 0, .32, .5); wall = floor + side * np.maximum(dd - half, 0) + .5 * np.sin(ss / 17.) * S(4, 14, dd - half)
        # the towpath and the canal beside it keep their ground outside the arches
        tow = np.abs(mm - AQ) < 700; out_ = np.where(ll > 0, ll - 5.6, -ll - 21.5); keep = np.where(tow, rd - .35 - .55 * np.maximum(out_, 0) - 1.5 * np.maximum(SPAN + 8 - np.abs(uu), 0) * (np.abs(vv) < 60), rd - .5 - .6 * np.maximum(rr - 9, 0))
        out[box] = np.minimum(o, np.maximum(wall, keep))
    # the finish: nothing of the hill higher than the line from the camera down to the aqueduct
    ex, ey = W.xy(W.END - 4); e = W.ele(W.END - 4) + EYE; L = np.hypot(OX - ex, OY - ey); ax, ay = (OX - ex) / L, (OY - ey) / L; a, b = (x - ex) * ax + (y - ey) * ay, (x - ex) * ay - (y - ey) * ax; box = (a > 60) & (a < 900) & (np.abs(b) < 420)
    if box.any():
        o, aa, bb, rr = out[box], a[box], np.abs(b[box]), r[box]; cap = e - (e - SIGHT) * aa / L - 3.2 + .17 * np.maximum(bb - 34 - .05 * aa, 0); over = o - cap; k = 5.; soft = np.where(over > -k, np.where(over < k, (over + k) ** 2 / (4 * k), over), 0); out[box] = o - soft * S(70, 170, aa) * S(9, 40, rr)
    near = r < 480
    if not near.any(): return out
    o, r, m, lat, road, x, y = out[near], r[near], m[near], lat[near], road[near], x[near], y[near]; tow = (m > 1960) & (m < 5240) | (m > 15860) & (m < 18760); valley = np.abs(m - AQ) < 260
    # the banks beside the road: never steeper than one in three close by, both sides (the towpath's water side is the canal's)
    dd = np.maximum(r - 5., 0); lim = .22 + .10 * np.minimum(dd, 7) + .36 * np.maximum(dd - 7, 0); q = S(46, 24, r) * ~(valley & (lat > -30)) * ~(tow & (lat < 0)); o = o + (np.clip(o, road - lim, road + lim * .9) - o) * q
    # the festival's meadow, the lock's green, the wide water's far shore: level with the path
    for A, B, wide in ((1990, 2420, 52), (3990, 4140, 34)): k = bay(m, A, B, 50) * (lat > 0) * S(wide + 26, wide, r); o = o + (road - .2 + .004 * r - o) * k
    k = bay(m, 4470, 5130, 60) * (lat < 0) * S(130, 92, r); o = o + (np.minimum(o, road - .35) - o) * k; k = bay(m, 2560, 3420, 60) * (lat < 0) * S(60, 40, r); o = o + (np.minimum(o, road + .3) - o) * k
    # round the lock the ground comes up to its coping on both sides; the pumpkin fields lie even
    k = bay(m, 4041, 4079, 9) * (lat < 0) * S(3.5, 6, r) * S(46, 30, r) * ~((lat < -11.3) & (lat > -17.1)); o = o + (road + .04 - o) * k
    k = bay(m, 11190, 11482, 16) * S(5, 8, r) * S(46, 30, r); o = o + (road - .3 - .035 * np.maximum(r - 8, 0) * np.sign(lat) - o) * k
    # below the aqueduct the land between Thompson Road and the creek lies open, and a level strip runs along the road there
    k = bay(m, 19560, 20560, 60) * (lat > 0) * S(5, 16, r) * S(260, 200, r); o = o + (np.minimum(o, road - .5 - .05 * np.maximum(r - 8, 0)) - o) * k
    # the finish: a level hilltop round the line
    k = S(23780, 23860, m) * S(46, 26, r); o = o + (road - .16 - o) * k
    # the railway runs straight and level out of sight on both sides, in a shallow cutting or on a low bank
    for M_ in (8041, 12877):
        h = np.radians(W.head(M_)); px, py = W.xy(M_); al, ac = (x - px) * np.cos(h) - (y - py) * np.sin(h), (x - px) * np.sin(h) + (y - py) * np.cos(h); k = S(17, 4.5, np.abs(ac)) * S(236, 206, np.abs(al)) * S(4, 7, r); o = o + (W.ele(M_) - .34 - o) * k
    for sx, sy, ax, ay, a, b, t in seats_:
        dx, dy = x - sx, y - sy; c = np.abs(dx) + np.abs(dy) < 90
        if c.any(): p, w = np.abs(dx[c] * ax + dy[c] * ay), np.abs(dx[c] * ay - dy[c] * ax); e = np.hypot(np.maximum(p - a, 0), np.maximum(w - b, 0)); o[c] += (t - o[c]) * S(13, 1, e) * S(4.6, 7.5, r[c])
    out[near] = o; return out


def main():
    global seats_
    G = Grid(P); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid first'
    from scipy.ndimage import map_coordinates
    H, C = G.H, G.coarse.copy(); z = lambda la, lo: map_coordinates(C, [np.atleast_1d((H['north'] - la) / (H['north'] - H['south']) * (C.shape[0] - 1)), np.atleast_1d((lo - H['west']) / (H['east'] - H['west']) * (C.shape[1] - 1))], order=1)[0]
    seats_ = seats(z); G.each(shape); G.save(NOTE)


if __name__ == '__main__': main()
