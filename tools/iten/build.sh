#!/bin/bash
# Iten from main's own height grid to the scene: ground, paint, camera turns, scene. Run in the repo.
set -e
git show origin/main:routes/scenes/iten-terrain.grid.bin.gz > routes/scenes/iten-terrain.grid.bin.gz
python3 tools/iten/ground.py; python3 tools/iten/paint.py; python3 tools/iten/glances.py; python3 tools/nextregions_scenes.py iten
