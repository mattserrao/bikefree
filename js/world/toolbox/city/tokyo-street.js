// A city street's things, all in one draw: cars, buses, bicycles, vending machines, planters, hedges, lamps, signals, subway stairs, rooftop plant. [tokyo, second pass, 19 Dec 2026]
// (owner: "use blender, aim for a much higher quality product") The models: tools/blender/nippon/tokyo_street.py → models/nippon/tokyo-street.json, their printed parts models/nippon/tokyo-street.webp.
//
//   const K = await loadStreetKit()
//   const kit = new StreetKit(parent, K, list, { low, sky })     list: [{ asset, x, y, z, rot (degrees, three's y), paint?, scale?, live? }]     kit.tick(dt, camera) · kit.move(item, x, y, z, rot) · kit.dispose()
//
// A BatchedMesh: every model at two levels of detail, each thing shown as near as its size asks (REACH), dissolving at the edge of that, never popping. A soft dark patch under each.
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { releaseAfterUpload } from '../core/release.js';
import { lightUploads } from '../core/batch-upload.js';

const bytes = (t, T) => { if (Uint8Array.fromBase64) return new T(Uint8Array.fromBase64(t).buffer); const s = atob(t), b = new Uint8Array(s.length); for (let i = 0; i < b.length; i++) b[i] = s.charCodeAt(i); return new T(b.buffer); };
/** [paris treatment] A kit may keep its corners ("j" for "i") and its places ("q", x then y then z, for "p") as steps from one to the next: half the download (tools/paris/pack.py). */
const steps = (t, T) => { const a = bytes(t, T); for (let i = 1; i < a.length; i++) a[i] += a[i - 1]; return a; };
const text = (a) => { const b = new Uint8Array(a.buffer); let s = ''; for (let i = 0; i < b.length; i += 8192) s += String.fromCharCode.apply(null, b.subarray(i, i + 8192)); return btoa(s); };
const plain = (L) => { if (!L.j && !L.q) return L; const o = { ...L }; if (L.j) o.i = text(steps(L.j, Uint16Array)); if (L.q) { const q = bytes(L.q, Int16Array), n = L.n, P = new Int16Array(n * 4); for (let k = 0; k < 3; k++) for (let i = 0, v = 0; i < n; i++) { v += q[k * n + i]; P[i * 4 + k] = v; } o.p = text(P); } return o; };
/** how far off a thing is drawn (m), and how near in full */
const REACH = { bonbori: 170, chochinretsu: 200, hanami: 130, demise: 180, boathouse: 320, kobune: 240, kobune2: 240, meihi: 130, takegaki: 130, uplight: 60, sedan: 230, hatch: 230, suv: 230, taxi: 230, kei: 230, truck: 260, bus: 300, teamcar: 230, motobike: 200, scooter: 120, lamp: 300, gaslamp: 260, signal: 260, chika: 200, koban: 200, busstop: 170, mon: 260, funsui: 320, saku: 190, ikegaki: 170, shitsugaiki: 240, suiso: 260, antena: 320, kanbanhane: 260, chochins: 150, jihans: 160, satsuki: 120, toro: 110, cafe: 120 };
const FOOT = { boathouse: 0, kobune: 0, kobune2: 0, hanami: .6, chochinretsu: 0, uplight: 0, takegaki: 0, lamp: .4, gaslamp: .5, signal: .3, shitsugaiki: 0, suiso: 0, antena: 0, kanbanhane: 0, funsui: 0, saku: .7, chochins: 0, gardpipe: 0, shokasen: .3, bollard: .6 };

