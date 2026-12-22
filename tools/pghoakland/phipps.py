"""[pittsburgh showcase, 22 Dec 2026] What only the phipps part of the Oakland lap has. apply(S, api): S the scene so far, api: at, B, GLASS, END, Z, z, it, N, ROOT, road, district (tools/pittsburgh_oakland_scenes.py).

The conservatory during its winter light show: "look": "winter" has js/world/toolbox/structures/glasshouse-winter.js build it (rooms, light, planting, the garden outside); the plan is the old Oakland map's."""


def apply(S, api):
    G = S['glasshouses'][0]
    G.update(look='winter', gardenM=16, lampEveryM=22, lookUpM=3.4)
    G['art'] = [a for a in G['art'] if a['kind'] == 'chandelier']        # (the hanging glass of each room is the winter builder's own)
