// An old street closed on both sides: houses with real depth side by side at the back of the pavement, the pavement and the street's slabs, what stands there, strings of lights over it. [finish pilot, 19 Dec 2026]
// (owner's picture of an Italian street at low sun: "the end graphics finality goal". The houses and things: tools/blender/town/town.py → models/town/town-it.json; their surfaces: tools/town_textures.py)
//
//   "oldTown": { "stretches": [{ "fromM", "toM", "sides": ["left","right"], "roadM": 3.5, "walkM": 3, "gaps": [[fromM, toM, "left"]], "houses": [names] }], "seed": 1, "strings": [[fromM, toM, everyM]], "things": true }
//
//                 "without": ["vespa"] [kotor treatment]: things that never stand there
//                 "dressed": true [sydney treatment]: the houses' stone in clean dressed blocks, not its cloudy grain
//                 "lamplit": { "k": 1, "up": .05 } [marrakech treatment]: in a scene with cityBlocks.streetLight its walls take the light of the whole city's lamps (stylized-terrain.js lightStreet) in place of its own few lanterns'; up: how fast that falls off with height, per m
//                 a stretch with "even": true [sydney treatment]: all its houses of one height (lengths of one long building)
//   const K = await loadTown('models/town/town-it.json')
//   const plan = planOldTown(cfg, { frameAt, index, dist, K, solid = [] })              pure: { houses, things, walks, strings, clear(b) } — clear: the map's buildings that stand where the new ones do
//   const town = new OldTown(parent, K, plan, { cfg, low, sky })      town.tick(camera) · town.topAt(s, lat) (the pavement's top, for the people on it) · town.dispose()
//
// All houses and things: one BatchedMesh, three levels of detail. All walls share one material: eight tiling surfaces in one texture array, worn by place (damp at the foot, streaks under the eaves, plaster fallen from the brick).
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';
import { StreetLight } from './street-light.js';
import { MeshoptSimplifier } from '../../../../vendor/meshopt_simplifier.module.js';
import { compactGeometry } from '../core/geo-lod.js';
import { roadNear } from '../core/geo.js';
import { lightUploads } from '../core/batch-upload.js';

/** [sydney treatment, 23 Dec 2026] A level packed by tools/pack_town.py ("d": 1): steps from number to number, first all x, then all y …; low bytes, then high ones. → the same bytes as before it was packed        pure */
export function unstep(t, w, n) {
  const b = Uint8Array.from(atob(t), (c) => c.charCodeAt(0)), N = b.length / w, V = w === 2 ? Uint16Array : Uint8Array, out = new V(N), m = N / n;
  for (let j = 0; j < n; j++) for (let i = 0, a = 0; i < m; i++) { const k = j * m + i; a = a + (w === 2 ? b[k] | b[N + k] << 8 : b[k]) & (w === 2 ? 65535 : 255); out[i * n + j] = a; } return out.buffer;
}
const PACK = { p: [2, 4], m: [1, 4], c: [1, 4], k: [1, 4], i: [2, 1] };
const plain = (t, T) => { const b = Uint8Array.from(atob(t), (c) => c.charCodeAt(0)); return new T(b.buffer); };
const h01 = (a, b = 0) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
const N = 512, LAYERS = 12, ROAD_Y = .12, WALK = .13;   // (the road's mesh lies 0.12 m over the route's own line: the pavement's top is WALK above that)
/** how far a thing is drawn (m) */
const REACH = { tavolini: 150, vasi: 90, limoni: 130, cestino: 90, panca: 110, colonnino: 120, vespa: 130, bici: 100, ciuffo: 45, ciuffi: 55 };
const LOD_M = [34, 95];
/** [perf pass 3] A house far down the valley: [from m, how far any surface may move there (m)] — under a pixel, or two at the most in the haze —; past GONE m for each metre of its height it is under two pixels, and not drawn. */
const FAR = [[1500, 1], [4000, 3]], GONE = 900;
function farther(geos) {
  const g = geos.at(-1), n = g.index.count, out = []; let idx = Uint32Array.from(g.index.array); MeshoptSimplifier.useExperimentalFeatures = true;
  for (const [, e] of FAR) { const [s] = MeshoptSimplifier.simplify(idx, g.attributes.position.array, 3, 0, e, ['ErrorAbsolute', 'Prune']); if (s.length > 23 && s.length < idx.length * .85) { idx = s; out.push(compactGeometry(g, { index: { array: s }, userData: {} })); } else out.push(out.at(-1) || null); } void n; return out;
}

/** [route audit, 23 Dec 2026] A wall is one flat piece from window to window with its shade kept only at its corners, so the shade beside a frame
 *  ran metres out over the wall: a dark halo round every window. The corners of the big pieces now stay close to the lightest of them; reveals, sills and eaves keep theirs. */
export function evenShade(c, idx, p) {
  const best = new Uint8Array(c.length / 4);
  for (let t = 0; t < idx.length; t += 3) {
    const [a, b, d] = [idx[t], idx[t + 1], idx[t + 2]], e = [0, 1, 2].map((j) => p[b * 3 + j] - p[a * 3 + j]), f = [0, 1, 2].map((j) => p[d * 3 + j] - p[a * 3 + j]);
    const n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]], A = Math.hypot(...n); if (A < .3 || Math.abs(n[1]) > .3 * A) continue;
    const m = Math.max(c[a * 4 + 3], c[b * 4 + 3], c[d * 4 + 3]); for (const v of [a, b, d]) best[v] = Math.max(best[v], m);
  }
  for (let v = 0; v < best.length; v++) { const to = best[v] && Math.max(best[v] * .94, 168), q = c[v * 4 + 3]; if (to > q) c[v * 4 + 3] = q + (to - q) * .8; } return c;
}

