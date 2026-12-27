#!/usr/bin/env python3
"""[jebeljais treatment, 26 Dec 2026] The far land south of the summit, as the finish looks at it: the real ridges of the Hajar stand clearer one behind the other, each row higher than the haze before it. From main's own file each time.      python3 tools/jebeljais/far.py"""
import base64, json, math, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hunza.ground import noise
from jebeljais import plan as P, way as W
S = W.S; FILE = 'routes/scenes/jebeljais-far.json'
#        each row: how far off (m), how high its crest stands over the sea, how wide it is
ROWS = ((7600, 1180, 900), (11200, 1330, 1100), (15800, 1480, 1400), (21500, 1640, 1900), (29500, 1840, 2600))


def main():
    F = json.loads(subprocess.check_output(['git', '-C', W.ROOT, 'show', f'd062636:{FILE}'])); n = F['n']; H = np.frombuffer(base64.b64decode(F['h']), '<i2').reshape(n, n).astype(float); la0, lo0 = F['center']; j, i = np.mgrid[0:n, 0:n]; x, y = W.xy(la0 + ((n - 1) / 2 - j) * F['cellM'] / 110540, lo0 + (i - (n - 1) / 2) * F['cellM'] / (111320 * math.cos(math.radians(la0))))
    ex, ey = W.pos(W.END); d = np.hypot(x - ex, y - ey); b = (np.degrees(np.arctan2(x - ex, y - ey)) - P.VIEW + 180) % 360 - 180; k = S(64, 40, np.abs(b)); a = np.radians(b) * d; out = H.copy()
    for q, (r, top, w) in enumerate(ROWS):
        crest = top * (1 + .13 * noise(a, 0 * a, r * .30, 11 + q) + .07 * noise(a, 0 * a, r * .11, 31 + q)); off = np.abs(d + .16 * r * noise(a, 0 * a, r * .5, 51 + q) - r) / w; ridge = crest * (1 - .42 * off ** 1.15) * (1 + .05 * noise(x, y, 1100, 71 + q)); out = np.maximum(out, np.where(off < 1.7, out + (ridge - out) * k, out))
    low = S(80, 300, out) * S(9500, 13000, d); out = out + low * (150 * np.abs(noise(x, y, 2600, 91)) + 90 * noise(x, y, 1100, 92))      # (no valley floor lies flat: in the haze it read as a lake)
    F['h'] = base64.b64encode(np.clip(np.round(out), -500, 9000).astype('<i2').tobytes()).decode(); F['note'] += '; ' + 'tools/jebeljais/far.py'; json.dump(F, open(os.path.join(W.ROOT, FILE), 'w'), separators=(',', ':')); print('raised', int((out - H > 5).sum()), 'cells')


if __name__ == '__main__': main()
