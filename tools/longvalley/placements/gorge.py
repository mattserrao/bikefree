"""Long Valley — the gorge's placements (7 Dec 2026, pass 2; route B Tour des Gorges). Built by
js/world/toolbox/landmarks/longvalley/gorge.js (lv_gorge): la Brumette's boulders and small falls, reeds round the
Étang des Gorges, the mill's wheel, cows on the valley floor. The mill and the hut are buildings (world.py)."""
import math


def _h(n):
    x = math.sin(n * 127.1 + 311.7) * 43758.5453
    return x - math.floor(x)


def placements(road, ll, offset_line, LY):
    S = LY.BRUMETTE
    stream = [ll(x, y) + [round(z, 1)] for x, y, z in S]
    falls = [ll(S[i][0], S[i][1]) for i in (len(S) // 6, len(S) // 3, len(S) * 3 // 4)]
    T = LY.ETANG
    cows = []
    for k, f in enumerate((0.12, 0.2, 0.45, 0.62, 0.8)):
        i = int(f * (len(S) - 1)); x, y, _ = S[i]; x2, y2, _ = S[min(len(S) - 1, i + 1)]
        dx, dy = x2 - x, y2 - y; L = math.hypot(dx, dy) or 1; side = 1 if k % 2 else -1
        cows.append(ll(x - dy / L * 18 * side, y + dx / L * 18 * side) + [6 + int(4 * _h(k))])
    wx, wy, wa = LY.GORGE_WHEEL
    return [{'label': 'Gorges de la Brumette', 'model': 'lv_gorge', 'center': ll(*T['c']), 'stream': stream, 'falls': falls,
             'tarn': ll(*T['c']) + [T['a'], T['b'], round(T['ang'], 3), T['level']], 'cows': cows, 'wheel': ll(wx, wy) + [round(wa, 3)], 'mill': ll(*LY.GORGE_MILL[:2]) + [round(LY.GORGE_MILL[2], 3)], 'hut': ll(*LY.GORGE_HUT[:2]) + [round(LY.GORGE_HUT[2], 3)]}]
