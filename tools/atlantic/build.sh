#!/bin/bash
# The second round (28 Dec 2026), from the line to the lists:   bash tools/atlantic/build.sh [scene]      (scene: only the scene and its lists)
set -e -o pipefail; cd "$(dirname "$0")/../.."
if [ "$1" != scene ]; then python3 tools/atlantic/loop.py; python3 tools/atlantic/way.py; python3 tools/atlantic/coast.py; python3 tools/atlantic/rock_kit.py; python3 tools/atlantic/paint.py; python3 tools/atlantic/kit3.py; python3 tools/atlantic/none.py; fi
python3 tools/norway_scenes.py atlantic; python3 tools/drop_houses.py atlantic; node tools/segments/build_segments.mjs atlantic > /dev/null; node tools/build_routes.mjs | tail -1; node tools/asset_catalog.mjs | tail -1
