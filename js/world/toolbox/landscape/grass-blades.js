// Toolbox: real grass blades near the rider (fidelity 2, item 6). The picture-card tufts (ground-cover.js) read well from
// 15 m out; closer in, a card is a flat picture. Within BLADE_REACH the lawn gets clumps of tapered blades instead —
// geometry, not cut-outs: no alpha test, depth written, so they shimmer less under TAA and the AO sees them.
//   - one clump: BLADES tapered blades (3 segments + tip each) leaning out from a point
//   - placement, culling, fading and the one draw: GroundCover's (its `geometry` option)
//   - the wind: the shared field (bfWindAt), weighted by height², plus each blade's own flutter
//   - shaded as the ground under them (normal up), dark at the root, bright and sun-lit at the tip
// Cost: Balanced ~600–900 clumps × 5·BLADES triangles within 40 m (one draw), thinning past 16 m and fading over the last 15. Not on Phone.
//
//   const field = new GroundCover({ ..., geometry: bladeClumpGeometry(), material: bladeMaterial(uTime), radius: BLADE_REACH[q] })
import * as THREE from '../../../../vendor/three.js';
import { WIND, WIND_GLSL } from '../atmosphere/wind.js';
import { anchor } from '../core/shader-patch.js';
import { coverFade } from './cover-fade.js';

export const BLADES = 9;
export const BLADE_REACH = { low: 0, balanced: 55, high: 60 };   // ([user 7 Dec: "fade in further out even at gpu cost"] 18 / 26 → 40 m; then "still too close to the rider" → 55 / 60 m)
/** [7 Dec] the blades' fade (GroundCover `fade`): scaled out over the last ~20 m (past the tufts' full-size reach, so the
 *  blades hand over to the tufts rather than to bare ground), and thinned past 20 m to 45 % by the edge. */
export const BLADE_FADE = { from: 38, thin: [20, 55] };

/** One clump of tapered blades round (0, 0, 0), about .3 m tall; uv.y is the height up the blade (0 root, 1 tip). */
/** [7 Dec, grass item 2] past this the clumps are drawn with the far model (every other blade, two segments): a third of
 *  the triangles where a blade is a few pixels. */
export const BLADE_FAR_M = 15;

/** opts (the far model): every — keep every n-th blade (the same blades, in the same places, as the near model's);
 *  rings — the blade's segments + 1 (3 near, 2 far); widen — the kept blades a little wider, the clump as full. */
export function bladeClumpGeometry(blades = BLADES, seed = 1, { every = 1, rings = 3, widen = 1 } = {}) {
  let s = seed;
  const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  const P = [], N = [], U = [], I = [];
  const LV = rings >= 3 ? [0, .35, .7] : [0, .5];   // (the blade's rings, then the tip)
  for (let b = 0; b < blades; b++) {
    const a = b / blades * 6.283 + rnd() * .8, r = .02 + rnd() * .14, x0 = Math.cos(a) * r, z0 = Math.sin(a) * r;
    const h = .24 + rnd() * .22, w = (.016 + rnd() * .01) * widen, lean = .15 + rnd() * .35, face = a + 1.2 + rnd() * .8;
    if (b % every) continue;   // (the same draws taken for a skipped blade: the kept ones are the near model's own)
    const lx = Math.cos(a) * lean * h, lz = Math.sin(a) * lean * h, fx = Math.cos(face), fz = Math.sin(face);
    const base = P.length / 3;
    for (const t of LV) {
      const bend = t * t, cx = x0 + lx * bend, cz = z0 + lz * bend, cy = h * t, hw = w * (1 - t * .75);
      P.push(cx - fx * hw, cy, cz - fz * hw, cx + fx * hw, cy, cz + fz * hw);
      N.push(0, 1, 0, 0, 1, 0); U.push(0, t, 1, t);
    }
    P.push(x0 + lx, h, z0 + lz); N.push(0, 1, 0); U.push(.5, 1);
    for (let k = 0; k < LV.length - 1; k++) { const q = base + k * 2; I.push(q, q + 1, q + 3, q, q + 3, q + 2); }
    const q = base + (LV.length - 1) * 2; I.push(q, q + 1, q + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
  g.setIndex(I);
  return g;
}

/** The blades' material: lit as the ground (normal up), wind in the vertex shader, root-to-tip shading, back-lit tips. */
export function bladeMaterial(uTime) {
  const m = new THREE.MeshStandardMaterial({ color: 0x86b04e, roughness: .9, metalness: 0, side: THREE.DoubleSide });   // (the lawn's green; each clump's own shade from GroundCover's instance colour)
  m.userData.bakeAtRoot = true;   // ([7 Dec] user: "grass and shrubs do not get shadows") the bake read at each clump's root (baked-light.js)
  m.onBeforeCompile = (shader) => {
    shader.uniforms.uTime = uTime; shader.uniforms.uWindDir = WIND.uWindDir; shader.uniforms.uWindK = WIND.uWindK;
    shader.vertexShader = shader.vertexShader.replace(anchor('#include <common>'), '#include <common>\nuniform float uTime;\nvarying float vTip;\n' + WIND_GLSL)
      .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
        vTip = uv.y;
        { vec3 wp = (modelMatrix * vec4(position, 1.)).xyz;
          #ifdef USE_INSTANCING
          wp = (modelMatrix * instanceMatrix * vec4(position, 1.)).xyz;
          #endif
          float k = uv.y * uv.y;
          vec2 o = (bfWindAt(wp.xz, uTime) * .12 + vec2(sin(uTime * 2.3 + wp.x * 1.7 + wp.z * .9), cos(uTime * 1.7 + wp.z * 1.3)) * .03) * k;
          #ifdef USE_INSTANCING
          mat3 R = mat3(instanceMatrix); transformed += transpose(R) * vec3(o.x, 0., o.y) / max(dot(R[0], R[0]), 1e-4);   // (the world's wind, undone of each clump's turn and size)
          #else
          transformed.xz += o;
          #endif
        }`);
    shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nvarying float vTip;')
      .replace(anchor('#include <normal_fragment_begin>'), '#include <normal_fragment_begin>\nnormal = normalize((viewMatrix * vec4(0., 1., 0., 0.)).xyz);')
      .replace(anchor('#include <opaque_fragment>'), `outgoingLight *= mix(.42, 1.1, smoothstep(0., .9, vTip));
        #if NUM_DIR_LIGHTS > 0
          float gB = pow(max(dot(normalize(-vViewPosition), directionalLights[0].direction), 0.), 3.);
          outgoingLight += diffuseColor.rgb * directionalLights[0].color * RECIPROCAL_PI * (vTip * vTip) * (.1 + gB * .8);
        #endif
        #include <opaque_fragment>`);
    coverFade(shader, m);   // ([7 Dec] the fade toward the edge of reach, each frame: cover-fade.js)
  };
  m.customProgramCacheKey = () => 'grass-blades-1';
  return m;
}
