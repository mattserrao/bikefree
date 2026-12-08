// Camera-facing leaf clumps (user, 26 Nov 2026: the near trees' leaf clusters "appear as crosses and aren't as
// convincing — review and rework"; chose "soft camera-facing clumps"). A leaf card no longer has a fixed plane: all
// six of its vertices sit at the clump's centre and carry their corner (aCard: x, y in metres, its roll, 1 if it keeps
// to world up), and the vertex shader opens the card in view space, square to whatever camera draws it — the rider's,
// the impostor bake's, the sun's for its shadow. Seen from anywhere, the crown is overlapping round clumps with no
// edge-on planes and no X where two cards cross. Normals stay spherized from the crown's centre, so the clumps shade as
// one soft volume (lit on the sun's side, dark underneath).
//
//   const C = cardArrays(); pushCard(C, centre, w, h, roll, upright, normal, u0, v0, colour) …; const g = cardGeometry(C)
//   billboardLeaves(material)   patches a leaf material (and returns it); leafDepthMaterial(map) for its shadow
import * as THREE from '../../../../vendor/three.js';
import { anchor, patchShader } from '../core/shader-patch.js';   // [review 27 Nov] T8: a missing shader anchor throws

const CORNERS = [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]], UVS = [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]];

export const cardArrays = () => ({ pos: [], nor: [], uv: [], col: [], card: [], pad: 0 });
// [shrub style, 27 Nov] the leaf texture is two squares tall: the four leaf clusters in its lower half (v 0–0.5: every
// caller's quadrant, (v0 + …) × LEAF_V), four desert-shrub pictures in its upper half (makeLeafTexture). A card names a
// shrub picture by SHRUB_CELL's [u0, v0].
// [tree-growth 8 Dec] three squares tall now: the needle sprays in the top square (NEEDLE_CELL: v0 2–2.5) — the conifers'
// foliage as leaf cards too (makeLeafTexture draws them), so every species is grown and dressed one way (tree-growth.js)
export const LEAF_V = 1 / 3;
export const SHRUB_CELL = { sage: [0, 1.5], broom: [.5, 1.5], tips: [0, 1], twig: [.5, 1] };
/** The conifer foliage cells: a spruce/fir branchlet (flat, dense, drooping), a pine's long-needle tufts, a cedar's or
 *  juniper's scale-leaf fans, a larch's soft tufts. */
export const NEEDLE_CELL = { spruce: [0, 2.5], pine: [.5, 2.5], scale: [0, 2], tuft: [.5, 2] };

/** A card at `c` (Vector3), half sizes w × h (m), turned `roll` in its plane, `upright` to keep its y to world up (a
 *  drooping willow spray, a bush's upright sheet); n: its (spherized) normal; one of the texture's four clusters. */
export function pushCard(C, c, w, h, roll, upright, n, u0, v0, col) {
  for (let j = 0; j < 6; j++) {
    const [sx, sy] = CORNERS[j];
    C.pos.push(c.x, c.y, c.z); C.nor.push(n.x, n.y, n.z); C.col.push(col.r, col.g, col.b);
    C.uv.push(u0 + UVS[j][0] * .5, (v0 + UVS[j][1] * .5) * LEAF_V);
    C.card.push(sx * w, sy * h, roll, upright ? 1 : 0);
  }
  C.pad = Math.max(C.pad, Math.hypot(w, h));
}

