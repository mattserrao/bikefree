// The engine's race day: barriers with the app's boards, start and sprint gantries, the last-kilometre arch, tents, feather
// banners, flags and road paint, and the spectators: smooth stylised people, built here, posed and animated by the graphics
// card. They turn to follow you and cheer harder as you come by.
import * as THREE from '../../vendor/three.js';
import { lit, G } from './lit.js';
import { splitInstances, nearOnly } from './split.js';
import { Crowd, CLIP, randomLook, clipRate } from '../world/toolbox/life/figures/people.js';
import { PERSON_GLSL, PERSON_UNIFORMS } from '../world/toolbox/life/figures/person-light.js';

const rng = (s) => () => { s |= 0; s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const V = (x, y, z) => new THREE.Vector3(x, y, z), FONT = '-apple-system, "Segoe UI", Inter, Roboto, system-ui, sans-serif';
/**
 * The course and the race it holds (set by makeRace): place(s, d) → { x, z, y, a (heading), grade } d metres right of the middle.
 * R: { zones: [[from, to, side (+1 right), barriers, people a metre, rows, lateral?]], gantries: [{ s, l, m, r, col, pillar }], km: { s, text },
 *      boards: [{ col, ink, free, text?, flag? }], flag(x, X, Y, W, H), words: [road words], paint: [[s, d, word]], tents: [[s, d, col]], poles: [[s, d, h]], feathers: [[from, to, side, lateral]] }
 */
let place = null, R = null;
const texture = (c, o = {}) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; Object.assign(t, o); return t; };
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const wordmark = (x, cx, y, size, ink, free) => { x.font = `700 ${size}px ${FONT}`; x.textAlign = 'left'; x.textBaseline = 'middle'; const a = x.measureText('bike').width, b = x.measureText('free').width; x.fillStyle = ink; x.fillText('bike', cx - (a + b) / 2, y); x.fillStyle = free; x.fillText('free', cx - (a + b) / 2 + a, y); };
const words = (x, s, cx, y, w, size, ink, weight = 800) => { x.textAlign = 'center'; x.textBaseline = 'middle'; do { x.font = `${weight} ${size}px ${FONT}`; size -= 4; } while (x.measureText(s).width > w); x.fillStyle = ink; x.fillText(s, cx, y); };
// one picture for all the printed cloth and boards; each part names its own patch of it
const SHEET = {}; let nBoards = 10;
function sheet() {
  const [c, x] = canvas(2048, 2048), put = (k, X, Y, W, H, f) => { SHEET[k] = [X / 2048, 1 - (Y + H) / 2048, W / 2048, H / 2048]; x.save(); f(X, Y, W, H); x.restore(); };
  const flag = R.flag, board = (b) => (X, Y, W, H) => { x.fillStyle = b.col; x.fillRect(X, Y, W, H); x.fillStyle = 'rgba(0,0,0,.16)'; x.fillRect(X, Y + H * .9, W, H * .1);
    if (b.flag) { flag(x, X + H * .16, Y + H * .16, H * .93, H * .62); words(x, b.text, X + W * .76, Y + H * .47, W * .38, H * .4, b.ink); } else if (b.text) words(x, b.text, X + W / 2, Y + H * .47, W * .86, H * .44, b.ink); else wordmark(x, X + W / 2, Y + H * .47, H * .44, b.ink, b.free); };
  const B = R.boards.slice(0, 12); nBoards = B.length; B.forEach((b, i) => put(`b${i}`, (i % 4) * 512, Math.floor(i / 4) * 230, 512, 230, board(b)));
  const beam = (l, m, r, col) => (X, Y, W, H) => { x.fillStyle = col; x.fillRect(X, Y, W, H); x.fillStyle = '#ffffff'; x.fillRect(X + W * .29, Y, W * .42, H); words(x, m, X + W / 2, Y + H * .52, W * .38, H * .66, col, 900); if (l) wordmark(x, X + W * .185, Y + H * .52, H * .36, '#ffffff', '#dfe9ff'); words(x, r, X + W * .815, Y + H * .52, W * .17, H * .36, '#ffffff'); };
  R.gantries.slice(0, 2).forEach((g, i) => put(`g${i}`, 0, 700 + i * 270, 2048, 260, beam(1, g.m, g.r, g.col))); (R.kom || []).slice(0, 3).forEach((g, i) => put(`k${i}`, 1010, 1590 + i * 140, 1024, 130, beam(0, g.m, g.r, g.col))); put('km', 0, 1240, 2048, 260, (X, Y, W, H) => { x.fillStyle = '#d21f2b'; x.fillRect(X, Y, W, H); words(x, R.km?.text || '1 KM', X + W / 2, Y + H * .52, W * .6, H * .72, '#ffffff', 900); });
  put('flag', 0, 1510, 384, 256, (X, Y, W, H) => flag(x, X, Y, W, H));
  ['#2563eb', '#12806f', '#f08a1c'].forEach((col, i) => put(`f${i}`, 400 + i * 150, 1510, 140, 530, (X, Y, W, H) => { x.fillStyle = col; x.fillRect(X, Y, W, H); x.fillStyle = 'rgba(255,255,255,.18)'; x.beginPath(); x.moveTo(X, Y + H); x.lineTo(X + W, Y + H * .62); x.lineTo(X + W, Y + H); x.fill(); x.translate(X + W / 2, Y + H * .47); x.rotate(-Math.PI / 2); wordmark(x, 0, 0, 88, '#ffffff', '#dfe9ff'); }));
  put('white', 860, 1510, 60, 60, (X, Y, W, H) => { x.fillStyle = '#eceae3'; x.fillRect(X, Y, W, H); }); put('blue', 930, 1510, 60, 60, (X, Y, W, H) => { x.fillStyle = '#2563eb'; x.fillRect(X, Y, W, H); }); put('red', 1000, 1510, 60, 60, (X, Y, W, H) => { x.fillStyle = '#d21f2b'; x.fillRect(X, Y, W, H); }); put('teal', 1070, 1510, 60, 60, (X, Y, W, H) => { x.fillStyle = '#12806f'; x.fillRect(X, Y, W, H); });
  return texture(c);
}

