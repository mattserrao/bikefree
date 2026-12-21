// Toolbox vegetation: the tree engine — one way to draw trees for the whole game (user, 22 Nov 2026: "one tree engine
// for the game"; first used by the rural free-ride maps CNY and SKAN). It follows the methods the research turned up
// (EZ-Tree / three.js TreeGenerator, "fluffy" foliage, instanced LOD forests, impostors):
//   - a kit of trees grown as skeletons (vegetation/upstate-trees.js: curved tapered branches, leaf-cluster cards with
//     spherized normals), each species in variants, near and mid models;
//   - near and mid trees drawn from instanced pools, one per model and tier, re-sorted round the camera as it moves
//     (only the trees in view and in reach: a CPU frustum test per tree, visible ones packed to the front);
//   - beyond the mid tier, impostors: each model photographed from eight sides into one atlas at load (lit as the
//     world is), drawn as camera-facing cards that pick the photo for the side they're seen from — one draw call
//     for every far tree on the map;
//   - LOD without pop-in (user, 22 Nov: "pop-in for trees is distracting"): each tree crosses from tier to tier at
//     its own distance (a jitter from its position, so the swaps are spread out, no ring; a few metres of hysteresis,
//     so a rider stopped at the line doesn't flicker), and when it crosses it dissolves into the other tier over
//     0.6 s — both drawn together with complementary screen-door dither, timed per tree (an instanced attribute:
//     when it swapped, which way), so only the trees that have just swapped are ever dithered. The frustum test has
//     a margin (a turn doesn't uncover gaps); a new tile's impostors dissolve in over a second and a half;
//   - wind in the vertex shader: three sines of rising frequency, scaled by height (tops move most), and a leaf
//     flutter near by; nothing far off.
//
//   const E = new TreeEngine({ renderer, parent, quality, uTime, lights: { hemi, sun }, kit })
//   E.setTile(key, trees)   trees: [{ x, y, z, sp, v, s, rot, tint, hue?: [r, g, b], deep }]  (sp: species name in kit, v: variant, s: scale;
//                           deep: > 30 m from any road — the cards take it sooner)
//   E.removeTile(key); E.tick(camera); E.stats; E.dispose()
import * as THREE from '../../../../vendor/three.js';
import { releaseAfterUpload } from '../core/release.js';   // [gtts memory]
import { WIND, WIND_GLSL } from '../atmosphere/wind.js';
import { billboardLeaves, leafDepthMaterial, CARD_PARS, CARD_OPEN } from './leaf-cards.js';   // (camera-facing leaf clumps)   // (the shared wind: fidelity step 6)
import { decorateTreeMaterial } from '../packs/northern-rockies.js';
import { makeLeafTexture } from './upstate-trees.js';
import { withBarkDetail } from './near-trunks.js';
import { impostorMaterial, ANGLES } from './impostor-material.js';
import { calibrateCards } from './card-match.js';   // [tree-match 29 Nov] the cards' colour matched to their models   // [review 27 Nov] the impostor cards' shader (T14)
import { ruleTrees } from './tree-rules.js';   // [tree-look 30 Nov] the world-wide planting rules (half the trees, 25 % bigger, giants towering)
import { anchor } from '../core/shader-patch.js';   // [review 27 Nov] T8: a missing shader anchor throws
import { BLUE, BLUE_T, BLUE_GLSL, blueNoiseTexture } from './blue-noise.js';   // [tree-depth 3 Dec] the swap's blue-noise dissolve
import { packGeometry } from '../core/mesh-builder.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';
// ([10 Dec, shader/memory review] the impostor atlases' memory budget on laptops and desktops: 95 MB (was 190), × 1.375
//  with the depth cards — Long Valley's colour, normal and depth atlases with their mips came to ~260 MB of GPU memory,
//  the largest single item; half the budget is ~0.71× the texels a side, and the mips still serve the far cards)
const ATLAS_B_DESKTOP = 95e6;

// m: [near end, mid end] per quality; FADE: the crossfade's half width; IMP_END: where the impostors stop (the
// tiles beyond are released anyway)
// (user, 23 Nov: "trees can effectively be 2D" — a rider on a fixed road sees the woods past ~100 m from one side only:
//  the photographed cards take over much sooner than they did (480 m), and a tree deep in the woods, away from every
//  road, sooner still: DEEP of each band)
const BANDS = { low: [55, 150], balanced: [100, 210], high: [130, 280] };
// trees-2d-test (user, 23 Nov: "test trees as 2D … use the tree engine as today"; chose every tree, turned to face
// the camera, always on this branch, every tree-engine map): every tree is its photographed card at any distance (the
// near and mid 3D tiers unused); the shrubs too (user: "shrubs need the same 2D"), within their own reach. Sharper
// photos for the close-up cards.
const TREES_2D = true;
/**
 * The hero woods' colour grade (Camillus Forest, user 24 Nov: "tree tops lighting … not quite right" → "Even, rich
 * gold", "Shaded below, sunlit tops", bushes "mute colours"): a crown's bleached, sun-facing photo held to the same
 * rich gold as the rest (bright texels compressed, the colour put back), the stand's lower storeys darker and a little
 * cooler under the closed canopy, the tops in sun; the understory's reds and greens muted toward the litter's golds and
 * browns. `h`: m above the tree's base. Shared by the 3D bark trunks (near-trunks.js), so a card's trunk and its 3D
 * trunk stay one shade.
 */
export const TREE_GRADE = /* glsl */`
  float treeShade(float h) { return mix(.76, 1., smoothstep(7., 24., h)); }
  vec3 treeCool(float h) { return mix(vec3(.9, .95, 1.05), vec3(1.), smoothstep(7., 24., h)); }
  vec3 treeGrade(vec3 c, float grade, float h) {
    float l = dot(c, vec3(.3, .59, .11));
    if (grade > 1.5) {
      // the understory's reds and greens turned toward the litter's gold and brown (not greyed: greyed, a red bush read pink)
      vec3 g = vec3(1., .7, .34) * l * 1.32;
      c = mix(c, g, .58); l = dot(c, vec3(.3, .59, .11)); c = mix(vec3(l), c, .9);
      return c * .92;
    }
    // (a red maple's or cherry's crown at the woods' edge turned toward the stand's gold, not left a muted pink)
    float redness = clamp((c.r - c.g) * 2.2, 0., 1.) * clamp((c.r - c.b) * 2., 0., 1.);
    c = mix(c, vec3(1., .7, .32) * l * 1.3, .45 * redness);
    c *= mix(1., clamp(.5 / max(l, 1e-3), .58, 1.), smoothstep(.42, .66, l));
    float l2 = dot(c, vec3(.3, .59, .11));
    c = max(vec3(0.), vec3(l2) + (c - vec3(l2)) * 1.22);
    return c * treeShade(h) * treeCool(h);
  }`;
/** A card's trunk cut (a tree given `cut`): the 3D trunk in, the card's trunk out, between these distances (m). */
// [tree-match 29 Nov] (user: "3D trunks farther out") was 55–60 m: the card's flat trunk swapped in the foreground
export const NEAR_TRUNK = [95, 110];
/** A whole card swapped for a 3D model near the camera (a tree given a negative `cut`: the floor's ferns and herbs). */
export const NEAR_PLANT = [11, 14];
/** [zwift-look] The near band per quality, × the map's own (phones: a shorter reach, the cards' memory kept). */
const NEAR_BAND = { low: .55, balanced: 1, high: 1.2, ultra: 1.4 };
const CELL_2D = { low: 128, balanced: 192, high: 256, ultra: 256 };
/** [tree-depth 3 Dec] With the shape in the depth atlas (fitCells + depthCards, desktop), the colour photos at this linear size. */
const COLOUR_SCALE = .75;   // (low: phones — the atlas 88 → 56 MB with its mipmaps, user 23 Nov)
/** [test ride 28 Nov] the grown models' albedo scale that matches them to their photo cards (see the constructor). */
export const NEAR_MATCH = .48;
const DEEP = [.55, .6];  // band scale for a tree > 30 m from any road (t.deep): seen only through the trees in front
const FADE = [15, 50];   // m: each tree swaps at its own distance within ± this of the band's edge
const HYST = 3;          // m: hysteresis at each band's edge
const FT = .6;           // s: a swap's dissolve
// [test ride 28 Nov] "LOD should only be high in a narrow band left and right of the current road": with a corridor
// (the road ridden, setCorridor) only the trees within CORRIDOR_M of it are grown models — every other tree stays its
// card at any distance — and those swap well ahead (REACH × the near band), where a tree is small on screen; the
// dissolve then happens far from the rider instead of in the foreground.
const CORRIDOR_M = 30;   // ([fidelity2, user 6 Dec: "real 3D trees within ~30 m of the road"] 20 → 30)   // ([tree-look 30 Nov] 14 → 20: the trees 25 % bigger — a crown over the road had stayed its magnified card; half as many trees, so about as many grown)
export const REACH = 2.4;
/** [tree-depth 3 Dec] (sizeBands) a tree's near band × its height over the typical tree's, within these; and × the screen's. */
const SIZE_K = [.55, 1.7], RES_K = [.8, 1.2];
/** [perf wave A, #3] the card attributes uploaded by range (iS, the tiers' state, always whole) */
const IMP_RANGED = ['iA', 'iB', 'iT', 'iC', 'iL', 'iH'];
const STEP = 2.5;        // m: the camera moves this far between re-sorts (or turns ~3.5°)
/** A tree's swap jitter (0–1) from its position — the same in the shaders (teJ). */
// (a hash of the position on a 25 cm grid, small numbers only: the GPU's float maths gives the same answer for the
// instanced trees, whose position comes out of their matrices, and the impostors, whose position is an attribute)
const fr = (v) => v - Math.floor(v);
const treeJitter = (x, z) => {
  const qx = Math.floor(x * 4 + .5), qz = Math.floor(z * 4 + .5);
  let a = fr(qx * .1031), b = fr(qz * .1031), c = fr(qx * .1031);
  const d = a * (b + 33.33) + b * (c + 33.33) + c * (a + 33.33); a += d; b += d; c += d;
  return fr((a + b) * c);
};
/** [zwift-look] A tree's lean ([lx, lz]: the top's offset per metre of height, toward the road) as a rotation. */
const _la = new THREE.Vector3();
function leanQ(lean, out) {
  const [lx, lz] = lean, a = Math.atan(Math.hypot(lx, lz));
  if (a < 1e-4) return out.identity();
  return out.setFromAxisAngle(_la.set(lz, 0, -lx).normalize(), a);
}
/** Copy a baked row (a render target's texture) into a row of an atlas target, texel for texel (no blending, no colour
 *  conversion). The atlas's mipmaps are built only with the last row (built after every row they'd cost a full pass each). */
function rowCopier() {
  const mat = new THREE.ShaderMaterial({ uniforms: { t: { value: null }, uSrc: { value: new THREE.Vector4(0, 0, 1, 1) } }, blending: THREE.NoBlending, depthTest: false, depthWrite: false,
    vertexShader: 'uniform vec4 uSrc; varying vec2 vUv; void main() { vUv = uSrc.xy + uv * uSrc.zw; gl_Position = vec4(position.xy, 0., 1.); }',
    fragmentShader: 'uniform sampler2D t; varying vec2 vUv; void main() { gl_FragColor = texture2D(t, vUv); }' });
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat); quad.frustumCulled = false;
  const scene = new THREE.Scene(); scene.add(quad); const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  let first = true;
  // (src: the part of the source to copy, in its uv: [u0, v0, du, dv] — [render wave 4, S8] a small plant's half-size row)
  const copy = (r, tex, atlas, y, h, last, x = 0, w = atlas.width, src = null) => {
    // (the atlas's storage is made with its mip levels on the first copy; the in-between copies skip the rebuild)
    atlas.texture.generateMipmaps = first || last; first = false;
    mat.uniforms.t.value = tex; mat.uniforms.uSrc.value.set(...(src || [0, 0, 1, 1]));
    r.setRenderTarget(atlas); r.setScissorTest(true); r.setViewport(x, y, w, h); r.setScissor(x, y, w, h);
    r.render(scene, cam); r.setScissorTest(false);
    atlas.texture.generateMipmaps = true;
  };
  copy.dispose = () => { quad.geometry.dispose(); mat.dispose(); };
  return copy;
}
   // photos round each tree (cross-blended in the card: no snap as the angle changes)

