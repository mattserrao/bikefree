// Long Valley — THE NORTH SHORE DESERT (9 Dec 2026; see index.js), placed by tools/longvalley/placements/desert.py
// (Project doc claude/long-valley-desert-plan.md; user: "desert dunes collapsing into the sea, winding trails around the
// dunes, ancient ruins poking out of the sands here and there, winds towards an oasis … a marquee update"):
//
//   lv_desert   · the red mesas (banded sandstone on their talus) and the Falaise des Tombeaux, its foot low, with the
//                 Nabataean tombs cut in its west face — two great two-storey façades (columns, pediments, the tholos
//                 and its urn), smaller ones with crow-stepped tops or a plain frame, each door a dark hollow
//               · the Cité des Sables: the colonnade along the Voie des Colonnes (whole columns with their architrave,
//                 broken shafts, gaps where they fell), the arch over the way, the theatre's half-buried tiers, a
//                 temple's podium and its last columns, fallen drums, a broken statue
//               · the Temple d'Ammara on the oasis's pool: podium, steps down to the circuit, peristyle, pediment, the
//                 cella, two obelisks before it (a third out under the cliffs); torches after dark
//               · the colossal head half buried by the Piste des Caravanes
//               · the palms round the pool (the palm house's model, instanced), the caravans' tents and their camels —
//                 standing and kneeling (user: "standing only") at the camp and resting beside the trails
//               · the shipwreck on the beach, a boardwalk over the soft sand on the Piste
//               · sand blowing off the crests near the trails (one draw of points streaming downwind)
//               · sea fog: banks over the water along the coast and patches drifting in over Route des Dunes (user:
//                 "drifts over the coast road")
//               · race day at the Montée de l'Oasis's finish (user: "climb finish"): banners at 3 and 2 km, the flamme
//                 rouge, flags up the climb, barriers and the crowd for the last 400 m, the line before the temple
//   (the hoodoos, the arches and the spires round the col are Out West's: outwest-landmarks.js ow_hoodoos, ow_arches,
//    ow_buttes; the sand and the banded rock on the ground are the ground shader's: materials/graph-ground.js SANDS,
//    profile.desertShore)
//
// Heights are read at run time (L.heightAt); the built pieces go into the landmarks' solid builder (ctx.S), the rock
// into its own mesh in the shared red-rock material.
import * as THREE from '../../../../../vendor/three.js';
import { HASH_GLSL } from '../../materials/glsl-noise.js';
import { RockBuilder, redRockMaterial, ROCK } from '../../landscape/redrock.js';
import { setTrim } from '../../materials/lv-trim.js';
import { randomSequence } from '../../core/random.js';
import { V, makeFrame } from '../../city/hero-geom.js';
import { plantModels } from '../../structures/glasshouse.js';
import { litMaterial } from '../../materials/lit.js';
import { MeshBuilder, splitGeometryByCell, packGeometry } from '../../core/mesh-builder.js';
import { releaseAfterUpload } from '../../core/release.js';   // ([10 Dec, memory pass] the cells are rebuilt from the spec on each load: their CPU copy goes once uploaded)
import { projectTrimUVs } from '../../materials/lv-trim.js';
import { loadKits } from '../../city/kit-loader.js';

const TAU = Math.PI * 2;
const hash = (k) => { const s = Math.sin(k * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); };
const C = (hex) => new THREE.Color(hex);
const STONE = ['#cfae80', '#c7a375', '#d8b98d', '#bf9a6c'];   // (the ruins' sandstone, sun-bleached)
const ROSE = ['#c98466', '#bf785b', '#d19374', '#b56e52'];    // (the tombs' rose rock, cut)
const DESERT_ROADS = /^(Route des Dunes|Voie des Colonnes|Piste des Caravanes|Montée des Sables|Circuit de l'Oasis)/;
const PIECE_M = 200, CROWD_LO_M = 130, CROWD_FAR_M = 1600;   // ([10 Dec] full figures to 130 m, as Kerbrume's)
const FLAG_COLS = [['#c8102e', '#ffffff'], ['#1b2a4a', '#f2c12e'], ['#e8752a', '#1d1d1f'], ['#ffffff', '#2a6fb0']];

/** Sand streaming off the dunes' crests: each point drifts downwind from its crest over its life, sinking a little,
 *  growing and fading. aSeed: x phase, y life (s), z run (m), w size (m); aWind: the wind's unit vector (x, z). */
function sandMaterial(uTime, wind) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, fog: true,
    uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uTime, uWind: { value: new THREE.Vector2(wind.x, wind.z) }, uCol: { value: new THREE.Color('#e3c79a') } },
    vertexShader: /* glsl */`
      attribute vec4 aSeed; uniform float uTime; uniform vec2 uWind; varying float vA; varying float vS;
      #include <fog_pars_vertex>
      #include <logdepthbuf_pars_vertex>
      void main() {
        float t = fract(uTime / aSeed.y + aSeed.x);
        float gust = .75 + .25 * sin(uTime * .31 + aSeed.x * 20.);
        vec3 p = position + vec3(uWind.x, 0., uWind.y) * t * aSeed.z * gust + vec3(0., -t * 1.4 + sin(t * 3.1416) * 1.1, 0.);
        p.xz += vec2(-uWind.y, uWind.x) * sin(aSeed.x * 50. + t * 4.) * 1.4;
        vec4 mvPosition = modelViewMatrix * vec4(p, 1.);
        gl_Position = projectionMatrix * mvPosition;
        #include <logdepthbuf_vertex>
        float d = -mvPosition.z;
        gl_PointSize = aSeed.w * (.6 + 1.8 * t) * 600. / max(d, 1.);
        vA = smoothstep(0., .15, t) * (1. - smoothstep(.4, 1., t)) * .42 * (1. - smoothstep(380., 650., d)); vS = aSeed.x;
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      uniform vec3 uCol; varying float vA; varying float vS;
      #include <fog_pars_fragment>
      #include <logdepthbuf_pars_fragment>
      void main() {
        #include <logdepthbuf_fragment>
        vec2 q = gl_PointCoord * 2. - 1.; float r = dot(q, q); if (r > 1.) discard;
        float a = vA * (1. - r) * (1. - r) * (.7 + .3 * sin(q.x * 6. + vS * 30.));
        gl_FragColor = vec4(uCol * (.92 + .08 * q.y), a);
        #include <fog_fragment>
      }`,
  });
}

/** Sea fog: a soft sheet at a height, its edges and holes by noise drifting in from the sea; the thicker the lower. */
/** ([10 Dec, desert pass 3] the camp fire's smoke) Points rising from the fire, drifting downwind, growing and fading. */
function smokeMaterial(uTime, wind) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, fog: true,
    uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uTime, uWind: { value: new THREE.Vector2(wind.x, wind.z) } },
    vertexShader: /* glsl */`
      attribute vec2 aSeed; uniform float uTime; uniform vec2 uWind; varying float vA;
      #include <fog_pars_vertex>
      #include <logdepthbuf_pars_vertex>
      void main() {
        float t = fract(uTime / 9. + aSeed.x);
        vec3 p = position + vec3(uWind.x * t * 9., t * 14. + sin(t * 6. + aSeed.y * 9.) * .6, uWind.y * t * 9.) + vec3(sin(aSeed.y * 40.), 0., cos(aSeed.y * 40.)) * t * 1.5;
        vec4 mvPosition = modelViewMatrix * vec4(p, 1.);
        gl_Position = projectionMatrix * mvPosition;
        #include <logdepthbuf_vertex>
        gl_PointSize = (1.2 + 5. * t) * 700. / max(-mvPosition.z, 1.);
        vA = smoothstep(0., .08, t) * (1. - t) * .28 * (1. - smoothstep(300., 600., -mvPosition.z));
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      varying float vA;
      #include <fog_pars_fragment>
      #include <logdepthbuf_pars_fragment>
      void main() {
        #include <logdepthbuf_fragment>
        vec2 q = gl_PointCoord * 2. - 1.; float r = dot(q, q); if (r > 1.) discard;
        gl_FragColor = vec4(vec3(.78, .76, .73), vA * (1. - r));
        #include <fog_fragment>
      }`,
  });
}

/** ([10 Dec, desert pass 3] the birds) Each bird a few triangles; aC: its circle's centre (x, y, z), aP: radius, angular
 *  speed (rad/s, its sign the way round), phase, size. The wings flap now and then and the bird banks into the turn. */
function birdMaterial(uTime) {
  return new THREE.ShaderMaterial({
    side: THREE.DoubleSide, fog: true,
    uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uTime, uCol: { value: new THREE.Color('#2e2622') } },
    vertexShader: /* glsl */`
      attribute vec3 aC; attribute vec4 aP; uniform float uTime;
      #include <fog_pars_vertex>
      #include <logdepthbuf_pars_vertex>
      void main() {
        float a = aP.z + uTime * aP.y, s = sign(aP.y);
        vec3 c = aC + vec3(cos(a) * aP.x, sin(uTime * .21 + aP.z * 3.) * 4., sin(a) * aP.x);
        vec3 fw = normalize(vec3(-sin(a), 0., cos(a))) * s, rt = normalize(cross(fw, vec3(0., 1., 0.)));
        float flap = sin(uTime * 7. + aP.z * 9.) * step(.75, fract(uTime * .07 + aP.z)) * .5;
        vec3 p = position * aP.w;
        float wing = abs(p.x);
        p.y += wing * (flap + .12) - p.x * .35 * s;   // (the wings' dihedral and flap; the bank)
        vec3 w = c + rt * p.x + vec3(0., p.y, 0.) + fw * p.z;
        vec4 mvPosition = viewMatrix * vec4(w, 1.);
        gl_Position = projectionMatrix * mvPosition;
        #include <logdepthbuf_vertex>
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      uniform vec3 uCol;
      #include <fog_pars_fragment>
      #include <logdepthbuf_pars_fragment>
      void main() {
        #include <logdepthbuf_fragment>
        gl_FragColor = vec4(uCol, 1.);
        #include <fog_fragment>
      }`,
  });
}

/** ([10 Dec, desert pass 3] the dust devils) A tall open cone of swirling dust, wandering slowly about its spot (aC), a
 *  few hundred metres high, fading in and out over its life. */
function devilMaterial(uTime) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: true,
    uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uTime },
    vertexShader: /* glsl */`
      attribute vec4 aC; uniform float uTime; varying vec2 vUv; varying float vLife;
      #include <fog_pars_vertex>
      #include <logdepthbuf_pars_vertex>
      void main() {
        vUv = uv;
        float t = uTime * .02 + aC.w;
        vec3 c = aC.xyz + vec3(sin(t * 1.3) * 160. + sin(t * 3.1) * 40., 0., cos(t * .9) * 160. + sin(t * 2.3) * 40.);
        float sway = uv.y * uv.y * 18.;
        vec3 p = position + vec3(sin(uTime * .4 + aC.w * 5.) * sway, 0., cos(uTime * .33 + aC.w * 3.) * sway);
        vLife = smoothstep(0., .15, fract(t * .35)) * (1. - smoothstep(.6, .9, fract(t * .35)));
        vec4 mvPosition = viewMatrix * vec4(c + p, 1.);
        gl_Position = projectionMatrix * mvPosition;
        #include <logdepthbuf_vertex>
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      uniform float uTime; varying vec2 vUv; varying float vLife;
      #include <fog_pars_fragment>
      #include <logdepthbuf_pars_fragment>
      ${HASH_GLSL}
      void main() {
        #include <logdepthbuf_fragment>
        vec2 q = vec2(vUv.x * 6. + vUv.y * 3. - uTime * .9, vUv.y * 9. - uTime * .6);
        float n = vn2(q) * .6 + vn2(q * 2.3 + 4.) * .4;
        float a = smoothstep(.3, .8, n) * smoothstep(0., .1, vUv.y) * (1. - smoothstep(.3, 1., vUv.y)) * .32 * vLife;
        gl_FragColor = vec4(vec3(.74, .62, .46), a);
        #include <fog_fragment>
      }`,
  });
}

function fogMaterial(uTime, density) {
  return new THREE.ShaderMaterial({
    uniforms: { uTime, uDen: { value: density } },
    vertexShader: '#include <common>\n#include <logdepthbuf_pars_vertex>\nvarying vec2 vUv; varying vec3 vW; void main() { vUv = uv; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w;\n#include <logdepthbuf_vertex>\n}',
    fragmentShader: `uniform float uTime, uDen; varying vec2 vUv; varying vec3 vW;
      #include <logdepthbuf_pars_fragment>
      ${HASH_GLSL}
      void main() {
        #include <logdepthbuf_fragment>
        float r = length(vUv - .5) * 2.;
        vec2 p = vW.xz * .006 + vec2(uTime * .012, uTime * .003);
        float d = (vn2(p) * .55 + vn2(p * 2.3 + 7.) * .3 + vn2(p * 6.1 + 3.) * .15) * (1. - smoothstep(.35, 1., r));
        gl_FragColor = vec4(vec3(.93, .94, .95), smoothstep(uDen < .3 ? .32 : .22, uDen < .3 ? .78 : .68, d) * uDen);
      }`,
    transparent: true, depthWrite: false,
  });
}

