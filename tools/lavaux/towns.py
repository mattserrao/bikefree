"""[lavaux treatment, 24 Dec 2026] The towns: Montreux and Vevey as streets closed with houses, opening on quays where the lake comes up to the balustrade; La Tour-de-Peilz, Saint-Saphorin, Cully, Lutry and Ouchy smaller; pavements and
gardens between them. Houses: tools/blender/town/town_leman.py (old-town.js "oldTown")."""
import math
from lavaux import QUAYS
from old_town import cut, old_town

HOTELS = ['palacelac', 'pensionlac', 'cafelac', 'epoquelac', 'pensionlac', 'cafelac', 'epoquelac', 'arcadelac', 'bourgeoislac']
OLD = ['etroitelac', 'bourgeoislac', 'epicerielac', 'arcadelac', 'cafelac', 'etroitelac', 'epoquelac', 'epicerielac']
WINE = ['vigneronlac', 'caveaulac', 'etroitelac', 'epicerielac', 'bourgeoislac', 'vigneronlac', 'jardinlac']
# from, to, which sides, the houses, the pavement (m)
CLOSED = [
    (2190, 2770, ('left', 'right'), HOTELS, 3.6),       # Montreux: the Grand-Rue
    (2770, 3150, ('right',), HOTELS, 4.2),              # the market hall's square, open to the lake
    (3150, 3370, ('left', 'right'), HOTELS, 3.6),
    (3370, 4030, ('right',), HOTELS, 4.2),              # the quay of flowers
    (8060, 8470, ('left', 'right'), OLD, 2.4),          # La Tour-de-Peilz
    (8960, 9890, ('left', 'right'), OLD, 2.4),          # Vevey: the old town
    (9890, 10460, ('right',), OLD, 4.2),                # the market square and the quay
    (10460, 10690, ('left', 'right'), OLD, 2.6),
    (13985, 14060, ('right',), WINE, 1.6), (14060, 14190, ('left', 'right'), WINE, 1.6), (14190, 14330, ('right',), WINE, 1.6),      # Saint-Saphorin
    (19770, 20230, ('left', 'right'), WINE, 1.8),       # Cully
    (23640, 24190, ('left', 'right'), OLD + WINE[:2], 2.2),      # Lutry
    (28040, 28650, ('right',), HOTELS, 4.2),            # Ouchy
]
WALLS = ['#f3ecdc', '#f0dfb4', '#ecc9b8', '#e4e2da', '#f6f0e4', '#e9d2a0', '#d9dfdc', '#f1d9c6', '#efe6cf', '#cfd9d2']      # cream, straw, rose, pearl
TRIMS = [['#2f6b4a', '#e0a93a'], ['#6f8a94', '#f0ead8'], ['#7a3a2c', '#c9412e'], ['#4a6f8c', '#e3b23c'], ['#5d7a5c', '#d86a3a'], ['#8a8f8c', '#2f6f9a']]
WALK = [(1500, 2190, 2.6, 2.6), (4030, 5080, 2.6, 2.4), (5080, 5480, 0, 2.4), (5480, 6420, 2.4, 2.4), (6420, 6840, 0, 2.4), (6840, 8060, 2.4, 2.4), (8470, 8960, 2.6, 2.4), (10690, 11230, 2.2, 2.2), (19600, 19770, 2.2, 2.2), (20230, 20350, 2.2, 2.2), (23540, 23640, 2.2, 2.2), (24190, 24420, 2.2, 2.6), (24420, 24760, 0, 2.4), (24760, 26340, 2.2, 2.6), (26340, 26740, 0, 2.4), (26740, 27930, 2.2, 2.6), (27930, 28040, 0, 2.6)]      # pavements where the villas are: left, right
VILLAS = ['villalac', 'manoirlac', 'pavillonlac', 'bourgeoislac', 'villalac', 'pavillonlac', 'manoirlac', 'vigneronlac']
ONE = [a for a, b, l, r in WALK if not l]      # (quays with villas across the road)
_V, _C, _P, _B, _T, _M = 'vigneronlac', 'caveaulac', 'pavillonlac', 'bourgeoislac', 'villalac', 'manoirlac'
COUNTRY = [(m, 'left', n, f) for m, n, f in ((905, _T, 12), (958, _P, 14), (1010, _M, 12), (1245, _B, 11), (1288, _T, 13), (11270, _V, 10), (11545, _B, 11), (11900, _V, 10), (11945, _C, 10), (12050, _P, 13), (12420, _V, 10), (12462, _B, 11), (12820, _T, 13), (13020, _V, 10), (13056, _C, 10), (13840, _V, 9), (13880, _P, 11), (15200, _P, 13), (17420, _V, 10), (17462, _C, 10), (17880, _T, 13), (18870, _V, 10), (18912, _C, 10), (18960, _B, 11), (19290, _P, 13), (19540, _V, 9), (20560, _T, 13), (21310, _V, 10), (21352, _C, 10), (21560, _P, 13), (23035, _V, 10), (23078, _C, 10), (23246, _P, 12))] + \
    [(m, 'right', n, f) for m, n, f in ((640, _P, 13), (1130, _T, 13), (1192, _M, 12), (1340, _B, 11), (1396, _T, 12), (12690, _V, 9), (17660, _C, 9), (21800, _V, 9))]      # along the lake and in the vines: where there is ground for a house