/** path: one kit, or a list of them (a region's houses and town-things.json) */
/** [lofoten treatment] the tufts on a turf roof, gone under snow: small green triangles above the eaves (the roof's own plane is large)        pure */
export function shorn(idx, c, p) {
  const out = []; for (let t = 0; t < idx.length; t += 3) {
    const [a, b, d] = [idx[t], idx[t + 1], idx[t + 2]], e = [0, 1, 2].map((j) => p[b * 3 + j] - p[a * 3 + j]), f = [0, 1, 2].map((j) => p[d * 3 + j] - p[a * 3 + j]), A = Math.hypot(e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]);
    if (!(A < .16 && p[a * 3 + 1] > 1.8 && c[a * 4 + 1] > c[a * 4] * 1.04 && c[a * 4 + 1] > c[a * 4 + 2] * 1.35)) out.push(a, b, d);
  } return new Uint16Array(out);
}
export async function loadTown(path = 'models/town/town-it.json', { snow = 0 } = {}) {
  const at = (p) => new URL(`../../../../${p}`, import.meta.url), list = await Promise.all([path].flat().map(async (p) => (await fetch(at(p))).json())), out = new Map(), d = { surfaces: list[0].surfaces };
  for (const { assets } of list) for (const [name, a] of Object.entries(assets)) out.set(name, { name, w: a.w, h: a.h, floors: a.floors, lamps: a.lamps || [], rare: a.rare, things: a.things, geos: a.lods.map((L) => {
    const bytes = L.d ? (t, T) => new T(unstep(t, ...PACK[Object.keys(PACK).find((q) => L[q] === t)])) : plain;
    const P = bytes(L.p, Int16Array), p = new Float32Array(L.n * 3), g = new THREE.BufferGeometry(); for (let i = 0; i < L.n; i++) for (let j = 0; j < 3; j++) p[i * 3 + j] = P[i * 4 + j] / L.s;
    g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(bytes(L.m, Int8Array), 4, true)); g.setAttribute('aC', new THREE.BufferAttribute(evenShade(bytes(L.c, Uint8Array), bytes(L.i, Uint16Array), p), 4, true)); g.setAttribute('aK', new THREE.BufferAttribute(bytes(L.k, Uint8Array), 4, true)); g.setAttribute('aU', new THREE.BufferAttribute(new Float32Array(L.n * 2), 2));
    const I = bytes(L.i, Uint16Array); g.setIndex(new THREE.BufferAttribute(snow ? shorn(I, g.attributes.aC.array, p) : I, 1)); g.computeBoundingBox(); g.computeBoundingSphere(); return g;
  }) });
  try { await MeshoptSimplifier.ready; for (const a of out.values()) if (a.w > 0) a.far = farther(a.geos); } catch { /* without the simplifier: the lightest model at any distance, as before */ }
  return { get: (n) => out.get(n), houses: [...out.values()].filter((a) => a.w > 0), tex: await surfaces(at(d.surfaces).href) };
}

/** the surfaces picture → a texture array: colour, and height in alpha */
async function surfaces(url) {
  const im = await new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = url; }), data = new Uint8Array(N * N * 4 * LAYERS).fill(128);
  if (im) { const c = document.createElement('canvas'); c.width = N * 2; c.height = N * LAYERS; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0); for (let l = 0; l < LAYERS; l++) { const d = x.getImageData(0, l * N, N * 2, N).data; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const o = ((l * N + j) * N + i) * 4, a = (j * N * 2 + i) * 4; data[o] = d[a]; data[o + 1] = d[a + 1]; data[o + 2] = d[a + 2]; data[o + 3] = d[a + N * 4]; } } }
  const t = new THREE.DataArrayTexture(data, N, N, LAYERS); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
}

// ---------------------------------------------------------------------------------------------------------------- the material
const V_HEAD = /* glsl */`
  attribute vec4 aC; attribute vec4 aK; attribute vec2 aU; varying vec4 vTc; varying vec4 vTk; varying vec3 vTp; flat varying vec3 vTn; varying vec3 vTw; flat varying float vTs; flat varying float vTy; varying vec2 vTu; varying float vTr;`;
const F_HEAD = /* glsl */`
  ${HASH_GLSL}
  precision highp sampler2DArray;
  uniform sampler2DArray uTnTex; uniform vec3 uTnTop; uniform vec3 uTnHor; uniform vec3 uTnBounce; uniform float uTnWet; uniform float uTnWear; uniform float uTnDirt;
  varying vec4 vTc; varying vec4 vTk; varying vec3 vTp; flat varying vec3 vTn; varying vec3 vTw; flat varying float vTs; flat varying float vTy; varying vec2 vTu; varying float vTr;
  const float TN_SIZE[12] = float[12](3.1, 1.75, 2.4, 1.5, 1.15, 2.1, 2.7, 1., 1.9, 2.8, 2.2, 2.0);
  uniform vec4 uTnUnder;   // what shows where plaster has fallen: its colour, its surface
  vec3 tnBump = vec3(0.); float tnWear = 0.;
  // a lit room behind glass: a warm glow; a shop's (the brighter ones) has its shelves and what stands on them
  vec3 tnRoom(float lit) {
    vec2 q = vTp.xy + vTs * 37.; vec3 c = vec3(1., .56, .22) * .42 * (.45 + .75 * vn2(q * vec2(1.6, 1.1))); if (lit < .74) return c;
    float y = fract(vTp.y / .46) * .46, row = floor(vTp.y / .46), w = .13 + .1 * hw21(vec2(row, vTs * 91.)), i = floor(q.x / w), h = .10 + .24 * hw21(vec2(i, row + 7.)); float f = fract(q.x / w);
    c *= mix(.62, 1.25, smoothstep(.2, 2.8, vTp.y)); if (y < .035) return c * .22; if (y < h && f > .08 && f < .9 && hw21(vec2(i, row)) > .18) c = mix(c, mix(vec3(.30, .06, .04), mix(vec3(.05, .13, .12), vec3(.36, .22, .06), hw21(vec2(row, i))), hw21(vec2(i + 3., row))), .62) * (.6 + .5 * f); return c;
  }`;
const PAL = /* glsl */`
  uniform vec3 uTnTrim[12]; uniform float uTnTrims;   // a scene's own pairs of paint: doors and frames, rails and bands
  vec3 tnShut(float r) { if (uTnTrims > .5) return uTnTrim[int(min(r * uTnTrims, uTnTrims - 1.)) * 2]; return r < .24 ? vec3(.070, .105, .078) : r < .42 ? vec3(.135, .085, .055) : r < .58 ? vec3(.145, .185, .195) : r < .74 ? vec3(.17, .20, .145) : r < .88 ? vec3(.085, .105, .125) : vec3(.23, .205, .165); }
  vec3 tnCloth(float r) { if (uTnTrims > .5) return uTnTrim[int(min(r * uTnTrims, uTnTrims - 1.)) * 2 + 1]; return r < .3 ? vec3(.36, .055, .045) : r < .55 ? vec3(.06, .16, .11) : r < .8 ? vec3(.46, .26, .08) : vec3(.09, .14, .24); }`;

