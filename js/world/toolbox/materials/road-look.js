// [zwift-look] The road look's shared shader knobs (graph-world's road surface reads them; the roadLook effect sets
// them): the asphalt's tone (× rgb), how many fall leaves gather at its edges (0–1) and how much lighter the worn
// wheel paths read (0: none).
import * as THREE from '../../../../vendor/three.js';

export const ROAD_LOOK = { tone: { value: new THREE.Vector3(1, 1, 1) }, leaves: { value: 0 }, worn: { value: 0 },
  // ([cdb polish, 11 Dec] Côte des Brumes' asphalt: sat — the asphalt's saturation (1: as it is; .4: near neutral grey);
  //  leafCanopy — 1: the gutter leaves only under the crowns (the canopy map); hex — 1: the PBR asphalt's hex tiling even
  //  on Balanced, so its cracks don't repeat every 3.5 m)
  sat: { value: 1 }, leafCanopy: { value: 0 }, hex: { value: 0 },
  // ([cdb polish, 11 Dec] patches — 0: the worn roads' cut-in patch rectangles left out (review item 11: they read as hard-edged shadows))
  patches: { value: 1 } };
/** [zwift-look] The ground's: fall leaves on the grass (0–1; the leafLitter effect). */
export const GROUND_LOOK = { litter: { value: 0 } };