const TE_GLSL = /* glsl */`
  uniform float uLeaf;
  attribute vec2 aFade;   // (instanced) when this tree swapped tier (the world clock), and 1 steady / 2 fading in / 3 fading out
  varying float vKeep0; varying float vKeep1;
  float teLin(float d, float a, float b) { return clamp((d - a) / max(b - a, 1e-3), 0., 1.); }
  float teJ(vec2 p) { vec2 q = floor(p * 4. + .5); vec3 p3 = fract(vec3(q.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }`;
/** A tile's trees' bounding box (centre and half sizes in x, z), for the re-sort's skip test. */
function tileBounds(list) {
  if (!list.length) return null;
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
  for (const t of list) { if (t.x < x0) x0 = t.x; if (t.x > x1) x1 = t.x; if (t.z < z0) z0 = t.z; if (t.z > z1) z1 = t.z; }
  return { cx: (x0 + x1) / 2, cz: (z0 + z1) / 2, hx: (x1 - x0) / 2, hz: (z1 - z0) / 2 };
}
/** A tier's swap dissolve (per tree: aFade) and the wind, patched into a material. */
function engineMaterial(material, uTime, leaf, key, ft = FT, blue = false) {
  const prev = material.onBeforeCompile, prevKey = material.customProgramCacheKey ? material.customProgramCacheKey() : '';
  material.onBeforeCompile = (shader, r) => {
    prev?.call(material, shader, r);
    shader.uniforms.uTime = uTime; shader.uniforms.uLeaf = { value: leaf ? 1 : 0 }; shader.uniforms.uWindDir = WIND.uWindDir; shader.uniforms.uWindK = WIND.uWindK;
    if (blue) { BLUE.value ||= blueNoiseTexture(); shader.uniforms.uBlue = BLUE; shader.uniforms.uBlueT = BLUE_T; }
    shader.vertexShader = shader.vertexShader.replace(anchor('#include <common>'), `#include <common>\n${TE_GLSL}${WIND_GLSL}${leaf || !/uniform float uTime/.test(shader.vertexShader) ? '\nuniform float uTime;' : ''}${blue ? '\nvarying float vTJ;' : ''}`)
      .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
        {
          #ifdef USE_INSTANCING
          vec3 teO = (modelMatrix * instanceMatrix * vec4(0., 0., 0., 1.)).xyz;
          #else
          vec3 teO = (modelMatrix * vec4(0., 0., 0., 1.)).xyz;
          #endif
          float teD = length(teO.xz - cameraPosition.xz);
          vKeep0 = 1.; vKeep1 = 1.;${blue ? '\n          vTJ = teJ(teO.xz);   // [tree-depth] this tree\'s offset into the blue noise (its card reads the same)' : ''}
          #ifdef USE_INSTANCING
          float teK = clamp((uTime - aFade.x) / ${ft.toFixed(2)}, 0., 1.);
          if (aFade.y > 2.5) vKeep1 = 1. - teK; else if (aFade.y > 1.5) vKeep0 = teK;   // dissolving out / in
          #endif
          // wind: three sines, rising in frequency, the tops moving most (height² over the model's ~20 m)
          float hk = clamp(position.y / 20., 0., 1.4); hk *= hk;
          float ph = teO.x * .05 + teO.z * .043;
          float sw = sin(uTime * 1.1 + ph) * .6 + sin(uTime * 2.3 + ph * 1.7) * .3 + sin(uTime * 4.7 + ph * 2.9 + position.x) * .1;
          // (the shared wind: the crown leans downwind with the gusts, the sines its sway about that — atmosphere/wind.js)
          vec2 teW = bfWindAt(teO.xz, uTime);
          transformed.xz += (teW * (.3 + .12 * sw) + vec2(sw * .06, sw * .03)) * hk;
          if (uLeaf > .5 && teD < 160.) transformed += normal * sin(uTime * 9. + position.x * 3.1 + position.z * 2.7 + position.y) * .05 * (1. - teD / 160.);
        }`);
    shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying float vKeep0; varying float vKeep1;${blue ? `\nvarying float vTJ;${BLUE_GLSL}` : ''}`)
      .replace(anchor('#include <clipping_planes_fragment>'), `#include <clipping_planes_fragment>
        {
          // complementary screen-door dither: the tier fading in keeps where the one fading out drops
          ${blue ? 'float teDz = vKeep0 >= 1. && vKeep1 >= 1. ? .5 : teBN(vTJ);   // ([pixel reads, 4 Dec] read only while fading) [tree-depth] blue noise, offset per tree (the card: impostor-material.js)' : 'float teDz = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))));'}
          if (vKeep0 <= 1. - teDz || vKeep1 <= teDz) discard;
        }`);
  };
  // ([perf pass, 8 Dec] the leaves' near and mid sets build the same source: one program — the tier was in the key only to
  //  tell them apart. The wood keeps it: the near set's bark detail makes it a different shader)
  material.customProgramCacheKey = () => `w1-${prevKey}|tree-engine-4-${leaf ? 'l' : key}-${ft}${blue ? '-b' : ''}`;
  return material;
}

/**
 * The leaf-cluster cards' material: the leaf texture alpha-tested, two-sided. Its alpha is scaled up with the mip
 * level (as the far tree cards do), so a far cluster keeps its fill instead of thinning to a speckle of dots.
 */
/** The per-instance swap attribute (aFade) on a pool's geometry, sized to its instances. */
function fadeAttr(im, n) {
  const g = im.geometry, a = g.attributes.aFade;
  if (a && a.count >= n) return;
  const at = new THREE.InstancedBufferAttribute(new Float32Array(n * 2), 2); at.setUsage(THREE.DynamicDrawUsage);
  g.setAttribute('aFade', at);
}

/** A copy of a kit's own material to wrap per tier (its shader hooks kept), remembering the original (the
 *  impostor photos use the original: no fade). */
function ownCopy(m) {
  const c = m.clone();
  c.onBeforeCompile = m.onBeforeCompile; if (m.customProgramCacheKey) c.customProgramCacheKey = m.customProgramCacheKey;
  c.userData.orig = m;
  return c;
}

/** Is the screen multisampled? Alpha to coverage only where it is: without MSAA some GPUs (Apple's, so every
 *  iPhone on Light) dither the coverage into a speckle of see-through pixels all over the leaves. */
function hasMSAA(renderer) {
  // (and never on iPhone / iPad: even under MSAA their GPUs dither alpha to coverage — user, 23 Nov: "static looking
  //  foliage", see-through dots all over the near leaves)
  const nav = globalThis.navigator, ios = !!nav && (/iPhone|iPad|iPod/.test(nav.userAgent || '') || (/Macintosh/.test(nav.userAgent || '') && nav.maxTouchPoints > 1));
  if (ios) return false;
  if (typeof renderer?.bfMSAA === 'boolean') return renderer.bfMSAA;   // [render wave 1, S1] frames through a multisampled post target
  try { const gl = renderer?.getContext(); return !!gl && gl.getParameter(gl.SAMPLES) > 1; } catch { return false; }
}

/** [render wave 2, V3] canopy light: the fill (linear luminance, in the leaves' own hue) added where a crown is
 *  darkest, fading out by .2 (impostors and near models alike), and how strongly the sun shines through leaves when
 *  it's behind them (× the sun's colour). */
export const CANOPY_LIFT = .03;
/**
 * [leaf ink, 29 Nov] (user: "test leaves on trees with an outline … more pop or contrast from trees. Be ready to roll
 * back"): a dark line round every leaf cluster's edge, on the cards (their photo's soft alpha edge) and the grown
 * models (each leaf card's own alpha edge). Strength 0–1; 0 turns it off with no other change (the roll-back).
 * Cost: a handful of instructions in two shaders, no texture reads, passes or memory.
 */
// ([crown outline, 30 Nov] rolled back to 0 — user: "the odd outline tree crowns have": the dark line round every
//  cluster read as a cartoon outline on the crowns, not as depth. The code stays: a value above 0 turns it back on)
export const LEAF_INK = { value: 0 };
// ([cdb polish 2, 12 Dec] review item 44, "pale undersides on the crowns": a map's profile.leafUnder, 0–1) in the impostor
//  atlas's photos, the leaves facing down — the crown's underside, lit only by the hemisphere's ground colour and the sky
//  from below, which read pale against the shaded mass — darkened by up to this much. 0: the photos as before (other maps)
export const LEAF_UNDER = { value: 0 };
export const CANOPY_TRANS = .4;
// ([japan, 16 Dec] light held in blossom: petals are thin and pale, so a cherry in flower stays bright in its own shade, where
//  the leaves' shading turned it grey. A map's scene sets it (vegetation.petalGlow, 0–1); only pale pink leaves take it. 0: none)
export const PETAL_GLOW = { value: 0 };
const PETAL_GLSL = `
      { float teR = max(diffuseColor.r, .01), teP = smoothstep(.06, .16, (teR - diffuseColor.g) / teR) * smoothstep(.22, .36, diffuseColor.b / teR) * smoothstep(.04, .12, teR) * uPetalGlow;   // ([tokyo marquee] by the colour's hue, not its brightness: petals in the crown's shade are petals too — they had gone grey)
        vec3 teQ = diffuseColor.rgb / max(1., teR); teQ = mix(teQ, vec3(1., .74, .8) * (.4 + .6 * teQ.r), .2); outgoingLight = mix(outgoingLight, max(outgoingLight, teQ * vec3(1.02, .96, .98) * (.6 + .34 * smoothstep(-.7, .8, dot(normal, (viewMatrix * vec4(0., 1., 0., 0.)).xyz)))), teP); }`;

