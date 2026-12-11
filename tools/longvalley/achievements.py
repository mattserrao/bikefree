#!/usr/bin/env python3
"""Long Valley's achievements (routes/cities/longvalley-achievements.json, format "bikefree-achievements-1"; 11 Dec 2026,
owner: "landmark achievements, e.g. visited all the chapels — saved on the device"). Evaluated at ride time by
js/achievements.js; progress kept by the data layer (js/data/).

The landmark sets come from routes/cities/longvalley-heroes.json (tools/longvalley/heroes.py): the countryside's pieces
(lv_country items: the chapels, the windmill, the abbey, the keep, the château, the caravanserai, the alignment, the dolmen)
and the big landmarks (the lighthouse, the Pic's summit, the crater, Le Mur's top, Kerbrume, the aqueduct, the fort). Each
point: where the rider is counted as having visited it — the road point a piece faces (`f`, within VISIT_M), or for a
landmark off the road its centre, within its distance from the nearest road + VISIT_M.

A build step after heroes.py (tools/city/longvalley.json buildSteps).

    python3 tools/longvalley/achievements.py [--check]
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import segments as SG   # (the same graph reader and the segment ids)

MAP = 'longvalley'
VISIT_M = 90

CHAPELS = ('lv_cchapel_gable', 'lv_cchapel_spire', 'lv_csailors_chapel')
SINGLE = {   # asset → (set id, name)
    'lv_cwindmill': ('windmill', 'Moulin du Plateau'), 'lv_cabbey': ('abbey', 'Abbaye en ruine'), 'lv_ckeep': ('keep', 'Le Donjon'),
    'lv_cchateau': ('chateau', 'Château des Vignes'), 'lv_ccaravanserai': ('caravanserai', 'Caravansérail'), 'lv_cdolmen': ('dolmen', 'Dolmen de la Combe'),
}


def main():
    G = SG.load_graph()
    heroes = json.load(open(os.path.join(ROOT, 'routes', 'cities', f'{MAP}-heroes.json'), encoding='utf-8'))
    L = {l.get('model'): l for l in heroes['landmarks']}

    def road_dist(lat, lon):
        if not G: return 0.0
        x, y = SG.xy(lat, lon)
        best = 1e9
        for gx in range(-12, 13):   # (a wider look than nearest(): up to ~600 m)
            for gy in range(-12, 13):
                for e, i in G['grid'].get((int(x // 50) + gx, int(y // 50) + gy), ()):
                    px, py, _ = e['pts'][i]; best = min(best, math.hypot(px - x, py - y))
        return best

    def point(pid, name, lat, lon, on_road=False):
        r = VISIT_M if on_road else min(700, round(road_dist(lat, lon) + VISIT_M))
        return {'id': pid, 'name': name, 'lat': round(lat, 6), 'lon': round(lon, 6), 'r': r}

    sets = {'chapels': []}
    country = L.get('lv_country', {}).get('items', [])
    n = {}
    for it in country:
        a = it.get('a')
        at = it.get('f') or (it.get('p') or [None])[0]
        if not at: continue
        if a in CHAPELS:
            n[a] = n.get(a, 0) + 1
            nm = {'lv_csailors_chapel': 'Chapelle des Marins', 'lv_cchapel_spire': 'Chapelle au clocher', 'lv_cchapel_gable': 'Chapelle'}[a]
            sets['chapels'].append(point(f'{a[4:]}-{n[a]}', f'{nm}{"" if a == "lv_csailors_chapel" else f" {n[a]}"}', at[0], at[1], bool(it.get('f'))))
        elif a in SINGLE and SINGLE[a][0] not in sets:
            sid, nm = SINGLE[a]
            sets[sid] = [point(sid, nm, at[0], at[1], bool(it.get('f')))]
    # the moor's ruined chapel
    if 'lv_moor' in L and L['lv_moor'].get('chapel'):
        c = L['lv_moor']['chapel']; sets['chapels'].append(point('moor-chapel', 'Chapelle des Landes', c[0], c[1]))
    # the Lande's alignment: the middle of its stones
    al = [it['p'][0] for it in country if it.get('tag') == 'alignment' and it.get('p')]
    if al: sets['menhirs'] = [point('alignment', 'Alignement de la Lande', sum(p[0] for p in al) / len(al), sum(p[1] for p in al) / len(al))]
    big = [('lighthouse', 'Phare des Brumes', L.get('lv_lighthouse', {}).get('center')),
           ('pic-summit', 'Sommet du Pic', (L.get('lv_pic', {}).get('summit') or {}).get('center')),
           ('crater', 'Cratère de Braise', L.get('lv_braise', {}).get('finish')),
           ('le-mur-top', 'Le Mur', L.get('lv_wall', {}).get('top')),
           ('kerbrume', 'Kerbrume', L.get('lv_kerbrume', {}).get('center')),
           ('aqueduct', 'Aqueduc de la Gorge', L.get('lv_aqueduct', {}).get('center')),
           ('fort', 'Château de la Vive', L.get('lv_fort', {}).get('center'))]
    for sid, nm, c in big:
        if c: sets[sid] = [point(sid, nm, c[0], c[1])]

    seg_ids = {s['name']: s['id'] for s in SG.build()['segments']}
    A = []
    def add(aid, name, desc, crit, icon): A.append({'id': f'lv-{aid}', 'name': name, 'description': desc, 'icon': icon, 'criteria': crit})
    visit = lambda s: {'type': 'visit', 'sets': [s]}
    add('chapels', 'Pèlerin', f'Visit all {len(sets["chapels"])} chapels of the Côte des Brumes', visit('chapels'), 'chapel')
    for sid, desc in [('windmill', 'Ride past the windmill on the Corniche plateau'), ('abbey', 'Ride past the ruined abbey above the Route de la Brume'),
                      ('keep', 'Ride past the keep on the Haut-Col'), ('chateau', 'Ride past the château among the vines'),
                      ('caravanserai', 'Reach the caravanserai in the northern desert'), ('menhirs', 'Ride past the standing stones of the Lande'),
                      ('dolmen', 'Find the dolmen in the clearing of Combe de Fer'), ('lighthouse', 'Ride to the Phare des Brumes'),
                      ('pic-summit', 'Reach the summit of the Pic des Brumes'), ('crater', 'Ride up to the rim of the Cratère de Braise'),
                      ('kerbrume', 'Ride through the walled town of Kerbrume'), ('aqueduct', 'Ride past the Aqueduc de la Gorge'),
                      ('fort', 'Ride past the Château de la Vive')]:
        if sid in sets: add(sid, sets[sid][0]['name'], desc, visit(sid), 'landmark')
    add('grand-tour', 'Grand Tour', 'Visit every landmark and chapel on the Côte des Brumes', {'type': 'visit', 'sets': sorted(sets)}, 'map')
    add('first-kom', 'Premier col', 'Complete any timed climb', {'type': 'segments', 'kind': 'climb', 'count': 1}, 'kom')
    if 'Le Mur' in seg_ids: add('le-mur', 'Le Mur', 'Climb Le Mur from bottom to top', {'type': 'segments', 'ids': [seg_ids['Le Mur']]}, 'kom')
    if 'Montée du Pic' in seg_ids: add('pic', 'Montée du Pic', 'Climb the Montée du Pic from bottom to top', {'type': 'segments', 'ids': [seg_ids['Montée du Pic']]}, 'kom')
    add('all-koms', 'Roi des Brumes', 'Complete every timed climb on the Côte des Brumes', {'type': 'segments', 'kind': 'climb', 'all': True}, 'kom')
    # in one ride (11 Dec 2026, owner: "in-one-ride achievements")
    add('three-cols-ride', 'Trois cols', 'Complete three timed climbs in one ride', {'type': 'segments', 'kind': 'climb', 'count': 3, 'scope': 'ride'}, 'kom')
    if 'Le Mur' in seg_ids and 'Montée du Pic' in seg_ids:
        add('pic-mur-ride', 'Le Pic et le Mur', 'Climb the Montée du Pic and Le Mur in one ride', {'type': 'segments', 'ids': [seg_ids['Montée du Pic'], seg_ids['Le Mur']], 'scope': 'ride'}, 'kom')
    add('all-sprints', 'Sprinteur', 'Complete every sprint on the Côte des Brumes', {'type': 'segments', 'kind': 'sprint', 'all': True}, 'sprint')
    add('ride-50', 'Grande journée', 'Ride 50 km on the Côte des Brumes in one ride', {'type': 'distance', 'km': 50, 'scope': 'ride'}, 'distance')
    add('total-100', 'Cent bornes', 'Ride 100 km on the Côte des Brumes', {'type': 'distance', 'km': 100, 'scope': 'total'}, 'distance')
    add('total-500', 'Habitué', 'Ride 500 km on the Côte des Brumes', {'type': 'distance', 'km': 500, 'scope': 'total'}, 'distance')

    doc = {'format': 'bikefree-achievements-1', 'map': MAP, 'note': 'Generated by tools/longvalley/achievements.py. Do not edit.', 'sets': sets, 'achievements': A}
    path = os.path.join(ROOT, 'routes', 'cities', f'{MAP}-achievements.json')
    text = json.dumps(doc, indent=1, ensure_ascii=False) + '\n'
    if '--check' in sys.argv:
        same = os.path.exists(path) and open(path, encoding='utf-8').read() == text
        print('  achievements up to date' if same else '  achievements out of date: run python3 tools/longvalley/achievements.py'); sys.exit(0 if same else 1)
    open(path, 'w', encoding='utf-8').write(text)
    for sid, pts in sets.items(): print('  %-13s %s' % (sid, ', '.join('%s (r %d m)' % (p['name'], p['r']) for p in pts)))
    print(f"  wrote routes/cities/{MAP}-achievements.json: {len(A)} achievements, {sum(len(v) for v in sets.values())} points")


if __name__ == '__main__':
    main()
