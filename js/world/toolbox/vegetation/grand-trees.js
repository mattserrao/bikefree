// The great trees of an old grove, each set where it stands: boles as wide as a house right beside the road, one the road runs through, one hollowed by old fires, one that fell and lies along the road from its root to its crown, stumps of the logging days; and around them trees planted one by one. [giants treatment, 25 Dec 2026]
//
//   scene "grandTrees": {
//     "boles": [{ "kind": "stand" | "tunnel" | "hollow" | "burnt" | "fallen" | "stump", "atM", "right": metres right of the road's middle (minus: left), "r": its radius a man's height over the ground, 4, "h": how tall its bole is built, 32 × crown (a stump 2.2), "crown": the size of the crown on it, 1 (0: none), "seed", "moss": 0–1, .5, "scar": 0–1 black fire scar on the road's side, 0, "lean", "lit": 0–1 warm light from lanterns at its foot, 0,
//                 "gapM", "highM": a tunnel's width and height, 6.4 and 5.8; "longM": how long a fallen one lies, 90, along the road the way one rides; "turn": degrees more, "past": metres straight on from atM (beyond the ride's end) }],
//     "crownKind": the tree that gives a bole its crown ("avcrown"), "trees": [[atM, right, kind, scale], …], "phone": { kind: the pack's tree that stands for it on phones, null for none }, "color", "color2", "reachM": 420 }
//   const T = new GrandTrees(parent, cfg, { frameAt, heightAt, low })      T.group · T.tick(dt, camera) · T.dispose()        planGrandTrees(cfg, { frameAt, heightAt, phone }) → the trees for the tree engine        pure
// One draw a bole (two shapes each, near and far). A bole's bark is painted at its corners; the engine's skin for it: js/engine/bark-skin.js (meshes named "Grand bole").
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { randomSequence } from '../core/random.js';

const mix = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const spot = (frameAt, m, right, past = 0) => { const f = frameAt(m); return { x: f.x - f.fz * right + f.fx * past, z: f.z + f.fx * right + f.fz * past, fx: f.fx, fz: f.fz, y: f.y }; };
/** a bole's radius at height y over the ground: the foot spreads        pure */
export const boleRadius = (r, top, h) => (y) => { const t = Math.max(0, Math.min(1, y / h)); return mix(r * .97, top, t ** .85) + r * .52 * Math.exp(-Math.max(0, y) / (r * .62)); };

export function planGrandTrees(cfg, { frameAt, heightAt, phone = false }) {
  const out = [], put = (m, right, kind, s, y = 0, seed = 1, past = 0) => { const to = phone ? cfg.phone?.[kind] : kind; if (!to) return; const p = spot(frameAt, m, right, past); out.push({ x: p.x, y: heightAt(p.x, p.z) - .15 + y, z: p.z, sp: to, v: seed % 2, s, sy: s * (.95 + .1 * ((seed * .37) % 1)), rot: (seed * 2.39) % 6.283, ruled: true }); };
  (cfg.boles || []).forEach((b, i) => { if (b.crown === 0 || /fallen|stump/.test(b.kind) || (phone && b.kind === 'tunnel')) return; put(b.atM, b.right, cfg.crownKind || 'avcrown', b.crown || 1, 0, i * 7 + (b.seed || 0), b.past); });
  (cfg.trees || []).forEach(([m, right, kind, s], i) => put(m, right, kind, s ?? 1, 0, i));
  return out;
}