// [sydney treatment] "dressed": true: the stone surface as clean dressed blocks (courses 0.46 m high, each block a shade of its own, fine joints that fade with distance), in place of its cloudy grain
const DRESSED = /* glsl */`
        if (L == 0) k = mix(vec3(1.), k, .3);      // (and plaster freshly painted: scene "wear" says how old)
        if (L == 3) { k = mix(vec3(1.), vec3(dot(k, vec3(.333))), .20); if (an.y < .5) {
          vec2 b = vec2(an.z > an.x ? vTp.x : vTp.z, vTp.y) / vec2(1.04, .46); float row = floor(b.y); b.x += .5 * mod(row, 2.) + .22 * hw21(vec2(row, 5.)); vec2 id = vec2(floor(b.x), row), f = min(fract(b), 1. - fract(b)) * vec2(1.04, .46), px2 = max(fwidth(vTp.xy) + fwidth(vTp.zy), vec2(1e-4));
          float w = max(px2.x, px2.y) * .5, r = hw21(id + floor(vTs * 97.)), j = 1. - smoothstep(.008, .013 + w, min(f.x, f.y)); k *= mix(1., .90 + .19 * r, 1. - smoothstep(.15, .5, w)); k *= mix(vec3(1.), vec3(1.03, 1., .94), hw21(id + 13.)); k *= 1. - .34 * j * min(1., .013 / (.006 + w)) * (1. - smoothstep(35., 90., dist)); } }`;
// [hardknott treatment] "slate": true: walls of big square stones are laid in thin courses of slate instead, each stone a grey of its own
// [vallesagrado treatment] "earth": true: mud brick of its true size in a dry grey-brown, tiles faded by the sun, in place of the orange ones
const EARTH_IN = 'if (L == 8) sz = 1.15; ', EARTH_ON = ' if (L == 8 || L == 5) { float g_ = dot(k, vec3(.333)), v_ = vn2(vTp.xy * .55 + vTs * 31.) + vn2(vTp.zy * .55); k = mix(vec3(g_), k, L == 8 ? .46 : .74) * (L == 8 ? vec3(1.02, .98, .93) * (.86 + .20 * v_) : vec3(.90, .92, .94)); if (L == 8) c = mix(vec3(dot(c, vec3(.333))), c, .62); }';
// "earth": "lime" also limewashes a stone ground floor above its foot: white, cream or ochre by the house
const LIMED = ' if (L == 9 && an.y < .5 && vTp.y > .55 + .12 * vn2(vec2(vTp.x + vTp.z, 3.) * 2.3)) { L = 0; lay = 0.; buv = uv * sz / TN_SIZE[0]; t = texture(uTnTex, vec3(buv, 0.)); k = t.rgb * 2.; k *= k; k = mix(vec3(1.), k, .5); h = t.a; c = (vTs < .4 ? vec3(.62, .57, .47) : vTs < .72 ? vec3(.58, .44, .27) : vec3(.55, .36, .25)); }';
const SLATE_IN = 'bool slt = L == 2 && an.y < .5; if (slt) { L = 8; sz = 1.05; uv.x *= .62; } ', SLATE_ON = ' if (slt) { float g_ = dot(k, vec3(.333)) * 1.5, r_ = vn2(vec2(uv.x * 5.3, floor(uv.y * 13.) * 1.7)); k = vec3(.93, 1., 1.05) * g_ * (.78 + .44 * r_); }';
// [lofoten treatment] "snow": 1: what faces up on a house (roof, sills, steps; not a painted wall's own boards, some of which lean) lies under snow, thinner at a roof's edge and round the ridge; "lit": .9: that share of its floors has the lamps on behind every window
const SNOWED = /* glsl */`
        if (!ground && vTk.r < .02 && abs(vTk.g * 255. / 80. - 1.) > .4) { float su = vTn.y, sn = vn2(vTw.xz * .8 + vTs * 31.) * .6 + vn2(vTw.xz * 3.1) * .4, sk = smoothstep(.42, .56, su) * smoothstep(.02, .16, uTnSnow - (1. - su) * .25 + (sn - .5) * .22); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.70, .745, .82) * (.92 + .12 * sn), sk); tnSnowK = sk; if (sk > .5) tnBump *= .15; }`;
