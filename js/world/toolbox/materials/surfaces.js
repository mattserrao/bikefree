// World-space surfaces keep the style-C palette while adding detail at both
// riding and scenic camera distances. Everything is procedural and offline.
import * as THREE from '../../../../vendor/three.js';
import { patchShader, anchor } from '../core/shader-patch.js';   // [review 27 Nov]
import { vistaGroundGLSL, vistaCanopyGLSL } from '../atmosphere/vista.js';
import { SURFACE, SURFACE_SUN, SURFACE_GLSL, SURFACE_A, SURFACE_A_ON } from './surface-detail.js';   // [suite]
import { HASH_GLSL, TEX_NOISE_GLSL, NOISE_TEX, FBM_TEX_GLSL, fbmTexture } from './glsl-noise.js';
import { countryKey } from '../region.js';   // [route polish 3]
import { ROCK_GROUND_NORMAL, ROCK_PARS, rockGround } from './rock.js';   // [shared rocks]
import { CLIFF_FACE_PARS, cliffFaceColor } from './cliff-face.js';
import { SNOWFIELD_PARS, snowfieldColor } from './snowfield.js';   // [visual review, round 3] snowfields near the road   // [visual review, round 3] cut-face rock
import { PBR_GLSL, GROUND_PBR, ROCK_PBR, PBR_HEX } from './pbr-sets.js';   // [fidelity2] turf and rock near the camera on the route maps
import { REFLECT as PREV, REFLECT_GLSL as SSR_GLSL } from '../atmosphere/reflect-probe.js';   // [visual rework] the cube capture (High) replaces the screen-space reflections   // [hh water] the lakes mirror last frame's picture (no second render)   // [review 27 Nov] the shared sin-free hash and value noise

const FBM_FN = /* glsl */`
  float bfFbm(vec2 p) {
    return vn2(p) * .57 + vn2(p * 2.07 + 17.) * .28 + vn2(p * 4.13 - 9.) * .15;
  }
`;
const NOISE_FNS = /* glsl */`
  // [hh rock] a near cliff's relief in the face's own plane (f.x across the face, f.y up it, metres): slabs a few
  // metres across, joints running up the face, the edges of exfoliation sheets across it — a height around 0
  float bfFaceRelief(vec2 f) {
    float slab = bfFbm(f * vec2(.17, .11) + 4.) - .5 + (bfFbm(f * vec2(.045, .03) - 2.) - .5) * 1.4;
    float joint = smoothstep(.8, .96, vn2(vec2(f.x * .14, f.y * .02) + 9.));
    float sheet = smoothstep(.9, .975, vn2(vec2(f.x * .018, f.y * .16) - 5.));
    return slab * 1.2 - joint * 1.1 - sheet * .8;
  }
`;
const noise = `${HASH_GLSL}${FBM_FN}${NOISE_FNS}`;
// ([route-perf A] the ground's bfFbm: one read of the pre-summed octaves, glsl-noise.js fbmTexture — was three)
const groundNoise = `${HASH_GLSL}${TEX_NOISE_GLSL}${FBM_TEX_GLSL}${NOISE_FNS}`;