/** Merged printed geometry: boxes and sheets, each wearing a patch of the sheet. */
class Kit { constructor() { this.p = []; this.n = []; this.u = []; this.f = []; this.i = []; }
  add(geo, m, patch, flap = null, own = false) { const g = geo.index ? geo : geo, P = g.attributes.position, N = g.attributes.normal, U = g.attributes.uv, o = this.p.length / 3, nm = new THREE.Matrix3().getNormalMatrix(m), v = V(), [a, b, w, h] = SHEET[patch], e = .5 / 2048; for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(m); this.p.push(v.x, v.y, v.z); v.fromBufferAttribute(N, i).applyMatrix3(nm).normalize(); this.n.push(v.x, v.y, v.z); this.u.push(a + e + U.getX(i) * (w - 2 * e), b + e + U.getY(i) * (h - 2 * e)); this.f.push(flap ? flap(i, P, U) : 0); } for (let i = 0; i < g.index.count; i++) this.i.push(o + g.index.getX(i)); if (!own) g.dispose(); }
  mesh(mat, name) { const g = new THREE.BufferGeometry(); for (const [k, a, w] of [['position', this.p, 3], ['normal', this.n, 3], ['uv', this.u, 2], ['aF', this.f, 1]]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, w)); g.setIndex(this.i); g.computeBoundingSphere(); g.boundingSphere.radius += 1; const m = new THREE.Mesh(g, mat); m.name = name; m.castShadow = m.receiveShadow = true; m.matrixAutoUpdate = false; return m; } }
const at = (p, y, a = p.a, dx = 0, dz = 0) => new THREE.Matrix4().makeRotationY(a).setPosition(p.x + Math.cos(a) * dx + Math.sin(a) * dz, y, p.z - Math.sin(a) * dx + Math.cos(a) * dz);
const LAT = 4.02;

