// The tree engine's impostor cards (js/world/toolbox/vegetation/tree-engine.js): each far tree a camera-facing card
// that blends the two of its ANGLES photos either side of the view, from the engine's atlas (a row per entry);
// dissolving in and out as it swaps tiers, relit by the atlas's normals when the engine baked them.
// [review 27 Nov] Moved out of tree-engine.js (T14) with its shader unchanged (test/shader-sources.test.mjs).
import * as THREE from '../../../../vendor/three.js';
import { TREE_GRADE, NEAR_TRUNK, NEAR_PLANT, CANOPY_LIFT, LEAF_INK } from './tree-engine.js';   // (used at call time only: the cycle is safe)
import { SURFACE } from '../materials/surface-detail.js';
import { BLUE, BLUE_T, BLUE_GLSL, blueNoiseTexture } from './blue-noise.js';
import { SKY_GAP } from '../atmosphere/canopy-light.js';   // [tree-depth] (stand shading: the stands' cover)

/** (the old ring of photos round each tree: kept for callers that ask; the bake is hemi-octahedral now) */
export const ANGLES = 12;

/**
 * [tree-growth 8 Dec] Hemi-octahedral frames (Ryan Brucks' octahedral impostors, the hemisphere version): an N × N
 * grid of view directions over the upper hemisphere — its border the horizon (4(N−1) frames round the tree), its middle
 * straight down. OCT_K stretches the elevations before the mapping, so the rings crowd toward the horizon where a ride
 * camera looks (N = 5: the horizon, a ring at ~27–35°, the top). Shared by the bake (tree-engine.js) and the card.
 */
export const OCT_K = 2;
/** The frames' padding: the half width × [0], the height ± top × [1] (no leaf clipped by a frame's edge). */
export const OCT_PAD = [1.03, .02];
/** Frame (i, j)'s direction (from the tree toward the camera), in the tree's own frame. */
export function octDir(i, j, N) {
  const u = i / (N - 1) * 2 - 1, v = j / (N - 1) * 2 - 1, px = (u + v) / 2, pz = (u - v) / 2, y = Math.max(0, 1 - Math.abs(px) - Math.abs(pz));
  let l = Math.hypot(px, y, pz) || 1; const d = { x: px / l, y: y / l / OCT_K, z: pz / l };
  l = Math.hypot(d.x, d.y, d.z) || 1; d.x /= l; d.y /= l; d.z /= l;
  return d;
}
const OCT_GLSL = (N) => /* glsl */`
  const float ON = ${N}.;
  vec3 octDir(vec2 f) {
    vec2 u = f / (ON - 1.) * 2. - 1.; vec2 p = vec2(u.x + u.y, u.x - u.y) * .5; float y = max(0., 1. - abs(p.x) - abs(p.y));
    vec3 d = normalize(vec3(p.x, y, p.y)); return normalize(vec3(d.x, d.y / ${OCT_K.toFixed(1)}, d.z));
  }
  vec2 octGrid(vec3 v) {
    vec3 w = vec3(v.x, max(v.y, 0.) * ${OCT_K.toFixed(1)}, v.z); w /= max(abs(w.x) + abs(w.y) + abs(w.z), 1e-5);
    return clamp((vec2(w.x + w.z, w.x - w.z) * .5 + .5) * (ON - 1.), 0., ON - 1.);
  }
  void octBasis(vec3 d, out vec3 r, out vec3 u) { r = d.y > .999 ? vec3(1., 0., 0.) : normalize(cross(vec3(0., 1., 0.), d)); u = cross(d, r); }
  // (the tree's bounding cylinder seen from d: its height's extent, padded as the bake's frames are)
  vec2 octV(vec3 d, float hs, float ts) { float se = d.y, ce = sqrt(max(0., 1. - se * se)); return vec2(-hs * se - ts * ${OCT_PAD[1].toFixed(3)}, ts * ce + hs * se + ts * ${OCT_PAD[1].toFixed(3)}); }
  // frame f's cell coordinates (0–1 across its cell) of the point P (the tree's own frame, from its foot)
  vec4 octFrame(vec2 f, vec3 P, float hs, float ts) {
    vec3 d = octDir(f), r, u; octBasis(d, r, u); vec2 vv = octV(d, hs, ts);
    return vec4(f, dot(P, r) / (2. * hs * ${OCT_PAD[0].toFixed(3)}) + .5, (dot(P, u) - vv.x) / (vv.y - vv.x));
  }`;

