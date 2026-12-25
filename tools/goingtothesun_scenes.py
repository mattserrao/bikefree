#!/usr/bin/env python3
"""Writes the Going-to-the-Sun Road's scene (Pittsburgh treatment, 24 Dec 2026), which was kept by hand until now: 33 km from Apgar over Logan Pass to St. Mary, the real 75 drawn together (tools/goingtothesun/squeeze.py).
What it still takes from the old scene stands in routes/presets/sources/goingtothesun.json (the "mountain" preset is made from it too). The route's parts live in tools/goingtothesun/, one file each. From nothing:
  python3 tools/goingtothesun/road.py && node tools/build_routes.mjs && python3 tools/goingtothesun/way.py      the road (only if the line changes)
  python3 tools/goingtothesun/land.py                                                                          the squeezed survey, near and far (needs the network)
  python3 tools/goingtothesun_scenes.py                                                                        the scene
  python3 tools/goingtothesun/ground.py && python3 tools/goingtothesun/cover.py && python3 tools/goingtothesun_scenes.py      the land shaped by hand (level under the scene's houses), what grows where, the scene again"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from region_kit import *
from newfive_scenes import from_template, region, crowd, boards, climbs, zones
import goingtothesun as GS

MT = region('us', ['GO GO GO!', 'YOU GOT THIS', 'DIG DEEP', 'TO THE SUN ☀', 'KEEP GOING', 'NICE LEGS'], ['#b5342a', '#e0a23a', '#2f5a7a', '#f2efe6', '#3f7a4a'], [['us']],
            {'finish': 'FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}, ('vx_suv', 'vx_pickup', 'vx_sedan', 'vx_hatch'), 'northern-rockies')


def goingtothesun():
    S, END, FIN, R = from_template('goingtothesun', 'icefields', 'Going-to-the-Sun Road', 'Glacier National Park, Montana, United States', GS.TEXT, 1101, [], stone='#a49c8c', preview=GS.PASS - 120, paved=6.4)
    return GS.dress(S, dict(put=put, pinned=pinned, MT=MT, R=R, END=END, FIN=FIN, crowd=crowd, boards=boards, climbs=climbs, zones=zones))


SCENES = {'goingtothesun': goingtothesun}
if __name__ == '__main__': MT.main(SCENES)
