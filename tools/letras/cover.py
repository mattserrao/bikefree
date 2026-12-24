#!/usr/bin/env python3
"""[letras treatment, 23 Dec 2026] The land cover by hand, in the baked places file: coffee on the slopes of the first ten kilometres (class "orchard": the engine plants it in rows along the contour,
js/engine/land-kinds.js, tea), pasture on the dairy ridge, closed forest in the cloud, open moor above. Run after tools/build_places.py letras; running it twice changes nothing:   python3 tools/letras/cover.py"""
import gzip, json, os, struct, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from letras import way, SHELVES
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PATH = os.path.join(ROOT, 'routes/scenes/letras-places.bin.gz')
WOOD, MEADOW, ORCHARD, PASTURE = (1, 2, 3), 4, 12, 13
COFFEE = [(420, 2050), (2380, 4250), (4560, 6350), (7150, 8150), (8700, 9250)]

OURS = [(8273, 25, 'right'), (10592, 24, 'left'), (10618, 40, 'left'), (10632, 40, 'right'), (13998, 26, 'left'), (14335, 24, 'right'), (15896, 24, 'left'), (20078, 40, 'right'), (25552, 34, 'right')]


def main():
    raw = gzip.decompress(open(PATH, 'rb').read()); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); start = 8 + n + (4 - (8 + n) % 4) % 4; C = H['landcover']; o, l = C['h']['$bin']
    A = np.frombuffer(raw, np.uint8, l, start + o).reshape(C['ny'], C['nx']).copy(); was = A.copy(); J, I = np.mgrid[0:C['ny'], 0:C['nx']]; la, lo = C['north'] - (J + .5) * C['cellM'] / C['mlat'], C['west'] + (I + .5) * C['cellM'] / C['mlon']
    ms = np.arange(0, way.END, 20.); T = cKDTree([way.xy(m) for m in ms]); x, y = (lo - way.L[0][1]) * way.KX, (la - way.L[0][0]) * way.KY; d, k = T.query(np.c_[x.ravel(), y.ravel()]); d, m = d.reshape(x.shape), ms[k].reshape(x.shape); z = np.array([way.high(a) for a in ms])[k].reshape(x.shape)
    blob = lambda s, p: np.sin(x / s + p) + np.sin(y / (s * 1.13) + p * 2.1) + .8 * np.sin((x + y) / (s * .61) + p) + .6 * np.sin((x - y) / (s * .47) - p); a = blob(58, 1.0); land = ~np.isin(A, (10, 11))
    side = np.array([way.heading(q) for q in ms])[k]; C0 = np.array([way.xy(q) for q in ms])[k]; right = ((x.ravel() - C0[:, 0]) * side[:, 1] - (y.ravel() - C0[:, 1]) * side[:, 0] > 0).reshape(x.shape)
    A[(A == ORCHARD)] = MEADOW
    for f, t in COFFEE: A[land & (m >= f) & (m <= t) & (d < 420) & (a > -.75) & ((d > 21) | ~right)] = ORCHARD      # (on the drop side the rows begin past the rail's bank: at its edge they stood as cut blocks)
    ridge = land & (m > 10100) & (m < 20400) & (d < 380); A[ridge & (a > -.35)] = PASTURE; A[ridge & (a <= -.9)] = 1
    A[land & (m > 20700) & (m < 30300) & (d < 340) & (a > -1.15)] = 1; A[land & (m > 6420) & (m < 6980) & (d < 160)] = 1
    A[land & (m > 28420) & (m < 28960) & (d < 200)] = PASTURE; A[(m > 38650) & (d > 5) & (d < 160) & (A == 10)] = MEADOW      # (a clearing in the cloud; the bare lots at the top)
    A[land & (m > 32300) & (z > 3400) & np.isin(A, WOOD + (5, ORCHARD, PASTURE))] = MEADOW
    for s, _, half, deep, _ in SHELVES: near = np.abs(m - s) < half + 22; A[land & near & (d < deep + 22) & (A == ORCHARD)] = MEADOW      # (yards and stalls stand on grass)
    A[np.isin(A, (7, 8)) & (d < 170)] = MEADOW      # (the satellite's bare rock drew cracks over level ground beside the road)
    A[(A == 10) & (d < 90) & (((m > 700) & (m < 10450)) | ((m > 10760) & (m < 18700)) | ((m > 19500) & (m < 38700)))] = MEADOW      # (a mapped farm's yard is grass, not a bare town lot)
    def mine(b):      # a mapped house where one of ours stands (or a bare box beside the falls at km 8.3)
        bx, by = (b[1] - way.L[0][1]) * way.KX, (b[0] - way.L[0][0]) * way.KY; dd, kk = T.query([bx, by]); q = ms[kk]; fx, fy = way.heading(q); cx, cy = way.xy(q); s = 'right' if (bx - cx) * fy - (by - cy) * fx > 0 else 'left'; return dd < 32 and any(abs(q - a) < h and s == z for a, h, z in OURS)
    keep = [b for b in H['buildings'] if not mine(b)]; gone = len(H['buildings']) - len(keep); H['buildings'] = keep
    if (A == was).all() and not gone: print('nothing to change'); return
    body = bytearray(raw[start:]); body[o:o + l] = A.tobytes(); js = json.dumps(H, separators=(',', ':'), ensure_ascii=False).encode(); head = raw[:4] + struct.pack('<I', len(js)) + js; head += b'\0' * ((4 - len(head) % 4) % 4); open(PATH, 'wb').write(gzip.compress(head + bytes(body), 9, mtime=0)); print('houses taken out:', gone, 'cells changed:', int((A != was).sum()), os.path.getsize(PATH) // 1024, 'KB')


if __name__ == '__main__': main()
