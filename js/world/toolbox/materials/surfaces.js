// World-space surfaces keep the style-C palette while adding detail at both
// riding and scenic camera distances. Everything is procedural and offline.
import * as THREE from '../../../../vendor/three.js';
import { patchShader, anchor } from '../core/shader-patch.js';   // [review 27 Nov]
import { vistaGroundGLSL, vistaCanopyGLSL } from '../atmosphere/vista.js';
import { SURFACE, SURFACE_SUN, SURFACE_GLSL } from './surface-detail.js';   // [suite]
import { HASH_GLSL, TEX_NOISE_GLSL, NOISE_TEX, FBM_TEX_GLSL, fbmTexture } from './glsl-noise.js';
import { PREV, SSR_GLSL } from '../atmosphere/post.js';   // [hh water] the lakes mirror last frame's picture (no second render)   // [review 27 Nov] the shared sin-free hash and value noise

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

// [route-perf C] opts.bake: the ground-map bake's variant (js/world/toolbox/landscape/ground-bake.js) — draws the ground's
// colour only, unlit, as seen from bfBakeDist metres (no canopy shell, far hand-off, clouds or rain), for the map the
// ground then reads past the near band. opts.cheap: the ground drawn from those maps (uniforms.bfGB0, bfGB1, bfGBW0,
// bfGBW1) — a small shader that leaves out (discards) the near band, the steep ground and what isn't painted yet; the
// full ground (this material without opts) is drawn after it and its depth test passes only where the cheap one left
// out (depthFunc Less on the same surface), so the full shader runs on those pixels only. (A branch round the full
// colour in one shader saved nothing on an M4: the GPU pays for the whole program either way.)
export function makeGroundMaterial(palette, config = {}, farUniform = null, canopyUniform = null, uniforms = {}, vista = null, vkAttr = false, opts = {}) {
  const bake = !!opts.bake, baked = !bake && !!opts.cheap;
  const material = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .98, side: THREE.DoubleSide });
  if (bake) { material.depthTest = false; material.depthWrite = false; }   // (top-down, a height field: no overlaps — the skirts are edge-on)
  const canopy = !!canopyUniform;
  // vista kit (js/world/toolbox/atmosphere/vista.js): mountain faces, snow, meadows and canopy that hold up at a distance
  const vk = vistaGroundGLSL(vista, palette, vkAttr), vkCanopy = canopy ? vistaCanopyGLSL(vista, vkAttr) : null;
  // [suite] the common scenery suite's ground: the shared surface detail (turf on the grass, stone dust on the rock)
  const sd = config.suite?.kit === 'common';
  material.customProgramCacheKey = () => `bf-ground-vista-${!!vk}-${!!vkCanopy}-${vkAttr}-${sd}-tn2-${bake ? 'bake' : baked ? 'gb' : 'live'}${opts.noCut ? '-nocut' : ''}`;
  // [subway] holes in the ground (a station's escalator shaft opening): up to 4 rectangles, each {a: (centre x, z,
  // along x, z), b: (half length, half width, on, 0)}, set by the kit that draws what is under them
  const holes = material.userData.holes = { a: { value: Array.from({ length: 4 }, () => new THREE.Vector4()) }, b: { value: Array.from({ length: 4 }, () => new THREE.Vector4()) } };
  material.onBeforeCompile = (shader) => {
    shader.uniforms.bfHoleA = holes.a; shader.uniforms.bfHoleB = holes.b; shader.uniforms.bfNoiseTex = { value: NOISE_TEX }; shader.uniforms.bfFbmTex = { value: fbmTexture() };
    if (bake) { shader.defines = { ...(shader.defines || {}), BF_BAKE: '' }; shader.uniforms.bfBakeDist = opts.bakeDist; }
    // ([route-perf C] opts.noCut: no holes and no far hand-off — a shader that can discard loses the GPU's early depth
    //  test, and the full ground relies on it to skip what the cheap ground drew)
    if (opts.noCut) shader.defines = { ...(shader.defines || {}), BF_NOCUT: '' };
    if (baked) { shader.defines = { ...(shader.defines || {}), BF_GBAKE: '', BF_CHEAP: '' }; for (const k of ['bfGB0', 'bfGB1', 'bfGBW0', 'bfGBW1']) shader.uniforms[k] = uniforms[k]; }
    if (vk) Object.assign(shader.uniforms, vk.uniforms);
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
          #ifdef BF_BAKE
          vBfCanopy = 0.;
          #else
          vBfCanopy = aCanopy * smoothstep(bfCanopy.x, bfCanopy.x + bfCanopy.y, length(position.xz - cameraPosition.xz));
          transformed.y += vBfCanopy * bfCanopy.z;
          #endif`);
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
    shader.uniforms.bfSoil = { value: new THREE.Color('#a59370') };
    shader.uniforms.bfGrassCol = { value: new THREE.Color(palette.grass || '#6f8a4c') };
    shader.uniforms.bfSnowLine = { value: config.snowLineM || 1000000 };
    // Glacier: the cliffs show the park's rock formations — red and green argillite, grey limestone above, the dark sill
    const formations = config.terrain === 'real-mountain' && palette.argillite;
    if (formations) {
      shader.defines = { ...(shader.defines || {}), BF_FORMATIONS: '' };
      shader.uniforms.bfArgRed = { value: new THREE.Color(palette.cliff) };
      shader.uniforms.bfArgGreen = { value: new THREE.Color(palette.argillite) };
      shader.uniforms.bfSnowColor = { value: new THREE.Color(palette.snow || '#eef2f3') };
    }
    shader.uniforms.uTime = uniforms.uTime || { value: 0 };
    shader.uniforms.bfCloud = uniforms.bfCloud || { value: new THREE.Vector4(0, 0, 0, 0) };
    shader.uniforms.bfWet = uniforms.bfWet || { value: 0 };
    if (sd) { shader.uniforms.uSurf = SURFACE; shader.uniforms.uSurfSun = SURFACE_SUN; shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), `#include <common>\n${SURFACE_GLSL}`); }
    shader.vertexShader = shader.vertexShader
      .replace(anchor('#include <common>'), '#include <common>\nvarying vec3 vBfGround; varying vec3 vBfGroundNormal;\nattribute float aRealH; uniform vec4 bfFar;')
      // Approaching the hand-off, the stylized ground eases onto the real terrain's height so the two meet without a step.
      .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
        #ifndef BF_BAKE
        if (bfFar.z > .5)
        #else
        if (false)
        #endif
        {
          float bfMorph = smoothstep(bfFar.x - 1000., bfFar.x - bfFar.y * .5, length(position.xz - cameraPosition.xz));
          transformed.y = mix(transformed.y, aRealH, bfMorph);
        }`)
      .replace(anchor('#include <worldpos_vertex>'), '#include <worldpos_vertex>\nvBfGround = (modelMatrix * vec4(transformed, 1.)).xyz; vBfGroundNormal = normalize(mat3(modelMatrix) * objectNormal);');
    shader.fragmentShader = shader.fragmentShader
      .replace(anchor('#include <common>'), `#include <common>
        varying vec3 vBfGround; varying vec3 vBfGroundNormal;
        uniform vec3 bfRock; uniform vec3 bfSoil; uniform vec3 bfGrassCol; uniform float bfSnowLine; uniform vec4 bfFar;
        uniform float uTime; uniform vec4 bfCloud; uniform float bfWet;
        uniform vec4 bfHoleA[4]; uniform vec4 bfHoleB[4];
        #ifdef BF_FORMATIONS
        uniform vec3 bfArgRed; uniform vec3 bfArgGreen; uniform vec3 bfSnowColor;
        #endif
        ${groundNoise}
        ${vk ? vk.pars : ''}
        #ifdef BF_BAKE
        uniform float bfBakeDist;
        #endif
        #ifdef BF_GBAKE
        uniform sampler2D bfGB0; uniform sampler2D bfGB1; uniform vec4 bfGBW0; uniform vec4 bfGBW1;
        #endif`)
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
        #if !defined(BF_BAKE) && !defined(BF_NOCUT)
        if (bfFar.z > .5)
        #else
        if (false)
        #endif
        {
          float bfFarT = smoothstep(bfFar.x - bfFar.y * .5, bfFar.x + bfFar.y * .5, length(vBfGround.xz - cameraPosition.xz));
          if (bfFarT > .996) discard;
          bfFarA = 1. - bfFarT;
        }`)
      .replace(anchor('#include <opaque_fragment>'), 'diffuseColor.a *= bfFarA;\n#include <opaque_fragment>')
      .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        vec3 bp = vBfGround;
        #ifdef BF_BAKE
        float bfDistance = bfBakeDist;   // ([route-perf C] the map is baked as seen from this far)
        #else
        float bfDistance = length(cameraPosition - bp);
        #endif
        float bfNear = 1. - smoothstep(180., 1200., bfDistance);
        float bfSlope = 1. - abs(normalize(vBfGroundNormal).y);
        float bfCliff = smoothstep(.12, .48, bfSlope);
        // [hh rock] on steep ground the plan-view (xz) noise smears into long vertical streaks: sample it in the
        // face's own plane there (across the face, and up), so cliffs get rock-sized detail, not stretched mush
        // (two fixed vertical projections, x–up and z–up, blended by which way the face looks: a coordinate turned
        //  with the normal would shear across the long, thin triangles of a steep face)
        vec3 bfN = normalize(vBfGroundNormal);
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
        // ([route-perf C] what the normal and the lights read, set by the live colour below)
        float bfRk = 0., bfRh = 0.;
        ${vk ? vk.decl : ''}
        // [route-perf C] past the near band, on ground that isn't steep, the colour comes from the baked ground map
        // (ground-bake.js: two levels round the rider, 1 m and 4 m texels); the cliffs and the near band stay live
        float bfGbW = 0.; vec3 bfGbC = vec3(0.);
        #ifdef BF_GBAKE
        {
          vec2 bfGx = dFdx(bp.xz), bfGy = dFdy(bp.xz);
          vec2 r0 = bp.xz - bfGBW0.xy, r1 = bp.xz - bfGBW1.xy;
          float in0 = bfGBW0.w * step(8., min(r0.x, r0.y)) * step(8., min(bfGBW0.z - r0.x, bfGBW0.z - r0.y));
          float in1 = bfGBW1.w * step(32., min(r1.x, r1.y)) * step(32., min(bfGBW1.z - r1.x, bfGBW1.z - r1.y));
          vec4 t0 = textureGrad(bfGB0, bp.xz / bfGBW0.z, bfGx / bfGBW0.z, bfGy / bfGBW0.z);
          vec4 t1 = textureGrad(bfGB1, bp.xz / bfGBW1.z, bfGx / bfGBW1.z, bfGy / bfGBW1.z);
          float a0 = in0 * step(.99, t0.a) * (1. - smoothstep(360., 450., bfDistance)), a1 = in1 * step(.99, t1.a);
          float k1 = a1 * (1. - a0);
          bfGbW = a0 + k1;
          bfGbC = (t0.rgb * t0.rgb * a0 + t1.rgb * t1.rgb * k1) * 1.25 / max(bfGbW, 1e-4);   // (stored as √(c ÷ 1.25))
          bfGbW *= smoothstep(150., 190., bfDistance) * (1. - bfSteep);
        }
        #endif
        #ifndef BF_CHEAP
        if (bfGbW < .999) {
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
        ${sd ? `if (bfDistance < 140.) diffuseColor.rgb *= mix(surfaceDetail(bfSteep > .5 ? bfFd : bp.xz, 2, 2.6, bfDistance, 1.), (bfCliff > .001 ? surfaceDetail(bfFd, 1, 3.4, bfDistance, .8) : 1.), bfCliff);   // ([perf] one sample each: the face's or the plan's; none past 140 m, where it has faded out)` : ''}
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
        ${vk ? vk.color : ''}
        // [hh rock] near cliffs (within ~300 m): the rock's own structure on the face — slabs, joints, sheet
        // edges and water stains — in colour here and in the light below, so a steep face built from a few long
        // triangles reads as rock, not as a smooth smeared wall
        bfRk = bfCliff * (1. - smoothstep(160., 320., bfDistance));
        bfRh = 0.;   // the relief's height (m-ish); its slope comes from the screen-space derivatives below
        if (bfRk > .01) {
          #define BF_RELIEF(q) bfFaceRelief(q)
          bfRh = BF_FACE(BF_RELIEF);
          #define BF_STAINR(q) (smoothstep(.55, .85, vn2(vec2((q).x * .25, (q).y * .008) + 21.)) * (.5 + .5 * vn2((q) * .08)))
          #define BF_GRAIN(q) bfFbm((q) * .3)
          diffuseColor.rgb *= 1. + (bfRh * .38 - BF_FACE(BF_STAINR) * .25 + (BF_FACE(BF_GRAIN) - .5) * .12) * bfRk;
        }
        }   // (the live colour)
        diffuseColor.rgb = mix(diffuseColor.rgb, bfGbC, bfGbW);
        #else
        if (bfGbW < .5) discard;   // (the full ground draws it)
        diffuseColor.rgb = bfGbC;
        #endif
        #ifdef BF_BAKE
        gl_FragColor = vec4(sqrt(clamp(diffuseColor.rgb * .8, 0., 1.)), 1.);   // ([route-perf C] the ground map: √ for 8-bit precision in the darks)
        return;
        #endif
        // weather: cloud shadows drifting over the hills, and damp ground in the rain
        float bfShadowC = 0.;
        if (bfCloud.y > .001) bfShadowC = smoothstep(.66 - bfCloud.x * .42, .74 - bfCloud.x * .42, bfFbm((bp.xz - bfCloud.zw * uTime * 9.) * .0011)) * bfCloud.y;   // ([perf] only with cloud shadows on)
        diffuseColor.rgb *= 1. - bfShadowC * .45;
        diffuseColor.rgb *= 1. - bfWet * .2;
      `);
    shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <normal_fragment_maps>'), `#include <normal_fragment_maps>
      ${vk ? vk.normal : ''}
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
      }`);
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
      bfTrees: { value: new THREE.Color(treeColor || '#1f3326') } },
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
      uniform vec3 bfWater; uniform vec3 bfShallow; uniform vec3 bfTrees;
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
        float k = mix(fresnel, mix(.55, .85, 1. - max(dot(N, V), 0.)), ssr.a);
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