EVENTS = [(4560, 'left', 'pergola', 12.0), (5900, 'left', 'gloriette', 13.5), (7300, 'right', 'orangerie', 15.0), (7760, 'left', 'pergola', 12.0), (25150, 'left', 'gloriette', 13.5), (25900, 'right', 'orangerie', 15.0), (27300, 'left', 'gloriette', 13.5), (27620, 'right', 'pergola', 12.0)]      # one thing of its own in every garden stretch, behind a low balustrade: metre, side, model, how far off
CHARACTER = [(1500, 2190, ('platane1', 'platane0'), 'haie', 46), (4030, 5080, ('platane0', 'platane1'), 'grille', 46), (5080, 6420, ('pinodom0', 'cipresso0'), 'mur', 30), (6420, 8060, ('tilleul0',), 'haie', 32), (8470, 8960, ('marronnier0',), 'grille', 34), (10690, 11230, ('platane0', 'platane1'), 'haie', 42), (19600, 20350, ('tilleul0',), 'mur', 34), (23540, 24760, ('platane1', 'platane0'), 'grille', 42), (24760, 25540, ('cipresso0', 'pinodom0'), 'mur', 26), (25540, 26740, ('marronnier0',), 'haie', 34), (26740, 28040, ('pinodom0', 'pinodom1'), 'blanche', 36)]      # each stretch its own trees and garden edge: from, to, trees, edge, metres from tree to tree
def villas():
    """one by one in their gardens between the towns: (from, to, side, model, how far the front stands from the road)"""
    out = []; W = {'villalac': 13, 'manoirlac': 14.4, 'pavillonlac': 11.6, 'bourgeoislac': 9.4, 'vigneronlac': 9.6}
    for a, b, *_ in WALK:
        for sd, off in (('left', 0), ('right', 17)):
            if sd == 'left' and not _[0]: continue
            m = a + 14 + off; k = int(a) % 5 + (sd == 'right') * 3
            while m < b - 20:
                n = VILLAS[k % 8]
                e = next((q for q in EVENTS if q[1] == sd and q[0] - 27 < m + W[n] and m < q[0] + 20), None)
                if e: m = e[0] + 20.5; continue
                h = math.sin(m * 12.9898 + (sd == 'left') * 78.2) * 43758.5; h -= math.floor(h); out.append((round(m, 1), round(m + W[n] * 1.02, 1), sd, n, round(12.5 + 6 * h, 1))); m += W[n] + 11 + 22 * h; k += 1 + (h > .6)
    W['caveaulac'] = 7.4; return out + [(float(m), round(m + W[n] * 1.02, 1), sd, n, float(f)) for m, sd, n, f in COUNTRY]


