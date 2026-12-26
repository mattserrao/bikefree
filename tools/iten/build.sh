#!/bin/bash
# Iten from the height grid as it was before this treatment (commit 443573f12) to the scene: ground, paint, camera turns, scene. Run in the repo.
set -e
git show 443573f12:routes/scenes/iten-terrain.grid.bin.gz > routes/scenes/iten-terrain.grid.bin.gz
python3 tools/iten/ground.py; python3 tools/iten/paint.py; python3 tools/iten/glances.py; python3 tools/nextregions_scenes.py iten