/** The cards as a geometry; its bounds padded by the largest card (its vertices sit at the centres). */
export function cardGeometry(C) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(C.pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(C.nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(C.uv, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(C.col, 3));
  g.setAttribute('aCard', new THREE.Float32BufferAttribute(C.card, 4));
  const pad = C.pad;
  g.computeBoundingBox = function () { THREE.BufferGeometry.prototype.computeBoundingBox.call(this); this.boundingBox.expandByScalar(pad); };
  g.computeBoundingSphere = function () { THREE.BufferGeometry.prototype.computeBoundingSphere.call(this); this.boundingSphere.radius += pad; };
  g.computeBoundingBox(); g.computeBoundingSphere();
  g.userData.cards = true;
  return g;
}

/** The vertex code: a card opened in view space about its centre (after the instance and the model-view transform). */
export const CARD_PARS = 'attribute vec4 aCard; uniform float uLeafNear;';
/** [nyc-detail 5 Dec] Near cards fade out: with uLeafNear.value = 1 (a map profile's nearCardFade — NYC) a clump centre inside
 *  ~6 m of the camera shrinks to nothing, so a crown overhead is no longer one solid flat pane (shots B, K). 0: unchanged. */
export const LEAF_NEAR = { value: 0 };
export const CARD_OPEN = /* glsl */`
  {
    #ifdef USE_INSTANCING
    float lcS = length(instanceMatrix[0].xyz);
    #else
    float lcS = 1.;
    #endif
    float lcC = cos(aCard.z), lcN = sin(aCard.z);
    float lcD = length(mvPosition.xyz);
    // ([nyc-alive, review] and a crown overhead, up to ~14 m off, its clumps at most half size: from under an arching avenue
    //  tree the camera-facing clumps had merged into one flat pane over the drive — shot B)
    // ([nyc-alive 2] that only halved it, and only within ~14 m: the pane in shot B is a whole crown's underside, from
    //  overhead out to ~25 m ahead, every clump turned flat to the camera — a ceiling with no sky in it. The elevation
    //  is now measured against world up (the chase camera's pitch had skewed the view-space y), and a clump seen from
    //  below shrinks to a third overhead, easing back by ~30 m, so the underside opens into clumps with sky between)
    vec3 lcU = normalize((viewMatrix * vec4(0., 1., 0., 0.)).xyz);
    float lcE = dot(mvPosition.xyz, lcU) / max(lcD, .001);
    float lcF = smoothstep(1.8, 6.5, lcD) * mix(1., .32 + .68 * smoothstep(8., 30., lcD), smoothstep(.12, .45, lcE));
    // (and a crown hanging low over the way just ahead — in a narrow cone straight down the view, at or above the
    //  horizon, within ~30 m — its clumps to a third too: the rider rides into it, so it can't be one leafy wall)
    lcF *= mix(1., .35, (1. - smoothstep(.16, .3, abs(mvPosition.x) / max(lcD, .001))) * smoothstep(-.03, .05, lcE) * (1. - smoothstep(18., 32., lcD)));
    vec2 lcO = mat2(lcC, lcN, -lcN, lcC) * aCard.xy * lcS * mix(1., lcF, uLeafNear);
    if (aCard.w > .5) {
      // upright: across the view, its y to world up (in view space)
      vec3 lcR = normalize(cross(lcU, vec3(0., 0., 1.)));
      mvPosition.xyz += lcR * lcO.x + lcU * lcO.y;
    } else mvPosition.xy += lcO;
    gl_Position = projectionMatrix * mvPosition;
  }`;

/** Patch a leaf material so its cards open to the camera (chains any onBeforeCompile; idempotent). */
export function billboardLeaves(m) {
  if (m.userData.billboard) return m;
  m.userData.billboard = true;
  const prev = m.onBeforeCompile, prevKey = m.customProgramCacheKey ? m.customProgramCacheKey() : '';
  m.onBeforeCompile = (shader, r) => {
    prev?.call(m, shader, r);
    shader.uniforms.uLeafNear = LEAF_NEAR;
    shader.vertexShader = shader.vertexShader.replace(anchor('#include <common>'), `#include <common>\n${CARD_PARS}`)
      .replace(anchor('#include <project_vertex>'), `#include <project_vertex>\n${CARD_OPEN}`);
  };
  m.customProgramCacheKey = () => `${prevKey}|cards1`;
  return m;
}

/** The leaves' shadow: a depth material cut by the leaf texture, its cards opened to the light. */
export function leafDepthMaterial(map) {
  const m = billboardLeaves(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map, alphaTest: .45, side: THREE.DoubleSide }));
  // [fidelity2] the leaf shape read 2.5 mip levels coarser for the shadow: a crown's shade as soft dapples, not a texel-fine
  // lattice that aliased into a hatch on the road under the trees (Osnabrück, 6 Dec)
  const prev = m.onBeforeCompile, prevKey = m.customProgramCacheKey?.() || '';
  m.onBeforeCompile = (shader, r) => { prev?.call(m, shader, r); shader.fragmentShader = patchShader(shader.fragmentShader, '#include <map_fragment>', '#ifdef USE_MAP\n  diffuseColor *= texture2D( map, vMapUv, 2.5 );\n#endif', 'replace'); };
  m.customProgramCacheKey = () => `${prevKey}|leafdepth-soft`;
  return m;
}