class Wood {
  constructor() { this.p = []; this.c = []; this.g = []; this.i = []; this.seams = []; }
  v(x, y, z, c, u, w) { this.p.push(x, y, z); this.c.push(c[0], c[1], c[2]); this.g.push(u, w); return this.p.length / 3 - 1; }
  q(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
  /** rows of corners, joined; flip: seen from the other side */
  sheet(rows, flip = false) { for (const q of rows) { const a = q[0] * 3, b = q.at(-1) * 3; if (Math.hypot(this.p[a] - this.p[b], this.p[a + 1] - this.p[b + 1], this.p[a + 2] - this.p[b + 2]) < .02) this.seams.push(a, b); } for (let i = 1; i < rows.length; i++) for (let j = 1; j < rows[i].length; j++) flip ? this.q(rows[i][j - 1], rows[i][j], rows[i - 1][j], rows[i - 1][j - 1]) : this.q(rows[i - 1][j - 1], rows[i - 1][j], rows[i][j], rows[i][j - 1]); }
  geo() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); g.setAttribute('aBark', new THREE.Float32BufferAttribute(this.g, 2)); g.setIndex(this.i); g.computeVertexNormals(); const N = g.attributes.normal.array; for (let k = 0; k < this.seams.length; k += 2) { const a = this.seams[k], b = this.seams[k + 1], s = [0, 1, 2].map((i) => N[a + i] + N[b + i]), l = Math.hypot(...s) || 1; for (let i = 0; i < 3; i++) N[a + i] = N[b + i] = s[i] / l; } g.computeBoundingSphere(); return g; }
}

const COL = (h) => new THREE.Color(h).toArray();
/** The ridges of a bole: −1 in a furrow, 1 on a rib; broad buttresses at the foot, finer cords above. */
const ribs = (seed) => { const R = randomSequence(5100 + seed * 31), n = 6 + Math.floor(R() * 3), a = R() * 6.283, b = R() * 6.283, c = R() * 6.283; return (t, y, r) => { const w = t + .035 * Math.sin(y / 3.1 + a) + .011 * y / r; return { big: Math.cos(w * n + a) * .62 + Math.cos(w * (n + 5) + b) * .38, fine: Math.cos(w * 23 + c + .5 * Math.sin(y / 2.3)) * .55 + Math.cos(w * 41 + a * 3 + .4 * Math.sin(y / 1.7)) * .45 }; }; };

function paint(P, { y, h, big, fine, moss, scar, up = 0 }) {
  const k = .56 + .24 * fine + .16 * big, o = [0, 1, 2].map((i) => mix(P.dark[i], P.bark[i], Math.max(0, Math.min(1, k + .10 * Math.sin(y * .37 + big * 3))))), m = moss * Math.max(ss(3.4, .1, y) * (.45 + .4 * big), up * (.75 + .25 * fine)), wet = .72 + .28 * ss(0, 2.2, y);
  for (let i = 0; i < 3; i++) { o[i] = mix(o[i] * wet, P.moss[i] * (.8 + .3 * fine), Math.max(0, Math.min(1, m))); o[i] = mix(o[i], P.char[i] * (1 + .35 * fine), scar); } return o;
}

/** A standing bole; the road's side is −z here (turned to it when it is set down). */
function standing(P, b, far) {
  const W = new Wood(), r = b.r || 4, K = b.crown || 1, h = b.h || 32 * K, top = b.crown === 0 ? r * .62 : 1.85 * K, rad = boleRadius(r, top, h), S = far ? 26 : 96, N = far ? 9 : 30, f = ribs(b.seed || 1), cave = b.kind === 'hollow' ? 1 : 0, burnt = b.kind === 'burnt' ? 1 : 0, rows = [];
  for (let i = 0; i <= N; i++) {
    const y = -1.4 + (h + 1.4) * (i / N) ** 1.75, row = []; for (let j = 0; j <= S; j++) {
      const t = (j / S) * 6.283, q = f(t, y, r), foot = Math.exp(-Math.max(0, y) / (r * .9)), R = rad(y) * (1 + (.045 + .15 * foot) * q.big + .020 * q.fine), face = Math.cos(t + 1.5708);      // (1 on the road's side)
      const cw = cave * ss(.80, .97, Math.cos(t + 1.5708)) * ss(4.9, 2.9, y + 1.6 * (1 - face) * 6), d = R * (1 - .62 * cw), s = Math.max(burnt * (.95 + .05 * q.big), cw > .03 ? Math.min(1, .55 + cw) : 0, (b.scar || 0) * ss(.35, .9, face + .12 * q.big) * ss(h * .32, h * .06, y + 2.5 * q.fine));
      row.push(W.v(Math.cos(t) * d + (b.lean || 0) * Math.max(0, y) * .1, y, Math.sin(t) * d, paint(P, { y, h, ...q, moss: b.moss ?? .5, scar: s }), t * r, y)); } rows.push(row); }
  W.sheet(rows, true); return W.geo();
}

