"""NYC's Blender kit helpers (Project doc claude/nyc-plan.md; user, 5 Dec 2026): Long Valley's kitlib (vertex-colour
kit "bikefree-scenery-1", three LODs) plus `export_tex`, which also writes a UV per vertex and the atlas the UVs index
(the skyline's baked facades, the Met's wings): the kit's JSON gets "atlas": <path> and per-asset "uv" (uint16, /65535).

    <bpy python> tools/blender/nyc/<script>.py        ($BLENDER_PY, bpy 5.0.1)
"""
import base64, json, math, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
_spec = importlib.util.spec_from_file_location('lv_kitlib', os.path.join(os.path.dirname(HERE), 'longvalley', 'kitlib.py'))
_K = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_K)
globals().update({k: v for k, v in vars(_K).items() if not k.startswith('__')})   # (reset, box, cylinder, lathe, beam, from_pydata, displace, bevel, tint_by, dirt, export…)
ROOT = _K.ROOT


class Tris:
    """A bag of triangles (pure Python, Z up): P positions, N normals, C colours, T uvs (0..1 in the atlas)."""
    def __init__(self):
        self.P, self.N, self.C, self.T = [], [], [], []

    def tri(self, a, b, c, col, uv=None, flat=True, n=None):
        ax, ay, az = a; bx, by, bz = b; cx, cy, cz = c
        ux, uy, uz = bx - ax, by - ay, bz - az; vx, vy, vz = cx - ax, cy - ay, cz - az
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        l = math.sqrt(nx * nx + ny * ny + nz * nz) or 1
        nn = n or (nx / l, ny / l, nz / l)
        for p in (a, b, c): self.P.append(p); self.N.append(nn); self.C.append(col)
        self.T.extend(uv if uv else [(0, 0)] * 3)

    def quad(self, a, b, c, d, col, uv=None):
        """a,b,c,d counter-clockwise seen from outside; uv: 4 (u, v) in the atlas."""
        self.tri(a, b, c, col, [uv[0], uv[1], uv[2]] if uv else None)
        self.tri(a, c, d, col, [uv[0], uv[2], uv[3]] if uv else None)

    def __len__(self): return len(self.P) // 3


def export_tex(path, assets, atlas, scale=20, note='', lods=None):
    """Write a textured kit: assets name → Tris (or [(Tris, ratio)…] for explicit LODs name, name-lod1, …). lods: name →
    [Tris, Tris…] additional LODs. Returns {name: triangles}."""
    out = {'format': 'bikefree-scenery-1', 'positionScale': scale, 'atlas': atlas, 'note': note, 'assets': {}}
    stats = {}
    b64 = lambda b: base64.b64encode(bytes(b)).decode()
    lim = 32767 / scale
    for name, group in assets.items():
        group = group if isinstance(group, list) else [group]
        for k, T in enumerate(group):
            key = name if k == 0 else f'{name}-lod{k}'
            pos = bytearray(); nor = bytearray(); col = bytearray(); uv = bytearray()
            for p, n, c, t in zip(T.P, T.N, T.C, T.T):
                x, y, z = p[0], p[2], -p[1]
                if max(abs(x), abs(y), abs(z)) > lim: raise ValueError(f'{key}: vertex {x:.0f},{y:.0f},{z:.0f} past ±{lim:.0f} m (positionScale {scale})')
                pos += struct.pack('<hhh', round(x * scale), round(y * scale), round(z * scale))
                nor += struct.pack('<bbb', round(n[0] * 127), round(n[2] * 127), round(-n[1] * 127))
                col += bytes(max(0, min(255, round(v * 255))) for v in c)
                uv += struct.pack('<HH', max(0, min(65535, round(t[0] * 65535))), max(0, min(65535, round(t[1] * 65535))))
            out['assets'][key] = {'position': b64(pos), 'normal': b64(nor), 'color': b64(col), 'uv': b64(uv), 'triangles': len(T)}
            stats[key] = len(T)
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    json.dump(out, open(full, 'w'), separators=(',', ':'))
    print(f'  kit {path}: ' + ', '.join(f'{k} {v}' for k, v in stats.items()) + f' tris · {os.path.getsize(full) / 1e6:.2f} MB')
    return stats
