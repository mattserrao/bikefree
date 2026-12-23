"""[hanoi treatment, 23 Dec 2026] Hanoi: the road part. One carriageway from kerb to kerb, still wet from the afternoon's shower, so it holds the lamps and the lanterns; pavements to the houses' feet; every street that leaves it."""
import json, os
from hanoi import GUOM, TRUC, TAY
from old_town import cut

# from, to, kerb left, pavement left, beyond left, kerb right, pavement right, beyond right      ("beyond" lies level 22 m out: stone, or none where a lake or a garden is)
ST = [
    (0, 250, 5.0, 7.0, 'none', 5.0, 9.0, 'stone'),                # Hoàn Kiếm: the lake on the left
    (250, 330, 5.0, 3.6, 'stone', 5.0, 3.6, 'stone'),
    (330, 1250, 3.8, 3.4, 'stone', 3.8, 3.4, 'stone'),            # Hàng Đào, Hàng Ngang, Hàng Đường, Đồng Xuân
    (1250, 2090, 4.2, 3.6, 'stone', 4.2, 3.6, 'stone'),
    (2090, 2560, 4.0, 3.2, 'stone', 3.6, 1.7, 'none'),            # along Trúc Bạch
    (2560, 2650, 4.6, 7.5, 'none', 4.6, 4.6, 'none'),             # Thanh Niên, a lake to each side
    (2650, 3310, 4.6, 12.5, 'none', 4.6, 4.6, 'none'),            # its promenade on West Lake's side
    (3310, 3440, 4.6, 7.5, 'none', 4.6, 4.6, 'none'),
    (3440, 6000, 4.6, 3.2, 'stone', 4.6, 2.8, 'stone'),           # Nghi Tàm, under the dyke
    (6000, 6835, 4.6, 3.2, 'none', 4.6, 2.8, 'none'),             # Âu Cơ, the flower gardens
    (6835, 7950, 4.6, 3.2, 'stone', 4.6, 2.8, 'none'),
    (7950, 8960, 4.6, 3.8, 'stone', 4.6, 3.8, 'stone'),           # Lạc Long Quân
    (8960, 9800, 4.6, 3.8, 'stone', 4.6, 3.8, 'none'),            # Nhật Tân, the peach gardens on the right
    (9800, 11000, 4.6, 3.8, 'stone', 4.6, 3.8, 'stone'),
    (11000, 12080, 3.6, 2.2, 'stone', 3.6, 2.2, 'stone'),         # the lanes to the shore
    (12080, 15840, 3.6, 1.5, 'none', 3.6, 2.6, 'stone'),          # the shore of West Lake
    (15840, 16020, 4.2, 3.0, 'none', 4.2, 3.4, 'stone'),
    (16020, 16392, 3.5, 0, 'none', 3.5, 0, 'none'),               # the same street as 2240–2650, the other way: its kerbs are laid there
    (16392, 16840, 4.2, 3.4, 'stone', 4.2, 3.4, 'stone'),
    (16840, 17075, 5.0, 5.6, 'stone', 5.0, 5.6, 'stone'),         # Phan Đình Phùng, under its trees
    (17075, 17244, 5.0, 5.6, 'stone', 5.0, 30, 'stone'),          # the citadel's forecourt
    (17244, 17680, 5.0, 5.6, 'stone', 5.0, 5.6, 'stone'),
    (17680, 18990, 3.8, 3.4, 'stone', 3.8, 3.4, 'stone'),         # the old quarter again
    (18990, 19260, 5.0, 4.0, 'stone', 5.0, 4.0, 'stone'),
]
SKIP = {18.7, 304.8, 3247.9, 3406.4, 3477.3, 8313.2, 9901.8, 15876.1, 17927.3, 8365.5, 8391.5}      # (a street's other end, or one that runs beside the lap)


