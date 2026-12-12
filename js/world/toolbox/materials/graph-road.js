// The graph maps' road surfaces (js/world/graph-world.js; the endless map's roads too): the ribbons' and junctions'
// surface shader (aRd: surface code, metres across, metres along, half width — asphalt, brick, setts, slabs, pavers,
// gravel, dirt, the spill), upstate New York's winter-worn asphalt, the rural maps' worn paint and the ways' sides.
// [review 27 Nov] W13: moved out of graph-world.js as pure factories, their cache keys and generated shaders unchanged
// byte for byte (test/world-materials.test.mjs against the snapshot of the old code); the patches go through
// patchShader (a missing anchor throws instead of being lost).
import * as THREE from '../../../../vendor/three.js';
import { patchShader } from '../core/shader-patch.js';
import { litMaterial } from './lit.js';
import { PBR_GLSL, ROAD_PBR, PBR_HEX } from './pbr-sets.js';
import { SURFACE, SURFACE_SUN, SURFACE_GLSL, withSurfaceDetail, SURFACE_A, SURFACE_A_ON } from './surface-detail.js';
import { ROAD_LOOK } from './road-look.js';

/** src with each [anchor, code] patched in after its anchor, in order (patchShader: throws on a missing anchor). */
export const patch = (src, ...pairs) => pairs.reduce((s, [a, c]) => patchShader(s, a, c), src);

/** The clouds' clock (their shadows drifting over the ground and the roads; puddles' glints): seconds. */
export const CLOUD_T = { value: 0 };
/** [9 Dec, Long Valley's north shore desert] the gravel and dirt ways inside this box (local x0, z0, x1, z1) are packed
 *  sand: golden, no grey gravel patches, no leaf litter, no puddles (graph-world.js sets it from profile.desertShore). */
export const ROAD_SAND = { on: { value: 0 }, box: { value: new THREE.Vector4() }, noLeaves: { value: 0 } };   // ([11 Dec] noLeaves: profile.roadSand — no leaf litter on the asphalt)

/** The graph shaders' own hash and value noise (gwH, gwN). [review 27 Nov] Kept, not swapped for glsl-noise.js
 *  HASH_GLSL: that hash is a different function (sin-free), so every grain, crack and patch of the graph maps' roads
 *  and ground would move — a look change, not a refactor (test/shader-noise.test.mjs lists this file as the exception). */
export const GW_NOISE_GLSL = /* glsl */`
  float gwH(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
  float gwN(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
    return mix(mix(gwH(i), gwH(i + vec2(1., 0.)), f.x), mix(gwH(i + vec2(0., 1.)), gwH(i + vec2(1., 1.)), f.x), f.y); }
`;

/**
 * Upstate New York asphalt after a lot of winters (user, 22 Nov: "Upstate NY roads wear a lot due to the winter"):
 * the base oxidised to a pale blue-grey, varying by place (by world position, so overlapping surfaces agree); narrow country roads
 * in chip seal (pale, speckled with aggregate, smoothed and darker in the wheel paths); tar-snake crack sealing — a
 * meandering seam down the centre joint and along the wheel paths, and transverse frost cracks across the lanes every
 * 8–20 m; alligator cracking in the wheel paths where it's worst; cut-in rectangular patches and round cold-patched
 * potholes; the edge breaking up into the shoulder; a dusting of winter sand and salt along the edges. q: metres
 * (across from the centre, along); hw: half width; det: 1 close, 0 where the detail would shimmer.
 */