// [route-perf, 30 Nov] opts.noCut: no ground holes (a subway's) and no fade into the real far horizon — no discard in
// the shader. A shader that can discard turns off the GPU's hidden-surface removal for the whole draw (Apple's tile
// GPUs): on an M4 the ground then shaded every pixel it covered, hidden or not — with this and the cheaper noise
// (bfFbm in one read, the fine detail by distance) Hetch Hetchy's frame went 87.5 → 29.8 ms GPU at 1536 × 1152. Route
// scenes without either use it (stylized-terrain.js).
export function makeGroundMaterial(palette, config = {}, farUniform = null, canopyUniform = null, uniforms = {}, vista = null, vkAttr = false, opts = {}) {
  const material = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .98, side: THREE.DoubleSide });
  const canopy = !!canopyUniform;
  const cutFace = +(config.rocks?.cutFace || 0);
  const snowfield = +(config.snowfield?.amount || 0);   // ([visual review, round 3] materials/snowfield.js; off unless the scene asks)   // ([visual review, round 3] the cut-face shader, materials/cliff-face.js; off unless the scene asks)
  // vista kit (js/world/toolbox/atmosphere/vista.js): mountain faces, snow, meadows and canopy that hold up at a distance
  const vk = vistaGroundGLSL(vista, palette, vkAttr), vkCanopy = canopy ? vistaCanopyGLSL(vista, vkAttr) : null;
  // [suite] the common scenery suite's ground: the shared surface detail (turf on the grass, stone dust on the rock)
  const sd = config.suite?.kit === 'common';
  // [osnabrueck] "litter": fall leaves on the lawns and verges (the scene's amount, 0–1): flecks near, their mean far
  const litter = +config.litter || 0;
  const desert = !!palette.desert && sd;   // [route polish, Merzouga] palette.desert: sand with ripples, gravel with stones; the country routes' grass below turned every second patch of it olive and dark
  const meadow = !!countryKey(config) && sd && !desert;   // [route polish 3, 17 Dec] a country route's grass: no tile to see, dry and lush and bare by turns
  if (meadow && palette.turfNeutral == null) palette = { ...palette, turfNeutral: .75 };   // (a turf picture's own green over a green ground was neon: Alpe d'Huez)
  // [osn-v2e] opts.fields { tex, box: (x0, z0, cell) }: the scene's fields drawn in their crops' rows (stylized-terrain.js
  // from the landscape's fieldRaster: scene `fields`); none: the shader is unchanged
  const fields = opts.fields || null;
  material.customProgramCacheKey = () => `bf-ground-pbr2-${cutFace ? 'cf-' : ''}${snowfield ? 'sf-' : ''}vista-${!!vk}-${!!vkCanopy}-${vkAttr}-${sd}-tn2${opts.noCut ? '-nocut' : ''}${litter ? '-litter' : ''}${meadow ? '-meadow' : ''}${desert ? '-desert' : ''}${fields ? '-fields' : ''}${opts.rocks ? '-rocks1' : ''}${opts.vines ? opts.vines.key : ''}${opts.paint ? opts.paint.key : ''}${palette.turfNeutral ? `-turf${palette.turfNeutral}` : ''}`;
  // [subway] holes in the ground (a station's escalator shaft opening): up to 4 rectangles, each {a: (centre x, z,
  // along x, z), b: (half length, half width, on, 0)}, set by the kit that draws what is under them
  const holes = material.userData.holes = { a: { value: Array.from({ length: 4 }, () => new THREE.Vector4()) }, b: { value: Array.from({ length: 4 }, () => new THREE.Vector4()) } };
  material.onBeforeCompile = (shader) => {
    shader.uniforms.bfHoleA = holes.a; shader.uniforms.bfHoleB = holes.b; shader.uniforms.bfNoiseTex = { value: NOISE_TEX }; shader.uniforms.bfFbmTex = { value: fbmTexture() };
    if (opts.noCut) shader.defines = { ...(shader.defines || {}), BF_NOCUT: '' };   // (no discard: opts.noCut above)
    if (fields) { shader.uniforms.bfFieldTex = { value: fields.tex }; shader.uniforms.bfFieldBox = { value: new THREE.Vector3(...fields.box) }; }   // [osn-v2e]
    if (vk) Object.assign(shader.uniforms, vk.uniforms);
    if (opts.rocks) Object.assign(shader.uniforms, opts.rocks);
    if (opts.paint) { Object.assign(shader.uniforms, opts.paint.uniforms); shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), `#include <common>\n${opts.paint.pars}`).replace(anchor('#include <normal_fragment_begin>'), `${opts.paint.color}\n#include <normal_fragment_begin>`); }      // [haleakala treatment] (land-paint.js)
    if (opts.vines) { Object.assign(shader.uniforms, opts.vines.uniforms); shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), `#include <common>\n${opts.vines.pars}`).replace(anchor('#include <normal_fragment_begin>'), `${opts.vines.color}\n#include <normal_fragment_begin>`); }      // [lavaux treatment] (vine-slopes.js)
    if (vkAttr) {
      // vista kit: road-cut depth (x) and fire scar (y) per vertex
      shader.vertexShader = shader.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec2 aVk; varying vec2 vVk;')
        .replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvVk = aVk;');
      shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec2 vVk;');
    }
    if (canopy) {
      // Distant forest: beyond the last real trees the ground rises into a mottled canopy shell
      shader.uniforms.bfCanopy = canopyUniform;
      shader.uniforms.bfCanopyColor = { value: new THREE.Color(palette.canopy || '#2f4a36') };
      shader.vertexShader = shader.vertexShader
        .replace(anchor('#include <common>'), '#include <common>\nattribute float aCanopy; uniform vec4 bfCanopy; varying float vBfCanopy;')
        .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
          vBfCanopy = aCanopy * smoothstep(bfCanopy.x, bfCanopy.x + bfCanopy.y, length(position.xz - cameraPosition.xz));
          transformed.y += vBfCanopy * bfCanopy.z;`);
      shader.fragmentShader = shader.fragmentShader
        .replace(anchor('#include <common>'), '#include <common>\nuniform vec3 bfCanopyColor; varying float vBfCanopy;')
        .replace(anchor('#include <color_fragment>'), vkCanopy ? `#include <color_fragment>
          if (vBfCanopy > .001) ${vkCanopy}` : `#include <color_fragment>
          if (vBfCanopy > .001) {
            float bfCrowns = bfFbm(vBfGround.xz * .09) * .65 + vn2(vBfGround.xz * .31) * .35;
            vec3 bfTop = bfCanopyColor * (.62 + bfCrowns * .7);
            diffuseColor.rgb = mix(diffuseColor.rgb, bfTop, smoothstep(0., .6, vBfCanopy));
          }`);
    }
    // v0.11.2: x inner radius, y band, z on — beyond the hand-off the real far terrain takes over
    shader.uniforms.bfFar = farUniform || { value: new THREE.Vector4(1500, 400, 0, 0) };
    shader.uniforms.bfRock = { value: new THREE.Color(palette.rock) };
    shader.uniforms.bfSoil = { value: new THREE.Color(palette.steepSoil || '#a59370') };
    shader.uniforms.bfGrassCol = { value: new THREE.Color(palette.grass || '#6f8a4c') };
    shader.uniforms.bfSnowLine = { value: config.snowLineM || 1000000 };
    if (cutFace) shader.uniforms.bfCutFace = { value: cutFace };
    if (snowfield) { shader.uniforms.bfSnowfield = { value: snowfield }; shader.uniforms.bfSnowDirt = { value: new THREE.Color(config.snowfield.dirt || '#8d857a') }; }
    // Glacier: the cliffs show the park's rock formations — red and green argillite, grey limestone above, the dark sill
    const formations = config.terrain === 'real-mountain' && palette.argillite;
    if (formations) {
      shader.defines = { ...(shader.defines || {}), BF_FORMATIONS: '' };
      shader.uniforms.bfArgRed = { value: new THREE.Color(palette.cliff) };
      shader.uniforms.bfArgGreen = { value: new THREE.Color(palette.argillite) };
      shader.uniforms.bfSnowColor = { value: new THREE.Color(palette.snow || '#eef2f3') };
    }
    shader.uniforms.uTime = uniforms.uTime || { value: 0 };
    // [fidelity2] the PBR turf and rock sets (pbr-sets.js; loaded by the world, neutral until then)
    Object.assign(shader.uniforms, { uGPA: GROUND_PBR.albedo, uGPN: GROUND_PBR.nra, uGPOn: GROUND_PBR.on, uGPMean: GROUND_PBR.mean, uRPA: ROCK_PBR.albedo, uRPN: ROCK_PBR.nra, uRPOn: ROCK_PBR.on, uRPMean: ROCK_PBR.mean, bfPbrHex: PBR_HEX });
    shader.uniforms.bfCloud = uniforms.bfCloud || { value: new THREE.Vector4(0, 0, 0, 0) };
    shader.uniforms.bfWet = uniforms.bfWet || { value: 0 };
    if (sd) { shader.uniforms.uSurf = SURFACE; shader.uniforms.uSurfA = SURFACE_A; shader.uniforms.uSurfAOn = SURFACE_A_ON; shader.uniforms.uSurfSun = SURFACE_SUN; shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), `#include <common>\n${SURFACE_GLSL}`); }
    shader.vertexShader = shader.vertexShader
      .replace(anchor('#include <common>'), '#include <common>\nvarying vec3 vBfGround; varying vec3 vBfGroundNormal;\nattribute float aRealH; uniform vec4 bfFar;')
      // Approaching the hand-off, the stylized ground eases onto the real terrain's height so the two meet without a step.
      .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
        if (bfFar.z > .5) {
          float bfMorph = smoothstep(bfFar.x - 1000., bfFar.x - bfFar.y * .5, length(position.xz - cameraPosition.xz));
          transformed.y = mix(transformed.y, aRealH, bfMorph);
        }`)
      .replace(anchor('#include <worldpos_vertex>'), '#include <worldpos_vertex>\nvBfGround = (modelMatrix * vec4(transformed, 1.)).xyz; vBfGroundNormal = normalize(mat3(modelMatrix) * objectNormal);');
    shader.fragmentShader = shader.fragmentShader
      .replace(anchor('#include <common>'), `#include <common>
        varying vec3 vBfGround; varying vec3 vBfGroundNormal;
        uniform vec3 bfRock; uniform vec3 bfSoil; uniform vec3 bfGrassCol; uniform float bfSnowLine; uniform vec4 bfFar;
        uniform float uTime; uniform vec4 bfCloud; uniform float bfWet;
        uniform vec4 bfHoleA[4]; uniform vec4 bfHoleB[4];${fields ? '\n        uniform sampler2D bfFieldTex; uniform vec3 bfFieldBox;' : ''}
        #ifdef BF_FORMATIONS
        uniform vec3 bfArgRed; uniform vec3 bfArgGreen; uniform vec3 bfSnowColor;
        #endif
        ${groundNoise}
        ${PBR_GLSL}
        uniform sampler2D uGPA, uGPN, uRPA, uRPN; uniform float uGPOn, uRPOn; uniform vec3 uGPMean, uRPMean;
        float bfPw = 0.; vec3 bfPn = vec3(0., 0., 1.); float bfPr = 1.;
        ${vk ? vk.pars : ''}
        ${opts.rocks ? ROCK_PARS : ''}
        ${cutFace ? CLIFF_FACE_PARS : ''}
        ${snowfield ? SNOWFIELD_PARS : ''}`)
      .replace(anchor('#include <clipping_planes_fragment>'), `#include <clipping_planes_fragment>
        #ifndef BF_NOCUT
        for (int i = 0; i < 4; i++) {
          if (bfHoleB[i].z < .5) continue;
          vec2 bfD = vBfGround.xz - bfHoleA[i].xy;
          if (abs(dot(bfD, bfHoleA[i].zw)) < bfHoleB[i].x && abs(dot(bfD, vec2(-bfHoleA[i].w, bfHoleA[i].z))) < bfHoleB[i].y) discard;
        }
        // 7.3b: smooth hand-off to the real far terrain. Across the band the stylized ground fades out (alpha,
        // blended by setGroundHandoff) over the far terrain, which is drawn first and solid under the whole band:
        // a colour crossfade, no per-pixel screen-door dither (that read as a fine halftone of dots on the hills)
        #endif
        float bfFarA = 1.;
        #ifndef BF_NOCUT
        if (bfFar.z > .5) {
          float bfFarT = smoothstep(bfFar.x - bfFar.y * .5, bfFar.x + bfFar.y * .5, length(vBfGround.xz - cameraPosition.xz));
          if (bfFarT > .996) discard;
          bfFarA = 1. - bfFarT;
        }
        #endif`)
      .replace(anchor('#include <opaque_fragment>'), 'diffuseColor.a *= bfFarA;\n#include <opaque_fragment>')
      .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        vec3 bp = vBfGround;
        float bfDistance = length(cameraPosition - bp);
        float bfNear = 1. - smoothstep(180., 1200., bfDistance);
        float bfSlope = 1. - abs(normalize(vBfGroundNormal).y);
        float bfCliff = smoothstep(.12, .48, bfSlope);
        // [hh rock] on steep ground the plan-view (xz) noise smears into long vertical streaks: sample it in the
        // face's own plane there (across the face, and up), so cliffs get rock-sized detail, not stretched mush
        // (two fixed vertical projections, x–up and z–up, blended by which way the face looks: a coordinate turned
        //  with the normal would shear across the long, thin triangles of a steep face)
        vec3 bfN = normalize(vBfGroundNormal);
        ${cutFace ? `{ vec3 cfG = normalize(cross(dFdx(bp), dFdy(bp))); if (abs(cfG.y) < .75) bfN = normalize(mix(bfN, cfG * sign(dot(cfG, bfN) + 1e-4), .85)); }   // ([visual review, round 3] a road cut is a few tall triangles: the smooth ground normal there leans the wrong way and picked the projection along the face — the long streaks. The face's own normal picks it)` : ''}
        vec2 bfW = abs(bfN.xz) + 1e-3; bfW /= bfW.x + bfW.y;   // x: faces looking along ±x (sample z–up), y: along ±z (x–up)
        vec2 bfFz = vec2(bp.z, bp.y), bfFx = vec2(bp.x, bp.y);
        // [perf] one projection — the one the face looks along — and both only in a narrow band round 45°, where
        // they cross-fade (each sample on a steep pixel is a few noise lookups: twice everywhere cost a third of the frame)
        float bfWz = smoothstep(.4, .6, bfW.x);
        vec2 bfFd = bfWz > .5 ? bfFz : bfFx;
        bool bfBoth = bfWz > .001 && bfWz < .999;
        #define BF_FACE(F) (bfBoth ? mix(F(bfFx), F(bfFz), bfWz) : F(bfFd))
        #define BF_PATCH(q) bfFbm((q) * .025)
        #define BF_FINE(q) bfFbm((q) * .65)
        // (steepness of the triangle itself too: the smoothed vertex normals of a sliver up a steep face read far
        //  gentler than it is)
        float bfTri = 1. - abs(normalize(cross(dFdx(bp), dFdy(bp))).y);
        float bfSl2 = max(bfSlope, bfTri * .9);
        float bfSteep = smoothstep(.15, .4, bfSl2);   // (the projection switches on the slopes; the rock look on the cliffs)
        // ([route-perf] what the normal and the lights read, set by the colour below: declared up front)
        float bfRk = 0., bfRh = 0.;
        ${vk ? vk.decl : ''}
        ${opts.rocks ? 'vec2 rkN = vec2(0.); float rkK = 0.;' : ''}
        // [hh rock] a steep face of the height field is long, thin triangles running up the slope: the vertex colours
        // (grass here, rock there) smear along them into stripes. On the steep ground near by, the colour is decided
        // here, per pixel, from the slope and a face-plane noise, instead
        {
          #define BF_MOTTLE(q) bfFbm((q) * .06 + 31.)
          float bfSheer = smoothstep(.3, .5, bfSlope) * (1. - smoothstep(250., 500., bfDistance));
          float bfMot = bfSheer > .001 ? BF_FACE(BF_MOTTLE) : .5;
          vec3 bfFaceCol = mix(bfGrassCol * (.82 + bfMot * .3), bfRock, smoothstep(.55, .75, bfSlope + (bfMot - .5) * .35));
          diffuseColor.rgb = mix(diffuseColor.rgb, bfFaceCol, bfSheer);
        }
        float bfPatches = bfFbm(bp.xz * .025); if (bfSteep > .001) bfPatches = mix(bfPatches, BF_FACE(BF_PATCH), bfSteep);   // (the face's samples only where it's steep: the cost stays off the flats)
        // ([perf] the fine and grass detail only where they show: they're faded out by 1.2 km)
        float bfFine = .5, bfGrass = .5;
        // ([route-perf B] and only within ~350 m: past that a pixel spans more than their pattern, fading to its mean)
        float bfFineK = 1. - smoothstep(250., 350., bfDistance);
        if (bfFineK > 0.) {
          bfFine = bfFbm(bp.xz * .65); if (bfSteep > .001) bfFine = mix(bfFine, BF_FACE(BF_FINE), bfSteep);
          #define BF_GRASS(q) bfFbm((q) * .16 + vec2(0., vn2((q) * .008) * 4.))
          bfGrass = BF_GRASS(bp.xz); if (bfSteep > .001) bfGrass = mix(bfGrass, BF_FACE(BF_GRASS), bfSteep);
          bfFine = mix(.5, bfFine, bfFineK); bfGrass = mix(.5, bfGrass, bfFineK);
        }
        diffuseColor.rgb *= .72 + bfPatches * .48;
        diffuseColor.rgb = mix(diffuseColor.rgb, bfSoil * (.82 + bfFine * .28), smoothstep(.62, .83, bfPatches) * .38 * (1. - bfCliff));
        diffuseColor.rgb *= 1. + (bfGrass - .5) * .23 * bfNear * (1. - bfCliff);
        float bfStrata = .5 + .5 * sin(bp.y * .29 + bfFbm(bp.xz * .022) * 6.);
        float bfSeams = smoothstep(.77, .94, bfStrata);
        float bfWeather = bfFbm(vec2(bp.x + bp.z, bp.y * 1.7) * .045);
        vec3 bfStone = bfRock * (.68 + bfWeather * .49 + bfStrata * .16);
        bfStone *= 1. - bfSeams * .14;
        // [hh rock] the face's own structure: exfoliation sheets (broad, lighter and darker slabs), joints (thin dark
        // fractures running up the face) and water streaks (dark stains down it), all in the face's plane
        #define BF_SHEET(q) bfFbm((q) * vec2(.011, .026) + 3.)
        #define BF_JOINT(q) smoothstep(.8, .97, vn2(vec2((q).x * .07, (q).y * .007) + 11.))
        #define BF_STAIN(q) (smoothstep(.5, .85, vn2(vec2((q).x * .16, (q).y * .0035) - 7.)) * (.6 + .4 * vn2((q) * .05)))
        // ([route-perf B] the face's structure within ~900 m; beyond, its mean)
        float bfFaceK = 1. - smoothstep(700., 900., bfDistance);
        if (bfCliff > .001 && bfFaceK > 0.) {
          float bfSheet = BF_FACE(BF_SHEET), bfJoint = BF_FACE(BF_JOINT), bfStain = BF_FACE(BF_STAIN);
          bfStone *= mix(1., (.84 + bfSheet * .32) * (1. - bfJoint * .3) * (1. - bfStain * .2), bfFaceK);
        }
        #ifdef BF_FORMATIONS
          // formation bands follow the (gently warped) elevation, like the layers along the Garden Wall
          float bfF = bp.y + (bfFbm(bp.xz * .0011) - .5) * 160.;
          vec3 bfForm = mix(bfArgRed, bfArgGreen, smoothstep(.3, .7, .5 + .5 * sin(bfF * .019 + 1.3)));
          bfForm = mix(bfForm, bfRock * 1.05, smoothstep(1880., 2020., bfF));
          bfForm = mix(bfForm, vec3(.2, .21, .2), (1. - smoothstep(6., 14., abs(bfF - 2120.))) * .85);
          bfStone = bfForm * (.7 + bfWeather * .42 + bfStrata * .14) * (1. - bfSeams * .16);
        #endif
        diffuseColor.rgb = mix(diffuseColor.rgb, bfStone, bfCliff * .88);
        ${meadow || desert ? `
        // [route polish 3] (owner, 8 photos: "repeating grass texture") the turf tile laid twice, the second half again as large and turned,
        // each showing through the other in patches that never line up; then the meadow itself: tufts, drier and greener drifts
        // at 4, 20 and 90 m, worn earth between them
        if (bfDistance < 140.) {
          vec2 bfQ = bfSteep > .5 ? bfFd : bp.xz, bfQ2 = mat2(.8, -.6, .6, .8) * bfQ;
          float bfTw = smoothstep(.38, .62, vn2(bfQ * .23) * .6 + vn2(bfQ * .71 + 9.) * .4);
          float bfTurf = bfTw < .01 ? surfaceDetail(bfQ, 2, 2.6, bfDistance, 1.) : bfTw > .99 ? surfaceDetail(bfQ2, 2, 4.1, bfDistance, 1.) : mix(surfaceDetail(bfQ, 2, 2.6, bfDistance, 1.), surfaceDetail(bfQ2, 2, 4.1, bfDistance, 1.), bfTw);
          diffuseColor.rgb *= mix(bfTurf, (bfCliff > .001 ? surfaceDetail(bfFd, 1, 3.4, bfDistance, .8) : 1.), bfCliff);
        }` : sd ? `if (bfDistance < 140.) diffuseColor.rgb *= mix(surfaceDetail(bfSteep > .5 ? bfFd : bp.xz, 2, 2.6, bfDistance, 1.), (bfCliff > .001 ? surfaceDetail(bfFd, 1, 3.4, bfDistance, .8) : 1.), bfCliff);   // ([perf] one sample each: the face's or the plan's; none past 140 m, where it has faded out)` : ''}
        // [gap 11] the middle distance (user, 26 Nov — the open hills read as one flat colour): grass clumps and bare
        // patches at 9 m and 3 m, and run-off streaks down the slope, from where the near detail tile stops out to ~2 km
        {
          float bfMid = smoothstep(30., 120., bfDistance) * (1. - smoothstep(900., 2200., bfDistance));
          #define BF_CLUMP(q) (bfFbm((q) * .11) * .62 + vn2((q) * .33) * .38)
          float bfClump = BF_CLUMP(bp.xz); if (bfSteep > .001) bfClump = mix(bfClump, BF_FACE(BF_CLUMP), bfSteep);
          vec2 bfDown = normalize(vBfGroundNormal.xz + 1e-4);
          float bfStreak = vn2(vec2(dot(bp.xz, vec2(-bfDown.y, bfDown.x)) * .09, dot(bp.xz, bfDown) * .012)) * smoothstep(.08, .3, bfSlope) * (1. - bfCliff * .8) * smoothstep(90., 260., bfDistance);   // ([hh rock] near by, a 7:1 streak reads as a smear on a bank)
          diffuseColor.rgb *= 1. + ((bfClump - .5) * .34 + (bfStreak - .5) * .26) * bfMid;
        }
        diffuseColor.rgb *= 1. + (bfFine - .5) * .12 * bfNear;
        float bfSnow = smoothstep(bfSnowLine, bfSnowLine + 240., bp.y) * smoothstep(.15, .65, abs(normalize(vBfGroundNormal).y));
        #ifdef BF_FORMATIONS
          // midsummer: lingering snowfields in the cirques and on the north faces, bare rock between
          float bfDrift = bfFbm(bp.xz * .0021 + 5.) + max(0., -normalize(vBfGroundNormal).z) * .35 - bfSlope * .25;
          bfSnow = smoothstep(bfSnowLine - 250., bfSnowLine + 350., bp.y + bfDrift * 300.) * smoothstep(.55, .72, bfDrift) * smoothstep(.2, .55, abs(normalize(vBfGroundNormal).y));
          diffuseColor.rgb = mix(diffuseColor.rgb, bfSnowColor * .92, bfSnow);
        #else
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.8, .82, .78), bfSnow);
        #endif
        float bfStraw = ${meadow ? '1. - smoothstep(.92, 1.1, diffuseColor.g / max(diffuseColor.r, .001))' : '0.'};   // ([region toolbox, 18 Dec] straw ground stays straw: the meadow's lush half and the turf picture turned the steppe green)
        ${vk ? vk.color : ''}
        ${opts.rocks ? rockGround(!!vk) : ''}
        ${cutFace ? cliffFaceColor(config.rocks?.lichen) : ''}
        ${snowfield ? snowfieldColor(vk ? 'max(bfSnow, vkSnowAll)' : 'bfSnow') : ''}
        ${desert ? `{
          float dk = (1. - bfCliff) * (1. - smoothstep(500., 1500., bfDistance));
          if (dk > .01) {
            float m90 = bfFbm(bp.xz * .011 + 3.), m20 = bfFbm(bp.xz * .05 + 21.), m4 = bfFbm(bp.xz * .27 + 77.), lum = dot(diffuseColor.rgb, vec3(.3, .59, .11));
            float sand = smoothstep(.27, .4, lum + (m4 - .5) * .12);                                     // the palest ground is sand, the rest gravel and stones
            diffuseColor.rgb *= 1. + ((m90 - .5) * .5 + (m20 - .5) * .45 + (m4 - .5) * .25) * dk;
            diffuseColor.rgb *= mix(vec3(1.), vec3(1.14, 1.02, .8), dk * (.35 + .65 * sand));                  // (gold, not pink)
            float n1 = 1. - smoothstep(30., 75., bfDistance);
            if (n1 > 0.) {
              float ph = dot(bp.xz, vec2(.62, .78)) * 9. + bfFbm(bp.xz * .09) * 26. + bfFbm(bp.xz * .35) * 7., w = abs(fract(ph / 6.2832) * 2. - 1.);
              diffuseColor.rgb *= 1. + sand * n1 * (smoothstep(.1, .9, w) - .5) * .16 * (1. - smoothstep(.5, 1.4, fwidth(ph))) * smoothstep(.42, .66, m20 * .6 + m4 * .4);   // wind ripples, 0.7 m apart, in patches
              for (int k = 0; k < 2; k++) {                                                             // stones of two sizes, each lit on one side
                float cs = k == 0 ? .42 : .15; vec2 c = bp.xz / cs, id = floor(c), q = fract(c) - .5 - (vec2(hw21(id + 3.), hw21(id + 7.)) - .5) * .5; float sz = .14 + .2 * hw21(id + 11.), d = length(q * vec2(1., 1.25));
                float st = (1. - smoothstep(sz * .8, sz, d)) * step(hw21(id + 19.), (k == 0 ? .3 : .5) * (1. - sand * .93) * smoothstep(.3, .6, m4 + .12)) * (1. - smoothstep(.5, 1.2, fwidth(c.x) + fwidth(c.y)));
                vec3 sc = mix(vec3(.07, .058, .05), vec3(.36, .26, .18), pow(hw21(id + 29.), 2.)) * (1. + 1.1 * clamp(dot(q, uSurfSun.xz) / sz, -.6, 1.));
                diffuseColor.rgb = mix(diffuseColor.rgb, sc, st * n1 * .9);
              }
            }
          }
        }` : ''}
        ${meadow ? `{
          float bfMk = (1. - bfCliff) * (1. - bfSnow) * (1. - smoothstep(500., 1500., bfDistance));
          if (bfMk > .01) {
            float m90 = bfFbm(bp.xz * .011 + 3.), m20 = bfFbm(bp.xz * .05 + 21.), m4 = bfFbm(bp.xz * .27 + 77.);
            float dry = clamp((m90 - .5) * 2.4 + (m20 - .5) * 2. + (m4 - .5) * 1.2, -.9, .9) * bfMk;
            diffuseColor.rgb *= dry > 0. ? mix(vec3(1.), mix(vec3(1.42, 1.14, .78), vec3(1.34, 1.16, .94), bfStraw), dry) : mix(vec3(1.), mix(vec3(.58, .78, .56), vec3(.80, .74, .62), bfStraw), -dry);
            // (a lawn's one clean green is what read as flat: greens lose some of their colour, in patches)
            float gl = dot(diffuseColor.rgb, vec3(.3, .59, .11)), green = smoothstep(1.08, 1.5, diffuseColor.g / max(diffuseColor.r, .001));
            diffuseColor.rgb = mix(diffuseColor.rgb, gl * vec3(1.1, .98, .6), green * (.48 + .35 * m20) * bfMk); diffuseColor.rgb *= 1. - green * (.22 + .34 * smoothstep(.08, .2, gl)) * bfMk;
            float nearM = 1. - smoothstep(25., 80., bfDistance);
            if (nearM > 0.) {
              float tuft = vn2(bp.xz * 1.9) * .5 + vn2(bp.xz * 4.7 + 13.) * .5;                      // clumps a hand to half a metre across
              diffuseColor.rgb *= 1. + (tuft - .5) * .95 * nearM;
              float bl = 1. - smoothstep(9., 30., bfDistance); if (bl > 0.) diffuseColor.rgb *= 1. + ((vn2(bp.xz * 21.) * .6 + vn2(bp.xz * 47.) * .4) - .5) * .8 * bl;   // blades and their shade
              float bare = smoothstep(.54, .66, m4 * .55 + tuft * .3 + m20 * .15) * nearM;           // worn earth and thatch between them
              diffuseColor.rgb = mix(diffuseColor.rgb, mix(diffuseColor.rgb, bfSoil, .55) * (.72 + .5 * vn2(bp.xz * 17.)), bare * .85);
            }
          }
        }` : ''}
        // [hh rock] near cliffs (within ~300 m): the rock's own structure on the face — slabs, joints, sheet
        // edges and water stains — in colour here and in the light below, so a steep face built from a few long
        // triangles reads as rock, not as a smooth smeared wall
        bfRk = bfCliff * (1. - smoothstep(160., 320., bfDistance))${opts.rocks ? ' * (1. - .7 * min(1., rkK))' : ''};
        bfRh = 0.;   // the relief's height (m-ish); its slope comes from the screen-space derivatives below
        if (bfRk > .01) {
          #define BF_RELIEF(q) bfFaceRelief(q)
          bfRh = BF_FACE(BF_RELIEF);
          #define BF_STAINR(q) (smoothstep(.55, .85, vn2(vec2((q).x * .25, (q).y * .008) + 21.)) * (.5 + .5 * vn2((q) * .08)))
          #define BF_GRAIN(q) bfFbm((q) * .3)
          diffuseColor.rgb *= 1. + (bfRh * .38 - BF_FACE(BF_STAINR) * .25 + (BF_FACE(BF_GRAIN) - .5) * .12) * bfRk;
        }${fields ? `
        float bfLitK = 1.;
        {
          // [osn-v2e] the scene's fields (landscape.js fieldRaster, opts.fields): each crop drawn in its own rows, in
          // field-local coordinates (the rows run the field's long way) — ploughed furrows, straw stubble with its
          // swaths and tramlines, maize stubble's rows of stumps, winter wheat's green drills on brown — with a grass
          // margin and a headland at the edges; the open grass rough; the fall's leaves only near the field edges
          vec2 fq = (bp.xz - bfFieldBox.xy) / bfFieldBox.z;
          ivec2 fsz = textureSize(bfFieldTex, 0);
          if (fq.x > 1. && fq.y > 1. && fq.x < float(fsz.x) - 1. && fq.y < float(fsz.y) - 1.) {
            vec4 fT = texelFetch(bfFieldTex, ivec2(fq), 0);
            float code = floor(fT.r * 255. + .5);
            if (code > .5 && code < 7.5 || code > 8.5) {
              vec2 fg = fq - .5; ivec2 fi = ivec2(floor(fg)); vec2 ff = fract(fg);
              float ed = mix(mix(texelFetch(bfFieldTex, fi, 0).b, texelFetch(bfFieldTex, fi + ivec2(1, 0), 0).b, ff.x),
                             mix(texelFetch(bfFieldTex, fi + ivec2(0, 1), 0).b, texelFetch(bfFieldTex, fi + ivec2(1, 1), 0).b, ff.x), ff.y) * 25.5;
              float fa = fT.g * 3.14159265, fh = fT.a;
              vec2 fdir = vec2(cos(fa), sin(fa));
              float fu = dot(bp.xz, fdir), fv = dot(bp.xz, vec2(-fdir.y, fdir.x));
              float near = 1. - smoothstep(20., 45., bfDistance);
              float soil = bfFbm(bp.xz * .03 + fh * 17.);   // damp and dry patches, metres across
              vec3 col;
              #define BF_ROWS(v, per) (fract((v) / (per)))
              #define BF_AA(v, per) smoothstep(.25, .65, fwidth((v) / (per)))
              if (code < 1.5) {
                // ploughed: dark earth turned in furrow slices (~1.1 m from the road's height: the sunlit face of each
                // ridge and the furrow's shadow); a dead furrow between the plough's lands every ~24 m; clods near
                col = mix(vec3(.23, .215, .2), vec3(.3, .28, .255), soil);   // (near grey: the golden light and the grade warm it to brown)
                float s = BF_ROWS(fv, 1.1), k = BF_AA(fv, 1.1);
                float prof = s < .62 ? 1.05 + .45 * s : .45 + .25 * smoothstep(.62, 1., s);
                col *= mix(prof, .93, k);
                float dead = 1. - smoothstep(.3, .9 + fwidth(fv) * 1.5, abs(fract((fv + fh * 24.) / 24.) - .5) * 24.);
                col *= 1. - .35 * dead;
                col *= 1. + (vn2(bp.xz * 7.) - .5) * .4 * near;   // (clods)
              } else if (code < 2.5) {
                // stubble: pale straw; the stalks' drill rows (12.5 cm) near, the combine's swaths (~6 m, a little
                // lighter and darker by turns, the chopped straw spread down each) and the sprayer's tramlines (18 m)
                col = mix(vec3(.7, .68, .61), vec3(.78, .75, .67), soil);
                float sw = floor((fv + fh * 6.) / 6.);
                col *= mix(.92 + .14 * hw21(vec2(sw, fh * 9.)), 1., BF_AA(fv, 6.) * .7);
                col *= 1. - .22 * smoothstep(.55, .85, BF_ROWS(fv, .125)) * (1. - BF_AA(fv, .125));
                float tv = abs(fract((fv + fh * 18.) / 18.) - .5) * 18.;
                float tram = 1. - smoothstep(.22, .32 + fwidth(fv) * 1.2, abs(tv - .9));
                col = mix(col, vec3(.36, .34, .31), tram * .8);
                col = mix(col, vec3(.42, .5, .24), smoothstep(.62, .8, bfFbm(bp.xz * .08 + 5.)) * .35);   // volunteer green
              } else if (code < 3.5) {
                // maize stubble: bare brown earth under shredded stalks, the rows 75 cm apart, a stump every ~18 cm along
                // each row (pale cut tops, their shadows) near the eye
                col = mix(vec3(.28, .265, .245), vec3(.35, .33, .3), soil);
                col = mix(col, vec3(.64, .62, .54), smoothstep(.45, .8, bfFbm(bp.xz * .9 + 3.)) * .5);
                float s = abs(BF_ROWS(fv, .75) - .5) * .75, k = BF_AA(fv, .75);
                float ridge = 1. - smoothstep(.08, .2, s);
                col = mix(col, mix(col * .62, vec3(.6, .57, .5), ridge * .7 + .3), 1. - k * .85);
                vec2 sc = vec2(floor(fu / .18), floor(fv / .75 + .5));
                vec2 sd = vec2(fract(fu / .18) - .5, (fv / .75 - sc.y) * 4.17) - (vec2(hw21(sc), hw21(sc + 3.)) - .5) * vec2(.3, .2);
                float stump = (1. - smoothstep(.2, .32, length(sd))) * step(.15, hw21(sc + 7.)) * near;
                col = mix(col, vec3(.8, .76, .64), stump);
                col *= 1. - .4 * (1. - smoothstep(.2, .38, length(sd - vec2(.25, .15)))) * (1. - stump) * near;
              } else if (code < 4.5) {
                // winter wheat just up: the seedbed's fine brown, the drills' green rows (12.5 cm) near, the drill's
                // 3 m passes and the 24 m tramlines farther (the rows' green a haze at a distance)
                col = mix(vec3(.29, .275, .255), vec3(.36, .34, .31), soil);
                float s = abs(BF_ROWS(fv, .125) - .5) * 2., k = BF_AA(fv, .125);
                vec3 green = vec3(.38, .5, .26);
                col = mix(col, green, mix(1. - smoothstep(.22, .45, s), .3, k) * (.75 + .5 * bfFbm(bp.xz * .05 + 9.)));
                col *= 1. + .07 * (step(.5, fract((fv + fh * 3.) / 6.)) * 2. - 1.) * (1. - BF_AA(fv, 6.));
                float tv = abs(fract((fv + fh * 24.) / 24.) - .5) * 24.;
                col = mix(col, vec3(.26, .245, .23), (1. - smoothstep(.22, .32 + fwidth(fv) * 1.2, abs(tv - .9))) * .85);
              } else if (code < 5.5 || code > 6.5 && code < 7.5) {
                // pasture (and the orchard's grass): grazed green, darker tussocks the cattle leave
                col = mix(vec3(.36, .5, .22), vec3(.44, .57, .27), soil);
                col *= 1. - .18 * smoothstep(.55, .75, bfFbm(bp.xz * .35 + fh * 5.));
                col *= 1. + (vn2(bp.xz * 3.) - .5) * .22 * near;
              } else {
                // meadow and the open grass: rough autumn grass, straw-coloured tussocks and dead patches through it
                col = mix(vec3(.46, .5, .26), vec3(.53, .55, .3), soil);
                col = mix(col, vec3(.66, .6, .38), smoothstep(.5, .78, bfFbm(bp.xz * .22 + 4.)) * .45);
                col *= 1. + (vn2(bp.xz * 2.5) - .5) * .3 * near;
              }
              if (code < 4.5) {
                // the edge: a grass margin (~1.8 m) between the field and its neighbour, its hedge or its track
                vec3 marg = mix(vec3(.42, .5, .25), vec3(.6, .56, .35), smoothstep(.4, .8, bfFbm(bp.xz * .6)));
                col = mix(col, marg, 1. - smoothstep(1.4, 2.2, ed));
              }
              diffuseColor.rgb = pow(col, vec3(2.2));
              bfLitK = code > 8.5 ? .2 : 1. - smoothstep(1., 3.5, ed);
            }
          }
        }
` : ''}${litter ? `
        {
          // [osnabrueck] fall leaves on the grass: drifts a few metres across (thicker in places), single leaves
          // ~12 cm in a jittered grid near the eye, their colours' mean farther off; only on green ground
          vec3 c0 = diffuseColor.rgb;
          float grassy = smoothstep(.0, .04, c0.g - max(c0.r, c0.b) * .95);
          float drift = smoothstep(.35, .75, bfFbm(bp.xz * .09 + 3.) * .7 + bfFbm(bp.xz * .5) * .3);
          float amount = ${litter.toFixed(3)} * grassy * (.25 + drift * .75)${fields ? ' * bfLitK' : ''};
          vec2 lc = floor(bp.xz / .16), lf = fract(bp.xz / .16) - .5;
          float lh = hw21(lc), lsz = .16 + hw21(lc + 9.) * .14;
          vec2 lq = lf + (vec2(hw21(lc + 3.), hw21(lc + 5.)) - .5) * .5; lq = vec2(lq.x + lq.y * (hw21(lc + 11.) - .5), lq.y * 1.6);   // (a leaf: an ellipse, turned)
          float leaf = step(length(lq), lsz) * step(lh, amount);
          float nearL = 1. - smoothstep(18., 45., bfDistance);
          float ch = hw21(lc + 17.);
          vec3 leafCol = ch < .3 ? vec3(.55, .22, .04) : ch < .6 ? vec3(.62, .38, .06) : ch < .85 ? vec3(.42, .2, .06) : vec3(.5, .42, .1);
          vec3 meanCol = vec3(.52, .3, .07);
          diffuseColor.rgb = mix(diffuseColor.rgb, mix(meanCol, leafCol, nearL), mix(amount * .55, leaf, nearL));
        }` : ''}
        // [fidelity2] the surface itself near the camera (within ~70 m): the PBR turf on the gentle ground and the rock set
        // on the steep, as a ratio to each set's mean so the map's own colours stay; their relief and roughness in the light
        {
          float bfPk = 1. - smoothstep(55., 90., bfDistance);
          if (bfPk > 0.) {
            float bfRockW = smoothstep(.25, .5, bfSl2) * uRPOn, bfTurfW = (1. - bfRockW) * uGPOn * (1. - bfSnow);
            if (bfTurfW > .01) {
              PbrSample t = pbrSurface(uGPA, uGPN, bp.xz / 2.5);
              vec3 m = max(uGPMean.x >= 0. ? uGPMean : vec3(.25), vec3(.01));
${palette.turfNeutral ? `              vec3 tr = t.albedo / m; tr = mix(tr, vec3(dot(tr, vec3(.33, .52, .15)) * .86), max(${Number(palette.turfNeutral).toFixed(2)}, bfStraw));   // ([italy] palette.turfNeutral: the turf's light and shade without its green)\n` : ''}              diffuseColor.rgb *= mix(vec3(1.), clamp(${palette.turfNeutral ? 'tr' : 't.albedo / m'}, .4, 2.), bfTurfW * bfPk * .95) * mix(1., t.ao, bfTurfW * bfPk * .9);
              bfPn = t.normal; bfPr = t.roughness; bfPw = bfTurfW * bfPk * .8;
            }
            if (bfRockW > .01) {
              PbrSample r = pbrSurface(uRPA, uRPN, bfFd / 3.2);
              vec3 m = max(uRPMean.x >= 0. ? uRPMean : vec3(.3), vec3(.01));
              diffuseColor.rgb *= mix(vec3(1.), clamp(r.albedo / m, .4, 2.), bfRockW * bfPk * .8) * mix(1., r.ao, bfRockW * bfPk * .8);
              bfPn = normalize(mix(bfPn, r.normal, bfRockW)); bfPr = mix(bfPr, r.roughness, bfRockW); bfPw = max(bfPw, bfRockW * bfPk * .9);
            }
          }
        }
        // weather: cloud shadows drifting over the hills, and damp ground in the rain
        float bfShadowC = 0.;
        if (bfCloud.y > .001) bfShadowC = smoothstep(.66 - bfCloud.x * .42, .74 - bfCloud.x * .42, bfFbm((bp.xz - bfCloud.zw * uTime * 9.) * .0011)) * bfCloud.y;   // ([perf] only with cloud shadows on)
        diffuseColor.rgb *= 1. - bfShadowC * .45;
        diffuseColor.rgb *= 1. - bfWet * .2;
      `);
    shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <normal_fragment_maps>'), `#include <normal_fragment_maps>
      ${vk ? vk.normal : ''}
      ${opts.rocks ? ROCK_GROUND_NORMAL : ''}
      {
        // [hh rock] the face relief tilts the normal: a bump from its screen-space derivatives (Mikkelsen's surface
        // gradient), one relief sample a pixel instead of three a projection
        vec3 bfPx = dFdx(vBfGround), bfPy = dFdy(vBfGround);
        float bfHx = dFdx(bfRh * bfRk), bfHy = dFdy(bfRh * bfRk);
        vec3 bfR1 = cross(bfPy, bfN), bfR2 = cross(bfN, bfPx);
        float bfDet = dot(bfPx, bfR1);
        vec3 bfGradW = sign(bfDet) * (bfHx * bfR1 + bfHy * bfR2);
        vec3 bfNw = normalize(abs(bfDet) * bfN - bfGradW * 2.2);
        vec3 bfNv = normalize((viewMatrix * vec4(bfNw, 0.)).xyz) * (gl_FrontFacing ? 1. : -1.);
        normal = normalize(normal + (bfNv - normalize((viewMatrix * vec4(bfN, 0.)).xyz) * (gl_FrontFacing ? 1. : -1.)) * step(.01, bfRk));
      }
      if (bfPw > 0.) {   // [fidelity2] the PBR sets' relief, in a frame laid on the surface
        vec3 nw = normalize(bfN), tw = normalize(abs(nw.y) > .7 ? vec3(1., 0., 0.) - nw * nw.x : vec3(0., 1., 0.) - nw * nw.y), bw = cross(nw, tw);
        vec3 pw = normalize(tw * bfPn.x + bw * bfPn.y + nw * bfPn.z);
        normal = normalize(mix(normal, normalize((viewMatrix * vec4(pw, 0.)).xyz) * (gl_FrontFacing ? 1. : -1.), bfPw));
      }`);
    shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <roughnessmap_fragment>'), '#include <roughnessmap_fragment>\n      roughnessFactor = mix(roughnessFactor, bfPr, bfPw);');
    if (vk) {
      // vista kit: object shadows fade on steep faces (vkShadowK, set with the colour)
      const line = 'directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;';
      // [review 27 Nov] patchShader: an exact line of three's lights_fragment_begin (was skipped silently if three reworded it)
      const chunk = patchShader(THREE.ShaderChunk.lights_fragment_begin, line, line.replace('? getShadow(', '? mix( 1.0, getShadow(').replace(') : 1.0;', '), vkShadowK ) : 1.0;'), 'replace');
      shader.fragmentShader = patchShader(shader.fragmentShader, '#include <lights_fragment_begin>', chunk, 'replace');
    }
  };
  return material;
}

/**
 * The authored shoreline as a lookup texture: x of the coast at each z (the polyline with clamped ends),
 * sampled finely, so the water shader reads two texels instead of looping over every coast point.
 */
const COAST_SAMPLES = 2048;
function makeCoastTexture(points) {
  const z0 = points[0].z, z1 = points.at(-1).z, data = new Float32Array(COAST_SAMPLES);
  for (let k = 0, i = 0; k < COAST_SAMPLES; k++) {
    const z = z0 + (z1 - z0) * k / (COAST_SAMPLES - 1);
    while (i < points.length - 2 && points[i + 1].z <= z) i++;
    const a = points[i], b = points[i + 1] || a, f = b.z > a.z ? Math.min(1, Math.max(0, (z - a.z) / (b.z - a.z))) : 0;
    data[k] = a.x + (b.x - a.x) * f;
  }
  const texture = new THREE.DataTexture(data, COAST_SAMPLES, 1, THREE.RedFormat, THREE.FloatType);
  texture.minFilter = texture.magFilter = THREE.NearestFilter; texture.needsUpdate = true;
  return { texture, range: new THREE.Vector2(z0, Math.max(z1, z0 + 1)) };
}

export function makeSeaMaterial(landscape, uniforms, waterColor, shallowColor, shore = null) {
  const points = landscape.coast;
  const lakes = landscape.lakes || [], islands = landscape.waterIslands || [];
  const coast = makeCoastTexture(points);
  const material = new THREE.ShaderMaterial({
    uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), ...uniforms, bfCoastTex: { value: coast.texture }, bfCoastRange: { value: coast.range },
      bfWater: { value: new THREE.Color(waterColor) }, bfShallow: { value: new THREE.Color(shallowColor || '#79beb1') },
      bfLakes: { value: lakes.length ? lakes.map((l) => new THREE.Vector4(l.x, l.z, l.rx, l.rz)) : [new THREE.Vector4()] },
      bfIslands: { value: islands.length ? islands.map((l) => new THREE.Vector4(l.x, l.z, l.rx, l.rz)) : [new THREE.Vector4()] },
      bfShore: { value: shore?.texture || null }, bfShoreBox: { value: shore?.box || new THREE.Vector4(0, 0, 1, 1) },
      bfRough: uniforms.bfRough || { value: 0 } },
    vertexShader: /* glsl */`
      #include <common>
      #include <logdepthbuf_pars_vertex>
      #include <fog_pars_vertex>
      varying vec3 vBfSea;
      void main() {
        vBfSea = (modelMatrix * vec4(position, 1.)).xyz;
        vec4 mvPosition = modelViewMatrix * vec4(position, 1.);
        gl_Position = projectionMatrix * mvPosition;
        #include <logdepthbuf_vertex>
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      #include <common>
      #include <logdepthbuf_pars_fragment>
      #include <fog_pars_fragment>
      varying vec3 vBfSea;
      uniform float uTime; uniform vec3 uSunDir; uniform vec3 uSkyTop; uniform vec3 uSkyHorizon;
      uniform vec3 bfWater; uniform vec3 bfShallow;
      uniform sampler2D bfCoastTex; uniform vec2 bfCoastRange;
      uniform vec4 bfLakes[${Math.max(1, lakes.length)}];
      uniform vec4 bfIslands[${Math.max(1, islands.length)}];
      uniform sampler2D bfShore; uniform vec4 bfShoreBox; uniform float bfRough;
      ${noise}
      float shoreline(float z) {
        float u = clamp((z - bfCoastRange.x) / (bfCoastRange.y - bfCoastRange.x), 0., 1.) * ${(COAST_SAMPLES - 1).toFixed(1)};
        float i0 = min(floor(u), ${(COAST_SAMPLES - 2).toFixed(1)});
        float a = texture2D(bfCoastTex, vec2((i0 + .5) / ${COAST_SAMPLES.toFixed(1)}, .5)).r;
        float b = texture2D(bfCoastTex, vec2((i0 + 1.5) / ${COAST_SAMPLES.toFixed(1)}, .5)).r;
        return mix(a, b, u - i0) + sin(z / 290.) * 17. + sin(z / 83.) * 4.;
      }
      void main() {
        #include <logdepthbuf_fragment>
        vec2 p = vBfSea.xz;
${shore ? `
        // real coast: distance to the shoreline (R) and the sea floor (G) from the baked terrain
        vec2 bfUv = (p - bfShoreBox.xy) / bfShoreBox.zw;
        vec2 bfSh = (bfUv.x > 0. && bfUv.y > 0. && bfUv.x < 1. && bfUv.y < 1.) ? texture2D(bfShore, bfUv).rg : vec2(-3000., -45.);
        float offshore = max(0., -bfSh.r);
        float depth = max(0., -bfSh.g);
        float waveDetail = 1. - smoothstep(500., 4500., length(cameraPosition - vBfSea));
        float t = uTime;
        float swell = sin(p.x * .043 + p.y * .027 + t * .78);
        float crossWave = sin(p.y * .071 - p.x * .013 - t * .53);
        float chop = (vn2(p * .09 + t * .35) - .5) * bfRough;
        vec3 N = normalize(vec3((swell * .03 + crossWave * .014 + chop * .08) * waveDetail, 1., (cos(p.x * .029 - p.y * .047 + t * .61) * .03 + chop * .06) * waveDetail));
        vec3 V = normalize(cameraPosition - vBfSea);
        vec3 R = reflect(-V, N);
        float fresnel = .03 + .45 * pow(1. - max(dot(N, V), 0.), 4.);
        vec3 sky = mix(uSkyHorizon, uSkyTop, sqrt(max(R.y, 0.)));
        float waterNoise = bfFbm(p * .006 + t * .01);
        // kelp-dark patches offshore, turquoise over the sand and rock shelf
        vec3 deep = bfWater * (.74 + waterNoise * .32);
        deep = mix(deep, deep * vec3(.62, .72, .6), smoothstep(.62, .78, bfFbm(p * .012)) * smoothstep(40., 140., offshore) * (1. - smoothstep(260., 520., offshore)) * .7);
        vec3 color = mix(bfShallow * (1.05 + waterNoise * .1), deep, smoothstep(1., 16., depth));
        // the water's own colour follows the light (dark blue at night, not glowing turquoise)
        float bfLight = clamp(dot(uSkyHorizon, vec3(.3, .59, .11)) * 1.35, .1, 1.);
        color *= bfLight;
        color *= .96 + (.02 * swell + .014 * crossWave) * waveDetail;
        color = mix(color, sky, fresnel);
        float sun = pow(max(dot(reflect(-normalize(uSunDir), N), V), 0.), 160.);
        float sparkle = smoothstep(.55, .95, vn2(p * .7 + t * .1));
        color += vec3(1., .92, .72) * sun * (.35 + sparkle * waveDetail * .7);
        // breakers: lines of white water rolling in to the shore, broken up along their length
        float along = vn2(p * .021 + vec2(0., t * .05)) * 5.;
        float phase = offshore * .075 + t * (.85 + bfRough * .3) + along;
        float crest = smoothstep(.86, .985, sin(phase)) * (1. - smoothstep(15., 60. + bfRough * 40., offshore)) * smoothstep(3., 10., offshore);
        float trail = smoothstep(.2, .95, sin(phase - .55)) * (1. - smoothstep(10., 70., offshore)) * .55;
        float lace = smoothstep(.45, .8, bfFbm(p * .16 + vec2(t * .07, -t * .05)));
        float swash = 1. - smoothstep(1.5, 9. + 4. * sin(t * .7 + along), offshore);
        float broken = smoothstep(.3, .7, bfFbm(p * .045 + vec2(t * .03, 0.)));
        float foam = max(crest * broken * broken * 1.3, trail * lace * broken) + swash * (.55 + lace * .45);
        foam *= waveDetail * .6 + .4;
        color = mix(color, vec3(.9, .95, .93) * (.25 + .75 * bfLight), clamp(foam, 0., .92));
        // a soft wet band of spray-darkened water against the cliffs
        color *= 1. - (1. - smoothstep(0., 30., offshore)) * .08;
` : `
        float offshore = ${landscape.hasOcean === false ? '-100000.' : '(shoreline(p.y) - p.x) * ' + (landscape.coastSide || 1).toFixed(1)};
        ${islands.length ? `offshore = 100000.;
        for (int i = 0; i < ${islands.length}; i++) {
          vec4 l = bfIslands[i];
          offshore = min(offshore, (length((p - l.xy) / l.zw) - 1.) * min(l.z, l.w));
        }` : ''}
        for (int i = 0; i < ${lakes.length}; i++) {
          vec4 l = bfLakes[i];
          offshore = max(offshore, (1. - length((p - l.xy) / l.zw)) * min(l.z, l.w));
        }
        offshore = max(0., offshore);
        float waveDetail = 1. - smoothstep(500., 4500., length(cameraPosition - vBfSea));
        float swell = sin(p.x * .043 + p.y * .027 + uTime * .78);
        float crossWave = sin(p.y * .071 - p.x * .013 - uTime * .53);
        vec3 N = normalize(vec3((swell * .025 + crossWave * .012) * waveDetail, 1., cos(p.x * .029 - p.y * .047 + uTime * .61) * .028 * waveDetail));
        vec3 V = normalize(cameraPosition - vBfSea);
        vec3 R = reflect(-V, N);
        float fresnel = .035 + .42 * pow(1. - max(dot(N, V), 0.), 4.);
        vec3 sky = mix(uSkyHorizon, uSkyTop, sqrt(max(R.y, 0.)));
        float waterNoise = bfFbm(p * .008);
        vec3 color = mix(bfShallow, bfWater * (.78 + waterNoise * .3), smoothstep(5., 240., offshore));
        color *= .97 + (.018 * swell + .012 * crossWave) * waveDetail;
        color = mix(color, sky, fresnel);
        float sun = pow(max(dot(reflect(-normalize(uSunDir), N), V), 0.), 150.);
        float sparkle = smoothstep(.55, .95, vn2(p * .7 + uTime * .1));
        color += vec3(1., .91, .69) * sun * (.3 + sparkle * waveDetail * .55);
        float breaker = .5 + .5 * sin(offshore * .35 - uTime * 1.3 + vn2(p * .027) * 4.);
        float foam = smoothstep(.74, .96, breaker) * (1. - smoothstep(3., 48., offshore));
        foam += (1. - smoothstep(1., 6., offshore)) * .5;
        color = mix(color, vec3(.83, .9, .83), clamp(foam * .76, 0., .9));`}
        gl_FragColor = vec4(color, 1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
    fog: true,
  });
  const dispose = material.dispose.bind(material);
  material.dispose = () => { coast.texture.dispose(); dispose(); };
  return material;
}

