#!/usr/bin/env python3
"""Writes Cairo's scene (routes/scenes/cairo.json): an invented evening ride from old Cairo to the pyramids (owner, 25 Dec 2026). The plan is tools/cairo/plan.py, its parts are in tools/cairo/. [cairo, 25 Dec 2026]

    cd tools; python3 -m cairo.plan write; python3 build_park_routes.py cairo      the road, when plan.py changed
    python3 -m cairo.ground                                                          the ground, likewise
    python3 cairo/kits.py                                                            the models
    python3 nile_scenes.py cairo                                                     the scene"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I


def cairo():
    S = I.base('cairo', 'Cairo and the Pyramids', 'Egypt', '', 2512)
    from cairo import scene
    return scene.dress(S)


SCENES = {'cairo': cairo}
if __name__ == '__main__': I.SCENES = SCENES; I.main()