const NY_ROAD_GLSL = /* glsl */`
  vec2 nyCell(vec2 p) {   // distance to the nearest edge of a jittered cell net (alligator cracking): x edge, y cell id
    vec2 i = floor(p), f = fract(p); float d1 = 9., d2 = 9.; float id = 0.;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
      vec2 g = vec2(float(x), float(y)), o = vec2(gwH(i + g), gwH(i + g + 31.)) * .8 + .1, r = g + o - f;
      float d = dot(r, r);
      if (d < d1) { d2 = d1; d1 = d; id = gwH(i + g + 7.); } else if (d < d2) d2 = d;
    }
    return vec2(sqrt(d2) - sqrt(d1), id);
  }
  vec3 nyWinterRoad(vec3 c, vec2 q, float hw, float det, float track, vec3 w) {
    // a junction's fan or disc has no running coordinates: its wear by world position, no edge, no wheel paths
    bool junc = hw < .5 || fwidth(q.x) + fwidth(q.y) < 1e-6;
    if (junc) { q = w.xz; hw = 60.; track = 0.; det = 1. - smoothstep(.015, .07, max(fwidth(w.x), fwidth(w.z))); }
    float along = q.y, ax = junc ? 0. : abs(q.x);
    // which kind of stretch: fresh blacktop (repaved) / old oxidised hot-mix / chip seal (narrow country roads)
    // (by world position only, so overlapping surfaces — a junction's fan over a ribbon's end — agree exactly)
    float stretch = fract(gwN(w.xz * .0011) * 1.7 + gwN(w.xz * .0037 + 5.) * .9);
    float chip = junc ? 0. : step(hw, 3.35);   // (the narrow country roads: chip seal end to end)
    float fresh = 0.;   // (a repaved stretch would need lane-aligned ends: left out)
    float age = (1. - fresh) * (.55 + .45 * gwN(w.xz * .006 + 1.7));
    vec3 lin = pow(c, vec3(1. / 2.2));                       // (work in the gamma colour, as the other surfaces do)
    vec3 oxid = lin * vec3(1.3, 1.33, 1.38), black = lin * .74;
    vec3 base = lin;                                            // (the road's own tone: everything is relative to it)
    lin = mix(black, oxid, age);
    if (chip > .5) {
      // chip seal: pale aggregate pressed into tar, the stones' speckle; the wheel paths ground smooth and darker
      float sp = gwH(floor(w.xz * 34.)), sp2 = gwH(floor(w.xz * 61.) + 5.);
      vec3 cs = base * vec3(1.5, 1.48, 1.44) * (.88 + .24 * gwN(w.xz * .8));
      cs *= mix(1., .82 + .36 * sp * .6 + .2 * sp2, det * det);
      lin = mix(cs, cs * .8, track * .8);
      lin = mix(lin, base * .8, smoothstep(.6, .9, gwN(w.xz * .03 + 4.)) * .35);   // bleeding tar in the hot spots
    }
    // a junction's fan (or a far, plain ribbon): no lane-aligned features, just the tone and the odd pothole
    if (junc) return pow(lin * (.96 + .08 * gwN(w.xz * .3)), vec3(2.2));
    float worn = smoothstep(.35, .8, gwN(w.xz * .012 + 9.)) * (1. - fresh);
    // tar snakes: the centre joint, and the wheel paths' edges, wandering
    // ([perf pass 2, 9 Dec] each of these shows only through det (and the cracking through the wheel paths' wear):
    //  where that is 0 it's skipped — the same picture; on the user's Mac the road's shading was 2.6 ms of 12.7)
    if (det > 0.) {
    float wob = (gwN(vec2(along * .12, 3.)) - .5) * .35 + (gwN(vec2(along * 1.3, 9.)) - .5) * .1;
    float tarW = .012 + .012 * gwN(vec2(along * .2, 1.));   // [surfaces] (was .022–.047: read as painted black lines)
    float snake = (1. - smoothstep(tarW * .6, tarW, abs(q.x - wob))) * step(.3, gwN(vec2(along * .025, 5.)));
    for (int s = 0; s < 2; s++) {
      float lane = (float(s) * 2. - 1.) * (hw * .5 + .55);
      float on = step(.62, gwN(vec2(along * .03, float(s) * 13. + 2.)));
      float wl = (gwN(vec2(along * .15, float(s) * 7. + 5.)) - .5) * .9 + (gwN(vec2(along * 1.7, float(s) * 3.)) - .5) * .12;
      snake = max(snake, on * (1. - smoothstep(tarW * .6, tarW, abs(q.x - lane - wl))));
    }
    // transverse frost cracks: every 8–20 m, across the whole width, kinked
    float seg = floor(along / 13.), sp = 13. * (.5 + .4 * (gwH(vec2(seg, 2.)) - .5));
    float tx = along - seg * 13. - sp - (gwN(vec2(q.x * .9, seg)) - .5) * .9 - q.x * (gwH(vec2(seg, 4.)) - .5) * .25;
    float trans = (1. - smoothstep(.014, .028, abs(tx))) * step(.25, gwH(vec2(seg, 6.))) * step(ax, hw - .15 * gwH(vec2(seg, 8.)) * hw);
    float sealed = step(.4, gwH(vec2(seg, 11.)));             // most are sealed (black tar), some are open hairlines
    snake = max(snake * step(.25, age + worn), trans * sealed);
    lin = mix(lin, base * .62, snake * .5 * det);   // (tar: dark, not black — close up they read as cracks, not lines)
    lin *= 1. - trans * (1. - sealed) * .45 * det;
    }
    // alligator cracking in the wheel paths, in the worst stretches (its 3×3 cell search only where both its terms can show)
    if (track * worn * det > 0.) {
    vec2 cell = nyCell(vec2(q.x, along) * 4.2);
    float gator = (1. - smoothstep(.012, .04, cell.x)) * track * smoothstep(.65, .95, worn) * (1. - chip);
    lin *= 1. - gator * .35 * det;
    lin *= 1. + (cell.y - .5) * .08 * track * worn * det;   // the broken pieces, each a shade apart
    }
    // patches: cut-in rectangles of newer, darker asphalt (a lane's width or less), and round cold-patched potholes
    float pb = floor(along / 23.), ph = gwH(vec2(pb, 21.));
    if (ph > .62 && uRoadPatch > .5) {   // ([cdb polish, 11 Dec] uRoadPatch 0: none)
      float p0 = pb * 23. + gwH(vec2(pb, 22.)) * 10., p1 = p0 + 2. + gwH(vec2(pb, 23.)) * 9.;
      float side = gwH(vec2(pb, 24.)) < .5 ? -1. : 1., wide = gwH(vec2(pb, 25.)) < .35 ? hw : hw * (.45 + .3 * gwH(vec2(pb, 26.)));
      float cx = side * (hw - wide * .5) * step(wide, hw - .01);
      float inP = step(p0, along) * step(along, p1) * step(abs(q.x - cx), wide * .5);
      vec3 pc = base * mix(.86, 1.04, gwH(vec2(pb, 27.)));   // (a shade off the road round it, not a dark slab: user, 24 Nov)
      float rim = 1. - smoothstep(0., .06, min(min(along - p0, p1 - along), wide * .5 - abs(q.x - cx)));
      lin = mix(lin, pc * (.92 + .12 * gwN(w.xz * 6.)), inP * (.3 + .45 * det) * (.55 + .45 * gwN(w.xz * .6 + pb)));   // (worn into the road: patchy)
      lin = mix(lin, base * .55, inP * rim * .45 * det);   // the sealed saw cut round it
    }
    vec2 hp = vec2(floor(along / 7.), floor((q.x + hw) / 1.6));
    if (gwH(hp + 40.) > .93 - worn * .06) {
      vec2 hc = vec2((hp.y + .5) * 1.6 - hw + (gwH(hp + 41.) - .5) * .8, (hp.x + .5) * 7. + (gwH(hp + 42.) - .5) * 4.);
      float r = .25 + gwH(hp + 43.) * .4, d = length((vec2(q.x, along) - hc) * vec2(1., .8)) + (gwN(vec2(q.x, along) * 4.) - .5) * .12;
      float pot = 1. - smoothstep(r - .1, r, d);
      // ([5 Dec, Long Valley] a cold patch is newer asphalt a shade off the road, not a black disc: at .6 of the road's tone they read as holes)
      lin = mix(lin, base * mix(.84, .96, gwH(hp + 44.)) * (.94 + .12 * gwN(w.xz * 9.)), pot * step(ax, hw - .2) * det * .8);
    }
    // the edge breaking up into the shoulder: ragged, crumbled, gravel showing through
    float rag = hw - ax - .35 * gwN(vec2(along * .8, 3.)) - .25 * gwN(vec2(along * 3.1, 7.)) * (1. - fresh);
    float crumble = 1. - smoothstep(0., .18, rag);
    lin = mix(lin, vec3(.47, .44, .39) * (.85 + .3 * gwH(floor(w.xz * 20.))), crumble * .85);
    lin = mix(lin, lin * .78, (1. - smoothstep(.15, .5, rag)) * (1. - crumble) * .6 * det);   // the broken lip
    // winter's sand and salt along the edges and in the crown between the wheel paths, washed out by fall
    float grit = (1. - smoothstep(.3, 1.4, hw - ax)) * .5 + (1. - smoothstep(.2, .9, ax)) * .18 * (1. - track);
    lin = mix(lin, base * 1.9, grit * .22 * (.6 + .4 * gwN(w.xz * .5)));
    // fall leaves blown to the edges (user, 23 Nov: cheap wins): drifts in the last half metre, a few strays on
    // the lane, more where the woods come down to the road (by stretch)
    float lcanW = 1.;
    #ifdef BF_CANOPY
    if (uRoadLeafCanopy > .5) lcanW = smoothstep(.08, .45, bfCanopy(w).y);   // ([cdb polish, 11 Dec] Côte des Brumes: the edge leaves only under the crowns)
    #endif
    if (det * (1. - uRoadNoLeaf) * lcanW > 0.) {   // ([11 Dec] not on a desert map: profile.roadSand)
    float drift = ((1. - smoothstep(.2, .75, hw - ax)) * smoothstep(.35, .75, gwN(w.xz * .05 + 13.)) + .06) * lcanW;
    vec2 lq = mat2(.8, -.6, .6, .8) * w.xz * 6.5, lf = floor(lq);
    float leaf = step(1. - drift * .35, gwH(lf + 91.)) * (1. - smoothstep(.22, .34, length(fract(lq) - .5)));
    lin = mix(lin, mix(vec3(.55, .27, .1), vec3(.7, .52, .18), gwH(lf + 92.)) * (.75 + .3 * gwH(lf + 93.)), leaf * det * .85);
    }
    return pow(lin, vec3(2.2));
  }
`;
/** Rural maps' road paint: worn by plows and salt — faded, scuffed through in the wheel paths, patchy by stretch. */
export function wornPaintMaterial() {
  const m = litMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }, 'paint');
  m.onBeforeCompile = (shader) => {
    shader.vertexShader = patch(shader.vertexShader, ['#include <common>', 'varying vec3 vPW;'],
      ['#include <begin_vertex>', 'vPW = (modelMatrix * vec4(transformed, 1.)).xyz;']);
    shader.fragmentShader = patch(shader.fragmentShader, ['#include <common>', 'varying vec3 vPW;\n' + GW_NOISE_GLSL],
      ['#include <color_fragment>', `        {
          float stretch = gwN(vPW.xz * .004 + 2.), fade = .25 + .55 * stretch;         // some stretches freshly painted
          float scuff = smoothstep(.45, .75, gwN(vPW.xz * 1.7)) * .7 + smoothstep(.6, .9, gwN(vPW.xz * 9.)) * .3;
          float gone = clamp(fade * .7 + scuff * fade, 0., .92);
          vec3 road = pow(vec3(.36, .37, .38), vec3(2.2));
          diffuseColor.rgb = mix(diffuseColor.rgb * (.82 + .1 * stretch), road, gone);
        }`]);
  };
  m.customProgramCacheKey = () => 'graph-paint-worn-1';
  return m;
}

