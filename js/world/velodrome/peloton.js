// The riders inside the track, and the bikes that stand about: the very model you ride yourself (js/world/rider.js, on its track bike), as often as it is needed, in a handful of drawings. One
// turn of the pedals is worked out once by the rider's own limbs and kept in a small sheet; each one here reads his place in it, spins his wheels, wears his team's colours. Not on Light and
// phones, which keep the simple figures (people.js). [28 Dec 2026, the owner: "bikers in the infield need to be the high quality model"]
//
//   const P = await Peloton.load(group, loadRider, looks, { quality })     looks: [{ jersey: { a, b, pattern }, shorts, frame: { a, b }, wheels, helmet, skin }] (CSS colours)
//   P.begin(camera) · P.add({ x, y, z, yaw, look, crank 0–1, spin (rad), lean, rider: true | false (a bike alone) }) · P.end() · dispose()
import * as THREE from '../../../vendor/three.js';
import { indoor } from '../../engine/indoor.js';

export const TURN = 60, MAX = 120, WIDE = 7;
/** From how far off (m) the light body, and from how far the whole in its lightest form. */
export const FROM = { high: [15, 36, 120], balanced: [8, 22, 95] };
const PATTERN = { plain: 0, bands3: 1, hoops: 2, sash: 4, panel: 5, fade: 7 };

const MOVE = (bones, hubs) => /* glsl */`attribute vec4 skinIndex, skinWeight, aAt, aRide; uniform sampler2D uTurn; flat varying float vId;
  mat4 bfBone(float b, int row){ int x = int(b + .5) * 3; vec4 a = texelFetch(uTurn, ivec2(x, row), 0), c = texelFetch(uTurn, ivec2(x + 1, row), 0), d = texelFetch(uTurn, ivec2(x + 2, row), 0); return transpose(mat4(a, c, d, vec4(0., 0., 0., 1.))); }
  void mount(inout vec3 p, inout vec3 n){ int row = int(mod(floor(aRide.x * ${TURN}.), ${TURN}.)); vId = aRide.w; float b0 = skinIndex.x;
    for (int k = 0; k < 2; k++) if (abs(b0 - (k == 0 ? ${bones[0]}. : ${bones[1]}.)) < .5) { vec2 h = k == 0 ? vec2(${hubs[0]}) : vec2(${hubs[1]}), q = p.yz - h; float c = cos(aRide.y), s = sin(aRide.y); p.yz = h + vec2(q.x * c - q.y * s, q.x * s + q.y * c); n.yz = vec2(n.y * c - n.z * s, n.y * s + n.z * c); }
    mat4 m = bfBone(b0, row) * skinWeight.x; if (skinWeight.y > 0.) m += bfBone(skinIndex.y, row) * skinWeight.y; if (skinWeight.z > 0.) m += bfBone(skinIndex.z, row) * skinWeight.z; if (skinWeight.w > 0.) m += bfBone(skinIndex.w, row) * skinWeight.w;
    p = (m * vec4(p, 1.)).xyz; n = mat3(m) * n; { float c = cos(aRide.z), s = sin(aRide.z); p.xy = vec2(p.x * c - p.y * s, p.x * s + p.y * c); n.xy = vec2(n.x * c - n.y * s, n.x * s + n.y * c); }
    float c = cos(aAt.w), s = sin(aAt.w); p = vec3(p.x * c + p.z * s, p.y, -p.x * s + p.z * c) + aAt.xyz; n = vec3(n.x * c + n.z * s, n.y, -n.x * s + n.z * c); }`;
const LOOK = /* glsl */`uniform sampler2D uLooks; flat varying float vId; vec4 bfLook(int k){ return texelFetch(uLooks, ivec2(k, int(vId + .5)), 0); }`;
// (the kit's colours, each rider's own instead of one for the drawing)
const OWN = '#define uJA bfLook(0).rgb\n#define uJB bfLook(1).rgb\n#define uSh bfLook(2).rgb\n#define uFA bfLook(3).rgb\n#define uFB bfLook(4).rgb\n#define uWh vec3(.012)\n#define uHm vec4(bfLook(5).rgb, 1.)\n#define uSk vec4(bfLook(6).rgb, 1.)\n#define uKS vec4(uKSall.x, bfLook(0).a, uKSall.zw)\n';
export const KIT = 'uniform vec4 uKS; uniform vec3 uJA, uJB, uJP, uJQ, uSh, uFA, uFB, uWh; uniform vec4 uSk, uSv, uLg, uHm, uSo, uGl;';

