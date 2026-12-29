#!/usr/bin/env python3
"""Writes Sleepy Hollow's scene (routes/scenes/sleepyhollow.json): an invented place about 1900 on real bones (owner, 28 Dec 2026). The plan in tools/sleepyhollow/plan.py and land.py, its parts beside them. [sleepy hollow, 28 Dec 2026]

    python3 tools/sleepyhollow/plan.py write; python3 tools/build_park_routes.py sleepyhollow      the road, when plan.py changed
    cd tools; python3 -m sleepyhollow.ground                                                        the ground, likewise
    python3 tools/sleepyhollow/horseman.py                                                          the Horseman
    python3 tools/hollow_scenes.py sleepyhollow                                                     the scene"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I


def sleepyhollow():
    S = I.base('sleepyhollow', 'Sleepy Hollow', 'New York, United States', '', 1900)
    from sleepyhollow import scene
    return scene.dress(S)


SCENES = {'sleepyhollow': sleepyhollow}
if __name__ == '__main__': I.SCENES = SCENES; I.main()
