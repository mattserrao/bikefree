// Long Valley — the HIGH COUNTRY's landmarks (see index.js; placed by tools/longvalley/placements/high.py, the Blender
// kit tools/blender/longvalley/high.py → models/longvalley/high.json):
//
//   lv_pillars     the map's one fantasy: Zhangjiajie-style quartz-sandstone pillars rising from the basin floor (520 m)
//                  through the cloud sea to 880–1055 m round the Sky Bridges road — fluted, jointed, ledged, banded,
//                  Huangshan pines on their tops and ledges. RockBuilder lathes in the red-rock material (its strata,
//                  streaks and bump), coloured sandstone; one LOD (full / coarse past ~900 m) per cluster of pillars.
//   lv_skybridges  Pont du Ciel, Pont des Brumes, Pont des Aigles: Pont-de-la-Caille-style suspension bridges — granite
//                  portals on the fins at each end (the kit's lv_portal), main cables over their saddles to anchorages
//                  behind, hangers to iron stiffening girders, timber walkways and railings beside the graph's ridden deck.
//   lv_cloudsea    the cloud sea: three drifting translucent sheets (722–798 m) over the basin, faded where they meet the
//                  fins, the basin's walls and the pillars (a per-vertex fade from the ground and the pillars' radii),
//                  wrap-lit by the sun (warm at golden hour).
//   lv_wall        the Wall's dressing: dry-stone retaining walls round each hairpin's outside, the numbered hairpin
//                  signs (21 at the foot → 1 at the top), a waterfall off the plateau's lip west of the hairpins (it
//                  runs), the KOM banner across the road at the top, a crowd on the top three hairpins.
//   lv_viaduct     Viaduc de la Bonne: tapering stone piers and round arches under the graph's deck down to the gorge,
//                  a lower tier of relieving arches where the piers are tall, parapets.
//   lv_vineyards   dry-stone terrace walls and vine rows on Valley B's slopes beside the descent.
//   lv_fort        Château de la Vive: the hill fort's ruin on its knoll south of the descent (kit lv_fort).
//
// Heights are all taken at run time (L.heightAt, the graph's deck heights): the terrain may still move.
import * as THREE from '../../../../../vendor/three.js';
import { RockBuilder, redRockMaterial } from '../../landscape/redrock.js';
import { litMaterial } from '../../materials/lit.js';
import { HASH_GLSL } from '../../materials/glsl-noise.js';
import { anchor } from '../../core/shader-patch.js';   // (a missing shader anchor throws: T8)
import { figureMaterial, staticCrowdMesh, randomLook, CLIP } from '../../life/figures/people.js';
import { appendKit, placeAt } from '../../city/kit-loader.js';
import { QC_HOOK } from '../../city/hero-geom.js';
import { inView } from '../../core/in-view.js';   // [pass 3] the pillars' instances are written for the view
import { setTrim, deckUV, trimUniforms, TRIM_GLSL, TRIM } from '../../materials/lv-trim.js';   // [4 Dec] the trim sheet: each piece's cell (deck, iron, ashlar, lichen…)

const TAU = Math.PI * 2;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const hash = (k) => { const s = Math.sin(k * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); };
const rng = (seed) => { let s = Math.floor(hash(seed) * 2147483646) + 1; return () => (s = (s * 16807) % 2147483647) / 2147483647; };
const sstep = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const C = (hex) => new THREE.Color(hex);
const SAND = C('#b98a62'), SAND_PALE = C('#d3ae86'), SAND_DARK = C('#8f6748'), GRANITE = C('#9a958c'), MOSS = C('#55603f'), CANOPY = C('#2f4a33');
/**
 * The pillars' rock (pass 2, 4 Dec): the vertex colours (the beds' tones, the streaks, the moss and the field's baked occlusion —
 * models/longvalley/pillars.json) and, from world position, with NO projection axis to switch: a bed tone with irregular
 * thicknesses, runnels as 3D noise stretched down the face (they wander, they are never evenly spaced: pass 1's sine runnels read
 * as plaid), a macro mottle. The sheet's sandstone cell (grain, pits, faint laminae — nothing periodic) is read within 600 m only:
 * the dominant projection (x or z faces, a third for flats), one read (the detail fades out across the band where two tie: pass 3, no
 * blend, no second read); its mip capped at the cell's gutter and the effect faded by the read's own footprint, so the atlas can't bleed. Beyond
 * 600 m the outline and these procedural beds carry it (no read). One read on Balanced and High, two on Ultra; none on Light.
 */
/** [pass 4] the cloud sea's band for the pillars' feet (x: fully misted below, y: clear above; off until the cloud sea is built). */
const LV_MIST = { value: new THREE.Vector2(-1e5, -1e5 + 1) };
function pillarMaterial() {
  const m = litMaterial({ vertexColors: true, roughness: .93, side: THREE.DoubleSide }, 'ground');
  m.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, trimUniforms()); shader.uniforms.uLvMist = LV_MIST;
    shader.vertexShader = shader.vertexShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec3 vRW; varying vec3 vRN;')
      .replace(anchor('#include <worldpos_vertex>'), '#include <worldpos_vertex>\n{ vec4 bfP = vec4(transformed, 1.); vec3 bfN = objectNormal;\n#ifdef USE_INSTANCING\nbfP = instanceMatrix * bfP; bfN = mat3(instanceMatrix) * bfN;\n#endif\nvRW = (modelMatrix * bfP).xyz; vRN = normalize(mat3(modelMatrix) * bfN); }');
    shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), `#include <common>
varying vec3 vRW; varying vec3 vRN; uniform vec2 uLvMist;
${HASH_GLSL}
${TRIM_GLSL}`)
      .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
      {
        float steep = 1. - abs(vRN.y);
        // macro mottle and irregular beds (thickness 4–11 m, warped by a slow noise: no two faces count the same)
        float mm = vn3(vRW * .018), mf = vn3(vRW * .11);
        float yb = vRW.y + 16. * vn3(vec3(vRW.x * .035, vRW.y * .006, vRW.z * .035)) + 6. * vn3(vRW * .09) + 2. * vn3(vRW * .3);   // (beds wander metres across a face and pinch out: no parallel rules)
        float bw = 5.5 + 5. * vn3(vec3(0., floor(yb / 22.), 3.));
        float bi = floor(yb / bw), bf = yb / bw - bi;
        float bt = hw21(vec2(bi, floor(yb / 22.)));
        float bed = .9 + .2 * bt;
        float lipOn = smoothstep(.5, .8, vn3(vec3(vRW.x * .06, bi * 3.1, vRW.z * .06)));   // (only some beds show their foot, and only in patches)
        float lip = 1. - .16 * lipOn * smoothstep(.0, .12, bf) * (1. - smoothstep(.12, .3, bf));
        diffuseColor.rgb *= mix(1., bed * lip * (.94 + .12 * mm), steep * .85 + .15);
        // runnels: dark streaks down the face, long in y, wandering — two scales of noise on the horizontal plane's diagonal (no axis)
        vec3 sp = vec3(vRW.x * .5 + vRW.z * .5, vRW.y * .011, (vRW.z - vRW.x) * .5);
        float rn = vn3(sp) * .6 + vn3(sp * vec3(2.9, 1.6, 2.9) + 11.) * .4;
        float run = smoothstep(.64, .86, rn) * smoothstep(.35, .85, steep) * smoothstep(.35, .7, vn3(sp * vec3(.5, .3, .5) + 7.));   // (sparse, and each streak fades out along its length)
        diffuseColor.rgb *= 1. - .24 * run;
        diffuseColor.rgb *= .94 + .1 * mf;
      }`)
      .replace(anchor('#include <normal_fragment_maps>'), `#include <normal_fragment_maps>
      {
        vec3 dpx = dFdx(-vViewPosition), dpy = dFdy(-vViewPosition), an = abs(vRN);
        vec2 uA = vRW.zy, uB = vRW.xy, uC = vRW.xz;   // (the faces facing x, the faces facing z, the flats: metres)
        vec2 dAx = dFdx(uA), dAy = dFdy(uA), dBx = dFdx(uB), dBy = dFdy(uB), dCx = dFdx(uC), dCy = dFdy(uC);
        float dist = length(vViewPosition);
        float k = uTrimLevel > .5 ? 1. - smoothstep(380., 600., dist) : 0.;
        if (k > 0.) {
          // [pass 3] ONE read (two textures on Ultra: colour + normal): the projection of the face's dominant axis (x faces, z faces, the flats),
          // the detail faded out across the thin band where two axes tie (so no seam shows and no second or third read is paid) — was up to
          // three reads (six on Ultra) where the projections blended
          float wx = an.x * an.x, wz = an.z * an.z, wy = an.y * an.y * an.y * 2.;
          float wm = max(wx, max(wz, wy)), w2 = wx + wz + wy - wm - min(wx, min(wz, wy));   // (the strongest, and the middle one)
          float marg = smoothstep(.0, .35, (wm - w2) / (wm + 1e-4));
          bool ax = wx >= wz && wx >= wy, az = !ax && wz >= wy;
          vec2 uS = ax ? uA : az ? uB : uC, dSx = ax ? dAx : az ? dBx : dCx, dSy = ax ? dAy : az ? dBy : dCy;
          BfTrim t = bfTrimReadCap(2, uS, dSx, dSy, 3.);
          float f = k * marg * (1. - smoothstep(1.6, 6., bfTrimFoot(2, dSx, dSy)));
          diffuseColor.rgb *= mix(vec3(1.), t.mul, f) * mix(1., mix(1., t.ao, .5), f);
          roughnessFactor = clamp(roughnessFactor * mix(1., t.rough / .88, f), .3, 1.);
          normal = bfTrimNormal(normal, dpx, dpy, dSx, dSy, t.nxy, f);
        }
      }`)
      // the big rock reads through the haze from far off (the red rock's rule): the linear fog stretched to twice its reach, never quite closing
      .replace(anchor('#include <fog_fragment>'), `#ifdef USE_FOG
        { float rf = smoothstep(fogNear, fogFar * 2.2, vFogDepth) * .88; gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, rf);
          // [pass 4] the feet in the cloud sea: the rock goes into a lit mist in the sheets' band, so their rims round it are soft; under the
          // cloud deck only a haze (full mist there read as a white shaft through the sheets' gaps)
          float mist = (1. - smoothstep(uLvMist.y - 60., uLvMist.y, vRW.y)) * mix(.25, 1., smoothstep(uLvMist.x - 90., uLvMist.x + 20., vRW.y)) * .75; gl_FragColor.rgb = mix(gl_FragColor.rgb, min(fogColor * 1.1 + .05, vec3(1.)), mist); }
      #endif`);
  };
  m.customProgramCacheKey = () => 'lv-pillar-rock-4';
  return m;
}
/**
 * [pass 3] The far pillars' impostor (tools/longvalley/pillar_impostors.py's sheet, TRIM.imp): a camera-facing quad per pillar. The tile of
 * the viewer's bearing in the pillar's own frame and its neighbour are read (R: sqrt-coded luminance, G/B: view-space normal x, y, A: coverage)
 * and blended; the normal is turned from each tile's view frame to the world by the instance's yaw and handed to the scene's lights, so the
 * pillar is lit by the live sun (dawn, golden hour, night) like the meshes it replaces; the colour is the archetype's tint times the luminance.
 * The fog rule is the pillars' (the linear fog stretched to twice its reach, never quite closing).
 */