/** The triangles of some of a model's parts (they lie one part after the other). */
const pick = (index, parts, names) => { const out = []; let t = 0; for (const [k, n] of Object.entries(parts)) { if (names.includes(k)) for (let i = t * 3; i < (t + n) * 3; i++) out.push(index[i]); t += n; } return out; };

export class Peloton {
  static async load(group, loadRider, looks, { quality = 'high' } = {}) {
    const url = (f) => new URL(`../../../models/${f}`, import.meta.url), [r, light, parts] = await Promise.all([loadRider(), loadRider({ lod: true }).catch(() => null), fetch(url('rider.json')).then((q) => q.json()).then((d) => ({ full: d.parts, hubs: [d.rig.frontHub, d.rig.rearHub] }))]);
    const lp = await fetch(url('rider-lod.json')).then((q) => q.json()).then((d) => d.parts); await r.setKit({ jersey: { a: '#ff7a1a', b: '#ffffff', pattern: 'bands3' }, shorts: '#121418', frame: { a: '#ff7a1a', b: '#ffffff' }, helmet: '#ffffff', skin: '#e0b08f', socks: '#ffffff' });
    await light?.setBody?.({ face: 'm2', headwear: 'bare', noGlasses: true }); await r.setBody?.({ face: 'm2' });      // ([new riders, 2 Jan 2027] the new people here too; the long helmet is a drawing of its own)
    return new Peloton(group, r, light, { ...parts, light: lp }, looks, quality);
  }
  constructor(group, r, light, parts, looks, quality) {
    this.from = FROM[quality] || FROM.balanced; this.model = r; this.light = light; const mesh = r.mesh, S = mesh.skeleton, nb = S.bones.length, at = (n) => S.bones.findIndex((b) => b.name === n), bones = [at('wheelF'), at('wheelR')];
    // one turn of the pedals: three rows of each bone's matrix, bone by bone
    const T = new Float32Array(nb * 3 * TURN * 4), m = new THREE.Matrix4(), o = new THREE.Vector3(), f = new THREE.Vector3(0, 0, 1); for (let i = 0; i < 12; i++) r.update(o, f, i * .01, 0, .5);
    for (let k = 0; k < TURN; k++) { r.update(o, f, k / TURN * Math.PI * 2, 0, 0); for (let b = 0; b < nb; b++) { const e = m.multiplyMatrices(S.bones[b].matrix, S.boneInverses[b]).elements; for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) T[(k * nb * 3 + b * 3 + i) * 4 + j] = e[j * 4 + i]; } }
    // the person's own joints (he has a neck of two more than the bike's model)
    const PM = mesh.children.find((q) => q.name === 'rider-look'), PL = light?.mesh.children.find((q) => q.name === 'rider-look'), pb = PM?.skeleton.bones.length || 0, T2 = new Float32Array(Math.max(1, pb) * 3 * TURN * 4); if (PM) for (let k = 0; k < TURN; k++) { r.update(o, f, k / TURN * Math.PI * 2, 0, 0); const S2 = PM.skeleton; for (let b = 0; b < pb; b++) { const e = m.multiplyMatrices(S2.bones[b].matrix, S2.boneInverses[b]).elements; for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) T2[(k * pb * 3 + b * 3 + i) * 4 + j] = e[j * 4 + i]; } }
    const data = (a, w, h) => { const t = new THREE.DataTexture(a, w, h, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t; }; this.turn = data(T, nb * 3, TURN);
    const L = new Float32Array(looks.length * WIDE * 4), c = new THREE.Color(); looks.forEach((q, i) => [q.jersey.a, q.jersey.b, q.shorts || '#121418', q.frame?.a || q.jersey.a, q.frame?.b || q.jersey.b, q.helmet || '#f4f4f1', q.skin || '#e0b08f'].forEach((h, k) => { c.set(h); L.set([c.r, c.g, c.b, k ? 1 : PATTERN[q.jersey.pattern] ?? 0], (i * WIDE + k) * 4); })); this.looks = data(L, WIDE, looks.length); this.turn2 = PM ? data(T2, pb * 3, TURN) : null;
    const u = { uTurn: { value: this.turn }, uLooks: { value: this.looks } }, vpars = MOVE(bones, parts.hubs.map((h) => `${h[1].toFixed(4)}, ${h[2].toFixed(4)}`)), hooks = { uniforms: u, vpars, vnormal: 'vec3 hcP = position; mount(hcP, objectNormal);', vertex: 'transformed = hcP;', pars: LOOK }; this.mats = [];
    // the rider's own material: his cloth, his lacquer, his kit; own: a set of hidden parts of its own (null: the model's)
    const wear = (src, hide = null, own = null) => { const a = new THREE.MeshPhysicalMaterial({ map: src.map, normalMap: src.normalMap, roughness: src.roughness, metalness: 0, clearcoat: src.clearcoat, clearcoatRoughness: src.clearcoatRoughness }), was = src.onBeforeCompile; a.defines = { ...a.defines, ...(src.defines?.BF_MASK != null ? { BF_MASK: '' } : {}) }; const key = src.customProgramCacheKey.bind(src), KU = src.userData.kitU;
      a.onBeforeCompile = (sh, q) => { was.call(src, sh, q); sh.uniforms.uKSall = KU.uKS; if (hide) sh.uniforms.uHide = { value: hide }; if (!sh.fragmentShader.includes(KIT)) throw new Error('the rider’s kit has changed: peloton.js KIT'); sh.fragmentShader = sh.fragmentShader.replace(KIT, `uniform vec4 uKSall; uniform vec3 uJP, uJQ; uniform vec4 uSv, uLg, uSo, uGl;\n${OWN}`); }; a.customProgramCacheKey = () => `peloton:${key()}`; this.mats.push(a); return indoor(a, { key: 'peloton', ...hooks, ...(own ? { uniforms: { ...u, uTurn: { value: own } } } : {}) }); };
    const vars = mesh.children.filter((q) => q.isSkinnedMesh && q.name !== 'rider-look'), body = wear(mesh.material), far = wear(mesh.material, new THREE.Vector4(0, 0, 0, 0)), bikeM = vars.map((v) => wear(v.material));
    const full = mesh.geometry, low = light?.mesh.geometry || full, BIKE = ['Frame', 'fittings', 'cockpit', 'tape', 'wheelR', 'wallR', 'wheelF', 'wallF', 'crank'];
    this.sets = {}; const set = (name, geo, index, mat) => { const g = new THREE.InstancedBufferGeometry(); for (const k of ['position', 'normal', 'uv', 'skinIndex', 'skinWeight', 'aShade', 'aPart', 'aCloth', 'aKind']) if (geo.attributes[k]) g.setAttribute(k, geo.attributes[k]); g.setIndex(index); const A = [0, 1].map(() => { const t = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4); t.setUsage(THREE.DynamicDrawUsage); return t; }); g.setAttribute('aAt', A[0]); g.setAttribute('aRide', A[1]); g.instanceCount = 0;
      const q = new THREE.Mesh(g, mat); q.name = 'velodrome-peloton'; q.frustumCulled = false; q.matrixAutoUpdate = false; q.visible = false; group.add(q); this.sets[name] = { q, g, A, n: 0 }; };
    set('body', full, full.index, body); set('mid', low, low.index, body); set('far', low, low.index, far); set('farBike', low, pick(low.index.array, light ? parts.light : parts.full, BIKE), far); set('crank', full, pick(full.index.array, parts.full, ['crank', 'fittings']), body); vars.forEach((v, i) => set(`bike${i}`, v.geometry, v.geometry.index, bikeM[i])); this.nBike = vars.length; if (PM) { set('person', PM.geometry, PM.geometry.index, wear(PM.material, null, this.turn2)); const low2 = PL || PM; set('personLow', low2.geometry, low2.geometry.index, wear(low2.material, null, this.turn2)); }
    // the chain on the bike, the long helmet on the head (rider-track.js)
    const P = [], N = [], K = [], B = [], I = []; mesh.traverse((q) => { if (q.name !== 'rider-track kit') return; const g = q.geometry, o0 = P.length / 3, b = S.bones.indexOf(q.parent), inv = new THREE.Matrix4().copy(S.boneInverses[b]).invert(), v = new THREE.Vector3(), n = g.attributes.position.count, helm = g.attributes.aStripe; for (let i = 0; i < n; i++) { v.fromBufferAttribute(g.attributes.position, i).applyMatrix4(inv); P.push(v.x, v.y, v.z); N.push(g.attributes.normal.getX(i), g.attributes.normal.getY(i), g.attributes.normal.getZ(i)); K.push(helm ? helm.getX(i) : 2); B.push(b); } for (const i of g.index.array) I.push(o0 + i); });
    const kg = new THREE.BufferGeometry(), W = new Float32Array(B.length * 4), X = new Float32Array(B.length * 4); B.forEach((b, i) => { X[i * 4] = b; W[i * 4] = 1; }); kg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); kg.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); kg.setAttribute('aKind', new THREE.Float32BufferAttribute(K, 1)); kg.setAttribute('skinIndex', new THREE.BufferAttribute(X, 4)); kg.setAttribute('skinWeight', new THREE.BufferAttribute(W, 4));
    const km = new THREE.MeshPhysicalMaterial({ roughness: .3, clearcoat: 1, clearcoatRoughness: .08, side: THREE.DoubleSide }); this.mats.push(km); indoor(km, { key: 'peloton-kit', ...hooks, vpars: `${vpars}\nattribute float aKind; varying float vKind;`, vertex: 'transformed = hcP; vKind = aKind;', pars: `${LOOK}\nvarying float vKind;`, twoSided: true, surface: 'if (vKind > 1.5) { alb = vec3(.27, .28, .31); rough = .32; metal = .8; } else { float w = fwidth(vKind) + 1e-3; alb = mix(bfLook(5).rgb, bfLook(0).rgb, smoothstep(.5 - w, .5 + w, vKind)); rough = .28; }' });
    set('helmet', kg, I.slice(I.length - kitTail(mesh)), km); set('chain', kg, I.slice(0, I.length - kitTail(mesh)), km);
    this.eye = new THREE.Vector3(); this.way = new THREE.Vector3();
  }
  begin(camera) { this.eye.copy(camera.position); camera.getWorldDirection(this.way); for (const s of Object.values(this.sets)) s.n = 0; }
  _put(name, p) { const s = this.sets[name]; if (!s || s.n >= MAX) return; const i = s.n++; s.A[0].setXYZW(i, p.x, p.y, p.z, p.yaw); s.A[1].setXYZW(i, p.crank || 0, p.spin || 0, p.lean || 0, p.look || 0); }
  add(p) {
    const x = p.x - this.eye.x, z = p.z - this.eye.z, d = Math.hypot(x, z), [a, b, end] = this.from; const rider = p.rider !== false; if (d > (rider ? end : end * .5) || (d > 7 && x * this.way.x + z * this.way.z < d * .42 - 3)) return;   // (out of view, or a bare bike too far off to tell)
    if (d < b) { this._put(rider ? (d < a ? 'body' : 'mid') : 'crank', p); for (let i = 0; i < this.nBike; i++) this._put(`bike${i}`, p); this._put('chain', p); } else this._put(rider ? 'far' : 'farBike', p); if (rider) { this._put('helmet', p); this._put(d < a ? 'person' : 'personLow', p); }
  }
  end() { for (const s of Object.values(this.sets)) { s.g.instanceCount = s.n; s.q.visible = s.n > 0; if (s.n) for (const t of s.A) { t.clearUpdateRanges(); t.addUpdateRange(0, s.n * 4); t.needsUpdate = true; } } }
  dispose() { for (const s of Object.values(this.sets)) { s.q.removeFromParent(); for (const k of Object.keys(s.g.attributes)) if (k !== 'aAt' && k !== 'aRide') s.g.deleteAttribute(k); s.g.setIndex(null); s.g.dispose(); } for (const m of this.mats) m.dispose(); this.turn.dispose(); this.turn2?.dispose(); this.looks.dispose(); this.model.dispose(); this.light?.dispose(); }
}
/** How many corners of the last piece of the track kit (the helmet). */
const kitTail = (mesh) => { let n = 0; mesh.traverse((q) => { if (q.name === 'rider-track kit' && q.geometry.attributes.aStripe) n = q.geometry.index.count; }); return n; };
