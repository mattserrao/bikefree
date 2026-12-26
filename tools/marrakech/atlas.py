#!/usr/bin/env python3
"""The High Atlas behind Marrakech, larger and nearer than life (the owner, 25 Dec 2026): its crest stands 45 to 60 km off and three degrees high, a grey line in the haze. South of the city the far land is drawn from 1.75 times as far out and
half as high again, so the same peaks stand about twice as high in the sky, white from the shoulders up. Run once after tools/far_terrain_route.py marrakech (see tools/morocco_scenes.py's header).      python3 tools/marrakech/atlas.py"""
import base64, json, os
import numpy as np
from scipy.ndimage import map_coordinates
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); P = os.path.join(ROOT, 'routes/scenes/marrakech-far.json'); NOTE = 'tools/marrakech/atlas.py'
IN, UP, PLAIN = 1.75, 1.36, 560.
ease = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))


def main():
    d = json.load(open(P)); assert NOTE not in d.get('edits', []), 'the far land has it already'
    n = d['n']; H = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']; c = (n - 1) / 2; J, I = np.mgrid[0:n, 0:n]; y, x = (c - J) * d['cellM'], (I - c) * d['cellM']; r = np.hypot(x, y); b = np.degrees(np.arctan2(x, y)) % 360
    # beyond the survey's edge the crest is carried on by mirroring it, so the range has a back
    q = lambda k: map_coordinates(H, [c - y * k / d['cellM'], c + x * k / d['cellM']], order=3, mode='reflect')
    far = q(IN); want = np.where(far > PLAIN, PLAIN + (far - PLAIN) * UP, far); k = ease((b - 84) / 26) * ease((232 - b) / 30) * ease((r - 9000) / 6000); o = H + (np.maximum(want, H * 0 + 300) - H) * k
    base = float(np.floor(o.min())); d['base'] = base; d['h'] = base64.b64encode(np.clip(np.round(o - base), 0, 32767).astype('<i2').tobytes()).decode(); d['snow'] = [2350., 3500.]; d.setdefault('edits', []).append(NOTE); json.dump(d, open(P, 'w'), separators=(',', ':'))
    e = np.degrees(np.arctan2(o - 465 - r * r / 1.27e7 * .87, np.maximum(r, 1))); [print(a, round(float(e[(abs(b - a) < 5) & (r > 3000)].max()), 2)) for a in range(90, 240, 10)]; print('highest', o.max())


if __name__ == '__main__': main()