function leafMaterial(map, a2c = false, opaque = false, taa = false, sheen = 0, round = 0) {
  // alpha to coverage: under MSAA the cut-out edges get the multisample's soft coverage, not a stair-stepped cut (only
  // with MSAA on — see hasMSAA; a plain alpha test without it, and in the impostor atlas's bake)
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, map, alphaTest: .45, alphaToCoverage: a2c, side: THREE.DoubleSide, roughness: .9 });
  // ([fidelity2] tried: three's hashed alpha under the TAA — the grown crowns came out darker than their cards (the
  //  hash opened them to their shaded insides), so the near leaves keep the cut; the cards take the stochastic edge)
  m.userData.teCrown = { value: 5 };
  const size = map.image?.width || 512;
  m.onBeforeCompile = (shader) => {
    shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <alphatest_fragment>'), `
      #ifdef USE_MAP
        vec2 teTx = vMapUv * ${size.toFixed(1)};
        float teLod = max(0., .5 * log2(max(dot(dFdx(teTx), dFdx(teTx)), dot(dFdy(teTx), dFdy(teTx)))));
        diffuseColor.a = min(1., diffuseColor.a * (1. + teLod * .35));
      #endif
      #include <alphatest_fragment>`);
    if (!opaque) shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nuniform float uLeafInk; float teInkA = 1.;')
      .replace(anchor('vec2 teTx = vMapUv'), 'teInkA = diffuseColor.a; vec2 teTx = vMapUv');
    if (!opaque) shader.uniforms.uLeafInk = LEAF_INK;
    shader.uniforms.uPetalGlow = PETAL_GLOW;
    shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nuniform float uPetalGlow;')
      // [tokyo marquee, 19 Dec] petals keep their own hue: the leaf photos are green, and green over pink is grey (half of every cherry's crown)
      .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
      #if defined(USE_COLOR) || defined(USE_COLOR_ALPHA)
        { float pV = max(vColor.r, .01), pH = smoothstep(.06, .16, (pV - vColor.g) / pV) * smoothstep(.22, .36, vColor.b / pV) * min(1., uPetalGlow * 4.); vec3 pL = vec3(.2126, .7152, .0722);
          diffuseColor.rgb = mix(diffuseColor.rgb, vColor.rgb * (.5 + .75 * dot(diffuseColor.rgb, pL) / max(dot(vColor.rgb, pL), .01)), pH); }
      #endif`).replace(anchor('#include <opaque_fragment>'), `${PETAL_GLSL}\n#include <opaque_fragment>`);
    // [central park feedback, 19 Dec 2026] sheen: the clumps' own leaves turned a little each way, so some flash in the sun; light through them when it's behind; depth under and inside the crown
    if ((sheen > 0 || round > 0) && !opaque) shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), `#include <common>\n${HASH_GLSL}`).replace(anchor('#include <opaque_fragment>'), `
      #if NUM_DIR_LIGHTS > 0
        { vec3 shL = directionalLights[0].direction, shV = normalize(vViewPosition), shC = directionalLights[0].color; float shT = dot(diffuseColor.rgb, vec3(.3, .6, .1)); vec2 shQ = floor(vMapUv * 96.); float h1 = hw21(shQ), h2 = hw21(shQ + 17.);
          vec3 shU = (viewMatrix * vec4(0., 1., 0., 0.)).xyz, shN = normalize(normal + (vec3(h1, h2, fract(h1 * 91.7)) - .5) * .9); float up = dot(normal, shU), lit = smoothstep(-.25, .6, dot(normal, shL));
          outgoingLight *= mix(1., mix(.56, 1.16, smoothstep(-.7, .7, up * .6 + dot(normal, shL) * .7)), ${round.toFixed(2)});
          outgoingLight += shC * (pow(max(dot(shN, normalize(shL + shV)), 0.), 26.) * .16 * lit * ${sheen.toFixed(2)});
          outgoingLight += diffuseColor.rgb * shC * (pow(max(-dot(shV, shL), 0.), 3.) * .5 * ${sheen.toFixed(2)}); }
      #endif
      #include <opaque_fragment>`);
    // (the impostor atlas: a leaf that passes the test is fully opaque there, so the cards' edges un-premultiply to
    //  the leaf's own colour — a part-alpha texel had come out brightened: a glowing outline on the far trees)
    // ([tree detail 29 Nov] and in the bake, the clusters drawn apart: a leaf card's soft edge darkened (each cluster
    //  outlined by its own shade), and the leaves deeper in the crown — seen through its gaps — darker than the ones on
    //  its face (teCrown: the crown's half width; the bake camera stands 200 m out). Load time only: the photos carry it)
    if (opaque) {
      shader.uniforms.teCrown = m.userData.teCrown; shader.uniforms.uLeafUnder = LEAF_UNDER;
      shader.fragmentShader = shader.fragmentShader
        .replace(anchor('#include <common>'), '#include <common>\nuniform float teCrown; uniform float uLeafUnder; float teEdge = 1.;')
        .replace(anchor('vec2 teTx = vMapUv'), 'teEdge = diffuseColor.a; vec2 teTx = vMapUv')
        .replace(anchor('#include <opaque_fragment>'), `
          outgoingLight *= mix(.8, 1., smoothstep(.5, 1., teEdge)) *   /* ([crown outline, 30 Nov] .55 → .8: each cluster's dark rim in the photos read as an outline) */ mix(1., .6, smoothstep(-.3, .7, (vViewPosition.z - 200.) / max(teCrown, 1.)));
          outgoingLight *= 1. - uLeafUnder * (1. - smoothstep(-.55, .15, normal.y));   /* ([cdb polish 2] the underside: the bake camera is level, so view y is up) */
          diffuseColor.a = 1.0;
          #include <opaque_fragment>`);
    }
    // [render wave 2, V3] canopy light on the grown near models (not in the atlas bake: the photos stay neutral, the
    // impostor shader adds the same at run time)
    else shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <opaque_fragment>'), `
      {
        outgoingLight *= 1. - uLeafInk * .7 * (1. - smoothstep(.5, .85, teInkA));   // ([leaf ink] the leaf card's edge)
        float teL = dot(outgoingLight, vec3(.2126, .7152, .0722));
        float teA = max(dot(diffuseColor.rgb, vec3(.2126, .7152, .0722)), 2e-3);
        outgoingLight += diffuseColor.rgb / teA * (${CANOPY_LIFT.toFixed(3)} * (1. - smoothstep(.0, .2, teL)));
        #if NUM_DIR_LIGHTS > 0
          float teB = pow(max(dot(normalize(-vViewPosition), directionalLights[0].direction), 0.), 5.);
          outgoingLight += diffuseColor.rgb * directionalLights[0].color * RECIPROCAL_PI * (${CANOPY_TRANS.toFixed(2)} * teB * (1. - smoothstep(.06, .4, teL)));
          // ([vivid] a crown's edge leaves lit round the rim when you look toward the sun, as the cards)
          float teRim = pow(1. - abs(dot(normalize(normal), normalize(vViewPosition))), 2.) * pow(max(dot(normalize(-vViewPosition), directionalLights[0].direction), 0.), 5.);
          outgoingLight += (diffuseColor.rgb * 2. + .25) * directionalLights[0].color * RECIPROCAL_PI * .28 * teRim;
        #endif
      }
      #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => `tree-engine-leaf-9-${size}${(sheen > 0 || round > 0) && !opaque ? `-s${sheen}r${round}` : ''}${opaque ? '-opaque' : ''}`;
  return billboardLeaves(m);   // (the cards open to whichever camera draws them: leaf-cards.js)
}

/**
 * [test ride 28 Nov] The corridor for setCorridor from a world's path: `place(s, out)` puts out.pos at s metres along
 * the ridden path; points every `step` m from `back` behind `p` to the engine's near reach ahead.
 */
export function corridorAlong(engine, place, p, { back = 30, step = 8 } = {}) {
  if (!engine?.nearM) return null;
  const ahead = engine.nearM * engine.reach * (engine.sizeBands ? SIZE_K[1] * RES_K[1] : 1) + engine.corridorM + 20, out = corridorAlong._o ||= { pos: new THREE.Vector3(), fwd: new THREE.Vector3(), flat: new THREE.Vector3() };
  const pts = [];
  for (let s = Math.max(0, p - back); s <= p + ahead; s += step) { place(s, out); pts.push(out.pos.x, out.pos.z); }
  return pts;
}

/** [route QC, 20 Dec 2026] A model's reach: the farthest any of its vertices stands from the trunk, in bins of half a metre of height (model units),
 *  up to 12 m. A broad tree's low limbs (trunks v2: the saman, the oak) reach far wider than its crown's table size says. */
export function lowReach(geos, binM = .5, n = 24) {
  const r = new Float32Array(n);
  for (const g of geos) {
    const p = g?.attributes?.position; if (!p) continue;
    for (let i = 0; i < p.count; i++) { const y = p.getY(i), b = Math.floor(y / binM); if (b < 0 || b >= n) continue; const d = Math.hypot(p.getX(i), p.getZ(i)); if (d > r[b]) r[b] = d; }
  }
  return r;
}

/** How much a tree at d m from the road's middle must shrink (1: not at all; 0: it can't stand there) so that nothing of it below 5.2 m comes
 *  within 4 m of the middle (the lane and the rider's shoulder). s, sy: its scale across and up. */
export function laneFit(e, d, s, sy, clearM = 4, headM = 5.2) {
  if (!e?.reach) return 1; let k = 1; const room = d - clearM;
  if (room <= 0) return 0;
  for (let b = 0; b < e.reach.length; b++) { if ((b * .5) * sy >= headM) break; const R = e.reach[b] * s; if (R > room) k = Math.min(k, room / R); }
  return k;
}

