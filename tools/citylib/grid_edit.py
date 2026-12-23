"""Change a baked terrain grid (routes/scenes/<id>-terrain.grid.bin.gz) without building it again. [route audit, 23 Dec 2026]
G = Grid(path); G.each(fn): fn(h, lat, lon) → new heights, for the coarse grid and every fine block; G.save(note)."""
import gzip, json, os, struct
import numpy as np


class Grid:
    def __init__(s, path):
        s.path = path; raw = gzip.decompress(open(path, 'rb').read()); n = struct.unpack('<I', raw[4:8])[0]; H = s.H = json.loads(raw[8:8 + n]); start = 8 + n + (4 - (8 + n) % 4) % 4; s.R = H['fine']['block'] + 1; assert H.get('rowDelta')
        def rows(q, w): o, l = H[q]['h']['$bin']; a = np.frombuffer(raw, '<u2', l // 2, start + o).reshape(-1, w); return (np.cumsum(a.astype(np.int64), 1) & 0xffff) * H['scale'] + H['base']
        s.coarse = rows('coarse', H['coarse']['nx']); s.fine = rows('fine', s.R).reshape(-1, s.R, s.R)
    def each(s, fn):
        H, F = s.H, s.H['fine']; la = lambda j: H['north'] - np.minimum(j, F['ny'] - 1) / (F['ny'] - 1) * (H['north'] - H['south']); lo = lambda i: H['west'] + np.minimum(i, F['nx'] - 1) / (F['nx'] - 1) * (H['east'] - H['west'])
        J, I = np.mgrid[0:s.coarse.shape[0], 0:s.coarse.shape[1]] * H['coarse']['step']; s.coarse = fn(s.coarse, la(J), lo(I))
        for k, b in enumerate(F['blocks']): j, i = np.mgrid[0:s.R, 0:s.R]; s.fine[k] = fn(s.fine[k], la(j + b // F['bnx'] * F['block']), lo(i + b % F['bnx'] * F['block']))
    def save(s, note):
        H = s.H; pack = lambda a: np.diff(np.clip(np.round((a - H['base']) / H['scale']), 0, 65535).astype(np.int64), axis=1, prepend=0).astype('<u2').tobytes(); c, d = pack(s.coarse), pack(s.fine.reshape(-1, s.R))
        H['coarse']['h'] = {'$bin': [0, len(c)]}; H['fine']['h'] = {'$bin': [len(c), len(d)]}; H.setdefault('provenance', {}).setdefault('edits', []).append(note); js = json.dumps(H, separators=(',', ':'), ensure_ascii=False).encode(); head = b'BFTG' + struct.pack('<I', len(js)) + js; head += b'\0' * ((4 - len(head) % 4) % 4)
        open(s.path, 'wb').write(gzip.compress(head + c + d, 9, mtime=0)); print(note, os.path.getsize(s.path) // 1024, 'KB')