// [central park, 19 Dec 2026] the park's own (tools/centralpark_kit.py); a scene names its kit: "street": { "kit": "models/nyc/park-street.json" }
Object.assign(REACH, { parklamp: 260, parkbench: 110, parkbin: 100, parkrecycle: 100, parksign: 120, parkrail: 130, parkhoop: 100, citibike: 170, pretzels: 170, hotdogs: 170, icecream: 170, carriage: 220, horse: 200, horse2: 200, pedicab: 180, parkscart: 180, leafpile: 110, erratic1: 220, erratic2: 220, erratic3: 220, schist1: 300, schist2: 300, schist3: 300, schist4: 300, schist5: 300, parapet: 200, watertank: 900, azalea: 130, hydrangea: 140, viburnum: 170, yew: 150, witchhazel: 190, sumac: 170, asters: 90, mums: 100, barberry: 140, fernclump: 80, reeds: 160, fountaingrass: 100, canopy: 260 });
Object.assign(FOOT, { parklamp: .5, parkrail: 0, parkhoop: 0, leafpile: 0, parapet: .5, watertank: 0, canopy: 0, schist1: 0, schist2: 0, schist3: 0, schist4: 0, schist5: 0, asters: .7, mums: .7, fernclump: 0, reeds: 0, fountaingrass: 0 });
export async function loadStreetKit(path = 'models/nippon/tokyo-street.json', more = []) {   // more: further kits in the same format, their things beside the first one's
  const at = (p) => new URL(`../../../../${p}`, import.meta.url), d = await (await fetch(at(path))).json(), out = new Map();
  for (const q of await Promise.all(more.map(async (p) => (await fetch(at(p))).json()))) for (const k of ['assets', 'reach', 'strings', 'glow', 'foot', 'fars']) if (q[k]) d[k] = { ...d[k], ...q[k] };
  for (const [n, L] of Object.entries(d.fars || {})) if (d.assets[n]) d.assets[n] = [d.assets[n][0], L];      // (a further kit's better far model for a thing another one has)
  for (const [name, lods] of Object.entries(d.assets)) {
    const reach = d.reach?.[name] ?? REACH[name] ?? 95, geos = (lods.length > 1 ? lods : [lods[0], lods[0]]).map(plain).map((L) => {
      const P = bytes(L.p, Int16Array), p = new Float32Array(L.n * 3), g = new THREE.BufferGeometry(), k = bytes(L.k, Uint8Array), n = bytes(L.m, Int8Array), u = new Float32Array(L.n * 2); for (let i = 0; i < L.n; i++) { for (let j = 0; j < 3; j++) p[i * 3 + j] = P[i * 4 + j] / L.s; k[i * 4 + 3] = Math.min(255, Math.round(reach / 400 * 255)); }
      if (L.u) { const U = bytes(L.u, Uint16Array); for (let i = 0; i < u.length; i++) u[i] = U[i] / 65535; }
      for (let i = 0; i < L.n; i++) if (!u[i * 2] && !u[i * 2 + 1]) u[i * 2] = u[i * 2 + 1] = .003;
      g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(n, 4, true)); g.setAttribute('aC', new THREE.BufferAttribute(bytes(L.c, Uint8Array), 4, true)); g.setAttribute('aK', new THREE.BufferAttribute(k, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(u, 2)); g.setIndex(new THREE.BufferAttribute(bytes(L.i, Uint16Array), 1)); g.computeBoundingBox(); g.computeBoundingSphere(); return g;
    });
    out.set(name, { geos, reach });
  }
  const tex = await new Promise((ok) => new THREE.TextureLoader().load(at(d.sheet).href, ok, undefined, () => ok(null))); if (tex) { tex.flipY = false; tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4; }
  return { get: (n) => out.get(n), names: [...out.keys()], tex, strings: d.strings || null, glow: d.glow || null, foot: d.foot || null };      // (strings, glow: how a kit's things are lit: city/festive.js)
}

/** [santorini treatment] fade may be a number: how near its things stand in full, of their own distances (true: 1).
 *  [pittsburgh showcase, second polish] "fade" (a scene's street.fade): a thing's two models dissolve into each other over a band beyond its near distance, and what is seen from past 400 m dissolves in too. What the shader needs
 *  goes with each point: the reach over FADE_M in the sway's place, which model it is beside the paint's mark. */
