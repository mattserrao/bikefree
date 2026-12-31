#!/usr/bin/env python3
"""Writes Philadelphia's scene (routes/scenes/philadelphia.json): one winter morning in 1976, from a dark street through the market to the top of the museum steps. The line and everything on it: tools/philadelphia/. [philadelphia, 30 Dec 2026]

    python3 tools/philadelphia/plan.py write; python3 tools/build_park_routes.py philadelphia      the road, when plan.py changed
    cd tools; python3 -m philadelphia.ground                                                          the ground, likewise; then tools/philadelphia/ridden.sh
    python3 tools/philadelphia/kits.py                                                                the models
    python3 tools/east_scenes.py philadelphia                                                         the scene"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I


def philadelphia():
    S = I.base('philadelphia', 'Philadelphia', 'Pennsylvania, United States', 'First Light: a winter morning in 1976. Alone in the snow and the dark, through the market by the light of its fires, along the river and under the elevated railway, over the hill into the sunrise, and up the museum steps with half the city beside you.', 1976)
    from philadelphia import scene
    return scene.dress(S)


SCENES = {'philadelphia': philadelphia}
if __name__ == '__main__': I.SCENES = SCENES; I.main()
