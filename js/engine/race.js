// The engine's race day: barriers with the app's boards, start and sprint gantries, the last-kilometre arch, tents, feather
// banners, flags and road paint; the spectators: fans.js.
import * as THREE from '../../vendor/three.js';
import { lit, G } from './lit.js';
import { splitInstances, nearOnly } from './split.js';
import { makeFans } from './fans.js';
import { campers } from './camps.js';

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
  // (what the fans hold up: painted card, a cheer each)
  ['#fbf7ea', '#ffe14a', '#ffffff', '#ff7a3a'].forEach((col, i) => put(`sign${i}`, (i % 2) * 194, 1776 + (i >> 1) * 136, 186, 130, (X, Y, W, H) => { x.fillStyle = col; x.fillRect(X, Y, W, H); const T = String(R.words[i % Math.max(1, R.words.length)] || 'GO GO GO').split(' '), two = T.length > 1, half = Math.ceil(T.length / 2), ink = ['#c8202c', '#1d2430', '#1f56c8', '#1d2430'][i]; x.translate(X + W / 2, Y + H / 2); x.rotate((i % 2 ? .03 : -.04)); if (two) { words(x, T.slice(0, half).join(' '), 0, -H * .22, W * .88, H * .42, ink, 900); words(x, T.slice(half).join(' '), 0, H * .24, W * .88, H * .42, ink, 900); } else words(x, T[0], 0, 0, W * .88, H * .62, ink, 900); }));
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
  const far = [], kits = [], camps = [];
  for (const m of [post, foot, rail]) { m.castShadow = m.receiveShadow = true; m.name = 'Barrier frames'; if (!m.count) continue; const parts = splitInstances(m, 240); m.dispose(); for (const q of parts) { q.castShadow = m === post; out.add(q); far.push(q); } }
  // gantries
  const gantry = (s, beam, col) => { const p = place(s, 0), K = kit(s), y = p.y; for (const e of [-1, 1]) { const q = place(s, e * 5.05), g0 = Math.min(land.heightAt(q.x, q.z), y) - .3; K.add(new THREE.CapsuleGeometry(.36, 5.9 + y - g0, 6, 18), at(q, (y + 5.9 + g0) / 2 + .1, p.a), col); K.add(new THREE.CylinderGeometry(.62, .66, .5, 20), at(q, g0 + .45, p.a), 'white'); } K.add(new THREE.BoxGeometry(11.1, 1.42, .55), at(p, y + 6.05, p.a + Math.PI), beam); K.add(new THREE.CapsuleGeometry(.17, 11.0, 4, 12).rotateZ(Math.PI / 2), at(p, y + 6.82, p.a), 'white'); K.add(new THREE.CapsuleGeometry(.12, 11.0, 4, 12).rotateZ(Math.PI / 2), at(p, y + 5.30, p.a), col); };
  R.gantries.forEach((g, i) => gantry(g.s, `g${Math.min(i, 1)}`, g.pillar || 'blue'));
  (R.kom || []).forEach((g, i) => gantry(g.s, `k${i % 3}`, g.pillar || 'teal'));
  if (R.km) { const s = R.km.s, p = place(s, 0), K = kit(s), g = new THREE.TorusGeometry(5.3, .62, 14, 40, Math.PI); K.add(g, at(p, p.y - .1, p.a), 'red'); K.add(new THREE.BoxGeometry(7.0, 1.05, 1.36), at(p, p.y + 5.2, p.a + Math.PI), 'km');      /* (deeper than the arch is thick, or the words lie inside it) */ }
  // feather banners, flags on poles, tents
  const poles = []; const feather = (s, d, i) => { const p = place(s, d), y = land.heightAt(p.x, p.z), g = new THREE.PlaneGeometry(.78, 3.3, 5, 12), P = g.attributes.position; for (let k = 0; k < P.count; k++) { const u = P.getX(k) / .78 + .5, v = P.getY(k) / 3.3 + .5; P.setXYZ(k, u * .78 * Math.sqrt(Math.max(.05, 1 - Math.max(0, v - .8) * 4.2)), P.getY(k), 0); } g.computeVertexNormals(); const m = at(p, y + 2.55, p.a + (r() - .5) * .5), back = g.clone(); for (let k = 0; k < P.count; k++) { back.attributes.position.setZ(k, -.012); back.attributes.uv.setX(k, 1 - back.attributes.uv.getX(k)); } kit(s).add(g, m, `f${i % 3}`, (k, _, U) => U.getX(k) * .55); kit(s).add(back, m, `f${i % 3}`, (k, _, U) => (1 - U.getX(k)) * .55);      /* [shared faults, 27 Dec 2026] a second sheet for the back: one alone read mirrored from there */ poles.push([p, y, 4.1, .02, .035]); };
  let n = 0; for (const [a, b, side, lat = 7.7] of R.feathers) for (let s = a; s < b; s += 26, n++) { const q = place(s, side * 7.6); if (Math.abs(q.y - land.heightAt(q.x, q.z)) < 2.4) feather(s, side * lat, n); }
  const banner = (s, d, h) => { const p = place(s, d), y = land.heightAt(p.x, p.z), g = new THREE.PlaneGeometry(1.8, 1.2, 14, 6).translate(.9, 0, 0); kit(s).add(g, at(p, y + h - .65, p.a + 2.4), 'flag', (_, __, U) => U.getX(_)); poles.push([p, y, h, .025, .025]); };
  for (const [s, d, h] of R.poles) banner(s, d, h);
  const pole = new THREE.InstancedMesh(new THREE.CylinderGeometry(.8, 1, 1, 8).translate(0, .5, 0), white, poles.length); poles.forEach(([p, y, h, , b], i) => pole.setMatrixAt(i, M.makeScale(b, h, b).setPosition(p.x, y - .1, p.z))); pole.castShadow = true; pole.name = 'Poles'; pole.computeBoundingSphere(); out.add(pole);
  for (const [s, d, c] of R.tents) { const p = place(s, d), y = land.heightAt(p.x, p.z), w = 2.3, H = 2.5, K = kit(s), P = [], I = [], U = []; const ring = [[w, H], [w * .62, H + .55], [w * .25, H + 1.35], [.04, H + 2.2]]; ring.forEach(([q, h]) => { for (let k = 0; k <= 32; k++) { const a = (k / 32) * 6.28318 + Math.PI / 4, m = Math.max(Math.abs(Math.cos(a)), Math.abs(Math.sin(a))), e = q > 1 ? 1 / m : 1 + (1 / m - 1) * q / w; P.push(Math.cos(a) * q * e, h, Math.sin(a) * q * e); U.push(.5, .5); } }); for (let j = 0; j < 3; j++) for (let k = 0; k < 32; k++) { const q = j * 33 + k; I.push(q, q + 33, q + 1, q + 1, q + 33, q + 34); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); K.add(g, at(p, y), c); K.add(new THREE.BoxGeometry(w * 2.02, .28, w * 2.02), at(p, y + H - .1), c); for (const a of [-1, 1]) for (const b of [-1, 1]) K.add(new THREE.CylinderGeometry(.05, .05, H + .4, 8), at(p, y + H / 2 - .2, p.a, a * w * .97, b * w * .97), 'white'); K.add(new THREE.BoxGeometry(3.2, .9, .7), at(p, y + .45, p.a, 1.2, 0), 'b0'); }
  for (const [k, K] of chunks) if (K.p.length) { const q = K.mesh(cloth, `Race kit ${k}`); out.add(q); kits.push(q); }
  if (R.camps?.length) for (const m of campers(R.camps, place, land)) { out.add(m); camps.push(m); }
  if (R.paint.length) out.add(roadPaint()); const crowd = makeFans(land, course, R, { place, sheet: { map: uMap, at: SHEET } }); out.add(crowd.group);
  return { group: out, update(cam, fwd, tan) { nearOnly(far, cam, 170); nearOnly(kits, cam, 900); nearOnly(camps, cam, 420); crowd.update(cam, fwd, tan); }, share: crowd.share, close: crowd.close, fans: crowd, dispose() { map.dispose(); crowd.close?.crowd.dispose(); crowd.cards?.map.dispose(); } };
}
function roadPaint() {
  const many = R.words.length > 4 ? 2 : 1, [c, x] = canvas(1024 * many, 1024), g = new THREE.BufferGeometry(), P = [], N = [], U = [], I = []; x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle';
  R.words.slice(0, 4 * many).forEach((s, i) => { let q = 210; do { x.font = `900 ${q}px ${FONT}`; q -= 6; } while (x.measureText(s).width > 960); x.fillText(s, 512 + (i >> 2) * 1024, 128 + (i % 4) * 256); });
  const lay = (s, d, w, L, v0, v1, u0 = 0) => { const o = P.length / 3; for (let i = 0; i <= 8; i++) for (let j = 0; j <= 4; j++) { const e = d + (j / 4 - .5) * w, p = place(s + (i / 8) * L, e), bank = Math.max(-.045, Math.min(.045, (p.curve || 0) * 5)); P.push(p.x, p.y + .012 - e * bank, p.z); N.push(0, 1, 0); U.push((u0 + j / 4) / many, v0 + (v1 - v0) * (i / 8)); } for (let i = 0; i < 8; i++) for (let j = 0; j < 4; j++) { const q = o + i * 5 + j; I.push(q, q + 1, q + 5, q + 1, q + 6, q + 5); } };
  R.paint.forEach(([s, d, i]) => lay(s, d, 3.0, 3.6, 1 - (i % 4 + 1) / 4, 1 - (i % 4) / 4, i >> 2));
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
  const m = new THREE.Mesh(g, lit(new THREE.MeshStandardMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }), { key: 'road-words', uniforms: { uWords: { value: texture(c) } }, vpars: 'varying vec2 vU;', vertex: 'vU = uv;', pars: 'uniform sampler2D uWords; varying vec2 vU;', surface: 'vec4 q = texture2D(uNoise, vW.xz / 2.3); diffuseColor.a = texture2D(uWords, vU).a * smoothstep(.22, .46, q.a) * .86; alb = vec3(.70, .69, .65); rough = .6;' })); m.receiveShadow = true; m.name = 'Road words'; m.renderOrder = 2; return m;
}

