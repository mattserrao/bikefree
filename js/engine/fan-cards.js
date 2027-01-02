// The spectators far off: two triangles each, all in one draw, from small pictures made here of the far figures themselves (folk.js through fans.js folkGeo), so nothing changes where the one goes over
// into the other. [spectators, second round, 2 Jan 2027] (owner: no visible pop-in: the change lies at 120 – 145 m, where a person is some fourteen pixels tall, and is spread over those metres)
//   const C = new FanCards(lit, { tones })   C.ready(kinds) · C.mesh · C.cell(kind) · bakeCell(geo, pose, view) → Float32Array (top, trousers, skin, cover)        pure
// A picture's channels: how much of it is the top's colour, the trousers', the skin; what is missing is hair and shoes (dark). Alpha: cover. All times cover, so they can be made smaller.
import * as THREE from '../../vendor/three.js';

export const CW = 32, CH = 56, POSES = 3, VIEWS = 5, WIDE = 1.24, TALL = 2.17, COLS = 32;
const V = (x, y, z) => [x, y, z], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k], add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], unit = (a) => mul(a, 1 / (Math.hypot(...a) || 1)), cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const SX = .205;
/** Where his wrist and elbow go: 0 at rest, 1 hands before him (he claps, films, folds his arms), 2 arms up. */
const AIM = [(s) => [V(.225 * s, .90, .05), V(s * .5, 0, -1)], (s) => [V(.05 * s, 1.20, .30), V(s, -.9, -.1)], (s) => [V(.30 * s, 1.86, .06), V(s, -.1, -.3)]];
function bone(p, r, J, dir, e) { const Y = mul(dir, -1); let Z = mul(e, -1); Z = unit(sub(Z, mul(Y, dot(Z, Y)))); const X = cross(Y, Z), q = sub(p, r); return add(J, add(add(mul(X, q[0]), mul(Y, q[1])), mul(Z, q[2]))); }
/** One corner of the standing figure, posed as fans.js's shader poses it (its arms alone). */
export function poseAt(p, joint, pose) {
  const a = Math.abs(joint); if (!(a === 1 || a === 2 || a === 7)) return p; const s = joint < 0 ? -1 : 1, [T, Q] = AIM[pose](s), Sh = V(SX * s, 1.405, 0), D0 = sub(T, Sh), L = Math.min(.558, Math.max(.14, Math.hypot(...D0))), D = unit(D0), l1 = .300, l2 = .262, A = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(l1 * l1 - A * A, 1e-5)), q = unit(Q), el = unit(sub(q, mul(D, dot(q, D)))), El = add(add(Sh, mul(D, A)), mul(el, h)), Wr = add(Sh, mul(D, L)), lo = () => bone(p, V(Sh[0], 1.105, 0), El, unit(sub(Wr, El)), el);
  if (a !== 1) return lo(); const ss = (x, y, v) => { const t = Math.min(1, Math.max(0, (v - x) / (y - x))); return t * t * (3 - 2 * t); }, k2 = ss(1.160, 1.050, p[1]), kb = ss(1.350, 1.446, p[1]), up = bone(p, Sh, Sh, unit(sub(El, Sh)), el), m = k2 > 0 ? add(mul(up, 1 - k2), mul(lo(), k2)) : up; return add(mul(m, 1 - kb), mul(p, kb));
}
/** What a region's colour is made of: [top, trousers, skin]; the rest dark. */
const MIX = { 0: [0, 0, 1], 1: [1, 0, 0], 2: [0, 1, 0], 7: [.8, 0, 0], 8: [.6, 0, 0], 10: [1, 0, 0], 11: [0, 1, 0], 12: [.7, 0, 0], 13: [0, 0, .9], 15: [.3, .3, .6], 16: [.6, 0, 0], 20: [1, 0, 0], 21: [.9, 0, 0], 4: [.15, .15, .15] };
/** view 0 – 4: seen from ahead, and further round to his left by 45 degrees each, to behind. geo: { position, aB, index } as fans.js makes them. kid: a child's big head and short legs. */
export function bakeCell(geo, pose, view, kid = false) {
  const P = geo.attributes.position.array, B = geo.attributes.aB.array, F = geo.attributes.aF?.array, I = geo.index.array, n = P.length / 3, SS = 2, W = CW * SS, H = CH * SS, z = new Float32Array(W * H).fill(-1e9), o = new Float32Array(CW * CH * 4), px = new Float32Array(W * H * 4), th = view * Math.PI / 4, dx = Math.sin(th), dz = Math.cos(th), S = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { let p = poseAt([P[i * 3], P[i * 3 + 1], P[i * 3 + 2]], B[i * 3 + 1], pose); if (kid) { if (Math.abs(B[i * 3 + 1]) === 3) p = add(V(0, 1.53, 0), mul(sub(p, V(0, 1.53, 0)), 1.26)); p[1] -= Math.min(p[1], .9) * .10; } S[i * 3] = (.5 + (p[0] * dz - p[2] * dx) / WIDE) * W; S[i * 3 + 1] = (p[1] + .03) / TALL * H; S[i * 3 + 2] = p[0] * dx + p[2] * dz; }
  for (let t = 0; t < I.length; t += 3) { const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3, x0 = S[a], y0 = S[a + 1], x1 = S[b], y1 = S[b + 1], x2 = S[c], y2 = S[c + 1], d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2); if (Math.abs(d) < 1e-6) continue; const m = MIX[Math.round(B[a])] || [0, 0, 0], sh = F ? .55 + .45 * F[a + 2] : 1;
    for (let y = Math.max(0, Math.floor(Math.min(y0, y1, y2))); y <= Math.min(H - 1, Math.ceil(Math.max(y0, y1, y2))); y++) for (let x = Math.max(0, Math.floor(Math.min(x0, x1, x2))); x <= Math.min(W - 1, Math.ceil(Math.max(x0, x1, x2))); x++) { const u = ((y1 - y2) * (x + .5 - x2) + (x2 - x1) * (y + .5 - y2)) / d, v = ((y2 - y0) * (x + .5 - x2) + (x0 - x2) * (y + .5 - y2)) / d, w = 1 - u - v; if (u < 0 || v < 0 || w < 0) continue; const q = u * S[a + 2] + v * S[b + 2] + w * S[c + 2], k = y * W + x; if (q <= z[k]) continue; z[k] = q; px.set([m[0] * sh, m[1] * sh, m[2] * sh, 1], k * 4); } }
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const k = ((y >> 1) * CW + (x >> 1)) * 4, q = (y * W + x) * 4; for (let j = 0; j < 4; j++) o[k + j] += px[q + j] / 4; } return o;
}