/** A bole the road runs through (along z): two flanks that meet over an arch cut by hand, its walls black with age and polished by a century of hubcaps. */
function tunnel(P, b, far) {
  const W = new Wood(), r = b.r || 6, K = b.crown || 1, h = b.h || 32 * K, rad = boleRadius(r, 1.85 * K, h), w0 = (b.gapM || 6.4) / 2, H = b.highM || 5.8, y1 = H * .52, S = far ? 14 : 48, f = ribs(b.seed || 1), open = (y) => (y >= H ? 0 : y <= y1 ? w0 * (1 + .03 * Math.sin(y * 1.9)) : w0 * Math.sqrt(Math.max(0, 1 - ((y - y1) / (H - y1)) ** 2)));
  const Y = []; const n1 = far ? 9 : 24, n2 = far ? 6 : 18; for (let i = 0; i <= n1; i++) Y.push(-.6 + (H + .6) * Math.sin((i / n1) * 1.5708)); for (let i = 1; i <= n2; i++) Y.push(H + (h - H) * (i / n2) ** 1.6);
  for (const sg of [1, -1]) {
    const out = [], wall = []; for (const y of Y) {
      const R0 = rad(y), w = open(y), a0 = Math.asin(Math.min(.98, w / R0)), row = [], cut = [];
      for (let j = 0; j <= S; j++) { const t = -1.5708 + a0 + (3.14159 - 2 * a0) * (j / S), T = sg > 0 ? t : 3.14159 - t, q = f(T, y, r), foot = Math.exp(-Math.max(0, y) / (r * .9)), edge = y < H ? ss(0, .10, Math.min(j, S - j) / S) : 1, R = R0 * (1 + ((.045 + .15 * foot) * q.big + .020 * q.fine) * edge), lip = y < H + .5 ? 1 - ss(0, .035, Math.min(j, S - j) / S) : 0, c = paint(P, { y, h, ...q, moss: b.moss ?? .5, scar: 0 }); for (let i = 0; i < 3; i++) c[i] = mix(c[i], P.wood[i], lip * .75); row.push(W.v(Math.cos(T) * R, y, Math.sin(T) * R, c, T * r, y)); }
      out.push(row); if (y <= H) { const z = Math.sqrt(Math.max(0, R0 * R0 - w * w)), D = far ? 3 : 12; for (let k = 0; k <= D; k++) { const u = k / D * 2 - 1, g = .5 + .5 * Math.sin(k * 2.7 + y * 3.1) * Math.sin(y * 7 + k), c = [0, 1, 2].map((i) => mix(P.wood[i], P.char[i], Math.min(1, .30 + .50 * ss(.55, 1, y / H) + .22 * g * (1 - Math.abs(u))))); cut.push(W.v(sg * (w + (far ? 0 : .07 * Math.sin(k * 1.9 + y * 2.3)) * (y < H - .2 ? 1 : 0)), y, u * z, c, u * z, y)); } wall.push(cut); }
    }
    W.sheet(out, sg > 0); W.sheet(wall, sg < 0);
  }
  return W.geo();
}

