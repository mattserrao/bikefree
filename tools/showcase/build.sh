#!/bin/sh
# Rebuild the showcase island's data (js/showcase/data): the road line -> the eroded land -> packed files.
set -e
cd "$(dirname "$0")/../.."; T=${TMPDIR:-/tmp}/showcase; mkdir -p "$T" js/showcase/data
node tools/showcase/line.mjs "$T/line.txt"
gcc -O3 -march=native -ffast-math -fno-finite-math-only -fopenmp tools/showcase/terrain.c -o "$T/terrain" -lm
"$T/terrain" "$T/line.txt" "$T"
[ -n "$SKY" ] && { gcc -O3 -march=native -ffast-math -fopenmp tools/showcase/clouds.c -o "$T/clouds" -lm; "$T/clouds" "$T"; }
python3 tools/showcase/pack.py "$T"
