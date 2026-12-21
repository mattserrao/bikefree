"""Where to stand to see placed models: prints strip.mjs --at arguments (metre@turn) for the models that match. [route QC, 20 Dec 2026]
    python3 tools/qc/look_at.py km18 as_restaurante as_galpon [--back 25] [--km 16.3 16.9] [--max 8]
    node tools/polish/strip.mjs km18 out.jpg --at "$(python3 tools/qc/look_at.py km18 as_galpon)" --w 800 --cols 2
The camera stands on the road `--back` metres before the model's nearest metre and turns to face it."""
import json, math, os, subprocess, sys, tempfile
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d
back = float(opt('--back', 25)); mx = int(opt('--max', 8)); km = [float(x) * 1000 for x in a[a.index('--km') + 1:a.index('--km') + 3]] if '--km' in a else None
skip = {opt(k, None) for k in ('--back', '--max')} | (set(a[a.index('--km') + 1:a.index('--km') + 3]) if '--km' in a else set())
rid, names = a[0], [x for x in a[1:] if not x.startswith('--') and x not in skip]
tmp = os.path.join(tempfile.mkdtemp(), 'w.json'); subprocess.run(['node', os.path.join(ROOT, 'tools/polish/world.mjs'), rid, tmp], check=True, capture_output=True)
W = json.load(open(tmp)); P = np.array(W['pts'])[:, :2]; D = np.array(W['dist']); out = []
for g in W['PL']:
    if 'x' not in g or (names and not any(g['asset'].startswith(n) for n in names)): continue
    k = int(np.hypot(P[:, 0] - g['x'], P[:, 1] - g['z']).argmin()); m = D[k]
    if km and not (km[0] <= m <= km[1]): continue
    j = int(np.abs(D - max(0, m - back)).argmin()); f = P[min(j + 1, len(P) - 1)] - P[j]; f = f / (np.linalg.norm(f) or 1); t = np.array([g['x'], g['z']]) - P[j]; t = t / (np.linalg.norm(t) or 1)
    turn = math.degrees(math.atan2(f[1] * t[0] - f[0] * t[1], f[0] * t[0] + f[1] * t[1])); out.append(f'{D[j]:.0f}@{turn:.0f}')
print(','.join(out[:mx]))