const LITUP = /* glsl */`{ float fl = floor(vTp.y / 2.7), sd = abs(vTn.x) > abs(vTn.z) ? 3. + sign(vTn.x) : sign(vTn.z), hs = hw21(vec2(floor(vTs * 911.) + sd * 7., fl * 3. + 1.)); if (hs < uTnLit) tnGl = max(tnGl, .60 + .13 * hw21(vec2(fl + sd, floor(vTs * 577.)))); }`;
const TRIMS = Array.from({ length: 12 }, () => new THREE.Color());
export function townMaterial(tex, { sky = {}, bounce = '#c79b6a', bounceK = .12, trims = null, under = null, wear = 1, dressed = false, slate = false, earth = false, snow = 0, lit = 0 } = {}) {
  const m = new THREE.MeshStandardMaterial({ roughness: .88, metalness: 0 });
  m.userData.town = { uTnTex: { value: tex }, uTnTop: { value: new THREE.Color(sky.top || '#3f6fb0') }, uTnHor: { value: new THREE.Color(sky.horizon || '#d8cdb8') }, uTnBounce: { value: new THREE.Color(bounce).multiplyScalar(bounceK) }, uTnWet: { value: 0 }, uTnWear: { value: (1 - wear) * .3 }, uTnDirt: { value: .25 + .75 * wear }, ...(snow ? { uTnSnow: { value: snow } } : {}), ...(lit ? { uTnLit: { value: lit } } : {}),
    uTnTrim: { value: trims ? TRIMS.map((c, i) => new THREE.Color(trims[Math.floor(i / 2) % trims.length][i % 2])) : TRIMS }, uTnTrims: { value: trims ? Math.min(6, trims.length) : 0 }, uTnUnder: { value: (() => { const c = new THREE.Color(under?.color || '#ada498'); return under ? new THREE.Vector4(c.r, c.g, c.b, under.surface ?? 1) : new THREE.Vector4(.42, .37, .33, 1); })() } };
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, m.userData.town);
    s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), `#include <common>\n${V_HEAD}\n${PAL}`)
      .replace(anchor('#include <color_vertex>'), `#include <color_vertex>
        vTc = vec4(pow(aC.rgb, vec3(2.2)), aC.a); vTk = aK; vTp = position; vTn = normal.xyz; vTu = aU; vTs = 0.; vTy = 0.; vTr = 0.;
        #ifdef USE_BATCHING
        { mat4 tM = getBatchingMatrix(getIndirectIndex(gl_DrawID)); vec4 tC = vec4(getBatchingColor(getIndirectIndex(gl_DrawID))); vTs = fract(tM[3].x * .0713 + tM[3].z * .1319); vTy = tM[3].y; float tP = aK.g * 255. / 80.;
          if (tP > .5 && tP < 1.5) vTc.rgb *= tC.rgb; else if (tP > 1.5 && tP < 2.5) vTc.rgb *= tnShut(fract(vTs * 7.31)); else if (tP > 2.5) vTc.rgb *= tnCloth(uTnTrims > .5 ? fract(vTs * 7.31) : fract(vTs * 11.7)); }
        #endif`)
      .replace(anchor('#include <project_vertex>'), `#include <project_vertex>
        #ifdef USE_BATCHING
        vTw = (modelMatrix * batchingMatrix * vec4(transformed, 1.)).xyz;
        #else
        vTw = (modelMatrix * vec4(transformed, 1.)).xyz;
        #endif`);
    s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\n${F_HEAD}${snow ? '\nuniform float uTnSnow; float tnSnowK = 0.;' : ''}${lit ? '\nuniform float uTnLit;' : ''}`)
      .replace(anchor('#include <color_fragment>'), /* glsl */`
      {
        #ifdef USE_COLOR
        #undef USE_COLOR
        #endif
        int L = int(vTk.a * 255. / 16.); vec3 an = abs(vTn); float sz = TN_SIZE[L], dist = length(vTw - cameraPosition);
        bool ground = L == 6 && vTu.x != 0.; vec2 uv = ground ? vTu : an.y > .72 && L != 5 ? vTp.xz : an.z >= an.x ? vec2(vTp.x, -vTp.y) : an.x > .72 || L != 5 ? vec2(vTp.z, -vTp.y) : vec2(vTp.z, vTp.x);
        if (L == 5 || L == 11 && an.y > .2) uv = an.x > .8 ? vec2(vTp.z, -vTp.y) : vec2(vTp.x, vTp.z * (vTn.z < 0. ? -1. : 1.) / max(.3, an.y));
        ${slate ? SLATE_IN : ''}${earth ? EARTH_IN : ''}uv = uv / sz + (ground ? vec2(0.) : vec2(vTs * 7.3, vTs * 3.1));
        vec4 t = texture(uTnTex, vec3(uv, float(L))); vec3 c = vTc.rgb, k = t.rgb * 2.; k *= k; float h = t.a, y = vTp.y; float lay = float(L); vec2 buv = uv;${dressed ? DRESSED : ''}${slate ? SLATE_ON : ''}${earth ? EARTH_ON : ''}${earth === 'lime' ? LIMED : ''}
        bool wall = (L <= 2 || L >= 8 && L < 11) && an.y < .5;
        if (wall) {      // weather: by the place on the house, different on each
          vec2 q = vec2(an.z > an.x ? vTp.x : vTp.z, y) + vTs * 91.; float big = vn2(q * .33) * .6 + vn2(q * 1.1) * .28 + vn2(q * 3.7) * .12;
          if (L == 0) {  // plaster fallen away, the brick under it; most at the foot, some houses more than others
            float low = 1. - smoothstep(.1, 2.6, y), th = .735 - .17 * low - .09 * vTs + uTnWear, gone = smoothstep(th, th + .018, big + (h - .6) * .12);
            if (gone > 0.) { vec2 b2 = uv * sz / TN_SIZE[int(uTnUnder.w)]; vec4 b = texture(uTnTex, vec3(b2, uTnUnder.w)); vec3 bk = b.rgb * 2.; bk *= bk; c = mix(c, uTnUnder.rgb * mix(vec3(1.), vTc.rgb * 2., .35), gone); k = mix(k, bk, gone); h = mix(h, b.a * .5 - .25, gone); if (gone > .5) { lay = uTnUnder.w; buv = b2; } k *= 1. - .5 * smoothstep(0., .5, gone) * (1. - smoothstep(.5, 1., gone)); }
          }
          vec3 clean = c; float tone = vn2(q * vec2(.21, .13) + 40.), streak = vn2(vec2(q.x * 5.2, q.y * .32)) * .6 + vn2(vec2(q.x * 13., q.y * .5)) * .4;
          c *= .92 + .18 * tone; c *= 1. - .22 * smoothstep(.5, .82, streak) * (.35 + .65 * vn2(q * .5 + 9.));
          float damp = (1. - smoothstep(.05, 1.15 + .7 * vn2(q * .9), y)); c = mix(c, c * vec3(.46, .47, .43), damp * .8); c *= 1. - .16 * smoothstep(.6, .8, big);
          c = mix(clean, c, uTnDirt);
        }
        if (ground) { float g = vn2(vTw.xz * .35) * .6 + vn2(vTw.xz * 1.6) * .4; c *= .8 + .42 * g; float wear = smoothstep(.45, .9, vn2(vTw.xz * vec2(.9, .9) + 31.)); k = mix(k, vec3(dot(k, vec3(.33))), .2); tnWear = wear; }
        diffuseColor.rgb = c * mix(vec3(1.), k, L == 7 ? .35 : 1.) * mix(1., vTc.a, .55);
        if (dist < 70. && L != 7) {   // the surface's own relief, from its height
          vec2 dx = dFdx(buv), dy = dFdy(buv); float hx = textureGrad(uTnTex, vec3(buv + dx, lay), dx, dy).a, hy = textureGrad(uTnTex, vec3(buv + dy, lay), dx, dy).a, h0 = textureGrad(uTnTex, vec3(buv, lay), dx, dy).a;
          float amp = (L == 5 ? .05 : lay == 1. ? .012 : L == 0 ? .010 : L == 4 ? .008 : .011) * ${dressed ? '(L == 3 ? .25 : 1.) * ' : ''}(1. - smoothstep(35., 70., dist)); vec3 px = dFdx(vTw), py = dFdy(vTw), nn = normalize((vec4(normalize(vNormal), 0.) * viewMatrix).xyz), r1 = cross(py, nn), r2 = cross(nn, px); float det = dot(px, r1); det *= float(gl_FrontFacing) * 2. - 1.;
          tnBump = sign(det) * ((hx - h0) * r1 + (hy - h0) * r2) * amp / max(abs(det), 1e-7);
        }${snow ? SNOWED : ''}
      }`)
      .replace(anchor('#include <normal_fragment_maps>'), `#include <normal_fragment_maps>
        { vec3 wn = normalize((vec4(normal, 0.) * viewMatrix).xyz); wn = normalize(wn - clamp(tnBump, -1.2, 1.2)); normal = normalize((viewMatrix * vec4(wn, 0.)).xyz); }`)
      .replace(anchor('#include <roughnessmap_fragment>'), '#include <roughnessmap_fragment>\nroughnessFactor = vTk.b > .02 ? mix(.6, .12, vTk.b) : vTu.x != 0. ? mix(.86, .55, tnWear) : .92;\nif (uTnWet > 0. && vTn.y > .5) { roughnessFactor *= 1. - .6 * uTnWet; diffuseColor.rgb *= 1. - .4 * uTnWet; }')
      .replace(anchor('#include <aomap_fragment>'), `#include <aomap_fragment>
        { vec3 wn = (vec4(normal, 0.) * viewMatrix).xyz; float tAo = ${snow ? 'mix(vTc.a, 1., .85 * tnSnowK)' : 'vTc.a'}; reflectedLight.indirectDiffuse *= tAo * mix(vec3(1.08, 1.02, .88), vec3(1.16, 1.03, .84), smoothstep(.3, .9, wn.y)); reflectedLight.indirectSpecular *= tAo * tAo; reflectedLight.indirectDiffuse += diffuseColor.rgb * uTnBounce * tAo * (.65 - .35 * wn.y); }`)
      .replace(anchor('#include <emissivemap_fragment>'), lit ? `#include <emissivemap_fragment>\nfloat tnGl = vTk.r; if (vTk.b > .6) ${LITUP} if (tnGl > .01) totalEmissiveRadiance += (vTk.b > .6 ? tnRoom(min(tnGl, .73)) * vec3(1.9, 2.5, 3.1) : vTc.rgb * 5.) * tnGl;` : '#include <emissivemap_fragment>\nif (vTk.r > .01) totalEmissiveRadiance += (vTk.b > .6 ? tnRoom(vTk.r) : vTc.rgb * 5.) * vTk.r;')
      .replace(anchor('#include <opaque_fragment>'), `if (vTk.b > .6 && vTk.b > vTk.r * .9) { vec3 V = normalize(vTw - cameraPosition), Nw = normalize((vec4(normal, 0.) * viewMatrix).xyz), R = reflect(V, Nw + (vec3(hw21(floor(vTp.xy * 1.4) + vTs), hw21(floor(vTp.yx * 1.4) - vTs), .5) - .5) * .03); float f = .06 + .94 * pow(1. - clamp(dot(-V, Nw), 0., 1.), 4.);
        vec3 c = mix(uTnHor, uTnTop, smoothstep(.1, .8, R.y)); float roofs = .30 + .12 * vn2(vec2(atan(R.x, R.z) * 9., 1.)); c = mix(vec3(.045, .04, .038), c, smoothstep(roofs - .03, roofs + .03, R.y)); outgoingLight += c * f * .85 * vTc.a; }\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => `bf-old-town-1${dressed ? '-dressed' : ''}${slate ? '-slate' : ''}${earth ? '-earth' : ''}${earth === 'lime' ? '-lime' : ''}${snow ? '-snow' : ''}${lit ? '-lit' : ''}`; return m;
}

// ---------------------------------------------------------------------------------------------------------------- where everything stands
/** the walls: limewash and earth colours, greyed by age — no two neighbours alike */
const WALLS = ['#d3b98f', '#c4a07a', '#d9c9ac', '#b3a48e', '#c99a66', '#d6b795', '#b9b1a1', '#cda48a', '#a89a84', '#dbc08d', '#c2917a', '#cfc6b3'];

export function planOldTown(cfg, { frameAt, index, dist, K, solid = [] }) {
  const houses = [], things = [], walks = [], strings = [], seed = cfg.seed ?? 1, PAINTS = cfg.walls || WALLS; let n = 0;
  const at = (s, sd, lat) => { const g = frameAt(s), a = frameAt(Math.max(0, s - 3)), b = frameAt(s + 3), L = Math.hypot(b.x - a.x, b.z - a.z) || 1, f = { x: g.x, y: g.y, z: g.z, fx: (b.x - a.x) / L, fz: (b.z - a.z) / L };   // (its way eased over 6 m: a kink in the route's line would fold the kerb)
    return { x: f.x - f.fz * sd * lat, y: f.y + ROAD_Y, z: f.z + f.fx * sd * lat, fx: f.fx, fz: f.fz }; };
  const last = [];
  for (const z of cfg.stretches || []) {
    const paints = z.walls || PAINTS, road = z.roadM ?? 3.5, walk = z.walkM ?? 3, lat = road + walk, gaps = (z.gaps || []).map(([a, b, side]) => [a, b, side === 'left' ? -1 : 1]);
    for (const sd of (z.sides || ['left', 'right']).map((q) => (q === 'left' ? -1 : 1))) {
      if (z.pave !== false) walks.push({ fromM: z.fromM, toM: z.toM, sd, road, walk, slabs: z.slabs !== false });   // (pave: false — the avenue's own pavement runs through: roadside/avenue.js)
      const G = gaps.filter((g) => g[2] === sd); let s = z.fromM;
      while (s < z.toM - 3) {
        const g = G.find(([a, b]) => s >= a - 1 && s < b); if (g) { s = g[1]; continue; }
        // (a church, a fountain, a landmark of the scene's own keeps its place: a little square before it)
        { const c = at(s + 4, sd, lat + 5); if (solid.some((q) => Math.hypot(q.x - c.x, q.z - c.z) < q.r + 7)) { s += 2; continue; } }
        const stop = Math.min(z.toM, ...G.filter(([a]) => a > s).map(([a]) => a)), P = at(s, sd, lat);
        const reach = (w) => { let e = s; for (let q = s + .25; q <= z.toM + 30; q += .25) { const p = at(q, sd, lat); e = q; if (Math.hypot(p.x - P.x, p.z - P.z) >= w) break; } return e; };
        let best = null; n++;
        for (const a of K.houses) {
          if (z.houses && !z.houses.includes(a.name)) continue; const near = last.filter((q) => q.sd === sd).slice(-5).findIndex((q) => q.name === a.name), far = last.some((q) => q.sd !== sd && q.name === a.name && Math.abs(q.s - s) < 26);
          const sx = .95 + .12 * h01(n, a.w + seed), e = reach(a.w * sx); if (e > stop + 1.5) continue;
          const rare = a.rare ?? (a.name === 'giardino' ? .55 : a.name === 'torre' ? .4 : a.name === 'palazzo' ? .2 : a.name === 'voltone' ? .45 : a.name === 'rimessa' ? .15 : 0), left = stop - e, score = h01(n * 1.7 + seed * 13.1, a.w * 3.3 + a.h) - (near >= 0 ? 2 + near : 0) - (far ? .8 : 0) - rare - (left > .4 && left < 5 ? .6 : 0);
          if (!best || score > best.score) best = { a, e, score };
        }
        if (!best) { const a = K.houses.filter((q) => q.name !== 'giardino' && (!z.houses || z.houses.includes(q.name))).reduce((p, q) => (q.w < p.w ? q : p)); if (stop - s < 2.6) { s = stop + .01; continue; } best = { a, e: stop }; }
        const Q = at(best.e, sd, lat), L = Math.hypot(Q.x - P.x, Q.z - P.z) || 1, mx = (P.x + Q.x) / 2, mz = (P.z + Q.z) / 2, y = Math.max(P.y, Q.y) * .35 + Math.min(P.y, Q.y) * .65 + WALK; let nx = (Q.z - P.z) / L, nz = -(Q.x - P.x) / L; const f = frameAt((s + best.e) / 2); if ((f.x - mx) * nx + (f.z - mz) * nz < 0) { nx = -nx; nz = -nz; }
        // (its back never reaches another part of the street)
        let deep = 0; const D = 12; for (const k of [1, .8, .6, .45, .3]) if (![0, .35, .7, 1].some((t) => [-.48, 0, .48].some((u) => roadNear(index, mx - nx * D * k * t + nz * u * L, mz - nz * D * k * t - nx * u * L, road + 1.2)))) { deep = k; break; }
        if (!deep) { s += 3; continue; }   // (no room in a tight bend: the corner stays open)
        let w = Math.floor(h01(n * 3.1, seed + sd) * paints.length); const prev = last.filter((q) => q.sd === sd).at(-1); if (prev && Math.abs(prev.wall - w) < 2) w = (w + 5) % paints.length;
        houses.push({ asset: best.a.name, x: mx, y, z: mz, rot: Math.atan2(-nx, -nz), sx: L / best.a.w, sy: z.even ? 1 : .96 + .1 * h01(n, 5.5), sz: deep, paint: paints[w], s: (s + best.e) / 2, sd, a: s, b: best.e, nx, nz, L, tx: (Q.x - P.x) / L, tz: (Q.z - P.z) / L }); last.push({ name: best.a.name, sd, s, wall: w }); s = best.e;
      }
    }
  }
  // what stands at the houses' feet
  const road = (z) => z.roadM ?? 3.5;
  /** at the model's own x (a share of its front) and `out` metres before its wall; things' fronts are −z, as the houses' */
  const put = (asset, h, u, out, rot = 0, o = {}) => { if (cfg.without?.includes(asset)) return; const c = Math.cos(h.rot), q = Math.sin(h.rot), lx = u * h.L, dx = c * lx - q * out, dz = -q * lx - c * out, ds = dx * h.tx + dz * h.tz; things.push({ asset, x: h.x + dx, z: h.z + dz, y: frameAt(Math.max(0, h.s + ds)).y + ROAD_Y + WALK + .02, rot: h.rot + rot, scale: o.scale || 1, s: h.s + ds }); };
  if (cfg.things !== false) for (const h of houses) {
    const r = h01(h.x, h.z), q = h01(h.z, h.x), busy = (cfg.busy || []).some(([a, b]) => h.s > a && h.s < b);
    if (cfg.weeds !== false) for (let i = 0; i < Math.round(h.L * .9); i++) { const t = h01(h.x + i * 3.1, h.z); put(t < .75 ? 'ciuffi' : 'ciuffo', h, t < .4 ? h01(i, h.x) - .5 : h01(i, h.z) - .5, .06, 0, { scale: .7 + .7 * h01(i, 9) }); }
    const own = K.get(h.asset)?.things; if (own) { if (!busy) for (const [a, u, out, turn = 0] of own) if (h01(h.x + u * 9, h.z) < .8) put(a, h, u, out, turn); }
    else if (h.asset === 'osteria' && !busy) { put('tavolini', h, -.22, 1.05); put('tavolini', h, .25, 1.05, .06); put('limoni', h, -.46, .55); }
    else if (h.asset === 'bottega' && !busy) { put('vasi', h, .48, .4); r < .6 && put('bici', h, .3, .42, Math.PI / 2 + .04); }
    else if (h.asset === 'arcata' && !busy) { r < .6 ? put('tavolini', h, .24, .8) : put('limoni', h, 0, .5); }
    else if (r < .24) put('vespa', h, q < .5 ? -.36 : .34, busy ? .5 : .62, Math.PI / 2 + .12 * (q - .5));
    else if (r < .44) put('vasi', h, q < .5 ? -.4 : .4, .42);
    else if (r < .56) put('panca', h, q < .5 ? .32 : -.3, .42);
    else if (r < .68) put('bici', h, q < .5 ? .36 : -.36, .36, Math.PI / 2 + .05);
    else if (r < .76) put('cestino', h, -.46, .4);
  }
  if (cfg.weeds !== false) for (const z of cfg.stretches || []) { const lat = road(z); for (const sd of [-1, 1]) for (let s = z.fromM + 1; s < z.toM; s += 1.1 + 2.6 * h01(s, sd)) { const p = at(s, sd, lat - .02); things.push({ asset: 'ciuffi', x: p.x, y: p.y + .01, z: p.z, rot: Math.atan2(-p.fz * sd, p.fx * sd), scale: .45 + .5 * h01(s, 4), s }); }
    for (const [a, b, side] of z.gaps || []) { const sd = side === 'left' ? -1 : 1; for (let s = a + .8; s < b; s += 1.5) { const p = at(s, sd, lat + .35); things.push({ asset: 'colonnino', x: p.x, y: p.y + WALK, z: p.z, rot: 0, scale: 1, s }); } } }
  // strings of lights from house to house
  for (const [a, b, every = 24] of cfg.strings || []) for (let s = a, i = 0; s < b; s += every * (.8 + .4 * h01(s, 3)), i++) { const z = cfg.stretches.find((q) => s >= q.fromM && s <= q.toM); if (!z) continue; const lat = road(z) + (z.walkM ?? 3) - .05, d = (h01(s, 8) - .5) * 7, p = at(s, -1, lat), q = at(Math.min(z.toM, Math.max(z.fromM, s + d)), 1, lat); strings.push([p.x, p.y + 6.1 + h01(s, 1) * .8, p.z, q.x, q.y + 6.1 + h01(s, 2) * .8, q.z]); }
  /** a map building that must go: it reaches into where the new houses, the pavement or the street are */
  const clear = (b) => (cfg.stretches || []).some((z) => b.s > z.fromM - 60 && b.s < z.toM + 60 && (() => { const lat = road(z) + (z.walkM ?? 3) + (z.clearM ?? 2.5); for (let i = 0; i < b.pts.length; i++) { const [x0, z0] = b.pts[i], [x1, z1] = b.pts[(i + 1) % b.pts.length], L = Math.hypot(x1 - x0, z1 - z0), k = Math.max(1, Math.ceil(L / 1.5)); for (let j = 0; j < k; j++) { const x = x0 + (x1 - x0) * j / k, zz = z0 + (z1 - z0) * j / k, q = index.nearest(x, zz, lat); if (q && dist[q.i] >= z.fromM && dist[q.i] <= z.toM) return true; } } return false; })());
  return { houses, things, walks, strings, clear, at };
}

export class OldTown {
  constructor(parent, K, plan, { cfg = {}, low = false, sky = {} } = {}) {
    this.group = new THREE.Group(); this.group.name = 'Old town'; parent.add(this.group); this.lamplit = cfg.lamplit || null; this.low = low; this.plan = plan; this.t = 0;
    const M = this.material = townMaterial(K.tex, { sky: { ...sky, ...cfg.sky }, bounce: cfg.bounce?.color, bounceK: cfg.bounce?.k, trims: cfg.trims, under: cfg.under, wear: cfg.wear, dressed: !!cfg.dressed, slate: !!cfg.slate, earth: cfg.earth || false, snow: cfg.snow || 0, lit: cfg.lit || 0 }), items = this.items = [...plan.houses, ...plan.things].filter((q) => K.get(q.asset));
    const c = new THREE.Color(), m4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), S = new THREE.Vector3(), P = new THREE.Vector3(), make = (list, name, cast) => {
      let v = 0, i = 0; const used = [...new Set(list.map((q) => q.asset))]; for (const n of used) for (const g of new Set([...K.get(n).geos, ...(K.get(n).far || [])])) if (g) { v += g.attributes.position.count; i += g.index.count; } if (!list.length) return null;
      const B = new THREE.BatchedMesh(list.length, v, i, M); B.name = name; B.castShadow = cast; B.receiveShadow = true; B.sortObjects = false; B.frustumCulled = false; B.perObjectFrustumCulled = true; B.userData.bake = cast; lightUploads(B); this.group.add(B);
      const id = new Map(); for (const n of used) { const a = K.get(n), was = new Map(), put = (g) => { if (!was.has(g)) was.set(g, B.addGeometry(g)); return was.get(g); }, ids = a.geos.map(put); for (const g of a.far || []) ids.push(g ? put(g) : ids[2]); id.set(n, ids); }
      // ([run 2] cfg.reachM: a long avenue's houses past it are not drawn — Athens's 12 km both sides)
      for (const q of list) { q.ids = id.get(q.asset); q.lod = 2; q.mesh = B; q.reach = REACH[q.asset] ? REACH[q.asset] * (low ? .5 : 1) : q.paint && cfg.reachM ? cfg.reachM * (low ? .6 : 1) : Infinity; q.i = B.addInstance(q.ids[2]); B.setMatrixAt(q.i, m4.compose(P.set(q.x, q.y, q.z), Q.setFromEuler(E.set(0, q.rot, 0)), S.set(q.sx || q.scale || 1, q.sy || q.scale || 1, q.sz || q.scale || 1))); if (q.lean) B.setMatrixAt(q.i, m4.multiply(new THREE.Matrix4().set(1, 0, 0, 0, q.lean, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)));   // (a wall or fence that climbs with the land)
        B.setColorAt(q.i, c.set(q.paint || '#ffffff')); q.on = true; q.gone = q.reach === Infinity && K.get(q.asset).h > 0 ? Math.max(3500, GONE * K.get(q.asset).h * (q.sy || q.scale || 1)) : Infinity; }
      return B;
    };
    // [paris treatment] thinShadow: the sun's maps draw the houses in their plainer models (near map the middle one, far map the plainest); the picture keeps its own
    const thin = (B, list) => { const draw = B.onBeforeRender; let mode = 0, most = 0; const as = (n) => { if (n === mode) return; mode = n; for (const q of list) B.setGeometryIdAt(q.i, q.ids[Math.max(q.lod, n)]); };
      B.onBeforeRender = function (...a) { as(0); draw.apply(this, a); }; B.onBeforeShadow = function (r, o, c, sc, g, dm) { const k = Math.hypot(sc.projectionMatrix.elements[0], sc.projectionMatrix.elements[4]); most = Math.max(most, k); as(k > most * .6 ? 1 : 2); draw.call(this, r, null, sc, g, dm); }; };
    this.houses = make(items.filter((q) => q.paint), 'Old town houses', true); if (cfg.thinShadow && this.houses) thin(this.houses, this.houseList = items.filter((q) => q.paint)); this.things = make(items.filter((q) => !q.paint), 'Old town things', false);
    this._walks(plan); this._strings(plan); this._lamps(plan, K);
  }

  /** The pavements, their kerbs, and the street's slabs between them. */
  _walks(plan) {
    const pos = [], nor = [], col = [], kk = [], uv = [], idx = [], at = plan.at, W = new THREE.Color('#8f8473'), C = new THREE.Color('#80776a'), R = new THREE.Color('#5c5548'); this.tops = [];
    const vert = (x, y, z, n, c, ao, mat, u, v) => { pos.push(x, y, z); nor.push(...n, 0); col.push(Math.pow(c.r, 1 / 2.2), Math.pow(c.g, 1 / 2.2), Math.pow(c.b, 1 / 2.2), ao); kk.push(0, 0, 0, (mat * 16 + 8) / 255); uv.push(u, v); return pos.length / 3 - 1; };
    // profile: [lateral, height, normal (out, up), colour, shade, surface, v of the surface]
    const strip = (from, to, prof, sd) => { let prev = null; const K = Math.max(1, Math.ceil((to - from) / 1.5)); for (let i = 0; i <= K; i++) { const s = from + (to - from) * i / K, row = prof.map(([lat, h, no, nu, c, ao, mat]) => { const p = at(s, sd, lat); return vert(p.x, p.y + h, p.z, [-p.fz * sd * no, nu, p.fx * sd * no], c, ao, mat, s + .001, lat * sd + 40); }); if (prev) for (let j = 0; j < row.length - 1; j += 2) { const [a, b, d, e] = [prev[j], prev[j + 1], row[j], row[j + 1]]; sd > 0 ? idx.push(a, b, d, b, e, d) : idx.push(a, d, b, b, d, e); } prev = row; } };
    const done = new Set();
    for (const w of plan.walks) {
      const r = w.road, e = r + w.walk; strip(w.fromM, w.toM, [[r, .015, -1, 0, C, .6, 3], [r, WALK, -1, 0, C, .9, 3], [r, WALK, 0, 1, C, 1, 3], [r + .3, WALK + .004, 0, 1, C, 1, 3], [r + .3, WALK + .004, 0, 1, W, 1, 6], [e - .6, WALK + .02, 0, 1, W, 1, 6], [e - .6, WALK + .02, 0, 1, W, 1, 6], [e + .6, WALK + .03, 0, 1, W, .5, 6]], w.sd); this.tops.push(w);
      const k = `${w.fromM}|${w.toM}`; if (!w.slabs || done.has(k)) continue; done.add(k);   // (slabs: false — the route's own asphalt stays)
      for (const sd of [-1, 1]) strip(w.fromM, w.toM, [[0, .035, 0, 1, R, 1, 6], [r - .5, .022, 0, 1, R, 1, 6], [r - .5, .022, 0, 1, R, 1, 6], [r, .014, 0, 1, R, .62, 6], [r, .014, 0, 1, R, .62, 6], [r + .5, .012, 0, 1, R, .6, 6]   /* (on under the pavement: no gap at the kerb in a tight bend) */], sd);
    }
    if (!idx.length) return; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 4)); g.setAttribute('aC', new THREE.Float32BufferAttribute(col, 4)); g.setAttribute('aK', new THREE.Float32BufferAttribute(kk, 4)); g.setAttribute('aU', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeBoundingSphere();
    const G = this.ground = townMaterial(null, {}); G.userData.town = this.material.userData.town; G.polygonOffset = true; G.polygonOffsetFactor = -6; G.polygonOffsetUnits = -12;   // (over the route's own road, which it covers)
    const m = this.walks = new THREE.Mesh(g, G); m.name = 'Old town street'; m.receiveShadow = true; m.userData.bake = false; this.group.add(m);
  }
  /** The lanterns' light on the walls, the pavement and the street (street-light.js): faint in the shade of day, the only light at night. */
  _lamps(plan, K) {
    if (this.lamplit) return; const L = []; for (const h of plan.houses) for (const [x, out] of K.get(h.asset).lamps) { const c = Math.cos(h.rot), q = Math.sin(h.rot), lx = x * h.sx; L.push([h.x + c * lx - q * out, h.z - q * lx - c * out, h.y]); } if (!L.length) return;
    const b = L.reduce((p, [x, z]) => ({ x0: Math.min(p.x0, x - 25), z0: Math.min(p.z0, z - 25), x1: Math.max(p.x1, x + 25), z1: Math.max(p.z1, z + 25) }), { x0: Infinity, z0: Infinity, x1: -Infinity, z1: -Infinity }), sl = this.light = new StreetLight(b, { cellM: 1, k: .3, y0: Math.min(...L.map((q) => q[2])) - 2 });
    const near = (x, z) => L.reduce((p, q) => { const d = (q[0] - x) ** 2 + (q[1] - z) ** 2; return d < p[0] ? [d, q[2]] : p; }, [Infinity, 0])[1]; for (const [x, z] of L) sl.spot(x, z, 7, '#ffb765', 1.5); sl.ground(near); sl.bake(); for (const m of [this.material, this.ground]) if (m) sl.light(m, { k: 1, up: .13 });
  }
  _strings(plan) {
    if (!plan.strings.length) return; const pos = [], nor = [], col = [], kk = [], idx = [];
    const tube = (a, b, r, c, glow) => { const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], L = Math.hypot(...d) || 1, s = [-d[2] / L, 0, d[0] / L], o = pos.length / 3; for (const p of [a, b]) for (const [x, y] of [[1, -.5], [-1, -.5], [0, 1]]) { pos.push(p[0] + s[0] * x * r, p[1] + y * r, p[2] + s[2] * x * r); nor.push(s[0] * x, y, s[2] * x, 0); col.push(...c, 1); kk.push(glow, 0, 0, 120 / 255); } for (let i = 0; i < 3; i++) { const j = (i + 1) % 3; idx.push(o + i, o + j, o + 3 + i, o + j, o + 3 + j, o + 3 + i, o + i, o + 3 + i, o + j, o + j, o + 3 + i, o + 3 + j); } };
    const bulb = (p, r) => { const o = pos.length / 3; for (const n of [[0, 1, 0], [1, 0, 0], [0, 0, 1], [-1, 0, 0], [0, 0, -1], [0, -1, 0]]) { pos.push(p[0] + n[0] * r, p[1] + n[1] * r * 1.25, p[2] + n[2] * r); nor.push(...n, 0); col.push(1, .86, .62, 1); kk.push(1, 0, 0, 120 / 255); } for (let i = 1; i < 5; i++) { const j = i % 4 + 1; idx.push(o, o + j, o + i, o + 5, o + i, o + j); } };
    for (const [x0, y0, z0, x1, y1, z1] of plan.strings) { const L = Math.hypot(x1 - x0, z1 - z0), n = this.low ? 8 : 18, sag = L * .085, at = (t) => [x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - sag * 4 * t * (1 - t), z0 + (z1 - z0) * t]; for (let i = 0; i < n; i++) tube(at(i / n), at((i + 1) / n), .011, [.09, .085, .08], 0); const k = Math.round(L / .48); for (let i = 1; i < k; i++) { const p = at(i / k); p[1] -= .05; bulb(p, .05); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 4)); g.setAttribute('aC', new THREE.Float32BufferAttribute(col, 4)); g.setAttribute('aK', new THREE.Float32BufferAttribute(kk, 4)); g.setAttribute('aU', new THREE.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2)); g.setIndex(idx); g.computeBoundingSphere();
    const m = this.strings = new THREE.Mesh(g, this.material); m.name = 'Old town lights'; m.userData.bake = false; this.group.add(m);
  }
  /** the pavement's top under the people (as andenes.js) */
  topAt(s, lat) { const sd = lat < 0 ? -1 : 1, a = Math.abs(lat), w = this.tops?.find((q) => q.sd === sd && s >= q.fromM && s <= q.toM && a > q.road && a < q.road + q.walk + .5); return w ? this.plan.at(s, sd, a).y + WALK + .015 : null; }

  tick(camera, wet = 0, night = 0, force = false) {
    if (this.light) this.light.u.uSlK.value = .05 + .29 * Math.min(1, +night);
    this.material.userData.town.uTnWet.value = wet;
    if (!force && this.t++ % 12) return; const c = camera.position || camera, k = this.low ? .45 : 1;
    for (const q of this.items) {
      const d = Math.hypot(q.x - c.x, q.z - c.z), on = d < q.reach && d < q.gone, f = q.reach < Infinity && !q.paint ? .45 : 1, l = d < LOD_M[0] * k * f ? 0 : d < LOD_M[1] * k * f ? 1 : q.ids.length < 5 || d < FAR[0][0] ? 2 : d < FAR[1][0] ? 3 : 4;
      if (on !== q.on) { q.on = on; q.mesh.setVisibleAt(q.i, on); } if (on && l !== q.lod) { q.lod = l; q.mesh.setGeometryIdAt(q.i, q.ids[l]); }
    }
  }
  dispose() { for (const m of [this.houses, this.things]) m?.dispose(); for (const m of [this.walks, this.strings]) m?.geometry.dispose(); this.material.dispose(); this.ground?.dispose(); this.light?.dispose(); this.group.removeFromParent(); }
}
