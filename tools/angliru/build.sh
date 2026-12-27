#!/bin/bash
# The Angliru from main's own files: the land, the cover, the scene, the houses taken out.   bash tools/angliru/build.sh      (rock_kit.py after a change of the land or the rock, kit.py after a change of a model)
set -e; cd "$(dirname "$0")/../.."; python3 tools/spain_scenes.py angliru; python3 tools/relief.py angliru; python3 tools/angliru/ground.py; python3 tools/angliru/none.py; python3 tools/spain_scenes.py angliru; python3 tools/drop_houses.py angliru
