"""Km 5-7.8: the open road above the mist. Balloons lift out of the white while the rider comes over the top; the drop on the right is kept open."""
from meteora import kit, people


def apply(S, api):
    L = lambda m, side, lat, up, r, *p: {'atM': m, 'side': side, 'latM': lat, 'upM': up, 'r': r, 'paints': list(p), 'swayM': 8}
    S['balloons'] = {'riseM': [5250, 6150], 'glow': .35, 'y': 340, 'list': [L(6120, 'right', 190, 176, 15, '#c8402a', '#f2e6cc'), L(6300, 'right', 120, 182, 14, '#d9962e', '#7a2c2a'), L(6540, 'right', 330, 238, 16, '#2f5f8a', '#f2e6cc', '#d9962e'), L(6640, 'right', 150, 206, 16, '#f0e2c0', '#b23a2c'), L(6740, 'right', 105, 176, 14, '#2f6a86', '#f0c25a'), L(6790, 'right', 400, 262, 16, '#4a7a5a', '#f0e2c0'), L(6960, 'right', 300, 130, 14, '#7a3a6a', '#e8b44a')]}
    S['viewLanes'] = [{'fromM': 5690, 'toM': 7030, 'widthM': 58}, {'fromM': 8760, 'toM': 8930, 'widthM': 40}] + S['viewLanes']
    S['lookouts'] = [v for v in S['lookouts'] if v['atM'] > 6000]; I = kit(S)
    for a, b, sd in ((5380, 5560, 'left'), (6120, 6300, 'left'), (7040, 7170, 'left')): I += [{'asset': f'xerolithia{i % 2}', 'atM': m, 'side': sd, 'lat': 8.4, 'foot': False} for i, m in enumerate(range(a, b, 4))]
    I += [{'asset': 'pagkaki', 'atM': m, 'side': 'right', 'lat': 13.5, 'rot': 180} for m in (6664, 6672, 6688)]; people(S, (6668, 'right', [12, 16], 14, 8, 'talk', 'away' if False else 'around'), (5922, 'left', [5.8, 7.4], 7, 5, 'cheer', 'road'), (7480, 'right', [6, 7.5], 6, 4, 'cheer', 'road'))
    I += [{'asset': 'vrysi', 'atM': 5916, 'side': 'left', 'lat': 9}, {'asset': 'simantro', 'atM': 5946, 'side': 'left', 'lat': 8.6}]
    S['herdSpots'] = [{'atM': 5760, 'side': 'right', 'lat': 15, 'kind': ['goatBrown', 'goatWhite', 'goatBrown'], 'count': 8, 'spreadM': 8, 'walk': .1}, {'atM': 5700, 'side': 'left', 'lat': 17, 'kind': ['goatBrown', 'goatWhite', 'goatBrown'], 'count': 9, 'spreadM': 9, 'walk': .1}]