export function decorateSceneryMaterial(material, category, uniforms) {
  material.onBeforeCompile = (shader) => {
    if (category === 'groundcover') {
      shader.uniforms.uTime = uniforms.uTime; shader.uniforms.bfWind = uniforms.bfWind || { value: .3 };
      shader.vertexShader = shader.vertexShader.replace(anchor('#include <common>'), '#include <common>\nuniform float uTime; uniform float bfWind;')
        .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
          float bfPhase = 0.;
          #ifdef USE_INSTANCING
            bfPhase = instanceMatrix[3].x * .13 + instanceMatrix[3].z * .09;
          #endif
          float bfW = .5 + bfWind * 2.;
          transformed.x += sin(uTime * (1.1 + bfWind) + bfPhase) * min(position.y, 1.2) * .075 * bfW;
          transformed.z += cos(uTime * .8 + bfPhase) * min(position.y, 1.2) * .035 * bfW;
        `);
    } else if (category === 'foliage') {
      // trees and shrubs lean and sway with the wind (more at the top)
      shader.uniforms.uTime = uniforms.uTime; shader.uniforms.bfWind = uniforms.bfWind || { value: .3 };
      shader.vertexShader = shader.vertexShader.replace(anchor('#include <common>'), '#include <common>\nuniform float uTime; uniform float bfWind;')
        .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
          float bfPhase = 0.;
          #ifdef USE_INSTANCING
            bfPhase = instanceMatrix[3].x * .07 + instanceMatrix[3].z * .05;
          #endif
          float bfTop = max(position.y, 0.) * .12;
          float bfGust = .55 + .45 * sin(uTime * .37 + bfPhase * .3);
          transformed.x += (sin(uTime * 1.25 + bfPhase) * .5 + .7) * bfTop * bfTop * bfWind * bfGust * .22;
          transformed.z += cos(uTime * .9 + bfPhase) * bfTop * bfTop * bfWind * bfGust * .08;
        `);
    } else if (category === 'concrete') {
      shader.vertexShader = shader.vertexShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec3 vBfConcrete;')
        .replace(anchor('#include <worldpos_vertex>'), '#include <worldpos_vertex>\nvBfConcrete = (modelMatrix * vec4(transformed, 1.)).xyz;');
      shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying vec3 vBfConcrete;\n${noise}`)
        .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
          float bfStreaks = vn2(vec2((vBfConcrete.x + vBfConcrete.z) * .65, vBfConcrete.y * .025));
          float bfGrain = vn2(vBfConcrete.xz * 2. + vBfConcrete.y);
          diffuseColor.rgb *= .88 + bfStreaks * .16 + bfGrain * .07;
        `);
    }
  };
  material.customProgramCacheKey = () => `coastal-${category}-2`;
  return material;
}

