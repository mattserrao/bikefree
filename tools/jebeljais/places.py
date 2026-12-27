"""The places on the way: farms and palm gardens in the wadi, the tower at the gate, the old stone hamlet, lay-bys with a shade, the viewing decks over the bends, the zip line with people flying past, the open top."""
import math
from . import plan as P, way as W


def apply(S, api):
    R, it, END, FIN = api['R'], api['it'], api['END'], api['FIN']; r = lambda a: R.uniform(-a, a)
    run = lambda a, k, m0, m1, s, lat, **o: [it(a, m0 + k / 2 + k * i, s, lat, foot=False, **o) for i in range(int((m1 - m0) / k))]
    folk = lambda m, s, lat, n, spread=6: [it(f'nas{R.randrange(7)}', m + r(spread), s, lat + r(1.2), rot=R.randrange(360)) for _ in range(n)]
    # ---- farms: a house, a wall along the road with a gap at the gate, beds of fodder, water on its way
    for k, (a, b, s, out, _) in enumerate([q for q in P.BENCHES if q[1] < 4950]):
        c = (a + b) / 2; big = b - a > 80; it(f'bayt{k % 3}', c + (12 if big else 0), s, 17.5 if big else 13.5, rot=(4, -5, 0)[k % 3])
        if big: it(f'bayt{(k + 1) % 3}', b - 16, s, 21, rot=-8); run('jidar', 4, a + 8, c - 4, s, 9.4); run('falaj', 4, a + 6, c - 8, s, 7.9, up=.05); [it('barsim', a + 14 + 4.1 * i, s, 13 + 5.6 * j, foot=False, up=.05) for i in range(int((c - a - 20) / 4.1)) for j in range(2)]
        else: run('jidar', 4, a + 4, a + 20, s, 9.4); [it('barsim', b - 8 - 4.1 * i, s, 12, foot=False, up=.05) for i in range(4)]
        folk(c - 2, s, 10.6, 2, 4); it(f'car{k % 5}', b - 8, s, 9.8, face='along', rot=90 + (k % 3) * 6) if k % 2 == 0 else None
    it('birka', 682, 'left', 8.6); it('birka', 4176, 'left', 8.6); it('nar', 2158, 'left', 9.8); it('khaima', 2184, 'left', 14.5); folk(2150, 'left', 9.4, 2, 2); it('car1', 2138, 'left', 11, face='along', rot=80)
    it('khaima', 4894, 'left', 13); it('car3', 4912, 'left', 11, face='along', rot=100); it('saqqar', 1218, 'left', 8.6, rot=14); folk(1212, 'left', 10.5, 2, 3)
    it('burj', 2430, 'right', 15, scale=1.1); it('burj', 4965, 'left', 16)
    # ---- the hamlet on the ochre shelf: stone houses, some fallen in, fields in steps
    a, b, s = P.HAMLET
    for m, l, k, t in ((11186, 14, 0, 6), (11204, 19, 1, -8), (11226, 13, 2, 0), (11242, 20, 0, 12), (11262, 14, 1, 4), (11284, 21, 2, -6), (11300, 13.5, 0, -10)): it(f'hajar{k}', m, s, l, rot=t, scale=1.08)
    run('silsila', 4, 11168, 11220, s, 9.0); run('silsila', 4, 11248, 11312, s, 9.0); [it(f'hasa{i % 3}', 11190 + 9 * i, s, 27 + 3 * (i % 2), scale=.7, up=-.2) for i in range(7)]; it('maiz0', 11236, s, 10); it('maiz2', 11240, s, 11.5); folk(11232, s, 10, 1, 2)
    # ---- one thing to ride to on every plain stretch
    it('khaima', 2262, 'left', 13); it('car1', 2246, 'left', 10.5, face='along', rot=84); [it('barsim', 2284 + 4.1 * i, 'left', 13, foot=False, up=.05) for i in range(3)]
    it('burj', 6792, 'right', 17); it('hajar1', 6826, 'right', 13, rot=6); run('silsila', 4, 6806, 6850, 'right', 9)
    it('hajar0', 10318, 'right', 13, rot=-6); run('silsila', 4, 10296, 10312, 'right', 9.4); run('silsila', 4, 10326, 10346, 'right', 9.4)
    [run('silsila', 4, 11680 + 8 * j, 11800 - 6 * j, 'left', 10 + 6 * j) for j in range(4)]; it('hajar2', 11812, 'left', 13)
    it('lawha', 13310, 'left', 8.4); folk(13304, 'left', 9.4, 3, 5); it('hajar2', 15120, 'left', 13); run('silsila', 4, 15092, 15112, 'left', 9.2)
    it('lawha', 18340, 'right', 8.4); folk(18334, 'right', 9.4, 3, 5); it('burj', 20068, 'left', 17); run('silsila', 4, 20048, 20060, 'left', 9.4)
    it('hajar1', 23262, 'right', 13); run('silsila', 4, 23240, 23256, 'right', 9.2); it('hawai', 25562, 'left', 44); it('car0', 25540, 'left', 9.6, face='along', rot=90); it('saqqar', 26182, 'left', 7.4, rot=10, scale=1.15); folk(26176, 'left', 10, 2, 3)
    it('khaima', 26424, 'left', 11); it('car3', 26412, 'left', 10.5, face='along', rot=84); folk(26428, 'left', 9.4, 2, 3); it('burj', 26622, 'right', 16.5); run('silsila', 4, 26602, 26614, 'right', 9.4); folk(26628, 'right', 9.4, 3, 5)
    # ---- lay-bys
    LAY = [(6160, 'left', 0), (9138, 'left', 1), (10695, 'left', 2), (14605, 'left', 3), (25345, 'right', 4)]
    S['lookouts'] = [{'atM': m, 'side': 'inland' if sd == 'left' else 'right', 'widthM': 13, 'lengthM': 50, 'style': 'asphalt'} for m, sd, _ in LAY] + [{'atM': m, 'side': 'right', 'widthM': 16, 'lengthM': l, 'style': 'asphalt'} for m, l in ((19398, 128), (19632, 104), (25088, 60))]
    S['paving'] = [{'fromM': 0, 'toM': 90, 'reachM': 8.5, 'mesh': False, 'color': '#a99c86', 'pattern': 'plain', 'town': False}, {'fromM': FIN - 60, 'toM': END, 'reachM': 20, 'mesh': False, 'color': '#8f8674', 'pattern': 'plain', 'town': False}]
    for m, s, k in LAY: it('mizalla', m + 6, s, 12.5); it(f'car{k % 5}', m - 9, s, 10, face='along', rot=90); it(f'car{(k + 2) % 5}', m - 13.5, s, 10, face='along', rot=90); folk(m + 4, s, 11, 3, 5)
    it('nar', 14620, 'left', 10.5)
    # ---- the viewing decks: cars before them, the terrace over the drop, coffee, people along the rail
    c = 19510; it('deck', c, 'right', 7.4, y=round(W.ele(c) + .14, 2)); it('kushk', c + 28, 'left', 10.5, rot=-4); it('mizalla', c - 98, 'right', 17)
    for i, m in enumerate((*range(19338, 19460, 4), *range(19584, 19682, 4))):
        if i % 7 != 5: it(f'car{(i * 3 + i // 4) % 5}', m, 'right', 14.5 + .2 * r(1), face='along', rot=90 + r(3))
    y = W.ele(c) + .21
    for i in range(26): x = -20 + 40 * (i + .5) / 26 + r(.5); it(f'nas{i % 7}', c + x, 'right', 7.4 + (20.0 if abs(x) > 6 else 29.4 if abs(x) < 4 else 20.4) + r(.3), y=round(y, 2), face='away', rot=r(25))
    for i in range(12): it(f'nas{(i * 5) % 7}', c - 18 + 3.2 * i, 'right', 11 + (i * 7) % 8, y=round(y, 2), rot=R.randrange(360))
    # ---- the zip line
    S['zipLine'] = [{'path': [[*W.ll7(x, y_), round(z, 2)] for x, y_, z in P.zipline(61)], 'apartM': 4.4, 'count': 30, 'mps': 23, 'scale': 2.6, 'fromM': 15600, 'toM': 25500, 'suits': ['#e2402c', '#f2b32a', '#2f7fc4', '#f2efe6', '#e8702a', '#2f9a72']}]
    m, l = P.TOWER; it('qafza', m, 'right', l - 11.5, y=round(W.ele(m), 2)); [it(f'car{i}', 25074 + 4.2 * i, 'right', 9.4, face='along', rot=90) for i in range(3)]; folk(25064, 'right', 9.2, 3, 3); folk(25068, 'right', 13, 3, 3)
    m, l = P.LAND; Z = P.zipline(121); x, y_, z = Z[-1]; x0, y0, _ = Z[-6]; it('hubut', m, 'right', l, ll=W.ll7(x, y_), yaw=round((90 - math.degrees(math.atan2(x0 - x, y0 - y_))) % 360 * -1 % 360 + 0, 1), y=round(z - 6.6, 2)); folk(16756, 'right', 9.4, 4, 6); it('car0', 16726, 'right', 9.6, face='along', rot=90); it('car4', 16730.5, 'right', 9.6, face='along', rot=90)
    # ---- camels on the shelf over the view, their keeper, a trough
    [it(f'jamal{k}', m_, 'right', l_, rot=t_) for m_, l_, k, t_ in ((17896, 10.5, 0, 12), (17905, 16, 1, -30), (17913, 10.2, 2, 160), (17921, 15.5, 0, 20), (17929, 10.5, 1, -14), (17938, 14, 2, 190))]; it('nas1', 17902, 'right', 8.6); it('nas0', 17940, 'right', 9); it('khaima', 17952, 'right', 15)
    # ---- the top
    ex, ey = W.pos(W.END); hd = math.radians(W.head(W.END - 3)); past = lambda a, d, lat, turn=0, **o: it(a, W.END, 'left', 40, ll=W.ll7(ex + d * math.sin(hd) + lat * math.cos(hd), ey + d * math.cos(hd) - lat * math.sin(hd)), yaw=round(-math.degrees(hd) + turn, 1), **o)      # (beyond the line: metres on, metres right)
    past('kushk', 22, -13, 90); past('mizalla', 36, -15, 90); it('saqqar', END - 74, 'left', 14); past('nar', 10, -15); [past(f'car{i % 5}', 48 + 4.2 * i, -9.5, 90) for i in range(7)]
    # and its rim, where the view goes out: a low wall to lean on, people, a tent and a coffee fire
    rim = lambda a, br, d, turn=0, **o: it(a, W.END, 'right', 40, ll=W.ll7(ex + d * math.sin(math.radians(br)), ey + d * math.cos(math.radians(br))), yaw=round(-br + turn, 1), **o)
    for i in range(34): rim('silsila', 172 + 2.72 * i, 84, foot=False)
    for br, a_, d, t in ((189, 'nas3', 82.6, 0), (196, 'nas0', 82.6, 20), (198, 'nas2', 82.6, -10), (205, 'nas4', 82.4, 0), (210.6, 'nas5', 82.6, 0), (212, 'nas3', 82.4, 6), (219.8, 'nas4', 82.4, -8), (221.4, 'nas1', 82.6, 0), (227, 'nas1', 82.6, 8), (229, 'nas6', 82.4, 0), (236, 'nas3', 82.4, 10), (244, 'nas0', 82.6, -20)): rim(a_, br, d, t)
    rim('khaima', 160, 60, 200); rim('nar', 166, 56, 170); rim('saqqar', 201, 80, 150, scale=1.1)
    # what stands on a car park stands on its asphalt, a tenth over the road's own height, and leans with it
    for q in S['roadKit']['items']:
        if 'y' in q or 'll' in q: continue
        if any(q['side'] == ('left' if p['side'] == 'inland' else 'right') and abs(q['atM'] - p['atM']) < p['lengthM'] / 2 + 1 and q['lat'] < 3.5 + p['widthM'] for p in S['lookouts']):
            m = q['atM']; k = (W.ele(min(END, m + 5)) - W.ele(m - 5)) / 10; q['y'] = round(W.ele(m) + .1, 2)
            if q.get('face') == 'along': q['lean'] = round(k, 4)
            elif q['asset'] in ('nar', 'khaima', 'mizalla'): q['lean'] = round(k if q['side'] == 'right' else -k, 4)