/** One that fell: it lies along +z from its torn root to its broken crown. */
function fallen(P, b, far) {
  const W = new Wood(), r = b.r || 3.6, L = b.longM || 90, S = far ? 20 : 72, N = far ? 16 : 70, f = ribs(b.seed || 3), R = randomSequence(900 + (b.seed || 0)), rad = (u) => r * (1 - .74 * (u / L) ** 1.15) + r * .30 * Math.exp(-u / (r * .8)), axis = (u) => [r * .10 * Math.sin(u / 23), rad(u) * .80 - .1 + .0];
  const rows = []; for (let i = 0; i <= N; i++) { const u = L * (i / N), [ax, ay] = axis(u), row = []; for (let j = 0; j <= S; j++) { const t = (j / S) * 6.283, q = f(t, u, r), k = rad(u) * (1 + .05 * q.big + .022 * q.fine), up = Math.sin(t), bare = ss(.3, .8, Math.sin(u / 7.3 + t * 2) * Math.sin(u / 3.1)) * .5; const c = paint(P, { y: 6, h: 40, ...q, moss: b.moss ?? .8, scar: 0, up: ss(.35, .95, up) * (.65 + .35 * Math.sin(u / 5.1)) }); for (let n = 0; n < 3; n++) c[n] = mix(c[n], P.wood[n] * .8, bare * (up < .5 ? 1 : 0)) * (.55 + .45 * ss(-1, -.1, up)); row.push(W.v(ax + Math.cos(t) * k, ay + Math.sin(t) * k, u, c, t * r, u)); } rows.push(row); }
  W.sheet(rows);
  const tube = (pts, rs, col, n = far ? 4 : 7) => { const q = pts.map((p, i) => { const a = pts[Math.max(0, i - 1)], e = pts[Math.min(pts.length - 1, i + 1)], d = new THREE.Vector3(e[0] - a[0], e[1] - a[1], e[2] - a[2]).normalize(), x = new THREE.Vector3(-d.z, 0, d.x); if (x.lengthSq() < .01) x.set(1, 0, 0); x.normalize(); const y = new THREE.Vector3().crossVectors(d, x); return Array.from({ length: n + 1 }, (_, j) => { const t = (j / n) * 6.283, c = Math.cos(t) * rs[i], s = Math.sin(t) * rs[i], sh = .75 + .3 * Math.sin(t * 2 + i); return W.v(p[0] + x.x * c + y.x * s, p[1] + x.y * c + y.y * s, p[2] + x.z * c + y.z * s, col.map((v) => v * sh), t * rs[i], i); }); }); W.sheet(q, true); };
  // the root plate: a wheel of roots and red earth, higher than a house door is wide
  const D = r * 2.15, cy = axis(0)[1] + r * .32, back = [], nR = far ? 18 : 46; const ring = (k, z) => Array.from({ length: nR + 1 }, (_, j) => { const t = (j / nR) * 6.283, e = k * D * (.86 + .14 * Math.sin(t * 5 + 1) + .10 * Math.sin(t * 11 + 4) + .05 * Math.sin(t * 23)), g = .7 + .3 * Math.sin(t * 17 + k * 9); return W.v(Math.cos(t) * e, Math.max(-.6, cy + Math.sin(t) * e), z + .35 * Math.sin(t * 7 + k * 5), P.earth.map((v) => v * g * (.62 + .3 * k)), t * 4.5, e * 1.1 + z); });
  for (const [k, z] of [[0, -1.15], [.35, -1.35], [.7, -1.05], [.95, -.55], [1, 0], [.86, .55], [.5, .9]]) back.push(ring(k, z)); W.sheet(back, true);
  const n = far ? 14 : 34; for (let i = 0; i < n; i++) { const t = (i / n) * 6.283 + R() * .3, e = D * (.55 + .25 * R()), out = D * (1.05 + .55 * R()), c = Math.cos(t), s = Math.sin(t); if (cy + s * out < -.3) continue; const bend = (R() - .5) * 1.4, w = .16 + .36 * R() * (r / 3.6); tube([[c * e * .3, cy + s * e * .3, -1.0], [c * e, cy + s * e, -1.3 - R() * .5], [c * (e + out) / 2 + bend * .3, cy + s * (e + out) / 2, -1.2 - R() * .9], [c * out + bend, cy + s * out - .3 * R(), -.8 - R() * 1.2]], [w * 1.3, w, w * .6, .03], R() < .5 ? P.dark.map((v) => v * 1.3) : P.earth); }
  // stubs of its boughs, longer toward the crown, and the splintered top
  for (let i = 0; i < (far ? 9 : 26); i++) { const u = L * (.42 + .57 * (i + R()) / 26 * (far ? 26 / 9 : 1)); if (u > L) continue; const t = -.15 + 3.4 * R(), [ax, ay] = axis(u), k = rad(u), l = 1 + 4.2 * R() * (u / L), c = Math.cos(t), s = Math.sin(t); tube([[ax + c * k * .8, ay + s * k * .8, u], [ax + c * (k + l * .6), ay + s * (k + l * .6), u + l * .3], [ax + c * (k + l), ay + s * (k + l) + .2, u + l * .75]], [.10 + .18 * (1 - u / L) + .08, .09, .02], P.wood.map((v) => v * .8), far ? 3 : 5); }
  const e = axis(L), k = rad(L); for (let i = 0; i < 6; i++) { const t = i * 1.05; tube([[e[0] + Math.cos(t) * k * .5, e[1] + Math.sin(t) * k * .5, L - .4], [e[0] + Math.cos(t) * k * .7, e[1] + Math.sin(t) * k * .7, L + .6 + 2.4 * R()]], [k * .42, .03], P.wood, 5); }
  return W.geo();
}