export function makeRace(land, course, race) {
  place = course.place; R = { gantries: [], zones: [], tents: [], poles: [], feathers: [], paint: [], words: [], ...race };
  const out = new THREE.Group(), map = sheet(), r = rng(5), uMap = { value: map }; out.name = 'Race day';
  const cloth = lit(new THREE.MeshStandardMaterial({ side: THREE.DoubleSide }), { key: 'race-cloth', vcommon: true, uniforms: { uSheet: uMap }, twoSided: true, vpars: 'attribute float aF; varying vec2 vU; varying float vF;', pars: 'uniform sampler2D uSheet; varying vec2 vU; varying float vF;',
    vertex: '{ vU = uv; vF = aF; if (aF > 0.) { float w = position.x * .9 + position.z * .7; transformed += (normal * (sin(uTime * 6.5 + w * 4. - aF * 5.) * .20 + sin(uTime * 3.7 + w) * .10) + vec3(-.25, -.10 * aF, -.2) * sin(uTime * 1.3 + w * .3) * .3) * aF; } }',
    surface: 'alb = texture2D(uSheet, vU).rgb; rough = .52; thru = alb * .5 * step(.0001, vF);' });
  const steel = lit(new THREE.MeshStandardMaterial({ color: '#9aa1a8', roughness: .35, metalness: .8 }), { key: 'plain' }), white = lit(new THREE.MeshStandardMaterial({ color: '#e9e8e2', roughness: .6 }), { key: 'plain' });
  // barriers: a board on a tube frame with flat feet
  const chunks = new Map(), kit = (s) => { const k = Math.floor((s + 400) / 120); if (!chunks.has(k)) chunks.set(k, new Kit()); return chunks.get(k); }, feet = [];
  for (const z of R.zones) if (z[3] && !z.people) { const [a, b, side] = z; let n = 0; for (let s = a, st = 2.42; s < b - 1; s += st, n++) { { const u = place(s, side * LAT), v = place(s + 2.42, side * LAT); st = Math.max(1.2, Math.min(3.6, 2.42 * 2.42 / Math.max(.8, Math.hypot(v.x - u.x, v.z - u.z)))); } const p = place(s + st / 2, side * LAT); { const u = place(s, side * LAT), v = place(s + st, side * LAT); p.x = (u.x + v.x) / 2; p.z = (u.z + v.z) / 2; p.a = Math.atan2(v.x - u.x, v.z - u.z); } if (course.free?.(p.x, p.z) === false) continue; const k = Math.floor(n / 2) + (side > 0 ? 3 : 0), y = p.y; if (n % 9 === 8 && side < 0 && s > 160) continue;
    const g = new THREE.BoxGeometry(2.40, .98, .035, 1, 1, 1), m = at(p, y + .60, p.a + (side > 0 ? -Math.PI / 2 : Math.PI / 2)); m.multiply(new THREE.Matrix4().makeRotationX(-Math.asin(p.grade) * 0 - .06)); kit(s).add(g, m, `b${(k * 7 + (r() < .12 ? 1 : 0)) % nBoards}`); feet.push([p, y, side]); } }
  const M = new THREE.Matrix4(), post = new THREE.InstancedMesh(new THREE.CylinderGeometry(.022, .022, 1.12, 7), steel, feet.length * 2), foot = new THREE.InstancedMesh(new THREE.BoxGeometry(.62, .025, .07), steel, feet.length * 2), rail = new THREE.InstancedMesh(new THREE.CylinderGeometry(.024, .024, 2.42, 7).rotateX(Math.PI / 2), steel, feet.length);
  feet.forEach(([p, y], i) => { for (const e of [-1, 1]) { post.setMatrixAt(i * 2 + (e > 0 ? 1 : 0), at(p, y + .56, p.a, 0, e * 1.17)); foot.setMatrixAt(i * 2 + (e > 0 ? 1 : 0), at(p, y + .02, p.a, 0, e * 1.0)); } rail.setMatrixAt(i, at(p, y + 1.115)); });
  const far = [], kits = [];
  for (const m of [post, foot, rail]) { m.castShadow = m.receiveShadow = true; m.name = 'Barrier frames'; if (!m.count) continue; const parts = splitInstances(m, 240); m.dispose(); for (const q of parts) { q.castShadow = m === post; out.add(q); far.push(q); } }
  // gantries
  const gantry = (s, beam, col) => { const p = place(s, 0), K = kit(s), y = p.y; for (const e of [-1, 1]) { const q = place(s, e * 5.05), g0 = Math.min(land.heightAt(q.x, q.z), y) - .3; K.add(new THREE.CapsuleGeometry(.36, 5.9 + y - g0, 6, 18), at(q, (y + 5.9 + g0) / 2 + .1, p.a), col); K.add(new THREE.CylinderGeometry(.62, .66, .5, 20), at(q, g0 + .45, p.a), 'white'); } K.add(new THREE.BoxGeometry(11.1, 1.42, .55), at(p, y + 6.05, p.a + Math.PI), beam); K.add(new THREE.CapsuleGeometry(.17, 11.0, 4, 12).rotateZ(Math.PI / 2), at(p, y + 6.82, p.a), 'white'); K.add(new THREE.CapsuleGeometry(.12, 11.0, 4, 12).rotateZ(Math.PI / 2), at(p, y + 5.30, p.a), col); };
  R.gantries.forEach((g, i) => gantry(g.s, `g${Math.min(i, 1)}`, g.pillar || 'blue'));
  (R.kom || []).forEach((g, i) => gantry(g.s, `k${i % 3}`, g.pillar || 'teal'));
  if (R.km) { const s = R.km.s, p = place(s, 0), K = kit(s), g = new THREE.TorusGeometry(5.3, .62, 14, 40, Math.PI); K.add(g, at(p, p.y - .1, p.a), 'red'); K.add(new THREE.BoxGeometry(7.0, .95, .5), at(p, p.y + 5.2, p.a + Math.PI), 'km'); }
  // feather banners, flags on poles, tents
  const poles = []; const feather = (s, d, i) => { const p = place(s, d), y = land.heightAt(p.x, p.z), g = new THREE.PlaneGeometry(.78, 3.3, 5, 12), P = g.attributes.position; for (let k = 0; k < P.count; k++) { const u = P.getX(k) / .78 + .5, v = P.getY(k) / 3.3 + .5; P.setXYZ(k, u * .78 * Math.sqrt(Math.max(.05, 1 - Math.max(0, v - .8) * 4.2)), P.getY(k), 0); } g.computeVertexNormals(); kit(s).add(g, at(p, y + 2.55, p.a + Math.PI / 2 * 0 + (r() - .5) * .5), `f${i % 3}`, (k, _, U) => U.getX(k) * .55); poles.push([p, y, 4.1, .02, .035]); };
  let n = 0; for (const [a, b, side, lat = 7.7] of R.feathers) for (let s = a; s < b; s += 26, n++) { const q = place(s, side * 7.6); if (Math.abs(q.y - land.heightAt(q.x, q.z)) < 2.4) feather(s, side * lat, n); }
  const banner = (s, d, h) => { const p = place(s, d), y = land.heightAt(p.x, p.z), g = new THREE.PlaneGeometry(1.8, 1.2, 14, 6).translate(.9, 0, 0); kit(s).add(g, at(p, y + h - .65, p.a + 2.4), 'flag', (_, __, U) => U.getX(_)); poles.push([p, y, h, .025, .025]); };
  for (const [s, d, h] of R.poles) banner(s, d, h);
  const pole = new THREE.InstancedMesh(new THREE.CylinderGeometry(.8, 1, 1, 8).translate(0, .5, 0), white, poles.length); poles.forEach(([p, y, h, , b], i) => pole.setMatrixAt(i, M.makeScale(b, h, b).setPosition(p.x, y - .1, p.z))); pole.castShadow = true; pole.name = 'Poles'; pole.computeBoundingSphere(); out.add(pole);
  for (const [s, d, c] of R.tents) { const p = place(s, d), y = land.heightAt(p.x, p.z), w = 2.3, H = 2.5, K = kit(s), P = [], I = [], U = []; const ring = [[w, H], [w * .62, H + .55], [w * .25, H + 1.35], [.04, H + 2.2]]; ring.forEach(([q, h]) => { for (let k = 0; k <= 32; k++) { const a = (k / 32) * 6.28318 + Math.PI / 4, m = Math.max(Math.abs(Math.cos(a)), Math.abs(Math.sin(a))), e = q > 1 ? 1 / m : 1 + (1 / m - 1) * q / w; P.push(Math.cos(a) * q * e, h, Math.sin(a) * q * e); U.push(.5, .5); } }); for (let j = 0; j < 3; j++) for (let k = 0; k < 32; k++) { const q = j * 33 + k; I.push(q, q + 33, q + 1, q + 1, q + 33, q + 34); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); K.add(g, at(p, y), c); K.add(new THREE.BoxGeometry(w * 2.02, .28, w * 2.02), at(p, y + H - .1), c); for (const a of [-1, 1]) for (const b of [-1, 1]) K.add(new THREE.CylinderGeometry(.05, .05, H + .4, 8), at(p, y + H / 2 - .2, p.a, a * w * .97, b * w * .97), 'white'); K.add(new THREE.BoxGeometry(3.2, .9, .7), at(p, y + .45, p.a, 1.2, 0), 'b0'); }
  for (const [k, K] of chunks) if (K.p.length) { const q = K.mesh(cloth, `Race kit ${k}`); out.add(q); kits.push(q); }
  if (R.paint.length) out.add(roadPaint()); const crowd = makeCrowd(land, course); out.add(crowd.group);
  return { group: out, update(cam, fwd, tan) { nearOnly(far, cam, 170); nearOnly(kits, cam, 900); crowd.update(cam, fwd, tan); }, share: crowd.share, close: crowd.close, dispose() { map.dispose(); crowd.close?.crowd.dispose(); } };
}
function roadPaint() {
  const many = R.words.length > 4 ? 2 : 1, [c, x] = canvas(1024 * many, 1024), g = new THREE.BufferGeometry(), P = [], N = [], U = [], I = []; x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle';
  R.words.slice(0, 4 * many).forEach((s, i) => { let q = 210; do { x.font = `900 ${q}px ${FONT}`; q -= 6; } while (x.measureText(s).width > 960); x.fillText(s, 512 + (i >> 2) * 1024, 128 + (i % 4) * 256); });
  const lay = (s, d, w, L, v0, v1, u0 = 0) => { const o = P.length / 3; for (let i = 0; i <= 8; i++) for (let j = 0; j <= 4; j++) { const e = d + (j / 4 - .5) * w, p = place(s + (i / 8) * L, e), bank = Math.max(-.045, Math.min(.045, (p.curve || 0) * 5)); P.push(p.x, p.y + .012 - e * bank, p.z); N.push(0, 1, 0); U.push((u0 + j / 4) / many, v0 + (v1 - v0) * (i / 8)); } for (let i = 0; i < 8; i++) for (let j = 0; j < 4; j++) { const q = o + i * 5 + j; I.push(q, q + 1, q + 5, q + 1, q + 6, q + 5); } };
  R.paint.forEach(([s, d, i]) => lay(s, d, 3.0, 3.6, 1 - (i % 4 + 1) / 4, 1 - (i % 4) / 4, i >> 2));
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
  const m = new THREE.Mesh(g, lit(new THREE.MeshStandardMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }), { key: 'road-words', uniforms: { uWords: { value: texture(c) } }, vpars: 'varying vec2 vU;', vertex: 'vU = uv;', pars: 'uniform sampler2D uWords; varying vec2 vU;', surface: 'vec4 q = texture2D(uNoise, vW.xz / 2.3); diffuseColor.a = texture2D(uWords, vU).a * smoothstep(.22, .46, q.a) * .86; alb = vec3(.70, .69, .65); rough = .6;' })); m.receiveShadow = true; m.name = 'Road words'; m.renderOrder = 2; return m;
}

