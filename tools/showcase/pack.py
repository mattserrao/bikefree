"""Packs the island's grids for the web: heights and shoreline as gzipped 16-bit deltas, light and clouds as grey WebP."""
import sys, gzip, os, numpy as np
from PIL import Image
T, OUT, N = sys.argv[1], 'js/showcase/data', 2048
def put(name, a, lo, hi):
    q = np.round((np.clip(a, lo, hi) - lo) / (hi - lo) * 65535).astype(np.int32)
    d = np.diff(q, axis=1, prepend=0); d[:, 0] = np.diff(q[:, 0], prepend=0); d &= 65535
    raw = np.concatenate([(d >> 8).astype('u1').ravel(), (d & 255).astype('u1').ravel()]).tobytes()
    with open(f'{OUT}/{name}.bin', 'wb') as f: f.write(gzip.compress(raw, 9, mtime=0))
h = np.fromfile(f'{T}/height.f32', 'f4').reshape(N, N); assert np.isfinite(h).all()
put('height', h, -50, 610)
s = np.fromfile(f'{T}/shore.f32', 'f4').reshape(N, N)
import cv2
s = cv2.GaussianBlur(np.clip(s, -300, 300), (0, 0), 3)
put('shore', cv2.resize(s, (512, 512), interpolation=cv2.INTER_AREA), -300, 300)
L = np.fromfile(f'{T}/light.u8', 'u1').reshape(N, N, 4)
Image.fromarray(np.concatenate([L[..., 0], L[..., 1], L[..., 2], (np.clip(np.fromfile(f'{T}/road.f32', 'f4').reshape(N, N) / 40, 0, 1) * 255).astype('u1')])).save(f'{OUT}/light.webp', quality=82, method=6)
if os.path.exists(f'{T}/clouds.u8'):
    c = np.fromfile(f'{T}/clouds.u8', 'u1').reshape(-1, 4096, 4)
    Image.fromarray(np.concatenate([c[..., 0], c[..., 1], c[..., 2]])).save(f'{OUT}/clouds.webp', quality=88, method=6)
print({f: os.path.getsize(f'{OUT}/{f}') // 1024 for f in os.listdir(OUT)}, 'KB')
