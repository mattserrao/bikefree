#!/usr/bin/env python3
"""What the hills of each route are made of. [shared rocks, 19 Dec 2026]

    python3 tools/rocks.py            writes "rocks" into every scene of the table below (one line a scene; nothing else changes)
    python3 tools/rocks.py tremola    only these

The scene scripts put it in themselves (italy_scenes.main). A scene script's own S['rocks'] wins. A new mountain route: one line here. Fields: js/world/toolbox/materials/rock.js.
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda kind, amount=1, size=9, veg=.5, crags=1, **o: {'kind': kind, 'amount': amount, 'sizeM': size, 'veg': veg, 'crags': crags, **o}
ROCKS = {
    # Spain, France, Italy
    'sacalobra': R('karst', 1.1, 10, .3, 1.2), 'angliru': R('karst', .8, 10, .7, .6), 'jaizkibel': R('bedded', .6, 8, .8, .35),
    'ventoux': R('bedded', .8, 8, .3, .6), 'alpedhuez': R('gneiss', 1, 11, .6, .8), 'cipressapoggio': R('bedded', .6, 8, .5, .4), 'ghisallo': R('bedded', .8, 9, .7, .6), 'trecime': R('bedded', 1.1, 13, .35, 1),
    # Alps and the great passes
    'lavaux': R('bedded', .5, 8, .7, .3), 'tremola': R('granite', 1, 11, .6, .9), 'furka': R('granite', 1, 12, .5, .9), 'glockner': R('schist', 1, 11, .5, .9), 'stelvio': R('gneiss', 1, 12, .5, .9), 'haleakala': R('volcanic', 1, 9, .25, .8), 'wuling': R('schist', .9, 10, .7, .7), 'snaefell': R('schist', .7, 9, .8, .4),
    # Norway, New Zealand, Japan, Greece
    'trollstigen': R('gneiss', 1.1, 13, .5, 1), 'dalsnibba': R('gneiss', 1, 13, .4, 1), 'lofoten': R('granite', 1, 12, .6, .7), 'atlantic': R('gneiss', .9, 10, .6, .5), 'aoraki': R('schist', .9, 11, .5, .6), 'crownrange': R('schist', .8, 10, .6, .5), 'queenstown': R('schist', .9, 10, .6, .6), 'milford': R('granite', 1.1, 14, .6, 1),
    'fuji': R('volcanic', .7, 9, .7, .4), 'santorini': R('volcanic', 1, 10, .2, .7), 'olympus': R('bedded', .9, 10, .6, .7), 'meteora': R('granite', .9, 15, .4, .5),
    # South America
    'deathroad': R('gneiss', 1.1, 13, .6, .8), 'machupicchu': R('granite', 1, 12, .9, .8), 'vallesagrado': R('bedded', .8, 10, .5, .5), 'km18': R('volcanic', .5, 8, .9, .3), 'picodeaguila': R('volcanic', .5, 8, .9, .3), 'chicamocha': R('bedded', 1.1, 10, .35, .9), 'letras': R('schist', .6, 9, .9, .4), 'cocora': R('schist', .5, 9, .9, .3),
    'paine': R('granite', 1, 13, .4, .7), 'chalten': R('granite', 1, 13, .4, .6), 'castillo': R('volcanic', 1, 12, .4, .6), 'ushuaia': R('schist', .9, 10, .7, .6),
    # Africa, Australia, the United States
    'dades': R('bedded', 1.1, 11, .08, 1.1), 'tichka': R('schist', 1, 10, .2, .9), 'chapmans': R('bedded', 1.1, 10, .4, 1), 'swartberg': R('bedded', 1.1, 10, .3, 1), 'franschhoek': R('bedded', .9, 10, .5, .7), 'capepoint': R('bedded', .9, 9, .5, .7),
    'falls': R('granite', .7, 10, .6, .5), 'apostles': R('bedded', .9, 8, .4, .4), 'silverton': R('schist', .8, 9, .2, .5), 'bigsur': R('granite', .8, 10, .6, .7), 'goingtothesun': R('bedded', 1, 11, .5, .9), 'hetchhetchy': R('granite', 1, 13, .4, .8),
}


# [visual review, round 3, 21 Dec 2026] the cut-face shader (js/world/toolbox/materials/cliff-face.js) where the road's cuts are tall and close
CUT_FACE = {'angliru': {'cutFace': .9}, 'sacalobra': {'cutFace': .8}, 'tremola': {'cutFace': .8}, 'chapmans': {'cutFace': .9}}


def apply(rid, S):
    if rid in ROCKS and 'rocks' not in S: S['rocks'] = ROCKS[rid]
    if rid in CUT_FACE and S.get('rocks'): S['rocks'] = {**S['rocks'], **CUT_FACE[rid]}
    return S


def main():
    for rid in sys.argv[1:] or ROCKS:      # (line by line: some scenes are not written by a script that can run alone)
        p = os.path.join(ROOT, f'routes/scenes/{rid}.json'); T = open(p).read().split('\n'); T = [l for l in T if not l.startswith('  "rocks": ')]; i = max(k for k, l in enumerate(T) if l.rstrip() == '}') - 1
        T[i] = T[i].rstrip().rstrip(',') + ','; T.insert(i + 1, f'  "rocks": {json.dumps(ROCKS[rid])}'); s = '\n'.join(T); json.loads(s); open(p, 'w').write(s)
    print(len(sys.argv[1:] or ROCKS), 'scenes')
if __name__ == '__main__': main()