function pillarImpostorMaterial() {
  const m = new THREE.MeshStandardMaterial({ roughness: .95, metalness: 0, alphaTest: .5, side: THREE.DoubleSide });
  const tint = { value: Array.from({ length: 8 }, () => new THREE.Vector3(1, .8, .6)) };
  m.userData.tint = tint;
  m.onBeforeCompile = (shader) => {
    shader.uniforms.uImp = TRIM.imp; shader.uniforms.uImpTint = tint; shader.uniforms.uLvMist = LV_MIST;
    shader.vertexShader = shader.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec4 aImp; varying vec4 vITile; varying vec2 vIUv; varying float vIYaw; varying float vIY;')
      .replace(anchor('#include <project_vertex>'), `
        vec3 icn = instanceMatrix[3].xyz; float iw = length(instanceMatrix[0].xyz), ih = length(instanceMatrix[1].xyz);
        vec2 itc = cameraPosition.xz - icn.xz; itc /= max(length(itc), 1e-3);
        vec3 iwp = icn + vec3(itc.y, 0., -itc.x) * position.x * iw + vec3(0., position.y * ih, 0.);
        vec4 mvPosition = viewMatrix * vec4(iwp, 1.);
        gl_Position = projectionMatrix * mvPosition;
        // the viewer's bearing in the pillar's own frame (the instance is turned by aImp.y about Y): tile = bearing / 45 degrees
        float iyc = cos(aImp.y), iys = sin(aImp.y);
        float ibr = atan(itc.x * iyc - itc.y * iys, itc.x * iys + itc.y * iyc);
        float ifr = ibr / 6.2831853 * 8.; ifr = ifr - 8. * floor(ifr / 8.);
        vITile = vec4(aImp.x, floor(ifr), ifr - floor(ifr), 0.); vIUv = uv; vIYaw = aImp.y; vIY = iwp.y;`);
    shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), `#include <common>
varying vec4 vITile; varying vec2 vIUv; varying float vIYaw; varying float vIY; uniform vec2 uLvMist; uniform sampler2D uImp; uniform vec3 uImpTint[8]; vec3 bfImpN = vec3(0., 1., 0.);`)
      .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
      {
        // (the sheet: 8 views across, 8 archetypes down, the image's top row at v 0; a 1/2-texel inset so a read never leaves its tile)
        float row = vITile.x, j0 = vITile.y, tt = vITile.z, j1 = j0 + 1.; if (j1 > 7.5) j1 = 0.;
        vec2 uvT = vec2(clamp(vIUv.x, .02, .98), 1. - clamp(vIUv.y, .01, .99));
        vec4 a0 = texture2D(uImp, vec2((j0 + uvT.x) / 8., (row + uvT.y) / 8.)), a1 = texture2D(uImp, vec2((j1 + uvT.x) / 8., (row + uvT.y) / 8.));
        float cov = mix(a0.a, a1.a, tt);
        float l0 = a0.r * a0.r * .5, l1 = a1.r * a1.r * .5;
        // each tile's view-space normal (x to the viewer's right, y up, z toward the viewer) into the pillar's frame, then the world by the turn
        vec3 w0, w1;
        { vec2 nn = a0.gb * 2. - 1.; float nz = sqrt(max(1. - dot(nn, nn), 0.)); float th = j0 * .78539816;
          vec3 l = nn.x * vec3(cos(th), 0., -sin(th)) + nz * vec3(sin(th), 0., cos(th)) + vec3(0., nn.y, 0.);
          w0 = vec3(l.x * cos(vIYaw) + l.z * sin(vIYaw), l.y, -l.x * sin(vIYaw) + l.z * cos(vIYaw)); }
        { vec2 nn = a1.gb * 2. - 1.; float nz = sqrt(max(1. - dot(nn, nn), 0.)); float th = j1 * .78539816;
          vec3 l = nn.x * vec3(cos(th), 0., -sin(th)) + nz * vec3(sin(th), 0., cos(th)) + vec3(0., nn.y, 0.);
          w1 = vec3(l.x * cos(vIYaw) + l.z * sin(vIYaw), l.y, -l.x * sin(vIYaw) + l.z * cos(vIYaw)); }
        bfImpN = normalize(mix(w0, w1, tt) + 1e-4);
        diffuseColor.rgb = uImpTint[int(row + .5)] * mix(l0, l1, tt);
        diffuseColor.a = cov;
      }`)
      .replace(anchor('#include <normal_fragment_maps>'), '#include <normal_fragment_maps>\n      normal = normalize((viewMatrix * vec4(bfImpN, 0.)).xyz);')
      .replace(anchor('#include <fog_fragment>'), `#ifdef USE_FOG
        { float rf = smoothstep(fogNear, fogFar * 2.2, vFogDepth) * .88; gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, rf);
          // [pass 4] the feet in the cloud sea: the rock goes into a lit mist in the sheets' band, so their rims round it are soft; under the
          // cloud deck only a haze (full mist there read as a white shaft through the sheets' gaps)
          float mist = (1. - smoothstep(uLvMist.y - 60., uLvMist.y, vIY)) * mix(.25, 1., smoothstep(uLvMist.x - 90., uLvMist.x + 20., vIY)) * .75; gl_FragColor.rgb = mix(gl_FragColor.rgb, min(fogColor * 1.1 + .05, vec3(1.)), mist); }
      #endif`);
  };
  m.customProgramCacheKey = () => 'lv-pillar-imp-2';
  return m;
}
const IRON = '#3d4744', TIMBER = '#7a5e44', STONE = '#a49b8b', STONE_D = '#857d70';