/**
 * The roads' surface (aRd: surface code, metres across, metres along, half width): asphalt with grain, polished wheel
 * tracks, patches and sealed cracks that come and go by place (the Pittsburgh map's road-surface look); red paving
 * brick in running bond laid across the street; granite setts (Belgian block); concrete slabs with joints; pavers;
 * gravel and dirt. Patterns fade to their average when a brick is a few pixels, so nothing shimmers far off.
 */
// ([6 Dec] user: "the street texture LOD is way too close") a paving joint, filtered by the pixel's footprint: a joint
// w wide (in cells) at the cell's edges, u the coordinate across it, fw its footprint (fwidth of the unbroken
// coordinate). Narrower than a pixel, it widens to the pixel and its contrast thins in step — the joints average out
// with distance instead of shimmering, so the pattern needn't be cut off near the rider.
const JOINT_GLSL = `float bfJoint(float u, float w, float fw) { fw = max(fw, 1e-4); float d = min(fract(u), 1. - fract(u)), s = max(w, fw); return (1. - smoothstep(s * .5, s * 1.5, d)) * clamp(w / fw, 0., 1.); }
`;
/** low (Light, phones): the patterns only up close (brick, setts, slabs, pavers), plain asphalt with one noise. */
export function roadSurfaceMaterial(low = false, ny = false, spill = false, snow = null, edges = false) {
  const m = litMaterial({ vertexColors: true, side: THREE.DoubleSide, polygonOffset: spill, polygonOffsetFactor: spill ? -1 : 0, polygonOffsetUnits: spill ? -3 : 0 }, 'asphalt');
  m.defines = {};
  if (spill) m.defines.SPILL = '';
  if (low) m.defines.LOWQ = '';
  if (ny) m.defines.NYWEAR = '';
  // ([6 Dec, Long Valley's Pic des Brumes] profile.snow: no autumn leaves on the road where the snow lies — the program
  //  changes only when it's given)
  if (snow) m.defines.SNOW = '';
  m.onBeforeCompile = (shader) => {
    shader.uniforms.uCloudT = CLOUD_T; shader.uniforms.uSurf = SURFACE; shader.uniforms.uSurfA = SURFACE_A; shader.uniforms.uSurfAOn = SURFACE_A_ON; shader.uniforms.uSurfSun = SURFACE_SUN;
    shader.uniforms.uSandOn = ROAD_SAND.on; shader.uniforms.uSandBox = ROAD_SAND.box; shader.uniforms.uRoadNoLeaf = ROAD_SAND.noLeaves; shader.uniforms.uRoadTone = ROAD_LOOK.tone; shader.uniforms.uRoadLeaves = ROAD_LOOK.leaves; shader.uniforms.uRoadWorn = ROAD_LOOK.worn; shader.uniforms.uRoadSat = ROAD_LOOK.sat; shader.uniforms.uRoadLeafCanopy = ROAD_LOOK.leafCanopy; shader.uniforms.uRoadHex = ROAD_LOOK.hex; shader.uniforms.uRoadPatch = ROAD_LOOK.patches; shader.uniforms.uRoadSheen = ROAD_LOOK.sheen; shader.uniforms.uRoadPaved = ROAD_LOOK.paved;
    if (snow) { shader.uniforms.uSnow = { value: new THREE.Vector4(snow.lineM, snow.fullM, snow.rockM, 0) }; shader.uniforms.uSnowBox = { value: new THREE.Vector4(...snow.box) }; }
    shader.uniforms.uPbrA = ROAD_PBR.albedo; shader.uniforms.uPbrN = ROAD_PBR.nra; shader.uniforms.uPbrOn = ROAD_PBR.on; shader.uniforms.bfPbrHex = PBR_HEX; shader.uniforms.uPbrMean = ROAD_PBR.mean;
    shader.vertexShader = patch(shader.vertexShader, ['#include <common>', 'attribute vec4 aRd; varying vec4 vRd; varying vec3 vGW;'],
      ['#include <begin_vertex>', 'vRd = aRd; vGW = (modelMatrix * vec4(transformed, 1.)).xyz;']);
    shader.fragmentShader = patch(shader.fragmentShader, ['#include <common>', 'varying vec4 vRd; varying vec3 vGW; uniform float uCloudT; uniform float uSandOn; uniform vec4 uSandBox; uniform float uRoadNoLeaf; uniform vec3 uRoadTone; uniform float uRoadLeaves, uRoadWorn; uniform float uRoadSat, uRoadLeafCanopy, uRoadHex, uRoadPatch, uRoadSheen, uRoadPaved;\nuniform sampler2D uPbrA, uPbrN; uniform float uPbrOn; uniform vec3 uPbrMean;\nfloat bfPbrW = 0.; float bfPbrR = .85; vec3 bfPbrN = vec3(0., 0., 1.); float bfSheen = 0.; float bfSand4 = 0.;\n' + JOINT_GLSL + GW_NOISE_GLSL + SURFACE_GLSL + PBR_GLSL + (ny ? NY_ROAD_GLSL : '')],
      ['#include <roughnessmap_fragment>', 'roughnessFactor = mix(roughnessFactor, bfPbrR, bfPbrW);'],
      // [vivid, 29 Nov] (the Zwift reference's road): dark asphalt that shines toward a low sun — a broad sheen and a
      // brighter streak where the road reflects it, only where the sun reaches it (not in a shadow)
      ['#include <lights_fragment_end>', `#if NUM_DIR_LIGHTS > 0
        if (bfSheen > 0.) {
          vec3 Vv = normalize(vViewPosition), Rr = reflect(-Vv, normal);
          float sp = max(dot(Rr, directionalLights[0].direction), 0.), graze = 1. - clamp(dot(normal, Vv), 0., 1.);
          float lit = smoothstep(.15, .6, dot(reflectedLight.directDiffuse, vec3(.333)) / max(dot(diffuseColor.rgb * directionalLights[0].color, vec3(.333)) * RECIPROCAL_PI * max(dot(normal, directionalLights[0].direction), .05), 1e-4));
          reflectedLight.directSpecular += directionalLights[0].color * bfSheen * lit * (pow(sp, 40.) * .22 + pow(sp, 8.) * .022) * (.25 + .75 * graze);
        }
      #endif`],
      ['#include <normal_fragment_maps>', `        if (bfPbrW > 0.) {   // [surfaces] the set's relief, in a frame laid on the road (u along world x, v along world z)
          vec3 nw = normalize(transpose(mat3(viewMatrix)) * normal), tw = normalize(vec3(1., 0., 0.) - nw * nw.x), bw = -cross(nw, tw);
          vec3 pw = normalize(tw * bfPbrN.x * .8 + bw * bfPbrN.y * .8 + nw * bfPbrN.z);
          normal = normalize(mix(normal, normalize(mat3(viewMatrix) * pw), bfPbrW));
        }`],
      ['#include <color_fragment>', `        {
          vec3 c = diffuseColor.rgb;
          float pcode = floor((vRd.x + .25) / 64.);   // ([zwift-look] the shader's paint lines: roadLook)
          int sf = int(vRd.x + .25 - pcode * 64.);
          bool bank = fract(vRd.x) > .25 && fract(vRd.x) < .75;   // a raised trail's embankment (_trailBank)
          bool bankWoods = vRd.w > 50.;
          vec4 rdw = vRd; if (bankWoods) rdw.w -= 100.;
          vec3 cover = c; float bankG = 1.;
          vec2 q = vRd.yz;
          #ifdef SPILL
          sf -= 20;
          {
            // the spill (_spillJob): dense by the shoulder's foot, scattered grains farther out; how far it reaches and
            // how thick it lies wander along the edge (q.y: metres along) and in patches
            float t = clamp((abs(q.x) - rdw.w - 3.) / 1.5, 0., 1.);
            float reach = .25 + .75 * gwN(vec2(q.y * .07, 3.3 + sign(q.x) * 5.)), thick = .45 + .55 * gwN(vGW.xz * .15 + 8.);
            float solid = (1. - smoothstep(reach * .3, reach, t)) * thick;
            if (gwH(floor(vGW.xz * 16.)) > solid * 1.1 + .02 || t > reach) discard;
          }
          #endif
          float px = max(fwidth(q.y), fwidth(q.x)) + 1e-4, det = 1. - smoothstep(.015, .07, px);
          // (the paving patterns' own fade: the pixel's area, not its longest side — looking down a street the footprint
          //  stretches along it long before a stone shimmers; the joints are filtered (bfJoint), only the stones' own
          //  tones fade with this)
          float detP = 1. - smoothstep(.03, .14, sqrt(fwidth(q.y) * fwidth(q.x)) + 1e-4);
          float wear = .25 + .65 * gwN(vGW.xz * .004 + 3.1);
          float track = 1. - smoothstep(0., .45, abs(abs(abs(q.x) - rdw.w * .5) - .85));
          #ifdef LOWQ
          if (detP < .02 && sf == 1) sf = 11;   // far off: brick as its plain colour (setts and pavers keep their stone)
          if (sf == 11) c = pow(vec3(.38, .2, .15), vec3(2.2)); else
          #endif
          if (sf == 1) {           // red paving brick, running bond, laid across
            float row = floor(q.y / .105), u = q.x / .215 + .5 * mod(row, 2.);
            vec2 cell = vec2(floor(u), row);
            vec3 br = mix(vec3(.38, .2, .15), mix(vec3(.36, .16, .12), vec3(.5, .25, .18), gwH(cell)) * (.82 + .25 * gwH(cell + 7.)), detP);
            float mortar = max(bfJoint(u, .07, fwidth(q.x / .215)), bfJoint(q.y / .105, .12, fwidth(q.y / .105)));
            vec3 pat = mix(br, vec3(.16, .14, .13), mortar * .8);
            c = pat * (1. - .14 * track);
            c = mix(c, vec3(.27, .28, .29), step(.9, gwN(vGW.xz * .3 + 5.)) * .85);   // an asphalt patch
            c = pow(c, vec3(2.2));
          } else if (sf == 2) {    // granite setts
            float row = floor(q.y / .16), u = q.x / .26 + .37 * mod(row, 3.);
            vec2 cell = vec2(floor(u), row);
            vec3 st = vec3(.44, .43, .42) * mix(.94, .78 + .32 * gwH(cell), detP);
            float jt = max(bfJoint(u, .09, fwidth(q.x / .26)), bfJoint(q.y / .16, .12, fwidth(q.y / .16)));
            c = pow(mix(st, vec3(.2, .2, .19), jt * .8), vec3(2.2));
          } else if (sf == 3) {    // concrete slabs, joints every 4.5 m and down the middle
            float slab = floor(q.y / 4.5);
            c = c * (.94 + .1 * gwH(vec2(slab, floor(q.x / 3.)))) * (.95 + .08 * gwN(vGW.xz * 2.));
            float j = max(1. - smoothstep(0., .035, abs(fract(q.y / 4.5) - .5) * 4.5 - 2.22), 1. - smoothstep(0., .03, abs(q.x)));
            c *= 1. - .35 * j * det;
          } else if (sf == 4) {    // pavers
            vec2 cell = floor(vec2(q.x, q.y) / .6);
            float jt = max(bfJoint(q.x / .6, .06, fwidth(q.x / .6)), bfJoint(q.y / .6, .06, fwidth(q.y / .6)));
            c = c * mix(.97, .82 + .3 * gwH(cell), detP) * (1. - .4 * jt);
            // ([9 Dec] in Long Valley's desert — the Voie des Colonnes' old stone: no wet sheen on it)
            bfSand4 = uSandOn * step(uSandBox.x, vGW.x) * step(vGW.x, uSandBox.z) * step(uSandBox.y, vGW.z) * step(vGW.z, uSandBox.w);
            // ([10 Dec look plan 6.1] its flags warm limestone, near and far, sand in the joints — the grey near the camera
            //  was the trim sheet's paving cell laying its own grey over them (lv-trim.js trimRoadMaterial: now limestone here too))
            vec3 lime = vec3(.80, .72, .58) * (.88 + .2 * gwH(cell)) * (.94 + .1 * gwN(vGW.xz * .4));
            c = mix(c, pow(mix(lime, vec3(.84, .72, .52), jt * .8), vec3(2.2)), bfSand4);
            // ([10 Dec, desert pass 3] sand dusted in over the flags' edges and lying in the joints)
            float dust = (1. - smoothstep(.3, 1.6, rdw.w - abs(q.x) + (gwN(vec2(q.y * .3, 6.)) - .5) * 1.2)) * .75 + jt * .25;
            c = mix(c, pow(vec3(.85, .75, .58), vec3(2.2)), dust * bfSand4);
          } else if (sf == 5 || sf == 6) {   // gravel, dirt
            // (user, 22 Nov: a "gravel" texture for the towpath): stone dust, loose and darker toward the edges, pebbles.
            // (23 Nov: "too uniform … needs ruts, wandering, puddles"): the worn line wanders side to side along the
            // path, packed and a little darker; the edges are ragged into the grass; patches of fresh grey gravel, damp
            // dark spots and leaf litter come and go; now and then a shallow puddle in the worn line, the sky in it
            vec3 g = sf == 5 ? vec3(.62, .57, .48) : vec3(.54, .42, .28);
            float sandW = uSandOn * step(uSandBox.x, vGW.x) * step(vGW.x, uSandBox.z) * step(uSandBox.y, vGW.z) * step(vGW.z, uSandBox.w);
            g = mix(g, sf == 5 ? vec3(.78, .64, .45) : vec3(.82, .67, .45), sandW);   // ([9 Dec] the desert's packed sand)
            float w = max(rdw.w, 1.);
            float wan = (gwN(vec2(q.y * .021, 3.7)) - .5) * w * .5 + (gwN(vec2(q.y * .09, 8.1)) - .5) * w * .14;
            float lineD = abs(q.x - wan), worn = 1. - smoothstep(w * .2, w * .5, lineD);
            float rag = (gwN(vec2(q.y * .35, 9.3)) - .5) * .5 + (gwN(vec2(q.y * 1.7, 4.4)) - .5) * .18;
            float edge = smoothstep(.55, .85, abs(q.x) / w + rag * .3);
            float grain = gwN(vGW.xz * 22.) * .6 + gwN(vGW.xz * 47.) * .4, peb = step(.96, gwH(floor(vGW.xz * 11.) + 17.)) * gwH(floor(vGW.xz * 11.) + 3.);
            float tone = .9 + .22 * (grain - .5) * det + .16 * (gwN(vGW.xz * 1.3) - .5) - .14 * edge * (1. - sandW * .7) - .09 * worn * (1. - sandW * .8);   // ([cdb polish, 11 Dec] review item 26: on the desert's sand no dark worn stripe)
            vec3 col = g * tone;
            col = mix(col, col * mix(.62, 1.25, peb), step(.001, peb) * det * (.4 + .6 * edge));
            // patches: fresh gravel (grey, lighter), damp ground (darker, browner), leaf litter (rust and ochre flecks)
            float pFresh = smoothstep(.66, .74, gwN(vGW.xz * .07 + 12.3)), pDamp = smoothstep(.62, .72, gwN(vGW.xz * .11 + 41.7));
            col = mix(col, vec3(.66, .65, .62) * (.92 + .16 * grain), pFresh * (sf == 5 ? .7 : 0.) * (1. - sandW));   // (fresh grey gravel: the gravel ways only — a dirt singletrack stays earth-brown)
            col = mix(col, col * vec3(.68, .66, .6), pDamp * .8 * (1. - sandW));
            float litter = smoothstep(.55, .75, gwN(vGW.xz * .05 + 27.)) * (.4 + .6 * edge), leafF = step(.92, gwH(floor(vGW.xz * 9.) + 61.));
            col = mix(col, mix(vec3(.55, .33, .16), vec3(.62, .5, .22), gwH(floor(vGW.xz * 7.) + 5.)), leafF * litter * det * (1. - sandW));
            // (no grass creeping in at the edges: user, 23 Nov — the side carries the path's colour and texture; the
            // shoulder is drawn in this surface too, its across past the half-width: loose, a little darker)
            // puddles: in the worn line, a few per hundred metres; muddy rims, the sky's grey-blue in the middle
            float pn = gwN(vec2(q.y * .42, (q.x - wan) * .62) + 53.) * step(.55, gwN(vec2(q.y * .03, 7.7))) * (1. - sandW), pud = smoothstep(.9, .925, pn) * worn * (1. - edge);
            float rim = smoothstep(.85, .9, pn) * worn * (1. - pud);
            col = mix(col, col * vec3(.62, .58, .52), rim * .8);
            col = mix(col, mix(col * .5, vec3(.44, .47, .5), .35) * (.85 + .2 * gwN(vGW.xz * 3.)), pud * .9);   // ([8 Dec] user: "a blue-grey patch … reads like a hole": wet, dark ground with a little sky in it, smaller)
            col += vec3(1., .9, .7) * pud * step(.996, gwH(floor(vGW.xz * 24.) + floor(uCloudT * 3.) * 7.)) * .6 * det;   // (the low sun glinting on it)
            if (sandW > 0.) {
              // ([10 Dec, desert pass 3] the desert's ways: tongues of loose sand blown in over the edges, longer on one
              //  side; now and then a drift right across; the tyre ruts either side of the worn line)
              float ex = w - abs(q.x), sideK = step(0., q.x);
              float reach = w * (.12 + .8 * smoothstep(.45, .85, gwN(vec2(q.y * .045, 21.3 + sideK * 7.)))) * mix(.55, 1.15, sideK);
              float tongue = 1. - smoothstep(reach - .5, reach + .3, ex + (gwN(vec2(q.y * .6, sideK * 5. + 2.)) - .5) * .9);
              float xing = smoothstep(.8, .87, gwN(vec2(q.y * .011, 44.))) * (.55 + .45 * gwN(vGW.xz * .3));
              float drift = clamp(max(tongue, xing), 0., 1.) * sandW;
              vec3 loose = vec3(.85, .75, .58) * (.95 + .08 * gwN(vGW.xz * 3.)) * (1. - .045 * (sin(dot(vGW.xz, vec2(1.7, .9)) * 3.2 + gwN(vGW.xz * .5) * 4.) * .5 + .5) * det);
              col = mix(col, loose, drift * .92);
              float rut = (1. - smoothstep(.07, .2, abs(abs(q.x - wan) - .85))) * (1. - drift) * sandW * det;
              col *= 1. - .13 * rut;
            }
            c = pow(col, vec3(2.2));
            if (bank) {
              // the embankment (user, 24 Nov): the trail's gravel spills over the crest and thins out in grains (how far
              // wanders), then the ground cover — grass, or under the woods the litter — darker toward the foot;
              // stones bedded in the slope here and there, and under the woods roots crossing it
              float o = abs(q.x) - w;
              float crest = .45 + .9 * gwN(vec2(q.y * .09, 13.1)) + .3 * gwN(vec2(q.y * .4, 2.7));
              float gm = 1. - smoothstep(crest * .4, crest, o);
              gm = smoothstep(-.08, .08, gm * 1.15 - .05 - gwH(floor(vGW.xz * 24.)) * mix(1., .6, det));   // (fine grains: 4 cm)
              vec3 gc = cover * (.85 + .3 * gwN(vGW.xz * .8)) * (1. - .18 * smoothstep(1.5, 4.5, o));
              if (bankWoods) { vec2 lq = mat2(.8, -.6, .6, .8) * vGW.xz * 5.5, lf = floor(lq); gc = mix(gc, pow(mix(vec3(.55, .33, .16), vec3(.62, .5, .22), gwH(lf + 5.)), vec3(2.2)) * .8, step(.9, gwH(lf + 33.)) * (1. - smoothstep(.2, .32, length(fract(lq) - .5))) * det * .6); }
              float stone = gwH(floor(vGW.xz * 1.6) + 77.), sr = length(fract(vGW.xz * 1.6) - .5 - (vec2(gwH(floor(vGW.xz * 1.6) + 2.), gwH(floor(vGW.xz * 1.6) + 9.)) - .5) * .3);
              float st = step(.9, stone) * (1. - smoothstep(.16, .24, sr)) * smoothstep(.6, 1.2, o);
              vec3 stc = pow(vec3(.5, .49, .45), vec3(2.2)) * (.8 + .4 * gwH(floor(vGW.xz * 1.6) + 5.)) * (1.15 - sr * 1.6);
              float rt = 0.;
              if (bankWoods) { float rq = q.y * .8 + sin(o * 2.1 + q.y * .3) * .25; rt = (1. - smoothstep(.02, .06, abs(fract(rq * .35) - .5))) * step(.55, gwN(vec2(floor(rq * .35), 4.))) * smoothstep(.5, 1., o) * (1. - smoothstep(3.5, 5., o)); }
              c = mix(gc, c, gm); bankG = gm;
              c = mix(c, stc, st * det);
              c = mix(c, pow(vec3(.27, .2, .14), vec3(2.2)), rt * det * .85);
            }
          } else if (sf == 8) {    // [5 Dec, Kerbrume] rough pavé: big worn cobbles in uneven rows, earth in the joints, a grass crown
            float w8 = max(rdw.w, 1.);
            float row = floor(q.y / .2), u = q.x / .24 + gwH(vec2(row, 1.7)) * .9;
            vec2 cell = vec2(floor(u), row), f = vec2(fract(u), fract(q.y / .2));
            vec2 jit = (vec2(gwH(cell + 3.), gwH(cell + 8.)) - .5) * .18;
            float rr = length((f - .5 - jit) * vec2(1., 1.15));
            float stone = 1. - smoothstep(.36, .5, rr);
            vec3 st = mix(vec3(.36, .34, .31), vec3(.5, .47, .42), gwH(cell)) * (.8 + .35 * (1. - rr));
            vec3 earth = vec3(.27, .22, .16) * (.85 + .3 * gwN(vGW.xz * 6.));
            vec3 col = mix(earth, st, stone);
            float crown = 1. - smoothstep(.2, .45, abs(q.x + (gwN(vec2(q.y * .05, 4.)) - .5) * .4));
            float tuft = crown * smoothstep(.45, .7, gwN(vGW.xz * 2.3 + 9.));
            col = mix(col, vec3(.3, .38, .17) * (.8 + .4 * gwN(vGW.xz * 9.)), tuft * .85);
            col = mix(col, earth * .85, smoothstep(w8 - .7, w8, abs(q.x)) * .7);   // (the edges: earth and mud)
            col = mix(vec3(.34, .31, .27), col, detP);
            c = pow(col, vec3(2.2)) * (1. - .1 * track);
          } else {                 // asphalt
            #ifdef LOWQ
            c *= (.94 + .12 * wear) * (1. - wear * .1 * track);
            #else
            float g = det > 0. ? gwN(vGW.xz * 4.1) * .5 + gwN(vGW.xz * 19.) * .5 : .5;   // ([perf pass 2] read only where it shows)
            c *= .9 + .2 * mix(.5, g, det);
            c *= 1. - wear * .1 * track;                                                     // polished wheel tracks
            float pa = gwN(vGW.xz * .09 + 7.3);
            c = mix(c, c * 1.16, step(.74 - wear * .12, pa) * .7);                           // patches
            if (det > 0.) { float cr = abs(gwN(vGW.xz * .55 + 11.) - .5);
            c *= 1. - wear * .22 * step(.62, gwN(vGW.xz * .05 + 2.)) * (1. - smoothstep(.0, .01, cr)) * det; }   // sealed cracks (in the worn places)
            c *= 1. - .08 * (1. - smoothstep(0., .5, rdw.w - abs(q.x)));                     // the edge, darker
            if (uPbrOn > .5) {
              // [surfaces] the PBR asphalt (hex-tiled, 3.5 m): its aggregate and stains as a ratio to its own average (the
              // map's palette and wear stay), its relief and roughness; it fades with the detail so far road stays even
              // ([lean light, 4 Dec] read only where it shows: past 60 m its weight is 0 — the same picture, 7 reads fewer
              //  on every far road pixel)
              float w = det * smoothstep(60., 25., length(vGW - cameraPosition));
              bfPbrHexForce = uRoadHex;   // ([cdb polish, 11 Dec] Côte des Brumes: hex-tiled on every level — no 3.5 m crack repeat)
              if (w > 0.) {
                PbrSample ps = pbrSurface(uPbrA, uPbrN, vGW.xz / 3.5);
                vec3 mean = max(uPbrMean.x >= 0. ? uPbrMean : textureLod(uPbrA, vec2(.5), 12.).rgb, vec3(.01));   // ([pixel reads] the set's mean, read back once)
                c *= mix(vec3(1.), clamp(ps.albedo / mean, .3, 2.5), w * .85) * mix(1., ps.ao, w);
                bfPbrW = w; bfPbrR = ps.roughness; bfPbrN = ps.normal;
              }
            }
            #endif
            #ifdef NYWEAR
            c = nyWinterRoad(c, q, rdw.w, det, track, vGW);
            #endif
          }
          #ifdef PARKROAD
          if (sf == 0 && !bank) {
            // [zwift-look] a park drive's asphalt (roadLook): a shade lighter and warmer, the aggregate's speckle, a
            // darker gutter along each edge where the leaves gather, a few strays on the lanes
            float ax = abs(q.x), hw = rdw.w;
            c = mix(vec3(dot(c, vec3(.2126, .7152, .0722))), c, uRoadSat) * uRoadTone;   // ([cdb polish, 11 Dec] uRoadSat: Côte des Brumes' asphalt a neutral warm grey, not blue)
            c *= 1. + uRoadWorn * track;   // ([nyc-alive 2] the wheel paths a shade lighter: arithmetic only, no read)
            float gut = 1. - smoothstep(.15, .55, hw - ax);
            c *= 1. - .18 * gut;
            #ifndef LOWQ
            float spk = gwH(floor(vGW.xz * 26.)), spk2 = gwH(floor(vGW.xz * 43.) + 7.);
            c *= mix(1., .9 + .2 * spk * .7 + .12 * spk2, det);
            #endif
            float lcan = 1.;
            #ifdef BF_CANOPY
            if (uRoadLeafCanopy > .5) lcan = smoothstep(.08, .45, bfCanopy(vGW).y);   // ([cdb polish, 11 Dec] only under the crowns)
            #endif
            if (uRoadLeaves * lcan > 0.) {
              float drift = (gut * smoothstep(.3, .7, gwN(vGW.xz * .07 + 13.)) * 1.2 + .012) * lcan;
              vec2 lq = mat2(.8, -.6, .6, .8) * vGW.xz * 6.5, lf = floor(lq);
              float leaf = step(1. - drift * .4, gwH(lf + 91.)) * (1. - smoothstep(.22, .34, length(fract(lq) - .5)));
              c = mix(c, pow(mix(vec3(.62, .32, .1), vec3(.78, .6, .2), gwH(lf + 92.)) * (.75 + .3 * gwH(lf + 93.)), vec3(2.2)), leaf * det * .85 * uRoadLeaves);
            }
          }
          #endif
          #ifdef SHADERPAINT
          // ([cdb polish, 11 Dec] never on gravel or dirt (the towpath's dashed line, review item 25); on brick, setts, pavers
          //  and pavé only where the map paints them (uRoadPaved))
          if (pcode > .5 && !bank && sf != 5 && sf != 6 && (uRoadPaved > .5 || sf == 0 || sf == 3)) {
            // [zwift-look] the paint, box-filtered across a pixel (crisp near, a faint even line far off — no crawl, no
            // MSAA needed): edge lines, the bike lane's double line, a double or dashed yellow centre
            float aaX = max(fwidth(q.x), 1e-3), aaY = max(fwidth(q.y), 1e-3), hw = rdw.w;
            float cw = 0., cy = 0.;
            #define BFL(c0, h) (clamp((q.x - (c0) + (h)) / aaX + .5, 0., 1.) - clamp((q.x - (c0) - (h)) / aaX + .5, 0., 1.))
            if (mod(pcode, 2.) > .5) cw = max(cw, max(BFL(hw - .35, .07), BFL(-(hw - .35), .07)));
            if (mod(floor(pcode / 2.), 2.) > .5) {   // [nyc-detail] Central Park's car-free drive: one solid line 2.2 m in from the left edge (the runners' and walkers' lane), a dashed one 3 m on (slow bike lane | fast lane)
              cw = max(cw, BFL(-(hw - 2.2), .07));
              if (hw > 4.6) { float md = mod(q.y, 9.); cw = max(cw, BFL(-(hw - 5.2), .06) * clamp((3. - md) / aaY + .5, 0., 1.) * clamp(md / aaY + .5, 0., 1.)); }
            }
            if (mod(floor(pcode / 4.), 2.) > .5) cy = max(cy, max(BFL(-.18, .06), BFL(.18, .06)));
            if (mod(floor(pcode / 8.), 2.) > .5) {
              bool pth = mod(floor(pcode / 16.), 2.) > .5;
              float dl = pth ? 3. : 3.3, per = pth ? 9. : 10., m = mod(q.y, per);
              float on = clamp((dl - m) / aaY + .5, 0., 1.) * clamp(m / aaY + .5, 0., 1.);
              cy = max(cy, BFL(0., pth ? .05 : .07) * on);
            }
            #undef BFL
            // worn a little: patchy, the aggregate showing through near the camera
            float pw = (.82 + .18 * gwN(vGW.xz * 1.9)) * mix(1., .86 + .2 * gwH(floor(vGW.xz * 30.)), det);
            vec3 pcol = cy > cw ? pow(vec3(.89, .71, .23), vec3(2.2)) : pow(vec3(.93, .92, .88), vec3(2.2));
            c = mix(c, pcol * pw, max(cw, cy) * .94);
          }
          #endif
          #ifndef LOWQ
          // the surface's texture near the camera (asphalt aggregate; a trail's gravel): user, 24 Nov — Zwift parity
          { float sdist = length(vGW - cameraPosition); c *= (bank && bankG < .5) ? surfaceDetail(vGW.xz, bankWoods ? 1 : 2, bankWoods ? 5. : 3., sdist, .8) : (sf == 5 || sf == 6) ? surfaceDetail(vGW.xz, 1, 3.5, sdist, .9) : surfaceDetail(vGW.xz, 0, 5., sdist, .75); }
          #endif
          diffuseColor.rgb = c * (1. - .2 * smoothstep(.55, .75, gwN((vGW.xz + uCloudT * vec2(3., 1.2)) * .0025)));   // (a cloud's shadow drifting over)
          bfSheen = ((bank || sf == 5 || sf == 6 || sf == 8) ? 0. : 1. - bfSand4) * uRoadSheen;   // ([cdb polish] uRoadSheen)   // ([vivid] paved: the sheen toward the sun below; [9 Dec] not the desert's dusty flags)
          #ifdef SPILL
          diffuseColor.rgb *= .84;   // (thin over the ground: a shade darker, so it doesn't read as a pale band)
          #endif
        }`]);
    if (snow) shader.fragmentShader = shader.fragmentShader
      .replace('uniform float uRoadLeaves, uRoadWorn;', 'uniform float uRoadLeaves, uRoadWorn; uniform vec4 uSnow, uSnowBox;')
      .replace('leaf * det * .85);', 'leaf * det * .85 * (1. - smoothstep(uSnow.x - 120., uSnow.x, w.y) * step(uSnowBox.x, w.x) * step(w.x, uSnowBox.z) * step(uSnowBox.y, w.z) * step(w.z, uSnowBox.w)));')   // (the worn roads' own leaves: nyWinterRoad, w its world position)
      .replace('leaf * det * .85 * uRoadLeaves);', 'leaf * det * .85 * uRoadLeaves * (1. - smoothstep(uSnow.x - 120., uSnow.x, vGW.y) * step(uSnowBox.x, vGW.x) * step(vGW.x, uSnowBox.z) * step(uSnowBox.y, vGW.z) * step(vGW.z, uSnowBox.w)));');
    if (edges) shader.fragmentShader = roadEdges(shader.fragmentShader, spill);   // ([road edges] ?look=photo)
  };
  m.customProgramCacheKey = () => `pgh-road-surface-16${low ? '-low' : ''}${ny ? '-ny1' : ''}${spill ? '-spill' : ''}${edges ? '-edges1' : ''}${Object.keys(m.defines || {}).join('')}`;
  return m;
}