const FADE_M = 1600, BAND = 1.24;
const faded = (g, lod, reach) => { const o = new THREE.BufferGeometry(), a = g.attributes.aK, k = new Uint8Array(a.array); for (let i = 0; i < k.length; i += 4) { k[i + 1] = k[i + 1] > 127 ? (lod ? 255 : 160) : lod ? 64 : 0; k[i + 3] = Math.min(255, Math.round(reach / FADE_M * 255)); } for (const n in g.attributes) o.setAttribute(n, n === 'aK' ? new THREE.BufferAttribute(k, 4, true) : g.attributes[n]); o.setIndex(g.index); o.boundingBox = g.boundingBox; o.boundingSphere = g.boundingSphere; return o; };
export function streetKitMaterial(tex, sky = {}, fade = null) {
  const m = new THREE.MeshStandardMaterial({ map: tex, roughness: .85, metalness: 0 });
  m.userData.uKtR = { value: 1 };   // (how far off its things stand, of their own reach: StreetKit.setReach)
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uKtR: m.userData.uKtR, uKtTop: { value: new THREE.Color(sky.top || '#3f6fb0') }, uKtHor: { value: new THREE.Color(sky.horizon || '#c9d6e4') } });
    s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec4 aC; attribute vec4 aK; varying vec4 vC4; varying vec4 vK4; varying vec3 vKw;')
      .replace(anchor('#include <color_vertex>'), '#include <color_vertex>\nvC4 = vec4(pow(aC.rgb, vec3(2.2)), aC.a); vK4 = aK;\n#ifdef USE_BATCHING_COLOR\nvec4 kCol = vec4(getBatchingColor(getIndirectIndex(gl_DrawID))); vC4.rgb *= mix(vec3(1.), kCol.rgb, step(.5, aK.g));\n#endif')
      .replace(anchor('#include <project_vertex>'), '#include <project_vertex>\n#ifdef USE_BATCHING\nvKw = (modelMatrix * batchingMatrix * vec4(transformed, 1.)).xyz;\n#else\nvKw = (modelMatrix * vec4(transformed, 1.)).xyz;\n#endif');
    s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nuniform float uKtR; uniform vec3 uKtTop; uniform vec3 uKtHor; varying vec4 vC4; varying vec4 vK4; varying vec3 vKw; float ktH(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }`)
      .replace(anchor('#include <color_fragment>'), `{ float far = vK4.a > .998 ? 0. : length(vKw - cameraPosition) / (vK4.a * 400. * uKtR); if (far > .86 && ktH(gl_FragCoord.xy) < (far - .86) / .13) discard; }\n#ifdef USE_COLOR\n#undef USE_COLOR\n#endif\ndiffuseColor.rgb *= vC4.rgb * vC4.a;`)
      .replace(anchor('#include <roughnessmap_fragment>'), '#include <roughnessmap_fragment>\nroughnessFactor = mix(.92, .3, vK4.b);')
      .replace(anchor('#include <emissivemap_fragment>'), '#include <emissivemap_fragment>\ntotalEmissiveRadiance += diffuseColor.rgb * vK4.r * 1.15;')
      // paint and glass hold the sky and the street's lit band: no probe, the same everywhere
      .replace(anchor('#include <opaque_fragment>'), `if (vK4.b > .3) { vec3 V = normalize(vKw - cameraPosition), N = normalize((vec4(normal, 0.) * viewMatrix).xyz), R = reflect(V, N); float f = .05 + .95 * pow(1. - clamp(dot(-V, N), 0., 1.), 4.); vec3 c = mix(uKtHor, uKtTop, smoothstep(0., .7, R.y)); float roof = .12 + .14 * ktH(floor(vec2(atan(R.x, R.z) * 9.)) + 5.); vec3 low = vec3(.06, .062, .07) + vec3(1., .72, .42) * .55 * smoothstep(.0, .05, R.y) * smoothstep(roof, .03, R.y) * step(.35, ktH(floor(vec2(atan(R.x, R.z) * 26.)) + 9.)); c = mix(low, c, smoothstep(roof - .03, roof + .03, R.y)); outgoingLight += c * f * smoothstep(.3, 1., vK4.b) * .8 * vC4.a; }\n#include <opaque_fragment>`);
  };
  if (fade) { const base = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { base(s, r); s.uniforms.uKtF = { value: new THREE.Vector2(...fade) }; const put = (k, a, b) => { if (!s[k].includes(a)) throw new Error(`street kit fade: ${a.slice(0, 40)}`); s[k] = s[k].replace(a, b); };
    put('vertexShader', 'varying vec3 vKw;', 'varying vec3 vKw; varying float vKd;'); put('vertexShader', '#ifdef USE_BATCHING\nvKw =', '#ifdef USE_BATCHING\nvKd = distance((modelMatrix * batchingMatrix * vec4(0., 0., 0., 1.)).xz, cameraPosition.xz); vKw =');
    put('fragmentShader', 'varying vec3 vKw;', 'varying vec3 vKw; varying float vKd; uniform vec2 uKtF;');
    put('fragmentShader', '{ float far = vK4.a > .998 ? 0. : length(vKw - cameraPosition) / (vK4.a * 400. * uKtR); if (far > .86 && ktH(gl_FragCoord.xy) < (far - .86) / .13) discard; }',
      `{ float R = vK4.a * ${FADE_M}., far = vK4.a > .998 ? 0. : vKd / (R * uKtF.x * uKtR), h = ktH(gl_FragCoord.xy); if (far > .86 && h < (far - .86) / .13) discard; if (vK4.a < .998) { float n = max(16., R * .16) * uKtF.y * uKtR, k = smoothstep(n, n * ${BAND}, vKd); if (vK4.g > .9 || abs(vK4.g - .25) < .1 ? h >= k : h < k) discard; } }`); }; }
  m.customProgramCacheKey = () => (fade ? 'bf-street-kit-2f' : 'bf-street-kit-2'); return m;
}

