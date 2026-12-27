#!/bin/bash
# [crownrange treatment, 26 Dec 2026] the land from the untouched grid (pinned to the commit before this work), then everything that stands on it      bash tools/crownrange/build.sh
set -e; cd "$(dirname "$0")/../.."
git show d062636b86781cf8de6daa9fd007a17c5a4cb5ab:routes/scenes/crownrange-terrain.grid.bin.gz > routes/scenes/crownrange-terrain.grid.bin.gz
python3 tools/crownrange/ground.py
for f in rock_kit kit paint glances; do [ -f tools/crownrange/$f.py ] && python3 tools/crownrange/$f.py; done
python3 tools/newzealand_scenes.py crownrange