export class TreeEngine {
  // (scene: the world's scene — [tree detail 29 Nov] its environment light, for the atlas's photos)
  constructor({ renderer, parent, quality = 'balanced', uTime, lights, kit, shadows = false, near = 0, nearMarked = false, scene = null, releaseModels = false, depthCards = false, angles = 0, blue = false, fitCells = false, evenSpecies = false, standShade = 0, thinFar = null, sizeBands = false, steadyFar = false, volume = 0, reach = 0, corridorM = 0, swapS = 0, sheen = 0, nearRound = 0, fine = false }) {
    // [central park feedback, 19 Dec 2026] a scene's "trees": reach (the 3D trees along the road out to nearM × this; 2.4), corridorM (and this far to each side of it, m; 30), swapS (the swap's dissolve, s; .6),
    // sheen (0–1: the near leaves catch the sun, and glow against it), nearRound (0–1: the 3D crowns' undersides and shaded sides darker, their sunny side brighter; `volume` does it for the cards)
    this.reach = reach || REACH; this.corridorM = corridorM || CORRIDOR_M; this.swapS = swapS || FT; this.sheen = +sheen || 0; this.nearRound = +nearRound || 0;
    // [tree-depth 3 Dec] (user: "try 1–4 … only in the CNY map", from the SmartImposter-WebGPU review — Project doc
    // claude/smartimposter-review.md), each off unless a map's profile.trees turns it on; laptops and desktops only
    // (phones keep today's cards and memory):
    //   depthCards — each photo's depth baked beside it (a half-size 8-bit atlas) and written by the card, so a crown is
    //                a solid shape in the depth buffer: it meets the ground, the road, the rider and the next crown where
    //                a real one would, instead of cutting through them along a flat sheet;
    //   angles     — photos round each tree (12 today): more, so a card's turn from one photo to the next is smaller as
    //                you ride past (the atlas budget grows with them, so each photo keeps its size);
    //   blue       — the near/card swap's dissolve from a blue-noise tile, offset per tree (both sides of the swap).
    const nav0 = globalThis.navigator, ua0 = nav0?.userAgent || '';
    const phone = /iPhone|iPad|iPod|Android|Mobile/.test(ua0) || (/Macintosh/.test(ua0) && nav0?.maxTouchPoints > 1);
    this.angles = !phone && angles > 0 ? Math.round(angles) : ANGLES;
    this.depthCards = !!depthCards && !phone && !renderer.capabilities?.logarithmicDepthBuffer;
    this.blue = !!blue;
    // [tree-depth 3 Dec, ideas 1–6 of the review's further suggestions] (user: "Implement ideas 1-6 on this test branch")
    //   fitCells    — each tree's photos in a cell of its own shape; with depthCards, its outline from the full-size depth
    //                 atlas and the colour smaller (ideas 1, 2);
    //   standShade  — far cards in a dense stand darker low in the crown and on the shaded side (0–1; idea 3);
    //   thinFar     — [start m, end m, share dropped by the end]: the far forest thinned, each tree by its own hash (idea 4);
    //   sizeBands   — the near band by the tree's size (and the screen's), not one distance for all (idea 5);
    //   evenSpecies — the kinds' photos brought part-way to one brightness (idea 6)
    this.fine = !!fine; this.fitCells = !!fitCells; this.evenSpecies = !!evenSpecies; this.standShade = +standShade || 0;
    this.thinFar = Array.isArray(thinFar) && thinFar.length === 3 ? thinFar : null; this.sizeBands = !!sizeBands;
    this.steadyFar = !!steadyFar;
    this.volume = +volume || 0;   // [Long Valley visual pass, 9 Dec] (?look=photo) cards shaded as round crowns: impostor-material.js   // ([flashing, 8 Dec] far cards: their coverage from the photo's own (mip) alpha, not the sharpened edge — impostor-material.js)
    // [osn-v2a] nearMarked: only the trees a planner flags `near` join the near band (a scene's routeWoods: its own
    // grown woods by the path; the scene's other trees stay their cards)
    this.nearMarked = nearMarked;
    this.releaseModels = releaseModels;   // ([gtts memory] the route maps: the grown models' CPU copy dropped once uploaded)
    this.renderer = renderer; this.worldScene = scene; this.shadows = shadows; this.parent = parent; this.uTime = uTime; this.kit = kit;
    // [zwift-look] a near band (m) where a tree is its grown model — the leaf-cluster cards and limbs the card was
    // photographed from — and not the flat card (user, 25 Nov: "crowns built from many leaf-cluster sprites … near the
    // road, impostors beyond"); 0: every tree its card (TREES_2D as before). A map sets it (profile.trees.nearM).
    this.nearM = TREES_2D ? (NEAR_BAND[quality] ?? 1) * near : 0;
    const [b0, b1] = BANDS[quality] || BANDS.balanced;
    this.b0 = b0; this.b1 = b1;
    this.group = new THREE.Group(); this.group.name = 'Trees (tree engine)'; parent.add(this.group);
    this.leafTexture = makeLeafTexture(quality === 'low' ? 256 : fine ? 1024 : 512, !!fine);   // ([tree pilot] fine: a scene's trees.look)
    // materials: per tier, wood and leaves; the near tier also for the understory (fading out at the near end)
    // without MSAA (Light: every phone) the screen-door dissolves read as speckle round the trees' edges (user, 23 Nov:
    // "speckled tree edges"): far shorter there — a swap in 0.2 s, a new tile's cards in 0.35 s
    this.msaa = hasMSAA(renderer);
    // [fidelity2] frames resolved by the TAA (desktops): the cards' edges and the swaps' dissolves stochastic in time, so
    // the long, soft dissolves and edges come back without MSAA
    this.taa = !this.msaa && !!renderer?.bfTAA;
    this.ft = this.msaa || this.taa ? this.swapS : .2; this.tileIn = this.msaa || this.taa ? 1.5 : .35;
    if (this.taa) this.blue = true;
    const wood = (key) => engineMaterial((this.nearM && key === 'w0' ? withBarkDetail : (m) => m)(decorateTreeMaterial(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95 }), { uTime })), uTime, false, key, this.ft, this.blue);
    const leaves = (key) => engineMaterial(leafMaterial(this.leafTexture, this.msaa, false, this.taa, this.sheen, this.nearRound), uTime, true, key, this.ft, this.blue);
    this.mats = [{ wood: wood('w0'), leaves: leaves('l0') }, { wood: wood('w1'), leaves: leaves('l1') }];
    // [test ride 28 Nov] "trees redraw as different colours" at the near band's edge: measured on CNY (the same view
    // drawn all cards, then all grown models), a grown crown came out ~25 % brighter than its own photo card (sRGB,
    // the same hue) — the live leaves' lighting (environment light, the leaf flutter's open faces) against the
    // photo's (most of it in the bright end, which the tone curve compresses: an albedo of ~0.5 brings a crown's mean
    // colour to its card's). The grown models are toned to their cards (NEAR_MATCH), so a tree keeps its colour as it swaps.
    for (const t of this.mats) for (const m of [t.wood, t.leaves]) { m.envMapIntensity = 0; m.color.setScalar(NEAR_MATCH); m.userData.noBake = true; }
    // [tree-match 29 Nov] (noBake) the grown models kept out of the baked light, as their cards are: measured on the
    // Erie Canal, a model at the swap sat under its own crown's blob in the bake ("under a deck or a crown": the sun
    // cut ~90 %, the sky light ~45 %) — dark against its card — then, inside the canopy map round the rider, lit by its
    // sun flecks: the user's "dark, then lit up close" (29 Nov). Live shadows still fall on them near the rider.
    // the models: every (species, variant) an entry; the understory near-only entries
    this.entries = []; this.index = new Map(); this._own = new Map();
    for (const [name, sp] of Object.entries(kit.species)) sp.variants.forEach((tiers, v) => this._entry(`${name}:${v}`, [tiers[0], tiers[1]], false));
    for (const [name, g] of Object.entries(kit.understory)) this._entry(`${name}:0`, [g.isBufferGeometry ? { wood: g, leaves: null } : g], true);
    this.tiles = new Map(); this._born = new Map();
    this._lights = lights; this._impostors(lights, quality);
    this.stats = { near: 0, mid: 0, far: 0 };
    this._at = null; this._dir = new THREE.Vector3();
    this._frustum = new THREE.Frustum(); this._m = new THREE.Matrix4(); this._sphere = new THREE.Sphere();
  }

  _entry(key, tiers, nearOnly) {
    const e = { key, nearOnly, pools: [], box: null };
    tiers.forEach((t, tier) => {
      if (!t) return;
      // ([gtts memory] the grown models' vertices are read only for the boxes below, before any upload: their CPU copy
      //  goes once the GPU has them — marked before the pools add their per-instance attribute)
      if (this.releaseModels && !nearOnly) for (const g of [t.wood, t.leaves]) if (g) releaseAfterUpload(packGeometry(g));   // ([10 Dec, memory pass] packed too: normals and colours in bytes)   // (trees only: the understory's models are the scatter's too)
      const parts = [];
      for (const [part, geo] of [['wood', t.wood], ['leaves', t.leaves]]) {
        if (!geo) continue;
        // a kit can bring its own material (a scene pack's tuned look): wrapped once with the engine's wind
        let mat = this.mats[tier][part];
        if (part === 'wood' && t.material) {
          // a kit's own material: wrapped once (a copy: the original stays as the kit made it, for the impostor photos)
          mat = this._own.get(t.material.uuid); if (!mat) { this._own.set(t.material.uuid, (mat = engineMaterial(ownCopy(t.material), this.uTime, false, `own${this._own.size}`, this.ft, this.blue))); mat.userData.noBake = true; }
        }
        const im = new THREE.InstancedMesh(geo, mat, 16);
        im.count = 0; im.visible = false; im.frustumCulled = false; im.name = `Trees ${key} ${part} ${tier ? 'mid' : 'near'}`;
        im.castShadow = this.shadows && tier === 0 && !nearOnly; im.receiveShadow = this.shadows && !nearOnly;   // ([7 Dec] user: "grass and shrubs do not get shadows": the understory takes only the bake)
        if (nearOnly) im.userData._rs = 1;   // (graph-world receiveOnAdd leaves it as set)
        if (part === 'leaves' && geo.userData.cards) im.customDepthMaterial = (this._leafDepth ||= leafDepthMaterial(this.leafTexture));   // (its shadow: the clumps opened to the sun)
        im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.setColorAt(0, new THREE.Color(1, 1, 1));
        fadeAttr(im, 16);
        this.group.add(im); parts.push(im);
      }
      e.pools[tier] = parts;
      if (tier === 0) {
        const b = new THREE.Box3(); for (const g of [t.wood, t.leaves]) if (g) { if (!g.boundingBox) g.computeBoundingBox(); b.union(g.boundingBox); } e.box = b;   // (kept from before a release: a rebuilt engine — setQuality — reuses the released models)
        // ([zwift-look] the crown's own box — its leaves — for the canopy shade: crownsNear)
        if (t.leaves) { if (!t.leaves.boundingBox) t.leaves.computeBoundingBox(); e.leafBox = t.leaves.boundingBox.clone(); }
        e.reach = lowReach([t.wood, t.leaves]);   // ([route QC, 20 Dec 2026] how far its wood and leaves reach out at each height: a tree beside the road is kept out of the lane by it)
      }
    });
    e.i = this.entries.length; this.entries.push(e); this.index.set(key, e);
  }

  // ------------------------------------------------------------------ impostors
  /** Photograph every tree entry from ANGLES sides (lit as the world) into one atlas: a row per entry. */
  _impostors(lights, quality) {
    const ANGLES = this.angles;   // [tree-depth] (the map's own count: 12 unless it asks for more)
    const list = this.entries.filter((e) => TREES_2D || !e.nearOnly), max = this.renderer.capabilities?.maxTextureSize || 4096;
    // (user, 23 Nov: "On high, still have the same crashing issues" — High's 256 px cells made a 3072 × 13824 atlas,
    // ~226 MB with its mipmaps, on a phone): the atlas kept to a memory budget, a phone's or tablet's far smaller
    const nav = globalThis.navigator, ua = nav?.userAgent || '', mobile = /iPhone|iPad|iPod|Android|Mobile/.test(ua) || (/Macintosh/.test(ua) && nav.maxTouchPoints > 1);
    // ([tester feedback 29 Nov] more shapes and kinds: ~120 rows on CNY — the desktop budget raised a little, and the
    //  rows laid out in blocks side by side once a single column would pass the GPU's texture height: a row's cell
    //  had been capped at maxTextureSize ÷ rows, 136 px)
    // [render wave 4, S8] the small plants (the understory, a shrub or sapling under ~4.5 m) at half size: four to a
    // row's slot (two across, two up), so the atlas's rows go to the trees — the cells come out sharper for the same memory
    const small = (e) => e.nearOnly || e.box.max.y < 4.5;
    // each entry's photo frame: half its widest reach about the trunk, and its top (the same for every atlas)
    for (const [row, e] of list.entries()) { const b = e.box; e.imp = { row, half: Math.max(-b.min.x, b.max.x, -b.min.z, b.max.z) * 1.02, top: b.max.y * 1.01 }; }
    // [tree-depth 3 Dec] (ideas 1 and 2, a map that asks: fitCells) the depth atlas carries each photo's shape — its
    // coverage, at full size — and the colour and normals go smaller (COLOUR_SCALE): the silhouette is what reads
    // ("what the picture depends on is the depth and coverage, not the colour": SmartImposter's asset study)
    const shape = this.fitCells && this.depthCards && !mobile;
    const sC = shape ? (quality === 'high' ? .9 : COLOUR_SCALE) : 1;   // ([fidelity2] High's photos sharper: .75 → .9 of the shape's size)
    let W, H, cell, cols = 1, per = 1;
    if (this.fitCells) {
      // [tree-depth 3 Dec] (idea 1: "fit each tree's picture to its shape") each entry's frame as wide and tall as its
      // tree — its own aspect, 2 × half : top — so a texel covers as much of the tree across as up (a square cell had
      // squeezed a tall tree's height into the width of a squat one's); the same area as before for each entry (a small
      // plant a quarter), laid on shelves by height. The memory: colour (× sC²), normals (half the colour), and with
      // `shape` the RG8 shape atlas at full size — all with their mipmaps — within one budget
      const bytesPer = shape ? 4 * sC * sC + 4 * sC * sC / 4 + 2 : this.depthCards && !mobile ? 4 + 1 + .5 : mobile ? 4 : 5;
      const budgetB = (mobile ? 56e6 : ATLAS_B_DESKTOP * (this.depthCards ? 1.375 : 1.25) * (this.fine ? 1.5 : 1)) / 1.34;   // ([tree pilot] fine: larger photos, as a kind's doubles are gone)
      const areaOf = (e) => small(e) ? .25 : 1, A = list.reduce((a, e) => a + areaOf(e), 0);
      let base = Math.sqrt(budgetB / bytesPer / (ANGLES * Math.max(1, A)));
      base = Math.min(base, (CELL_2D[quality] || 192) * (this.fine ? 1.6 : 1.15));
      for (let tries = 0; tries < 20; tries++, base *= .96) {
        const r8 = (v) => Math.max(16, Math.round(v / 8) * 8);
        for (const e of list) {
          const asp = Math.min(2.5, Math.max(.4, 2 * e.imp.half / e.imp.top)), a = base * Math.sqrt(areaOf(e));
          e._cw = r8(a * Math.sqrt(asp)); e._ch = Math.min(r8(a / Math.sqrt(asp)), max);
        }
        // shelves: tallest first, left to right, a new shelf when the row of photos won't fit across
        const order = [...list].sort((a, b) => b._ch - a._ch || a.imp.row - b.imp.row);
        const area = list.reduce((a, e) => a + e._cw * ANGLES * e._ch, 0), widest = Math.max(...list.map((e) => e._cw * ANGLES));
        W = Math.min(max, Math.max(widest, Math.ceil(Math.sqrt(area) / 8) * 8));
        let x = 0, y = 0, sh = 0;
        for (const e of order) {
          const w = e._cw * ANGLES;
          if (x + w > W) { y += sh; x = 0; sh = 0; }
          e._px = [x, y, e._cw, e._ch]; x += w; sh = Math.max(sh, e._ch);
        }
        H = y + sh;
        // (the budget is the atlases' real size — the shelves' gaps included: a first try counted only the photos and
        //  came out ~25 % over, 316 MB against 250 on High)
        if (H <= max && W * H * bytesPer * 1.34 <= budgetB * 1.34) break;
      }
      cell = Math.max(...list.map((e) => e._ch));
      this.fitStats = { base: Math.round(base), W, H };
    } else {
      const nSmall = list.filter(small).length, slots = list.length - nSmall + Math.ceil(nSmall / 4);
      // ([tree-depth] more photos a tree: the budget grows with them on laptops and desktops, so each photo keeps its size)
      const budgetPx = (mobile ? 56e6 : ATLAS_B_DESKTOP * ANGLES / 12) / (4 * 1.34), fit = Math.floor(Math.sqrt(budgetPx / (ANGLES * Math.max(1, slots))) / 8) * 8;
      cell = TREES_2D ? Math.max(64, Math.min(CELL_2D[quality] || 192, fit, Math.floor(max / ANGLES))) : quality === 'low' ? 64 : quality === 'ultra' ? 192 : quality === 'high' ? 160 : 128;
      cols = Math.max(1, Math.min(Math.floor(max / (cell * ANGLES)), Math.ceil(slots * cell / max))); per = Math.ceil(slots / cols);
      W = cell * ANGLES * cols; H = cell * per;
      // each entry's place: its slot (column block, row in it), and for a small plant its quarter; px: x, y, cell w, h
      const RW = cell * ANGLES;
      let slot = 0, q = 4;
      for (const e of list) {
        if (small(e)) { if (q >= 4) { q = 0; e._slot = slot++; } else e._slot = slot - 1; e._q = q++; }
        else { e._slot = slot++; e._q = -1; }
        const bx = Math.floor(e._slot / per) * RW, by = (e._slot % per) * cell;
        e._px = e._q < 0 ? [bx, by, cell, cell] : [bx + (e._q & 1) * RW / 2, by + (e._q >> 1) * cell / 2, cell / 2, cell / 2];
      }
    }
    this.atlasCols = cols; this.atlasPer = per; this.rows = list.length;
    const RW = Math.max(...list.map((e) => e._px[2])) * ANGLES, RH = Math.max(...list.map((e) => e._px[3]));
    const r = this.renderer, prev = { target: r.getRenderTarget(), autoClear: r.autoClear, color: r.getClearColor(new THREE.Color()), alpha: r.getClearAlpha(), scissor: r.getScissorTest() };
    r.autoClear = false;
    const copy = rowCopier();
    const scene = new THREE.Scene();
    const hemi = new THREE.HemisphereLight(lights?.hemi?.color || 0xffffff, lights?.hemi?.groundColor || 0x666655, lights?.hemi?.intensity ?? 1.2);
    const sun = new THREE.DirectionalLight(lights?.sun?.color || 0xffffff, lights?.sun?.intensity ?? 1.6);
    scene.add(hemi, sun, sun.target);
    // [tree detail 29 Nov] the world's environment (sky) light in the photos too, as the grown models have it: without
    // it the photos lacked the sky's blue fill and card-match.js made it up with a ~2× blue gain on every card, which
    // turned shaded and brown crowns grey-green against the sky (the "grey crowns", e.g. CNY black cherry)
    const ws = this.worldScene;
    if (ws?.environment) { scene.environment = ws.environment; scene.environmentIntensity = ws.environmentIntensity ?? 1; }
    const sunDir = lights?.sun ? lights.sun.position.clone().sub(lights.sun.target.position).normalize() : new THREE.Vector3(.3, .8, .4).normalize();
    const cam = new THREE.OrthographicCamera(-1, 1, 1, 0, .1, 400);
    /**
     * [tree-depth 3 Dec] One pass of photos into one atlas (the colour, the normals and the depth were three copies of
     * this loop): every entry from ANGLES sides, a row at a time in a small target, each row copied into the atlas at
     * `f` × the layout's size. o: { f, rt (the atlas's options), samples, clear: [hex, alpha], mat(im) → material,
     * before(e), after(e, rowRT, cw, ch) }.
     */
    const pass = (o) => {
      const atlas = new THREE.WebGLRenderTarget(Math.round(W * o.f), Math.round(H * o.f), { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, ...o.rt });
      if (o.rt?.format) r.initRenderTarget?.(atlas);   // (its storage made now, with its mip levels: the row copies turn mipmaps off until the last)
      const rw = Math.round(RW * o.f), rh = Math.round(RH * o.f);
      const row = new THREE.WebGLRenderTarget(rw, rh, { generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, samples: o.samples || 0, ...(o.rt?.format ? { format: o.rt.format } : {}) });
      if (o.srgb) atlas.texture.colorSpace = row.texture.colorSpace = THREE.SRGBColorSpace;
      r.setClearColor(o.clear[0], o.clear[1]);
      list.forEach((e, i) => {
        const cw = Math.round(e._px[2] * o.f), ch = Math.round(e._px[3] * o.f), { half, top } = e.imp;
        r.setRenderTarget(row); r.setScissorTest(false); r.setViewport(0, 0, rw, rh); r.clear(); r.setScissorTest(true);
        const g = [];
        for (const im of e.pools[0]) { const m = new THREE.Mesh(im.geometry, o.mat(im)); g.push(m); scene.add(m); }
        o.before?.(e);
        cam.left = -half; cam.right = half; cam.top = top; cam.bottom = 0; cam.updateProjectionMatrix();
        for (let k = 0; k < ANGLES; k++) {
          const a = k / ANGLES * Math.PI * 2;
          cam.position.set(Math.sin(a) * 200, 0, Math.cos(a) * 200); cam.lookAt(0, 0, 0);
          // the light keeps its place in the world: the tree turns, not the sun (one angle's photo is one side lit)
          sun.position.copy(sunDir).multiplyScalar(100);
          r.setViewport(k * cw, 0, cw, ch); r.setScissor(k * cw, 0, cw, ch);
          r.render(scene, cam);
        }
        for (const m of g) scene.remove(m);
        o.after?.(e, row, cw, ch, rw);
        copy(r, row.texture, atlas, Math.round(e._px[1] * o.f), ch, i === list.length - 1, Math.round(e._px[0] * o.f), ANGLES * cw, [0, 0, ANGLES * cw / rw, ch / rh]);
      });
      row.dispose();
      return atlas;
    };
    // [render wave 4, S7x] each entry's silhouette (its photos' covered texels, read back per row): the card's outline
    // trimmed to it (tree-engine impGeo: five widths up the card), so the empty corners — most of a tree card's lower
    // half is sky either side of the trunk — aren't drawn and discarded
    // ([tree-depth 3 Dec] and, idea 6, the photos' mean brightness: lum, linear, over their covered texels)
    const readRow = (e, row, cw, ch, rw) => {
      const px = new Uint8Array(rw * ch * 4); r.readRenderTargetPixels(row, 0, 0, rw, ch, px);
      const band = [0, 0, 0, 0]; let lum = 0, n = 0, cov = 0;
      const lin = (v) => Math.pow(v / 255, 2.2);
      for (let y = 0; y < ch; y += 2) {
        const b = Math.min(3, Math.floor(y / ch * 4));
        for (let x = 0; x < ANGLES * cw; x += 2) {
          const k = (y * rw + x) * 4; if (px[k + 3] < 6) continue;
          cov++;
          const w = Math.abs((x % cw + .5) / cw - .5) * 2; if (w > band[b]) band[b] = w;
          if (px[k + 3] > 200) { lum += .2126 * lin(px[k]) + .7152 * lin(px[k + 1]) + .0722 * lin(px[k + 2]); n++; }
        }
      }
      const m = .06;
      e.imp.hull = [band[0], Math.max(band[0], band[1]), Math.max(band[1], band[2]), Math.max(band[2], band[3]), band[3]].map((w) => Math.min(1, w + m));
      e.imp.lum = n ? lum / n : 0; e.imp.cover = cov / Math.max(1, Math.ceil(ch / 2) * Math.ceil(ANGLES * cw / 2));
    };
    const woodM = decorateTreeMaterial(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95 }), { uTime: { value: 0 } });
    const leafM = leafMaterial(this.leafTexture, false, true);
    // (laptops and desktops: the photos taken with 4× MSAA — smoother leaf edges in the atlas, so a near card's
    //  crown isn't a staircase of texels: user, 24 Nov)
    // [evidence 27 Nov] the photos are taken a row at a time in a small target (with the MSAA and the depth buffer the
    // drawing needs) and each row copied into the atlas, which keeps neither; the mipmaps are built once, not per photo
    // (both stored sRGB-encoded — the hardware encodes on write and decodes on read, the same 4 bytes a texel: as linear
    //  8-bit, a crown's shaded leaves had ~10 of 255 levels, blotchy and banded, its blue a handful of steps)
    const rt = pass({ f: sC, samples: mobile ? 0 : 4, srgb: true, clear: [0x000000, 0], mat: (im) => im.material.map ? leafM : im.material.userData.orig || woodM,
      before: (e) => { leafM.userData.teCrown.value = e.imp.half; }, after: readRow });
    const [aW, aH] = [rt.width, rt.height];
    this.atlasSize = [aW, aH];
    // [tree-depth 3 Dec] (idea 6, a map that asks: evenSpecies) the species' photos brought part-way to one brightness —
    // the square root of the way to the trees' median, within ±~18 % — so a dark hemlock and a pale birch keep their
    // character but a stand of mixed kinds doesn't read as a patchwork; applied to the tree's tint, so its card and its
    // grown model change together (card-match.js then matches them as before)
    if (this.evenSpecies) {
      const lums = list.filter((e) => !small(e) && e.imp.lum > 0).map((e) => e.imp.lum).sort((a, b) => a - b), med = lums[lums.length >> 1] || 0;
      for (const e of this.entries) e.lumGain = med && e.imp?.lum > 0 && !small(e) ? Math.min(1.18, Math.max(.85, Math.sqrt(med / e.imp.lum))) : 1;
    }
    // [fidelity step 6] the impostors' normals (laptops and desktops): every photo again at half size, each texel the
    // tree's own normal (its frame, unturned) — so a card turned to its tree's rotation is lit for the sun where it
    // really is, not where it was in the photo (a turned tree had its lit side turned with it); phones keep the photos
    let rtN = null, rtD = null;
    if (!mobile) {
      const cN = Math.max(32, cell >> 1), fN = this.fitCells ? sC / 2 : cN / cell;
      const NV = 'varying vec3 vN; varying vec2 vUv; void main() { vN = normalize(mat3(modelMatrix) * normal); vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }';
      const woodN = new THREE.ShaderMaterial({ vertexShader: NV, fragmentShader: 'varying vec3 vN; varying vec2 vUv; void main() { gl_FragColor = vec4(normalize(vN) * .5 + .5, 0.); }' });
      const NVC = `${CARD_PARS} varying vec3 vN; varying vec2 vUv; void main() { vN = normalize(mat3(modelMatrix) * normal); vUv = uv; vec4 mvPosition = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * mvPosition; ${CARD_OPEN} }`;
      const leafN = new THREE.ShaderMaterial({ uniforms: { map: { value: this.leafTexture } }, side: THREE.DoubleSide, vertexShader: NVC,
        fragmentShader: 'uniform sampler2D map; varying vec3 vN; varying vec2 vUv; void main() { if (texture2D(map, vUv).a < .45) discard; vec3 n = normalize(vN) * (gl_FrontFacing ? 1. : -1.); gl_FragColor = vec4(n * .5 + .5, 1.); }' });
      // [tree-match 29 Nov] the alpha a leaf mask: leaves (and the empty sky round them) 1, wood 0 — the cards' canopy
      // light is the leaves' only (impostor-material.js)
      rtN = pass({ f: fN, clear: [0x8080ff, 1], mat: (im) => im.material.map ? leafN : woodN });
      woodN.dispose(); leafN.dispose();
      // [tree-depth 3 Dec] each photo's depth (laptops and desktops, a map that asks: depthCards): how far each texel's
      // surface stands in front of (> .5) or behind (< .5) the card's own plane through the trunk, over the crown's half
      // width. The card moves its pixel along the view ray by that and writes the depth (impostor-material.js), so a
      // crown stands in the depth buffer as a solid. Two bytes a texel: R the depth × coverage, G the coverage — so the
      // filtering and the mips average only covered texels (the card divides them back out); at half size, or with
      // `shape` at full size, where G is the card's outline
      if (this.depthCards) {
        const uHalf = { value: 1 };
        // (the bake camera stands 200 m out on the axis: a texel's distance from the trunk's plane is 200 − its view depth)
        const DF = 'uniform float uHalf; varying float vZ; void main() { gl_FragColor = vec4(clamp((200. + vZ) / uHalf * .5 + .5, 0., 1.), 1., 0., 1.); }';
        const woodD = new THREE.ShaderMaterial({ uniforms: { uHalf }, vertexShader: 'varying float vZ; void main() { vec4 mvPosition = modelViewMatrix * vec4(position, 1.); vZ = mvPosition.z; gl_Position = projectionMatrix * mvPosition; }', fragmentShader: DF });
        const leafD = new THREE.ShaderMaterial({ uniforms: { uHalf, map: { value: this.leafTexture } }, side: THREE.DoubleSide,
          vertexShader: `${CARD_PARS} varying float vZ; varying vec2 vUv; void main() { vUv = uv; vec4 mvPosition = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * mvPosition; ${CARD_OPEN} vZ = mvPosition.z; }`,
          fragmentShader: 'uniform float uHalf; uniform sampler2D map; varying float vZ; varying vec2 vUv; void main() { if (texture2D(map, vUv).a < .45) discard; gl_FragColor = vec4(clamp((200. + vZ) / uHalf * .5 + .5, 0., 1.), 1., 0., 1.); }' });
        rtD = pass({ f: shape ? 1 : fN, rt: { format: THREE.RGFormat }, samples: shape ? 4 : 0, clear: [0x000000, 0], mat: (im) => im.material.map ? leafD : woodD, before: (e) => { uHalf.value = e.imp.half; } });
        woodD.dispose(); leafD.dispose();
      }
    }
    this.normAtlas = rtN; this.depthAtlas = rtD; this.shapeFromDepth = shape; this.bakeSun = sunDir.clone();
    r.setScissorTest(prev.scissor); r.autoClear = prev.autoClear; r.setClearColor(prev.color, prev.alpha); r.setRenderTarget(prev.target);
    const sz = new THREE.Vector2(); r.getSize(sz); r.setViewport(0, 0, sz.x, sz.y);
    woodM.dispose(); leafM.dispose(); copy.dispose();
    const bytes = (t, b) => t ? t.width * t.height * b * 1.34 : 0;
    this.atlasMB = Math.round((bytes(rt, 4) + bytes(rtN, 4) + bytes(rtD, 2)) / 1e5) / 10;
    this.atlasCover = Math.round(list.reduce((a, e) => a + (e.imp.cover || 0) * e._px[2] * e._px[3], 0) / list.reduce((a, e) => a + e._px[2] * e._px[3], 0) * 1000) / 1000;
    this.atlas = rt;
    // the card: a unit quad standing on its base, turned to the camera about its vertical axis in the shader
    // ([render wave 4, S7x] five rungs up the card, each trimmed in the shader to the entry's silhouette there)
    const geo = new THREE.InstancedBufferGeometry(), P = [], U = [], I = [];
    for (let k = 0; k <= 4; k++) { P.push(-.5, k / 4, 0, .5, k / 4, 0); U.push(0, k / 4, 1, k / 4); if (k) { const a = (k - 1) * 2; I.push(a, a + 1, a + 3, a, a + 3, a + 2); } }
    geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); geo.setIndex(I);
    // each row's place in the atlas (x, y, cell w, cell h: of the atlas's size) and its card's five widths (× its half)
    const LT = new Float32Array(this.rows * 3 * 4);
    for (const e of list) {
      const [x, y, cw, ch] = e._px, h = e.imp.hull || [1, 1, 1, 1, 1], o = e.imp.row * 12;
      LT.set([x / W, y / H, cw / W, ch / H, h[0], h[1], h[2], h[3], h[4], 0, 0, 0], o);
    }
    this.atlasRects = new THREE.DataTexture(LT, 3, this.rows, THREE.RGBAFormat, THREE.FloatType);
    this.atlasRects.minFilter = this.atlasRects.magFilter = THREE.NearestFilter; this.atlasRects.needsUpdate = true;
    this.impGeo = geo; this.impCap = 0;
    const [b0, b1] = [this.b0, this.b1];
    this.impMat = impostorMaterial(rt.texture, this.rows, aW, aH, this);   // [review 27 Nov] vegetation/impostor-material.js
    // ([tree-depth] this.angles, this.depthAtlas and this.blue ride along in `this`: impostor-material.js reads them)
    this.impMesh = new THREE.Mesh(geo, this.impMat);
    this.impMesh.frustumCulled = false; this.impMesh.name = 'Trees (impostors)';
    this.group.add(this.impMesh);
  }
  /**
   * Leafy live shadows from the near trees (user, 24 Nov — Zwift parity, desktop High: "scenery shadows near the
   * rider"): the impostors drawn into the sun's shadow map too, each card turned to face the light (in the shadow pass
   * cameraPosition is the light's) and cut by its photo's alpha, so the dappled shade under the crowns falls on the
   * rider and the road. The shadow box is the world's small live one round the rider.
   */
  castShadows(on) {
    if (!this.impMesh) return;
    this.impMesh.castShadow = !!on;
    this.impMesh.userData.dynamic = !!on;   // (the bake's sweep leaves dynamic things casting live)
    this.impMesh.userData.bake = false;
    if (!on || this.impMesh.customDepthMaterial) return;
    const src = this.impMat;
    // [tree-shadow-lod 28 Nov] (user: "LOD changes result in changes in shadows trees cast on the road" — chose
    // option 1): every tree's live shadow is its card's, whichever way the tree is drawn. The near grown models cast
    // none, so a tree swapping to its model had lost its shadow, and got it back in the card's shape on the way out.
    // In the shadow pass the card casts whenever the tree stands (iS.y: 1–3 a card, 4 its grown model), in full —
    // no swap dissolve (the tile's own fade-in kept).
    const vs = src.vertexShader.replace(anchor('#include <fog_pars_vertex>'), '').replace(anchor('#include <fog_vertex>'), '')
      .replace(anchor('vKeep = (iS.y > 2.5 ? 1. - k : iS.y > 1.5 ? k : 1.) *'), 'vKeep = 1. *')
      .replace(anchor('if (iS.y < .5 || iS.y > 3.5 ||'), 'if (iS.y < .5 ||')
      // ([tree-depth] the far thinning measured from the camera, not from the light: every tree casts)
      .replace(/vKeep \*= smoothstep\(-\.04, 0\., teJ[^\n]*\[thin far\]/, '');
    this.impMesh.customDepthMaterial = new THREE.ShaderMaterial({
      uniforms: src.uniforms, vertexShader: vs,
      fragmentShader: /* glsl */`
        #include <packing>
        uniform sampler2D uAtlas; varying vec2 vUv; varying vec2 vUv2; varying float vBlend; varying float vKeep; varying float vOut; varying float vTint;
        void main() {
          vec4 c = mix(texture2D(uAtlas, vUv), texture2D(uAtlas, vUv2), vBlend);
          if (c.a < .5 || vKeep < .5) discard;
          gl_FragColor = packDepthToRGBA(gl_FragCoord.z);
        }`,
    });
  }
  /** Rebuild the impostors' instance data from every tile's trees (on tile changes only: the data is static). */
  _rebuildImpostors() {
    let n = 0; for (const t of this.tiles.values()) n += t.length;
    if (n > this.impCap) {
      this.impCap = Math.ceil(n * 1.3);
      this.iA = new Float32Array(this.impCap * 4); this.iB = new Float32Array(this.impCap * 4); this.iT = new Float32Array(this.impCap); this.iS = new Float32Array(this.impCap * 2); this.iC = new Float32Array(this.impCap); this.iL = new Float32Array(this.impCap * 2); this.iH = new Float32Array(this.impCap * 3);
      this.impGeo.setAttribute('iH', new THREE.InstancedBufferAttribute(this.iH, 3));
      this.impGeo.setAttribute('iL', new THREE.InstancedBufferAttribute(this.iL, 2));
      this.impGeo.setAttribute('iC', new THREE.InstancedBufferAttribute(this.iC, 1));
      this.impGeo.setAttribute('iA', new THREE.InstancedBufferAttribute(this.iA, 4)); this.impGeo.setAttribute('iB', new THREE.InstancedBufferAttribute(this.iB, 4)); this.impGeo.setAttribute('iT', new THREE.InstancedBufferAttribute(this.iT, 1));
      this.impGeo.setAttribute('iS', new THREE.InstancedBufferAttribute(this.iS, 2)); this.impGeo.attributes.iS.setUsage(THREE.DynamicDrawUsage);
      // (three.js caps an instanced geometry's draw at the instance count its attributes had the first time it was
      //  drawn — geometry._maxInstanceCount, set once — so after the buffers grew, every tree past the first build's
      //  count went undrawn: whole woods bare, worst where the most tiles stream in after the start — a laptop's or
      //  desktop's 2.3 km — user, 24 Nov: "large portions of the trees of the forest don't load")
      delete this.impGeo._maxInstanceCount;
    }
    let k = 0;
    this._blocks = new Map(); this._free = [];
    // ([2 Dec] no trees yet and so no buffers — a phone's first tiles can stream in bare: nothing to write; the attribute
    //  lines below threw "clearUpdateRanges" of undefined, from the frame loop)
    if (!this.impGeo.attributes.iA) { this._used = 0; this.impGeo.instanceCount = 0; this.stats.far = 0; return; }
    for (const [key, list] of this.tiles) {
      const k0 = k;
      k = this._writeCards(key, list, k);
      this._blocks.set(key, { start: k0, len: k - k0 });
    }
    this._used = k;
    this.impGeo.instanceCount = k;
    for (const a of IMP_RANGED) this.impGeo.attributes[a].clearUpdateRanges?.();
    this.impGeo.attributes.iA.needsUpdate = true; this.impGeo.attributes.iB.needsUpdate = true; this.impGeo.attributes.iT.needsUpdate = true; this.impGeo.attributes.iS.needsUpdate = true; this.impGeo.attributes.iC.needsUpdate = true; this.impGeo.attributes.iL.needsUpdate = true; this.impGeo.attributes.iH.needsUpdate = true;
    this._at = null;   // (the tiers: a re-sort now)
    this.stats.far = k;
  }

  /** A tile's cards written from slot k on (its trees with a photo); returns the next free slot. */
  _writeCards(key, list, k) {
    const born = this._born.get(key) ?? -99;
    for (const t of list) {
      const e = t.e; if (!e.imp) continue;
      this.iA.set([t.x, t.y, t.z, t.rot], k * 4); this.iB.set([e.imp.half * 2 * t.s, e.imp.top * t.sy, e.imp.row, t.tint + 10 * (t.grade || 0)], k * 4); this.iT[k] = born; this.iC[k] = t.cut || 0; this.iL[k * 2] = t.lean ? t.lean[0] : 0; this.iL[k * 2 + 1] = t.lean ? t.lean[1] : 0;
      const H = t.hue; this.iH[k * 3] = H ? H[0] : 1; this.iH[k * 3 + 1] = H ? H[1] : 1; this.iH[k * 3 + 2] = H ? H[2] : 1;
      this.iS[k * 2] = t.ts ?? -1e9; this.iS[k * 2 + 1] = t.tier === 2 ? 1 : 0; t.ik = k; k++;
    }
    return k;
  }
  /** [hitch pass 30 Nov] The card arrays grown to fit `need` (×1.5), their contents copied over (a typed-array copy, not
   *  every card rewritten); the new buffers go up whole on the next draw. */
  _growImpostors(need) {
    const cap = Math.ceil(need * 1.5), A = this.impGeo.attributes;
    const grow = (name, k, dyn) => { const a = new Float32Array(cap * k); if (this[name]) a.set(this[name]); this[name] = a;   // ([2 Dec] an array not made yet: a set(null) threw — seen at Long Valley's orchards)
      const at = new THREE.InstancedBufferAttribute(a, k); if (dyn) at.setUsage(THREE.DynamicDrawUsage); this.impGeo.setAttribute(name, at); };
    grow('iA', 4); grow('iB', 4); grow('iT', 1); grow('iS', 2, true); grow('iC', 1); grow('iL', 2); grow('iH', 3);
    this.impCap = cap;
    delete this.impGeo._maxInstanceCount;   // (see _rebuildImpostors: three caps the draw at the first count it saw)
    void A;
  }
  /**
   * [perf wave A, #3] The cards of the tiles that came or went since the last update, in place: a tile keeps a block of
   * slots; a gone tile's slots are collapsed (width 0, not drawn) and freed for the next tile that fits; a new tile takes
   * a free block or the end. Only those slots are uploaded (addUpdateRange). It had rewritten and re-sent every card on
   * the map for each tile that streamed in (~30 ms at 12k cards, up to once a second while riding).
   * The whole rebuild (which also compacts) when the slots run out or a third of them have gone free.
   */
  _updateImpostors() {
    const keys = this._dirtyKeys; this._dirtyKeys = new Set();
    if (!this._blocks || !keys?.size) return this._rebuildImpostors();
    const ranges = [];
    const free = (key) => {
      const b = this._blocks.get(key); if (!b) return;
      this._blocks.delete(key);
      for (let k = b.start; k < b.start + b.len; k++) { this.iB[k * 4] = 0; this.iB[k * 4 + 1] = 0; this.iS[k * 2 + 1] = 0; }
      if (b.len) { this._free.push({ start: b.start, len: b.len }); ranges.push([b.start, b.len]); }
    };
    for (const key of keys) free(key);
    let freeTotal = this._free.reduce((a, f) => a + f.len, 0);
    for (const key of keys) {
      const list = this.tiles.get(key); if (!list) continue;
      let n = 0; for (const t of list) if (t.e.imp) n++;
      let start = -1;
      const fi = this._free.findIndex((f) => f.len >= n);
      if (fi >= 0) { const f = this._free[fi]; start = f.start; f.start += n; f.len -= n; freeTotal -= n; if (!f.len) this._free.splice(fi, 1); }
      else {
        // ([hitch pass 30 Nov] grown in place, not rebuilt; [6 Dec] and made, when the first trees come after a bare
        //  start had left the buffers unmade under a non-zero cap — the update threw on a missing attribute, each frame)
        if (this._used + n > this.impCap || !this.impGeo.attributes.iA) this._growImpostors(Math.max(this._used + n, this.impCap));
        start = this._used; this._used += n;
      }
      this._writeCards(key, list, start);
      this._blocks.set(key, { start, len: n });
      if (n) ranges.push([start, n]);
    }
    if (freeTotal > this._used * .5 && this._used > 4000) return this._rebuildImpostors();   // ([hitch pass] .34 → .5: compacted less often)
    this.impGeo.instanceCount = this._used;
    const A = this.impGeo.attributes;
    for (const a of IMP_RANGED) { const at = A[a]; for (const [st, n] of ranges) at.addUpdateRange(st * at.itemSize, n * at.itemSize); at.needsUpdate = true; }
    A.iS.needsUpdate = true;   // (all of it: the tiers' modes change anywhere, every re-sort — small)
    this._at = null;
    this.stats.far = this._used - freeTotal;
  }

  // ------------------------------------------------------------------ tiles
  /**
   * [zwift-look] The crowns near (x, z) (within R, square), for the canopy shade (toolbox/atmosphere/canopy-shade.js):
   * { x, y, z, r, cy (crown centre above the base), ry (half depth), cb (crown bottom above the base), dens } — from each
   * tree's model's leaf box, scaled; a leaning crown sits out over its lean. Understory and leafless pieces skipped.
   */
  crownsNear(x, z, R) {
    const out = [];
    for (const list of this.tiles.values()) for (const t of list) {
      if (t.e.nearOnly || Math.abs(t.x - x) > R || Math.abs(t.z - z) > R) continue;
      // (a kit whose near model has no separate leaves — a pack's one-piece trees: the whole model, its crown taken as
      //  the top two-thirds)
      const lb = t.e.leafBox || t.e.box; if (!lb) continue;
      const sy = t.sy ?? t.s, top = lb.max.y * sy, bot = Math.max(0, (t.e.leafBox ? lb.min.y : lb.max.y * .34) * sy);
      if (top - bot < 1.5) continue;
      const cy = (top + bot) / 2, lx = t.lean ? t.lean[0] * cy : 0, lz = t.lean ? t.lean[1] * cy : 0;
      const r = Math.max(lb.max.x - lb.min.x, lb.max.z - lb.min.z) * .5 * t.s;
      out.push({ x: t.x + lx, y: t.y, z: t.z + lz, r: r * .85, cy, ry: (top - bot) / 2, cb: bot + (top - bot) * .15, dens: .92 });
    }
    return out;
  }
  /**
   * [tree-depth 3 Dec] Every crown within R (square) of (x, z) as [x, z, r, dens], lazily, a tile at a time (the canopy
   * sky light's gap map: toolbox/atmosphere/canopy-light.js). The same crowns as crownsNear, without their heights.
   */
  *crownDiscs(x, z, R) {
    const o = [0, 0, 0, .92];
    for (const list of this.tiles.values()) {
      const bb = list._bb || (list._bb = tileBounds(list));
      if (bb && (Math.abs(bb.cx - x) > R + bb.hx || Math.abs(bb.cz - z) > R + bb.hz)) continue;
      for (const t of list) {
        if (t.e.nearOnly || Math.abs(t.x - x) > R || Math.abs(t.z - z) > R) continue;
        const lb = t.e.leafBox || t.e.box; if (!lb) continue;
        const sy = t.sy ?? t.s, top = lb.max.y * sy, bot = Math.max(0, (t.e.leafBox ? lb.min.y : lb.max.y * .34) * sy);
        if (top - bot < 1.5) continue;
        const cy = (top + bot) / 2;
        o[0] = t.x + (t.lean ? t.lean[0] * cy : 0); o[1] = t.z + (t.lean ? t.lean[1] * cy : 0);
        o[2] = Math.max(lb.max.x - lb.min.x, lb.max.z - lb.min.z) * .5 * t.s * .85;
        yield o;
      }
    }
  }

  setTile(key, trees) {
    // [tree-look 30 Nov] the world-wide rules (tree-rules.js), once per list, in place: every planner's trees thinned to
    // half and grown, the giants towering — the caller's own list (shadow proxies, canopy shade) follows
    ruleTrees(trees, (t) => { const e = this.index.get(`${t.sp}:${t.v || 0}`); return e ? e.box.max.y * (t.sy ?? t.s) : 0; });
    const list = [];
    for (const t of trees) {
      const e = this.index.get(`${t.sp}:${t.v || 0}`); if (!e) continue;
      const j = treeJitter(t.x, t.z);
      list.push({ ...t, e, ik: -1, j0: (j - .5) * 2 * FADE[0], j1: (j - .5) * 2 * FADE[1], sy: t.sy ?? t.s, tint: (t.tint ?? 1) * (e.lumGain || 1), r: Math.max(e.box.max.x - e.box.min.x, e.box.max.z - e.box.min.z) * .5 * t.s, h: e.box.max.y * (t.sy ?? t.s) });
    }
    // a tile that comes while the ride is under way dissolves in (its impostors; the first tiles are there at once)
    this._born.set(key, this._started && this.uTime.value > 3 ? this.uTime.value : -99);
    this.tiles.set(key, list);
    this.tileVersion = (this.tileVersion || 0) + 1;   // ([tree-depth] the canopy sky light redraws when it changes)
    (this._dirtyKeys ||= new Set()).add(key);
    this._dirty = true; this._at = null;
  }
  removeTile(key) { this._born.delete(key); if (this.tiles.delete(key)) { this.tileVersion = (this.tileVersion || 0) + 1; (this._dirtyKeys ||= new Set()).add(key); this._dirty = true; this._at = null; } }

  /**
   * [test ride 28 Nov] The road being ridden, as a polyline of points [x0, z0, x1, z1, …] from a little behind the
   * rider to past the near band's reach (null: none — the near band is a ring round the camera, as before).
   */
  setCorridor(pts) {
    this.corridor = pts && pts.length >= 4 ? pts : null;
    if (this.corridor) { let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity; for (let i = 0; i < pts.length; i += 2) { x0 = Math.min(x0, pts[i]); x1 = Math.max(x1, pts[i]); z0 = Math.min(z0, pts[i + 1]); z1 = Math.max(z1, pts[i + 1]); } this._cbb = [x0 - this.corridorM - 4, z0 - this.corridorM - 4, x1 + this.corridorM + 4, z1 + this.corridorM + 4]; }
  }
  /** Distance (m, in plan) from (x, z) to the corridor (Infinity outside its box). */
  _corridorD(x, z) {
    const P = this.corridor, b = this._cbb;
    if (x < b[0] || x > b[2] || z < b[1] || z > b[3]) return Infinity;
    let best = Infinity;
    for (let i = 0; i + 3 < P.length; i += 2) {
      const ax = P[i], az = P[i + 1], dx = P[i + 2] - ax, dz = P[i + 3] - az, L = dx * dx + dz * dz;
      const t = L > 0 ? Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / L)) : 0;
      const ex = ax + dx * t - x, ez = az + dz * t - z, d = ex * ex + ez * ez;
      if (d < best) best = d;
    }
    return Math.sqrt(best);
  }

  /** [tree-depth] (sizeBands) the drawing buffer's height over 1080 px, within RES_K. */
  _resK() {
    const v = this._rsz ||= new THREE.Vector2(); this.renderer.getDrawingBufferSize?.(v);
    return v.y > 0 ? Math.min(RES_K[1], Math.max(RES_K[0], v.y / 1080)) : 1;
  }
  /** [tree-depth] (sizeBands) the map's typical tree height (m): the median of the loaded trees', found once there are some. */
  _typicalH() {
    if (this._href) return this._href;
    const hs = [];
    for (const list of this.tiles.values()) for (let i = 0; i < list.length; i += 3) if (!list[i].e.nearOnly) hs.push(list[i].h);
    if (hs.length < 50) return 16;
    hs.sort((a, b) => a - b);
    return (this._href = hs[hs.length >> 1]);
  }
  /** Re-sort the trees round the camera when it has moved STEP m or turned ~3.5°; impostors when tiles changed. */
  tick(camera) {
    this.impMat.uniforms.uNow.value = this.uTime.value;
    // ([render wave 2, V3] the sun's direction every frame, for the leaves' backlight too; its colour × CANOPY_TRANS)
    const L = this._lights?.sun; if (L) {
      const u = this.impMat.uniforms; u.uSunNow.value.copy(L.position).sub(L.target.position).normalize();
      u.uTrans.value.set(L.color.r * L.intensity / Math.PI, L.color.g * L.intensity / Math.PI, L.color.b * L.intensity / Math.PI, CANOPY_TRANS);
    }
    // [tree-match 29 Nov] the cards matched to their grown models under the world's lights: once they're known, and
    // again when they change (a new time of day)
    // ([ascenso polish] not while the sun is still at its default, straight up: nothing has placed it yet)
    const unplaced = L && L.position.x === L.target.position.x && L.position.z === L.target.position.z;
    if (this.nearM && L && !unplaced) {
      const H = this._lights.hemi, sig = [L.color.r, L.color.g, L.color.b, L.intensity, ...this.impMat.uniforms.uSunNow.value.toArray(), H?.intensity ?? 0, H?.color.r ?? 0, H?.color.g ?? 0, H?.color.b ?? 0];
      // (and the scene's environment light, which the grown models take: a new time of day builds a new one)
      let root = this.group; while (root.parent) root = root.parent;
      const env = root.environment?.uuid || '', ei = root.environmentIntensity ?? 1; sig.push(ei);
      if (!this._calSig || env !== this._calEnv || sig.some((v, i) => Math.abs(v - this._calSig[i]) > 1e-3)) { this._calSig = sig; this._calEnv = env; this.calibration = calibrateCards(this); }
    }
    if (!this._started && this.tiles.size) this._started = true;
    // (tiles arriving while riding: at most one rebuild a second — each one rewrites every card's data, ~30 ms; the new
    //  tile's cards dissolve in anyway)
    // ([perf wave A, #3] now only the tiles that changed: _updateImpostors; the whole rebuild only when the slots run out
    //  or a third of them have gone free)
    if (this._dirty && (!this._started || this.uTime.value - (this._lastRebuild ?? -9) > 1)) { this._dirty = false; this._lastRebuild = this.uTime.value; this._updateImpostors(); }
    camera.getWorldDirection(this._dir);
    if (this._at && this._at.distanceTo(camera.position) < STEP && this._dir.dot(this._lastDir) > .998 && !(this._fadeUntil && this.uTime.value > this._fadeUntil)) return;
    this._fadeUntil = 0;
    this._at = camera.position.clone(); this._lastDir = this._dir.clone();
    this._m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); this._frustum.setFromProjectionMatrix(this._m);
    const b0 = this.b0, b1 = this.b1, cx = camera.position.x, cz = camera.position.z, now = this.uTime.value;
    const lists = this.entries.map(() => [[], []]);
    let near = 0, mid = 0, impDirty = false, anyFade = false;
    const iS = this.iS;
    // (the stutter, 23 Nov: every re-sort walked every tree on the map — 65–90 k, every 2.5 m of riding: tens of ms.
    //  A tile wholly past the mid band whose trees are all settled cards is skipped: nothing in it can change)
    const cor = this.corridor && this.nearM > 0, NBR = cor ? this.nearM * this.reach : this.nearM;
    // [tree-depth 3 Dec] (idea 5, sizeBands) a tree swaps by its size on screen, not one distance for all: its near band
    // × its height over the map's typical tree (a giant's grown model from farther, a sapling's nearer), × the screen's
    // height over 1080 px (a big screen shows a card's texels from farther) — each within limits. Trees only: the
    // understory keeps its own short ring (sized by height, the shrubs swapped to cards at ~27 m, and their cards read
    // bigger and redder than their models there — a sumac's: card-match.js doesn't cover the understory)
    const sz = this.sizeBands && this.nearM > 0, resK = sz ? this._resK() : 1, href = sz ? this._typicalH() : 1;
    const farEdge = Math.max(b1 * (TREES_2D ? 1.6 : 1), NBR * 1.3 * (sz ? SIZE_K[1] * resK : 1)) + FADE[1] + HYST + 10;   // (2D: the shrubs reach past the mid band)
    for (const list of this.tiles.values()) {
      const bb = list._bb || (list._bb = tileBounds(list));
      if (list._settled && bb && now > list._settled) { const ex = Math.max(0, Math.abs(cx - bb.cx) - bb.hx), ez = Math.max(0, Math.abs(cz - bb.cz) - bb.hz); if (ex * ex + ez * ez > farEdge * farEdge) continue; }
      let allFar = true;
      for (const t of list) {
        // ([hitch pass 30 Nov] sqrt, not Math.hypot: this line was ~half the re-sort's time — the walk's worst frames)
        const tx = t.x - cx, tz = t.z - cz, d = Math.sqrt(tx * tx + tz * tz);
        // the tier (each tree at its own distance, with hysteresis): 0 near, 1 mid, 2 impostor (-1: none, the understory)
        const cur = t.tier, d0 = d - t.j0, d1 = d - t.j1;
        // (a far-only tree — a scene's far planting — stands aside inside the square of its real trees: hideFar)
        const hf = this.hideFar, hidden = t.farOnly && hf && t.x > hf[0] && t.x < hf[2] && t.z > hf[1] && t.z < hf[3];
        const B0 = t.deep ? b0 * DEEP[0] : b0, B1 = t.deep ? b1 * DEEP[1] : b1;
        // (2D: the shrubs too, as the trees — user, 23 Nov: "they appear all at once … behaviour and detail mimics trees":
        //  their card out to well past the mid band, each at its own distance, dissolving in and out as a tree's does)
        // ([zwift-look] the near band: inside it the grown model, its own distance jittered ± a fifth of the band)
        // ([test ride 28 Nov] with a corridor: only beside the road ridden, out to REACH × the band — see CORRIDOR_M;
        //  the understory keeps its short ring)
        const NB = (t.e.nearOnly ? this.nearM : NBR) * (sz && !t.e.nearOnly ? Math.min(SIZE_K[1], Math.max(SIZE_K[0], t.h / href)) * resK : 1), dn = d - t.j0 * NB / 90;
        let inBand = NB > 0 && dn < (t.e.nearOnly ? NB * .75 : NB) + (cur === 0 ? HYST : -HYST);
        if (inBand && cor && !t.e.nearOnly) inBand = this._corridorD(t.x, t.z) < this.corridorM + (cur === 0 ? HYST : -HYST);
        if (inBand && this.nearMarked && !t.e.nearOnly && !t.near) inBand = false;   // [osn-v2a]
        const want = hidden ? -1 : inBand ? 0 : t.e.nearOnly ? (TREES_2D ? (d1 < B1 * 1.6 + (cur === 2 ? HYST : -HYST) ? 2 : -1) : d0 < B0 * .8 + (cur === 0 ? HYST : -HYST) ? 0 : -1)
          : TREES_2D ? 2 : d0 < B0 + (cur === 0 ? HYST : -HYST) ? 0 : d1 < B1 + (cur === 1 ? HYST : -HYST) ? 1 : 2;
        if (cur === undefined) { t.tier = want; t.from = -1; t.ts = -1e9; }
        else if (want !== cur) { t.from = cur; t.tier = want; t.ts = now; }
        const fading = now - t.ts < this.swapS;
        // the impostor's state (only written when it changes)
        if (t.ik >= 0 && iS) {
          // ([tree-shadow-lod 28 Nov] 4: a grown model shown in the card's place — the card not drawn, but still casting
          //  the tree's live shadow: castShadows)
          const mode = t.tier === 2 ? (fading ? 2 : 1) : fading && t.from === 2 ? 3 : t.tier === 0 || t.tier === 1 ? 4 : 0;
          if (iS[t.ik * 2 + 1] !== mode || iS[t.ik * 2] !== t.ts) { iS[t.ik * 2] = t.ts; iS[t.ik * 2 + 1] = mode; impDirty = true; }
        }
        if (fading) anyFade = true;
        if (t.tier !== 2 && t.tier !== -1 || fading) allFar = false;
        const inNear = t.tier === 0 || (fading && t.from === 0), inMid = t.tier === 1 || (fading && t.from === 1);
        if (!inNear && !inMid) continue;
        // in view (with a margin, ~8° and a few metres: a turn between re-sorts doesn't uncover gaps), or right beside
        if (d > 12) { this._sphere.center.set(t.x, t.y + t.h * .5, t.z);   // ([cull 4 Dec] was 25 m: the trees just behind the camera drawn too)
          this._sphere.radius = Math.max(t.r, t.h * .6) + 4 + d * .14; if (!this._frustum.intersectsSphere(this._sphere)) continue; }
        const L = lists[t.e.i];
        if (inNear) { L[0].push(t); near++; t._m0 = t.tier === 0 ? (fading ? 2 : 1) : 3; }
        if (inMid) { L[1].push(t); mid++; t._m1 = t.tier === 1 ? (fading ? 2 : 1) : 3; }
      }
      // settled: every tree a card (or none), no dissolve under way — skipped while the tile stays far (after FT)
      list._settled = allFar ? now + this.swapS : 0;
    }
    if (impDirty) this.impGeo.attributes.iS.needsUpdate = true;
    // dissolves under way: re-sort again once they're done (so the ones dissolved out leave the lists)
    this._fadeUntil = anyFade ? now + this.swapS + .05 : 0;   // (only when a dissolve is under way: not a re-sort every 0.65 s standing still)
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), ql = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), p = new THREE.Vector3(), s = new THREE.Vector3(), c = new THREE.Color();
    this.entries.forEach((e, i) => lists[i].forEach((list, tier) => {
      for (let pi = 0; pi < (e.pools[tier] || []).length; pi++) {
        let im = e.pools[tier][pi];
        if (list.length > im.instanceMatrix.count) {
          const nim = new THREE.InstancedMesh(im.geometry, im.material, Math.ceil(list.length * 1.5));
          nim.name = im.name; nim.frustumCulled = false; nim.castShadow = im.castShadow; nim.receiveShadow = im.receiveShadow; nim.userData._rs = im.userData._rs; nim.instanceMatrix.setUsage(THREE.DynamicDrawUsage); nim.setColorAt(0, c.set(1, 1, 1));
          fadeAttr(nim, nim.instanceMatrix.count);
          this.group.remove(im); im.dispose(); this.group.add(nim); e.pools[tier][pi] = im = nim;
        }
        const fa = im.geometry.attributes.aFade, fd = fa.array, mk = tier ? '_m1' : '_m0';
        list.forEach((t, k) => { q.setFromAxisAngle(Y, t.rot); if (t.lean) q.premultiply(leanQ(t.lean, ql)); p.set(t.x, t.y, t.z); s.set(t.s, t.sy, t.s); im.setMatrixAt(k, m.compose(p, q, s)); im.setColorAt(k, t.hue ? c.setRGB(t.tint * t.hue[0], t.tint * t.hue[1], t.tint * t.hue[2]) : c.setScalar(t.tint)); fd[k * 2] = t.ts; fd[k * 2 + 1] = t[mk]; });
        fa.clearUpdateRanges(); fa.addUpdateRange(0, list.length * 2); fa.needsUpdate = true;
        im.count = list.length; im.visible = list.length > 0;
        im.instanceMatrix.clearUpdateRanges(); im.instanceMatrix.addUpdateRange(0, list.length * 16); im.instanceMatrix.needsUpdate = true;
        if (im.instanceColor) { im.instanceColor.clearUpdateRanges(); im.instanceColor.addUpdateRange(0, list.length * 3); im.instanceColor.needsUpdate = true; }
      }
    }));
    this.stats.near = near; this.stats.mid = mid;
  }

  dispose() {
    this.group.removeFromParent();
    for (const e of this.entries) for (const tier of e.pools) for (const im of tier || []) im.dispose();
    for (const t of this.mats) { t.wood.dispose(); t.leaves.dispose(); }
    for (const m of this._own.values()) m.dispose();   // (clones of the kit's own materials)
    this.impGeo.dispose(); this.impMat.dispose(); this.impMesh?.customDepthMaterial?.dispose();   // [review 27 Nov] castShadows()' depth material
    this.atlas.dispose(); this.normAtlas?.dispose(); this.depthAtlas?.dispose(); this.atlasRects?.dispose(); this._leafDepth?.dispose(); this.leafTexture.dispose();
  }
}

/**
 * A tree-engine kit from a scene's regional pack assets (toolbox/packs: name, name-lod, name-far; each { geometry,
 * material }): every model with a -lod twin is a tree (its near and mid tiers, the scene's own materials); the rest
 * (logs, flowers, stones, shrubs) near-only understory.
 */
export function packKit(assets, isTree = (name) => !!assets[`${name}-lod`]) {
  const species = {}, understory = {};
  for (const [name, a] of Object.entries(assets)) {
    if (/-(lod|far)$/.test(name) || !a?.geometry?.isBufferGeometry) continue;
    if (isTree(name)) {
      const lod = assets[`${name}-lod`];
      if (!a.geometry.boundingBox) a.geometry.computeBoundingBox();   // (a released model keeps its box: setQuality rebuilds the engine)
      species[name] = { h: a.geometry.boundingBox.max.y, r: Math.max(a.geometry.boundingBox.max.x, a.geometry.boundingBox.max.z), variants: [[{ wood: a.geometry, leaves: null, material: a.material }, { wood: lod.geometry, leaves: null, material: lod.material }]], turn: [0] };
    } else understory[name] = { wood: a.geometry, leaves: null, material: a.material };
  }
  return { species, understory };
}
