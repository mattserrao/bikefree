// The tree engine's impostor cards (js/world/toolbox/vegetation/tree-engine.js): each far tree a camera-facing card
// that blends the two of its ANGLES photos either side of the view, from the engine's atlas (a row per entry);
// dissolving in and out as it swaps tiers, relit by the atlas's normals when the engine baked them.
// [review 27 Nov] Moved out of tree-engine.js (T14) with its shader unchanged (test/shader-sources.test.mjs).
import * as THREE from '../../../../vendor/three.js';
import { TREE_GRADE, NEAR_TRUNK, NEAR_PLANT, CANOPY_LIFT, LEAF_INK } from './tree-engine.js';   // (used at call time only: the cycle is safe)
import { SURFACE } from '../materials/surface-detail.js';
import { BLUE, BLUE_T, BLUE_GLSL, blueNoiseTexture } from './blue-noise.js';
import { SKY_GAP } from '../atmosphere/canopy-light.js';   // [tree-depth] (stand shading: the stands' cover)

/** Photos round each tree in the atlas (the engine's bake takes this many). */
export const ANGLES = 12;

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
  // ([tree-depth 3 Dec] S: the outline from the depth atlas's coverage, at full size — the colour photos smaller:
  //  tree-engine.js fitCells; ST: far cards in a dense stand shaded as a mass, from the canopy sky light's map; TF: the far
  //  forest thinned, each tree at its own distance)
  const ST = +o.standShade || 0, TF = o.thinFar || null, VO = +o.volume || 0;   // ([Long Valley visual pass] VO: the crowns' volume)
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
        varying vec2 vUv; varying vec2 vUv2; varying float vBlend; varying float vKeep; varying float vOut; varying float vTint; varying vec3 vHue;
        varying float vH; varying float vCut; varying float vTrunk; varying float vGrade; varying vec3 vWP; varying vec2 vRot;${VO ? `
        varying vec2 vCard; varying vec3 vSunC;   // [Long Valley visual pass] the card's own coordinates (−1…1 across, 0…1 up), the sun in its frame` : ''}${D ? `
        varying vec3 vVP; varying float vDK; varying vec4 vPZ;   // [tree-depth] the card's view position, its depth scale (m), the projection's z row` : ''}${B ? `
        varying float vTJ;   // [tree-depth] the tree's own offset for the swap's blue-noise dissolve (the grown models' teJ)` : ''}${B || TF ? `
        float teJ(vec2 p) { vec2 q = floor(p * 4. + .5); vec3 p3 = fract(vec3(q.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }` : ''}${ST ? `
        uniform sampler2D bfSkyTex; uniform vec4 bfSkyBox; varying float vStand; varying float vHr;   // [tree-depth] the stand's cover, the height up the card (0–1)` : ''}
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
          // tree going at its own distance (its own hash) in a short dissolve — no ring, no work on the CPU; the canopy sky
          // light keeps the ground under the stand dark, so the woods read as thick as before
          vKeep *= smoothstep(-.04, 0., teJ(o.xz + vec2(17.3, -9.1)) - smoothstep(${(+TF[0]).toFixed(1)}, ${(+TF[1]).toFixed(1)}, d) * ${(+TF[2]).toFixed(3)});   // [thin far]` : ''}
          if (iS.y < .5 || iS.y > 3.5 || vKeep <= 0. || iB.x <= 0.) { gl_Position = vec4(2., 2., 2., 1.); return; }   // (4: its grown model drawn instead — tree-engine.js castShadows still casts it)
          vec2 dir = to / max(d, 1e-3);
          vec3 right = normalize(vec3(-dir.y, 0., dir.x));${VO ? `
          vCard = vec2(position.x * 2., uv.y); vSunC = vec3(dot(uSunNow, right), uSunNow.y, -dot(uSunNow.xz, dir));` : ''}
          // the side it's seen from, in the tree's own frame (its rotation about y), → one of the photos
          float cr = cos(iA.w), sr = sin(iA.w); vRot = vec2(cr, sr);
          vec2 vl = vec2(-dir.x * cr + dir.y * sr, -dir.x * sr - dir.y * cr);
          float a = atan(vl.x, vl.y); if (a < 0.) a += 6.2831853;
          // the two photos either side of the view, and how far between (the card blends them)
          float fa = a / 6.2831853 * ${A}., f0 = mod(floor(fa), ${A}.), f1 = mod(f0 + 1., ${A}.);
          // ([perf wave B, #4] each photo held for the middle of its sector, the turn to the next over the other half:
          //  half the cards read one photo instead of two — the fragment skips the other's reads)
          vBlend = smoothstep(.25, .75, fract(fa));
          // (each row's place in the atlas and its card's outline: tree-engine.js _impostors — [render wave 4] S8 a small
          //  plant's row at half size, S7x the card trimmed to the silhouette at five heights)
          int rowI = int(iB.z + .5), rung = int(position.y * 4. + .5);
          vec4 rect = texelFetch(uRect, ivec2(0, rowI), 0), h0 = texelFetch(uRect, ivec2(1, rowI), 0);
          float hw = rung == 0 ? h0.x : rung == 1 ? h0.y : rung == 2 ? h0.z : rung == 3 ? h0.w : texelFetch(uRect, ivec2(2, rowI), 0).x;
          float px = position.x * hw, tu = .5 + px;
          vUv = rect.xy + vec2((f0 + tu) * rect.z, uv.y * rect.w);
          vUv2 = rect.xy + vec2((f1 + tu) * rect.z, uv.y * rect.w);
          // (iB.w: the tint, plus 10 × a colour grade — 1 a hero woods' tree, 2 its understory: old-growth.js)
          vGrade = floor(iB.w / 10.); vTint = iB.w - vGrade * 10.; vHue = iH;
          vec3 p = o + right * px * iB.x + vec3(0., position.y * iB.y, 0.);
          p.xz += iL * position.y * iB.y;
          // (a tree beside the path, inside ~30 m: its card's trunk gives way to a 3D bark trunk, in the same dither as
          //  the trunk's own — old-growth.js NEAR_TRUNK — the crown stays the card: user, 24 Nov)
          vH = position.y * iB.y; vWP = p;${ST ? `
          // [tree-depth 3 Dec] (idea 3) a far card's stand: the crown cover over its foot from the canopy sky light's map
          // (G: cover × 100), fading in past the near band — the trees swapping to their grown models stay as they are
          {
            vec2 su = (o.xz - bfSkyBox.xy) * bfSkyBox.z; float cv = 0.;
            if (bfSkyBox.w > 0. && su.x > 0. && su.y > 0. && su.x < 1. && su.y < 1.) cv = textureLod(bfSkyTex, su, 0.).g * 2.55;
            vStand = clamp(cv / 1.1, 0., 1.) * smoothstep(150., 320., d) * ${ST.toFixed(2)}; vHr = position.y;
          }` : ''}
          // (a negative cut: the whole card gives way, nearer — a fern, a herb: near-trunks.js NearPlants)
          vCut = iC < 0. ? 1e4 : iC;
          vTrunk = iC > 0. ? 1. - smoothstep(${NEAR_TRUNK[0].toFixed(1)}, ${NEAR_TRUNK[1].toFixed(1)}, d) : iC < 0. ? 1. - smoothstep(${NEAR_PLANT[0].toFixed(1)}, ${NEAR_PLANT[1].toFixed(1)}, d) : 0.;
          // (the colour gain that matches the card to its grown model, by where the sun is: behind the camera, to a side, ahead)
          {
            vec2 sh = uSunNow.xz; float sl = length(sh);
            float s = sl > 1e-3 ? dot(dir, sh / sl) : 0.;
            int row = int(iB.z + .5);
            vec3 g1 = texelFetch(uGain, ivec2(1, row), 0).rgb;
            vGain = s < 0. ? mix(g1, texelFetch(uGain, ivec2(0, row), 0).rgb, -s) : mix(g1, texelFetch(uGain, ivec2(2, row), 0).rgb, s);
          }
          vec4 mvPosition = viewMatrix * vec4(p, 1.);
          gl_Position = projectionMatrix * mvPosition;${D ? `
          vVP = mvPosition.xyz; vDK = iB.x * .5; vPZ = vec4(projectionMatrix[2][2], projectionMatrix[3][2], projectionMatrix[2][3], projectionMatrix[3][3]);` : ''}${B ? `
          vTJ = teJ(o.xz);` : ''}
          #include <fog_vertex>
        }`,
    fragmentShader: /* glsl */`
        uniform sampler2D uAtlas; uniform sampler2D uSurf; uniform vec2 uAtlasSize; varying vec2 vUv; varying vec2 vUv2; varying float vBlend; varying float vKeep; varying float vOut; varying float vTint; varying vec3 vHue;
        varying float vH; varying float vCut; varying float vTrunk; varying float vGrade; varying vec3 vWP; varying vec2 vRot; varying vec3 vGain;${VO ? `
        varying vec2 vCard; varying vec3 vSunC;` : ''}
        uniform sampler2D uNorm; uniform float uRelight; uniform float uLeafInk; uniform vec3 uSunNow, uSunBake; uniform vec4 uTrans;${D ? `
        uniform sampler2D uDepth; varying vec3 vVP; varying float vDK; varying vec4 vPZ;` : ''}${B ? `
        varying float vTJ;${BLUE_GLSL}` : ''}${ST ? `
        varying float vStand; varying float vHr;` : ''}
        #include <common>
        #include <fog_pars_fragment>
        ${TREE_GRADE}
        // a cubic B-spline sample from four bilinear taps: smooth, no blocks, when the card's magnified
        // [review 27 Nov] every mipmapped sample below takes its gradients from outside the branches (textureGrad): the
        // magnified-card branch isn't uniform across a pixel quad, where implicit derivatives are undefined (iPhone)
        // [tree detail 29 Nov] a Catmull-Rom (5 bilinear taps) rather than the B-spline: the B-spline smooths a magnified
        // card by another texel or so — the user's "blurry crowns" up close; this one keeps the photo's own leaf edges.
        // Clamped (its small overshoot) and kept premultiplied (colour ≤ alpha), so no halo at the silhouette
        vec4 cubic(vec2 uv, vec2 gx, vec2 gy) {
          vec2 tx = 1. / uAtlasSize, p = uv * uAtlasSize, c = floor(p - .5) + .5, f = p - c;
          vec2 w0 = f * (-.5 + f * (1. - .5 * f)), w1 = 1. + f * f * (-2.5 + 1.5 * f), w2 = f * (.5 + f * (2. - 1.5 * f)), w3 = f * f * (-.5 + .5 * f);
          vec2 w12 = w1 + w2, t0 = (c - 1.) * tx, t3 = (c + 2.) * tx, t12 = (c + w2 / w12) * tx;
          float a = w12.x * w0.y, b = w0.x * w12.y, m = w12.x * w12.y, d = w3.x * w12.y, e = w12.x * w3.y;
          vec4 r = (textureGrad(uAtlas, vec2(t12.x, t0.y), gx, gy) * a + textureGrad(uAtlas, vec2(t0.x, t12.y), gx, gy) * b + textureGrad(uAtlas, t12, gx, gy) * m
                  + textureGrad(uAtlas, vec2(t3.x, t12.y), gx, gy) * d + textureGrad(uAtlas, vec2(t12.x, t3.y), gx, gy) * e) / (a + b + m + d + e);
          r = clamp(r, 0., 1.); r.rgb = min(r.rgb, vec3(r.a));
          return r;
        }
        void main() {
          vec2 gx = dFdx(vUv), gy = dFdy(vUv), gx2 = dFdx(vUv2), gy2 = dFdy(vUv2);
          vec2 tpx = (abs(gx) + abs(gy)) * uAtlasSize;   // (fwidth(vUv))
          float mag = clamp(1.25 - max(tpx.x, tpx.y) * 1.25, 0., 1.);
          // [perf wave B, #4] fewer texture reads a pixel: only the photo(s) the card shows (one when it's square to one of
          // the eight sides — most cards most of the time — both only while it turns between two), and the 5-tap cubic
          // read only where the card is magnified past ~1.4× (mag > .3), plain bilinear below that
          bool only0 = vBlend < .02, only1 = vBlend > .98, cub = mag > .3;
          vec4 c0 = vec4(0.), c1 = vec4(0.);
          if (!only1) c0 = cub ? cubic(vUv, gx, gy) : textureGrad(uAtlas, vUv, gx, gy);
          if (!only0) c1 = cub ? cubic(vUv2, gx2, gy2) : textureGrad(uAtlas, vUv2, gx2, gy2);
          vec4 c = only0 ? c0 : only1 ? c1 : mix(c0, c1, vBlend);${D ? `
          // [tree-depth] the depth atlas's depth × coverage and coverage (the outline too, with S)
          vec2 dA = only1 ? vec2(0.) : textureGrad(uDepth, vUv, gx, gy).rg, dB = only0 ? vec2(0.) : textureGrad(uDepth, vUv2, gx2, gy2).rg;
          vec2 dM = only0 ? dA : only1 ? dB : mix(dA, dB, vBlend);` : ''}
          // (the photo's colour, un-premultiplied from its own alpha before the edge is roughened below: dividing by the
          //  roughened alpha brightened every part-covered texel up to 3× — the washed-out, too-light bushes, user 24 Nov,
          //  whose small, magnified cards are mostly part-covered edge)
          float a0 = c.a;${S ? `
          c.a = dM.y;   // [tree-depth] the outline from the full-size shape atlas (the colour photo is smaller)` : ''}
          // a near card, magnified past its photo's texels (user, 24 Nov: "softening the pixelation", trees staying 2D):
          // leaf clusters from the detail texture break up the blocks of colour and roughen the silhouette's staircase
          float det = 0.;   // ([tree detail 29 Nov] the leaf detail's signed strength: applied below, lit by the sun)
          // [crown outline, 30 Nov] the photo's alpha a few texels blurred (a coarser mip): the silhouette of a magnified
          // card is drawn along this smooth contour, not along the texels' own — the "odd outline", a staircase of
          // texel-sized steps round every near crown. The leaf detail below then roughens it at the screen's scale.
          // (shared with the leaf ink, which reads the same blurred alpha)
          float lodB = max(log2(max(max(tpx.x, tpx.y), 1e-4)) + 1.8, mag > 0. ? 1.6 : 0.);
          vec4 cB0 = only1 ? vec4(0.) : textureLod(uAtlas, vUv, lodB), cB1 = only0 ? vec4(0.) : textureLod(uAtlas, vUv2, lodB);
          vec4 cB = only0 ? cB0 : only1 ? cB1 : mix(cB0, cB1, vBlend);
          float aB = cB.a;
          if (mag > 0.) c.a = mix(c.a, smoothstep(.12, .88, aB), .8 * mag);
          if (mag > 0.) {
            vec2 k1 = uAtlasSize / 22., k2 = uAtlasSize / 9.;
            float lf = textureGrad(uSurf, vUv * k1, gx * k1, gy * k1).g, lf2 = textureGrad(uSurf, vUv * k2 + .37, gx * k2, gy * k2).g;
            det = (lf * .6 + lf2 * .4 - .5) * mag;
            c.a = clamp(c.a + (lf2 - .5) * .55 * mag * smoothstep(.15, .85, c.a) * (1. - smoothstep(.85, 1., c.a)) * 2., 0., 1.);
          }
          // the edge's coverage over about a pixel (alpha to coverage under MSAA: soft silhouettes, no sorting)
          // (a hero woods' crown against the sky: its edge feathered over ~2.5 px, not a stepped cut-out — user, 24 Nov)
          // ([crowns, 29 Nov] the user's "stair-stepped outlines": a card magnified past its photo cut its edge along the
          //  texels' bilinear contour — a staircase. The edge now ramps over at least ~two screen pixels, and wider the more
          //  the photo is magnified (mag), so the outline reads soft and round)
          float cov = clamp((c.a - .5) / max(fwidth(c.a) * (vGrade > .5 ? 2.5 : 1.8) + mag * .22, 1e-4) + .5, 0., 1.);${o.steadyFar ? `
          // [flashing, 8 Dec] far off, a card a few pixels wide: its coverage the photo's own (mip-averaged) alpha, not the
          // sharpened edge — a small tree fades in and out under the TAA's average instead of blinking whole pixels
          cov = mix(cov, clamp(c.a * 1.3, 0., 1.), smoothstep(250., 700., length(vWP - cameraPosition)));` : ''}
          if (cov <= 0.) discard;
          ${o.taa ? `// [fidelity2] under the TAA: the coverage as a hashed cut that moves every frame (BLUE_T) — the TAA averages it into
          // the same soft silhouette alpha to coverage gave under MSAA, with no fixed stipple
          if (cov < fract(teBN(.37) + .5)) discard;` : o.msaa ? '' : `// no alpha to coverage (phones): a plain cut at half alpha. The card's faint edge texels, drawn solid with their
          // colour un-premultiplied from a few levels of 8-bit, came out near white: the light halo round the trees.
          if (c.a < .5) discard;`}
          float teDz = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))));
          ${B ? `float teDs = vKeep >= 1. ? .5 : teBN(vTJ);   // ([pixel reads, 4 Dec] read only while the card fades in or out) [tree-depth] the swap's blue noise (the grown models read the same, the same tree's offset)
          if (vOut > .5 ? vKeep <= teDs : vKeep <= 1. - teDs) discard;` : `if (vOut > .5 ? vKeep <= teDz : vKeep <= 1. - teDz) discard;   // the complement of the mid tier's dissolve`}
          if (vH < vCut && vTrunk > teDz) discard;   // the 3D trunk's place (its own dither the exact complement)
          vec3 col = c.rgb / max(a0, .3);
          // ([crown outline] where the smoothed silhouette reaches past the photo's own texels, their colour from the
          //  blurred photo — the leaves' mean, not the near-black of an empty texel)
          if (mag > 0. && a0 < .6) col = mix(cB.rgb / max(cB.a, .05), col, smoothstep(.15, .6, a0));
          if (vGrade > .5) {
            // a hero woods' tree seen from below: its side photo gives way, in a dither, to the overhead leaf layer (the
            // crowns' undersides: old-growth.js canopy) as it comes overhead — user, 24 Nov: "Underside view"
            vec3 dv = vWP - cameraPosition;
            float up = vGrade < 1.5 ? smoothstep(.72, .92, dv.y / max(length(dv), 1e-3)) : 0.;
            // (under MSAA a smooth fade in the edge's coverage — a fixed stipple overhead read as a screen; phones: the dither)
            ${o.msaa ? 'cov *= 1. - up; if (cov <= 0.) discard;' : 'if (up > teDz) discard;'}
            col = treeGrade(col, vGrade, vH);
          }
          // [tree-match 29 Nov] the leaves' part of the photo (the normal atlas's alpha: leaves and sky 1, wood 0), so the
          // canopy light below doesn't light the trunks and limbs (they glowed gold on the cards facing the sun); phones,
          // without the normals: no backlight on the cards (the gain from card-match.js covers it)
          float leafK = 1., transK = 0.;${ST ? `
          float teSunK = .55;   // [tree-depth] (stand shading) how squarely the crown faces the sun here, from the normals` : ''}
          if (uRelight > .5) {
            // ([perf wave B, #4] the normal atlas read once a photo, not twice; only the photo(s) shown)
            vec4 nA = only1 ? vec4(0.) : textureGrad(uNorm, vUv, gx, gy), nB = only0 ? vec4(0.) : textureGrad(uNorm, vUv2, gx2, gy2);
            vec4 nN = only0 ? nA : only1 ? nB : mix(nA, nB, vBlend);
            leafK = smoothstep(.3, .8, nN.a); transK = leafK;
            // the photo relit: its normal (the tree's frame) against the sun now (turned into the tree's frame) over the sun
            // it was photographed in — the lit side follows the real sun however the tree is turned
            vec3 n = normalize(nN.xyz * 2. - 1.);
            vec3 sT = vec3(uSunNow.x * vRot.x - uSunNow.z * vRot.y, uSunNow.y, uSunNow.x * vRot.y + uSunNow.z * vRot.x);
            float d0 = max(dot(n, uSunBake), 0.), d1 = max(dot(n, sT), 0.);${ST ? `
            teSunK = d1;` : ''}
            ${VO ? `// [Long Valley visual pass, 9 Dec] (user: "trees at a distance look flat"; ?look=photo) the crown relit harder:
            // its shaded side and its underside darker, its lit side a touch brighter — a round mass, not a flat cut-out
            col *= mix(clamp((.6 + d1) / (.6 + d0), .65, 1.5), clamp((.22 + d1 * 1.1) / (.22 + d0 * 1.1), .42, 1.6) * mix(.82, 1., smoothstep(-.55, .25, n.y)), ${VO.toFixed(2)} * leafK);` : `col *= clamp((.6 + d1) / (.6 + d0), .65, 1.5);`}
            // ([tree detail 29 Nov] up close the leaf detail is lit: stronger on the clusters facing the sun — their
            //  leaves catch it and their gaps fall dark — softer on the shaded side, so the crown reads as clusters)
            det *= mix(.7, 1.35, d1) * mix(1., 1.25, leafK);
          }
          col *= 1. + det * .75;${VO ? `
          // [Long Valley visual pass] the whole crown shaded as a rounded mass (an ellipsoid over the card: across, up from
          // ~a third of its height), so a crown 100–500 m off has a lit side and a shaded side, not one even tone
          { float cy = (vCard.y - .62) / .4; vec3 cn = vec3(vCard.x, cy * .8, 0.); cn.z = sqrt(max(1. - dot(cn.xy, cn.xy), 0.)); cn = normalize(cn + vec3(0., .25, 0.));
            float cs = dot(cn, normalize(vSunC)) * .5 + .5;
            col *= mix(1., mix(.6, 1.16, cs) * mix(.86, 1., smoothstep(.15, .55, vCard.y)), ${(0.75).toFixed(2)} * ${VO.toFixed(2)} * leafK * smoothstep(45., 110., length(vWP - cameraPosition))); }` : ''}${VO && D ? `
          // [Long Valley visual pass] the crown's depth: its far side (behind the card's plane) in its own shade, its near
          // clusters out in the light — read from the depth atlas
          { float dv = dM.y > .02 ? dM.x / dM.y * 2. - 1. : 0.; col *= mix(1., mix(.68, 1.08, smoothstep(-.7, .6, dv)), ${VO.toFixed(2)} * leafK); }` : ''}${ST ? `
          // [tree-depth 3 Dec] (idea 3: far stands as masses) in a closed stand a crown's lower part stands in its
          // neighbours' shade, and its side away from the sun deeper still: the woods read as a dark mass with lit tops
          // ("shadows are the picture" — SmartImposter's far forest was 16–39 levels too bright until stands were shaded)
          col *= mix(1., mix(.58, 1., smoothstep(.12, .85, vHr)) * mix(.8, 1.04, teSunK), vStand);` : ''}
          // [render wave 2, V3] canopy light: the photo's deepest shade lifted a little (crowns read near-black on their
          // shaded side), and the sun through the leaves when it's behind the crown (thin, darker parts glow warm);
          // the grown near models do the same (tree-engine.js leafMaterial), so the swap between them stays even
          {
            vec3 cc = col * vTint * vHue; float lum = dot(cc, vec3(.2126, .7152, .0722));
            // (a fill in the pixel's own hue, ~CANOPY_LIFT of luminance where the crown is darkest, fading out by .2)
            col += col / max(lum, 2e-3) * (${CANOPY_LIFT.toFixed(3)} * leafK * (1. - smoothstep(.0, .2, lum)));
            float back = pow(max(dot(normalize(vWP - cameraPosition), uSunNow), 0.), 5.);
            col += col * uTrans.rgb * (uTrans.w * transK * back * (1. - smoothstep(.06, .4, lum)));
            // [vivid, 29 Nov] a rim of sunlight round the crown's edge when you look toward the sun (Zwift's backlit trees):
            // the photo's soft edge (its alpha under 1) glows in the sun's colour
            // (only toward the sun, and only the outermost fringe: broader, it outlined every gap inside the crown)
            float rimB = pow(max(dot(normalize(vWP - cameraPosition), uSunNow), 0.), 6.);
            ${VO ? `// [Long Valley visual pass] (user: "bright white edges of imposter cards in certain angles") the rim in the leaves'
            // own hue and gentler: the white part lit every part-covered edge texel toward the sun
            col += col * uTrans.rgb * (.35 * leafK * rimB * (1. - smoothstep(.3, .75, a0)));` : `col += (col / max(lum, .02) * .5 + .5) * uTrans.rgb * (.4 * leafK * rimB * (1. - smoothstep(.3, .75, a0)));`}
          }
          // [leaf ink, 29 Nov] a dark line round each leaf cluster, about a pixel or two wide on screen: where the photo is
          // more covered than its blurred self (a coarser mip: one more read), the cluster's edge — its silhouette and
          // every gap inside the crown (the photo's own soft edge is only ~1 texel: too thin to show)
          if (uLeafInk > 0.) {
            // (inside the crown only — round its gaps and clusters — not along the outer silhouette: there it traced the
            //  photo's staircase; the blurred alpha is near 1 inside a crown and ~.5 on its outline)
            float ink = smoothstep(.04, .3, a0 - aB) * smoothstep(.55, .8, aB);
            col *= 1. - uLeafInk * leafK * .6 * clamp(ink, 0., 1.);
          }
          ${D ? `// [tree-depth] the photo's depth toward the viewer (0.5: the card's own plane; ±1 its half width): the pixel
          // moved along its view ray by it, and that depth written — the crown a solid shape in the depth buffer
          #ifndef USE_LOGARITHMIC_DEPTH_BUFFER
          {
            // (the atlas holds depth × coverage and coverage: filtered, a texel by a gap in the leaves keeps its leaves'
            //  depth — a plain depth filtered toward the card's plane there, and the next crown showed through as a thin dark
            //  line round every gap wherever two crowns met)
            // (eased in over the trunk's first ~2 m: at the foot the card keeps its own plane, where the ground meets it —
            //  pushed forward by the trunk's radius, the photo's flat-cut base stood out over a slope as a pale pedestal)
            float dd = (dM.y > .02 ? dM.x / dM.y * 2. - 1. : 0.) * vDK * smoothstep(.4, 2.2, vH);
            float vz = vVP.z * (1. - dd / max(length(vVP), 1e-3));
            float zn = (vPZ.x * vz + vPZ.y) / (vPZ.z * vz + vPZ.w);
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
  // (the atlas after the merge: UniformsUtils.merge won't clone a render target's texture — it set uAtlas to null,
  //  and the impostors drew nothing: every tree past the mid band was missing)
  m.uniforms.uAtlas.value = atlas;
  m.uniforms.uSurf = SURFACE;
  // [tree-match 29 Nov] the cards' colour gains (card-match.js), three texels a row: 1 until measured
  const gain = new THREE.DataTexture(new Float32Array(3 * rows * 4).fill(1), 3, rows, THREE.RGBAFormat, THREE.FloatType);
  gain.minFilter = gain.magFilter = THREE.NearestFilter; gain.needsUpdate = true;
  m.uniforms.uGain = { value: gain };   // (the shared detail texture: a blank until loaded)
  m.uniforms.uLeafInk = LEAF_INK;   // ([leaf ink] tree-engine.js: 0 rolls it back)
  m.alphaToCoverage = !!o.msaa;
  m.userData.cutout = true;   // ([render wave 3, S7] it discards: drawn after the solid scenery — render-core cutoutsLast)
  m.customProgramCacheKey = () => `tree-engine-impostor-26-${o.ft}-${o.msaa ? 1 : 0}${A !== ANGLES ? `-a${A}` : ''}${o.taa ? '-taa' : ''}${D ? '-d' : ''}${B ? '-b' : ''}${S ? '-s' : ''}${ST ? `-st${ST}` : ''}${TF ? `-tf${TF.join('_')}` : ''}${o.steadyFar ? '-sf' : ''}${VO ? `-v${VO}` : ''}`;
  if (D) m.uniforms.uDepth = { value: o.depthAtlas.texture };
  if (ST) { m.uniforms.bfSkyTex = SKY_GAP.bfSkyTex; m.uniforms.bfSkyBox = SKY_GAP.bfSkyBox; }
  if (B) { BLUE.value ||= blueNoiseTexture(); m.uniforms.uBlue = BLUE; m.uniforms.uBlueT = BLUE_T; }
  if (o.normAtlas) { const U = m.uniforms; U.uNorm.value = o.normAtlas.texture; U.uRelight.value = 1; U.uSunBake.value.copy(o.bakeSun); }
  return m;
}
