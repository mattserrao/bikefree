// Sheltered water in a town by the sea: harbour basins, a tidal river, a castle's moat. The engine knows the shore from the ground alone, so such water got beaches and breakers like the open coast. A scene asks:
// "stillWater": [{ lat, lon, r }, …] up to six circles (r in metres): inside them no sand on the shore, no surf, a fifth of the waves and no pale reef under the water. The engine only. Off: both shaders stay as they were, to the letter. [shimanami treatment, 24 Dec 2026]
import * as THREE from '../../vendor/three.js';

const MAX = 6;
export const stillUniforms = (list, proj) => (list?.length ? { uStill: { value: Array.from({ length: MAX }, (_, i) => { const q = list[i], p = q ? proj.toLocal(q.lat, q.lon) : null; return new THREE.Vector3(p?.x ?? 1e7, p?.z ?? 1e7, q?.r ?? 1); }) } } : {});
export const STILL_PARS = /* glsl */`uniform vec3 uStill[${MAX}]; float stillAt(vec2 p){ float k = 0.; for (int i = 0; i < ${MAX}; i++) k = max(k, smoothstep(uStill[i].z, uStill[i].z * .88, distance(p, uStill[i].xy))); return k; }
`;
const swap = (g, a, b) => { if (!g.includes(a)) throw new Error(`still-water.js: "${a}" is gone from the shader`); return g.replace(a, b); };
/** the sea's two shaders        pure */
export const stillVertex = (g) => swap(swap(swap(g, 'float calm = ', 'float still_ = stillAt(p), calm = mix(1., .2, still_) * '), 'vec4 b = roller(p, sd, uTime);', 'vec4 b = roller(p, sd, uTime) * (1. - still_);'), '+ run *', '+ (1. - .9 * still_) * run *');
export const stillFragment = (g) => swap(swap(swap(swap(g, 'float calm = ', 'float still_ = stillAt(vP), calm = mix(1., .2, still_) * '), 'vec4 br = roller(vP, sd, uTime);', 'vec4 br = roller(vP, sd, uTime) * (1. - still_);'), 'vec3(.42, .39, .30)', 'mix(vec3(.42, .39, .30), vec3(.10, .12, .10), still_)'), 'float wash = ', 'float wash = (1. - .85 * still_) * ');

// "pavedTown": [{ lat, lon, r }, …] up to four circles: what the map calls built-up is paved from house to house inside them and plain grass outside, in place of the patchwork of lawns, earth and paving (ground.town).
export const pavedUniforms = (list, proj) => (list?.length ? { uPavedT: { value: Array.from({ length: 4 }, (_, i) => { const q = list[i], p = q ? proj.toLocal(q.lat, q.lon) : null; return new THREE.Vector3(p?.x ?? 1e7, p?.z ?? 1e7, q?.r ?? 1); }) } } : {});
export const PAVED_PARS = /* glsl */`uniform vec3 uPavedT[4]; float pavedAt(vec2 p){ float k = 0.; for (int i = 0; i < 4; i++) k = max(k, step(distance(p, uPavedT[i].xy), uPavedT[i].z)); return k; }
`;