def apply(S, api):
    END = api['END']; closed = [(a, min(b, END), names, {'sides': list(sides), 'walkM': w, 'pave': False}) for a, b, sides, names, w in CLOSED]
    old_town(S, closed, region='it', kit='lm', walls=WALLS, trims=TRIMS, wear=.02, under={'color': '#e6dcc8', 'surface': 0}, seed=12, sun=(0, 0), baked='', colours={}, light=False, strings=False, tone=1.1, lines=True, busy=[], thinShadow=True, reachM=900, weeds=False, bounce=.3)
    S['oldTown']['strings'] = [[2230, 2750, 30], [9020, 9860, 28], [14070, 14180, 24], [19800, 20200, 26], [23680, 24160, 26]]
    S['oldTown']['stretches'] += [{'fromM': a, 'toM': b, 'roadM': 3.5, 'walkM': round(f - 3.5, 1), 'slabs': False, 'pave': False, 'sides': [sd], 'houses': [n], 'clearM': 9, **({} if any(p - 4 < a < q + 4 for p, q, *_ in WALK) else {'kerb': False})} for a, b, sd, n, f in villas()]      # (kerb False: no town ground round a lone house, js/engine/shoulder.js)
    # pavements, the quays' promenades: laid by the avenue module, from the same kerb
    av = [{'fromM': a, 'toM': b, 'left': 3.5, 'right': 3.5, 'walkL': l, 'walkR': r, 'beyondL': 'lawn', 'beyondR': 'lawn'} for a, b, l, r in WALK if l]
    cuts = sorted({m for q in (*CLOSED, *QUAYS) for m in q[:2]})
    for a, b in zip(cuts, cuts[1:]):
        m = (a + b) / 2; Q = next((q for q in QUAYS if q[0] < m < q[1]), None); C = {sd: q for q in CLOSED if q[0] < m < q[1] for sd in q[2]}
        if Q or C: av.append({'fromM': a, 'toM': min(b, END), 'left': 3.5, 'right': 3.5, 'walkL': round(Q[2] - 3.8, 1) if Q else round(C['left'][4] + .5, 1) if 'left' in C else 0, 'walkR': round(C['right'][4] + .5, 1) if 'right' in C else 2.4 if Q and Q[0] in ONE else 0, 'beyondL': 'none', 'beyondR': 'lawn' if Q and Q[0] in ONE else 'none'})
    S['avenue'] = {'smooth': 1, 'chunkM': 640, 'openEnd': 1, 'asphalt': '#7d7a74', 'walk': '#bdb3a0', 'kerb': '#c9c2b2', 'stone': '#b5aa96', 'lawn': '#5c7a34', 'junctions': [], 'crossings': [2300, 2790, 3140, 3700, 5100, 8240, 9100, 9480, 9870, 10200, 19990, 23900, 28100, 28420], 'streets': [], 'stops': [0, END], 'stretches': sorted(av, key=lambda q: q['fromM'])}
    S['andenes']['zones'] = []; S['paving'] = []; S['streetFurniture'] = False
    # every other house: the map's own outlines in clean plaster under brown tiles (kinds-leman.js), in place of the mountain set that had left one model standing everywhere
    for k in ('homes', 'buildingKit', 'frontRow', 'buildings'): S.pop(k, None)
    S['cityBlocks'] = {'seat': True, 'fine': True, 'live': True, 'dusk': .55, 'streetLight': 1, 'litK': 1.1, 'treeLight': .5, 'nightGlow': .3, 'lightCellM': 4.5, 'roadFill': {'min': .2, 'r': 11, 'color': '#ffc995'}, 'reliefM': 24, 'chunkM': 480, 'reachM': 900, 'sky': {'top': '#4a78b8', 'horizon': '#ffd2a0'}, 'otherwise': 'ch-villa',
                       'zones': [{'fromM': a, 'toM': b, 'kind': k} for a, b, k in ((1900, 4100, 'ch-quay'), (8000, 8500, 'ch-old'), (8900, 10800, 'ch-old'), (13700, 14600, 'ch-wine'), (14600, 19600, 'ch-wine'), (19600, 20500, 'ch-old'), (20500, 23500, 'ch-wine'), (23500, 24400, 'ch-old'), (27700, END, 'ch-quay'))]}
    keep = lambda p: not (p['asset'] in ('al_quai', 'al_palme', 'al_lampe', 'al_palace', 'al_bil', 'al_bilb', 'al_benk', 'al_stand', 'al_brunnen') and 'atM' in p)
    S['place'] = [p for p in S['place'] if keep(p)]
    S['mountainRoad']['guardwalls'] = [{**g, 'fromM': a, 'toM': b} for g in S['mountainRoad']['guardwalls'] for a, b in cut(g['fromM'], g['toM'], [(0, 340), (1500, 11230), (23600, END)])]      # (none before Chillon: the castle stands behind it)