export function highModels(ctx) {
  const { S, glows, local, L, host } = ctx;
  const H = (x, z) => L.heightAt(x, z);
  const loc = (p) => local(p[0], p[1]);
  const kit = (n) => host.kits?.get?.(n) || null;
  const keepOut = (x, z, r) => host.addKeepOut?.(x, z, r);
  const wayDist = (x, z, r = 20) => (L.wayDist ? L.wayDist(x, z, r) : r);
  const meshes = [];          // own meshes, added to host.group in finish()
  const pillars = [];         // { x, z, g, r, h, top } (the cloud sea fades round them)
  const animated = [];        // uniforms to tick
  const uT = { value: 0 };
  let cloudRing = null, cloudSpec = null;
  const stats = {};
  const tally = (k, n) => { stats[k] = (stats[k] || 0) + n; };
  const sCount = () => S.i.length / 3;

  /** The graph's bridge runs: [{ pts: [{x, z, y}], half, e }] (the high country is one joined edge: find by middle). */
  const runs = [];
  for (const e of L.edges || []) for (const [a, b] of e.bridges || []) {
    const pts = []; for (let i = a; i <= b; i++) pts.push({ x: e.x[i], z: e.z[i], y: e.ele[i] });
    if (pts.length < 3) continue;
    const m = pts[pts.length >> 1];
    runs.push({ pts, e, half: (L.wOf ? L.wOf(e) : 8.5) / 2, mx: m.x, mz: m.z });
  }
  const runNear = (p, r = 160) => { let best = null, bd = r; for (const q of runs) { const d = Math.hypot(q.mx - p.x, q.mz - p.z); if (d < bd) { bd = d; best = q; } } return best; };
  /** The nearest way sample to (x, z) within r: { x, z, y, dx, dz } (dx, dz: the way's direction). */
  const wayAt = (x, z, r = 40) => {
    let best = null, bd = r;
    for (const e of L.edges || []) for (let i = 0; i + 1 < e.x.length; i++) {
      const d = Math.hypot(e.x[i] - x, e.z[i] - z);
      if (d < bd) { bd = d; const dx = e.x[i + 1] - e.x[i], dz = e.z[i + 1] - e.z[i], l = Math.hypot(dx, dz) || 1; best = { x: e.x[i], z: e.z[i], y: e.ele[i], dx: dx / l, dz: dz / l }; }
    }
    return best;
  };
  /** A polyline's point at arc length s (and its unit direction). */
  const along = (pts, cum, s) => {
    let k = 1; while (k < pts.length - 1 && cum[k] < s) k++;
    const a = pts[k - 1], b = pts[k], t = Math.max(0, Math.min(1, (s - cum[k - 1]) / ((cum[k] - cum[k - 1]) || 1)));
    const dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz) || 1;
    return { x: a.x + dx * t, z: a.z + dz * t, y: a.y + (b.y - a.y) * t, dx: dx / l, dz: dz / l };
  };
  const cumOf = (pts) => { const c = [0]; for (let i = 1; i < pts.length; i++) c.push(c[i - 1] + Math.hypot(pts[i].x - pts[i - 1].x, pts[i].z - pts[i - 1].z)); return c; };
  /** A kit's yaw for a frame whose Blender +Y runs along (dx, dz) in the world. */
  const yawAlong = (dx, dz) => Math.atan2(-dx, -dz);
  const putKit = (name, x, y, z, yaw, scale = 1, tint = null) => {
    const g = kit(name); if (!g) return 0;
    const n = appendKit(S, g, placeAt(x, y, z, yaw, scale), tint); tally(name, n); return n;
  };

  // A Huangshan pine (kit lv_pine, else three flat pads on a trunk), ~10 m × scale
  const pine = (x, y, z, sc, seed) => {
    if (putKit('lv_pine-lod1', x, y, z, hash(seed) * TAU, sc, [.85 + hash(seed * 3) * .3, .85 + hash(seed * 5) * .3, .85 + hash(seed * 7) * .25])) return 1;
    S.color('#5a4636'); S.cylinder(x, y - .5, z, .3 * sc, 7 * sc, 5, .12 * sc);
    S.color(CANOPY); for (let k = 0; k < 3; k++) { const a = hash(seed + k) * TAU, r = 1.2 * sc; S.cylinder(x + Math.cos(a) * r, y + (4 + k * 1.3) * sc, z + Math.sin(a) * r, (2.6 - k * .4) * sc, .8 * sc, 7, (2 - k * .3) * sc); }
    return 4;
  };

  // ------------------------------------------------------------------------------------------- the pillars
  /** One pillar into R (a RockBuilder): base (x, z), ground g, radius r, height h. Returns its ledges and top. */
  function pillar(R, x, z, g, r, h, seed, { hero = false, coarse = false } = {}) {
    const rand = rng(seed);
    const ph = rand() * TAU, ph2 = rand() * TAU, ph3 = rand() * TAU, ph4 = rand() * TAU;
    const taper = .14 + rand() * .2, wA = .05 + rand() * .06, wF = 1.2 + rand() * 1.8;
    const sqn = 2.2 + rand() * 1.4, nf = (hero ? 8 : 6) + Math.floor(rand() * 5), fl = .09 + rand() * .07;
    const nL = coarse ? 0 : (hero ? 4 : 2) + Math.floor(rand() * 3);
    const ledges = []; for (let k = 0; k < nL; k++) ledges.push(.22 + rand() * .7);
    ledges.sort((a, b) => a - b);
    const setbacks = ledges.map(() => .07 + rand() * .11);
    const yawSq = rand() * TAU;
    // [2 Dec: less columnar] buttresses: two lobes standing out on one side each over part of the height (a pillar
    // reads as split blocks, not a turned post); the same in the far LOD, so the silhouette doesn't change with distance
    const lobes = [0, 1].map(() => ({ a: rand() * TAU, amp: .14 + rand() * .2, t0: rand() * .5, t1: .45 + rand() * .55, w: 2 + rand() * 3 }));
    const rOf = (a, t) => {
      const ca = Math.abs(Math.cos(a - yawSq)), sa = Math.abs(Math.sin(a - yawSq));
      let sq = .9 / Math.pow(Math.pow(ca, sqn) + Math.pow(sa, sqn), 1 / sqn);
      for (const L of lobes) { const on = Math.min(1, Math.max(0, (t - L.t0) * 8)) * Math.min(1, Math.max(0, (L.t1 - t) * 8)); sq *= 1 + L.amp * on * Math.pow(Math.max(0, Math.cos(a - L.a)), L.w); }
      if (coarse) return sq;
      const flute = 1 - fl * Math.pow(Math.max(0, Math.cos(a * nf + ph2 + t * .8 + .4 * Math.sin(a * 3 + ph))), 4);
      const joint = 1 - .16 * Math.pow(Math.max(0, Math.cos(a * 2 + ph3)), 30) - .1 * Math.pow(Math.max(0, Math.cos(a * 3 + ph4)), 24) - .06 * Math.pow(Math.max(0, Math.cos(a * 7 + ph + t * 2)), 16);
      return sq * flute * joint;
    };
    const radiusAt = (t) => {
      let rr = r * (1 - taper * t) * (1 + wA * Math.sin(t * wF * TAU + ph));
      for (let k = 0; k < ledges.length; k++) if (t > ledges[k]) rr *= 1 - setbacks[k];
      return rr;
    };
    const N = coarse ? 18 : hero ? 96 : 56, seg = coarse ? 12 : hero ? 60 : 40;
    const prof = [[r * 1.5, -4], [r * 1.12, h * .01]];
    const ledgeOut = [];
    let li = 0;
    for (let i = 1; i <= N; i++) {
      const t = i / N * .985;
      while (li < ledges.length && ledges[li] <= t) {
        const tl = ledges[li], before = radiusAt(tl - 1e-4), after = radiusAt(tl + 1e-4);
        ledgeOut.push({ y: g + h * tl, rIn: after, rOut: before, t: tl, row: prof.length });   // (row: the bevel's outer row; row + 1 its inner)
        prof.push([before * 1.02, h * tl - .4], [after, h * tl + .5]);
        li++;
      }
      prof.push([radiusAt(t), h * t]);
    }
    const rt = radiusAt(.985), topRow = prof.length - 1;
    prof.push([rt * .93, h + 1], [rt * .72, h + 3], [rt * .4, h + 4.4], [rt * .08, h + 4.9]);
    const tmp = new THREE.Color(), first = R.n;
    R.lathe(x, g, z, prof, seg, {
      seed, rough: coarse ? .35 : .75, freq: .045, ground: H, sink: 3, rOf,
      colorAt: (tt, y, a) => {
        const yr = (y - g) / h;
        // weathered quartz sandstone: buff and grey, the beds faintly paler, grey streaks down the joints, moss and
        // scrub up the upper faces, damp and darker under the cloud
        const band = (.5 + .5 * Math.sin(y * .23 + ph) * Math.sin(y * .071 + ph2) * Math.sin(y * .013 + ph3)) * .35;
        tmp.copy(SAND).lerp(GRANITE, .42).lerp(SAND_PALE, band);
        const streak = Math.pow(Math.max(0, Math.sin(a * 7 + ph4 + Math.sin(y * .02) * .6)), 5) * .5 + Math.pow(Math.max(0, Math.sin(a * 13 + ph)), 9) * .3;
        tmp.lerp(C('#7d776f'), streak);
        const fleck = hash(Math.floor(a * 9) * 7.1 + Math.floor(y / 7) * 3.3 + seed);
        if (fleck > .8 - yr * .25) tmp.lerp(MOSS, .55);
        if (yr < .45) tmp.lerp(SAND_DARK, (.45 - yr) * .7).lerp(MOSS, Math.max(0, .3 - yr) * .9);
        for (const lo of ledgeOut) { const d = y - lo.y; if (d > -.5 && d < 5) tmp.lerp(CANOPY, .6 * (1 - d / 5)); }
        if (yr > 1.0) tmp.lerp(CANOPY, .85);
        else if (yr > .95) tmp.lerp(MOSS, (yr - .95) * 14);
        return tmp.clone();
      },
    });
    // the column wanders a little as it rises (no lathe is that straight) — and about a third lean outright
    const leanK = rand() < .32 ? 1.1 + rand() * .9 : .5;
    const lx = (rand() - .5) * r * leanK, lz = (rand() - .5) * r * leanK, lk = 1 + rand() * 1.5;
    // [2 Dec] a broken top: the summit tilted 8–22° (a block slid off one side), and on some a step down where a
    // slab has fallen — no two pillars end in the same dome
    const tilt = Math.tan((8 + rand() * 14) * Math.PI / 180), tA = rand() * TAU, tdx = Math.cos(tA), tdz = Math.sin(tA);
    const step = rand() < .45 ? (.04 + rand() * .06) * h : 0, sA = rand() * TAU;
    for (let k = first; k < R.n; k++) {
      const t = Math.max(0, (R.pos[3 * k + 1] - g) / h), f = Math.sin(t * Math.PI * lk) * t;
      const ox = R.pos[3 * k] - x, oz = R.pos[3 * k + 2] - z;
      if (t > .9) {
        const w = Math.min(1, (t - .9) * 10);
        R.pos[3 * k + 1] += w * (ox * tdx + oz * tdz) * tilt;
        if (step && ox * Math.cos(sA) + oz * Math.sin(sA) > r * .1) R.pos[3 * k + 1] -= w * step;
      }
      R.pos[3 * k] += lx * f; R.pos[3 * k + 2] += lz * f;
    }
    const top = { x: lx * Math.sin(Math.PI * lk), z: lz * Math.sin(Math.PI * lk) };
    const shift = (t) => { const f = Math.sin(t * Math.PI * lk) * t; return { x: lx * f, z: lz * f }; };
    void top;
    // (the top's own height at an offset from the axis: the tilt and the step, for the pines on it)
    const topAt = (ox, oz) => (ox * tdx + oz * tdz) * tilt - (step && ox * Math.cos(sA) + oz * Math.sin(sA) > r * .1 ? step : 0);
    // ([2 Dec, QC floating] a point ON the rock as built — noise, lean and tilt included: between rows i and i+1 (f)
    //  and columns j and j+1 (s) of the lathe's grid, then `sink` m down — so the pines stand on the stone, not on the
    //  profile's ideal, which the rough displacement moves by metres)
    const surf = (i, f, j, s, sink = .25) => {
      const at = (ii, jj) => { const k = first + ii * seg + (jj % seg); return [R.pos[3 * k], R.pos[3 * k + 1], R.pos[3 * k + 2]]; };
      const A = at(i, j), B = at(i, j + 1), Cc = at(i + 1, j), D = at(i + 1, j + 1);
      // (on the mesh's own triangles — the grid splits each quad on its B–C diagonal (redrock.js grid): A, B, C and
      //  B, C, D — not the bilinear patch, which leaves the faces by up to a metre on a bent quad)
      const o = f + s <= 1 ? [0, 1, 2].map((c) => A[c] + (B[c] - A[c]) * s + (Cc[c] - A[c]) * f)
        : [0, 1, 2].map((c) => D[c] + (Cc[c] - D[c]) * (1 - s) + (B[c] - D[c]) * (1 - f));
      // (steep: the quad's normal (its diagonals' cross) under 50° from up — a fallen step's wall, a face: no pine there)
      const u = [D[0] - A[0], D[1] - A[1], D[2] - A[2]], v = [Cc[0] - B[0], Cc[1] - B[1], Cc[2] - B[2]];
      const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], nl = Math.hypot(...n) || 1;
      return { x: o[0], y: o[1] - sink, z: o[2], steep: Math.abs(n[1]) / nl < .64 || Math.max(A[1], B[1], Cc[1], D[1]) - Math.min(A[1], B[1], Cc[1], D[1]) > 2.4 };   // (or a step inside the quad: a corner on the fallen slab)
    };
    return { ledges: ledgeOut, rTop: rt, topY: g + h, rOf, radiusAt, shift, topAt, surf, seg, topRow, rows: prof.length };
  }

  /**
   * [pass 2] The pillars from the Blender archetypes (models/longvalley/pillars.json, three LODs each): an instance is a scaled, turned
   * copy standing on the lowest ground under its foot — the mesh's own foot flares down into it; the pines stand on the archetype's
   * sockets (the flats of its ledges and top) as they did on the turned columns' ledges.
   * [pass 3] Not one THREE.LOD (and three draws' worth of meshes) a pillar: one InstancedMesh per archetype and LOD, filled each frame
   * with the pillars that are at that distance and in view (inView), so a view costs one draw per (archetype, LOD) present, not one per
   * pillar (49 draws plus shadows -> a handful: skybridges 74 -> ~60 calls); only LOD0 casts shadows (the live shadow box is 80-160 m).
   * Beyond the LOD2 range (reach[3]) the pillar is a normal-atlas impostor (one draw for all): a camera-facing quad, the nearest two of
   * eight Blender-style views of its archetype blended, the normals turned to the world by the instance's yaw and lit by the live sun.
   * Not mirrored any more (instanced faces of a negative scale flip DoubleSide's normals): the turn alone varies the copies.
   */
  const PIL_REACH = { balanced: [0, 300, 1100, 2400], high: [0, 420, 1300, 2900], ultra: [0, 520, 1500, 3400] };
  let pil = null;
  function lvPillarsKit(list) {
    const A = host.kits.pillars, names = ['pA', 'pB', 'pC', 'pD'].filter((n) => A.has(n)), common = ['pE', 'pF', 'pG', 'pH'].filter((n) => A.has(n));
    const mat = host.own(pillarMaterial());
    const recs = [];
    let tris = 0, nPine = 0; const s0 = sCount();
    const place = (x, z, r, top, seed, hero) => {
      let g = H(x, z); for (let k = 0; k < 10; k++) { const a = k / 10 * TAU; g = Math.min(g, H(x + Math.cos(a) * r, z + Math.sin(a) * r)); }
      const h = Math.max(120, top - g);
      if (wayDist(x, z, r + 40) < r + 25) return null;   // (the graph moved a road onto it: leave it out)
      let name;
      if (hero) name = names[((seed - 100) % names.length + names.length) % names.length];
      else { const i = r >= 27 ? 0 : r >= 21 ? 1 : r >= 17 ? 2 : 3, j = Math.max(0, Math.min(common.length - 1, i + (hash(seed * 1.7) < .25 ? -1 : hash(seed * 2.3) > .8 ? 1 : 0))); name = common[j]; }
      const arch = A.get(name), sx = r / arch.r, sy = h / arch.h, yaw = hash(seed * 3.1) * TAU, mir = 1;
      const m4 = new THREE.Matrix4().compose(new THREE.Vector3(x, g, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), yaw), new THREE.Vector3(sx, sy, sx));
      recs.push({ name, x, z, g, h, sx, sy, yaw, cy: g + h * .45, br: Math.max(h * .56, r * 1.8), m: m4.elements.slice(), lvl: -2 });
      pillars.push({ x, z, g, r, h, top: g + h });
      keepOut(x, z, r * 1.5);
      tris += arch.lods[0].userData.tris;
      // the pines: on the sockets (the ledges' and the top's flats), at the instance's own scale and turn
      const rand = rng(seed * 3 + 1), cy = Math.cos(yaw), sn = Math.sin(yaw);
      const at = (sk) => { const lx = sk.x * sx * mir, lz = sk.z * sx; return { x: x + lx * cy + lz * sn, y: g + sk.y * sy, z: z - lx * sn + lz * cy }; };
      const tops = arch.sockets.filter((q) => q.top), ledges = arch.sockets.filter((q) => !q.top);
      const nTop = Math.round((hero ? 22 : 12) * (.8 + rand() * .4)), nLed = Math.round((hero ? 16 : 8) * (.7 + rand() * .6));
      const pick = (arr, n, size) => { for (let j = 0; j < n && arr.length; j++) { const q = at(arr[Math.floor(rand() * arr.length)]); QC_HOOK.mount?.(pine(q.x, q.y - .3, q.z, size[0] + rand() * size[1], seed * 31 + j)); nPine++; } };   // ([pass 4] on the archetype's own sockets: the QC's caster can't see the instanced rock under them, so they're marked mounted)
      pick(tops, nTop, [1.3, 1.0]); pick(ledges, nLed, [1, .7]);
      return { x, z, r, g, h };
    };
    for (const p of list) {
      const { x, z } = p.q;
      const a = place(x, z, p.r, p.top, p.seed, !!p.hero);
      if (a && p.twin) {   // a twin: a second, lower column beside it
        const ang = hash(p.seed * 1.3) * TAU, d = p.r * 1.35, r2 = p.r * .62;
        place(x + Math.cos(ang) * d, z + Math.sin(ang) * d, r2, a.g + a.h * (.72 + hash(p.seed * 2.9) * .18), p.seed + 7, false);
      }
    }
    // the instanced meshes: per archetype with pillars, one per LOD; capacity = that archetype's count
    const byName = new Map(); for (const r of recs) { if (!byName.has(r.name)) byName.set(r.name, []); byName.get(r.name).push(r); }
    const groups = [];   // { name, lod, mesh, recs }
    for (const [name, rs] of byName) A.get(name).lods.forEach((geo, lod) => {
      const im = new THREE.InstancedMesh(geo, mat, rs.length); im.count = 0; im.frustumCulled = false; im.castShadow = lod === 0; im.receiveShadow = true;
      im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.name = `pillar ${name} lod${lod}`; im.visible = false;
      meshes.push(im); groups.push({ name, lod, mesh: im, recs: rs });
    });
    // the impostors (one draw, all archetypes): a quad (x -.5..+.5, y 0..1), per-instance matrix = (centre of the foot, width, height) and aImp = (row, yaw)
    const quad = new THREE.BufferGeometry();
    quad.setAttribute('position', new THREE.Float32BufferAttribute([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0], 3));
    quad.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1], 3));
    quad.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2));
    quad.setIndex([0, 1, 2, 0, 2, 3]);
    const impMat = host.own(pillarImpostorMaterial()), imp = new THREE.InstancedMesh(quad, impMat, recs.length);
    imp.count = 0; imp.frustumCulled = false; imp.castShadow = false; imp.receiveShadow = false; imp.name = 'pillar impostors'; imp.visible = false;
    imp.geometry.setAttribute('aImp', new THREE.InstancedBufferAttribute(new Float32Array(recs.length * 4), 4).setUsage(THREE.DynamicDrawUsage));
    imp.instanceMatrix.setUsage(THREE.DynamicDrawUsage); meshes.push(imp); host.own?.(quad);
    pil = { recs, groups, imp, impMat, reach: PIL_REACH[host.qualityKey] || PIL_REACH.balanced, key: '', rows: new Map() };
    tally('pillars (rock, full LOD0 of every pillar)', tris); tally('pillars: pines (S)', sCount() - s0); stats.pines = nPine;
  }

  const _mi = new THREE.Matrix4();
  /** Fill the instanced pillar meshes for the camera (inView's, set once a frame by the world): each pillar in its LOD (or its impostor beyond
   *  the LOD2 range once the atlas is in) if it is in view or near; only meshes whose assignment changed are re-uploaded. */
  function refreshPillars(camera) {
    if (!pil) return;
    if (camera) inView.frame(camera);
    const cam = inView.cam, R = pil.reach, ready = TRIM.impOn.value > .5 && TRIM.impMeta.value;
    let sig = '';
    for (const r of pil.recs) {
      const d = Math.hypot(r.x - cam.x, r.cy - cam.y, r.z - cam.z);
      let lvl = d < R[1] ? 0 : d < R[2] ? 1 : d < R[3] || !ready ? 2 : 3;
      if (!inView.sees(r.x, r.cy, r.z, r.br, 220)) lvl = -1;
      r.want = lvl; sig += lvl + ',';
    }
    if (sig === pil.key && ready === pil.ready) return;
    pil.key = sig; pil.ready = ready;
    for (const g of pil.groups) {
      let n = 0; const arr = g.mesh.instanceMatrix.array;
      for (const r of g.recs) if (r.want === g.lod) { arr.set(r.m, n * 16); n++; }
      g.mesh.count = n; g.mesh.visible = n > 0; if (n) g.mesh.instanceMatrix.needsUpdate = true;
    }
    let n = 0; const arr = pil.imp.instanceMatrix.array, ia = pil.imp.geometry.attributes.aImp.array;
    if (ready) {
      const meta = TRIM.impMeta.value.arch;
      for (const r of pil.recs) {
        if (r.want !== 3) continue;
        const row = meta.findIndex((q) => q.name === r.name); if (row < 0) continue;
        const q = meta[row];
        _mi.compose(new THREE.Vector3(r.x, r.g + q.y0 * r.sy, r.z), new THREE.Quaternion(), new THREE.Vector3(2 * q.W * r.sx, (q.y1 - q.y0) * r.sy, 1));
        arr.set(_mi.elements, n * 16); ia[n * 4] = row; ia[n * 4 + 1] = r.yaw; n++;
      }
      const tint = pil.impMat.userData.tint.value; meta.forEach((q, i) => tint[i].set(q.tint[0], q.tint[1], q.tint[2]));
    }
    pil.imp.count = n; pil.imp.visible = n > 0;
    if (n) { pil.imp.instanceMatrix.needsUpdate = true; pil.imp.geometry.attributes.aImp.needsUpdate = true; }
  }

  function lvPillars(l) {
    const list = (l.pillars || []).map((p) => ({ ...p, q: loc(p.p) }));
    if (host.kits?.pillars?.size) return lvPillarsKit(list);
    // clusters of nearby pillars: one LOD (and two draws at most) each
    const cells = new Map();
    for (const p of list) { const k = `${Math.floor(p.q.x / 700)},${Math.floor(p.q.z / 700)}`; if (!cells.has(k)) cells.set(k, []); cells.get(k).push(p); }
    const mat = host.own(pillarMaterial());
    let tris = 0, trisLo = 0, nPine = 0;
    const s0 = sCount();
    for (const group of cells.values()) {
      const Rh = new RockBuilder(), Rl = new RockBuilder();
      let cx = 0, cz = 0, cy = 0;
      for (const p of group) {
        const { x, z } = p.q;
        // its ground: the lowest under its foot (on a fin's flank it stands into the slope, never floats)
        let g = H(x, z); for (let k = 0; k < 10; k++) { const a = k / 10 * TAU; g = Math.min(g, H(x + Math.cos(a) * p.r, z + Math.sin(a) * p.r)); }
        const h = Math.max(120, p.top - g);
        if (wayDist(x, z, p.r + 40) < p.r + 25) continue;   // (the graph moved a road onto it: leave it out)
        const opts = { hero: !!p.hero };
        const info = pillar(Rh, x, z, g, p.r, h, p.seed, opts);
        pillar(Rl, x, z, g, p.r, h, p.seed, { coarse: true });
        pillars.push({ x, z, g, r: p.r, h, top: g + h });
        keepOut(x, z, p.r * 1.5);
        cx += x; cz += z; cy += g + h / 2;
        // a twin: a second, lower column fused to its side
        let twin = null;
        if (p.twin) {
          const a = hash(p.seed * 1.3) * TAU, d = p.r * 1.05, x2 = x + Math.cos(a) * d, z2 = z + Math.sin(a) * d, r2 = p.r * .68, h2 = h * (.72 + hash(p.seed * 2.9) * .18);
          if (wayDist(x2, z2, r2 + 30) >= r2 + 25) {
            const i2 = pillar(Rh, x2, z2, g, r2, h2, p.seed + 7, opts); pillar(Rl, x2, z2, g, r2, h2, p.seed + 7, { coarse: true });
            pillars.push({ x: x2, z: z2, g, r: r2, h: h2, top: g + h2 });
            nPine += pinesOn(x2, z2, i2, p.seed + 7, .7, { x, z, r: p.r });
            twin = { x: x2, z: z2, r: r2 };
          }
        }
        nPine += pinesOn(x, z, info, p.seed, p.hero ? 1 : .7, twin);
      }
      const n = group.length; cx /= n; cz /= n; cy /= n;
      const hi = Rh.mesh(mat, 'Ponts du Ciel pillars'), lo = Rl.mesh(mat, 'Ponts du Ciel pillars (far)');
      if (!hi) continue;
      tris += Rh.tris; trisLo += Rl.tris;
      const lod = new THREE.LOD(); lod.name = 'Ponts du Ciel pillars'; lod.position.set(cx, cy, cz);
      for (const m of [hi, lo]) { m.geometry.translate(-cx, -cy, -cz); m.geometry.computeBoundingSphere(); }
      lod.addLevel(hi, 0); lod.addLevel(lo, 1150);   // (a 700 m cell: every pillar within ~650 m of the camera at full detail)
      meshes.push(lod);
    }
    tally('pillars (rock, full)', tris); tally('pillars (rock, far LOD)', trisLo); tally('pillars: pines (S)', sCount() - s0); stats.pines = nPine;
  }

  /** Pines on a pillar's ledges and top; returns how many. */
  function pinesOn(x, z, info, seed, dens, avoid = null) {
    // (avoid: a twin's pines keep out of the column it is fused to — {x, z, r}: inside it they stood in its rock)
    const out = (q) => q.steep || (avoid && Math.hypot(q.x - avoid.x, q.z - avoid.z) < avoid.r * 1.15);
    let n = 0;
    const rand = rng(seed * 3 + 1);
    for (const lo of info.ledges) {
      const k = Math.round((3 + rand() * 4) * dens);
      for (let j = 0; j < k; j++) {
        // ([2 Dec, QC floating] on the ledge's bevel as built, part way in from its edge)
        const q = info.surf(lo.row, .45 + rand() * .4, Math.floor(rand() * info.seg), rand());
        if (out(q)) continue;
        pine(q.x, q.y, q.z, 1 + rand() * .7, seed * 31 + j); n++;
      }
    }
    // (the top: on the dome's rows as built — its rim row in to the last ring)
    const k = Math.round((16 + rand() * 14) * dens);
    for (let j = 0; j < k; j++) {
      const i = info.topRow + 1 + Math.floor(rand() * (info.rows - info.topRow - 2));
      const q = info.surf(i, rand(), Math.floor(rand() * info.seg), rand(), .35);
      if (out(q)) continue;
      pine(q.x, q.y, q.z, 1.3 + rand() * 1.0, seed * 17 + j); n++;
    }
    return n;
  }

  // ------------------------------------------------------------------------------------------- the Sky Bridges
  const PORTAL_W = 14.7, PORTAL_H = 31, SADDLE = 31.5;
  function suspension(run, name) {
    const pts = run.pts, cum = cumOf(pts), len = cum[cum.length - 1], half = run.half;
    const s0 = sCount();
    const inset = 7;
    const A = along(pts, cum, inset), B = along(pts, cum, len - inset);
    // the deck's dressing: timber walkways from the road's edge to the girders, kerbs, the iron girders, floor beams,
    // railings on the girders (the graph draws the road; the world's own slab and parapets are switched off here)
    const G = PORTAL_W / 2;   // (the girders and the cables in line with the portal's piers)
    const step = 5;
    for (let s = 0; s + 1e-6 < len; s += step) {
      const p = along(pts, cum, s), q = along(pts, cum, Math.min(len, s + step));
      const nx = -p.dz, nz = p.dx;
      for (const sd of [-1, 1]) {
        const w0 = half + .25, w1 = G - .2, wm = (w0 + w1) / 2;   // ([cdb polish, bridges review item 9] the walkway on to the girder's inner face: no open slot)
        setTrim(S, 'deck'); const dk0 = S.count;   // (the timber deck: planks laid along the way — the sheet's deck cell, turned to it)
        S.color(TIMBER); S.beam(V(p.x + nx * sd * wm, p.y - .12, p.z + nz * sd * wm), V(q.x + nx * sd * wm, q.y - .12, q.z + nz * sd * wm), w1 - w0, .22);
        deckUV(S, dk0, q.x - p.x, q.z - p.z);
        setTrim(S, 'granite'); S.color('#8d877b'); S.beam(V(p.x + nx * sd * (half + .12), p.y + .05, p.z + nz * sd * (half + .12)), V(q.x + nx * sd * (half + .12), q.y + .05, q.z + nz * sd * (half + .12)), .25, .3);
        setTrim(S, 'iron'); S.color(IRON); S.beam(V(p.x + nx * sd * G, p.y - .6, p.z + nz * sd * G), V(q.x + nx * sd * G, q.y - .6, q.z + nz * sd * G), .45, 1.6);
        // the railing on the girder: posts every 2.5 m, a top and a middle rail
        for (const f of [0, .5]) { const r = along(pts, cum, s + f * step); S.beam(V(r.x + nx * sd * G, r.y + .2, r.z + nz * sd * G), V(r.x + nx * sd * G, r.y + 1.25, r.z + nz * sd * G), .09, .09); }
        for (const yy of [1.2, .65]) S.beam(V(p.x + nx * sd * G, p.y + yy, p.z + nz * sd * G), V(q.x + nx * sd * G, q.y + yy, q.z + nz * sd * G), .07, .09);
      }
      S.color('#4a4f4c'); S.beam(V(p.x + nx * (G + .3), p.y - .9, p.z + nz * (G + .3)), V(p.x - nx * (G + .3), p.y - .9, p.z - nz * (G + .3)), .35, .6);   // the floor beam
      setTrim(S, 'granite'); S.color('#5d5a54'); S.beam(V(p.x, p.y - .55, p.z), V(q.x, q.y - .55, q.z), 2 * half + .3, .7);   // the deck's slab under the road
    }
    // the portals, at each end (their legs on down to the fin)
    setTrim(S, 'ashlar');
    for (const [P, out] of [[A, -1], [B, 1]]) {
      const yaw = yawAlong(P.dx, P.dz), nx = -P.dz, nz = P.dx;
      if (!putKit('lv_portal', P.x, P.y, P.z, yaw)) {
        S.color(GRANITE); for (const sd of [-1, 1]) S.box(P.x + nx * sd * G, P.y - 4, P.z + nz * sd * G, 3.2, PORTAL_H + 4, 3.6, Math.atan2(P.dx, P.dz));
        S.box(P.x, P.y + 13, P.z, PORTAL_W + 3.2, PORTAL_H - 13, 3.4, Math.atan2(nx, nz) + Math.PI / 2);
      }
      for (const sd of [-1, 1]) {
        const x = P.x + nx * sd * G, z = P.z + nz * sd * G;
        let g = H(x, z); for (const [ox, oz] of [[1.6, 1.8], [-1.6, 1.8], [1.6, -1.8], [-1.6, -1.8]]) g = Math.min(g, H(x + ox, z + oz));
        if (g < P.y - 7.5) { setTrim(S, 'ashlar'); S.color('#8f8a81'); S.box(x, g - 3, z, 3.4, P.y - 7.5 - g + 3, 3.8, Math.atan2(nx, nz)); }   // the leg down to the rock
        glows.push({ x: P.x + nx * sd * (G - 1.75), y: P.y + 5.3, z: P.z + nz * sd * (G - 1.75), size: 2.6, color: '#ffd9a0' });
        // the backstay: the saddle back to an anchorage on the fin behind (clear of the road)
        const top = V(x, P.y + SADDLE, z);
        let ax = 0, az = 0, ok = false;
        for (let lat = 10; lat <= 34 && !ok; lat += 3) {
          ax = P.x + P.dx * out * 42 + nx * sd * lat; az = P.z + P.dz * out * 42 + nz * sd * lat;
          ok = wayDist(ax, az, 12) >= 5.5;
        }
        if (!ok) continue;
        const ag = H(ax, az);
        if (!putKit('lv_anchor', ax, ag - 1.5, az, yawAlong(x - ax, z - az))) { S.color(GRANITE); S.box(ax, ag - 2, az, 4.5, 6, 6, Math.atan2(x - ax, z - az)); }
        setTrim(S, null); S.color('#2f3335'); S.beam(top, V(ax, ag + 2.9, az), .42, .42);
      }
    }
    setTrim(S, null);
    // the main cables: a parabola from saddle to saddle, its low point 2.4 m over the walkway; hangers every 5 m
    const sA = inset, sB = len - inset;
    for (const sd of [-1, 1]) {
      // (the curve: y = chord − 4·sag·u(1−u), where sag is the chord's height over the low point at mid-span)
      const mid = (sA + sB) / 2, pm = along(pts, cum, mid), chordMid = (A.y + B.y) / 2 + SADDLE, low = pm.y + 2.4, sagM = chordMid - low;
      const curve = (s) => { const u = (s - sA) / (sB - sA), p = along(pts, cum, s), nx = -p.dz, nz = p.dx; return V(p.x + nx * sd * G, A.y + SADDLE + (B.y - A.y) * u - sagM * 4 * u * (1 - u), p.z + nz * sd * G); };
      const n = Math.max(12, Math.round((sB - sA) / 10));
      S.color('#2f3335');
      for (let k = 0; k < n; k++) S.beam(curve(sA + (sB - sA) * k / n), curve(sA + (sB - sA) * (k + 1) / n), .46, .46);
      S.color('#3a3f40');
      for (let s = sA + 5; s < sB - 4; s += 5) {
        const c = curve(s), p = along(pts, cum, s), nx = -p.dz, nz = p.dx;
        const bot = V(p.x + nx * sd * G, p.y + .3, p.z + nz * sd * G);
        if (c.y - bot.y > .4) S.beam(bot, c, .07, .07);
      }
    }
    tally(`skybridges (S): ${name}`, sCount() - s0);
  }

  function lvSkybridges(l) {
    for (const b of l.bridges || []) {
      const run = runNear(loc(b.c));
      if (!run) { console.warn(`Long Valley ${b.name}: no bridge run near`); continue; }
      suspension(run, b.name);
    }
  }

  // ------------------------------------------------------------------------------------------- the cloud sea
  function lvCloudsea(l) { cloudSpec = l; cloudRing = (l.ring || []).map(loc); }

  function buildClouds() {
    if (!cloudRing || cloudRing.length < 3) return;
    const l = cloudSpec, ring = cloudRing, cell = l.cellM || 22;
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (const p of ring) { x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); z0 = Math.min(z0, p.z); z1 = Math.max(z1, p.z); }
    const inside = (x, z) => { let c = false; for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) { const a = ring[i], b = ring[j]; if ((a.z > z) !== (b.z > z) && x < (b.x - a.x) * (z - a.z) / (b.z - a.z) + a.x) c = !c; } return c; };
    const edgeD = (x, z) => { let best = 1e9; for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) { const a = ring[j], b = ring[i], dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz || 1, t = Math.max(0, Math.min(1, ((x - a.x) * dx + (z - a.z) * dz) / l2)); best = Math.min(best, Math.hypot(x - a.x - dx * t, z - a.z - dz * t)); } return best; };
    const nx = Math.ceil((x1 - x0) / cell) + 1, nz = Math.ceil((z1 - z0) / cell) + 1;
    // the ground and the basin's edge, once per grid point (shared by the layers)
    const gH = new Float32Array(nx * nz), edge = new Float32Array(nx * nz);
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
      const x = x0 + i * cell, z = z0 + j * cell, k = j * nx + i;
      const ins = inside(x, z); edge[k] = ins ? edgeD(x, z) : -1;
      gH[k] = ins ? H(x, z) : 1e4;
    }
    // the pillars near each grid point (a bucket grid)
    const pg = new Map(), PB = 200;
    for (const p of pillars) for (let a = Math.floor((p.x - p.r - 80) / PB); a <= Math.floor((p.x + p.r + 80) / PB); a++) for (let b = Math.floor((p.z - p.r - 80) / PB); b <= Math.floor((p.z + p.r + 80) / PB); b++) { const key = `${a},${b}`; if (!pg.has(key)) pg.set(key, []); pg.get(key).push(p); }
    const pos = [], fade = [], layer = [], idx = [];
    const levels = l.levels || [722, 760, 798];
    LV_MIST.value.set(Math.min(...levels) - 20, Math.max(...levels) + 30);
    // [pass 2] The soft fade where the sheets meet the pillars: per vertex (22 m cells, a 38 m ramp) it was a hard patch at each
    // base; now a small fade map over the basin (R8, bilinear: one read in the sheet's fragment, the sheet being transparent anyway),
    // smooth to the pixel, wider (70 m) and eased — on every tier but Light, which keeps the vertex fade and reads nothing new.
    const mapOn = host.qualityKey !== 'low';
    const FT = Math.max(8, Math.ceil(Math.max(x1 - x0, z1 - z0) / 560)), fw = Math.ceil((x1 - x0) / FT) + 2, fh = Math.ceil((z1 - z0) / FT) + 2;
    // [pass 4] one channel per sheet (R, G, B: the three levels), and the ground's clearance under each sheet in it too: the per-vertex
    // ground fade (22 m cells) cut the sheets off in hard straight strips where they met a steep slope, stacked three deep (one per level)
    let fadeTex = null;
    if (mapOn) {
      const data = new Uint8Array(fw * fh * 4).fill(255);
      for (let j = 0; j < fh; j++) for (let i = 0; i < fw; i++) {
        const x = x0 + i * FT, z = z0 + j * FT; let a = 1;
        for (const p of pg.get(`${Math.floor(x / PB)},${Math.floor(z / PB)}`) || []) { const d = Math.hypot(x - p.x, z - p.z) - p.r - 2; const t = Math.max(0, Math.min(1, d / 36));   /* ([pass 4] the feet are misted now, so the sheets come in to the rock: a 78 m hole showed each misted foot as a white shaft) */ a = Math.min(a, t * t * (3 - 2 * t)); }
        const gh = H(x, z);
        for (let c = 0; c < 3; c++) data[(j * fw + i) * 4 + c] = Math.round(a * sstep(4, 64, levels[Math.min(c, levels.length - 1)] - gh) * 255);
      }
      fadeTex = new THREE.DataTexture(data, fw, fh, THREE.RGBAFormat, THREE.UnsignedByteType);
      fadeTex.magFilter = THREE.LinearFilter; fadeTex.minFilter = THREE.LinearFilter; fadeTex.wrapS = fadeTex.wrapT = THREE.ClampToEdgeWrapping; fadeTex.needsUpdate = true;
      host.own?.(fadeTex);
    }
    levels.forEach((Y, li) => {
      const base = pos.length / 3, f = new Float32Array(nx * nz);
      for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
        const x = x0 + i * cell, z = z0 + j * cell, k = j * nx + i;
        let a = 0;
        if (edge[k] >= 0) {
          a = sstep(0, 160, edge[k]) * (mapOn ? sstep(-40, 0, Y - gH[k]) : sstep(6, 70, Y - gH[k]));   // (with the map: the vertex term only drops the cells well under the ground; the map draws the soft edge)
          if (a > 0 && !mapOn) for (const p of pg.get(`${Math.floor(x / PB)},${Math.floor(z / PB)}`) || []) {
            if (Y > p.top) continue;
            const d = Math.hypot(x - p.x, z - p.z) - p.r * .95;
            a *= sstep(0, 38, d);
          }
        }
        f[k] = a;
        // a slow swell in the sheet (± 5 m) so it isn't a pane of glass
        const sw = Math.sin(x * .004 + li * 1.7) * Math.cos(z * .0033 - li) * 5;
        pos.push(x, Y + sw, z); fade.push(a); layer.push(li);
      }
      for (let j = 0; j + 1 < nz; j++) for (let i = 0; i + 1 < nx; i++) {
        const k = j * nx + i;
        if (f[k] + f[k + 1] + f[k + nx] + f[k + nx + 1] < .004) continue;
        const a = base + k; idx.push(a, a + nx, a + 1, a + 1, a + nx, a + nx + 1);
      }
    });
    if (!idx.length) return;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(new Float32Array(pos.length).map((_, i) => (i % 3 === 1 ? 1 : 0)), 3));
    g.setAttribute('aFade', new THREE.Float32BufferAttribute(fade, 1));
    g.setAttribute('aLayer', new THREE.Float32BufferAttribute(layer, 1));
    g.setIndex(pos.length / 3 > 65535 ? new THREE.Uint32BufferAttribute(idx, 1) : new THREE.Uint16BufferAttribute(idx, 1));
    g.computeBoundingSphere();
    // ([pass 2] the albedo and the wrap light lower: pass 1's sheets summed past 1 in the sun and burned to flat white on Ultra's tone map)
    const ultra = host.qualityKey === 'high';   // [visual rework] (Ultra folded into High)
    const m = new THREE.MeshStandardMaterial({ color: ultra ? '#d9dde3' : '#ececef', roughness: 1, metalness: 0, transparent: true, depthWrite: false, side: THREE.DoubleSide, envMapIntensity: ultra ? .3 : .45 });
    const uni = { uCT: uT, uLvDist: TRIM.dist, uLvCloud: TRIM.cloud, uFade: { value: fadeTex }, uFadeBox: { value: new THREE.Vector4(x0 - FT * .5, z0 - FT * .5, fw * FT, fh * FT) }, uFadeOn: { value: mapOn ? 1 : 0 } };
    m.onBeforeCompile = (sh) => {
      sh.uniforms.uCT = uni.uCT; sh.uniforms.uLvDist = uni.uLvDist; sh.uniforms.uLvCloud = uni.uLvCloud; sh.uniforms.uFade = uni.uFade; sh.uniforms.uFadeBox = uni.uFadeBox; sh.uniforms.uFadeOn = uni.uFadeOn;
      sh.vertexShader = sh.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute float aFade; attribute float aLayer; varying float vFade; varying float vLayer; varying vec3 vCW;')
        .replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvFade = aFade; vLayer = aLayer; vCW = (modelMatrix * vec4(transformed, 1.)).xyz;');
      sh.fragmentShader = sh.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nuniform float uCT, uLvDist, uFadeOn; uniform sampler2D uLvCloud, uFade; uniform vec4 uFadeBox; varying float vFade; varying float vLayer; varying vec3 vCW;\n${HASH_GLSL}\nfloat lvCloudDens;`)
        .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        {
          vec2 dr = vec2(uCT * (1.1 + vLayer * .45), uCT * (.35 - vLayer * .2));
          vec2 p = vCW.xz + dr;
          float n, billow;
          if (uLvDist > .5) {   // [4 Dec] the baked octaves (lv-cloud: R 7, G 19, B 61, A 41 cells over 2048 m): one read, the layers offset in the tile
            vec4 c = texture2D(uLvCloud, p / 2048. + vec2(vLayer * .317, vLayer * .531));
            n = c.r * .5 + c.g * .3 + c.b * .2; billow = c.a;
          } else {
            n = vn3(vec3(p * .0035, vLayer * 3.1)) * .5 + vn3(vec3(p * .0095, vLayer * 5.7 + uCT * .004)) * .3 + vn3(vec3(p * .03, vLayer)) * .2;
            billow = vn3(vec3(p * .02, vLayer * 2.3 + uCT * .01));
          }
          lvCloudDens = smoothstep(.3 + vLayer * .04, .74, n + (billow - .5) * .12);   // ([pass 4] a wider ramp: the narrow one gave hard-edged strips seen at a grazing angle)
          diffuseColor.rgb *= .8 + .25 * lvCloudDens + .1 * billow;
          diffuseColor.a = vFade * lvCloudDens * (.9 - vLayer * .12);
          if (uFadeOn > .5) { vec4 fm = texture2D(uFade, (vCW.xz - uFadeBox.xy) / uFadeBox.zw); diffuseColor.a *= vLayer < .5 ? fm.r : vLayer < 1.5 ? fm.g : fm.b; }   // (the soft fade round the pillars' feet and over the ground, per sheet)
          // ([8 Dec] user: "a horizontal line flashing in and out … just above the mountain") far off and seen edge-on, a
          // sheet is a line under a pixel wide that comes and goes: it fades out as the view grazes it, past ~1.5 km (near
          // by — riding through it on the Sky Bridges — it stays as it was)
          { vec3 cv = vCW - cameraPosition; float cd = length(cv); diffuseColor.a *= mix(1., smoothstep(.015, .07, abs(cv.y) / max(cd, 1.)), smoothstep(1500., 4000., cd)); }
        }`)
        .replace(anchor('#include <lights_fragment_end>'), `#include <lights_fragment_end>
        #if NUM_DIR_LIGHTS > 0
        { // wrap lighting: the sun's colour through the cloud's top (warm when the sun is low), not only N·L
          vec3 Ld = directionalLights[0].direction; float w = .55 + .45 * dot(normal, Ld);
          reflectedLight.indirectDiffuse += directionalLights[0].color * diffuseColor.rgb * .3 * w;
          reflectedLight.directSpecular *= 0.;
        }
        #endif`);
    };
    m.customProgramCacheKey = () => 'lv-cloudsea-5';
    const mesh = new THREE.Mesh(g, m); mesh.name = 'Mer de Nuages'; mesh.renderOrder = 3; mesh.castShadow = false; mesh.receiveShadow = false;
    meshes.push(mesh); host.own?.(g); host.own?.(m);
    tally('cloud sea (own mesh)', idx.length / 3);
  }

  // ------------------------------------------------------------------------------------------- the Wall
  /** Seven-segment digits (the hairpin number) on a sign's face: origin o, right r, out f (unit vectors). */
  const SEG = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg' };
  function digits(n, o, r, f) {
    const str = String(n), w = .26, h = .46, st = .065, gap = .1, total = str.length * w + (str.length - 1) * gap;
    S.color('#1f4e9c');
    [...str].forEach((ch, k) => {
      const cx = -total / 2 + k * (w + gap) + w / 2;
      const segs = { a: [0, h / 2, w, st], g: [0, 0, w, st], d: [0, -h / 2, w, st], f: [-w / 2, h / 4, st, h / 2], b: [w / 2, h / 4, st, h / 2], e: [-w / 2, -h / 4, st, h / 2], c: [w / 2, -h / 4, st, h / 2] };
      for (const sg of SEG[ch]) {
        const [u, v, sw, sh] = segs[sg];
        const p = o.clone().addScaledVector(r, cx + u).add(V(0, v, 0)).addScaledVector(f, .02);
        S.beam(p.clone().addScaledVector(r, -sw / 2), p.clone().addScaledVector(r, sw / 2), sh, .03, f);
      }
    });
  }

  function lvWall(l) {
    const s0 = sCount();
    const half = 4.25;
    const crowdList = [];
    for (const pin of l.pins || []) {
      const c = loc(pin.c), rr = pin.r, sd = pin.side;
      // the retaining wall round the outside: dry stone, from below the ground up to a parapet 0.7 m over the road
      const Rw = rr + half + 1.9, n = 22;
      let prev = null;
      for (let k = 0; k <= n; k++) {
        const t = -.15 * Math.PI + (1.3 * Math.PI) * k / n;
        const ux = sd * Math.sin(t), uz = -Math.cos(t);
        const x = c.x + ux * Rw, z = c.z + uz * Rw;
        const w = wayAt(c.x + ux * rr, c.z + uz * rr, 30), road = w ? w.y : H(c.x + ux * rr, c.z + uz * rr);
        const cur = { x, z, top: road + .75, bot: Math.min(H(x, z), road) - 1.2 };
        if (prev && wayDist((x + prev.x) / 2, (z + prev.z) / 2, 6) >= 1.5) {
          const mx = (x + prev.x) / 2, mz = (z + prev.z) / 2, len = Math.hypot(x - prev.x, z - prev.z) + .25, top = Math.max(cur.top, prev.top), bot = Math.min(cur.bot, prev.bot);
          const yw = Math.atan2(x - prev.x, z - prev.z);
          // dry stone in courses of uneven shade (each course a little set back: the batter), a rough coping
          setTrim(S, 'lichen');   // (the shared granite, lichened: the Wall's retaining walls, as the hill fort's and the coast's)
          // ([cdb polish 2, 12 Dec] review item 22, "the long blank grey concrete wall at the top of the Wall": its courses were
          //  one block a segment, 0.9–1.6 m tall and the whole segment long — slabs. Now dry stone: courses of 0.4–0.7 m, each
          //  laid in stones 0.9–2.1 m long with broken joints, each its own shade and a few centimetres in or out of the face)
          const ax = Math.sin(yw), az = Math.cos(yw);
          // ([cdb polish 2, owner: memory] a stone's two faces — toward the road and the drop — its top on the top course and its
          //  ends at a segment's ends; a whole box a stone (its hidden top, bottom and ends: 24 corners, 6 here) had cost ~13 MB)
          const stone = (x, y, z, w, h, l, yaw, topC, end0, end1) => {
            const c = Math.cos(yaw), s_ = Math.sin(yaw), P = (dx, dy, dz) => new THREE.Vector3(x + dx * c + dz * s_, y + dy, z - dx * s_ + dz * c);
            const v = [P(-w / 2, 0, -l / 2), P(w / 2, 0, -l / 2), P(w / 2, 0, l / 2), P(-w / 2, 0, l / 2), P(-w / 2, h, -l / 2), P(w / 2, h, -l / 2), P(w / 2, h, l / 2), P(-w / 2, h, l / 2)];
            S.quad(v[1], v[5], v[6], v[2]); S.quad(v[3], v[7], v[4], v[0]);
            if (topC) S.quad(v[4], v[7], v[6], v[5]);
            if (end0) S.quad(v[0], v[4], v[5], v[1]);
            if (end1) S.quad(v[2], v[6], v[7], v[3]);
          };
          for (let y = bot, q = 0; y < top - .05; q++) {
            const hh = Math.min(top - y, Math.max(.4 + hash(k * 3 + q + pin.n) * .3, (top - bot) / 14)), wq = .95 - Math.min(.25, (y - bot) * .02);
            for (let u = -len / 2 + (q % 2 ? .45 : 0) * hash(q * 7 + k), b = 0; u < len / 2 - .05; b++) {
              const sl = Math.min(len / 2 - u, .9 + hash(k * 11.7 + q * 3.1 + b * 1.9 + pin.n) * 1.2), uc = u + sl / 2, sh = hash(k * 5.3 + q * 1.7 + b * 2.3 + pin.n * 2.1);
              S.color(new THREE.Color(STONE).lerp(new THREE.Color(STONE_D), sh).multiplyScalar(.86 + .2 * hash(q + k + b * 4.1)));
              stone(mx + ax * uc, y, mz + az * uc, wq + (hash(b * 3.7 + q) - .5) * .06, hh, Math.max(.2, sl - .03), yw, y + hh >= top - .05, b === 0, u + sl >= len / 2 - .05);
              u += sl;
            }
            y += hh;
          }
          setTrim(S, 'granite'); S.color('#7f786d'); S.box(mx, top, mz, 1.1, .22, len, yw);   // (the coping)
        }
        prev = cur;
      }
      // the sign at the hairpin's entry, on the inside verge, facing the rider coming up the leg
      setTrim(S, null);
      {
        const t = .1 * Math.PI, Ri = rr - half - 2.3, ux = sd * Math.sin(t), uz = -Math.cos(t);
        const x = c.x + ux * Ri, z = c.z + uz * Ri;
        if (wayDist(x, z, 4) >= 1.5) {
          const fx = -sd, fz = 0, yaw = Math.atan2(fx, fz), g = H(x, z);
          if (!putKit('lv_sign', x, g, z, yaw)) { S.color('#8c9196'); S.box(x, g, z, .1, 2.2, .1); S.color('#f2f2ee'); S.box(x, g + 1.3, z, 1.4, .95, .06, yaw); }
          const rgt = V(Math.cos(yaw), 0, -Math.sin(yaw)), out = V(Math.sin(yaw), 0, Math.cos(yaw));
          digits(pin.n, V(x, g + 1.66, z).addScaledVector(out, .125), rgt, out);
        }
      }
      // the crowd on the top three hairpins: two rows on the inside of the bend, facing the road
      if (pin.n <= 3) {
        const rand = rng(pin.n * 101);
        for (let row = 0; row < 2; row++) for (let k = 0; k < 16; k++) {
          const t = (.06 + .88 * k / 15) * Math.PI + (rand() - .5) * .05, Ri = rr - half - 1.7 - row * 1.1 - rand() * .3, ux = sd * Math.sin(t), uz = -Math.cos(t);
          const x = c.x + ux * Ri, z = c.z + uz * Ri;
          if (rand() < .18 || wayDist(x, z, 4) < 1.5) continue;
          const clip = [CLIP.cheer, CLIP.wave, CLIP.clap, CLIP.cheer, CLIP.photo, CLIP.idle][Math.floor(rand() * 6)];
          crowdList.push({ look: randomLook(rand, { kids: .1 }), x, y: H(x, z), z, yaw: Math.atan2(ux, uz) + (rand() - .5) * .6, clip: clip ?? CLIP.idle, phase: rand() });
        }
      }
    }
    if (crowdList.length && host.uniforms?.uTime) {
      try {
        const fm = figureMaterial(host.uniforms.uTime); host.own?.(fm);
        const im = staticCrowdMesh(crowdList, fm, 'People · Le Mur crowd', 'lo'); im.castShadow = false; host.own?.(im.geometry); meshes.push(im);
        tally('wall crowd (figures)', crowdList.length);
      } catch (err) { console.warn(`Long Valley crowd: ${err.message}`); }
    }
    // the KOM banner across the road at the top
    if (l.kom) {
      const q = loc(l.kom), w = wayAt(q.x, q.z, 40);
      if (w) {
        const yaw = yawAlong(w.dx, w.dz);
        if (!putKit('lv_kom', w.x, w.y, w.z, yaw)) { S.color('#f4f2ee'); S.box(w.x, w.y + 5.4, w.z, 13, 1.6, .1, Math.atan2(-w.dz, w.dx)); }
      }
    }
    tally('wall (S)', sCount() - s0);
    if (l.fall) waterfall(l);
  }

  /** The waterfall: a rock step on the plateau's lip, the free fall off it, then the cascades down to the lake. */
  function waterfall(l) {
    const P = l.fall.map(loc);
    const lip = loc(l.lip);
    // the rock step: granite, its top level with the plateau behind, its face to the north (downhill)
    const R = new RockBuilder();
    const gl = H(lip.x, lip.z), gTop = H(P[0].x, P[0].z);
    const drop = Math.max(12, gTop + 3 - gl);   // (its top a little over the plateau behind: the sill the water leaves)
    const tmp = new THREE.Color();
    // (wide across the stream — x — and thin along it: its north face is the fall's)
    R.lathe(lip.x, gl, lip.z, [[30, -4], [27, drop * .2], [24, drop * .6], [22, drop * .95], [17, drop + 1], [6, drop + 1.8]], 30, {
      seed: 77, rough: .45, freq: .08, ground: H, sink: 3, rOf: (a) => (Math.abs(Math.cos(a)) * .6 + .55) * (1 + .08 * Math.sin(a * 5)),
      colorAt: (t, y) => tmp.copy(GRANITE).lerp(C('#6f6b64'), .5 + .5 * Math.sin(y * .7)).lerp(MOSS, Math.max(0, .4 - t) * .8).clone(),
    });
    keepOut(lip.x, lip.z, 34);
    const rock = R.mesh(redRockMaterial(), 'Le Mur waterfall rock'); if (rock) { meshes.push(rock); tally('waterfall rock', R.tris); }
    // the water: a ribbon (u across, v metres along)
    const pos = [], uv = [], idx = [], al = [];
    let vAcc = 0, n = 0;
    const strip = (list) => {
      const first = n;
      for (let i = 0; i < list.length; i++) {
        const p = list[i], q = list[Math.min(i + 1, list.length - 1)], o = list[Math.max(i - 1, 0)];
        let dx = q.x - o.x, dz = q.z - o.z; const ln = Math.hypot(dx, dz) || 1; dx /= ln; dz /= ln;
        if (i) vAcc += Math.hypot(p.x - list[i - 1].x, p.y - list[i - 1].y, p.z - list[i - 1].z);
        for (const s of [-1, 1]) { pos.push(p.x - dz * s * p.w / 2, p.y, p.z + dx * s * p.w / 2); uv.push((s + 1) / 2, vAcc); al.push(p.a ?? 1); n++; }
        if (i) { const a = first + 2 * (i - 1); idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
      }
    };
    const yTop = gl + drop + 1.25;
    // the stream across the plateau from its spring onto the rock's top (−z is north, downstream)
    const up = [], ex = lip.x, ez = lip.z - 8;
    for (let k = 0; k <= 14; k++) { const t = k / 14, x = P[0].x + (ex - P[0].x) * t, z = P[0].z + (ez - P[0].z) * t; up.push({ x, z, y: Math.abs(z - lip.z) < 12 ? Math.max(yTop, H(x, z) + .35) : H(x, z) + .35, w: 4 + t, a: Math.min(1, t * 4) }); }
    // the fall: off the sill, out and down the north face (accelerating), to the plunge
    const fallS = [];
    for (let k = 0; k <= 12; k++) { const t = k / 12, z = lip.z - 9 - 11 * Math.pow(t, .6), x = lip.x, gb = H(x, lip.z - 20) + .4; fallS.push({ x, z, y: yTop - (yTop - gb) * Math.pow(t, 1.6), w: 6 + 5 * t }); }
    const face = fallS[fallS.length - 1];
    // the cascades: the line on down to the lake, every 10 m on the ground
    const cas = [];
    const line = [face, ...P.slice(2)];
    for (let i = 0; i + 1 < line.length; i++) {
      const a = line[i], b = line[i + 1], d = Math.hypot(b.x - a.x, b.z - a.z), m = Math.max(1, Math.round(d / 10));
      for (let k = 0; k < m; k++) { const t = k / m, x = a.x + (b.x - a.x) * t, z = a.z + (b.z - a.z) * t; cas.push({ x, z, y: H(x, z) + .35, w: 6 + 2 * Math.sin(i + k * .7), a: 1 }); }
    }
    const last = line[line.length - 1]; cas.push({ x: last.x, z: last.z, y: H(last.x, last.z) + .35, w: 9, a: 0 });
    strip(up); strip(fallS); strip(cas);
    for (const p of [...up, ...cas]) keepOut(p.x, p.z, 6);
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('aA', new THREE.Float32BufferAttribute(al, 1));
    g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere();
    const m = new THREE.MeshStandardMaterial({ color: '#e6eef0', roughness: .25, metalness: 0, transparent: true, depthWrite: false, side: THREE.DoubleSide });
    m.onBeforeCompile = (sh) => {
      sh.uniforms.uWT = uT;
      sh.vertexShader = sh.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute float aA; varying float vA; varying vec2 vWUv;')
        .replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvA = aA; vWUv = uv;');
      sh.fragmentShader = sh.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nuniform float uWT; varying float vA; varying vec2 vWUv;\n${HASH_GLSL}`)
        .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        {
          float v = vWUv.y, u = vWUv.x;
          float st = vn2(vec2(u * 9., v * .12 - uWT * 1.6)) * .6 + vn2(vec2(u * 23., v * .4 - uWT * 3.1)) * .4;
          float edge = smoothstep(0., .22, u) * smoothstep(1., .78, u);
          diffuseColor.rgb = mix(vec3(.55, .66, .7), vec3(.97), smoothstep(.35, .75, st));
          diffuseColor.a = vA * edge * (.55 + .4 * st);
        }`);
    };
    m.customProgramCacheKey = () => 'lv-waterfall-1';
    const mesh = new THREE.Mesh(g, m); mesh.name = 'Le Mur waterfall'; mesh.renderOrder = 2;
    meshes.push(mesh); host.own?.(g); host.own?.(m);
    tally('waterfall (own mesh)', idx.length / 3);
    // spray at the plunge: a few pale lumps
    S.color('#e9eff0'); for (let k = 0; k < 6; k++) { const a = k / 6 * TAU, x = face.x + Math.cos(a) * 4, z = face.z + Math.sin(a) * 3; S.cylinder(x, H(x, z) - .5, z, 2.2, 1.6, 7, .6); }
  }

  // ------------------------------------------------------------------------------------------- the viaduct
  function lvViaduct(l) {
    const run = runNear(loc(l.bridge.c), 200);
    if (!run) { console.warn('Long Valley viaduct: no bridge run near'); return; }
    const s0 = sCount();
    const pts = run.pts, cum = cumOf(pts), len = cum[cum.length - 1], half = run.half;
    const Wv = half + 1.0;          // the spandrel faces
    const nSpan = Math.max(3, Math.round((len - 16) / 30)), span = (len - 16) / nSpan;
    const piers = []; for (let k = 0; k <= nSpan; k++) piers.push(8 + k * span);
    const R = span / 2 - 2.2;        // the arches' radius (the piers 4.4 m thick at the spring)
    const groundAt = (p, nx, nz) => Math.min(H(p.x, p.z), H(p.x + nx * Wv, p.z + nz * Wv), H(p.x - nx * Wv, p.z - nz * Wv));
    // the piers: tapering, battered, from the gorge floor to the arches' spring
    setTrim(S, 'ashlar');   // (the viaduct's masonry: the sheet's ashlar courses — the gorge's own stone)
    const springOf = (p) => p.y - 1.4 - R;
    for (const s of piers) {
      const p = along(pts, cum, s), nx = -p.dz, nz = p.dx, g = groundAt(p, nx, nz) - 2, top = springOf(p);
      if (top - g < 2) continue;
      const hgt = top - g;
      taperBox(p, nx, nz, g, top, 4.4 + hgt * .05, Wv * 2 + hgt * .08, 4.4, Wv * 2, STONE);
      S.color(STONE_D); S.box(p.x, top - .5, p.z, Wv * 2 + .5, .5, 4.9, Math.atan2(p.dx, p.dz));   // (the impost band)
      p.g = g;
    }
    // the arches (top tier) and, where the piers are tall, a tier of relieving arches half-way down
    for (let k = 0; k < nSpan; k++) {
      const sa = piers[k] + 2.2, sb = piers[k + 1] - 2.2;
      arch(pts, cum, sa, sb, (p) => springOf(p), (p) => p.y - .4, Wv, STONE);
      const pa = along(pts, cum, piers[k]), pb = along(pts, cum, piers[k + 1]);
      const ga = groundAt(pa, -pa.dz, pa.dx), gb = groundAt(pb, -pb.dz, pb.dx), yt = (springOf(pa) + Math.max(ga, gb)) / 2;
      if (springOf(pa) - Math.max(ga, gb) > 50 && k > 0 && k < nSpan - 1) {
        const rr = (sb - sa) / 2;
        arch(pts, cum, sa + 1, sb - 1, () => yt - rr, () => yt + 3, Wv - .6, STONE_D);
      }
    }
    // ([cdb polish, 11 Dec, bridges review item 2] the spandrel over each pier: both faces from the impost up to the deck,
    //  across the pier's 4.4 m — between the arches' faces the slot over every pier had been open to the sky)
    S.color(STONE);
    for (const sp of piers) {
      const A = along(pts, cum, Math.max(0, sp - 2.25)), B = along(pts, cum, Math.min(len, sp + 2.25));
      for (const sd of [-1, 1]) {
        const off = (q, y) => V(q.x - q.dz * sd * Wv, y, q.z + q.dx * sd * Wv);
        const ya = springOf(A) - .5, yb = springOf(B) - .5;
        if (sd > 0) S.quad(off(A, ya), off(B, yb), off(B, B.y - .4), off(A, A.y - .4)); else S.quad(off(B, yb), off(A, ya), off(A, A.y - .4), off(B, B.y - .4));
      }
      // its top between the faces, under the deck (no light through the joint)
      const a1 = V(A.x + A.dz * Wv, A.y - .4, A.z - A.dx * Wv), a2 = V(A.x - A.dz * Wv, A.y - .4, A.z + A.dx * Wv), b1 = V(B.x + B.dz * Wv, B.y - .4, B.z - B.dx * Wv), b2 = V(B.x - B.dz * Wv, B.y - .4, B.z + B.dx * Wv);
      S.quad(a1, b1, b2, a2);
    }
    // the deck's edge: a cornice and the parapets (the world's own slab and parapets are switched off here)
    setTrim(S, 'granite');
    for (let s = 0; s < len - .5; s += 5) {
      const p = along(pts, cum, s), q = along(pts, cum, Math.min(len, s + 5)), nx = -p.dz, nz = p.dx;
      for (const sd of [-1, 1]) {
        S.color(STONE_D); S.beam(V(p.x + nx * sd * (Wv - .1), p.y - .6, p.z + nz * sd * (Wv - .1)), V(q.x + nx * sd * (Wv - .1), q.y - .6, q.z + nz * sd * (Wv - .1)), .8, .45);
        S.color(STONE); S.beam(V(p.x + nx * sd * (half + .75), p.y + .45, p.z + nz * sd * (half + .75)), V(q.x + nx * sd * (half + .75), q.y + .45, q.z + nz * sd * (half + .75)), .5, 1.05);
      }
      S.color('#77706a'); S.beam(V(p.x, p.y - .45, p.z), V(q.x, q.y - .45, q.z), 2 * half + .4, .6);
    }
    // ([cdb polish, bridges review item 10] the parapets' and cornices' ends closed: a pier post at each end, not an open tube)
    for (const s2 of [0, len]) {
      const p = along(pts, cum, s2), nx = -p.dz, nz = p.dx;
      for (const sd of [-1, 1]) { S.color(STONE_D); S.box(p.x + nx * sd * (half + .8), p.y - 1.05, p.z + nz * sd * (half + .8), .8, 2.75, .8, Math.atan2(p.dx, p.dz)); }
    }
    setTrim(S, null);
    tally('viaduct (S)', sCount() - s0);
  }

  /** A tapering pier: along the deck `a`, across `b` at the foot (a0, b0) and the top (a1, b1). */
  function taperBox(p, nx, nz, y0, y1, a0, b0, a1, b1, color) {
    const c = (u, v, y) => V(p.x + p.dx * u + nx * v, y, p.z + p.dz * u + nz * v);
    const lo = [c(-a0 / 2, -b0 / 2, y0), c(a0 / 2, -b0 / 2, y0), c(a0 / 2, b0 / 2, y0), c(-a0 / 2, b0 / 2, y0)];
    const hi = [c(-a1 / 2, -b1 / 2, y1), c(a1 / 2, -b1 / 2, y1), c(a1 / 2, b1 / 2, y1), c(-a1 / 2, b1 / 2, y1)];
    S.color(color);
    for (let k = 0; k < 4; k++) { const k2 = (k + 1) % 4; S.quad(lo[k], lo[k2], hi[k2], hi[k]); }
  }

  /** A round arch between arc lengths sa..sb: its faces (from the intrados up to top(p)) at ±w, and its soffit. */
  function arch(pts, cum, sa, sb, spring, top, w, color) {
    const n = 14, rr = (sb - sa) / 2;
    const P = [];
    for (let k = 0; k <= n; k++) {
      const th = Math.PI * k / n, s = sa + rr * (1 - Math.cos(th)), p = along(pts, cum, s);
      P.push({ p, yi: spring(p) + Math.sin(th) * rr, yt: top(p) });
    }
    S.color(color);
    for (let k = 0; k < n; k++) {
      const A = P[k], B = P[k + 1];
      for (const sd of [-1, 1]) {
        const off = (q, y) => V(q.p.x - q.p.dz * sd * w, y, q.p.z + q.p.dx * sd * w);
        if (sd > 0) S.quad(off(A, A.yi), off(B, B.yi), off(B, B.yt), off(A, A.yt)); else S.quad(off(B, B.yi), off(A, A.yi), off(A, A.yt), off(B, B.yt));
      }
      const a1 = V(A.p.x + A.p.dz * w, A.yi, A.p.z - A.p.dx * w), a2 = V(A.p.x - A.p.dz * w, A.yi, A.p.z + A.p.dx * w);
      const b1 = V(B.p.x + B.p.dz * w, B.yi, B.p.z - B.p.dx * w), b2 = V(B.p.x - B.p.dz * w, B.yi, B.p.z + B.p.dx * w);
      S.quad(a1, a2, b2, b1);   // (the soffit, facing down)
    }
  }

  // ------------------------------------------------------------------------------------------- the vineyards
  function lvVineyards(l) {
    const s0 = sCount();
    for (const pl of l.plots || []) {
      const c = loc(pl.c), g0 = H(c.x, c.z);
      if (L.poolAt && L.poolAt(c.x, c.z) > g0) continue;
      const gx = (H(c.x + 8, c.z) - H(c.x - 8, c.z)) / 16, gz = (H(c.x, c.z + 8) - H(c.x, c.z - 8)) / 16, sl = Math.hypot(gx, gz);
      if (sl < .04 || sl > .7) continue;
      const dx = -gx / sl, dz = -gz / sl;      // downhill
      const tx = -dz, tz = dx;                 // along the contour
      const yawT = Math.atan2(tx, tz);
      const rand = rng(pl.seed * 13 + 5);
      const segL = 8, nSeg = Math.max(2, Math.round(pl.w / segL));
      keepOut(c.x, c.z, Math.max(pl.w, pl.d) * .55);
      for (let v = -pl.d / 2; v <= pl.d / 2; v += 2.6) {
        const wall = Math.abs((v + pl.d / 2) % 7.8) < 1.3;   // a terrace wall every third row
        const k0 = Math.floor(hash(pl.seed * 7 + v) * 2.2), k1 = nSeg - Math.floor(hash(pl.seed * 3 + v * 1.3) * 2.2);   // (ragged ends: the plots follow the land, not a ruler)
        for (let k = k0; k < k1; k++) {
          const u = -pl.w / 2 + (k + .5) * segL;
          const x = c.x + tx * u + dx * v, z = c.z + tz * u + dz * v;
          if (wayDist(x, z, 8) < 1.5 + segL / 2) continue;
          const g = H(x, z);
          if (L.poolAt && L.poolAt(x, z) > g - .2) continue;
          // ([2 Dec, QC floating] an 8 m row along a contour that isn't level: its foot at the lowest of its middle and
          //  ends, its top where it was)
          const h = segL / 2, Hl = (x, z) => Math.min(H(x, z), L.terrainAt?.(x, z) ?? 1e9), gm = Math.min(Hl(x, z), Hl(x + tx * h, z + tz * h), Hl(x - tx * h, z - tz * h), Hl(x + tx * h * .5, z + tz * h * .5), Hl(x - tx * h * .5, z - tz * h * .5)) - .3, dg = g - gm;   /* (and the bare terrain's height: on these slopes the surface's own sample can sit 0.7 m over the drawn ground) */
          setTrim(S, wall ? 'lichen' : null);
          if (wall) { S.color(hash(k + v) > .5 ? STONE : '#988f80'); S.box(x, gm - .6, z, .6, 1.7 + sl * 1.5 + dg, segL + .1, yawT); }
          else { S.color(new THREE.Color('#3b5a2b').offsetHSL((rand() - .5) * .03, 0, (rand() - .5) * .05)); S.box(x, gm - .15, z, .6, 1.35 + dg, segL + .05, yawT); }
        }
      }
    }
    setTrim(S, null);
    tally('vineyards (S)', sCount() - s0);
  }

  // ------------------------------------------------------------------------------------------- the fort
  function lvFort(l) {
    const c0 = loc(l.center), sc = .7;
    // its knoll: the highest ground near the placement that the descent can see (the terrain is still moving: chosen
    // at run time) — ray-marched from a few points of the road below
    const eyes = [];
    for (const e of L.edges || []) for (let i = 0; i < e.x.length; i += 6) { const d = Math.hypot(e.x[i] - c0.x, e.z[i] - c0.z); if (d > 200 && d < 750 && e.ele[i] < H(c0.x, c0.z)) eyes.push({ x: e.x[i], z: e.z[i], y: e.ele[i] + 1.6 }); }
    const pick = eyes.filter((_, k) => k % Math.max(1, Math.floor(eyes.length / 8)) === 0).slice(0, 8);
    let best = null;
    for (let dx = -350; dx <= 350; dx += 25) for (let dz = -350; dz <= 350; dz += 25) {
      const x = c0.x + dx, z = c0.z + dz; if (Math.hypot(dx, dz) > 350 || wayDist(x, z, 70) < 60) continue;
      const g = H(x, z); let vis = 0;
      for (const ey of pick) {
        let ok = true;
        for (let k = 1; k < 24 && ok; k++) { const t = k / 24, px = ey.x + (x - ey.x) * t, pz = ey.z + (z - ey.z) * t, py = ey.y + (g + 8 - ey.y) * t; if (H(px, pz) > py - .5) ok = false; }
        if (ok) vis++;
      }
      const sc2 = vis * 40 + g - Math.hypot(dx, dz) * .05;
      if (!best || sc2 > best.s) best = { s: sc2, x, z };
    }
    const c = best ? { x: best.x, z: best.z } : c0;
    let gmin = H(c.x, c.z);
    const ring = [[-26, -16], [18, -20], [28, 4], [6, 22], [-24, 14]];   // (the kit's curtain, Blender x, y)
    for (const [bx, by] of ring) gmin = Math.min(gmin, H(c.x + bx * sc, c.z - by * sc));
    const base = (H(c.x, c.z) + gmin) / 2;
    const s0 = sCount();
    putKit('lv_fort', c.x, base, c.z, .4, sc);
    // the platform: a battered stone footing wherever the knoll falls away under the walls
    const yaw = .4, co = Math.cos(yaw), si = Math.sin(yaw);
    for (let i = 0; i < ring.length; i++) {
      const [ax, ay] = ring[i], [bx, by] = ring[(i + 1) % ring.length];
      for (let t = 0; t < 1; t += .1) {
        const lx = (ax + (bx - ax) * t) * sc, lz = -(ay + (by - ay) * t) * sc;
        const x = c.x + lx * co + lz * si, z = c.z - lx * si + lz * co, g = H(x, z);
        if (g < base - 1) { setTrim(S, 'lichen'); S.color(STONE_D); S.box(x, g - 1, z, 3.4, base - g + .4, 3.4, -yaw); }
      }
    }
    setTrim(S, null);
    keepOut(c.x, c.z, 34);
    tally('fort (S)', sCount() - s0);
  }

  const models = {
    lv_pillars(l) { lvPillars(l); },
    lv_skybridges(l) { lvSkybridges(l); },
    lv_cloudsea(l) { lvCloudsea(l); },
    lv_wall(l) { lvWall(l); },
    lv_viaduct(l) { lvViaduct(l); },
    lv_vineyards(l) { lvVineyards(l); },
    lv_fort(l) { lvFort(l); },
  };

  return {
    models,
    stats,
    finish() {
      try { buildClouds(); } catch (err) { console.warn(`Long Valley cloud sea: ${err.message}`); }
      for (const m of meshes) host.group.add(m);
      globalThis.__lvHighStats = stats;   // (the triangle tally per asset: QC and snapshots read it)
    },
    tick(time) { uT.value = time; refreshPillars(); },
    refresh(camera) { refreshPillars(camera); },
    setTier(key) { if (pil) { pil.reach = PIL_REACH[key] || PIL_REACH.balanced; pil.key = ''; } },
    setNight() {},
  };
}