export function desertModels(ctx) {
  // ([10 Dec, audit item 1] built only near the rider: its own builder, group and owned resources, so it can be released)
  let S = ctx.S, glows = ctx.glows, G = null, owned = [], lodsAdded = [];
  const { local, L, host } = ctx;
  const own = (x) => { owned.push(x); return x; };
  const addLod = (e) => { (host.distanceLods ||= []).push(e); lodsAdded.push(e); };
  const tris = {};
  const H = (x, z) => L.heightAt(x, z);
  const offWay = (x, z, r) => (L.wayDist ? L.wayDist(x, z, r + 2) >= r : true);
  const clear = (x, z, r) => host.addKeepOut?.(x, z, r);
  const count = (label, f) => { const s0 = S.i.length; try { f(); } catch (err) { console.warn(`Désert ${label}: ${err.message}`); } tris[label] = (tris[label] || 0) + (S.i.length - s0) / 3; };
  let rand = randomSequence(9091);
  const rocks = [], palmSpots = [], crowd = [], spouts = [], fogs = [];
  let windV = { x: 1, z: 0 }, tombCliff = null;
  const stone = (k) => STONE[Math.floor(hash(k) * 4) % 4];
  const frameTo = (c, to) => { const dx = to.x - c.x, dz = to.z - c.z, dl = Math.hypot(dx, dz) || 1; return makeFrame(c, { x: dx / dl, z: dz / dl }); };
  const edgeBy = (name) => (L.edges || []).find((e) => e.name === name);
  const nearestI = (e, p) => { let best = 0, bd = 1e18; for (let i = 0; i < e.x.length; i++) { const d = (e.x[i] - p.x) ** 2 + (e.z[i] - p.z) ** 2; if (d < bd) { bd = d; best = i; } } return best; };
  const at = (e, i) => { const m = e.x.length, a = Math.max(0, i - 1), b = Math.min(m - 1, i + 1), dx = e.x[b] - e.x[a], dz = e.z[b] - e.z[a], dl = Math.hypot(dx, dz) || 1; return { x: e.x[i], y: e.ele[i], z: e.z[i], dx: dx / dl, dz: dz / dl, nx: -dz / dl, nz: dx / dl }; };
  const wOf = (e) => (L.wOf ? L.wOf(e) : 7);

  // ([10 Dec look plan 3] the Blender kit's pieces (tools/blender/longvalley/desert.py → models/longvalley/desert-*.json):
  //  gathered by site (a ~250 m cell), each site three merged meshes shown by distance — the full piece near, its middle
  //  level past ~220 m, its far one past ~900 m)
  let kitSet = null;
  const kit = (n) => kitSet?.get(n) || host.kits?.get(n) || null;
  const sites = new Map();
  const SITE_M = 250, LOD_M = [0, 220, 900, 9000];
  /** Put kit asset `name` at matrix m (the site: the cell its position falls in, unless `key`). False if the kit isn't in. */
  const putKit = (name, m, key) => {
    if (!kit(name)) return false;
    const x = m.elements[12], z = m.elements[14], k = key || `${Math.floor(x / SITE_M)},${Math.floor(z / SITE_M)}`;
    (sites.get(k) || sites.set(k, []).get(k)).push([name, m.clone()]);
    return true;
  };
  const kitYaw = (fx, fz) => Math.atan2(-fx, -fz);   // (the kit's front is −Z: the yaw that turns it to face (fx, fz))
  const place = (x, y, z, yaw, sc = 1) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), yaw), new THREE.Vector3(sc, sc, sc));

  /** A column at (x, z): its base buried a little, shaft (drums), capital; h its standing height (broken if short). */
  const column = (x, z, h, r, k, full = true) => {
    const g = H(x, z); if (g == null) return null;
    // ([10 Dec] the kit's fluted column, its capital and base — or a broken stump — scaled to the height asked)
    if (full ? putKit('lv_dcolumn', place(x, g, z, hash(k) * TAU, h / 9.5)) : putKit('lv_dcolumn_broken', place(x, g, z, hash(k) * TAU, Math.max(.6, h / 3.9)))) return g;
    S.color(stone(k)); S.box(x, g - .8, z, r * 2.6, 1.1, r * 2.6);   // (the plinth, half in the sand)
    S.color(stone(k + 1)); S.cylinder(x, g + .3, z, r * 1.15, .35, 10, r);
    S.color(stone(k + 2)); S.cylinder(x, g + .6, z, r, h - (full ? 1.5 : .6), 10, r * .9);
    if (full) { S.color(stone(k + 3)); S.cylinder(x, g + h - .9, z, r * .9, .5, 10, r * 1.25); S.box(x, g + h - .4, z, r * 2.7, .4, r * 2.7); }
    else { S.color(stone(k + 3)); S.cylinder(x, g + h - .1, z, r * .88, .18, 7, r * .6); }   // (the break)
    return g;
  };
  /** A drum lying in the sand (an octagon of two crossed beams). */
  const drum = (x, z, yaw, len, r, k) => {
    const g = H(x, z); if (g == null) return;
    if (putKit(hash(k * 3.7) < .2 ? 'lv_dcapital' : 'lv_ddrum', new THREE.Matrix4().compose(new THREE.Vector3(x, g - .25 * r, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), yaw + Math.PI / 2), new THREE.Vector3(r / .8, r / .8, len / 1.6)))) return;
    const ux = Math.cos(yaw), uz = Math.sin(yaw), y = g + r * .55;
    S.color(stone(k));
    S.beam(V(x - ux * len / 2, y, z - uz * len / 2), V(x + ux * len / 2, y, z + uz * len / 2), r * 1.7, r * 1.7);
    S.beam(V(x - ux * len / 2, y, z - uz * len / 2), V(x + ux * len / 2, y, z + uz * len / 2), r * 1.7, r * 1.7, new THREE.Vector3(-uz, 1, ux).normalize());
  };
  /** A gable (a pediment's triangle and its two roof slopes) over a frame's (a0…a1) × (−hw…hw) at y0, h high. */
  const gable = (F, a0, a1, hw, y0, h, col, eave = .4) => {
    const P = (a, b, y) => { const q = F.at(a, b); return V(q.x, y, q.z); };
    S.color(col);
    for (const a of [a0, a1]) { const l = P(a, -hw - eave, y0), r = P(a, hw + eave, y0), t = P(a, 0, y0 + h); S.triangle(l, r, t); S.triangle(r, l, t); }
    for (const sd of [-1, 1]) {
      const e0 = P(a0 - eave, sd * (hw + eave), y0), e1 = P(a1 + eave, sd * (hw + eave), y0), r0 = P(a0 - eave, 0, y0 + h), r1 = P(a1 + eave, 0, y0 + h);
      S.triangle(e0, e1, r1); S.triangle(e0, r1, r0); S.triangle(e1, e0, r1); S.triangle(r1, e0, r0);
    }
  };
  /** An obelisk: a tapered square shaft on its base, the pyramidion. */
  const obelisk = (x, z, h, k) => {
    const g = H(x, z); if (g == null) return;
    S.color('#b99569'); S.box(x, g - .6, z, 3.4, 1.6, 3.4, k);
    S.color(STONE[k % 4]); S.cylinder(x, g + 1, z, 1.15, h, 4, .72);
    S.color('#d9b46a'); S.cylinder(x, g + 1 + h, z, .72, 1.6, 4, .02);   // (gilded once)
    clear(x, z, 4);
  };

  /** The mesas: banded sandstone on a talus (RockBuilder.butte); the tombs' cliff with a low talus, its west face flat. */
  function mesa(m) {
    // ([10 Dec] one builder for all of them — the RockBuilder butte had read as a smooth pink dome from afar): a talus
    // apron, then cliffs in three tiers stepping back at ledges, the outline lobed and cut by gullies, the rock in strata
    // (red, rust, cream, a brown cap band); the Falaise's talus low and its west face calm for the tombs
    const c = local(m.c[0], m.c[1]), u0 = local(m.u[0], m.u[1]), yaw = Math.atan2(u0.z - c.z, u0.x - c.x), R = new RockBuilder();
    const cy = Math.cos(yaw), sy = Math.sin(yaw), g = H(c.x, c.z) ?? 20, tmp = new THREE.Color();
    const low = !!m.tombs, sd = m.seed;
    const prof = low
      ? [[1.32, -.03], [1.14, 0], [1.05, .025], [1.015, .06], [1.0, .14], [.995, .3], [.99, .42], [.955, .44], [.95, .6], [.945, .72], [.92, .74], [.915, .86], [.94, .9], [.95, .93], [.92, .955], [.88, .985], [.82, 1], [.5, 1.006], [.15, 1.01]]
      : [[2.1, -.04], [1.7, .02], [1.4, .07], [1.2, .14], [1.07, .22], [1.02, .28], [1.0, .34], [.995, .46], [.96, .48], [.955, .62], [.95, .7], [.915, .72], [.91, .86], [.935, .9], [.945, .93], [.915, .955], [.87, .985], [.82, 1], [.5, 1.006], [.15, 1.01]];
    const seg = 200;
    const gully = (a) => -.07 * Math.pow(Math.abs(Math.sin(a * 9 + sd)), 14) - .05 * Math.pow(Math.abs(Math.sin(a * 17 + 2.3 * sd)), 18) - .04 * Math.pow(Math.abs(Math.sin(a * 29 + .7 * sd)), 22);
    const shape = (a) => {
      const e = 1 / Math.hypot(Math.cos(a) / m.aspect, Math.sin(a));
      const wx = Math.cos(a) * cy - Math.sin(a) * sy, calm = low ? Math.min(1, Math.max(0, -wx * 1.6)) : 0;
      return e * (1 + (1 - calm) * (.11 * Math.sin(a * 5 + sd) + .05 * Math.sin(a * 13 + 2 * sd) + gully(a)));
    };
    const STRATA = [C('#a4472b'), C('#b9603a'), C('#cf8a5a'), C('#e2c39a'), C('#9a4a2e'), C('#c2734a'), C('#7d3c25')];
    const first = R.grid(prof.length, seg, (i, j) => {
      const a = j / seg * TAU, [rk, yk] = prof[i];
      const sh = shape(a), rr = m.R * rk * sh * (i > 3 ? 1 + .012 * Math.sin(a * 41 + i * 3.1) : 1);
      const lx = Math.cos(a) * rr, lz = Math.sin(a) * rr;
      let x = c.x + lx * cy - lz * sy, z = c.z + lx * sy + lz * cy, y = g + yk * m.H;
      if (i === 0) y = H(x, z) - 3; else if (i < (low ? 4 : 6)) y = Math.max(y, (H(x, z) ?? g) + .4);
      let col;
      if (i < (low ? 4 : 6)) col = tmp.copy(STRATA[2]).lerp(STRATA[1], .35 + .3 * (.5 + .5 * Math.sin(a * 7 + sd))).multiplyScalar(.95 + .05 * Math.sin(a * 23 + i));   // ([10 Dec] smooth along the talus: no per-vertex speckle, which read as blocks near)
      else {
        const yy = yk * m.H + 1.6 * Math.sin(a * 3 + sd), sI = Math.floor(yy / 5.5 + sd) % STRATA.length;
        col = tmp.copy(STRATA[(sI + STRATA.length) % STRATA.length]).lerp(STRATA[(sI + 1 + STRATA.length) % STRATA.length], (yy / 5.5) % 1 * .5);
        const notch = gully(a); col.multiplyScalar(1 + notch * 3.2);   // (darker in the gullies; [10 Dec] no per-vertex speckle)
        if (yk > .97) col.lerp(STRATA[6], .45);
      }
      return [x, y, z, col.clone()];
    });
    R.fan(first + (prof.length - 1) * seg, seg, c.x, g + m.H * 1.012, c.z, C('#b46a42'));
    rocks.push([R, m.name]); clear(c.x, c.z, m.R * Math.max(1, m.aspect) * (low ? 1.1 : 1.6));
    if (low) tombCliff = { c, yaw, R: m.R, aspect: m.aspect, g, H: m.H, shape, cy, sy };
  }

  /** A tomb cut in the cliff: its façade on the cliff's face at the point nearest `spec.c`, facing out. */
  function tomb(t, k) {
    const M = tombCliff; if (!M) return;
    const p = local(t.c[0], t.c[1]);
    // (onto the cliff's face: the mesa's own frame, the radius there at the foot's height)
    const dx = p.x - M.c.x, dz = p.z - M.c.z, lx = dx * M.cy + dz * M.sy, lz = -dx * M.sy + dz * M.cy, a = Math.atan2(lz, lx);
    const rr = M.R * 1.0 * M.shape(a), fx = M.c.x + (Math.cos(a) * rr) * M.cy - (Math.sin(a) * rr) * M.sy, fz = M.c.z + (Math.cos(a) * rr) * M.sy + (Math.sin(a) * rr) * M.cy;
    // the face's normal: out from the mesa's centre through the ellipse (its gradient)
    const gx = Math.cos(a) / (M.aspect * M.aspect), gz = Math.sin(a), nl = Math.hypot(gx, gz);
    const nx = (gx * M.cy - gz * M.sy) / nl, nz = (gx * M.sy + gz * M.cy) / nl;
    const F = makeFrame({ x: fx + nx * .2, z: fz + nz * .2 }, { x: nx, z: nz });   // (u: out of the rock; v: along the face)
    const g = Math.min(H(F.c.x, F.c.z) ?? M.g, M.g + 2), w = t.w, h = t.h, col = (j) => ROSE[(k + j) % 4];
    // ([10 Dec look plan 3] the kit's fronts: carved columns, pediments, the tholos and its urn, deep doors — set into the
    //  face; the forecourt cut level in front)
    const kn = { khazneh: ['lv_dtomb_khazneh', 30], step: ['lv_dtomb_step', 20], plain: ['lv_dtomb_plain', 18] }[t.kind] || ['lv_dtomb_plain', 18];
    if (putKit(kn[0], place(F.c.x + F.u.x * .9, g - .3, F.c.z + F.u.z * .9, kitYaw(F.u.x, F.u.z), w / kn[1]), `tomb${k}`)) {
      const Bf = (a0, a1, b0, b1, y0, y1, c) => { const q = F.at((a0 + a1) / 2, (b0 + b1) / 2); S.color(c); S.box(q.x, y0, q.z, Math.abs(b1 - b0), y1 - y0, Math.abs(a1 - a0), F.yawU); };
      Bf(1.2, 9, -w / 2 - 2, w / 2 + 2, g - 1.4, g - .2, '#b98a64');
      if (t.kind === 'khazneh') glows.push({ x: F.at(3, 0).x, y: g + 2, z: F.at(3, 0).z, size: 3, color: '#ffb36a' });
      clear(F.c.x, F.c.z, w * .7 + 4);
      return;
    }
    const B = (a0, a1, b0, b1, y0, y1, c) => { const q = F.at((a0 + a1) / 2, (b0 + b1) / 2); S.color(c); S.box(q.x, y0, q.z, Math.abs(b1 - b0), y1 - y0, Math.abs(a1 - a0), F.yawU); };
    // the façade's slab, run back into the rock; the forecourt cut level in front
    B(-7, 1.2, -w / 2 - 1.5, w / 2 + 1.5, g - .5, g + h + 2.5, col(0));
    B(1.2, 8, -w / 2 - 2, w / 2 + 2, g - 1.2, g + .15, '#b98a64');
    const door = (cx, dw, dh, y0) => { B(.9, 1.6, cx - dw / 2 - .6, cx + dw / 2 + .6, y0, y0 + dh + .9, col(2)); B(1.35, 1.75, cx - dw / 2, cx + dw / 2, y0, y0 + dh, '#2a1a14'); };
    const cols = (n, y0, y1, a = 1.8, r = .55) => { for (let j = 0; j < n; j++) { const b = -w / 2 + 1.4 + j * (w - 2.8) / (n - 1), q = F.at(a, b); S.color(col(j)); S.cylinder(q.x, y0, q.z, r, y1 - y0 - .8, 9, r * .92); S.color(col(j + 1)); S.box(q.x, y1 - .8, q.z, r * 2.6, .8, r * 2.6, F.yawU); } };
    if (t.kind === 'khazneh') {
      // two storeys: the lower portico (six columns, the pediment), the upper (the tholos between two half pediments, the urn)
      const y1 = g + h * .48, y2 = g + h * .92;
      B(1.0, 1.9, -w / 2, w / 2, g, g + .6, col(1));
      cols(6, g + .6, y1);
      B(.8, 2.6, -w / 2 - .4, w / 2 + .4, y1, y1 + 1.3, col(3));                     // (the entablature)
      gable(F, .8, 2.6, w * .3, y1 + 1.3, 3.2, col(2), .3);
      door(0, w * .16, h * .28, g + .6);
      for (const sd of [-1, 1]) door(sd * w * .3, w * .08, h * .16, g + .6);
      // the upper storey: the tholos (a round pavilion), its roof, the urn; half pediments either side
      const tq = F.at(1.9, 0); S.color(col(1)); S.cylinder(tq.x, y1 + 1.3, tq.z, w * .13, h * .34, 14); S.color(col(3)); S.cylinder(tq.x, y1 + 1.3 + h * .34, tq.z, w * .14, .7, 14, w * .03);
      S.color(col(2)); S.cylinder(tq.x, y1 + 2 + h * .34, tq.z, .9, 1.6, 8, .4);
      for (const sd of [-1, 1]) { B(.9, 2.4, sd * w * .23, sd * w * .48, y1 + 1.3, y1 + 1.3 + h * .3, col(sd + 2)); const hq = F.at(1.4, sd * w * .36); S.color(col(3)); S.pyramid(hq.x, y1 + 1.3 + h * .3, hq.z, 2.8, 2.6, w * .22, F.yawU); }
      for (let j = 0; j < 4; j++) { const b = -w * .45 + j * w * .3, q = F.at(1.8, b); S.color(col(j)); S.cylinder(q.x, y1 + 1.3, q.z, .42, h * .3, 8, .4); }
      B(.6, 1.3, -w / 2, w / 2, y2, y2 + .5, col(1));
      glows.push({ x: F.at(3, 0).x, y: g + 2, z: F.at(3, 0).z, size: 3, color: '#ffb36a' });
    } else if (t.kind === 'step') {
      // a plain front under two rows of crow-steps (the Assyrian battlements Petra's smaller tombs wear), pilasters at its edges
      B(.9, 1.5, -w / 2, w / 2, g, g + h * .72, col(1));
      for (const sd of [-1, 1]) B(1.3, 1.9, sd * w / 2 - .7 * sd - .35, sd * w / 2 - .7 * sd + .35, g, g + h * .72, col(3));
      B(.8, 2.0, -w / 2 - .3, w / 2 + .3, g + h * .72, g + h * .78, col(2));
      for (let r = 0; r < 2; r++) for (let j = 0; j < 4 - r; j++) {
        const b = -w / 2 + w * (j + .5 + r * .5) / 4, sw = w / 9;
        for (let s = 0; s < 3; s++) B(.9, 1.6, b - sw * (1 - s * .3), b + sw * (1 - s * .3), g + h * (.78 + r * .1) + s * .8, g + h * (.78 + r * .1) + (s + 1) * .8, col(s + j));
      }
      door(0, w * .3, h * .38, g);
    } else {
      B(.9, 1.5, -w / 2, w / 2, g, g + h * .85, col(1));
      B(.8, 1.9, -w / 2 - .4, w / 2 + .4, g + h * .85, g + h * .9, col(2));
      door(0, w * .34, h * .42, g);
    }
    // ([10 Dec] the details every tomb shares: shadowed recesses between its pilasters, a weathered dark wash at its foot,
    //  steps cut up to its door, a frieze band, sand drifted against it)
    const dark = (j) => { const cc = C(ROSE[(k + j) % 4]).multiplyScalar(.72); return '#' + cc.getHexString(); };
    for (let j = 0; j < 4; j++) { const b0 = -w / 2 + .8 + j * (w - 1.6) / 4, b1 = b0 + (w - 1.6) / 4 - .9; if (Math.abs((b0 + b1) / 2) < w * .12) continue; B(1.18, 1.26, b0 + .45, b1 + .45, g + 1.2, g + h * (t.kind === 'khazneh' ? .44 : .6), dark(j)); }
    B(1.22, 1.3, -w / 2 - .2, w / 2 + .2, g - .3, g + 2.6, dark(5));
    for (let st = 0; st < 3; st++) B(1.6 + st * .7, 2.3 + st * .7, -w * .14 - .5, w * .14 + .5, g - .6, g + .55 - st * .35, col(st + 1));
    if (t.kind !== 'plain') for (let j = 0; j < Math.floor(w / 2.4); j++) { const b = -w / 2 + 1.2 + j * 2.4; B(1.25, 1.45, b - .35, b + .35, g + h * (t.kind === 'khazneh' ? .5 : .74), g + h * (t.kind === 'khazneh' ? .5 : .74) + .8, dark(j + 2)); }
    for (let j = 0; j < 3; j++) { const q = F.at(3 + j * 2.5, (hash(k * 7 + j) - .5) * w), gq = H(q.x, q.z) ?? g; S.color('#d8b37a'); S.box(q.x, gq - 1, q.z, 4 + hash(j + k) * 5, 1.4 + hash(j * 3 + k) * 1.2, 3 + hash(j * 5 + k) * 3, F.yawU + (hash(j) - .5)); }
    clear(F.c.x, F.c.z, w * .7 + 4);
  }

  /** ([10 Dec, desert pass 3] the Cité des Sables' ground plan) Wall stubs and foundations in the sand: rooms on a ~24 m
   *  grid inside the city's outline, each two to four walls a few courses high, gaps where they fell, drifts against them. */
  function cityStubs(poly) {
    const P = poly.map(([a, o]) => local(a, o)), xs = P.map((q) => q.x), zs = P.map((q) => q.z);
    const inside = (x, z) => { let r = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i].z > z) !== (P[j].z > z) && x < P[i].x + (z - P[i].z) * (P[j].x - P[i].x) / (P[j].z - P[i].z)) r = !r; return r; };
    const CELL = 24;
    for (let x = Math.min(...xs); x < Math.max(...xs); x += CELL) for (let z = Math.min(...zs); z < Math.max(...zs); z += CELL) {
      const k = x * .013 + z * .029, cx = x + hash(k) * 6, cz = z + hash(k + 1) * 6;
      if (hash(k + 2) > .5 || !inside(cx, cz) || !offWay(cx, cz, 14)) continue;
      const w = 8 + hash(k + 3) * 7, d = 7 + hash(k + 4) * 6, yaw = .07 * (hash(k + 5) - .5), cy = Math.cos(yaw), sy = Math.sin(yaw), g = H(cx, cz); if (g == null) continue;
      const walls = [[0, -d / 2, w, true], [0, d / 2, w, true], [-w / 2, 0, d, false], [w / 2, 0, d, false]];
      walls.forEach(([ox, oz, L, alongX], j) => {
        if (hash(k + 7 + j) < .3) return;
        const n = Math.max(1, Math.round(L / 3.2));
        for (let m = 0; m < n; m++) {
          if (hash(k * 3 + j * 7 + m) < .2) continue;
          const t = (m + .5) / n - .5, lx = ox + (alongX ? t * L : 0), lz = oz + (alongX ? 0 : t * L), px = cx + lx * cy - lz * sy, pz = cz + lx * sy + lz * cy;
          const gh = H(px, pz) ?? g, h = .3 + 1.5 * hash(k + j * 11 + m * 3) * hash(k + 9 + m);
          S.color(stone(k + j + m)); S.box(px, gh - .5, pz, alongX ? L / n - .15 : .75, h + .5, alongX ? .75 : L / n - .15, yaw);
        }
      });
      if (hash(k + 12) < .5) { const gq = H(cx + w * .3, cz) ?? g; S.color('#d8b47c'); S.box(cx + w * .3, gq - 1.2, cz, 6 + hash(k) * 4, 1.6, 4 + hash(k + 1) * 3, yaw + .4); }   // (a drift banked against it)
    }
  }

  /** The Cité des Sables: the colonnade along the way's samples between two points, the arch over the way. */
  function colonnade(spec) {
    const e = edgeBy(spec.way); if (!e) return;
    const a = local(spec.from[0], spec.from[1]), b = local(spec.to[0], spec.to[1]);
    let i0 = nearestI(e, a), i1 = nearestI(e, b); if (i0 > i1) [i0, i1] = [i1, i0];
    const hw = wOf(e) / 2, off = Math.max(spec.off, hw + 4);
    let acc = 0, next = 0, k = 0, prev = { [-1]: null, [1]: null };
    for (let i = i0 + 1; i <= i1; i++) {
      acc += Math.hypot(e.x[i] - e.x[i - 1], e.z[i] - e.z[i - 1]);
      if (acc < next) continue;
      next += spec.step; k++;
      const p = at(e, i);
      for (const sd of [-1, 1]) {
        const x = p.x + p.nx * sd * off, z = p.z + p.nz * sd * off, r = hash(k * 3.1 + sd);
        if (!offWay(x, z, 1.5)) { prev[sd] = null; continue; }
        if (r < .22) {   // (fallen: its drums in the sand beside the gap)
          drum(x + p.nx * sd * 3, z + p.nz * sd * 3, Math.atan2(p.dz, p.dx) + (hash(k) - .5) * 1.2, 2.2 + hash(k * 7) * 2, .75, k);
          prev[sd] = null; continue;
        }
        const whole = r > .5, h = whole ? 9.5 : 2 + hash(k * 5.3 + sd) * 4.5;
        const g = column(x, z, h, .78, k + (sd > 0 ? 7 : 0), whole);
        if (g == null) { prev[sd] = null; continue; }
        if (whole && prev[sd] && prev[sd].whole) {   // (the architrave from the last whole column)
          S.color(stone(k * 2 + sd)); S.beam(V(prev[sd].x, Math.min(prev[sd].y, g + h) + .2, prev[sd].z), V(x, Math.min(prev[sd].y, g + h) + .2, z), 1.5, .9);
        }
        prev[sd] = { x, z, y: g + h, whole };
        clear(x, z, 3);
      }
    }
  }
  function arch(spec) {
    const c = local(spec.c[0], spec.c[1]), th = spec.faceDeg * Math.PI / 180;
    const F = makeFrame(c, { x: Math.sin(th), z: -Math.cos(th) });   // (u along the way)
    const e = (L.edges || []).find((x) => x.name === 'Voie des Colonnes'), hw = e ? wOf(e) / 2 : 4;
    const g = H(c.x, c.z) ?? 20, span = hw * 2 + 3, pierW = 4.2, hgt = 10.5, dep = 6;
    if (putKit('lv_darch', place(c.x, g, c.z, kitYaw(F.u.x, F.u.z), span / 12), 'arch')) { clear(c.x, c.z, span); return; }   // ([10 Dec, desert pass 3] the kit's arch)
    for (const sd of [-1, 1]) {
      const q = F.at(0, sd * (span / 2 + pierW / 2));
      S.color(stone(sd + 3)); S.box(q.x, g - 1.2, q.z, pierW, hgt + 1.2, dep, F.yawU);
      S.color(stone(sd + 4)); S.box(q.x, g + 3.2, q.z, pierW + .4, .4, dep + .4, F.yawU);
      for (const s2 of [-1, 1]) { const cq = F.at(s2 * (dep / 2 + .5), sd * (span / 2 + pierW / 2)); S.color(stone(s2 + 6)); S.cylinder(cq.x, g, cq.z, .5, hgt - .4, 9, .45); }
    }
    // the vault: voussoirs round a half circle over the way, the attic on top (its far end fallen)
    const rr = span / 2;
    for (let j = 0; j <= 10; j++) {
      const t0 = Math.PI * j / 11, t1 = Math.PI * (j + 1) / 11;
      const p0 = F.at(0, Math.cos(t0) * rr), p1 = F.at(0, Math.cos(t1) * rr);
      S.color(stone(j)); S.beam(V(p0.x, g + hgt - rr * .1 + Math.sin(t0) * rr * .55, p0.z), V(p1.x, g + hgt - rr * .1 + Math.sin(t1) * rr * .55, p1.z), dep, 1.2);
    }
    const aq = F.at(0, -2.5); S.color(stone(9)); S.box(aq.x, g + hgt, aq.z, span + pierW * 2 - 5, 3.2, dep + .6, F.yawU);
    const bq = F.at(0, span / 2 + pierW - 1.8); S.color(stone(8)); S.box(bq.x, g + hgt, bq.z, 3.4, 1.6, dep + .6, F.yawU);
    drum(F.at(4, span / 2 + 7).x, F.at(4, span / 2 + 7).z, th, 4, 1.1, 51);
  }
  function theatre(spec) {
    const c = local(spec.c[0], spec.c[1]), to = local(spec.toward[0], spec.toward[1]), F = frameTo(c, to), g0 = H(c.x, c.z) ?? 20, r0 = spec.r * .35;
    if (putKit('lv_dtheatre', place(c.x, g0 - .2, c.z, kitYaw(F.u.x, F.u.z), spec.r / 42), 'theatre')) { clear(c.x, c.z, spec.r); return; }   // ([10 Dec, desert pass 3] the kit's theatre)
    // the tiers: a half ring of steps rising away from the stage, the sand drifted over the upper ones
    for (let r = 0; r < 14; r++) {
      const rad = r0 + r * 1.6, y = g0 - .6 + r * .62, n = Math.round(Math.PI * rad / 3.2);
      for (let j = 0; j <= n; j++) {
        if (hash(r * 31 + j) < .08 + r * .025) continue;   // (gaps, more toward the top)
        const a = Math.PI * (j / n) - Math.PI / 2, q = F.at(-Math.cos(a) * rad, Math.sin(a) * rad), gq = H(q.x, q.z) ?? g0;
        const tx = F.u.x * Math.sin(a) + F.v.x * Math.cos(a), tz = F.u.z * Math.sin(a) + F.v.z * Math.cos(a); S.color(stone(r + j)); S.box(q.x, Math.min(gq, y) - .3, q.z, 1.6, y - Math.min(gq, y) + .9, 3.3, Math.atan2(tx, tz));
      }
    }
    // the stage's wall, broken
    for (let j = -4; j <= 4; j++) { const q = F.at(r0 * .2, j * 3.2), gq = H(q.x, q.z) ?? g0; if (hash(j + 77) < .25) continue; S.color(stone(j)); S.box(q.x, gq - .5, q.z, 1.2, 2.5 + hash(j * 3) * 4.5, 3.1, F.yawU); }
    clear(c.x, c.z, spec.r);
  }
  function ruinTemple(spec) {
    const c = local(spec.c[0], spec.c[1]), to = local(spec.toward[0], spec.toward[1]), F = frameTo(c, to), g = H(c.x, c.z) ?? 20;
    S.color(stone(1)); const pq = F.at(0, 0); S.box(pq.x, g - 1, pq.z, spec.w, 2.4, spec.l, F.yawU);
    const stand = [[-1, 1], [-1, 2], [1, 3], [0, 3]];
    for (let j = 0; j < 6; j++) for (const sd of [-1, 1]) {
      const a = -spec.l / 2 + 2 + j * (spec.l - 4) / 5, q = F.at(a, sd * (spec.w / 2 - 1.5));
      const up = stand.some(([s, jj]) => s === sd && jj === j) || (sd > 0 && j === 5);
      if (up) column(q.x, q.z, 12, .85, j * 2 + sd, true);
      else if (hash(j * 9 + sd) < .6) { const gq = H(q.x, q.z) ?? g; S.color(stone(j)); S.cylinder(q.x, Math.max(gq, g + 1.4) - .2, q.z, .85, .6 + hash(j + sd) * 1.6, 9, .8); }
    }
    // the architrave over the two standing pairs
    const a1 = F.at(-spec.l / 2 + 2 + 2 * (spec.l - 4) / 5, -(spec.w / 2 - 1.5)), a0 = F.at(-spec.l / 2 + 2 + (spec.l - 4) / 5, -(spec.w / 2 - 1.5));
    S.color(stone(5)); S.beam(V(a0.x, g + 12.3, a0.z), V(a1.x, g + 12.3, a1.z), 1.7, 1.2);
    clear(c.x, c.z, spec.l * .7);
  }

  /** The Temple d'Ammara: podium, steps down to the circuit, the peristyle, entablature and pediment, the cella. */
  function temple(spec) {
    const c = local(spec.c[0], spec.c[1]), to = local(spec.toward[0], spec.toward[1]), F = frameTo(c, to), g = H(c.x, c.z) ?? 10;
    const w = spec.w, l = spec.l, top = g + 3.2, colH = 11.5;
    if (putKit('lv_dtemple', place(c.x, g, c.z, kitYaw(F.u.x, F.u.z), w / 22), 'temple')) {
      for (const sd of [-1, 1]) { const q = F.at(l / 2 + 9.5, sd * (w * .38)); S.color('#3b2a20'); S.cylinder(q.x, g - .2, q.z, .18, 3.2, 6, .14); S.color('#6a4a30'); S.cylinder(q.x, g + 3, q.z, .4, .5, 6, .55); glows.push({ x: q.x, y: g + 3.8, z: q.z, size: 2.6, color: '#ffa94d' }); }
      clear(c.x, c.z, l * .75); return;
    }
    const B = (a, b, wb, la, y0, hh, col) => { const q = F.at(a, b); S.color(col); S.box(q.x, y0, q.z, wb, hh, la, F.yawU); };
    B(0, 0, w + 2, l + 2, g - 1.5, 4.7, '#c9a477');                                    // the podium
    B(0, 0, w + 2.6, l + 2.6, top - .4, .45, '#d6b68a');                                // its cornice
    for (let s = 0; s < 7; s++) B(l / 2 + 1.3 + s * .75 + .4, 0, w * .62, .8, g - 1.5, 4.7 - (s + 1) * .62, s % 2 ? '#cdaa7d' : '#d4b386');   // the steps
    B(-3, 0, w - 7, l - 13, top, 9.5, '#c49e70');                                     // the cella
    const dq = F.at(-3 + (l - 13) / 2 + .12, 0); S.color('#2b1c14'); S.box(dq.x, top, dq.z, 3.2, 6, .2, F.yawU);   // its door
    // the peristyle: 6 across the front and back, 9 down each side
    let k = 0;
    const pc = (a, b) => { const q = F.at(a, b); k++; S.color(stone(k)); S.cylinder(q.x, top, q.z, .95, colH - 1.2, 12, .85); S.color(stone(k + 1)); S.cylinder(q.x, top + colH - 1.2, q.z, .85, .7, 12, 1.25); S.box(q.x, top + colH - .5, q.z, 2.8, .5, 2.8, F.yawU); };
    for (let j = 0; j < 6; j++) for (const a of [l / 2 - 1.4, -l / 2 + 1.4]) pc(a, -w / 2 + 1.4 + j * (w - 2.8) / 5);
    for (let j = 1; j < 8; j++) for (const sd of [-1, 1]) pc(-l / 2 + 1.4 + j * (l - 2.8) / 8, sd * (w / 2 - 1.4));
    B(0, 0, w + .6, l + .6, top + colH, 1.6, '#d3b083');                                // the entablature
    B(0, 0, w + 1.0, l + 1.0, top + colH + 1.6, .5, '#c9a477');
    gable(F, -l / 2 - .2, l / 2 + .2, w / 2, top + colH + 2.1, 4.6, '#c7a274', .6);   // the pediment and the roof
    // sand drifted against its back and sides
    for (let j = 0; j < 6; j++) { const q = F.at(-l / 2 - 2 + hash(j) * 6 - 3, (hash(j * 3) - .5) * w * 1.4), gq = H(q.x, q.z) ?? g; S.color('#d8b47c'); S.box(q.x, gq - 1, q.z, 5 + hash(j * 5) * 6, 1.5 + hash(j * 7) * 1.5, 4 + hash(j * 2) * 5, F.yawU + hash(j) * .6); }
    // torches by the steps after dark
    for (const sd of [-1, 1]) { const q = F.at(l / 2 + 7.5, sd * (w * .38)); S.color('#3b2a20'); S.cylinder(q.x, g - .2, q.z, .18, 3.2, 6, .14); S.color('#6a4a30'); S.cylinder(q.x, g + 3, q.z, .4, .5, 6, .55); glows.push({ x: q.x, y: g + 3.8, z: q.z, size: 2.6, color: '#ffa94d' }); }
    clear(c.x, c.z, l * .75);
  }

  /** The colossal head: a pharaoh's, sunk to the chin in the sand, the nemes' lappets, the beard, the broken nose. */
  function head(spec) {
    const c = local(spec.c[0], spec.c[1]), to = local(spec.toward[0], spec.toward[1]), F = frameTo(c, to), g = H(c.x, c.z) ?? 20;
    const B = (a, b, wb, la, y0, hh, col, yaw = F.yawU) => { const q = F.at(a, b); S.color(col); S.box(q.x, y0, q.z, wb, hh, la, yaw); };
    if (putKit('lv_dhead', place(c.x, g - .4, c.z, kitYaw(F.u.x, F.u.z), 1.15), 'head')) { clear(c.x, c.z, 14); return; }
    const sk = '#c39c6c', dk = '#9c774f', st = '#d3af7d', st2 = '#b8935f', r = 4.6;
    // the head: round, its face turned to the way; the nemes over it in bands, flaring to the lappets
    S.color(sk); S.cylinder(c.x, g - 2.5, c.z, r, 10.2, 16, r * .93);
    for (let k = 0; k < 7; k++) { S.color(k % 2 ? st : st2); S.cylinder(c.x, g + 6.6 + k * .62, c.z, r * (1.1 - k * .055), .62, 16, r * (1.1 - (k + 1) * .055)); }
    S.color(st); S.cylinder(c.x, g + 10.9, c.z, r * .72, 1.3, 16, r * .2);
    for (const sd of [-1, 1]) {   // the lappets: falling in front of the shoulders, striped
      for (let k = 0; k < 5; k++) B(1.3, sd * (r + .5), 2.2, 2.4, g - 2.5 + k * 1.9, 1.9, k % 2 ? st : st2);
      B(-.4, sd * (r + .1), 1.2, 1.8, g + 3.4, 2.2, sk);   // the ears
    }
    // the face: a flat plane on the round head (the features need one), cheeks, brow, eyes and their kohl lines, the
    // nose (its tip broken), nostrils, lips, chin, the beard and its strap sunk in the sand
    B(r - 1.2, 0, 6.6, 2.6, g - 1.2, 8.0, sk);
    for (const sd of [-1, 1]) { B(r, sd * 2.2, 1.9, .5, g + 2.1, 1.9, '#c9a374'); B(r - .2, sd * 3.05, .6, .5, g - 1.2, 6.8, st2); }
    B(r + .32, 0, 2.1, .3, g + .55, .42, '#b08455'); B(r + .32, 0, 1.6, .3, g + .98, .38, '#b98d5d');
    B(r + .15, 0, 2.4, .5, g - .7, 1.0, sk);
    for (const sd of [-1, 1]) B(r + .75, sd * .38, .35, .2, g + 2.6, .3, '#3a2a1e');
    B(r - .1, 0, 6.2, .9, g + 6.0, .7, dk);
    for (const sd of [-1, 1]) { B(r + .05, sd * 1.8, 2.0, .5, g + 4.7, .85, '#e3d1b0'); B(r + .25, sd * 1.8, .9, .3, g + 4.75, .7, '#2f2219'); B(r + .2, sd * 2.7, 1.1, .2, g + 4.9, .18, '#2f2219'); }
    B(r + .5, 0, 1.4, 1.2, g + 2.6, 2.1, sk);
    B(r + .25, 0, 2.8, .5, g + 1.2, .45, dk);
    B(r + .1, 0, 1.6, 1.6, g - 2.5, 3.2, st2);
    B(r - 1, 0, 1.1, 1.0, g + 7.3, 1.6, '#a5823c');   // the uraeus on the brow (gilded once)
    // the sand drifted up its sides and back
    for (const sd of [-1, 1]) for (let j = 0; j < 3; j++) { const q = F.at(-3 + j * 2.5, sd * 7), gq = H(q.x, q.z) ?? g; S.color('#d6b27a'); S.box(q.x, gq - 1.5, q.z, 6, 2.6 + j * .8, 5, F.yawU + sd * .4); }
    clear(c.x, c.z, 14);
  }

  /** A statue: a broken torso on its plinth, its head beside it. */
  function statue(p) {
    const c = local(p[0], p[1]), g = H(c.x, c.z) ?? 20;
    if (putKit('lv_dstatue', place(c.x, g - .3, c.z, .4, 1.1))) { clear(c.x, c.z, 8); return; }   // ([10 Dec, desert pass 3] the kit's colossus)
    S.color('#c9a47a'); S.box(c.x, g - .5, c.z, 3.4, 2.8, 3.4, .4);
    S.color('#d6b387'); S.box(c.x, g + 2.3, c.z, 1.8, 3.1, 1.2, .4); S.box(c.x, g + 5.4, c.z, 2.4, .9, 1.3, .4);
    S.color('#cba67c'); S.box(c.x + 3, g - .3, c.z + 1.5, 1.2, 1.1, 1.2, 1.3);
    clear(c.x, c.z, 5);
  }

  /** A camel: standing (legs, body, hump, neck and head) or kneeling (the body on the sand, legs folded under). */
  function camel(x, z, yaw, kneel, k) {
    const g = H(x, z); if (g == null || !offWay(x, z, 1.5)) return;
    // ([10 Dec] the kit's camels: standing, or couched, their saddles and packs; a little varied in size)
    if (putKit(kneel ? 'lv_dcamel_kneel' : 'lv_dcamel', place(x, g - .05, z, yaw, .92 + .16 * hash(k * 2.3)))) return;
    const ux = Math.sin(yaw), uz = -Math.cos(yaw), vx = -uz, vz = ux;
    const P = (a, b) => ({ x: x + ux * a + vx * b, z: z + uz * a + vz * b }), by = Math.atan2(ux, uz);
    const coat = ['#b88f5e', '#a87e50', '#c49b69', '#9c7449'][k % 4], y0 = kneel ? g + .35 : g + 1.55;
    S.color(coat); { const q = P(0, 0); S.box(q.x, y0, q.z, .95, .95, 2.2, by); }                       // the body
    { const q = P(-.1, 0); S.cylinder(q.x, y0 + .85, q.z, .55, .7, 8, .12); }                              // the hump
    if (!kneel) for (const [a, b] of [[.85, .3], [.85, -.3], [-.85, .3], [-.85, -.3]]) { const q = P(a, b); S.box(q.x, g, q.z, .2, 1.6, .22, by); }
    else for (const sd of [-1, 1]) { const q = P(.2, sd * .55); S.box(q.x, g, q.z, .3, .35, 1.6, by); }
    const n0 = P(1.0, 0), n1 = P(1.55, 0), hq = P(1.85, 0);
    S.beam(V(n0.x, y0 + .7, n0.z), V(n1.x, y0 + 1.75, n1.z), .38, .38);                                   // the neck
    S.color(['#a37a4c', '#94704a'][k % 2]); S.box(hq.x, y0 + 1.6, hq.z, .32, .38, .75, by);               // the head
    if (hash(k * 3.1) < .6) { const q = P(0, 0); S.color(['#8e2a2a', '#2a4a7a', '#c07a2a', '#5a2a6a'][k % 4]); S.box(q.x, y0 + .92, q.z, 1.1, .12, 1.0, by); }   // a saddle cloth
    if (hash(k * 5.7) < .4) { for (const sd of [-1, 1]) { const q = P(-.3, sd * .65); S.color('#7a5f43'); S.box(q.x, y0 + .3, q.z, .45, .7, .8, by); } }       // packs
  }
  function tent(x, z, yaw, k) {
    const g = H(x, z); if (g == null || !offWay(x, z, 5)) return;
    if (putKit('lv_dtent', place(x, g - .05, z, yaw, .95 + .1 * hash(k)))) { clear(x, z, 7); return; }
    S.color(['#3b2e28', '#4a3a2f', '#2f2622'][k % 3]); S.box(x, g, z, 7, 1.7, 4.4, yaw);
    S.pyramid(x, g + 1.7, z, 7.6, 1.0, 4.9, yaw);
    S.color('#8a3a2a'); S.box(x + Math.cos(yaw) * .2, g, z - Math.sin(yaw) * .2, 7.05, .4, 4.45, yaw);    // (a woven band)
    clear(x, z, 6);
  }

  /** The shipwreck: the keel and the ribs of a wooden hull heeled over, half in the sand, a broken mast. */
  function wreck(spec) {
    const c = local(spec.c[0], spec.c[1]), th = (spec.yawDeg || 0) * Math.PI / 180, ux = Math.sin(th), uz = -Math.cos(th), vx = -uz, vz = ux;
    const g = Math.max(H(c.x, c.z) ?? .8, .4), heel = .45;
    // ([10 Dec look plan 6.2] the kit's hull, 40 m — on the beach below the lookout, seen from the coast road)
    if (putKit('lv_dwreck', place(c.x, g - .9, c.z, -th, 1), 'wreck')) { clear(c.x, c.z, 26); return; }
    const P = (a, b, y) => V(c.x + ux * a + vx * b * Math.cos(heel), g + y + b * Math.sin(heel), c.z + uz * a + vz * b * Math.cos(heel));
    S.color('#4a3a2c'); S.beam(P(-14, 0, -.2), P(14, 0, .3), .6, .6);   // the keel
    for (let j = -6; j <= 6; j++) {
      const a = j * 2.1, half = 4.2 * Math.cos(j / 7.5), hgt = 4.6 - Math.abs(j) * .12;
      if (hash(j + 40) < .18) continue;   // (gone)
      S.color(j % 2 ? '#5a4634' : '#4d3c2d');
      for (const sd of [-1, 1]) {
        const top = sd > 0 ? hgt * (hash(j * 3) < .4 ? .55 : 1) : hgt;
        S.beam(P(a, 0, 0), P(a, sd * half, 1.4), .3, .35); S.beam(P(a, sd * half, 1.4), P(a, sd * half * 1.05, top), .3, .32);
      }
    }
    for (let r = 0; r < 4; r++) for (const sd of [-1, 1]) { if (sd > 0 && r > 1) continue; const y = 1.4 + r * .9; S.color('#6a5440'); S.beam(P(-9 + r, sd * 4.2, y), P(8 - r * 1.5, sd * 4.2, y), .22, .45); }   // (planks left)
    S.color('#3e3024'); S.beam(P(2, 0, 0), P(2.8, -1.5, 7.5), .45, .45);   // the mast's stump
    for (let j = 0; j < 4; j++) { const q = P(-8 + j * 5, (hash(j) - .5) * 6, 0); const gq = H(q.x, q.z) ?? g; S.color('#dcc196'); S.box(q.x, gq - .6, q.z, 4 + hash(j * 2) * 3, 1 + hash(j * 3), 3 + hash(j * 5) * 3, th); }   // (sand in the hull)
    clear(c.x, c.z, 18);
  }

  /** The boardwalk: planks laid over the soft sand along the way between two points, a rope rail on posts. */
  function boardwalk(spec) {
    const e = edgeBy(spec.way); if (!e) return;
    let i0 = nearestI(e, local(spec.from[0], spec.from[1])), i1 = nearestI(e, local(spec.to[0], spec.to[1])); if (i0 > i1) [i0, i1] = [i1, i0];
    const hw = wOf(e) / 2 - .3; let acc = 0, post = 0;
    for (let i = i0; i < i1; i++) {
      const p = at(e, i), q = at(e, i + 1), seg = Math.hypot(q.x - p.x, q.z - p.z), n = Math.max(1, Math.round(seg / 1.1));
      for (let j = 0; j < n; j++) {
        const t = (j + .5) / n, x = p.x + (q.x - p.x) * t, z = p.z + (q.z - p.z) * t, y = p.y + (q.y - p.y) * t + .09;
        S.color(hash(i * 7 + j) < .5 ? '#8c7258' : '#7d6550'); S.box(x, y - .07, z, hw * 2, .08, seg / n - .12, Math.atan2(p.dx, p.dz));
      }
      acc += seg;
      if (acc >= post) {
        post += 4;
        for (const sd of [-1, 1]) { const x = p.x + p.nx * sd * (hw + .25), z = p.z + p.nz * sd * (hw + .25); S.color('#5e4a38'); S.box(x, p.y - .2, z, .14, 1.1, .14); }
      }
    }
    for (const sd of [-1, 1]) for (let i = i0; i + 4 <= i1; i += 4) { const p = at(e, i), q = at(e, i + 4); S.color('#b9a27a'); S.beam(V(p.x + p.nx * sd * (hw + .25), p.y + .85, p.z + p.nz * sd * (hw + .25)), V(q.x + q.nx * sd * (hw + .25), q.y + .85, q.z + q.nz * sd * (hw + .25)), .05, .05); }
  }

  /** Race day at the climb's finish: metres to the line along the Montée and the circuit's south piece. */
  function raceDay(spec) {
    const edges = spec.ways.map(edgeBy).filter(Boolean); if (edges.length < 2) return;
    const F = local(spec.finish[0], spec.finish[1]);
    // (each sample's metres to the line: the circuit's piece from the line back, then the Montée from its end at E)
    const [mont, sud] = edges, dist = new Map();
    const run = (e, endNear, base) => {
      const n = e.x.length, top = Math.hypot(e.x[n - 1] - endNear.x, e.z[n - 1] - endNear.z) < Math.hypot(e.x[0] - endNear.x, e.z[0] - endNear.z) ? n - 1 : 0, dir = top === n - 1 ? 1 : -1;
      const tg = new Float32Array(n); let acc = base;
      for (let k = 0, i = top; k < n; k++, i -= dir) { if (k) acc += Math.hypot(e.x[i] - e.x[i + dir], e.z[i] - e.z[i + dir]); tg[i] = acc; }
      dist.set(e, tg); return { acc, far: dir === 1 ? { x: e.x[0], z: e.z[0] } : { x: e.x[n - 1], z: e.z[n - 1] } };
    };
    const r1 = run(sud, F, 0); run(mont, r1.far, r1.acc);
    let f = 0;
    for (const e of edges) {
      const tg = dist.get(e), n = e.x.length, hw = wOf(e) / 2;
      // the banners and the flamme rouge
      for (const [m, red] of [[3000, false], [2000, false], [1000, true]]) {
        let i = 0; while (i + 1 < n && !((tg[i] - m) * (tg[i + 1] - m) <= 0)) i++;
        if (i + 1 >= n) continue;
        const p = at(e, i), hh = hw + 1.6;
        S.color(red ? '#c8102e' : '#e8e8e6');
        for (const sd of [-1, 1]) { const x = p.x + p.nx * sd * hh, z = p.z + p.nz * sd * hh, g0 = H(x, z) ?? p.y; S.box(x, Math.min(g0, p.y) - .3, z, .5, p.y + 6.6 - Math.min(g0, p.y) + .3, .5, Math.atan2(p.dx, p.dz)); }
        S.beam(V(p.x - p.nx * hh, p.y + 6.6, p.z - p.nz * hh), V(p.x + p.nx * hh, p.y + 6.6, p.z + p.nz * hh), .5, .5);
        S.color(red ? '#c8102e' : '#d9d9d6'); S.box(p.x, p.y + 5.8, p.z, .12, 1.0, 2 * (hh - .4), Math.atan2(p.dx, p.dz) + Math.PI / 2);
        if (red) { const a = V(p.x - p.nx * 2.2, p.y + 5.2, p.z - p.nz * 2.2), b = V(p.x + p.nx * 2.2, p.y + 5.2, p.z + p.nz * 2.2), m3 = V(p.x, p.y + 3.9, p.z); S.triangle(a, b, m3); S.triangle(b, a, m3); }
      }
      // flags every ~200 m up the climb, both sides alternately
      for (let i = 6; i + 6 < n; i += 20) {
        if (tg[i] > 4500) continue;
        const p = at(e, i), sd = (f % 2) ? 1 : -1, x = p.x + p.nx * sd * (hw + 2.2), z = p.z + p.nz * sd * (hw + 2.2);
        if (!offWay(x, z, 1.2)) continue;
        const g = H(x, z) ?? p.y, [c0, c1] = FLAG_COLS[(f++) % FLAG_COLS.length];
        S.color('#d8d8d4'); S.cylinder(x, g - .2, z, .05, 5.4, 6, .04);
        const t = g + 5, a = V(x, t, z), b = V(x + p.dx * 1.3, t, z + p.dz * 1.3), cc = V(x + p.dx * 1.3, t - .45, z + p.dz * 1.3), d = V(x, t - .45, z), b2 = V(x + p.dx * 1.3, t - .9, z + p.dz * 1.3), d2 = V(x, t - .9, z);
        S.color(c0); S.triangle(a, b, cc); S.triangle(a, cc, d); S.triangle(b, a, cc); S.triangle(cc, a, d);
        S.color(c1); S.triangle(d, cc, b2); S.triangle(d, b2, d2); S.triangle(cc, d, b2); S.triangle(b2, d, d2);
      }
      // barriers and the crowd: the last 400 m
      for (const sd of [-1, 1]) {
        let prev = null;
        for (let i = 0; i < n; i++) {
          if (tg[i] > 400) { prev = null; continue; }
          const p = at(e, i), x = p.x + p.nx * sd * (hw + 1.0), z = p.z + p.nz * sd * (hw + 1.0);
          if (!offWay(x, z, .6)) { prev = null; continue; }
          const y = Math.max(H(x, z) ?? p.y, p.y - .2);
          if (prev) {
            // ([10 Dec look plan 6.4] low pale crowd barriers — a metre high, bright rails, a light panel in plain stripes —
            //  not the dark-red and navy sheets that had read as solid walls)
            S.color('#dfe2e4'); S.beam(V(prev.x, prev.y + .98, prev.z), V(x, y + .98, z), .045, .045); S.beam(V(prev.x, prev.y + .14, prev.z), V(x, y + .14, z), .04, .04); S.beam(V(prev.x, prev.y - .1, prev.z), V(prev.x, prev.y + 1.0, prev.z), .05, .05);
            S.color((i >> 1) % 2 ? '#f3f3f1' : '#a9c3db'); S.beam(V(prev.x, prev.y + .62, prev.z), V(x, y + .62, z), .015, .34);
          }
          prev = { x, y, z };
          const seg = i + 1 < n ? Math.hypot(e.x[i + 1] - e.x[i], e.z[i + 1] - e.z[i]) : 0;
          for (let j = 0; j < seg * 1.2; j++) {
            if (rand() > .5) continue;
            const ff = rand(), back = hw + 1.6 + rand() * 1.8, px = e.x[i] + (e.x[Math.min(n - 1, i + 1)] - e.x[i]) * ff + p.nx * sd * back, pz = e.z[i] + (e.z[Math.min(n - 1, i + 1)] - e.z[i]) * ff + p.nz * sd * back;
            if (!offWay(px, pz, .8)) continue;
            const gg = H(px, pz); if (gg == null) continue;
            crowd.push({ x: px, y: gg, z: pz, yaw: Math.atan2(-p.nx * sd, -p.nz * sd) + (rand() - .5) * .7 });
          }
        }
      }
    }
    // the line: a chequered strip across the way at the temple
    const i = nearestI(sud, F), p = at(sud, i), hw = wOf(sud) / 2;
    for (let k = -Math.ceil(hw / .6); k < Math.ceil(hw / .6); k++) for (let r = 0; r < 2; r++) {
      S.color((k + r) % 2 ? '#111111' : '#f4f4f4');
      S.box(p.x + p.nx * (k + .5) * .6 + p.dx * (r - .5) * .6, p.y + .04, p.z + p.nz * (k + .5) * .6 + p.dz * (r - .5) * .6, .6, .02, .6, Math.atan2(-p.dz, p.dx));
    }
    // the gantry over the line
    { const hh = hw + 1.6; S.color('#d9dbdc'); for (const sd of [-1, 1]) { const x = p.x + p.nx * sd * hh, z = p.z + p.nz * sd * hh; S.box(x, p.y - .3, z, .45, 7, .45, Math.atan2(p.dx, p.dz)); }
      S.beam(V(p.x - p.nx * hh, p.y + 6.7, p.z - p.nz * hh), V(p.x + p.nx * hh, p.y + 6.7, p.z + p.nz * hh), .4, .4); S.color('#c8102e'); S.box(p.x, p.y + 5.2, p.z, .12, 1.3, 2 * (hh - .5), Math.atan2(p.dx, p.dz) + Math.PI / 2); }
  }

  /** ([10 Dec look plan 2.3] "dunes collapsing into the sea") The sand cliff: a face standing along the coast's line
   *  between the beach and the rampart's top — its foot buried in the beach and the slumped fans, steep, its upper part
   *  leaning out under an overhanging lip of crusted sand, the lip running back onto the ground behind; wet and dark at
   *  the foot, cross-bedded in bands, streaked by runnels. spec: [[lat, lon, latIn, lonIn]…] (a point 100 m inland). */
  function seaCliff(spec) {
    const pts = spec.map(([a, o, ai, oi]) => { const c = local(a, o), q = local(ai, oi), dl = Math.hypot(q.x - c.x, q.z - c.z) || 1; return { x: c.x, z: c.z, nx: (q.x - c.x) / dl, nz: (q.z - c.z) / dl }; });
    if (pts.length < 2) return;
    // the line resampled every ~3.5 m, its inland normal eased round the corners
    const cols = []; const STEP = 3.5;
    for (let k = 0; k + 1 < pts.length; k++) {
      const a = pts[k], b = pts[k + 1], L = Math.hypot(b.x - a.x, b.z - a.z), n = Math.max(1, Math.round(L / STEP));
      for (let j = 0; j < n; j++) { const t = j / n; cols.push({ x: a.x + (b.x - a.x) * t, z: a.z + (b.z - a.z) * t, nx: a.nx + (b.nx - a.nx) * t, nz: a.nz + (b.nz - a.nz) * t }); }
    }
    cols.push(pts[pts.length - 1]);
    // smooth 1-D noise along the line (wavelengths ~30 m and ~9 m)
    const vn = (s, wl, sd) => { const u = s / wl, i = Math.floor(u), f = u - i, w = f * f * (3 - 2 * f); return hash(i * 1.7 + sd) * (1 - w) + hash((i + 1) * 1.7 + sd) * w; };
    const ROWS = 7, CHUNK = 160, col = new THREE.Color(), sandA = C('#c9a676'), sandB = C('#d9bd8f'), sandC = C('#b98f62'), wet = C('#7d6449'), crust = C('#e0caa2');
    const mat = own(litMaterial({ vertexColors: true }, 'ground'));
    let tri = 0;
    for (let c0 = 0; c0 + 1 < cols.length; c0 += CHUNK) {
      const c1 = Math.min(cols.length - 1, c0 + CHUNK), P = [], Cc = [], I = [];
      let s = c0 * STEP;
      for (let k = c0; k <= c1; k++, s += STEP) {
        const q = cols[k], nl = Math.hypot(q.nx, q.nz) || 1, nx = q.nx / nl, nz = q.nz / nl;
        const at = (d) => H(q.x + nx * d, q.z + nz * d);
        const B = at(28) ?? 1.5, T = Math.max(at(104) ?? B + 20, B + 6), D = T - B;
        const a = (vn(s, 31, 3) - .5) * 7 + (vn(s, 9, 5) - .5) * 2.2, b = vn(s, 23, 9) * 2.5, over = vn(s, 40, 13);
        const prof = [[40, (at(40) ?? B) - 1.4], [46 + a, B + .3 * D], [49.5 + a + b, B + .62 * D], [49 + a + b * .6 - over * 2.2, B + .88 * D], [52 + a - over * 1.6, T + .9], [64 + a * .5, T + .55], [88, (at(88) ?? T) + .12]];
        const run = .9 + .14 * vn(s, 2.6, 17);   // (the runnels: streaks down the face)
        for (let r = 0; r < ROWS; r++) {
          const [d, y] = prof[r];
          P.push(q.x + nx * d, y, q.z + nz * d);
          // the colour: wet at the foot, cross-bedded bands up the face (golden, pale, a darker seam), the lip's crust
          const yb = y + (vn(s, 60, 21) - .5) * 4, band = Math.sin(yb * 1.3) * .5 + .5, seam = Math.pow(Math.max(0, Math.sin(yb * .45 + 1.1)), 12);
          col.copy(sandA).lerp(sandB, band * .7).lerp(sandC, seam * .8).multiplyScalar(run);
          if (r >= 4) col.copy(crust).lerp(sandB, r === 6 ? .6 : .2);
          if (y < B + 1.6) col.lerp(wet, Math.min(1, (B + 1.6 - y) / 2.2) * .85);
          Cc.push(col.r, col.g, col.b);
        }
      }
      const n = c1 - c0 + 1;
      for (let k = 0; k + 1 < n; k++) for (let r = 0; r + 1 < ROWS; r++) {
        const i0 = k * ROWS + r, i1 = i0 + 1, j0 = i0 + ROWS, j1 = j0 + 1;
        I.push(i0, j0, i1, i1, j0, j1);
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(Cc, 3)); g.setIndex(I);
      g.computeVertexNormals(); g.computeBoundingSphere();
      // (the face's winding: its normals out to sea; turned if the first quad's normal points inland)
      const nn = g.attributes.normal; if (nn.getX(ROWS + 2) * cols[c0].nx + nn.getZ(ROWS + 2) * cols[c0].nz > 0) { const ix = g.index.array; for (let k = 0; k < ix.length; k += 3) { const t = ix[k + 1]; ix[k + 1] = ix[k + 2]; ix[k + 2] = t; } g.computeVertexNormals(); }
      const m = new THREE.Mesh(own(g), mat); m.name = 'Sand cliff'; m.castShadow = false; m.receiveShadow = true; G.add(m);
      tri += I.length / 3;
    }
    tris['sand cliff'] = tri;
  }

  /** ([10 Dec look plan 2.4] the coast road's lookouts) A pull-off on Route des Dunes' sea side: a packed-sand apron, a
   *  low dry-stone wall at its far edge, two benches and a post. */
  function lookout(spec) {
    const e = edgeBy('Route des Dunes'); if (!e) return;
    const i = nearestI(e, local(spec.at[0], spec.at[1])), p = at(e, i), hw = wOf(e) / 2, yaw = Math.atan2(p.dx, p.dz);
    const sd = p.nx < 0 ? 1 : -1;   // (the sea side: west)
    const O = (off, along) => ({ x: p.x + p.nx * sd * off + p.dx * along, z: p.z + p.nz * sd * off + p.dz * along });
    const c = O(hw + 6.5, 0);
    S.color('#c9ad83'); S.box(c.x, p.y - 1.5, c.z, 11, 1.52, 30, yaw);
    for (const al of [-15.5, 15.5]) { const q = O(hw + 6.5, al); S.color('#c2a57b'); S.box(q.x, p.y - 1.5, q.z, 9, 1.4, 4, yaw + (al > 0 ? .25 : -.25) * sd); }
    for (let k = -6; k <= 6; k++) { const q = O(hw + 12.4, k * 2.1), hh = .55 + .12 * hash(k + 3); S.color(['#e2cda6', '#d8c19a', '#e8d6b2'][(k + 6) % 3]); /* ([10 Dec] pale limestone: it had read as a dark bar in its own shade) */ S.box(q.x, p.y - .2, q.z, .7, hh + .2, 2.08, yaw + (hash(k) - .5) * .08); }
    for (const al of [-5, 5]) { const q = O(hw + 10.2, al); S.color('#6e5740'); S.box(q.x, p.y + .42, q.z, .45, .06, 1.8, yaw); for (const e2 of [-.7, .7]) { const qq = O(hw + 10.2, al + e2); S.box(qq.x, p.y, qq.z, .38, .42, .1, yaw); } }
    { const q = O(hw + 3.2, -11); S.color('#5e4a38'); S.cylinder(q.x, p.y, q.z, .07, 1.5, 6); S.color('#e2d6bd'); S.box(q.x, p.y + 1.1, q.z, .08, .55, .8, yaw + Math.PI / 2); }
    clear(c.x, c.z, 18);
  }

  /** ([10 Dec look plan 5.3] the dry scrub on the escarpment's fans and round the oasis's edge): a few hundred low
   *  bushes, each a squashed lumpy ball, sage, olive and straw, in ~700 m pieces shown within 1.1 km. */
  const scrubSpots = [];
  function scrubAt(list) { for (const [la, lo, s0] of list || []) { const q = local(la, lo), g = H(q.x, q.z); if (g != null && offWay(q.x, q.z, 3)) scrubSpots.push({ x: q.x, y: g, z: q.z, s: s0 }); } }

  /** ([10 Dec, desert pass 3] the oasis's edge) Reeds and papyrus round the pool (instanced clumps), a stepped stone
   *  edge on the temple's side, walled garden plots, a well with its sweep. */
  const reedSpots = [], smokeSrc = [];
  function oasisEdge(l) {
    for (const [la, lo, s0, pap] of l.reeds || []) { const q = local(la, lo), g = H(q.x, q.z); if (g != null) reedSpots.push({ x: q.x, y: g - .1, z: q.z, s: s0, pap: !!pap }); }
    // the stone edge: steps down to the water between two points per station (the water's edge, 12 % out)
    const B = (l.basin || []).map(([a, o, ai, oi]) => ({ w: local(a, o), o: local(ai, oi) }));
    for (let k = 0; k + 1 < B.length; k++) {
      const a = B[k], b = B[k + 1], mx = (a.w.x + b.w.x) / 2, mz = (a.w.z + b.w.z) / 2, ox = (a.o.x + b.o.x) / 2 - mx, oz = (a.o.z + b.o.z) / 2 - mz, ol = Math.hypot(ox, oz) || 1;
      const len = Math.hypot(b.w.x - a.w.x, b.w.z - a.w.z) + .2, yaw = Math.atan2(b.w.x - a.w.x, b.w.z - a.w.z), top = H(a.o.x, a.o.z) ?? 7;
      for (let st = 0; st < 5; st++) { const f = st / 5, x = mx + ox / ol * (ol * f), z = mz + oz / ol * (ol * f), y = 4.6 + (top - 4.6) * (st + 1) / 5; S.color(st % 2 ? '#cdb08a' : '#c2a37b'); S.box(x, 3.8, z, len, y - 3.8, ol / 5 + .1, yaw); }
    }
    // the gardens: low mud walls round each plot, the crop inside in rows (green, a ripening one gold)
    for (const [la, lo, deg, kind] of l.plots || []) {
      const c = local(la, lo), yaw = deg * Math.PI / 180, cy = Math.cos(yaw), sy = Math.sin(yaw), g = H(c.x, c.z); if (g == null) continue;
      const P = (u, v) => ({ x: c.x + u * cy - v * sy, z: c.z + u * sy + v * cy }), half = 7.2;
      for (const [u, v, alongU] of [[0, -half, true], [0, half, true], [-half, 0, false], [half, 0, false]]) { const q = P(u, v); S.color('#9c7f5c'); S.box(q.x, (H(q.x, q.z) ?? g) - .3, q.z, alongU ? .6 : 14.4, .85, alongU ? 14.4 : .6, yaw + Math.PI / 2); }
      const cropC = ['#5f7a33', '#6f8a3a', '#b4a046'][kind % 3];
      for (let r = 0; r < 9; r++) { const q = P(-6 + r * 1.5, 0); S.color(cropC); S.box(q.x, (H(q.x, q.z) ?? g) - .1, q.z, .7, .45 + .2 * hash(r + kind), 12.6, yaw + Math.PI / 2); }
      clear(c.x, c.z, 11);
    }
    // the well: its stone ring, the sweep (a post, the long pole on its pivot, the counterweight, the bucket on its rope)
    if (l.well) {
      const c = local(l.well[0], l.well[1]), g = H(c.x, c.z) ?? 6;
      S.color('#b89a72'); S.cylinder(c.x, g - .3, c.z, 1.3, 1.1, 12, 1.25); S.color('#2a2420'); S.cylinder(c.x, g + .75, c.z, .95, .06, 12, .95);
      const px = c.x + 2.4, pz = c.z; S.color('#5e4a38'); S.cylinder(px, g - .2, pz, .14, 3.4, 6, .12);
      const a = V(px - 4.2, g + 4.6, pz), b = V(px + 2.6, g + 1.6, pz); S.beam(a, b, .12, .12);
      S.color('#8a7a66'); S.box(b.x, b.y - .5, b.z, .7, .6, .7);
      S.color('#c8b48c'); S.beam(a, V(c.x, g + 1.8, c.z), .03, .03); S.color('#6e5740'); S.cylinder(c.x, g + 1.4, c.z, .2, .4, 8, .25);
      clear(c.x, c.z, 5);
    }
  }
  function campLife(l) {
    if (l.fire) {
      const c = local(l.fire[0], l.fire[1]), g = H(c.x, c.z) ?? 6;
      for (let k = 0; k < 9; k++) { const a = k / 9 * TAU; S.color(k % 2 ? '#6a5f52' : '#7d7062'); S.box(c.x + Math.cos(a) * .75, g - .1, c.z + Math.sin(a) * .75, .32, .28, .28, a); }
      S.color('#3a2a1e'); for (let k = 0; k < 3; k++) { const a = k * 2.1; S.beam(V(c.x - Math.cos(a) * .55, g + .08, c.z - Math.sin(a) * .55), V(c.x + Math.cos(a) * .55, g + .25, c.z + Math.sin(a) * .55), .12, .12); }
      S.color('#2a2420'); S.cylinder(c.x, g - .02, c.z, .55, .05, 10, .55);
      glows.push({ x: c.x, y: g + .5, z: c.z, size: 2.2, color: '#ff8a3a' });
      for (let k = 0; k < 40; k++) smokeSrc.push([c.x + (rand() - .5) * .4, g + .4, c.z + (rand() - .5) * .4, rand(), rand()]);
      clear(c.x, c.z, 4);
    }
    for (const [la, lo, deg] of l.goods || []) { const q = local(la, lo), g = H(q.x, q.z); if (g != null && offWay(q.x, q.z, 3)) putKit('lv_dgoods', place(q.x, g - .05, q.z, deg * Math.PI / 180)); }
    if (l.tether?.length === 2) {
      const [a, b] = l.tether.map(([la, lo]) => local(la, lo)), ga = H(a.x, a.z) ?? 6, gb = H(b.x, b.z) ?? 6;
      S.color('#5e4a38'); S.cylinder(a.x, ga - .2, a.z, .06, 1.2, 5, .05); S.cylinder(b.x, gb - .2, b.z, .06, 1.2, 5, .05);
      S.color('#c8b48c'); S.beam(V(a.x, ga + .9, a.z), V(b.x, gb + .9, b.z), .03, .03);
    }
  }

  const flyers = [], devils = [];
  let spec = null, box = null, state = 'idle', lastCheck = -1e9;
  function buildSpec(l) {
      setTrim(S, null);
      const wd = (l.windDeg || 20) * Math.PI / 180, o0 = local(44.36, -3.48), o1 = local(44.36 + Math.cos(wd) * 1e-3, -3.48 + Math.sin(wd) * 1e-3 / Math.cos(44.36 * Math.PI / 180)), wl = Math.hypot(o1.x - o0.x, o1.z - o0.z) || 1;
      windV = { x: (o1.x - o0.x) / wl, z: (o1.z - o0.z) / wl };
      count('mesas', () => { for (const m of l.mesas || []) mesa(m); });
      count('tombs', () => (l.tombs || []).forEach((t, k) => tomb(t, k)));
      count('city', () => {
        if (l.colonnade) colonnade(l.colonnade);
        if (l.arch) arch(l.arch);
        if (l.theatre) theatre(l.theatre);
        if (l.ruinTemple) ruinTemple(l.ruinTemple);
        for (const [la, lo, deg] of l.drums || []) { const q = local(la, lo); if (offWay(q.x, q.z, 4)) drum(q.x, q.z, deg * Math.PI / 180, 2 + hash(la * 1e4) * 2.5, .8, Math.round(deg)); }
        if (l.statue) statue(l.statue);
        if (l.city) cityStubs(l.city);
      });
      count('temple', () => { if (l.temple) temple(l.temple); (l.obelisks || []).forEach(([la, lo], k) => { const q = local(la, lo); obelisk(q.x, q.z, k < 2 ? 15 : 21, k); }); });
      count('head', () => { if (l.head) head(l.head); });
      count('camp', () => {
        (l.tents || []).forEach(([la, lo, deg], k) => { const q = local(la, lo); tent(q.x, q.z, deg * Math.PI / 180, k); });
        (l.camels || []).forEach(([la, lo, deg, kn], k) => { const q = local(la, lo); camel(q.x, q.z, deg * Math.PI / 180, !!kn, k); });
      });
      count('wreck', () => { if (l.wreck) wreck(l.wreck); });
      count('oasis edge', () => oasisEdge(l));
      for (const [la, lo, h, r] of l.birds || []) { const q = local(la, lo); flyers.push([q.x, (H(q.x, q.z) ?? 30) + h, q.z, r, (hash(q.x) < .5 ? -1 : 1) * (6 / r + .02), hash(q.z) * TAU, 1.7]); }
      for (const [la, lo, h, r] of l.doves || []) { const q = local(la, lo); flyers.push([q.x, (H(q.x, q.z) ?? 6) + h, q.z, r, (hash(q.z * 3) < .5 ? -1 : 1) * (9 / r + .1), hash(q.x * 3) * TAU, .45]); }
      for (const [la, lo] of l.devils || []) { const q = local(la, lo); devils.push([q.x, H(q.x, q.z) ?? 20, q.z, hash(q.x + q.z) * 50]); }
      count('camp life', () => campLife(l));
      count('lookouts', () => (l.lookouts || []).forEach(lookout));
      if (l.seaCliff) { try { seaCliff(l.seaCliff); } catch (err) { console.warn(`Désert sand cliff: ${err.message}`); } }
      scrubAt(l.scrub);
      count('boardwalk', () => { if (l.boardwalk) boardwalk(l.boardwalk); });
      count('race', () => { if (l.race) raceDay(l.race); });
      for (const [la, lo, h] of l.palms || []) { const q = local(la, lo), g = H(q.x, q.z); if (g != null && offWay(q.x, q.z, 3)) palmSpots.push({ x: q.x, y: g - .1, z: q.z, hgt: h }); }
      for (const [la, lo, h] of l.spouts || []) { const q = local(la, lo), g = H(q.x, q.z); if (g == null) continue; for (let k = 0; k < 22; k++) spouts.push([q.x + (rand() - .5) * 40, g + .3 + rand() * 1.2, q.z + (rand() - .5) * 40, rand(), 6 + rand() * 6, 30 + rand() * 40, 2.6 + rand() * 3.4]); }   // ([10 Dec look plan 6.3] bigger, slower plumes: seen from the trails)
      for (const [la, lo, r, road] of l.fog || []) { const q = local(la, lo); fogs.push({ x: q.x, z: q.z, r, road: !!road }); }
  }
  const models = {
    lv_desert(l) {
      // (the spec kept; the desert is built when the rider comes within LOAD_M of its box: load())
      spec = l;
      const pts = [...(l.seaCliff || []).map(([a, o]) => local(a, o)), ...(l.mesas || []).map((m) => local(m.c[0], m.c[1])), ...(l.city || []).map(([a, o]) => local(a, o))];
      if (pts.length) box = [Math.min(...pts.map((q) => q.x)) - 800, Math.min(...pts.map((q) => q.z)) - 800, Math.max(...pts.map((q) => q.x)) + 800, Math.max(...pts.map((q) => q.z)) + 800];
    },
  };

  // ([10 Dec, audit item 2] one plant material for the reeds and the scrub: one shader program, not two)
  let foliage = null;
  const foliageMat = () => (foliage && owned.includes(foliage) ? foliage : (foliage = own(litMaterial({ side: THREE.DoubleSide }, 'foliage'))));
  function finishBuild() {
      host.lvDesertStats = tris;
      // the kit's sites: each three merged meshes by distance (the trim sheet's sandstone on the stone, where it's on)
      for (const [key, list] of sites) {
        const lods = [0, 1, 2].map((lv) => {
          let n = 0; const geos = list.map(([nm, m]) => { const g = kit(lv ? `${nm}-lod${lv}` : nm) || kit(nm); n += g.attributes.position.count; return [g, m]; });
          const P = new Float32Array(n * 3), N = new Float32Array(n * 3), Cc = new Float32Array(n * 3), TR = new Float32Array(n * 2), UV = new Float32Array(n * 2);
          const v = new THREE.Vector3(), nn = new THREE.Vector3(), m3 = new THREE.Matrix3(); let o = 0;
          for (const [g, m] of geos) {
            m3.getNormalMatrix(m); const sc = m.getMaxScaleOnAxis(), gp = g.attributes.position, gn = g.attributes.normal, gc = g.attributes.color, gt = g.attributes.aTrim, gu = g.attributes.uv;
            for (let i = 0; i < gp.count; i++, o++) {
              v.fromBufferAttribute(gp, i).applyMatrix4(m); nn.fromBufferAttribute(gn, i); if (nn.lengthSq() < .25) nn.set(0, 1, 0); nn.applyMatrix3(m3).normalize();   // (a degenerate face's zero normal: up, not NaN)
              P.set([v.x, v.y, v.z], o * 3); N.set([nn.x, nn.y, nn.z], o * 3); Cc.set([gc.getX(i), gc.getY(i), gc.getZ(i)], o * 3);
              TR[o * 2] = gt ? gt.getX(i) : 0; TR[o * 2 + 1] = -1000; UV[o * 2] = gu ? gu.getX(i) * sc : 0; UV[o * 2 + 1] = gu ? gu.getY(i) * sc : 0;
            }
          }
          const g = new THREE.BufferGeometry();
          g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('color', new THREE.BufferAttribute(Cc, 3));
          g.setAttribute('aTrim', new THREE.BufferAttribute(TR, 2)); g.setAttribute('uv', new THREE.BufferAttribute(UV, 2));
          g.computeBoundingSphere();
          const mesh = new THREE.Mesh(own(g), host.lvTrimMaterial || host.solidMaterial); mesh.name = `Désert kit ${key}${lv ? ` lod${lv}` : ''}`; mesh.castShadow = lv === 0; mesh.receiveShadow = true;
          G.add(mesh); tris[`kit ${key} lod${lv}`] = n / 3;
          return mesh;
        });
        const bs = lods[0].geometry.boundingSphere;
        addLod({ x: bs.center.x, z: bs.center.z, r: bs.radius, bands: lods.map((m, i) => [m, LOD_M[i], LOD_M[i + 1]]) });
      }
      const uTime = host.uniforms?.uTime || { value: 0 };
      for (const [R, name] of rocks) { const m = R.mesh(redRockMaterial(), name); if (m) { G.add(m); own(m.geometry); tris[`rock: ${name}`] = R.tris; } }
      if (palmSpots.length) {
        let models = null; try { models = plantModels(); } catch (err) { console.warn(`Désert palms: ${err.message}`); }
        const g = models?.palm;
        if (g) {
          const mat = own(litMaterial({ vertexColors: true }, 'foliage'));
          g.computeBoundingBox(); const h0 = g.boundingBox.max.y || 1;
          const im = new THREE.InstancedMesh(own(g), mat, palmSpots.length); im.name = 'Oasis palms';
          const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), pos = new THREE.Vector3(), col = new THREE.Color();
          palmSpots.forEach((p, i) => {
            const f = p.hgt / h0; q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), hash(p.x * .1 + p.z) * TAU);
            m4.compose(pos.set(p.x, p.y, p.z), q, sc.set(f * (.9 + .2 * hash(p.z)), f, f * (.9 + .2 * hash(p.x)))); im.setMatrixAt(i, m4);
            im.setColorAt(i, col.setHSL(.2 + .05 * hash(p.x), .3, .78 + .15 * hash(p.x + p.z)));
          });
          im.computeBoundingSphere(); G.add(im); tris['palms'] = palmSpots.length;
          addLod({ x: im.boundingSphere.center.x, z: im.boundingSphere.center.z, r: im.boundingSphere.radius, bands: [[im, 0, 2500]] });   // ([10 Dec, audit item 3] not drawn from Kerbrume)
        }
      }
      if (reedSpots.length) {
        // a clump: nine thin blades leaning out, papyrus with a tuft on top (its own instance colour), drawn both sides
        const P = [], N = [];
        for (let k = 0; k < 9; k++) {
          const a = k / 9 * TAU + hash(k) * .5, lean = .12 + .1 * hash(k + 3), h = 1.4 + hash(k + 5) * 1.2, r = .12 + .1 * hash(k + 7);
          const bx = Math.cos(a) * r, bz = Math.sin(a) * r, tx = Math.cos(a) * (r + lean * h), tz = Math.sin(a) * (r + lean * h), wx = -Math.sin(a) * .035, wz = Math.cos(a) * .035;
          P.push(bx - wx, 0, bz - wz, bx + wx, 0, bz + wz, tx, h, tz); N.push(Math.cos(a) * .3, .95, Math.sin(a) * .3, Math.cos(a) * .3, .95, Math.sin(a) * .3, Math.cos(a) * .3, .95, Math.sin(a) * .3);
        }
        const g0 = new THREE.BufferGeometry(); g0.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g0.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
        const mat = foliageMat();
        const im = new THREE.InstancedMesh(own(g0), mat, reedSpots.length); im.name = 'Oasis reeds';
        const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), pos = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), col = new THREE.Color();
        reedSpots.forEach((p, i) => { q.setFromAxisAngle(up, hash(p.x * .7 + p.z) * TAU); m4.compose(pos.set(p.x, p.y, p.z), q, sc.set(p.s * 1.3, p.s * (p.pap ? 1.6 : 1.1), p.s * 1.3)); im.setMatrixAt(i, m4); im.setColorAt(i, col.set(p.pap ? '#5d7a2e' : hash(p.x) < .4 ? '#8e8a4a' : '#6f8436')); });
        im.computeBoundingSphere(); G.add(im);
        addLod({ x: im.boundingSphere.center.x, z: im.boundingSphere.center.z, r: im.boundingSphere.radius, bands: [[im, 0, 900]] });
        tris['reeds'] = reedSpots.length * 9;
      }
      if (flyers.length) {
        // one bird: a body and two swept wings (x across, z forward), a metre-scale shape scaled by aP.w
        const shape = [[0, 0, .6, -.12, 0, -.5, .12, 0, -.5], [0, 0, .25, -1.6, 0, -.25, 0, 0, -.15], [0, 0, .25, 1.6, 0, -.25, 0, 0, -.15], [0, 0, -.45, -.25, 0, -.85, .25, 0, -.85]];
        const n = flyers.length * 12, P = new Float32Array(n * 3), AC = new Float32Array(n * 3), AP = new Float32Array(n * 4);
        flyers.forEach((f, i) => { for (let v = 0; v < 12; v++) { const t = shape[v / 3 | 0], o = (v % 3) * 3, k = i * 12 + v; P.set([t[o], t[o + 1], t[o + 2]], k * 3); AC.set(f.slice(0, 3), k * 3); AP.set(f.slice(3, 7), k * 4); } });
        const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('aC', new THREE.BufferAttribute(AC, 3)); g.setAttribute('aP', new THREE.BufferAttribute(AP, 4));
        g.boundingSphere = new THREE.Sphere(new THREE.Vector3(...flyers[0].slice(0, 3)), 1e5);
        const m = new THREE.Mesh(own(g), own(birdMaterial(uTime))); m.name = 'Desert birds'; m.frustumCulled = false; G.add(m); tris['birds'] = n / 3;
      }
      if (devils.length) {
        const cone = new THREE.CylinderGeometry(48, 7, 200, 18, 6, true); cone.translate(0, 100, 0);
        const parts = devils.map((d) => { const c = cone.clone(); const a = new Float32Array(c.attributes.position.count * 4); for (let i = 0; i < a.length; i += 4) a.set(d, i); c.setAttribute('aC', new THREE.BufferAttribute(a, 4)); return c; });
        let P = [], U = [], A = [], I = [], base = 0;
        for (const c of parts) { P.push(...c.attributes.position.array); U.push(...c.attributes.uv.array); A.push(...c.attributes.aC.array); I.push(...Array.from(c.index.array, (x) => x + base)); base += c.attributes.position.count; c.dispose(); }
        cone.dispose();
        const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('aC', new THREE.Float32BufferAttribute(A, 4)); g.setIndex(I);
        const m = new THREE.Mesh(own(g), own(devilMaterial(uTime))); m.name = 'Dust devils'; m.frustumCulled = false; m.renderOrder = 4; G.add(m); tris['dust devils'] = I.length / 3;
      }
      if (smokeSrc.length) {
        const g = new THREE.BufferGeometry(), P = new Float32Array(smokeSrc.length * 3), A = new Float32Array(smokeSrc.length * 2);
        smokeSrc.forEach((s0, k) => { P.set(s0.slice(0, 3), k * 3); A.set(s0.slice(3, 5), k * 2); });
        g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('aSeed', new THREE.BufferAttribute(A, 2));
        g.computeBoundingSphere(); g.boundingSphere.radius += 40;
        const m = new THREE.Points(own(g), own(smokeMaterial(uTime, windV))); m.name = 'Camp smoke'; m.renderOrder = 3; G.add(m);
      }
      if (scrubSpots.length) {
        const g0 = new THREE.IcosahedronGeometry(1, 0); const pa = g0.attributes.position;
        for (let i = 0; i < pa.count; i++) { const k = hash(pa.getX(i) * 7.1 + pa.getY(i) * 3.3 + pa.getZ(i)); pa.setXYZ(i, pa.getX(i) * (1 + .25 * k), Math.max(-.2, pa.getY(i)) * .62 + .18, pa.getZ(i) * (1.1 - .2 * k)); }
        g0.computeVertexNormals();
        const mat = foliageMat(), cols = [C('#8b8a62'), C('#79804f'), C('#a39a6e'), C('#9c8b5c'), C('#6f7448')];
        const pieces = new Map();
        for (const p of scrubSpots) { const k = `${Math.floor(p.x / 700)},${Math.floor(p.z / 700)}`; (pieces.get(k) || pieces.set(k, []).get(k)).push(p); }
        const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), pos = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
        for (const list of pieces.values()) {
          const im = new THREE.InstancedMesh(own(g0.clone()), mat, list.length); im.name = 'Desert scrub';
          list.forEach((p, i) => { q.setFromAxisAngle(up, hash(p.x + p.z * 3) * TAU); m4.compose(pos.set(p.x, p.y - .15, p.z), q, sc.set(p.s * (1 + .4 * hash(p.x)), p.s * (.7 + .5 * hash(p.z)), p.s * (1 + .4 * hash(p.x * 2)))); im.setMatrixAt(i, m4); im.setColorAt(i, cols[Math.floor(hash(p.x * .3 + p.z) * cols.length) % cols.length]); });
          im.computeBoundingSphere(); G.add(im);
          const bs = im.boundingSphere; addLod({ x: bs.center.x, z: bs.center.z, r: bs.radius, bands: [[im, 0, 1100]] });
        }
        tris['scrub'] = scrubSpots.length * 20;
      }
      if (spouts.length) {
        const g = new THREE.BufferGeometry(), P = new Float32Array(spouts.length * 3), A = new Float32Array(spouts.length * 4);
        spouts.forEach((s, k) => { P.set(s.slice(0, 3), k * 3); A.set(s.slice(3, 7), k * 4); });
        g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('aSeed', new THREE.BufferAttribute(A, 4));
        g.computeBoundingSphere(); g.boundingSphere.radius += 80;
        const m = new THREE.Points(own(g), own(sandMaterial(uTime, windV))); m.name = 'Blowing sand'; m.renderOrder = 3; G.add(m); tris['sand points'] = spouts.length;
      }
      // ([10 Dec look plan 4] in the photo look the sea fog is the post pass's (post.js seaFog: a height fog over the
      //  water drifting in over the coast road, a bank on the horizon) — no sheets; otherwise only the banks offshore, the
      //  flat patches over the road gone)
      if (fogs.length && !host.photo) {
        const sea = own(fogMaterial(uTime, .75)), road = own(fogMaterial(uTime, .2));
        for (const f of fogs) {
          if (f.road) continue;
          for (const [dy, s] of f.road ? [[2.6, 1], [6.5, .85]] : [[2, 1], [7, .9], [14, .75]]) {
            const g = new THREE.PlaneGeometry(f.r * 2 * s, f.r * 2 * s, f.road ? 14 : 4, f.road ? 14 : 4); g.rotateX(-Math.PI / 2);
            if (f.road) { const pa = g.attributes.position; for (let i = 0; i < pa.count; i++) { const h = H(f.x + pa.getX(i), f.z + pa.getZ(i)), hr = L.wayDist && L.wayDist(f.x + pa.getX(i), f.z + pa.getZ(i), 12) < 12 ? (h ?? 0) + 1.2 : h; pa.setY(i, Math.max(.4, hr ?? 0)); } }   // (over the road's embankment too)
            const m = new THREE.Mesh(own(g), f.road ? road : sea); m.position.set(f.x, f.road ? dy : .4 + dy, f.z); m.name = f.road ? 'Sea fog (coast road)' : 'Sea fog'; m.renderOrder = 9; G.add(m);   // (after the sea's surface: drawn before it, the water covered it)
          }
        }
        tris['fog sheets'] = fogs.length;
      }
      if (crowd.length) {
        import('../../life/figures/people.js').then(({ staticCrowdMesh, figureMaterial, randomLook, CLIP, clipRate }) => {
          const r2 = randomSequence(9092), mat = own(figureMaterial(uTime)), pieces = new Map();
          for (const p of crowd) { const k = `${Math.floor(p.x / PIECE_M)},${Math.floor(p.z / PIECE_M)}`; (pieces.get(k) || pieces.set(k, []).get(k)).push(p); }
          for (const list of pieces.values()) {
            const people = list.map((p) => { const clip = [CLIP.cheer, CLIP.clap, CLIP.wave, CLIP.idle, CLIP.cheer][Math.floor(r2() * 5)]; return { look: randomLook(r2, { kids: .15, jackets: 0 }), ...p, clip, phase: r2(), rate: clipRate(clip) }; });
            const near = staticCrowdMesh(people, mat, 'Désert crowd'), far = staticCrowdMesh(people, mat, 'Désert crowd (far)', 'far');
            for (const m of [near, far]) { own(m.geometry); G.add(m); }
            const c = near.boundingSphere.center;
            addLod({ x: c.x, z: c.z, r: near.boundingSphere.radius, bands: [[near, 0, CROWD_LO_M], [far, CROWD_LO_M, CROWD_FAR_M]] });
          }
          tris['race: people'] = crowd.length;
        }).catch((err) => console.warn(`Désert crowd: ${err.message}`));
      }
  }

  const LOAD_M = 3000, DROP_M = 5000;
  host.lvDesertDebug = () => ({ state, sites: [...sites.keys()], kits: kitSet?.names, err: host._desertErr });
  const distTo = (p) => (box ? Math.hypot(Math.max(box[0] - p.x, 0, p.x - box[2]), Math.max(box[1] - p.z, 0, p.z - box[3])) : 1e9);
  const pause = () => new Promise((r) => setTimeout(r, 0));
  /** Build the desert: its kits fetched, the pieces built a section at a time (a pause between: no long frame), merged into
   *  its own meshes under its own group. */
  async function load() {
    state = 'loading'; host.lvDesertBusy = true;
    try {
      if (spec.kits?.length) kitSet = await loadKits(spec.kits);
      if (state !== 'loading') { kitSet?.dispose(); kitSet = null; return; }
      G = new THREE.Group(); G.name = 'Désert du Nord'; host.group.add(G);
      S = new MeshBuilder({ aTrim: 2 }); S.cur.aTrim = [0, -1000]; glows = []; owned = []; lodsAdded = []; rand = randomSequence(9091);
      for (const a of [rocks, palmSpots, crowd, spouts, fogs, scrubSpots, reedSpots, smokeSrc, flyers, devils]) a.length = 0;
      sites.clear(); tombCliff = null;
      await pause();
      buildSpec(spec);
      await pause();
      finishBuild();
      if (S.count) {
        projectTrimUVs(S);
        const g = S.geometry(); S.free();
        const parts = g.index && g.index.count > 3000 ? splitGeometryByCell(g, 1000) : [[null, g]];
        if (parts.length > 1) g.dispose();
        for (const [key, pg] of parts) { releaseAfterUpload(packGeometry(pg)); const m = new THREE.Mesh(own(pg), host.lvTrimMaterial || host.solidMaterial); m.name = `Désert${key ? ' ' + key : ''}`; G.add(m); }
      }
      const gl = host.addGlows(glows, 'Désert lamps');
      if (gl) { host.group.remove(gl); G.add(gl); owned.push(gl.geometry); }
      state = 'live';
    } catch (err) { console.warn(`Désert: ${err.message}`); host._desertErr = String(err.stack || err); state = 'failed'; }
    finally { host.lvDesertBusy = false; S = ctx.S; glows = ctx.glows; }
  }
  /** Release everything the desert built (its meshes, materials, kits, LOD entries, its night lamps). */
  function unload() {
    if (G) { host.group.remove(G); const lamps = new Set(G.children); if (host.nightOnly) host.nightOnly = host.nightOnly.filter((m) => !lamps.has(m)); }
    for (const x of owned) x.dispose?.();
    if (host.distanceLods && lodsAdded.length) { const drop = new Set(lodsAdded); host.distanceLods = host.distanceLods.filter((e) => !drop.has(e)); }
    kitSet?.dispose(); kitSet = null; owned = []; lodsAdded = []; G = null; state = 'idle';
    for (const a of [rocks, palmSpots, crowd, spouts, fogs, scrubSpots, reedSpots, smokeSrc, flyers, devils]) a.length = 0;
    sites.clear();
  }

  return {
    models,
    finish() { /* (built near the rider: tick) */ },
    tick(time) {
      if (!spec || !host.camera || state === 'loading' || time - lastCheck < 1) return;
      lastCheck = time;
      const d = distTo(host.camera.position);
      if (state === 'idle' && d < LOAD_M) load();
      else if (state === 'live' && d > DROP_M) unload();
    },
    /** (QC and stills: build now if the camera is near, and wait) */
    async ready() { if (spec && host.camera && state === 'idle' && distTo(host.camera.position) < LOAD_M) await load(); },
  };
}
