#!/bin/sh
# The engine's sky library (js/engine/skies): clouds marched for a sun at each height, facing east; a route turns the picture to its own sun.
set -e
cd "$(dirname "$0")/../.."; T=${TMPDIR:-/tmp}/showcase; mkdir -p "$T"; gcc -O3 -march=native -ffast-math -fopenmp tools/showcase/clouds.c -o "$T/clouds" -lm
while read -r k e cov ci; do [ -n "$1" ] && [ "$1" != "$k" ] && continue; "$T/clouds" "$T" 1 0 "$e" "$cov" "$ci"
python3 - "$T" "$k" <<'PY'
import sys,numpy as np;from PIL import Image
T,k=sys.argv[1:];c=np.fromfile(T+'/clouds.u8','u1').reshape(-1,4096,4);Image.fromarray(np.concatenate([c[...,i] for i in range(3)])).save(f'js/engine/skies/{k}.webp',quality=84,method=6);print(k)
PY
done <<'LIST'
low-fair 9 .012 .05
low-clear 14 -.05 .03
mid-fair 20 -.005 0
mid-broken 20 .055 .02
morning-fair 28 -.015 -.02
morning-high 28 -.075 .07
high-fair 40 -.02 -.03
high-clear 48 -.085 -.05
high-broken 40 .06 .01
LIST
