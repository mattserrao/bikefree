#!/usr/bin/env python3
"""Writes Venice's scene (routes/scenes/venice.json). An invented city on real ideas (owner, 24 Dec 2026): the plan in tools/venice/plan.py and land.py, its parts in tools/venice/. [venice, 24 Dec 2026]

    python3 tools/venice/plan.py write; python3 tools/build_park_routes.py venice      the road, when plan.py changed
    cd tools; python3 -m venice.ground                                                    the ground, likewise
    python3 tools/venice/kits.py                                                          the models
    python3 tools/lagoon_scenes.py venice                                                 the scene"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I


def venice():
    S = I.base('venice', 'Venice and Burano', 'Veneto, Italy', '', 1204)
    from venice import scene
    return scene.dress(S)


SCENES = {'venice': venice}
if __name__ == '__main__': I.SCENES = SCENES; I.main()
