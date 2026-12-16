import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, italy_scenes as I
for rid, c in (('vallesagrado', 900), ('machupicchu', 1200), ('deathroad', 900), ('uyuni', 900)):
    S = I.base(rid, rid, rid, '', 1); S['osm'].update(corridorM=c, tileDeg=.02)
    json.dump(S, open(f'{I.SC}/{rid}.json', 'w'), indent=1)