export class StreetKit {
  constructor(parent, K, list, { low = false, sky = {}, name = 'Street kit', fade = false } = {}) {
    this.group = new THREE.Group(); this.group.name = name; parent.add(this.group); this.low = low; this.t = 0; this.fade = fade;
    const items = this.items = list.filter((q) => K.get(q.asset)), names = [...new Set(items.map((q) => q.asset))]; this.material = streetKitMaterial(K.tex, sky, fade ? [low ? .7 : 1, (low ? .5 : 1) * (+fade || 1)] : null); if (!items.length) return;
    let V = 0, I = 0; for (const n of names) for (const g of K.get(n).geos) { V += g.attributes.position.count; I += g.index.count; }
    const B = this.mesh = new THREE.BatchedMesh(items.length + (fade ? TWINS : 0), V, I, this.material); B.name = name; B.userData.bake = false; B.castShadow = false; B.receiveShadow = true; B.sortObjects = false; B.frustumCulled = false; lightUploads(B); this.group.add(B);
    const id = new Map(); for (const n of names) id.set(n, K.get(n).geos.map((g, i) => B.addGeometry(fade ? faded(g, i, K.get(n).reach) : g)));
    for (const L of id.values()) for (const n of L) B.getBoundingSphereAt(n, new THREE.Sphere()); releaseAfterUpload(B.geometry, { index: false });   // (its own spheres first: they are read off the corners)
    const M = this._m = new THREE.Matrix4(), Q = this._q = new THREE.Quaternion(), E = this._e = new THREE.Euler(), S = new THREE.Vector3(), P = new THREE.Vector3(), white = new THREE.Color(1, 1, 1), c = new THREE.Color();
    for (const q of items) { const a = K.get(q.asset), g = a.geos[0], bb = g.boundingBox; q.ids = id.get(q.asset); q.reach = a.reach * (low ? .7 : 1); q.nearM = Math.max(16, a.reach * .16) * (low ? .5 : 1) * (+fade || 1); q.lod = 1; q.i = B.addInstance(q.ids[1]); B.setMatrixAt(q.i, M.compose(P.set(q.x, q.y, q.z), Q.setFromEuler(E.set(0, (q.rot || 0) * Math.PI / 180, 0)), S.setScalar(q.scale || 1))); B.setColorAt(q.i, q.paint ? c.set(q.paint) : white); B.setVisibleAt(q.i, false); q.on = false;
      const k = K.foot?.[q.asset] ?? FOOT[q.asset] ?? 1; q.fw = Math.max(.5, (bb.max.x - bb.min.x)) * k; q.fd = Math.max(.5, (bb.max.z - bb.min.z)) * k; q.foot = k > 0 && q.foot !== false; }
    // the dark under things
    const cap = this.cap = Math.min(low ? 60 : 180, items.length), g = new THREE.PlaneGeometry(1, 1); g.rotateX(-Math.PI / 2); this.footMat = new THREE.MeshBasicMaterial({ color: '#05070a', transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -8, polygonOffsetUnits: -8 });
    this.footMat.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec2 vQ;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvQ = position.xz * 2.;'); s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec2 vQ;').replace(anchor('#include <opaque_fragment>'), 'vec2 e = smoothstep(vec2(1.), vec2(.5), abs(vQ)); diffuseColor.a = .62 * e.x * e.y;\n#include <opaque_fragment>'); }; this.footMat.customProgramCacheKey = () => 'bf-street-foot';
    this.feet = new THREE.InstancedMesh(g, this.footMat, Math.max(1, cap)); this.feet.name = 'Street kit, the dark under it'; this.feet.count = 0; this.feet.frustumCulled = false; this.feet.userData.bake = false; this.feet.renderOrder = 5; this.group.add(this.feet);
    this.count = items.length;
  }
  /** (fade) A second place in the batch for a thing between its two models: both stand, each with the other's holes. */
  _pair(q, both) {
    if (both && q.twin == null) { if (!this.spare) { this.spare = []; for (let i = 0; i < TWINS; i++) { const t = this.mesh.addInstance(q.ids[0]); this.mesh.setVisibleAt(t, false); this.mesh.setColorAt(t, _C.set(1, 1, 1)); this.spare.push(t); } } if (!this.spare.length) return; q.twin = this.spare.pop(); this.mesh.getMatrixAt(q.i, this._m); this.mesh.setMatrixAt(q.twin, this._m); this.mesh.getColorAt(q.i, _C); this.mesh.setColorAt(q.twin, _C); this.mesh.setGeometryIdAt(q.twin, q.ids[1 - q.lod]); this.mesh.setVisibleAt(q.twin, true); }
    else if (!both && q.twin != null) { this.mesh.setVisibleAt(q.twin, false); this.spare.push(q.twin); q.twin = null; }
  }
  /** [central park, 19 Dec 2026] The things by 64 m cells of ground, so a tick looks only at those near by (a park's drive has 21,000: fences, plants, rocks); what moves is kept apart. */
  _sort() { this.cells = new Map(); this.loose = []; this.far = 0; for (const q of this.items) { this.far = Math.max(this.far, q.reach); if (q.moves || q.loose) { this.loose.push(q); continue; } const i = Math.floor(q.x / 64), j = Math.floor(q.z / 64), k = `${i},${j}`; let c = this.cells.get(k); if (!c) this.cells.set(k, c = { x: i * 64 + 32, z: j * 64 + 32, list: [], on: false, far: 0 }); c.list.push(q); c.far = Math.max(c.far, q.reach); } }
  /** k: how far off its things stand, and how near in full, of their own distances (a slower computer: js/engine/world.js). */
  setReach(k) { if (!this.mesh) return; const f = k / (this.reachK ?? 1); this.reachK = k; this.material.userData.uKtR.value = k; for (const q of this.items) { q.reach *= f; q.nearM *= f; } this._sort(); for (const c of this.cells.values()) c.on = c.list.some((q) => q.on); this.t = 0; }
  move(q, x, y, z, rot) { if (!q.moves && !q.loose) { q.loose = true; this.cells = null; } q.x = x; q.y = y; q.z = z; q.rot = rot; this.mesh.setMatrixAt(q.i, this._m.compose(_P.set(x, y, z), this._q.setFromEuler(this._e.set(0, rot * Math.PI / 180, 0)), _S.setScalar(q.scale || 1))); if (q.twin != null) this.mesh.setMatrixAt(q.twin, this._m); }
  tick(dt, camera, force = false) {
    const e = camera.position || camera, jump = typeof this.fade === 'number' && (this._at ? Math.hypot(e.x - this._at.x, e.z - this._at.z) > 6 : true);      // ([santorini treatment] after a jump everything is looked at again at once)
    if (!this.mesh || !force && this.t++ % 8 && !jump) return; if (typeof this.fade === 'number') this._at = { x: e.x, z: e.z }; const c = camera.position || camera, near = this._near ||= []; near.length = 0;
    if (!this.cells) this._sort();
    const look = (q) => { const d = Math.hypot(q.x - c.x, q.z - c.z), on = d < q.reach && !q.hidden, band = this.fade && on && d > q.nearM - 3 && d < q.nearM * BAND + 3, k = band ? q.lod : d < q.nearM * (this.fade ? 1.1 : q.lod ? 1 : 1.15) ? 0 : 1; if (this.fade && !band) this._pair(q, false); if (on !== q.on) { q.on = on; this.mesh.setVisibleAt(q.i, on); } if (on && k !== q.lod) { q.lod = k; this.mesh.setGeometryIdAt(q.i, q.ids[k]); } if (band) this._pair(q, true); if (on && q.foot && d < (this.low ? 45 : 90)) near.push([d, q]); };
    for (const q of this.loose) look(q);
    for (const k of this.cells.values()) { const close = Math.hypot(k.x - c.x, k.z - c.z) < k.far + 46; if (close) { for (const q of k.list) look(q); k.on = true; } else if (k.on) { k.on = false; for (const q of k.list) if (q.on) { q.on = false; if (this.fade) this._pair(q, false); this.mesh.setVisibleAt(q.i, false); } } }
    near.sort((a, b) => a[0] - b[0]); const n = Math.min(this.cap, near.length); for (let i = 0; i < n; i++) { const q = near[i][1], s = q.scale || 1; this.feet.setMatrixAt(i, this._m.compose(_P.set(q.x, q.y + .035, q.z), this._q.setFromEuler(this._e.set(0, (q.rot || 0) * Math.PI / 180, 0)), _S.set((q.fw + .7) * s, 1, (q.fd + .7) * s))); } this.feet.count = n; this.feet.visible = n > 0; if (n) this.feet.instanceMatrix.needsUpdate = true;
  }
  dispose() { this.mesh?.dispose(); this.feet?.geometry.dispose(); this.footMat?.dispose(); this.material.dispose(); this.group.removeFromParent(); }
}
const _P = new THREE.Vector3(), _S = new THREE.Vector3(), _C = new THREE.Color(), TWINS = 192;

