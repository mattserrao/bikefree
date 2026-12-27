#!/bin/bash
# The whole route from main's own files: the land, the houses that go, the scene, then the houses taken out.   bash tools/alpedhuez/build.sh      (kit.py only after a change of a model)
set -e; cd "$(dirname "$0")/../.."; python3 tools/alpedhuez/ground.py; python3 tools/alpedhuez/none.py; python3 tools/alpedhuez_scenes.py; python3 tools/drop_houses.py alpedhuez