/** Sheltered lake water: tea-dark depths, soft shallows by the shore (aShore = metres to shore,
 * negative on the water), wind ripples, sky and a dark treeline in the reflection. No surf. */
export function makeLakeWaterMaterial(uniforms, waterColor, shallowColor, treeColor) {
  // [hh water] (user, 30 Nov: "There do not appear to be reflections on the water — the waves / effect on it currently is
  // jarring"): the ripples were two layers of value noise sliding at a third of a metre a second — a shimmer over the
  // whole lake, and the only reflection a painted band of trees. Now a sheltered reservoir: a few long, slow wave trains,
  // their slopes faint and fading with distance, broken into glassy and ruffled patches by cat's-paws; the banks, cliffs
  // and trees mirrored from last frame's picture (screen-space, post.js bfSSR), the sky and the painted far treeline
  // where the march finds nothing.
  return new THREE.ShaderMaterial({
    uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), ...uniforms, ...PREV,
      bfWater: { value: new THREE.Color(waterColor || '#2f4a4a') }, bfShallow: { value: new THREE.Color(shallowColor || '#6b6a45') },
      bfTrees: { value: new THREE.Color(treeColor || '#1f3326') }, bfMirror: { value: 1 } },
    vertexShader: /* glsl */`
      #include <common>
      #include <logdepthbuf_pars_vertex>
      #include <fog_pars_vertex>
      attribute float aShore;
      varying vec3 vBfLake; varying float vBfShore;
      void main() {
        vBfLake = (modelMatrix * vec4(position, 1.)).xyz; vBfShore = aShore;
        vec4 mvPosition = modelViewMatrix * vec4(position, 1.);
        gl_Position = projectionMatrix * mvPosition;
        #include <logdepthbuf_vertex>
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      #include <common>
      #include <logdepthbuf_pars_fragment>
      #include <fog_pars_fragment>
      varying vec3 vBfLake; varying float vBfShore;
      uniform float uTime; uniform vec3 uSunDir; uniform vec3 uSkyTop; uniform vec3 uSkyHorizon;
      uniform vec3 bfWater; uniform vec3 bfShallow; uniform vec3 bfTrees; uniform float bfMirror;
      ${noise}
      ${SSR_GLSL}
      // a wave train's slope: amplitude a (m), wave number k (rad/m), along d, at speed c (m/s)
      vec2 bfWave(vec2 p, vec2 d, float k, float a, float c) { return d * (a * k * cos(dot(p, d) * k - uTime * c * k)); }
      void main() {
        #include <logdepthbuf_fragment>
        vec2 p = vBfLake.xz;
        vec3 V = cameraPosition - vBfLake; float dist = length(V); V /= dist;
        // cat's-paws: slow patches of ruffled water between glassy ones (most of a sheltered reservoir is glassy)
        float gust = smoothstep(.45, .8, bfFbm(p * .0035 + vec2(uTime * .004, uTime * .0015)));
        // the trains: long and slow, their slopes faint, the short ones fading first with distance (no shimmer far off)
        float near = 1. / (1. + dist / 160.), fine = 1. / (1. + dist / 45.);
        vec2 g = bfWave(p, vec2(.81, .59), .21, .03, 1.4) * near
               + bfWave(p, vec2(.28, .96), .52, .014, 1.) * near
               + bfWave(p, vec2(-.56, .83), 1.2, .006, .7) * fine * (.4 + gust)
               + bfWave(p, vec2(.7, -.71), 2.1, .003, .5) * fine * (.3 + gust);
        vec3 N = normalize(vec3(-g.x, 1., -g.y));
        vec3 R = reflect(-V, N);
        float fresnel = .04 + .66 * pow(1. - max(dot(N, V), 0.), 5.);
        // what it mirrors: the scene from last frame (banks, cliffs, trees), else the sky and the far shore's treeline
        vec3 sky = mix(uSkyHorizon, uSkyTop, sqrt(max(R.y, 0.)));
        float band = 1. - smoothstep(.02, .085 + vn2(vec2(atan(R.z, R.x) * 30., 0.)) * .05, R.y);
        vec3 refl = mix(sky, bfTrees * (.8 + vn2(p * .02) * .3), band * .92);
        vec4 ssr = bfSSRFar(vBfLake + vec3(0., .05, 0.), normalize(vec3(R.x, max(R.y, .015), R.z)));
        refl = mix(refl, ssr.rgb, ssr.a);
        // a mirror where the scene is found (calm water reflects strongly), the Fresnel's share of the sky elsewhere
        float k = mix(fresnel, mix(.55, .85, 1. - max(dot(N, V), 0.)), ssr.a) * bfMirror;   // [central park] (under a pale low-sun sky a full mirror was all cream: "water": { "mirror": 0–1 })
        float depth = smoothstep(0., 28., -vBfShore);
        vec3 body = mix(bfShallow, bfWater * (.85 + bfFbm(p * .01) * .25), depth);
        vec3 color = mix(body, refl, k);
        // the sun's glitter: soft, only where the wind has ruffled the water
        float sun = pow(max(dot(reflect(-normalize(uSunDir), N), V), 0.), 300.);
        color += vec3(1., .93, .78) * sun * (.15 + gust * .45);
        // a thin, soft wet edge rather than surf
        color = mix(color, bfShallow * 1.15, (1. - smoothstep(0., 2.5, -vBfShore)) * .35);
        gl_FragColor = vec4(color, 1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
    fog: true,
  });
}

/** Low mist lying on the water (morning and golden hour). */
export function makeLakeMistMaterial(uniforms, opacity) {
  return new THREE.ShaderMaterial({
    uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uTime: uniforms.uTime, uSkyHorizon: uniforms.uSkyHorizon, bfMist: opacity },
    transparent: true, depthWrite: false,
    vertexShader: /* glsl */`
      #include <common>
      #include <logdepthbuf_pars_vertex>
      #include <fog_pars_vertex>
      attribute float aShore; varying vec3 vBfMist; varying float vBfShore;
      void main() {
        vBfMist = (modelMatrix * vec4(position, 1.)).xyz; vBfShore = aShore;
        vec4 mvPosition = modelViewMatrix * vec4(position, 1.);
        gl_Position = projectionMatrix * mvPosition;
        #include <logdepthbuf_vertex>
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      #include <common>
      #include <logdepthbuf_pars_fragment>
      #include <fog_pars_fragment>
      varying vec3 vBfMist; varying float vBfShore;
      uniform float uTime; uniform vec3 uSkyHorizon; uniform float bfMist;
      ${noise}
      void main() {
        #include <logdepthbuf_fragment>
        float wisps = bfFbm(vBfMist.xz * .012 + vec2(uTime * .01, uTime * .004));
        float a = bfMist * smoothstep(.3, .8, wisps) * smoothstep(0., 30., -vBfShore + 12.);
        a *= smoothstep(25., 120., length(cameraPosition - vBfMist));
        if (a < .01) discard;
        gl_FragColor = vec4(mix(uSkyHorizon, vec3(1.), .45), a);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
    fog: true,
  });
}

/**
 * 7.3b: the ground's hand-off to the real far terrain blends (the near ground fades out across the band over the
 * far terrain, drawn before it) only while the far terrain is on; otherwise it stays a plain opaque draw.
 * Alpha keeps at least the destination's (the frame's alpha reaches the canvas).
 */
export function setGroundHandoff(material, on) {
  const blending = on ? THREE.CustomBlending : THREE.NormalBlending;
  if (material.blending === blending) return;
  Object.assign(material, { blending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor });
  material.needsUpdate = true;
}