/**
 * [road edges, 8 Dec] (user: "look at the textures blended at the side of the road … rocky, better blending"; answers: all
 * of a worn edge, a gravel/dirt shoulder, stones and rock, grass over the edge — by biome and area; a soft noisy fade;
 * main roads neat, back lanes and mountain roads rough). The ?look=photo build of the road shader:
 *   - asphalt (code 0): its last metre ragged — the edge eaten back into crumbled tar and grit, a darker worn band, weeds
 *     in the cracks; wider and rougher on a rough road (the code's fraction .1: tile-builder.js), a narrow, clean break on
 *     a main road;
 *   - the shoulder (codes 12 meadow, 13 woods, 14 mountain — 11 is the far brick's; across past the half width): a band of gravel (the woods:
 *     earth and leaf litter; the mountain: grey grit and stones) whose width wanders, breaking up into scattered grains,
 *     then the verge's grass (the vertex colour) — clumped, and darker where it meets the gravel; stones bedded along it.
 * Injected into the source only when asked, so the default program stays the same byte for byte.
 */
function roadEdges(fs, spill) {
  const shoulder = /* glsl */`} else if (sf >= 12 && sf <= 14) {   // [road edges] the shoulder
            float rgh = step(.05, fract(vRd.x)) * step(fract(vRd.x), .2), sd = sign(q.x);
            float o = abs(q.x) - rdw.w;                                                     // metres out from the edge
            float wid = sf == 14 ? mix(.55, 1.3, gwN(vec2(q.y * .09, 3. + sd * 5.))) : mix(.3, .55, gwN(vec2(q.y * .11, 3. + sd * 5.))) + rgh * mix(.25, .8, gwN(vec2(q.y * .05, 11. + sd)));
            float brk = (gwN(vGW.xz * 1.9 + 4.) - .5) * .35 + (gwN(vGW.xz * 6.5) - .5) * .12;
            float solid = 1. - smoothstep(wid * .55, wid, o + brk);                         // the band, its edge broken
            float grains = step(.55 + .4 * smoothstep(wid, wid + .7, o), gwH(floor(vGW.xz * 17.) + 5.)) * (1. - smoothstep(wid, wid + .8, o)) * (1. - solid);
            vec3 gv = sf == 13 ? vec3(.44, .35, .25) : sf == 14 ? vec3(.62, .61, .58) : vec3(.68, .63, .54);
            gv *= .86 + .28 * gwH(floor(vGW.xz * 24.)) * det + .12 * (gwN(vGW.xz * .9) - .5);
            vec3 grass = c * vec3(.8, .86, .68) * (.6 + .52 * smoothstep(.2, .8, gwN(vGW.xz * .7 + 9.) * .6 + gwN(vGW.xz * 3.1) * .4));
            grass *= mix(.6, 1., smoothstep(.25, .6, gwN(vGW.xz * 2.7 + 3.) * .6 + gwN(vGW.xz * 7.3 + 1.) * .4));   // (the long grass's hollows, as the meadow's)
            grass = mix(grass, grass * vec3(1.15, 1.02, .7), smoothstep(.62, .8, gwN(vGW.xz * .21 + 17.)) * .6);   // (drier, straw-coloured patches)
            grass *= mix(.62, 1., smoothstep(0., .35, o - wid * .8));                        // the grass's shade where it meets the gravel
            if (sf == 13) {   // the woods' floor: leaves over the earth and up into the grass
              vec2 lq = mat2(.8, -.6, .6, .8) * vGW.xz * 6., lf = floor(lq);
              float lv = step(.72, gwH(lf + 33.)) * (1. - smoothstep(.2, .32, length(fract(lq) - .5)));
              gv = mix(gv, mix(vec3(.5, .31, .15), vec3(.6, .47, .2), gwH(lf + 5.)), lv * det);
              grass = mix(grass, pow(mix(vec3(.5, .31, .15), vec3(.55, .42, .2), gwH(lf + 7.)), vec3(2.2)), lv * det * .5);
            }
            vec3 col2 = mix(grass, pow(gv, vec3(2.2)), max(solid, grains * .9));
            // stones bedded along it: a few, more on the mountain and on rough lanes
            vec2 sq = vGW.xz * 2.2, sfl = floor(sq);
            float sr = length(fract(sq) - .5 - (vec2(gwH(sfl + 2.), gwH(sfl + 9.)) - .5) * .35), sz = .13 + .18 * gwH(sfl + 4.);
            float st = step(sf == 14 ? .72 : .86 - rgh * .06, gwH(sfl + 77.)) * (1. - smoothstep(sz - .04, sz, sr)) * (1. - smoothstep(wid + .3, wid + 1.2, o));
            vec3 stc = pow(vec3(.55, .53, .49), vec3(2.2)) * (.75 + .45 * gwH(sfl + 5.)) * (1.2 - sr / sz * .55);
            c = mix(col2, stc, st * det);
          } else {                 // asphalt`;
  const asphaltEdge = /* glsl */`
            if (rdw.w - abs(q.x) < 2.6) {   // [road edges] the edge's last metre: ragged, crumbled, a darker worn band; weeds in the cracks
              // ([perf pass 2] the reach + its noise is at most 1.54 m and the band ends at rg = 1: past 2.6 m in, no change)
              float rgh = step(.05, fract(vRd.x)) * step(fract(vRd.x), .2), ax = abs(q.x), hw = rdw.w;
              float reach = mix(.2, .85, rgh) * (.6 + .8 * gwN(vec2(q.y * .07, 4. + sign(q.x)))), rg = hw - ax - reach * gwN(vec2(q.y * .6, 9.)) - mix(.08, .35, rgh) * gwN(vGW.xz * 2.3 + 1.);
              float cr2 = 1. - smoothstep(0., .14, rg);
              c = mix(c, pow(vec3(.6, .56, .49), vec3(2.2)) * mix(.45, 1.15, step(.35, gwH(floor(vGW.xz * 22.)))), cr2 * .94);   // (grit, with dark gaps between the stones)
              c *= 1. - mix(.12, .28, rgh) * (1. - smoothstep(.1, 1., rg)) * (1. - cr2);
              float wd = step(.88 - rgh * .06, gwH(floor(vGW.xz * 14.) + 3.)) * (1. - smoothstep(0., mix(.15, .5, rgh), rg)) * det;
              c = mix(c, pow(vec3(.3, .42, .16), vec3(2.2)) * (.8 + .4 * gwH(floor(vGW.xz * 14.) + 8.)), wd * .85);
            }
            #ifdef NYWEAR`;
  const A = '} else {                 // asphalt', B = '            #ifdef NYWEAR\n            c = nyWinterRoad(';
  if (!fs.includes(A) || !fs.includes(B)) throw new Error('roadEdges: the road shader changed');
  fs = fs.replace(A, shoulder).replace(B, asphaltEdge.trimStart().replace(/^/, '            ') + '\n            c = nyWinterRoad(');
  fs = fs.replace('bfSheen = (bank || sf == 5 || sf == 6 || sf == 8) ? 0. : 1. - bfSand4;', 'bfSheen = (bank || sf == 5 || sf == 6 || sf == 8 || sf >= 12) ? 0. : 1. - bfSand4;')
    .replace('(sf == 5 || sf == 6) ? surfaceDetail(vGW.xz, 1, 3.5, sdist, .9)', '(sf == 5 || sf == 6 || sf >= 12) ? surfaceDetail(vGW.xz, 1, 3.5, sdist, .9)');
  void spill;
  return fs;
}

/** The ways' sides (verges, shoulders, kerbs, embankments): vertex colour, and near the camera the surface texture
 *  (user, 24 Nov — Zwift parity). */
export function sideMaterial(low = false) {
  const m = litMaterial({ vertexColors: true, side: THREE.DoubleSide }, 'asphalt');
  return low ? m : withSurfaceDetail(m, 'graph-side');
}