export class FanCards {
  /** names: a key for every kind there may be; geoOf(key) → its far figure or null; isKid(key). */
  constructor({ keys, geoOf, isKid }) { this.keys = keys; this.geoOf = geoOf; this.isKid = isKid; this.at = new Map(keys.map((k, i) => [k, i])); const rows = Math.ceil(keys.length * POSES * VIEWS / COLS); this.w = COLS * CW; this.h = rows * CH; this.data = new Uint8Array(this.w * this.h * 4); const t = new THREE.DataTexture(this.data, this.w, this.h, THREE.RGBAFormat); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; this.map = { value: t }; this.size = new THREE.Vector2(COLS, rows); this.done = 0; this.ok = false; }
  cell(key) { return this.at.get(key) ?? 0; }
  /** One kind's pictures at a time (a frame each), so the ride does not stop for them. → true once all are there. */
  step() {
    if (this.ok) return true; const key = this.keys[this.done], g = this.geoOf(key); if (!g) return false; const kid = this.isKid(key);
    for (let p = 0; p < POSES; p++) for (let v = 0; v < VIEWS; v++) { const c = bakeCell(g, p, v, kid), i = (this.done * POSES + p) * VIEWS + v, X = i % COLS * CW, Y = Math.floor(i / COLS) * CH; for (let y = 0; y < CH; y++) for (let x = 0; x < CW; x++) for (let j = 0; j < 4; j++) this.data[((Y + y) * this.w + X + x) * 4 + j] = Math.round(Math.min(1, c[(y * CW + x) * 4 + j]) * 255); }
    g.dispose?.(); if (++this.done < this.keys.length) return false; this.map.value.needsUpdate = true; return (this.ok = true);
  }
  geometry() { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0], 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; }
  dispose() { this.map.value.dispose(); }
}
/** The card's corner in the world, and its place on the sheet. aE3.x: which kind it is; md: what he does; those who are never quiet jump and wave. */
export const CARD_V = /* glsl */`
attribute vec4 aP, aQ, aC, aD; attribute vec3 aE3; varying vec2 vU; varying vec3 vC1, vC2; varying vec4 vQ; varying vec3 vSide; varying float vH; uniform vec2 uCells; uniform float uBeat;
void card(inout vec3 p, inout vec3 n){
  float seed = aQ.z, md = aQ.y, r1 = fract(seed * 5.31), r2 = fract(seed * 23.7), r3 = fract(seed * 61.3), w = 6.6 + 2.6 * r2, b = sin((uBeat + seed * 17.) * w); bool wild = (r3 > .66 && aE3.y > .5) || aC.w > .5, arms = md == 1. || md == 2. || md == 5. || md == 7. || md == 9. || md == 11. || md == 12. || md > 17.5;
  float ps = md == 10. ? 2. : wild ? (arms ? (b > -.35 ? 2. : 1.) : 1.) : r3 < .58 && md != 3. ? 0. : 1.;
  vec2 to = cameraPosition.xz - aP.xz; to /= max(length(to), 1e-3); float rel = atan(to.x, to.y) - aQ.x; rel = atan(sin(rel), cos(rel)); float v = floor(abs(rel) / .7853982 + .5), flip = rel < 0. ? -1. : 1.;
  float i = (aE3.x * ${POSES}. + ps) * ${VIEWS}. + v; vec2 c = vec2(mod(i, uCells.x), floor(i / uCells.x)); vU = (c + vec2(.5 + p.x * flip * .97, .01 + p.y * .98)) / uCells; vH = p.y * ${TALL.toFixed(2)}; vSide = vec3(to.y, 0., -to.x);
  float up = wild && arms && md != 9. && md != 10. ? max(0., b) * .12 : 0.; n = normalize(vec3(to.x, .75, to.y) + vSide * p.x * 1.3); vC1 = aC.rgb; vC2 = aD.rgb; vQ = aQ;
  p = aP.xyz + (vSide * p.x * ${WIDE.toFixed(2)} * (abs(aQ.w) * (1. + .12 * aE3.z)) + vec3(0., p.y * ${TALL.toFixed(2)} - .03 + up, 0.)) * aP.w; }`;
