// [zwift-look] The road look's shared shader knobs (graph-world's road surface reads them; the roadLook effect sets
// them): the asphalt's tone (× rgb), how many fall leaves gather at its edges (0–1) and how much lighter the worn
// wheel paths read (0: none).
import * as THREE from '../../../../vendor/three.js';

export const ROAD_LOOK = { tone: { value: new THREE.Vector3(1, 1, 1) }, leaves: { value: 0 }, worn: { value: 0 } };
/** [zwift-look] The ground's: fall leaves on the grass (0–1; the leafLitter effect). */
export const GROUND_LOOK = { litter: { value: 0 } };