/**
 * The impostor material over atlas (W × H px, `rows` entries). o: the engine's { ft (its tier swap in s), tileIn (a new
 * tile's fade in s), msaa (alpha to coverage), normAtlas (the baked normals, or null), bakeSun (the sun they were baked in),
 * [tree-depth 3 Dec] and, each off unless the engine turns it on (a map's profile.trees — CNY first): angles (photos round
 * each tree, ANGLES by default), depthAtlas (each photo's depth toward the viewer: the card writes it, so crowns meet the
 * ground, each other and the rider as solid shapes, not flat sheets), blue (the tier swap's dissolve from a blue-noise
 * tile, offset per tree, in place of the screen-space hash) }.
 */
export function impostorMaterial(atlas, rows, W, H, o) {
  const A = o.angles || ANGLES, D = !!o.depthAtlas, B = !!o.blue || !!o.taa, S = D && !!o.shapeFromDepth;   // ([fidelity2] the TAA's stochastic edge reads the blue noise too)
  const N = o.octN || 5;
  // ([tree-depth 3 Dec] S: the outline from the depth atlas's coverage, at full size — the colour photos smaller:
  //  tree-engine.js fitCells; ST: far cards in a dense stand shaded as a mass, from the canopy sky light's map; TF: the far
  //  forest thinned, each tree at its own distance)
  const ST = +o.standShade || 0, TF = o.thinFar || null;
  void A;
  const m = new THREE.ShaderMaterial({
    fog: true,
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { uAtlas: { value: atlas }, uRect: { value: o.atlasRects }, uNow: { value: 0 }, uAtlasSize: { value: new THREE.Vector2(W, H) }, uNorm: { value: null }, uRelight: { value: 0 }, uSunNow: { value: new THREE.Vector3(0, 1, 0) }, uSunBake: { value: new THREE.Vector3(0, 1, 0) }, uTrans: { value: new THREE.Vector4(1, .85, .55, 0) } }]),
    vertexShader: /* glsl */`
        attribute vec4 iA; attribute vec4 iB; attribute float iT; attribute vec2 iS;   // iA: x, y, z, rotation; iB: width, height, row, tint; iT: when its tile came; iS: its swap (when, 0 hidden / 1 shown / 2 in / 3 out)
        attribute vec2 iL;    // [zwift-look] the lean: the top's offset per metre up (x, z)
        attribute vec3 iH;    // [plants phase 1] a colour tint (r, g, b): one shrub's shape serves several plants
        attribute float iC;   // a trunk cut (m above the base; 0: none): below it, near the camera, a 3D trunk stands in
        uniform sampler2D uRect; uniform float uNow;
        uniform sampler2D uGain; uniform vec3 uSunNow;   // [tree-match 29 Nov] card-match.js: per row, the gain from the front, the side and the back
        varying vec3 vGain;
        // [tree-growth 8 Dec] the three frames blended: each (atlas origin of its cell x, y; the pixel's place in the cell
        // u, v); the cell's size in the atlas; the three weights
        varying vec4 vF0; varying vec4 vF1; varying vec4 vF2; varying vec2 vCell; varying vec3 vW3;
        varying float vKeep; varying float vOut; varying float vTint; varying vec3 vHue;
        varying float vH; varying float vCut; varying float vTrunk; varying float vGrade; varying vec3 vWP; varying vec2 vRot;${D ? `
        varying vec3 vVP; varying float vDK;   // [tree-depth] the card's view position, its depth scale (m)` : ''}${B ? `
        varying float vTJ;   // [tree-depth] the tree's own offset for the swap's blue-noise dissolve (the grown models' teJ)` : ''}${B || TF ? `
        float teJ(vec2 p) { vec2 q = floor(p * 4. + .5); vec3 p3 = fract(vec3(q.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }` : ''}${ST ? `
        uniform sampler2D bfSkyTex; uniform vec4 bfSkyBox; varying float vStand; varying float vHr;   // [tree-depth] the stand's cover, the height up the card (0–1)` : ''}
        ${OCT_GLSL(N)}
        #include <fog_pars_vertex>
        void main() {
          vec3 o = iA.xyz; vec2 to = o.xz - cameraPosition.xz; float d = length(to);
          // shown when the engine says (iS: the tree's tier), dissolving in or out as it swaps with the mid tier, and
          // in over 1.5 s after its tile comes
          float k = clamp((uNow - iS.x) / ${o.ft.toFixed(2)}, 0., 1.);
          vOut = iS.y > 2.5 ? 1. : 0.;
          vKeep = (iS.y > 2.5 ? 1. - k : iS.y > 1.5 ? k : 1.) * clamp((uNow - iT) / ${o.tileIn.toFixed(2)}, 0., 1.);
          // a card the camera is about to pass through (a sapling at the trail's edge, a trunk at a bend): gone in a
          // dither inside ~3 m — a card that close is all magnified blur (Camillus Forest's narrow trails, 24 Nov)
          vKeep *= smoothstep(1.4, 3.4, d);${TF ? `
          // [tree-depth 3 Dec] (idea 4) the far forest thinned: past ${TF[0]} m a share of the trees, rising to ${TF[2]} by ${TF[1]} m, each
          // tree going at its own distance (its own hash) in a short dissolve — no ring, no work on the CPU
          vKeep *= smoothstep(-.04, 0., teJ(o.xz + vec2(17.3, -9.1)) - smoothstep(${(+TF[0]).toFixed(1)}, ${(+TF[1]).toFixed(1)}, d) * ${(+TF[2]).toFixed(3)});   // [thin far]` : ''}
          if (iS.y < .5 || iS.y > 3.5 || vKeep <= 0. || iB.x <= 0.) { gl_Position = vec4(2., 2., 2., 1.); return; }   // (4: its grown model drawn instead — tree-engine.js castShadows still casts it)
          // [tree-growth 8 Dec] the view from the tree's middle, in its own frame (turned by its rotation): the card faces it
          // square, sized to the tree's bounding cylinder seen from there, and the three frames nearest it are blended
          float hs = iB.x * .5, ts = iB.y;
          vec3 tc = cameraPosition - (o + vec3(0., ts * .5, 0.)); tc /= max(length(tc), 1e-3);
          float cr = cos(iA.w), sr = sin(iA.w); vRot = vec2(cr, sr);
          vec3 vl = vec3(tc.x * cr - tc.z * sr, max(tc.y, 0.), tc.x * sr + tc.z * cr);
          if (dot(vl.xz, vl.xz) < 1e-6 && vl.y < 1e-3) vl = vec3(1., 0., 0.);
          vl = normalize(vl);
          vec3 cR, cU; octBasis(vl, cR, cU); vec2 cv = octV(vl, hs, ts);
          // (the card a little larger than the tree's own outline from here: the frames either side see it from up to a
          //  frame's step away, and their silhouettes reach a little past it — cut by the card's edge, they had shown as
          //  straight-sided crowns)
          float pad = .05 * (cv.y - cv.x);
          vec3 P = cR * (position.x * 2. * (hs * ${OCT_PAD[0].toFixed(3)} * 1.09)) + cU * mix(cv.x - pad, cv.y + pad, position.y);
          vec2 g = octGrid(vl), b = min(floor(g), vec2(ON - 2.)), f = g - b;
          vW3 = vec3(min(1. - f.x, 1. - f.y), abs(f.x - f.y), min(f.x, f.y));
          // (each row's place in the atlas: tree-engine.js _impostors — a block of ON × ON frames at rect.xy, a frame rect.zw)
          int rowI = int(iB.z + .5);
          vec4 rect = texelFetch(uRect, ivec2(0, rowI), 0);
          vec4 q0 = octFrame(b, P, hs, ts), q1 = octFrame(b + (f.x > f.y ? vec2(1., 0.) : vec2(0., 1.)), P, hs, ts), q2 = octFrame(b + 1., P, hs, ts);
          vF0 = vec4(rect.xy + q0.xy * rect.zw, q0.zw); vF1 = vec4(rect.xy + q1.xy * rect.zw, q1.zw); vF2 = vec4(rect.xy + q2.xy * rect.zw, q2.zw);
          vCell = rect.zw;
          // (iB.w: the tint, plus 10 × a colour grade — 1 a hero woods' tree, 2 its understory: old-growth.js)
          vGrade = floor(iB.w / 10.); vTint = iB.w - vGrade * 10.; vHue = iH;
          vec3 p = o + vec3(P.x * cr + P.z * sr, P.y, -P.x * sr + P.z * cr);
          p.xz += iL * max(P.y, 0.);
          // (a tree beside the path, inside ~30 m: its card's trunk gives way to a 3D bark trunk, in the same dither as
          //  the trunk's own — old-growth.js NEAR_TRUNK — the crown stays the card: user, 24 Nov)
          vH = P.y; vWP = p;${ST ? `
          // [tree-depth 3 Dec] (idea 3) a far card's stand: the crown cover over its foot from the canopy sky light's map
          {
            vec2 su = (o.xz - bfSkyBox.xy) * bfSkyBox.z; float cv2 = 0.;
            if (bfSkyBox.w > 0. && su.x > 0. && su.y > 0. && su.x < 1. && su.y < 1.) cv2 = textureLod(bfSkyTex, su, 0.).g * 2.55;
            vStand = clamp(cv2 / 1.1, 0., 1.) * smoothstep(150., 320., d) * ${ST.toFixed(2)}; vHr = clamp(P.y / max(ts, 1e-3), 0., 1.);
          }` : ''}
          // (a negative cut: the whole card gives way, nearer — a fern, a herb: near-trunks.js NearPlants)
          vCut = iC < 0. ? 1e4 : iC;
          vTrunk = iC > 0. ? 1. - smoothstep(${NEAR_TRUNK[0].toFixed(1)}, ${NEAR_TRUNK[1].toFixed(1)}, d) : iC < 0. ? 1. - smoothstep(${NEAR_PLANT[0].toFixed(1)}, ${NEAR_PLANT[1].toFixed(1)}, d) : 0.;
          // (the colour gain that matches the card to its grown model, by where the sun is: behind the camera, to a side, ahead)
          {
            vec2 dir = to / max(d, 1e-3);
            vec2 sh = uSunNow.xz; float sl = length(sh);
            float s = sl > 1e-3 ? dot(dir, sh / sl) : 0.;
            vec3 g1 = texelFetch(uGain, ivec2(1, rowI), 0).rgb;
            vGain = s < 0. ? mix(g1, texelFetch(uGain, ivec2(0, rowI), 0).rgb, -s) : mix(g1, texelFetch(uGain, ivec2(2, rowI), 0).rgb, s);
          }
          vec4 mvPosition = viewMatrix * vec4(p, 1.);
          gl_Position = projectionMatrix * mvPosition;${D ? `
          vVP = mvPosition.xyz; vDK = hs;` : ''}${B ? `
          vTJ = teJ(o.xz);` : ''}
          #include <fog_vertex>
        }`,
    fragmentShader: /* glsl */`
        uniform sampler2D uAtlas; uniform sampler2D uSurf; uniform vec2 uAtlasSize; varying float vKeep; varying float vOut; varying float vTint; varying vec3 vHue;
        varying vec4 vF0; varying vec4 vF1; varying vec4 vF2; varying vec2 vCell; varying vec3 vW3;
        varying float vH; varying float vCut; varying float vTrunk; varying float vGrade; varying vec3 vWP; varying vec2 vRot; varying vec3 vGain;
        uniform sampler2D uNorm; uniform float uRelight; uniform vec3 uSunNow, uSunBake; uniform vec4 uTrans;${D ? `
        uniform sampler2D uDepth; uniform mat4 projectionMatrix; varying vec3 vVP; varying float vDK;` : ''}${B ? `
        varying float vTJ;${BLUE_GLSL}` : ''}${ST ? `
        varying float vStand; varying float vHr;` : ''}
        #include <common>
        #include <fog_pars_fragment>
        ${TREE_GRADE}
        // [tree-growth 8 Dec] a frame's sample: its cell's texel, nothing outside its cell (no bleed from the next frame)
        vec2 octUv(vec4 F) { vec2 h = .5 / uAtlasSize / vCell; return F.xy + clamp(F.zw, h, 1. - h) * vCell; }
        float octIn(vec4 F) { return step(0., F.z) * step(F.z, 1.) * step(0., F.w) * step(F.w, 1.); }
        void main() {
          // (one set of gradients for the three frames: their cells are the same size and the same way up, near enough)
          vec2 gx = dFdx(vF0.zw) * vCell, gy = dFdy(vF0.zw) * vCell;
          vec2 tpx = (abs(gx) + abs(gy)) * uAtlasSize;   // (fwidth of the atlas coordinate, in texels)
          float mag = clamp(1.25 - max(tpx.x, tpx.y) * 1.25, 0., 1.);
          // (the weights sharpened: three photos of a crown never line up leaf for leaf, and an even blend of them is a
          //  pale, see-through ghost of each — mostly the nearest frame, the others only near the turn to them)
          vec3 w = vW3 * vW3 * vW3 * vec3(octIn(vF0), octIn(vF1), octIn(vF2));
          vec2 u0 = octUv(vF0), u1 = octUv(vF1), u2 = octUv(vF2);
          // (a frame under ~5 % of the blend isn't read: most pixels read one or two)
          w *= step(.05, w / max(w.x + w.y + w.z, 1e-4)); bool s0 = w.x > 0., s1 = w.y > 0., s2 = w.z > 0.;
          vec4 c = (s0 ? textureGrad(uAtlas, u0, gx, gy) * w.x : vec4(0.)) + (s1 ? textureGrad(uAtlas, u1, gx, gy) * w.y : vec4(0.)) + (s2 ? textureGrad(uAtlas, u2, gx, gy) * w.z : vec4(0.));
          c /= max(w.x + w.y + w.z, 1e-3);${D ? `
          // [tree-depth] the depth atlas's depth × coverage and coverage (the outline too, with S)
          vec2 dM = ((s0 ? textureGrad(uDepth, u0, gx, gy).rg * w.x : vec2(0.)) + (s1 ? textureGrad(uDepth, u1, gx, gy).rg * w.y : vec2(0.)) + (s2 ? textureGrad(uDepth, u2, gx, gy).rg * w.z : vec2(0.))) / max(w.x + w.y + w.z, 1e-3);` : ''}
          // (the photo's colour, un-premultiplied from its own alpha before the edge is roughened below)
          float a0 = c.a;${S ? `
          c.a = dM.y;   // [tree-depth] the outline from the full-size shape atlas (the colour photo is smaller)` : ''}
          // a near card, magnified past its photo's texels: leaf clusters from the detail texture break up the blocks of
          // colour and roughen the silhouette's staircase (user, 24 Nov: "softening the pixelation")
          float det = 0.;
          if (mag > 0.) {
            vec2 uvs = vF0.zw * vCell, k1 = uAtlasSize / 22., k2 = uAtlasSize / 9.;
            float lf = textureGrad(uSurf, uvs * k1, gx * k1, gy * k1).g, lf2 = textureGrad(uSurf, uvs * k2 + .37, gx * k2, gy * k2).g;
            det = (lf * .6 + lf2 * .4 - .5) * mag;
            c.a = clamp(c.a + (lf2 - .5) * .55 * mag * smoothstep(.15, .85, c.a) * (1. - smoothstep(.85, 1., c.a)) * 2., 0., 1.);
          }
          // the edge's coverage over about a pixel (alpha to coverage under MSAA: soft silhouettes, no sorting); wider the
          // more the photo is magnified, so a near crown's outline reads soft and round
          float cov = clamp((c.a - .5) / max(fwidth(c.a) * (vGrade > .5 ? 2.5 : 1.8) + mag * .22, 1e-4) + .5, 0., 1.);
          if (cov <= 0.) discard;
          ${o.taa ? `// [fidelity2] under the TAA: the coverage as a hashed cut that moves every frame (BLUE_T)
          if (cov < fract(teBN(.37) + .5)) discard;` : o.msaa ? '' : `// no alpha to coverage (phones): a plain cut at half alpha
          if (c.a < .5) discard;`}
          float teDz = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))));
          ${B ? `float teDs = vKeep >= 1. ? .5 : teBN(vTJ);   // ([pixel reads, 4 Dec] read only while the card fades in or out) [tree-depth] the swap's blue noise (the grown models read the same, the same tree's offset)
          if (vOut > .5 ? vKeep <= teDs : vKeep <= 1. - teDs) discard;` : `if (vOut > .5 ? vKeep <= teDz : vKeep <= 1. - teDz) discard;   // the complement of the mid tier's dissolve`}
          if (vH < vCut && vTrunk > teDz) discard;   // the 3D trunk's place (its own dither the exact complement)
          vec3 col = c.rgb / max(a0, .3);
          if (vGrade > .5) {
            // a hero woods' tree seen from below: its side photo gives way, in a dither, to the overhead leaf layer
            vec3 dv = vWP - cameraPosition;
            float up = vGrade < 1.5 ? smoothstep(.72, .92, dv.y / max(length(dv), 1e-3)) : 0.;
            ${o.msaa ? 'cov *= 1. - up; if (cov <= 0.) discard;' : 'if (up > teDz) discard;'}
            col = treeGrade(col, vGrade, vH);
          }
          // the leaves' part of the photo (the normal atlas's alpha: leaves and sky 1, wood 0), so the canopy light below
          // doesn't light the trunks and limbs; phones, without the normals: no backlight on the cards
          float leafK = 1., transK = 0.;${ST ? `
          float teSunK = .55;   // [tree-depth] (stand shading) how squarely the crown faces the sun here, from the normals` : ''}
          if (uRelight > .5) {
            // (the normals from the frame that weighs most: one read — light varies slowly across a crown, the blend of three
            //  normals bought nothing visible)
            vec4 nN = textureGrad(uNorm, w.x >= w.y && w.x >= w.z ? u0 : w.y >= w.z ? u1 : u2, gx, gy);
            leafK = smoothstep(.3, .8, nN.a); transK = leafK;
            // the photo relit: its normal (the tree's frame) against the sun now (turned into the tree's frame) over the sun
            // it was photographed in — the lit side follows the real sun however the tree is turned
            vec3 n = normalize(nN.xyz * 2. - 1.);
            vec3 sT = vec3(uSunNow.x * vRot.x - uSunNow.z * vRot.y, uSunNow.y, uSunNow.x * vRot.y + uSunNow.z * vRot.x);
            float d0 = max(dot(n, uSunBake), 0.), d1 = max(dot(n, sT), 0.);${ST ? `
            teSunK = d1;` : ''}
            col *= clamp((.6 + d1) / (.6 + d0), .65, 1.5);
            det *= mix(.7, 1.35, d1) * mix(1., 1.25, leafK);
          }
          col *= 1. + det * .75;${ST ? `
          // [tree-depth 3 Dec] (idea 3: far stands as masses) in a closed stand a crown's lower part stands in its
          // neighbours' shade, and its side away from the sun deeper still: the woods read as a dark mass with lit tops
          col *= mix(1., mix(.58, 1., smoothstep(.12, .85, vHr)) * mix(.8, 1.04, teSunK), vStand);` : ''}
          // [render wave 2, V3] canopy light: the photo's deepest shade lifted a little, and the sun through the leaves when
          // it's behind the crown (thin, darker parts glow warm); the grown near models do the same (tree-engine.js leafMaterial)
          {
            vec3 cc = col * vTint * vHue; float lum = dot(cc, vec3(.2126, .7152, .0722));
            col += col / max(lum, 2e-3) * (${CANOPY_LIFT.toFixed(3)} * leafK * (1. - smoothstep(.0, .2, lum)));
            float back = pow(max(dot(normalize(vWP - cameraPosition), uSunNow), 0.), 5.);
            col += col * uTrans.rgb * (uTrans.w * transK * back * (1. - smoothstep(.06, .4, lum)));
            // [vivid, 29 Nov] a rim of sunlight round the crown's edge when you look toward the sun (Zwift's backlit trees)
            float rimB = pow(max(dot(normalize(vWP - cameraPosition), uSunNow), 0.), 6.);
            col += (col / max(lum, .02) * .5 + .5) * uTrans.rgb * (.4 * leafK * rimB * (1. - smoothstep(.3, .75, a0)));
          }
          ${D ? `// [tree-depth] the photo's depth toward the viewer (0.5: the frame's own plane; ±1 its half width): the pixel
          // moved along its view ray by it, and that depth written — the crown a solid shape in the depth buffer
          #ifndef USE_LOGARITHMIC_DEPTH_BUFFER
          {
            float dd = (dM.y > .02 ? dM.x / dM.y * 2. - 1. : 0.) * vDK * smoothstep(.4, 2.2, vH);
            float vz = vVP.z * (1. - dd / max(length(vVP), 1e-3));
            float zn = (projectionMatrix[2][2] * vz + projectionMatrix[3][2]) / (projectionMatrix[2][3] * vz + projectionMatrix[3][3]);
            #ifdef USE_REVERSED_DEPTH_BUFFER
            gl_FragDepth = clamp(zn, 0., 1.);
            #else
            gl_FragDepth = clamp(zn * .5 + .5, 0., 1.);
            #endif
          }
          #endif
          ` : ''}gl_FragColor = vec4(col * vTint * vHue * vGain, cov);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          #include <fog_fragment>
        }`,
  });
  // (the atlas after the merge: UniformsUtils.merge won't clone a render target's texture)
  m.uniforms.uAtlas.value = atlas;
  m.uniforms.uSurf = SURFACE;
  // [tree-match 29 Nov] the cards' colour gains (card-match.js), three texels a row: 1 until measured
  const gain = new THREE.DataTexture(new Float32Array(3 * rows * 4).fill(1), 3, rows, THREE.RGBAFormat, THREE.FloatType);
  gain.minFilter = gain.magFilter = THREE.NearestFilter; gain.needsUpdate = true;
  m.uniforms.uGain = { value: gain };
  m.uniforms.uLeafInk = LEAF_INK;   // ([leaf ink] off since 30 Nov; the octahedral card has no ink pass)
  m.alphaToCoverage = !!o.msaa;
  m.userData.cutout = true;   // ([render wave 3, S7] it discards: drawn after the solid scenery — render-core cutoutsLast)
  m.customProgramCacheKey = () => `tree-engine-impostor-oct-1-${N}-${o.ft}-${o.msaa ? 1 : 0}${o.taa ? '-taa' : ''}${D ? '-d' : ''}${B ? '-b' : ''}${S ? '-s' : ''}${ST ? `-st${ST}` : ''}${TF ? `-tf${TF.join('_')}` : ''}`;
  if (D) m.uniforms.uDepth = { value: o.depthAtlas.texture };
  if (ST) { m.uniforms.bfSkyTex = SKY_GAP.bfSkyTex; m.uniforms.bfSkyBox = SKY_GAP.bfSkyBox; }
  if (B) { BLUE.value ||= blueNoiseTexture(); m.uniforms.uBlue = BLUE; m.uniforms.uBlueT = BLUE_T; }
  if (o.normAtlas) { const U = m.uniforms; U.uNorm.value = o.normAtlas.texture; U.uRelight.value = 1; U.uSunBake.value.copy(o.bakeSun); }
  return m;
}

/** [tree-growth 8 Dec] The cards' shadow: the same three frames' coverage (the shadow pass's camera is the light). */
export const IMPOSTOR_DEPTH_FRAGMENT = /* glsl */`
  #include <packing>
  uniform sampler2D uAtlas; uniform vec2 uAtlasSize; varying vec4 vF0; varying vec4 vF1; varying vec4 vF2; varying vec2 vCell; varying vec3 vW3; varying float vKeep; varying float vOut; varying float vTint;
  vec2 octUv(vec4 F) { vec2 h = .5 / uAtlasSize / vCell; return F.xy + clamp(F.zw, h, 1. - h) * vCell; }
  float octIn(vec4 F) { return step(0., F.z) * step(F.z, 1.) * step(0., F.w) * step(F.w, 1.); }
  void main() {
    vec3 w = vW3 * vW3 * vW3 * vec3(octIn(vF0), octIn(vF1), octIn(vF2));
    float a = (texture2D(uAtlas, octUv(vF0)).a * w.x + texture2D(uAtlas, octUv(vF1)).a * w.y + texture2D(uAtlas, octUv(vF2)).a * w.z) / max(w.x + w.y + w.z, 1e-3);
    if (a < .5 || vKeep < .5) discard;
    gl_FragColor = packDepthToRGBA(gl_FragCoord.z);
  }`;
