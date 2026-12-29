#!/usr/bin/env python3
"""Writes Chicago's scene (routes/scenes/chicago.json): one evening from the lake into the city, under the elevated railway, down to the lower road, out to the river at sunset and home to the fountain. The line and everything on it: tools/chicago/. [chicago, 28 Dec 2026]

    python3 tools/chicago/plan.py write; python3 tools/build_park_routes.py chicago      the road, when plan.py changed
    cd tools; python3 -m chicago.ground                                                     the ground, likewise
    python3 tools/chicago/kits.py                                                           the models
    python3 tools/midwest_scenes.py chicago                                                 the scene"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I


def chicago():
    S = I.base('chicago', 'Chicago', 'Illinois, United States', 'Race day at the end of summer: along the lake with a storm behind you, through the city under the elevated railway, down to the lower road and out onto the river at sunset, then home beneath the lamps to Buckingham Fountain.', 1927)
    from chicago import scene
    return scene.dress(S)


SCENES = {'chicago': chicago}
if __name__ == '__main__': I.SCENES = SCENES; I.main()