/** What the loggers left: a sawn stump, the notches of their springboards in it. */
function stump(P, b, far) {
  const W = new Wood(), r = b.r || 2.6, h = b.h || 2.2, S = far ? 18 : 56, f = ribs(b.seed || 1), rad = boleRadius(r, r * .8, h * 3), rows = []; for (let i = 0; i <= 6; i++) { const y = -.8 + (h + .8) * i / 6; rows.push(Array.from({ length: S + 1 }, (_, j) => { const t = (j / S) * 6.283, q = f(t, y, r), R = rad(y) * (1 + .11 * q.big + .02 * q.fine), notch = Math.cos(t * 2 + 1) > .985 && Math.abs(y - h * .55) < .3 ? .75 : 1; return W.v(Math.cos(t) * R * notch, y, Math.sin(t) * R * notch, paint(P, { y: y + .8, h: 30, ...q, moss: b.moss ?? .8, scar: notch < 1 ? .6 : 0 }), t * r, y); })); }
  W.sheet(rows, true); const lid = [1, .8, .55, .3, .02].map((k, i) => Array.from({ length: S + 1 }, (_, j) => { const t = (j / S) * 6.283, q = f(t, h, r), g = .72 + .22 * ((i * 7) % 3) / 2, m = (b.moss ?? .8) * .55 * (.5 + .5 * Math.sin(t * 3 + i)); return W.v(Math.cos(t) * rad(h) * (1 + .11 * q.big * k) * k, h + .06 * Math.sin(t * 5 + i * 2) * k, Math.sin(t) * rad(h) * (1 + .11 * q.big * k) * k, [0, 1, 2].map((n) => mix(P.wood[n] * g, P.moss[n], m)), t, k); })); W.sheet(lid, true); return W.geo();
}

/** Phones: the cords of the bark as a small picture, as the engine has its skin; measured in metres like it. */
function barkPicture() {
  const W = 64, H = 64, D = new Uint8Array(W * H * 4), wave = (u, v, a, b, p) => Math.sin(6.2832 * (a * u + b * v) + p); for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const v = j / H, u = i / W + .035 * wave(0, v, 0, 1, 0) + .02 * wave(0, v, 0, 3, 2), h = .5 + .5 * (.42 * wave(u, v, 5, 0, .4) + .34 * wave(u, v, 9, 1, 2.1) + .24 * wave(u, v, 17, -1, 4)), k = Math.round(255 * (.50 + .50 * Math.max(0, Math.min(1, (h - .18) / .5)))), n = (j * W + i) * 4; D[n] = D[n + 1] = D[n + 2] = k; D[n + 3] = 255; }
  const t = new THREE.DataTexture(D, W, H); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / 3.2, 1 / 13); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}