// ---------------------------------------------------------------------------------------------------------------- where things stand
const h01 = (a, b = 0) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
/** Round places on the ground that are taken: by 12 m cells, the wide ones apart. */
class Spots {
  constructor(list) { this.m = new Map(); this.wide = []; for (const q of list) this.push(q); }
  push(q) { if (!(q.r < 12)) { this.wide.push(q); return; } const k = (Math.floor(q.x / 12) + 32768) * 65536 + Math.floor(q.z / 12) + 32768, c = this.m.get(k); if (c) c.push(q); else this.m.set(k, [q]); }
  hit(x, z, r) { const on = (q) => (q.x - x) ** 2 + (q.z - z) ** 2 < (q.r + r) ** 2, R = r + 12; for (const q of this.wide) if (on(q)) return true; for (let i = Math.floor((x - R) / 12); i <= Math.floor((x + R) / 12); i++) for (let j = Math.floor((z - R) / 12); j <= Math.floor((z + R) / 12); j++) { const c = this.m.get((i + 32768) * 65536 + j + 32768); if (c) for (const q of c) if (on(q)) return true; } return false; }
}
/** What each kind of street has: at the kerb, at the walls' foot; [asset, weight, length along the street]. gap: the mean free pavement between two, m */
export const SETS = {
  ginza: { kerb: [['planter', 5, 2], ['gardpipe', 3, 3.1], ['bollard', 2, .4], ['bench', 1, 1.8]], wall: [['ueki', 4, 2.6], ['satsuki', 1, 1.8], ['board', 2, .7]], gapK: 5, gapW: 9 },
  shops: { kerb: [['gardpipe', 6, 3.1], ['bikes', 2, 3.9], ['hako', 1, 1], ['shokasen', .6, .6], ['planter', 1.4, 2]], wall: [['jihans', 3, 3.7], ['board', 4, .7], ['bikes', 2.5, 3.9], ['ueki', 2.5, 2.6], ['scooter', 1, 1], ['chochins', 1.5, 4]], gapK: 4, gapW: 6 },
  bars: { kerb: [['gardpipe', 4, 3.1], ['bikes', 3, 3.9]], wall: [['izaka', 5, 3], ['chochins', 5, 4], ['board', 2, .7], ['jihans', 1, 3.7]], gapK: 5, gapW: 2.5 },
  office: { kerb: [['planter', 4, 2], ['bollard', 2, .4], ['bench', 2, 1.8], ['hako', 1, 1], ['shokasen', .5, .6]], wall: [['ikegaki', 5, 3.2], ['satsuki', 3, 1.8], ['ueki', 2, 2.6], ['cafe', 1.3, 3]], gapK: 8, gapW: 7 },
  ministry: { kerb: [['gardpipe', 5, 3.1], ['hako', 1, 1], ['shokasen', .5, .6]], wall: [], gapK: 7, gapW: 12 },
  park: { kerb: [['gardpipe', 3, 3.1], ['bollard', 1, .4]], wall: [['bench', 3, 1.8], ['satsuki', 5, 1.8], ['iwa', 1, 2.6], ['toro', .7, 1]], gapK: 11, gapW: 6 },
  hanami: { kerb: [], wall: [['bench', 3, 1.8]], gapK: 9, gapW: 15 },
  moat: { kerb: [['gardpipe', 2, 3.1]], wall: [['bench', 2, 1.8], ['satsuki', 2, 1.8]], gapK: 22, gapW: 16 },
};
const CARS = [['taxi', '#222b42', 3], ['taxi', '#222b42', 1], ['taxi', '#1d2024', 1.4], ['taxi', '#e0a52a', 1], ['sedan', '#15171a', 3], ['sedan', '#c9ccce', 2], ['sedan', '#f1f2f0', 2], ['hatch', '#e9ebea', 2], ['hatch', '#7f9fb4', 1], ['hatch', '#a33a36', .7], ['suv', '#2b2e33', 1.6], ['suv', '#f1f2f0', 1.2], ['kei', '#f3f4f2', 3], ['truck', '#f2f3f2', 1.6], ['scooter', '#f1f2f0', .8]];
const LEN = { taxi: 4.4, sedan: 4.7, hatch: 4, suv: 4.6, kei: 3.4, truck: 5.4, bus: 10.5, scooter: 1.8, teamcar: 4.8 };
const choose = (L, r, w = 1) => { const T = L.reduce((a, q) => a + q[w], 0); let t = r * T; for (const q of L) if ((t -= q[w]) <= 0) return q; return L[L.length - 1]; };

