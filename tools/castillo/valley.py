"""Km 0–11.9: the village, the ranches, the gold avenue, the old fire country, El Arbolito, the Devil's Slope."""


def apply(S, api):
    put, row, things, up, dn = (api[k] for k in ('put', 'row', 'things', 'up', 'dn')); P = S['place']; R = api['R']
    # the bleached trunks the old fires left (the text has always promised them): lying in the pastures, standing on the slopes, thickest between km 4.5 and 8.4
    k = 0
    for p in P:
        if p['asset'] == 'pt_tronco': p['asset'] = ('cs_tronco', 'cs_troncob')[k % 2]; k += 1
    P += [put(('cs_tronco', 'cs_troncob')[k % 2], 4560 + k * 118, ('left', 'right')[(k * 3 // 2) % 2], 15 + (k * 11) % 34, clearM=4, unlessBuilt=6, rot=(k * 67) % 360, scale=round(.9 + .22 * (k % 4), 2)) for k in range(33)]
    dead, gold, red, nire = ('lenga0',), ('lengaoro0', 'lengaoro1'), ('lengaroja0', 'lengaoro1', 'lengaroja1'), ('nire0',)
    old = [q for q in S['treeRows'] if q['species'][0].startswith('alamo')]      # (the ranches' poplars stay where they are, yellow now)
    S['treeRows'] = old + [
        row(3020, 4400, 9.5, 'both', gold, 15, latToM=17, gap=.12), row(3020, 4400, 20, 'right', gold, 12, latToM=46, gap=.1),      # (the avenue; its left side thin farther out: the castle stands there)
        row(4550, 8350, 14, 'both', dead, 34, latToM=80, gap=.1), row(4600, 8300, 13, 'both', nire, 40, latToM=60, gap=.15),
        row(9300, 11000, 10, 'both', red, 17, latToM=34, gap=.12), row(11000, 11950, 11, 'both', ('lengaroja0', 'lengaoro1'), 24, latToM=42, gap=.2)]
    S['treeTileM'] = 640
    # one tree alone: El Arbolito, "the little tree" the place is named for (at 14.5 m: the game's rule keeps every second tree by its place, and drops one at 13)
    S['treeRows'].append(row(8584, 8590, 14.5, 'left', ('bandera1',), 30, gap=0, scale=1.15))
    # broken stone paving in open country: gone; a gravel lay-by at El Arbolito and at the top in its place
    F, E = api['FIN'], api['END']; S['paving'] = [q for q in S['paving'] if q['fromM'] < 100] + [{'fromM': a, 'toM': b, 'reachM': 8, 'color': '#8d8374', 'pattern': 'gravel', 'mesh': False, 'town': False} for a, b in ((8540, 8620), (F - 70, E))]
    S['mountainRoad']['guardwalls'] = [{**q, 'tidy': True, 'minRunM': 60} for q in S['mountainRoad']['guardwalls']]
    S['mountainRoad']['waterfalls'] = S['mountainRoad']['waterfalls'][2:3]      # (the two on the right were a white line up a smooth cone)
    P += [put('cs_carpintero', 9905, up(9905), 9.5, clearM=5, rot=20)]
    for b in S['boards']: b['front'] = True
