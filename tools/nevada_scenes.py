#!/usr/bin/env python3
"""Writes Las Vegas's scene (routes/scenes/lasvegas.json): the famous street circuit, corner for corner, three laps from red dusk into a night of light. The line and everything on it: tools/lasvegas/. [lasvegas, 28 Dec 2026]

    python3 tools/lasvegas/plan.py write; python3 tools/build_park_routes.py lasvegas      the road, when plan.py changed
    cd tools; python3 -m lasvegas.ground                                                      the ground, likewise
    python3 tools/lasvegas/kits.py                                                            the models
    python3 tools/nevada_scenes.py lasvegas                                                   the scene"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I


def lasvegas():
    S = I.base('lasvegas', 'Las Vegas', 'Nevada, United States', 'One lap of the famous street circuit: behind the great resorts, round the giant lantern, and down the whole length of the Strip. Three laps take the evening from a red desert sunset into a night of light.', 1955)
    from lasvegas import scene
    return scene.dress(S)


SCENES = {'lasvegas': lasvegas}
if __name__ == '__main__': I.SCENES = SCENES; I.main()
