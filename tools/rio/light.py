"""The afternoon that ends in city lights, the turns of the head, the words. The sky itself is js/engine/routes.js "rio" (ride-light.js)."""


def apply(S, api):
    M, END = api['M'], api['END']; CB = S['cityBlocks']
    CB.update(live=True, dusk=.25, streetLight=1, nightGlow=.6, treeLight=.6, litK=1.7, lightPaving=1, roadFill={'min': .14, 'r': 14, 'color': '#dcdce6'})
    import math, finish
    ll = lambda la, lo: {'lat': la, 'lon': lo}; V = END - 6
    S['sights'] = [{'name': 'Dois Irmãos', **ll(-22.9893, -43.2402), 'topM': 700, 'wideM': 900}, {'name': 'Corcovado', **ll(-22.9519, -43.2105), 'topM': 710, 'wideM': 700}, {'name': 'Sugarloaf from the top', **ll(-22.9493, -43.1546), 'topM': 760, 'wideM': 900}, {'name': 'Vista Chinesa', **ll(*M.spot(V, -17)), 'heightM': 9, 'wideM': 14}]
    # the pavilion on its terrace; the slope before it kept low, so that the city lies open
    S['kits'] = ['models/nextregions/brasil.json']; S['place'].append({'asset': 'bz_vista', 'atM': round(V, 1), 'side': 'left', 'lateralM': 17, 'clearM': 14, 'keep': True})
    S['viewLanes'] = [{**ll(*M.spot(s, -l)), 'widthM': 60} for s in range(int(END) - 130, int(END) + 40, 30) for l in (22, 60, 110, 170)] + [{**ll(*M.spot(s, -l)), 'widthM': 46} for s in (13760, 14080, 14420, 14700) for l in (24, 60, 105)] + [{**ll(-22.973168 + d * math.cos(math.radians(b)) / 111320, -43.249669 + d * math.sin(math.radians(b)) / 102500), 'widthM': 70} for d in (60, 120, 180, 250) for b in (52, 70, 88)] + [{**ll(*M.spot(s, l)), 'widthM': 26} for s in (12192, 12218) for l in (13, 25)]
    S['finishView'] = {**S['finishView'], 'bearingDeg': 82, 'viewDeg': 40, 'liftM': 8, 'pitchDeg': -4, 'arcUpM': 4, 'side': 'left'}
    CB['far'] = {'file': 'routes/scenes/rio-farcity.json', 'kind': 'rj-predio', 'storeys': [5, 12], 'floorM': 2, 'maxBlocks': 3600, 'tallM': 5, 'tileM': 2600}
    for q in S['raceDay']['crowd']:
        if q['perM'] == 1.2: q['perM'] = .72      # (the finish crowd a little looser: it was the heaviest thing there)
    # the lights of the city below: windows, the lamps of the two beaches and round the lagoon, coming on over the last bends
    import json, os, random
    R = random.Random(1501); J = json.load(open(os.path.join(api['ROOT'], 'tools/rio/shore.json'))); B = json.load(open(os.path.join(api['ROOT'], 'routes/scenes/rio-farcity.json')))['blocks']
    def along(P, step):
        out = []
        for (a, b), (c, d) in zip(P, P[1:]): n = max(1, round(math.hypot((c - a) * 111320, (d - b) * 102500) / step)); out += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
        return out
    pts = [[round(la, 5), round(lo, 5), 9] for P, e in ((J['copa'], 42), (J['ipa'], 42), (J['lagoa'], 62)) for la, lo in along(P, e)] + [[round(q[0] + R.uniform(-3e-4, 3e-4), 5), round(q[1] + R.uniform(-3e-4, 3e-4), 5), round(R.uniform(6, 40))] for q in B for _ in range(1 if R.random() < .55 else 2)]
    S['coastLights'] = {'fromM': 13650, 'fullM': 14850, 'points': pts, 'sizeM': 4.2, 'k': 2.4}
    S['noGantryM'] = []; S['weather'] = {**S['weather'], 'labels': {'clear': 'Gold, then city lights', 'clouds': 'Trade-wind cloud', 'rain': 'A summer downpour'}}
    S['description'] = ('One afternoon from the sand to the balcony. Along Copacabana on its black-and-white waves, past the parasols and the footvolley, round the rocks of Arpoador and into the sun at Ipanema, where the carnival has the street and the Two Brothers stand at the end of the beach. '
                        'Through Leblon to the royal palms of the Botanical Garden, and then the wall: up through Tijuca’s wet forest, under bamboo and tree ferns, to the Chinese pavilion as the lights come on, with the lagoon, the beaches and all of Rio below.')