// ---------- the people ----------
// 1.75 m, a little big in the head and hands, one smooth skin per part. aB: what it wears (0 skin, 1 top, 2 legs, 3 hair, 4 shoes,
// 5 dark, 6 white, 7 hat, 8 prop), its joint (0 body, ±1 upper arm, ±2 forearm, 3 head), its height along the part
class Figure { constructor(q, far = false) { this.q = q; this.far = far; this.p = []; this.n = []; this.b = []; this.i = []; }
  loft(rings, wear, joint, cap = true) { if (this.far && rings.length > 3) { const n = rings.length, keep = n > 7 ? [0, 2, 5, 6, n - 1] : [0, n >> 1, n - 1], w0 = wear; rings = keep.map((k) => rings[k]); if (typeof w0 === 'function') wear = (k, y) => w0(keep[k], y); } const S = this.far ? 5 : this.q ? 10 : 6, o = this.p.length / 3, R = rings.length, w = typeof wear === 'function' ? wear : () => wear, v = V(); rings.forEach(([x, y, z, a, b], k) => { const A = rings[Math.max(0, k - 1)], B = rings[Math.min(R - 1, k + 1)], L = Math.hypot(B[0] - A[0], B[1] - A[1], B[2] - A[2]) || 1, slope = ((A[3] + A[4]) - (B[3] + B[4])) / 2 / L, up = Math.sign(B[1] - A[1]) || 1; for (let s = 0; s <= S; s++) { const t = (s / S) * 6.28318, c = Math.cos(t), d = Math.sin(t); this.p.push(x + c * a, y, z + d * b); v.set(c * b, slope * up * (a + b) / 2, d * a).normalize(); this.n.push(v.x, v.y, v.z); this.b.push(w(k, y), joint, k / (R - 1)); } });
    for (let k = 0; k < R - 1; k++) for (let s = 0; s < S; s++) { const q = o + k * (S + 1) + s, up = rings[k + 1][1] >= rings[k][1]; if (up) this.i.push(q, q + S + 1, q + 1, q + 1, q + S + 1, q + S + 2); else this.i.push(q, q + 1, q + S + 1, q + 1, q + S + 2, q + S + 1); } void cap; }
  ball(x, y, z, a, b, c, wear, joint, keep = null, seg = null) { if (this.far && (Math.max(a, b, c) < .07 || (joint === 3 && wear === 0 && c < .1))) return; const g = new THREE.SphereGeometry(1, ...(this.far ? (keep ? [7, 5] : [6, 4]) : seg || (this.q ? [12, 8] : [7, 5]))), P = g.attributes.position, o = this.p.length / 3, v = V(); for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i); this.p.push(x + v.x * a, y + v.y * b, z + v.z * c); v.set(v.x / a, v.y / b, v.z / c).normalize(); this.n.push(v.x, v.y, v.z); this.b.push(wear, joint, .5); } const I = g.index; for (let i = 0; i < I.count; i += 3) { const t = [I.getX(i), I.getX(i + 1), I.getX(i + 2)]; if (keep && !t.every((k) => keep(P.getX(k), P.getY(k), P.getZ(k)))) continue; this.i.push(...t.map((k) => o + k)); } g.dispose(); }
  geo() { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('aB', new THREE.Float32BufferAttribute(this.b, 3)); g.setIndex(this.i); return g; } }
