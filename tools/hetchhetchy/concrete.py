#!/usr/bin/env python3
"""O'Shaughnessy Dam as a hundred winters left it: the model of tools/build_dam_assets.py (models/scenery/dams.json) in grey concrete, darker where rain runs down from the rail, lichen on what lies flat, lifts of the pour just to be told apart.
  python3 tools/hetchhetchy/concrete.py      → models/scenery/dam-oshaughnessy-worn.json"""
import base64, json, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); rd = lambda s, t: np.frombuffer(base64.b64decode(s), t).reshape(-1, 3)
if __name__ == '__main__':
    D = json.load(open(os.path.join(ROOT, 'models/scenery/dams.json'))); a = D['assets']['dam-oshaughnessy']; P = rd(a['position'], '<i2') / D['positionScale']; N = rd(a['normal'], 'i1') / 127; C = rd(a['color'], 'u1').astype(float); x, y, z = P.T
    lamp = (C.max(1) < 90) | ((C[:, 0] - C[:, 2]) > 40); n = lambda u, s: np.sin(u * 1.7 + s) * .5 + np.sin(u * 4.1 + s * 2.3) * .3 + np.sin(u * 9.7 + s * .7) * .2; K = C * np.array([.43, .45, .462]); run = np.clip(n(x * .9, 1.) * 1.4 - .25, 0, 1) * (np.abs(N[:, 1]) < .5); fade = np.where(y > -.2, .55 + .45 * np.clip(1 - y, 0, 1), np.exp(y / 26) * .8 + .15)
    K *= (1 - .42 * run * fade)[:, None]; K *= (1 + .05 * n(x * .37, 4.) + .04 * n(y * .8 + x * .05, 2.))[:, None]; flat = (N[:, 1] > .6) & (y > .2); K[flat] = K[flat] * .86 + np.array([104, 104, 84]) * .14; K = np.where(lamp[:, None], C, K)
    a['color'] = base64.b64encode(np.clip(np.round(K), 0, 255).astype('u1').tobytes()).decode(); D['note'] = 'O’Shaughnessy Dam, weathered: tools/hetchhetchy/concrete.py'; p = os.path.join(ROOT, 'models/scenery/dam-oshaughnessy-worn.json'); json.dump(D, open(p, 'w'), separators=(',', ':')); print(os.path.getsize(p) // 1024, 'KB')
