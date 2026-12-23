"""[pittsburgh showcase, 22 Dec 2026] What only the phipps part of the Oakland lap has. apply(S, api): S the scene so far, api: at, B, GLASS, END, Z, z, it, N, ROOT, road, district (tools/pittsburgh_oakland_scenes.py).

The conservatory during its winter light show: "look": "winter" has js/world/toolbox/structures/glasshouse-winter.js build it (rooms, light, planting, the garden outside); the plan is the old Oakland map's."""


def apply(S, api):
    G = S['glasshouses'][0]
    G.update(look='winter', gardenM=16, lampEveryM=22, lookUpM=3.4, people=S['streetPeople']['look'], pathM=[api['GLASS'][0] - 6, api['GLASS'][1] + 2])        # (its paving begins a little before the road's own does)
    G['art'] = [a for a in G['art'] if a['kind'] == 'chandelier']        # (the hanging glass of each room is the winter builder's own)
    # the garden railway: out through the rain forest beside the way, back through the desert and the orchids; hills where it meets a glass wall; a village between the lines, facing whoever rides by
    G['railway'] = {'loop': [-135, -29, 99.4, 121.4], 'r': 6, 'upM': 1.6, 'scale': 1.35, 'speed': 3.0, 'trains': 3, 'dir': -1, 'tunnels': [[-135, 110], [-90, 99.4], [-38, 99.4]],
                    'village': [[u, 117.4 + (k % 2) * .5, a, [0, 1]] for k, (u, a) in enumerate(((-120, 'gr_house4'), (-114.4, 'gr_house1'), (-109.6, 'gr_house2'), (-92, 'gr_water'), (-88, 'gr_house5'), (-83.6, 'gr_house3'), (-60, 'gr_house2'), (-55.4, 'gr_house1'), (-50.6, 'gr_house4')))]
                             + [[u, 103.4 - (k % 2) * .5, a, [0, -1]] for k, (u, a) in enumerate(((-50, 'gr_house3'), (-55, 'gr_house5'), (-72, 'gr_water'), (-76.4, 'gr_house2'), (-81, 'gr_house1'), (-103, 'gr_house4'), (-108, 'gr_house3'), (-113, 'gr_house1')))]}
    # animals clipped from fir and hung with lights: in the snow on the way there, in the winter room; a pond of ice in each for the ones who skate
    a = lambda asset, m, off, turn=0, scale=1, **o: {'asset': asset, 'atM': m, 'off': off, 'turn': turn, 'scale': scale, **o}
    G['animals'] = [a('tp_owl', 10272, 9.4, 15), a('tp_pond', 10302, -11.6, 0, .8), a('tp_skater', 10300, -11, 30, .95, up=.1), a('tp_skater', 10303.6, -12.6, -80, .55, up=.1), a('tp_skater', 10304.6, -9.8, 140, .5, up=.1), a('tp_fox', 10333, 9.0, 20), a('tp_fox', 10336.4, 10.2, 65, .72), a('tp_deer', 10356, -10, 35), a('tp_doe', 10361, -11.4, -60), a('tp_doe', 10358, -8.6, 80, .55), a('tp_bear', 10391, 10, 70), a('tp_bear', 10395.4, 9.2, 60, .5),
                    a('tp_deer', 10578, 10.6, -40), a('tp_doe', 10583, 9.4, 60), a('tp_bear', 10607, -11, -75, 1.1), a('tp_fox', 10628, 9.4, -10),
                    a('tp_pond', 11214, -12.2, 0, .92, up=.35), a('tp_skater', 11211.6, -10.8, 50, .95, up=.42), a('tp_skater', 11216.4, -11.8, -60, .62, up=.42), a('tp_skater', 11214.4, -14.2, 170, .5, up=.42), a('tp_bear', 11190, 10.6, -65), a('tp_bear', 11194.4, 10, -70, .5), a('tp_deer', 11231, -11, -35), a('tp_doe', 11235.6, -9.8, 50), a('tp_owl', 11180, -9.2, 0, .9), a('tp_fox', 11247, 9.6, 25)]