/**
 * cfg: scene "street": { zones: [{ fromM, toM, side?, set }], lamps: [{ fromM, toM, side?, kind, everyM }], cars: [{ fromM, toM, side?, gapM, rank? }], items: [{ asset, atM, side, lat? | back?, rot? }], fences: [{ fromM, toM, side, back, gates: [m] }], roofs: true, signals: true }
 * A: the avenue; buildings: [{ pts, x, z, r, height, s }]; clear: [{ x, z, r }] (trees, boards); crowd(s): are the race's people there? → [{ asset, x, y, z, rot }]
 */
export function planStreet(cfg, { A, frameAt, buildings = [], clear = [], crowd = () => false, low = false }) {
  const out = [], G = 24, bg = new Map(), cell = (i, j) => (i + 32768) * 65536 + j + 32768, inside = (x, z, pts) => { let c = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [a, b] = pts[i], [d, e] = pts[j]; if ((b > z) !== (e > z) && x < (d - a) * (z - b) / (e - b) + a) c = !c; } return c; };
  for (const b of buildings) for (let i = Math.floor((b.x - b.r) / G); i <= Math.floor((b.x + b.r) / G); i++) for (let j = Math.floor((b.z - b.r) / G); j <= Math.floor((b.z + b.r) / G); j++) { const k = cell(i, j); (bg.get(k) || bg.set(k, []).get(k)).push(b); }
  const built = (x, z) => { const L = bg.get(cell(Math.floor(x / G), Math.floor(z / G))); if (L) for (const b of L) if (inside(x, z, b.pts)) return true; return false; }, taken = new Spots(clear), end = A.end;
  const F = (s) => { const f = frameAt(Math.max(0, Math.min(end - .5, s))), k = A.fr[Math.max(0, Math.min(A.fr.length - 1, Math.round(s / A.step)))]; return { x: f.x, y: f.y, z: f.z, fx: k.fx, fz: k.fz }; };
  const half = (s, sd) => { const p = A.profile(s); return [sd < 0 ? p.left : p.right, sd < 0 ? p.walkL : p.walkR]; }, free = (x, z, r) => !taken.hit(x, z, r), road = (s, pad) => A.sites.some((c) => Math.abs(c.s - s) < 4 + pad) || A.stubs.some((c) => Math.abs(c.j.atM - s) < 20 + pad);
  /** face: 'road' looks at the road, 'along' faces up the road, 'wall' its back to the road */
  const put = (asset, s, sd, lat, { face = 'road', L = 1, r = L / 2, force = false, rot = 0, paint = null, up = 0, scale = 1 } = {}) => {
    const f = F(s), x = f.x - f.fz * sd * lat, z = f.z + f.fx * sd * lat; if (!force && (!free(x, z, r * .8) || built(x, z))) return null; const y = (A.groundAt(x, z) ?? A.heightAt?.(x, z) ?? f.y + .25) + up;
    // (a model's front is three's −z)
    const nx = face === 'road' ? f.fz * sd : f.fx, nz = face === 'road' ? -f.fx * sd : f.fz, yaw = Math.atan2(-nx, -nz) * 180 / Math.PI + rot, q = { asset, x, y, z, rot: yaw, paint, scale, s }; out.push(q); taken.push({ x, z, r: r * .8 }); return q;
  };
  const wallAt = (s, sd) => { const f = F(s), [h, w] = half(s, sd); for (let l = h + 1.6; l < h + w + 7; l += .25) { const x = f.x - f.fz * sd * l, z = f.z + f.fx * sd * l; if (built(x, z)) return l; } return null; };
  // what was asked for by name first, then signals and lamps, then the fences, then the rest fills in round them
  for (const q of cfg.items || []) { const sd = q.side === 'left' ? -1 : 1, [h, w] = half(q.atM, sd); put(q.asset, q.atM, sd, q.lat ?? h + (q.back ?? w * .5), { face: q.face || 'road', r: q.r ?? 2, force: true, rot: q.rot || 0, paint: q.paint, scale: q.scale || 1, up: q.up || 0 }); if (q.y != null) out[out.length - 1].y = q.y; if (q.foot === false) out[out.length - 1].foot = false;
    // ([pittsburgh showcase] xz: its place on the map, not by the road; yaw: the way it faces, likewise; parts: a building of many pieces, [asset, x, y, z, rot] each from the first one's place)
    const o = out[out.length - 1]; if (q.xz) { [o.x, o.z] = q.xz; if (q.y == null) o.y = (A.groundAt(o.x, o.z) ?? A.heightAt?.(o.x, o.z) ?? o.y) + (q.up || 0); } if (q.yaw != null) o.rot = q.yaw; if (q.parts) { const a = o.rot * Math.PI / 180, c = Math.cos(a), n = Math.sin(a), k = o.scale || 1; for (const [asset, x, y, z, r = 0] of q.parts) out.push({ asset, x: o.x + (x * c + z * n) * k, y: o.y + y * k, z: o.z + (z * c - x * n) * k, rot: o.rot + r, scale: k, s: o.s }); } }
  for (const z of cfg.every || []) { const sd = z.side === 'left' ? -1 : 1; for (let s = z.fromM, n = 0; s <= z.toM; s += z.everyM * (.85 + .3 * h01(s, sd * 2.2)), n++) { if (crowd(s) && !z.inCrowd) continue; const l = z.lat + (z.spread || 0) * h01(s, 17), f = F(s), x = f.x - f.fz * sd * l, zz = f.z + f.fx * sd * l; if (z.flatM && A.heightAt && Math.abs(A.heightAt(x + 1.5, zz) - A.heightAt(x - 1.5, zz)) + Math.abs(A.heightAt(x, zz + 1.5) - A.heightAt(x, zz - 1.5)) > z.flatM) continue; if (A.side) { const e = (z.r ?? 1.2) * .75; if (built(x + e, zz) || built(x - e, zz) || built(x, zz + e) || built(x, zz - e)) continue; } put(z.assets ? z.assets[Math.floor(h01(s, 29) * z.assets.length)] : z.asset, s, sd, l, { face: z.face || 'road', rot: (z.rot || 0) + (z.turn || 0) * (h01(s, 5) - .5), r: z.r ?? 1.2, paint: z.paints ? z.paints[Math.floor(h01(s, 41) * z.paints.length)] : z.paint, scale: z.scales ? z.scales[0] + (z.scales[1] - z.scales[0]) * h01(s, 43) : 1 }); if (z.y != null && out[out.length - 1].asset === z.asset) out[out.length - 1].y = z.y; } }
  if (cfg.signals !== false) for (const c of A.sites) for (const sd of [1, -1]) { const h = sd > 0 ? c.right : c.left, f = F(c.s + sd * 2.9), lat = h + .7, x = f.x - f.fz * sd * lat, z = f.z + f.fx * sd * lat; out.push({ asset: 'signal', x, y: f.y + .25, z, rot: Math.atan2(-f.fx * sd, -f.fz * sd) * 180 / Math.PI + 180, scale: 1 }); taken.push({ x, z, r: .5 }); }
  for (const z of cfg.lamps || []) for (let s = z.fromM + 6; s < z.toM - 4; s += z.everyM || 28) for (const sd of z.side ? [z.side === 'left' ? -1 : 1] : [1, -1]) { if (road(s, 3)) continue; const [h] = half(s, sd); for (const d of [0, 3, -3, 5.5]) if (put(z.kind || 'lamp', s + d, sd, h + .62, { r: .6, rot: z.kind === 'gaslamp' ? 90 : 0 })) break; }
  // [patios treatment] "tight": pieces that touch on a bend too (stepM measured along the fence, not along the road's middle), none standing alone (runs shorter than `least` pieces are left out), nor before a house that stands within clearM of it: its door opens on the pavement
  const tight = (z, sd) => { const step = z.stepM || 3, run = [], flush = () => { if (run.length >= (z.least ?? 3)) out.push(...run); run.length = 0; }, at = (s) => { const [h, w] = half(s, sd), l = h + w + (z.back ?? .5), f = F(s); return [f.x - f.fz * sd * l, f.z + f.fx * sd * l]; }; for (let s = z.fromM; s < z.toM;) { const a = at(s), q = at(s + 1), k = Math.hypot(q[0] - a[0], q[1] - a[1]) || 1, e = s + step / k, b = at(e), x = (a[0] + b[0]) / 2, zz = (a[1] + b[1]) / 2, L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, ux = (b[0] - a[0]) / L, uz = (b[1] - a[1]) / L, m = (s + e) / 2; s = e; if (road(m, -2) || A.wallAt?.(m, sd) || A.side?.covers(x, zz, 1.2) || [-1.4, 0, 1.4].some((o) => built(x + ux * o, zz + uz * o) || z.clearM && built(x + ux * o - uz * sd * z.clearM, zz + uz * o + ux * sd * z.clearM))) { flush(); continue; } run.push({ asset: z.asset, x, y: A.groundAt(x, zz) ?? F(m).y + .25, z: zz, rot: Math.atan2(-uz * sd, ux * sd) * 180 / Math.PI }); } flush(); };
  for (const z of cfg.fences || []) { const sd = z.side === 'left' ? -1 : 1; if (!z.gateM) for (const g of z.gates || []) { const [h, w] = half(g, sd); put('mon', g, sd, h + w + (z.back ?? .5), { force: true, r: 5, face: 'road' }); } if (z.tight) { tight(z, sd); continue; } for (let s = z.fromM + 2; s < z.toM - 2; s += z.stepM ? z.stepM : z.asset === 'ikegaki' ? 3.1 : z.asset === 'takegaki' ? 3 : 4) { if (road(s, -2) || (z.gates || []).some((g) => Math.abs(g - s) < (z.gateM || 6.4))) continue; const [h, w] = half(s, sd), l = h + w + (z.back ?? .5), f = F(s), x = f.x - f.fz * sd * l, zz = f.z + f.fx * sd * l; if (built(x, zz) || A.side && [-1.7, 1.7].some((e) => built(x + f.fx * e, zz + f.fz * e))) continue; out.push({ asset: z.asset || 'saku', x, y: A.groundAt(x, zz) ?? f.y + .25, z: zz, rot: Math.atan2(-f.fz * sd, f.fx * sd) * 180 / Math.PI }); if (z.hedge && !low) { const l2 = l + 1.1, X = f.x - f.fz * sd * l2, Z = f.z + f.fx * sd * l2; if (!built(X, Z)) out.push({ asset: 'ikegaki', x: X, y: A.groundAt(X, Z) ?? f.y + .25, z: Z, rot: Math.atan2(-f.fz * sd, f.fx * sd) * 180 / Math.PI, scale: 1.3 }); } } }
  for (const z of cfg.zones || []) for (const sd of z.side ? [z.side === 'left' ? -1 : 1] : [-1, 1]) {
    const T = cfg.sets?.[z.set] || SETS[z.set] || SETS.shops, k = (low ? 2 : 1) * (z.sparse || 1);
    if (T.kerb.length) for (let s = z.fromM + 2 + 4 * h01(z.fromM, sd), n = 0; s < z.toM - 2; n++) { const [a, , L] = choose(T.kerb, h01(s, sd * 3.1)), [h, w] = half(s + L / 2, sd); s += L / 2; if (w > 1.8 && !road(s, L / 2) && !crowd(s)) { const run = a === 'gardpipe' ? 1 + Math.floor(3 * h01(s, 7)) : 1; for (let i = 0; i < run; i++) put(a, s + i * 3.06, sd, h + (a === 'gardpipe' ? .42 : a === 'bikes' ? 1.2 : .8), { L, face: a === 'bench' ? 'road' : 'road', rot: a === 'bench' || a === 'bikes' ? 180 : 0, r: a === 'gardpipe' ? .8 : L / 2 }); s += (run - 1) * 3.06; } s += L / 2 + T.gapK * k * (.4 + 1.2 * h01(s, 5)); }
    if (T.wall.length) for (let s = z.fromM + 2 + 5 * h01(z.fromM, sd * 9); s < z.toM - 2;) { const [a, , L] = choose(T.wall, h01(s, sd * 5.3)); s += L / 2; if (!road(s, L / 2)) { const [h, w] = half(s, sd), f = wallAt(s, sd), deep = { jihans: .45, bikes: 1, ikegaki: .5, satsuki: .8, bench: .4, cafe: 1.5, ueki: .4, izaka: .6, chochins: .35, scooter: .5, board: .5, iwa: .7, toro: .5 }[a] || .5, l = (f ?? h + w + (z.set === 'park' || z.set === 'moat' || z.set === 'office' ? .9 : -.4)) - deep; if (l > h + 1.5 && !(crowd(s) && l < h + 3.6) && !(a === 'jihans' && f == null)) put(a, s, sd, l, { L, rot: a === 'scooter' ? 90 : 0, up: 0 }); } s += L / 2 + T.gapW * k * (.35 + 1.3 * h01(s, 11)); }
  }
  for (const z of cfg.cars || []) for (const sd of z.side ? [z.side === 'left' ? -1 : 1] : [1, -1]) for (let s = z.fromM + 8 * h01(z.fromM, sd * 2), n = 0; s < z.toM - 6; n++) {
    const r = h01(s * .7, sd * 8.1), [a, paint] = z.rank ? CARS[Math.floor(r * 4)] : h01(s, 33) < .045 && !low ? ['bus', null] : choose(CARS, r, 2), L = LEN[a], [h] = half(s + L / 2, sd); s += L / 2;
    if (h > 6.1 && !road(s, L / 2 + 5) && !crowd(s) && !built(F(s).x, F(s).z)) { const f = F(s), lat = h - (a === 'bus' || a === 'truck' ? 1.45 : 1.12), x = f.x - f.fz * sd * lat, zz = f.z + f.fx * sd * lat, dir = (sd < 0 ? 1 : -1) * (cfg.drive === 'right' ? -1 : 1); out.push({ asset: a, x, y: f.y + .09, z: zz, rot: Math.atan2(-f.fx * dir, -f.fz * dir) * 180 / Math.PI + (h01(s, 3) - .5) * 1.6, paint }); }
    s += L / 2 + (z.rank ? .9 : 1.2 + h01(s, 21) ** 2.2 * (z.gapM || 46));
  }
  // rooftop plant on the roofs one can see
  const RF = cfg.roofs || {}; if (cfg.roofs !== false) for (const b of buildings) { if (b.near > (RF.nearM ? RF.nearM * (low ? .5 : 1) : low ? 45 : 95) || b.height < 9 || b.height > (RF.maxH || 62)) continue; const r = h01(b.x, b.z), y = (b.y ?? 0) + b.height + .05, place = (a, k, sc = 1) => { for (const q of [.0, .28, -.28, .45]) { const ux = Math.cos(r * 6.28 + k), uz = Math.sin(r * 6.28 + k), x = b.x + ux * b.r * q * .7, z = b.z + uz * b.r * q * .7; if ([[0, 0], [2.6, 0], [-2.6, 0], [0, 2], [0, -2]].every(([i, j]) => inside(x + i, z + j, b.pts))) { out.push({ asset: a, x, y, z, rot: b.yaw ?? 0, scale: sc, foot: false }); return; } } }; if (RF.tank) { if (r < (RF.share ?? .5) && b.height > 20) place('watertank', 1.3, 1.25); if (r > .3) place('shitsugaiki', 3); continue; } place('shitsugaiki', 0); if (r > .55) place('suiso', 2.1, .9); if (r < .2 && b.height > 26) place('antena', 4.2); }
  return out;
}
