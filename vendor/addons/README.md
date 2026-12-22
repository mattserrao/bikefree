three.js r187 addons, vendored unmodified except their `'three'` import (now `../../three.js`, the app's one entry
point): KTX2Loader with the Basis transcoder (KTX2 textures stay compressed on the GPU), and the meshopt decoder
(meshopt-compressed models). Fidelity plan, step 3. Licence: as three.js (vendor/three.LICENSE); Basis Universal is
Apache 2.0, ktx-parse and zstddec MIT.

`lights/` (SunLight, the cascaded sun, same change): the showcase route (js/showcase/world.js).

`lines/` (Line2 and its parts, same change): the menu globe's tour lines and route ribbons (js/globe/globe.js).
