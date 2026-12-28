#!/bin/bash
# The second round's land, rocks and paint, over the land of the first round (28 Dec 2026):   bash tools/hardknott/build.sh [scene]      (scene: only the scene and its lists)
set -e; cd "$(dirname "$0")/../.."
if [ "$1" != scene ]; then git show fbbf216d1:routes/scenes/hardknott-terrain.grid.bin.gz > routes/scenes/hardknott-terrain.grid.bin.gz; python3 tools/hardknott/steep.py; python3 tools/hardknott/rock_kit.py; python3 tools/hardknott/paint.py; python3 tools/hardknott/kit2.py hk_meadow; fi
python3 tools/nextregions_scenes.py hardknott
