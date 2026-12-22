#!/bin/sh
# The clouds and the land's shadow for each look in js/showcase/looks.js (the morning's come from build.sh). Needs only the packed heights.
set -e
cd "$(dirname "$0")/../.."; T=${TMPDIR:-/tmp}/showcase; mkdir -p "$T"
for p in light clouds; do gcc -O3 -march=native -ffast-math -fopenmp tools/showcase/$p.c -o "$T/$p" -lm; done
python3 - "$T" <<'PY'
import gzip,sys,numpy as np
b=np.frombuffer(gzip.open('js/showcase/data/height.bin').read(),'u1').astype('i4');n=2048;m=n*n;d=((b[:m]<<8)|b[m:]).reshape(n,n)
d=d.copy();d[:,0]=np.cumsum(d[:,0])&65535;q=np.cumsum(d.astype('i8'),axis=1)&65535;(q*(660/65535)-50).astype('f4').tofile(sys.argv[1]+'/h.f32')
PY
node --input-type=module -e "import('$PWD/js/showcase/looks.js').then(({ LOOKS }) => { for (const [k, l] of Object.entries(LOOKS)) if (k !== 'morning') console.log(k, ...l.sun, ...l.clouds); })" | while read -r k x z e cov ci; do
  "$T/light" "$T/h.f32" "$x" "$z" "$e" "$T/sun.u8"; "$T/clouds" "$T" "$x" "$z" "$e" "$cov" "$ci"
  python3 - "$T" "$k" <<'PY'
import sys,numpy as np;from PIL import Image
T,k=sys.argv[1:];D='js/showcase/data/';Image.fromarray(np.fromfile(T+'/sun.u8','u1').reshape(2048,2048)).save(f'{D}sun-{k}.webp',quality=80,method=6)
c=np.fromfile(T+'/clouds.u8','u1').reshape(-1,4096,4);Image.fromarray(np.concatenate([c[...,i] for i in range(3)])).save(f'{D}clouds-{k}.webp',quality=88,method=6);print(k)
PY
done
