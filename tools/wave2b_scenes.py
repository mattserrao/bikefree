#!/usr/bin/env python3
"""stub"""
from newfive_scenes import *
from newfive_scenes import from_template, region, crowd, boards, climbs, zones
def nuwaraeliya():
    S, END, FIN, R = from_template('nuwaraeliya', 'letras', 'Tea Country', 'Central Province, Sri Lanka', 'x', 33001, [])
    S['places'].pop('none', None); S['osm'].update(corridorM=1300); return S
def kotor():
    S, END, FIN, R = from_template('kotor', 'sacalobra', 'Kotor', 'Bay of Kotor, Montenegro', 'x', 33002, [])
    S['terrainBuild'].pop('spotHeights', None); S['osm'].update(corridorM=1500); return S
SCENES = {'nuwaraeliya': nuwaraeliya, 'kotor': kotor}
if __name__ == '__main__': IT.main(SCENES)
