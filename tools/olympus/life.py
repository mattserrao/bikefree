"""Who is about: townspeople, the feast, pilgrims at the shrines, a crowd in white at the gods' gate; birds. Then the kit is handed to the scene."""
from olympus import plan, way as W


def apply(S, api):
    G = api['G']; FIN = api['FIN']; look = {'kids': 0, 'packs': 0, 'caps': 0, 'jackets': 0, 'hoodies': 0}; P = []
    def folk(m, side, lat, along, n, pose='talk', face='road', kids=.12, **o): P.append({'atM': m, 'side': side, 'lat': lat, 'alongM': along, 'count': n, 'pose': pose, 'face': face, 'kids': kids, 'look': look, **o})
    for m, sd, n, p in ((14, 'left', 7, 'cheer'), (30, 'right', 8, 'cheer'), (62, 'left', 6, 'talk'), (66, 'right', 7, 'cheer'), (112, 'left', 8, 'cheer'), (120, 'right', 6, 'talk'), (170, 'left', 7, 'cheer'), (200, 'right', 6, 'talk'), (232, 'right', 5, 'talk'), (262, 'left', 6, 'cheer'), (300, 'right', 6, 'talk'), (345, 'left', 7, 'cheer'), (398, 'right', 6, 'talk'), (450, 'left', 7, 'cheer'), (505, 'right', 9, 'cheer'), (550, 'left', 5, 'talk'), (662, 'right', 6, 'cheer'), (690, 'left', 6, 'cheer')): folk(m, sd, [5.3, 6.6], 9, n, p)
    folk(1540, 'left', [6, 9], 12, 8, 'cheer'); folk(1545, 'right', [6, 9], 12, 7, 'cheer')
    F = 2330; [folk(F + d, 'right', [l - 1.35, l + 1.35], 3.6, 9, 'sit', 'around', .1, seatM=.47) for d, l in ((-13, 19), (2, 21), (17, 19))]; folk(F, 'right', [7, 12], 20, 16, 'cheer'); folk(F + 4, 'right', [34, 40], 10, 8, 'talk', 'around')
    for m, sd in ((1850, 'left'), (2090, 'right'), (2610, 'left'), (2820, 'right')): folk(m + 5, sd, [6.3, 7.4], 5, 4, 'cheer')
    folk(5010, 'right', [12, 17], 9, 9, 'talk', 'around'); folk(5000, 'right', [6, 8], 12, 6, 'cheer'); folk(3060, 'left', [6.5, 9], 8, 6, 'cheer'); folk(5240, 'left', [6.5, 8], 7, 4, 'talk', 'away'); folk(6900, 'left', [6.5, 8], 7, 4, 'cheer'); folk(7300, 'left', [6.5, 9], 7, 5, 'talk')
    folk(8330, 'left', [6.4, 8.5], 9, 6, 'talk'); folk(13800, 'right', [6.3, 8.5], 12, 9, 'cheer'); folk(15770, 'left', [7, 16], 16, 12, 'cheer'); folk(17800, 'right', [6.2, 8], 12, 9, 'cheer'); folk(17800, 'left', [6.2, 8], 12, 9, 'cheer')
    white = {**look, 'shirts': ['#f4eee0', '#efe6d2', '#f6f1e6', '#e9dcc0']}
    for m in range(18200, 20500, 460): folk(m, ('left', 'right')[m // 460 % 2], [6.2, 7.4], 7, 5, 'cheer', kids=0)
    for m in range(20620, FIN - 14, 31): [folk(m, sd, [6.0, 8.6], 11, 9, 'cheer', kids=.06) for sd in ('left', 'right')]
    S['roadsidePeople'] = P; S['life'] = {**S.get('life', {}), 'eagles': 5, 'ravens': 2}
    dove = {'spreadM': 8, 'riseM': 32, 'span': .7, 'body': '#f6f3ec', 'back': '#e8e4da', 'wing': '#fbf9f4'}; crow = {'spreadM': 9, 'riseM': 30, 'span': .9, 'body': '#25242a', 'back': '#1d1c22', 'wing': '#2c2b32'}
    S['groundFlocks'] = [{'atM': m, 'side': sd, 'lat': l, 'count': n, **b} for m, sd, l, n, b in ((1440, 'left', 13, 26, dove), (10240, 'left', 17, 24, crow), (15760, 'left', 22, 30, dove), (20560, 'right', 14, 34, dove))]
    S['fireflies'] = {'zones': [{'fromM': 4050, 'toM': 5900, 'perM': 1.5, 'k': 1.5}], 'colors': ['#ffe9a0', '#c8f0c0', '#fff4d0']}
    # Zeus: far strokes first, then the one that splits the rock just before the road runs through it
    C = plan.CLEFT; S['skyBolts'] = [{'fromM': f, 'atM': f, 'right': r, 'aheadM': d, 'upM': u, 'highM': h, 'width': w, 'lean': l, 'flash': k, 'seed': s} for f, d, r, u, h, w, l, k, s in (
        (8900, 1500, 420, -620, 1500, 7, 260, .22, 3), (9780, 700, 170, -20, 700, 4, -140, .26, 5), (10620, 1500, -420, -700, 1600, 7, 220, .24, 8), (11180, 620, -150, 0, 560, 4, -110, .36, 13), (12130, 760, -230, -20, 700, 4, 150, .28, 21), (12890, 600, 120, 10, 600, 4, -120, .32, 44), (12560, 520, 150, 10, 560, 3.6, 130, .34, 34), (13180, 640, -190, 20, 700, 4, 110, .30, 55))]
    S['skyBolts'].append({'fromM': C - 210, 'atM': C, 'right': 0, 'upM': 3, 'highM': 460, 'width': 4.6, 'lean': 70, 'flash': .6, 'seed': 71, 'sparks': 260})
    # Pegasus: up out of the cloud, along beside the rider, and away to the palace
    S['wingedHorse'] = {'file': 'models/olympus/pegasus.json', 'scale': 2.1, 'beatS': 1.7, 'keys': [[13800, 90, -120, -70], [13960, 46, -34, 2], [14120, 21, -10.5, 4.5], [14420, 17, -9, 3.6], [14700, 20, -9.5, 4.4], [14980, 17, -9, 3.8], [15200, 30, -14, 9], [15420, 120, -60, 45], [15640, 420, -160, 130]]}
    S['lampPools'] = {'points': [[*W.at(m, r), rad, k] for m, r, rad, k in ((plan.FORGE + 4, 16, 17, 1.), (plan.FORGE - 10, 9, 10, .6))], 'fromM': 0, 'color': '#ff8a3a', 'k': 1.0}
    S['roadKit'] = {'kit': 'models/olympus/town.json', 'kits': ['models/olympus/gods.json'], 'items': G.items, 'lie': {'ampeli': 6, 'toichos': 4, 'kagkelo': 4}, 'shadow': {'none': ['amforeis', 'erma']}, 'bare': G.bare, 'live': True}