export class GrandTrees {
  constructor(parent, cfg, { frameAt, heightAt, low = false }) {
    this.group = new THREE.Group(); this.group.name = 'Grand trees'; parent.add(this.group); this.reach = cfg.reachM || 420; this.list = [];
    const P = { bark: COL(cfg.color || '#8d6a55'), dark: COL(cfg.color2 || '#35251e'), moss: COL(cfg.moss || '#566a2c'), char: COL('#0d0b0a'), wood: COL('#8a5a40'), earth: COL('#6a4634') };
    this.material = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, metalness: 0, side: THREE.DoubleSide }); this.material.shadowSide = THREE.FrontSide;
    if (low) this.material.map = this.picture = barkPicture();
    this.lit = this.material.clone(); this.lit.shadowSide = THREE.FrontSide; this.lit.customProgramCacheKey = () => 'grand-bole-lit'; this.lit.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec3 vGl;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvGl = position;'); s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec3 vGl;').replace(anchor('#include <emissivemap_fragment>'), '#include <emissivemap_fragment>\n{ float gl = exp(-max(vGl.y, 0.) / 5.2) * (.62 + .38 * sin(atan(vGl.z, vGl.x) * 4.)); totalEmissiveRadiance += diffuseColor.rgb * vec3(1., .52, .20) * gl * 1.5; }'); };
    const make = { tunnel, fallen, stump };
    for (const b of cfg.boles || []) {
      const p = spot(frameAt, b.atM, b.right || 0, b.past), sd = Math.sign(b.right || 1), along = Math.atan2(p.fx, p.fz), rot = (b.kind === 'tunnel' || b.kind === 'fallen' ? along : Math.atan2(-(-p.fz * -sd), -(p.fx * -sd))) + (b.turn || 0) * Math.PI / 180;
      let y = heightAt(p.x, p.z); if (b.kind === 'tunnel') y = p.y ?? y; const mat = b.lit ? this.lit : this.material, near = this._mesh((make[b.kind] || standing)(P, b, low), p, y, rot, mat), far = low ? null : this._mesh((make[b.kind] || standing)(P, b, true), p, y, rot, mat); if (far) far.visible = false; this.list.push({ near, far, x: p.x, z: p.z, r: b.kind === 'fallen' ? (b.longM || 90) / 2 : 0, cx: p.x + (b.kind === 'fallen' ? p.fx * (b.longM || 90) / 2 : 0), cz: p.z + (b.kind === 'fallen' ? p.fz * (b.longM || 90) / 2 : 0) });
    }
  }
  _mesh(g, p, y, rot, mat) { if (this.picture) g.setAttribute('uv', g.attributes.aBark); const m = new THREE.Mesh(g, mat); m.name = 'Grand bole'; m.position.set(p.x, y, p.z); m.rotation.y = rot; m.updateMatrix(); m.updateMatrixWorld(true); m.castShadow = m.receiveShadow = true; m.userData.bake = false; m.userData.engS = 1; this.group.add(m); return m; }
  tick(_dt, camera) { const c = camera?.position || camera; if (!c) return; for (const q of this.list) { const d = Math.max(0, Math.hypot(q.cx - c.x, q.cz - c.z) - q.r); q.near.visible = d < (q.far ? 70 : this.reach); if (q.far) q.far.visible = d >= 70 && d < this.reach; } }
  dispose() { for (const q of this.list) { q.near.geometry.dispose(); q.far?.geometry.dispose(); } this.picture?.dispose(); this.material.dispose(); this.lit.dispose(); this.group.removeFromParent(); }
}