/** cold: dressed for snow (race day's "winter"): long sleeves and trousers, gloves, a scarf, a woollen hat with a bobble. */
/** ([tokyo treatment] cold 'mild': a cool evening: long sleeves and trousers, no scarf, gloves or woollen hat) */
function person(kind, q, wear = false, far = false) {
  const mild = wear === 'mild', cold = !!wear;
  const F = new Figure(q, far), skirt = kind === 1;
  for (const s of [-1, 1]) {
    F.loft([[.105 * s, .05, 0, .040, .046], [.105 * s, .12, -.004, .040, .046], [.105 * s, .30, -.016, .056, .062], [.102 * s, .46, 0, .054, .058], [.100 * s, .56, .004, .072, .078], [.096 * s, .74, 0, .086, .094], ...(skirt ? [] : [[.084 * s, .92, 0, .084, .100]])], cold ? 2 : skirt ? 0 : kind === 2 ? 2 : (k) => (k > 3 ? 2 : 0), 0);
    F.ball(.108 * s, .045, .045, .050, .048, .125, 4, 0); if (q) F.ball(.108 * s, .016, .045, .053, .018, .130, 6, 0);
    // arms hang straight; the card bends them
    F.loft([[.205 * s, 1.415, 0, .058, .060], [.225 * s, 1.36, 0, .057, .058], [.236 * s, 1.26, 0, .052, .053], [.240 * s, 1.17, 0, .045, .047], [.242 * s, 1.10, 0, .040, .042]], (k) => (cold || k < 3 ? 1 : 0), s); F.ball(.200 * s, 1.418, 0, .062, .060, .062, 1, s); F.ball(.242 * s, 1.108, 0, cold ? .046 : .042, cold ? .047 : .043, cold ? .048 : .044, cold ? 1 : 0, s, null, q ? [10, 8] : null);
    F.loft([[.242 * s, 1.115, 0, .041, .043], [.244 * s, 1.02, 0, .040, .042], [.246 * s, .90, 0, .029, .032]], cold ? 1 : 0, 2 * s); F.ball(.246 * s, .845, .008, .033, .062, .046, cold && !mild ? 5 : 0, 2 * s); if (q) F.ball(.226 * s, .865, .042, .014, .034, .018, cold && !mild ? 5 : 0, 2 * s, null, [8, 6]);
  }
  if (skirt) F.loft([[0, .56, 0, .235, .205], [0, .70, 0, .205, .175], [0, .88, 0, .168, .135], [0, 1.02, 0, .138, .105]], 2, 0);
  F.loft([[0, .84, 0, .150, .115], [0, .93, 0, .168, .125], [0, 1.03, .003, .154, .115], [0, 1.14, .006, .152, .110], [0, 1.26, .008, .172, .120], [0, 1.36, .002, .186, .118], [0, 1.43, -.005, .170, .100], [0, 1.475, -.010, .110, .078], [0, 1.50, -.010, .070, .064]], (k) => (k < 1 ? 2 : 1), 0);
  F.loft([[0, 1.46, -.010, .060, .060], [0, 1.53, -.004, .052, .054], [0, 1.60, .004, .054, .058]], 0, 0);
  if (cold && !mild) F.ball(0, 1.525, .004, .094, .048, .092, 7, 0);
  const hy = 1.695; F.ball(0, hy, .008, .104, .128, .116, 0, 3, null, q ? [18, 13] : null); F.ball(0, hy - .055, .030, .078, .070, .086, 0, 3);
  if (q) { for (const s of [-1, 1]) { F.ball(.105 * s, hy - .005, -.004, .016, .030, .020, 0, 3, null, [8, 6]); if (kind !== 0) { F.ball(.041 * s, hy + .006, .112, .0145, .019, .010, 5, 3, null, [10, 8]); F.ball(.045 * s, hy + .011, .1205, .0045, .005, .003, 6, 3, null, [6, 5]); } F.ball(.043 * s, hy + .052, .105, .024, .0055, .010, 3, 3, null, [8, 5]); } F.ball(0, hy - .024, .124, .015, .017, .017, 0, 3, null, [10, 8]); }
  if (kind === 0 && !cold) { F.ball(0, hy + .008, .012, .111, .030, .112, 5, 3, (x, y, z) => z > .12); }                                                 // sunglasses
  const hat = cold && !mild || kind === 0 || kind === 2;
  if (hat) { F.ball(0, hy + .030, -.002, .116, .122, .126, 7, 3, (x, y) => y > -.02, q ? [20, 12] : null); if (cold && !mild) F.ball(0, hy + .160, -.004, .036, .034, .036, 6, 3); else if (kind === 0) F.ball(0, hy + .038, .150, .088, .012, .085, 7, 3); else F.ball(0, hy + .036, 0, .215, .012, .225, 7, 3, null, q ? [28, 6] : [10, 4]); F.ball(0, hy - .015, -.030, .110, .100, .098, 3, 3, (x, y, z) => z < .1 && y < .5); }
  else { F.ball(0, hy + .026, -.010, .117, .122, .126, 3, 3, (x, y, z) => y > .42 - Math.max(0, -z) * 1.5 || z < -.1, q ? [18, 13] : null); F.ball(.02, hy + .085, .052, .088, .056, .066, 3, 3); if (kind === 1) { F.loft([[0, hy + .02, -.075, .090, .060], [0, hy - .09, -.095, .100, .052], [0, hy - .20, -.105, .088, .044], [0, hy - .28, -.100, .050, .028]], 3, 3); } }
  return F.geo();
}
const POSE = /* glsl */`
attribute vec3 aB; attribute vec4 aP, aQ; attribute vec3 aC, aD; varying vec3 vB, vC1, vC2; varying vec4 vQ; varying vec3 vO, vR;
vec3 rx(vec3 p, float a){ float c = cos(a), s = sin(a); return vec3(p.x, c * p.y - s * p.z, s * p.y + c * p.z); }
vec3 rz(vec3 p, float a){ float c = cos(a), s = sin(a); return vec3(c * p.x - s * p.y, s * p.x + c * p.y, p.z); }
vec3 ry(vec3 p, float a){ float c = cos(a), s = sin(a); return vec3(c * p.x + s * p.z, p.y, -s * p.x + c * p.z); }
// mood: 0 clap, 1 both arms up, 2 a wave, 3 filming, 4 hands on the board
void pose(inout vec3 p, inout vec3 n){
  float seed = aQ.z, md = aQ.y, t = uTime + seed * 17., J = aB.y, d = distance(aP.xz, uRider.xz), hot = smoothstep(48., 9., d), s = J > 0. && J < 2.5 ? 1. : -1., arm = step(.5, abs(J)) * step(abs(J), 2.5);
  float want = atan(uRider.x - aP.x, uRider.z - aP.z) - aQ.x; want = atan(sin(want), cos(want)); want = clamp(want, -1.15, 1.15) * smoothstep(80., 35., d);
  float beat = sin(t * (6.5 + 2. * seed)), up = md == 1. ? .84 + .16 * hot : 0., hop = max(0., beat) * .16 * hot * (md == 1. ? 1. : .35);
  if (arm > .5) {
    float lift = .10, fwd = .15, bend = .25, turn = 0.; bool right = s > 0.;
    if (md == 0.) { fwd = .42; bend = 1.35; lift = .06; turn = .62 + .24 * sin(t * 11.) * (.35 + .65 * hot); }
    else if (md == 1.) { lift = 2.45 * up + .22 * beat; fwd = .10; bend = .35 + .25 * beat * hot; }
    else if (md == 2.) { if (right) { lift = 2.3 + .28 * sin(t * 7.) * (.4 + .6 * hot); bend = .45; } else { fwd = .35; bend = .7; } }
    else if (md == 3.) { fwd = .75; bend = 1.75; lift = .05; turn = .60; }
    else { fwd = .62; bend = .55 + .06 * beat; lift = .12; }
    vec3 E = vec3(.242 * s, 1.108, 0.), Sh = vec3(.200 * s, 1.415, 0.);
    if (abs(J) > 1.5) { p = E + ry(rx(p - E, -bend), -turn * s); n = ry(rx(n, -bend), -turn * s); }
    p = Sh + rz(rx(p - Sh, -fwd), lift * s); n = rz(rx(n, -fwd), lift * s);
  }
  if (J > 2.5) { vec3 H = vec3(0., 1.56, 0.); float nod = .05 * beat * hot; p = H + ry(rx(p - H, nod), want * .45); n = ry(rx(n, nod), want * .45); }
  float sway = .028 * sin(t * 1.3); if (p.y > .9) p.x += sway * (p.y - .9); float lean = md == 4. ? .16 : .03; if (p.y > .9) { p.z += lean * (p.y - .9); }
  p.y += hop; vO = p; p.x *= aQ.w; p.z *= mix(1., aQ.w, .8); float a = aQ.x + want * .5; p = ry(p * aP.w, a) + aP.xyz; n = ry(n, a);
}`;
/** [pittsburgh showcase, second polish] R.real (a scene's streetPeople.smooth: randomLook's options): within REAL_M the spectators are the figures who walk the pavements too, one kind of person near the rider; the two dissolve into each other there. */
const FAR_M = 85;      // (from here on a spectator is a figure of about a quarter of the triangles [paris, 23 Dec 2026])
const REAL_M = 30, CHEER = [CLIP.clap, CLIP.cheer, CLIP.wave, CLIP.photo, CLIP.chat];
/** [new regions, 22 Dec 2026] A country's own skin and hair colours in even shares (route-race.js look), as GLSL. */
const crowdTones = (list, s) => list.map((h, i) => { const c = new THREE.Color(h), v = `vec3(${[c.r, c.g, c.b].map((q) => Math.max(q, .012).toFixed(3)).join(', ')})`; return i < list.length - 1 ? `${s} < ${((i + 1) / list.length).toFixed(3)} ? ${v} : ` : v; }).join('');
function makeCrowd(land, course) {
  const r = rng(44), all = [], pick = (a) => a[Math.floor(r() * a.length)], C = (h) => new THREE.Color(h);
  const tops = R.tops ? R.tops.map(C) : R.winter ? ['#8f1f28', '#1f5a38', '#2c3b60', '#3a3f45', '#d8d4ca', '#c9a24a', '#7a2f36', '#23262c', '#3f5a6b', '#b8482e', '#5a3f6b'].map(C) : ['#2563eb', '#f08a1c', '#f3f1ea', '#12806f', '#d2303a', '#f2c230', '#1f2c46', '#e8748a', '#6cb7d9', '#7a4fa0', '#f3f1ea', '#3f8f4e', '#e2562a', ...(R.shirts || [])].map(C), legs = ['#26324a', '#c9b48e', '#3d5674', '#2a2c30', '#8a8f86', '#e6e1d3', '#5b4636'].map(C);
  for (const Z of R.zones) for (let [a, b, side, fenced, per, rows, lat0] = Z, row = 0; row < rows; row++) for (let s = a + r(); s < b; s += (1 / per) * rows * (.35 + r() * 1.3) * .62) {
    const d = side * ((fenced ? LAT + .50 : lat0 || 4.95) + row * .74 + r() * .22), p = place(s, d), y = land.heightAt(p.x, p.z), kid = r() < .11 && row === 0; if (y < p.y - 1.7 || y > p.y + (course.bankM ?? 1.6) || course.free?.(p.x, p.z) === false || r() < .1) continue;
    const m = r(), mood = row === 0 && fenced && m < .16 ? 4 : m < .44 ? 0 : m < .70 ? 1 : m < .90 ? 2 : 3; all.push({ x: p.x, y: Math.max(y, Math.abs(d) < 4.5 ? p.y : -99) - .01, z: p.z, h: (kid ? .66 : .93 + r() * .14), a: p.a + (side > 0 ? Math.PI / 2 : -Math.PI / 2) + (r() - .5) * .5, mood: kid && mood === 4 ? 1 : mood, seed: r(), w: .90 + r() * r() * .34, s, d, top: pick((Z.own ||= Z.tops?.map(C)) || tops), leg: pick(legs), kind: Math.floor(r() * 4), on: 0 }); if (R.trousers && all.at(-1).kind === 1) all.at(-1).kind = 3;      // ([hunza treatment] raceDay.trousers: nobody in a skirt)
      if (R.hats != null) { const q = all.at(-1); if (q.kind % 2 === 0 && q.seed * 7.31 % 1 > R.hats) q.kind++; }
  }
  let close = null; if (R.real) { const rand = rng(91), near = { value: new THREE.Vector4(0, 0, 0, REAL_M) }, group = new THREE.Group(); group.name = 'Close crowd'; for (const e of all) { e.look = randomLook(rand, { ...R.real, kids: e.h < .8 ? 1 : 0 }); if (e.h < .8) e.look.h = .74; else if (rand() < .07 && e.mood !== 1) { e.child = randomLook(rand, { ...R.real, kids: 1 }); e.child.h = .6; } }
    close = { group, near, crowd: new Crowd(group, { uTime: G.uTime, name: 'Spectators close by', capacity: 170, nearM: 15, nearCapacity: 70, farM: 26, shadows: false, card: { near, ease: { value: new THREE.Vector2(-2, -1) } } }) }; }
  const mat = (cast) => { const o = { vcommon: true, vpars: POSE, vnormal: 'vec3 bfP = position; pose(bfP, objectNormal);', vertex: 'vR = position; transformed = bfP; vB = aB; vC1 = aC; vC2 = aD; vQ = aQ;' };
    if (cast) { const d = new THREE.MeshDepthMaterial(); d.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, G); sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>\n${COMMON_V}\n${POSE}`).replace('#include <begin_vertex>', 'vec3 transformed = position; vec3 bfN = vec3(0., 1., 0.); pose(transformed, bfN);'); }; d.customProgramCacheKey = () => 'sc-crowd-depth'; return d; }
    return lit(new THREE.MeshStandardMaterial({ roughness: .7 }), { key: `${close ? 'crowd-far' : 'crowd'}${R.look ? ` ${R.look.id}` : ''}${R.mild ? ' mild' : ''}`, ...o, ...(close ? { uniforms: PERSON_UNIFORMS, vpars: `${POSE} varying float vReal;`, vertex: `${o.vertex} vReal = distance(aP.xyz, cameraPosition);` } : {}), pars: `varying vec3 vB, vC1, vC2, vO, vR; varying vec4 vQ; ${close ? `varying float vReal; ${PERSON_GLSL}` : ''}`, surface: /* glsl */`${close ? `if (bfDoor(gl_FragCoord.xy) >= bfCardShare(vReal, ${REAL_M.toFixed(1)})) discard;` : ''} { float w = floor(vB.x + .5), s = vQ.z, s2 = fract(s * 13.7), s3 = fract(s * 41.3);
      vec3 skin = ${R.look ? crowdTones(R.look.skin, 's2') : ''}${R.look ? ', hair = ' + crowdTones(R.look.hair, 's3') + '; //' : ''} s2 < .3 ? vec3(.68, .43, .30) : s2 < .55 ? vec3(.52, .30, .19) : s2 < .75 ? vec3(.33, .175, .10) : s2 < .9 ? vec3(.17, .085, .048) : vec3(.74, .50, .37), hair = s3 < .35 ? vec3(.022, .016, .013) : s3 < .6 ? vec3(.07, .035, .018) : s3 < .75 ? vec3(.20, .11, .045) : s3 < .87 ? vec3(.45, .30, .12) : s3 < .94 ? vec3(.26, .075, .025) : vec3(.42, .41, .39);
      vec3 top = vC1; float k = fract(s * 7.7); if (k < ${R.mild ? '.05' : '.22'}) top = mix(top, vec3(.82, .81, .77), step(.5, fract(vO.y * 9.))); else if (k < .36) top = mix(top, vC1 * .35, step(1.24, vO.y)); else if (k < .5) top = mix(top, vec3(.85, .84, .8), step(abs(vO.y - 1.27), .035));
      alb = w == 0. ? skin : w == 1. ? top : w == 2. ? vC2 : w == 3. ? hair : w == 4. ? mix(vec3(.75, .74, .71), vec3(.05), step(.6, s3)) : w == 5. ? vec3(.012) : w == 6. ? vec3(.85) : w == 7. ? mix(mix(vC1, vec3(.80, .74, .60), step(.5, s2)), vec3(.05, .16, .55), step(.86, s3)) : skin;
      rough = w == 0. ? .52 : w == 5. ? .12 : w == 3. ? .45 : .8; if (w == 0. && vB.y > 2.5 && vR.z > .03) { float ch = smoothstep(.034, .0, length(vec2(abs(vR.x) - .060, vR.y - 1.660))); alb = mix(alb, alb * vec3(1.2, .70, .64), ch * .6); float lx = abs(vR.x) / .040, top = 1.632 + .010 * lx * lx, bot = 1.632 - .020 * (1. - lx * lx) * (.35 + .65 * step(.4, s3)) + .010 * lx * lx, aa = fwidth(vR.y) + .0006; float m = step(lx, 1.) * smoothstep(-aa, aa, top - vR.y) * smoothstep(-aa, aa, vR.y - bot + .0025); vec3 lip = mix(vec3(.20, .025, .025), vec3(.86, .85, .82), smoothstep(top - .0085 - aa, top - .0085 + aa, vR.y) * step(lx, .86)); alb = mix(alb, lip, m); }
      ao = mix(.45, 1., smoothstep(0., .9, vO.y)) * (w == 0. && vB.y < .5 && vO.y > 1.4 ? .7 : 1.); float e = 1. - max(dot(nW, normalize(uCam - vW)), 0.); alb *= 1. + .55 * e * e; thru = w == 0. ? vec3(.10, .02, .012) : vec3(0.); }` }); };
  const M = mat(false), D = mat(true), group = new THREE.Group(), pools = [], ghost = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, depthTest: false }); ghost.onBeforeCompile = (sh) => { sh.vertexShader = 'void main(){ gl_Position = vec4(2., 2., 2., 1.); }'; }; group.name = 'Spectators';
  for (const near of [1, 0, 2, 3]) for (let k = 0; k < 4; k++) { const g = person(k, near === 1, R.winter || R.mild && 'mild', near > 1), cap = near === 1 ? 90 : near === 2 ? 160 : 420, A = [['aP', 4], ['aQ', 4], ['aC', 3], ['aD', 3]].map(([n, w]) => { const b = new THREE.InstancedBufferAttribute(new Float32Array(cap * w), w); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, b); return b; }), m = new THREE.Mesh(g, near === 2 ? ghost : M); m.frustumCulled = false; m.receiveShadow = true; m.castShadow = near === 2; m.customDepthMaterial = D; m.name = ['Spectators', 'Spectators near', 'Spectators, their shadows', 'Spectators far'][near]; g.instanceCount = 0; group.add(m); const pool = { g, A, cap, n: 0, cast: near === 2 }; if (pool.cast) { m.onBeforeShadow = () => { g.instanceCount = pool.n; }; m.onAfterShadow = () => { g.instanceCount = 0; }; } pools.push(pool); }
  const state = { group, close, amount: 1, share(k) { state.amount = k; }, update(cam, fwd, tan) {
    const L = Math.hypot(fwd.x, fwd.z) || 1, fx = fwd.x / L, fz = fwd.z / L; for (const p of pools) p.n = 0; if (close) { close.near.value.set(cam.x, cam.y, cam.z, REAL_M); close.crowd.begin(cam); }
    for (const e of all) { const x = e.x - cam.x, z = e.z - cam.z, f = x * fx + z * fz; if (course.stand && !e.set && f < 160 && f > -3) { const y = course.stand(e); if (y != null) { e.set = true; e.y = Math.max(e.y, y - .01); } } if (f < -3 || f > 430 || e.seed > state.amount * (f > 210 ? .4 : f > 110 ? .7 : 1) || Math.abs(x * -fz + z * fx) > (f + 2) * tan + 2.5) continue; const d = x * x + z * z; if (course.drawn && d < 16900) { const y = course.drawn(e.x, e.z); if (y != null) e.y = y - .01; } if (close && d < (REAL_M + 2) ** 2) { const u = G.uRider.value, q = Math.atan2(u.x - e.x, u.z - e.z) - e.a, yaw = e.a + Math.max(-1.15, Math.min(1.15, Math.atan2(Math.sin(q), Math.cos(q)))) * .5, c = CHEER[e.mood], r = clipRate(c) * (.8 + .45 * e.seed); close.crowd.add(e.look, e.x, e.y, e.z, yaw, c, e.seed, r); if (e.child) close.crowd.add(e.child, e.x + Math.sin(yaw) * .02, e.y + 1.36 * e.look.h - .3, e.z + Math.cos(yaw) * .02, yaw, CLIP.sit, e.seed, .2); if (d < (REAL_M - 2) ** 2) { if (d < 26 * 26) { const p = pools[8 + e.kind]; if (p.n < p.cap) { const i = p.n++, [a, b] = p.A; a.setXYZW(i, e.x, e.y, e.z, e.h); b.setXYZW(i, e.a, e.mood, e.seed, e.w); } } continue; } }
      e.on = d < (e.on ? 26 * 26 : 24 * 24) ? 1 : 0; e.off = d > (e.off ? FAR_M - 4 : FAR_M) ** 2; const lod = [pools[(e.on ? 0 : e.off ? 12 : 4) + e.kind]]; if (lod[0].n >= lod[0].cap) lod[0] = pools[4 + e.kind]; if (d < 55 * 55) lod.push(pools[8 + e.kind]); for (const p of lod) { if (p.n >= p.cap) continue; const i = p.n++, [a, b, c, g] = p.A; a.setXYZW(i, e.x, e.y, e.z, e.h); b.setXYZW(i, e.a, e.mood, e.seed, e.w); c.setXYZ(i, e.top.r, e.top.g, e.top.b); g.setXYZ(i, e.leg.r, e.leg.g, e.leg.b); } }
    for (const p of pools) { p.g.instanceCount = p.cast ? 0 : p.n; for (const a of p.A) { a.clearUpdateRanges(); a.addUpdateRange(0, p.n * a.itemSize); a.needsUpdate = p.n > 0; } } close?.crowd.end(); }, count: all.length };
  return state;
}
const COMMON_V = 'uniform float uTime; uniform vec3 uRider;';