TWICE = [(490, 544), (15770, 15846), (15902, 15982), (16010, 16440), (18574, 18626)]      # where the lap meets itself: nothing stands there
CROSS = [(509.2, 513.0, 518.8, 520.9), (18595.7, 18597.9, 18603.6, 18605.9)]      # (the two streets of the old quarter that are ridden across, 74° to each other: where its right or left kerb meets the other's, and where each goes on)


def corners():
    out = []
    for q in ST:
        a, b, l, wl, bl, r, wr, br = q; hit = next((c for c in CROSS if a < c[0] and c[3] < b), None)
        if not hit: out.append(q); continue
        first = 'R' if hit[0] < 600 else 'L'; side = {'R': (3.55, wl + .25, bl, 3.5, 0, 'none'), 'L': (3.5, 0, 'none', 3.55, wr + .25, br)}      # (the side named has stopped already, or not begun)
        out += [(a, hit[0], *q[2:]), (hit[0], hit[1], *side[first]), (hit[2], hit[3], *side['L' if first == 'R' else 'R']), (hit[3], b, *q[2:])]
    return out


def at(s): return next(q for q in ST if q[0] <= s < q[1])


def apply(S, api):
    END = api['END']; T = S['terrainBuild']
    T.update(mapLakes=True, minLakeHa=1, lakeClearM=21, mapLakeLevels={'Hồ Hoàn Kiếm': GUOM, 'Hồ Trúc Bạch': TRUC, 'Hồ Tây': TAY})      # (the city's lakes lie in a rough field of radar heights: laid whole from the map)
    S['road'].update(one=1, summer=1, wear=.98, damp=.5, surface='fresh', markings='fr', zones=[{'fromM': 0, 'toM': END, 'surface': 'fresh', 'tone': 1.1, 'warm': 0, 'edges': False, 'centre': 0}])
    seen, streets = [], []
    for q in json.load(open(os.path.join(api['ROOT'], 'tools/hanoi/junctions.json'))):
        s, sd = q['s'], q['side']
        if s in SKIP or s < 24 or s > END - 60 or any(a[1] == sd and abs(a[0] - s) < 16 for a in seen): continue
        if sd < 0 and (s < 250 or 12080 < s < 16240 or 2560 < s < 3440) or sd > 0 and 2090 < s < 3440: continue      # (water there)
        if any(a - 14 < s < b + 14 for a, b in TWICE if b - a > 100 or b - a < 40): continue
        seen.append((s, sd)); streets.append({'s': s, 'side': sd, 'name': q['name'], 'hw': min(q['hw'], 5.2), 'L': q['L'], 'way': q['way'], 'cars': 0, **({'one': 1} if q['one'] else {})})
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'chunkM': 640, 'asphalt': '#77756f', 'walk': '#a49a8c', 'kerb': '#b8b0a2', 'stone': '#9f9486', 'junctions': [], 'crossings': [330, 853, 1250, 1952, 2540, 3440, 8365, 9880, 10854, 11874, 16838, 17254, 17795, 18194, 18525], 'streets': streets,
                   'stretches': [{'fromM': a, 'toM': min(b, END), 'left': l, 'walkL': wl, 'beyondL': bl, 'right': r, 'walkR': wr, 'beyondR': br} for a0, b0, l, wl, bl, r, wr, br in corners() if wl or wr for a, b in [(a0, min(b0, END))]], 'stops': [16392, *(m for q in CROSS for m in q)],
                   'lines': [{'fromM': a, 'toM': b, 'lat': 0, 'on': 3, 'every': 12, 'w': .12} for a, b in ((1260, 2080), (2570, 11000), (16440, 17670))]}
    S['andenes']['zones'] = []; S['paving'] = []; S['streetFurniture'] = False; S['roadStub'] = {'lengthM': 4, 'markings': 'it'}; S.pop('poles', None); S['verge'].update(poles=[], posts=[])
    S['groundMesh'] = {'fineCells': 32, 'fineRoad': True, 'easeM': [8, 18]}
