// A road hewn into a jungle cliff: living rock straight up from its inner edge and straight down from its outer one, ferns, hanging vines and broad leaves rooted on it, overhangs that reach across the road. [deathroad treatment, 24 Dec 2026]
//
//   scene "ledgeRock": { "spans": [[fromM, toM], …], "footM": how far from the road's middle the wall stands, 4.3; "edgeM": and the edge of the drop, 3.9; "maxM": the wall no higher than this, 13; "minM": and none lower than this, 1.3 (.35: it grows out of the verge at its ends instead of starting with a sawn face [machupicchu treatment]); "tall": [[fromM, toM, maxM], …] higher there;
//     "deepM": how far down the rock below the road is drawn, 26; "roofs": [{ "fromM", "toM", "highM": 11, "outM": how far past the road's middle it reaches, 1.5 }]; "bare": [[fromM, toM], …] no plants there (falling water); "gaps": [[fromM, toM], …] no rock at all; "level": [[fromM, toM], …] none below the road there, where the land beside it lies level; "bays": [[fromM, toM, footM], …] where the wall stands back for a lorry to wait;
//     "color", "color2": the rock's two greys, "green": [two greens], "plants": how thick they grow, 1; "chapters": [[fromM, { "tint": the stone's cast, "grow": −.3….3 how much more moss, "plants": times as thick, "vines": their share, .22, "red": 0–1 how many bromeliads in flower }], …] each going over into the next in 300 m; "cushions": "#colour": round bushes in place of ferns, vines and leaves, a chapter's share "red" of them in flower in that colour; "hang": 0 no vines under the overhangs (dry pale stone); "lip": tufts and small ferns per metre along the edge of the drop and the wall's foot, 0; "seed" }
//   const R = new LedgeRock(parent, cfg, { frameAt, heightAt, end, low, gain: how much brighter it is painted (a renderer without a stone skin of its own) })      R.group · R.tick(dt, camera) · R.dispose()
// Which side rises and which falls is read off the land. Pieces of 120 m are made as the rider comes near and let go behind him; one draw for the rock and one for its plants in each.
import * as THREE from '../../../../vendor/three.js';
import { chance, wave } from '../landscape/bedrock.js';
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

const PIECE = 120, ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
/** smooth noise −1…1 over a face        pure */
export const face2 = (x, y, q = 0) => { const i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, u = a * a * (3 - 2 * a), v = b * b * (3 - 2 * b), h = (m, n) => chance(i + m, j + n, q); return (mix(mix(h(0, 0), h(1, 0), u), mix(h(0, 1), h(1, 1), u), v)) * 2 - 1; };
/** how far the rock stands out toward the road at a place on the wall (m): buttresses, bulges, broken beds        pure */
export const relief = (s, y, q = 0) => 1.25 * wave(s / 21, q) + .95 * face2(s / 8.5, y / 5.5, q + 1) + .45 * face2(s / 3.3, y / 2.1, q + 2) + .38 * (((y / 2.3 + .7 * wave(s / 13, q + 3)) % 1 + 1) % 1 - .5);
/** how strongly a stretch holds at metre s, eased over e metres        pure */
export const held = (s, a, b, e = 14) => Math.min(ss(a - e, a, s), ss(b + e, b, s));

/** Leaves, gathered into one mesh. */
class Leaves {
  constructor() { this.p = []; this.n = []; this.c = []; }
  tri(a, b, c, n, col, k0 = 1, k1 = 1) { this.p.push(...a, ...b, ...c); for (let i = 0; i < 3; i++) this.n.push(...n); this.c.push(col.r * k0, col.g * k0, col.b * k0, col.r * k0, col.g * k0, col.b * k0, col.r * k1, col.g * k1, col.b * k1); }
  geometry() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); return g; }
}
const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], unit = (a) => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }, cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
/** a fern rooted at p on a face that looks along o (level): fronds that rise out of the wall and bow down */
function fern(L, p, o, size, r, cols, fine) {
  const t = [-o[2], 0, o[0]], n = fine ? 9 : 5, steps = fine ? 9 : 3; for (let k = 0; k < n; k++) {
    const a = (k + .5) / n * Math.PI * 1.25 - Math.PI * .125 + (r() - .5) * .3, len = size * (.7 + .5 * r()), d = unit([t[0] * Math.cos(a) + o[0] * (.55 + .5 * Math.sin(a)), .35 + .75 * Math.sin(a) * r(), t[2] * Math.cos(a) + o[2] * (.55 + .5 * Math.sin(a))]), s = unit(cross(d, [0, 1, 0])), c = cols[0].clone().lerp(cols[1], r()), up = unit(add([o[0] * .35, 1, o[2] * .35], d, .2));
    const at = (u) => add(add(p, d, len * u), [0, -1, 0], len * .85 * u * u), wide = (u) => len * (fine ? .21 : .24) * Math.sin(Math.min(1, u * .82 + .2) * Math.PI) ** .8; let q = at(0);
    for (let i = 1; i <= steps; i++) { const u = i / steps, m = at(u), w = wide((i - .5) / steps); for (const e of [-1, 1]) { const tip = add(add(q, s, e * w), [d[0] * len * .10, -w * .32, d[2] * len * .10]); L.tri(q, fine ? add(q, [m[0] - q[0], m[1] - q[1], m[2] - q[2]], .80) : m, tip, up, c, .55 + .35 * u, 1.05); } q = m; }
  }
}
/** a round bush that holds on to the stone at p: a dark heart, leaves all round it, some of them in flower */
function cushion(L, p, o, size, r, cols, fine, bloom) {
  const t = [-o[2], 0, o[0]], lobes = fine ? 4 : 2, n = fine ? 46 : 24; for (let b = 0; b < lobes; b++) {
    const R = size * (b ? .55 + .25 * r() : 1), c = add(add(add(p, t, b ? (r() - .5) * size * 2.1 : 0), [0, 1, 0], b ? (r() - .6) * size : 0), o, R * .30), base = cols[0].clone().lerp(cols[1], .15 + .6 * r()), P = (u, w, k) => add(c, unit([t[0] * Math.cos(u) * Math.cos(w) + o[0] * Math.sin(u) * Math.cos(w), Math.sin(w), t[2] * Math.cos(u) * Math.cos(w) + o[2] * Math.sin(u) * Math.cos(w)]), k);
    for (let i = 0; i < 6; i++) for (let j = 0; j < 3; j++) { const u = i / 6 * Math.PI, v = (i + 1) / 6 * Math.PI, y0 = -1.35 + j * .9, y1 = y0 + .9, a = P(u, y0, R * .82), b1 = P(v, y0, R * .82), c1 = P(v, y1, R * .82), d = P(u, y1, R * .82), nn = unit(add(P((u + v) / 2, (y0 + y1) / 2, 1), c, -1)), k = .42 + .20 * j; L.tri(a, b1, c1, nn, base, k, k); L.tri(a, c1, d, nn, base, k, k); }
    for (let i = 0; i < n; i++) { const u = r() * Math.PI, w = Math.asin(-.75 + 1.72 * r()), q = P(u, w, R * (.80 + .16 * r())), nn = unit(add(q, c, -1)), s = unit(cross(nn, [.2, 1, .1])), e = cross(s, nn), g = R * (fine ? .20 : .29) * (.7 + .6 * r()), z = (r() - .5) * 2.6, dx = add([s[0] * Math.cos(z), s[1] * Math.cos(z), s[2] * Math.cos(z)], e, Math.sin(z)), dy = cross(nn, dx), tip = add(add(q, dx, g), nn, g * .35), root = add(q, dx, -g), flower = bloom && r() < .62, col = flower ? bloom.clone().multiplyScalar(.8 + .5 * r()) : base; L.tri(root, add(q, dy, g * .55), tip, nn, col, flower ? .9 : .62, 1.15 + .25 * Math.sin(w)); L.tri(root, tip, add(q, dy, -g * .55), nn, col, flower ? .9 : .62, 1.15 + .25 * Math.sin(w)); }
  }
}
/** strands that hang from p, leaf under leaf */
function vine(L, p, o, long, r, cols, fine) {
  const t = [-o[2], 0, o[0]], n = fine ? 5 : 3; for (let k = 0; k < n; k++) {
    const x = (k - (n - 1) / 2) * .34 + (r() - .5) * .2, len = long * (.45 + .6 * r()), m = Math.max(3, Math.round(len / (fine ? .17 : .5))), c = cols[0].clone().lerp(cols[1], r() * .8), b = add(add(p, t, x), o, .10 + .14 * r());
    for (let i = 0; i < m; i++) { const y = -len * i / m, w = (fine ? .11 : .24) * (1 - .4 * i / m), e = i % 2 ? 1 : -1, q = add(b, [o[0] * .06 * Math.sin(i), y, o[2] * .06 * Math.sin(i)]), a = add(q, t, e * w), z = add(add(q, t, e * w * .55), [o[0] * w * .5, -w * (fine ? 1.5 : 2.4), o[2] * w * .5]); L.tri(q, a, z, unit([o[0], .55, o[2]]), c, .7 + .3 * r(), 1); }
  }
}
/** broad leaves on stalks, each as long as a forearm */
function broad(L, p, o, size, r, cols, fine) {
  const t = [-o[2], 0, o[0]], n = fine ? 7 : 4; for (let k = 0; k < n; k++) {
    const a = (k + .5) / n * Math.PI, d = unit([t[0] * Math.cos(a) + o[0] * .8, .35 + .5 * r(), t[2] * Math.cos(a) + o[2] * .8]), h = add(p, d, size * (.35 + .4 * r())), f = unit([d[0], -.55 - .4 * r(), d[2]]), s = unit(cross(f, [0, 1, 0])), l = size * (.5 + .35 * r()), w = l * .36, c = cols[1].clone().lerp(cols[0], .6 + r() * .4), up = unit(cross(s, f)), N = up[1] < 0 ? [-up[0], -up[1], -up[2]] : up, tip = add(h, f, l), m = add(h, f, l * .32);
    for (const e of [-1, 1]) { const q = add(m, s, e * w), b = add(add(h, f, -l * .12), s, e * w * .55); L.tri(h, m, b, N, c, .8, .95); L.tri(b, m, q, N, c, .95, .85); L.tri(m, tip, q, N, c, .85, 1.05); }
    if (fine) L.tri(p, add(p, [0, .03, 0]), h, N, cols[0], .6, .7);
  }
}

/** a rosette of stiff leaves on the bare stone, a red flower spike in its heart */
function bromeliad(L, p, o, size, r, cols, fine) {
  const t = [-o[2], 0, o[0]], n = fine ? 13 : 7, red = new THREE.Color('#b3261c'), pale = cols[1].clone().lerp(new THREE.Color('#9aa04a'), .5), h = add(p, o, .08); for (let k = 0; k < n; k++) {
    const a = k * 2.4, d = unit([t[0] * Math.cos(a) + o[0] * .7, .55 + .6 * Math.sin(a), t[2] * Math.cos(a) + o[2] * .7]), s = unit(cross(d, [0, 1, 0])), w = size * .085, m = add(h, d, size * .55), tip = add(add(h, d, size), [0, -1, 0], size * .22), N = unit([o[0] * .4, 1, o[2] * .4]); L.tri(add(h, s, -w), add(h, s, w), add(m, s, w * .8), N, pale, .55, .9); L.tri(add(h, s, -w), add(m, s, w * .8), add(m, s, -w * .8), N, pale, .55, .9); L.tri(add(m, s, -w * .8), add(m, s, w * .8), tip, N, pale, .9, 1.1);
  }
  const up = unit([o[0] * .6, 1, o[2] * .6]); for (let k = 0; k < (fine ? 5 : 2); k++) { const b = add(h, up, size * (.25 + .16 * k)), w = size * (.13 - .018 * k), a = k * 2.1, s = [Math.cos(a), .3, Math.sin(a)]; L.tri(add(b, s, -w), add(b, s, w), add(b, up, size * .30), unit(add(o, up, .5)), red, .8, 1.1); }
}

/** a tuft of long grass on the lip of the ledge: blades that lean out over the air */
function tuft(L, p, o, size, r, cols, fine) {
  const t = [-o[2], 0, o[0]], n = fine ? 15 : 5, c0 = cols[0].clone().lerp(cols[1], .25 + .35 * r()); for (let k = 0; k < n; k++) {
    const a = (r() - .5) * 2.6, len = size * (.6 + .6 * r()), d = [t[0] * Math.sin(a) + o[0] * (.25 + .5 * r()), 0, t[2] * Math.sin(a) + o[2] * (.25 + .5 * r())], w = size * (fine ? .028 : .07), b = add(p, t, (r() - .5) * size * 1.5), s = [t[0] * w, 0, t[2] * w], m = [b[0] + d[0] * len * .35, b[1] + len * .62, b[2] + d[2] * len * .35], e = [b[0] + d[0] * len * .95, b[1] + len * (.55 + .3 * r()), b[2] + d[2] * len * .95], c = c0.clone().lerp(cols[0], .5 * r()), N = unit([o[0] * .3, 1, o[2] * .3]);
    L.tri(add(b, s, -1), add(b, s), add(m, s, .8), N, c, .5, .85); L.tri(add(b, s, -1), add(m, s, .8), add(m, s, -.8), N, c, .5, .85); L.tri(add(m, s, -.8), add(m, s, .8), e, N, c, .85, 1.1);
  }
}

/** for a renderer without a stone skin of its own (the phones' plain world): beds, dark water stains and cushions of moss, painted from the place itself */
const plainStone = (m) => { m.customProgramCacheKey = () => 'ledge-plain-stone'; m.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec3 vLw;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvLw = (modelMatrix * vec4(position, 1.)).xyz;');
  s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying vec3 vLw;\n${HASH_GLSL}`).replace(anchor('#include <color_fragment>'), `#include <color_fragment>
    { vec3 fn = abs(cross(dFdx(vLw), dFdy(vLw))); float al = mix(vLw.x, vLw.z, smoothstep(.42, .58, fn.x / max(fn.x + fn.z, 1e-9))), y = vLw.y, w = vn2(vec2(al / 6., y / 5.)) * 1.4, bed = vn2(vec2(al / 7., y * 1.1 + w * 2.)), run = vn2(vec2(al * .9, y / 14.)), cr = vn2(vec2(al * 2.6, y * 3.1)), ms = vn2(vec2(al / 2.1, y / 1.7)) * .6 + vn2(vec2(al * 1.7, y * 1.9)) * .4; float k = smoothstep(.46, .60, ms + (vn2(vec2(al / 13., y / 9.)) - .5) * .5);
      float l = dot(diffuseColor.rgb, vec3(.3, .59, .11)); vec3 st = mix(diffuseColor.rgb, vec3(l), .45) * (.42 + .75 * bed) * (.70 + .5 * cr) * mix(1., .5, smoothstep(.55, .75, run)); diffuseColor.rgb = mix(st, vec3(.036, .066, .017) * (.55 + 1.3 * cr) * (.7 + l * 2.), k * .85); }`); }; };

export class LedgeRock {
  constructor(parent, cfg, { frameAt, heightAt, end, low = false, gain = 1 }) {
    this.cfg = { footM: 4.3, edgeM: 3.9, maxM: 13, deepM: 26, plants: 1, seed: 0, color: '#3b3f38', color2: '#5a5d50', green: ['#2c4a18', '#6f8f34'], ...cfg }; Object.assign(this, { frameAt, heightAt, end, low }); this.group = new THREE.Group(); this.group.name = 'Ledge rock'; parent.add(this.group);
    this.rock = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .8, metalness: 0 }); this.leaf = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .62, metalness: 0, side: THREE.DoubleSide, forceSinglePass: true }); this.rock.color.setScalar(gain); this.leaf.color.setScalar(gain); if (gain > 1) { this.leaf.color.multiplyScalar(.6); plainStone(this.rock); }
    this.step = low ? 4 : 2; this.pieces = new Map(); this.count = Math.ceil(end / PIECE); this.mid = Array.from({ length: this.count }, (_, k) => { const f = frameAt(Math.min(end, (k + .5) * PIECE)); return [f.x, f.z]; }); this.C = [new THREE.Color(this.cfg.color), new THREE.Color(this.cfg.color2)]; this.G = this.cfg.green.map((c) => new THREE.Color(c));
  }
  _on(s) { const q = this.cfg; let k = 0; for (const [a, b] of q.spans) k = Math.max(k, Math.min(ss(a, a + 16, s), ss(b, b - 16, s))); for (const [a, b] of q.gaps || []) k = Math.min(k, 1 - held(s, a, b, 16)); return k; }      // (0–1: it dies away toward a gap)
  _max(s) { let m = this.cfg.maxM; for (const [a, b, v] of this.cfg.tall || []) m = Math.max(m, mix(this.cfg.maxM, v, held(s, a, b, 40))); return m; }
  /** what the rock is like at metre s: between one chapter and the next */
  _chapter(s) {
    const D = { tint: '#ffffff', grow: 0, plants: 1, vines: .22, red: 0 }, L = this.cfg.chapters; if (!L?.length) return this._plain ||= { ...D, tint: new THREE.Color(D.tint) }; let i = 0; while (i + 1 < L.length && s >= L[i + 1][0]) i++; const a = { ...D, ...L[Math.max(0, i - 1)][1] }, b = { ...D, ...L[i][1] }, t = i ? ss(0, 300, s - L[i][0]) : 1, o = {};
    for (const k of ['grow', 'plants', 'vines', 'red']) o[k] = mix(a[k], b[k], t); o.tint = new THREE.Color(a.tint).lerp(new THREE.Color(b.tint), t); return o;
  }
  _foot(s) { const q = this.cfg; let f = q.footM; for (const [a, b, v] of q.bays || []) f = Math.max(f, mix(q.footM, v, held(s, a, b, 9))); return f; }
  /** what the land does beside metre s on one side: how high it stands (or how deep it lies) over the road */
  _land(s, sd) {
    const q = this.cfg, a = this.frameAt(Math.max(0, s - 6)), b = this.frameAt(Math.min(this.end, s + 6)), m = Math.hypot(a.fx + b.fx, a.fz + b.fz) || 1, f = { ...this.frameAt(s), fx: (a.fx + b.fx) / m, fz: (a.fz + b.fz) / m }, at = (l) => [f.x - f.fz * sd * l, f.z + f.fx * sd * l], turn = (a.fx * b.fz - a.fz * b.fx) * sd, room = turn > .02 ? Math.max(q.footM + 2, 12 / Math.asin(Math.min(1, turn)) * .82) : 99, h = (l) => this.heightAt(...at(Math.min(l, room))) - f.y;
    const foot = this._foot(s); return { s, f, at, room, h, foot, rise: Math.max(h(foot + 5), h(foot + 8)), fall: Math.min(h(q.edgeM + 7), h(q.edgeM + 11)) };
  }
  /** one side's columns: each a line of [along the road's side, height, how it is painted] from the road up (or down) */
  *_side(s0, s1, sd) {
    const q = this.cfg, st = this.step, W = [], pad = 3, n = Math.round((s1 - s0) / st); for (let i = -pad; i <= n + pad; i++) { const s = Math.max(.5, Math.min(this.end - .5, s0 + i * st)); W.push(this._land(s, sd)); if (i % 12 === 0) yield; }
    const even = (k) => W.map((_, i) => { let t = 0, c = 0; for (let j = Math.max(0, i - 2); j <= Math.min(W.length - 1, i + 2); j++) { t += W[j][k]; c++; } return t / c; }), up = even('rise'), dn = even('fall'), near = (H, i, r = 3) => { let m = 1e9; for (let j = Math.max(0, i - r); j <= Math.min(W.length - 1, i + r); j++) m = Math.min(m, H(j)); return m; };
    const wallH = (i) => up[i] * this._on(W[i].s), deepH = (i) => -dn[i] * this._on(W[i].s) * (q.level || []).reduce((k, [a, b]) => Math.min(k, 1 - held(W[i].s, a, b, 14)), 1), out = { wall: [], drop: [] }, J = this.low ? 7 : 13;
    for (let i = 1; i < W.length - 1; i++) {
      const w = W[i], { s, h, room } = w, H0 = wallH(i), seed = q.seed + (sd > 0 ? 50 : 0), roof = (q.roofs || []).map((r) => ({ ...r, k: held(s, r.fromM, r.toM, 16) })).find((r) => r.k > 0);
      if (H0 > (q.minM ?? 1.3)) {
        const H = Math.min(H0 * (.8 + .2 * near(wallH, i) / Math.max(.1, H0)), this._max(s)), P = [], bend = Math.min(1, (room - w.foot) / 6), R = roof && roof.k * ss(1, 1.3, H / roof.highM), N = R ? J + 9 : J; P.push([Math.min(room, w.foot - 1.15), -.14, .8], [Math.min(room, w.foot - .5), .10, .8]); let l0 = w.foot;
        for (let j = 0; j <= N; j++) {
          const t = j / N, y = .22 + (H - .22) * t; while (l0 < w.foot + 15 && h(l0) < y) l0 += .7;      // (where the land itself has this height)
          let l = w.foot + .5 + .20 * Math.max(0, y) - relief(s, y, seed) * ss(-.2, 2.8, y) * bend * .75; if (y < 5) l = Math.max(l, w.foot - .35); l = Math.max(Math.min(l, Math.max(w.foot - .2, l0 - .35)), w.foot - 1.2);
          if (R) { const hi = roof.highM, a = ss(hi * .42, hi * .96, y), b = Math.max(0, y - hi), over = mix(w.foot + .4, -roof.outM, a) + b * .55 + .35 * relief(s, y, seed + 9) * a; l = mix(l, y > hi ? Math.min(l, over) : over, R * ss(hi * .3, hi * .5, y)); }
          P.push([Math.min(l, room), y, 1 - .35 * ss(1.4, -.2, y)]);
        }
        const [lt, yt] = P[N + 2]; for (const [d, k] of [[1.3, .6], [2.8, .35], [4.8, 0]]) { const l = Math.min(room, lt + d), g = h(l); P.push([l, k ? Math.max(g + .15, yt + .25 * d - .3) : g - .7, .8]); } out.wall.push({ ...w, i, P, H });
      } else out.wall.push(null);
      const D0 = deepH(i); if (D0 > 2.6) {
        const D = Math.min(q.deepM, D0 * 1.5) * (.6 + .4 * near(deepH, i) / D0), P = [[q.edgeM - .55, -.42, .9]], N = J - 2; let l0 = q.edgeM; for (let j = 0; j <= N; j++) { const y = -.75 - (D - .75) * (j / N) ** 1.25; while (l0 < q.edgeM + 16 && h(l0) > y) l0 += .7; let l = q.edgeM + .1 + .24 * -y + relief(s, y, seed + 20) * ss(-.6, -4, y) * 1.15; l = Math.max(l, l0 + .3 + 1.1 * ss(-1.5, -7, y) * (1 - ss(.70, 1, j / N))); P.push([Math.min(room, l), y, 1 - .25 * (j / N)]); }
        P.push([Math.max(q.edgeM, P.at(-1)[0] - 1.6), -D - 6, .9]); out.drop.push({ ...w, i, P, H: -D });
      } else out.drop.push(null);
      if (i % 5 === 0) yield;
    }
    return out;
  }
  *_make(k) {
    const s0 = k * PIECE, s1 = Math.min(this.end, s0 + PIECE), c = new THREE.Color(), q = this.cfg, pos = [], col = [], grow = [], idx = [], roots = [];
    for (const sd of [-1, 1]) {
      const it = this._side(s0, s1, sd); let r = it.next(); while (!r.done) { yield; r = it.next(); }
      for (const kind of ['wall', 'drop']) {
        const cols = r.value[kind], n = cols.length; let was = null;
        cols.forEach((w, i) => {
          if (!w) { was = null; return; } const b = pos.length / 3, ch = this._chapter(w.s);
          w.P.forEach(([l, y, t]) => { const [x, z] = w.at(l); pos.push(x, w.f.y + y, z); const tone = (.78 + .22 * face2(w.s / 5, y / 3, q.seed + 5)) * t, moss = ss(-.05, .5, face2(w.s / 7, y / 6, q.seed + 6) + (kind === 'drop' ? .1 : .05)); c.copy(this.C[0]).lerp(this.C[1], .5 + .5 * face2(w.s / 11, y / 9, q.seed + 7)).multiplyScalar(tone).multiply(kind === 'drop' ? new THREE.Color(.80, .82, .77).lerp(ch.tint, 1 - ss(-.5, -7, y)) : ch.tint).lerp(this.G[0], Math.max(0, Math.min(1, moss + ch.grow * 2)) * .6); col.push(c.r, c.g, c.b); const u = kind === 'drop' ? ss(-.5, -7, y) : 0; grow.push(ch.grow * (1 - u), mix(ch.tint.r, .80, u), mix(ch.tint.g, .82, u), mix(ch.tint.b, .77, u)); });      // (deep down it takes the mountain's own colour, so its foot cannot be told from the slope)
          if (was && was.n === w.P.length) for (let j = 0; j + 1 < w.P.length; j++) { const a = was.b + j, d = b + j; if ((sd > 0) === (kind === 'wall')) idx.push(a, a + 1, d, d, a + 1, d + 1); else idx.push(a, d, a + 1, d, d + 1, a + 1); }
          else if (was) { const m = w.P.length - 1, o = was.n - 1; for (let j = 0; j < Math.max(m, o); j++) { const a = was.b + Math.min(o, Math.round(j * o / Math.max(m, o))), a1 = was.b + Math.round((j + 1) * o / Math.max(m, o)), d = b + Math.round(j * m / Math.max(m, o)), d1 = b + Math.round((j + 1) * m / Math.max(m, o)); if ((sd > 0) === (kind === 'wall')) idx.push(a, a1, d, d, a1, d1); else idx.push(a, d, a1, d, d1, a1); } }
          if (w.s >= s0 && w.s < s1 && i > 1 && i < n - 1) roots.push([w, sd, kind]); was = { b, n: w.P.length };
        });
      }
    }
    yield; if (!idx.length) return { k, group: null };
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setAttribute('aLedge', new THREE.Float32BufferAttribute(grow, 4)); g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere();
    const m = new THREE.Mesh(g, this.rock), group = new THREE.Group(); m.name = 'Ledge rock face'; m.castShadow = m.receiveShadow = true; m.userData.bake = false; m.userData.engS = 1; group.add(m); return { k, group, rock: m, roots, leaves: [null, null] };
  }
  /** its plants, close up or plain */
  *_grow(piece, fine) {
    const L = new Leaves(), q = this.cfg, bare = (s) => (q.bare || []).some(([a, b]) => s > a && s < b); let n = 0;
    for (const [w, sd, kind] of piece.roots) {
      let z = (Math.imul(Math.round(w.s * 10), 2654435761) ^ (sd > 0 ? 77 : 13) ^ (kind === 'wall' ? 5 : 9)) >>> 0; const r = () => ((z = (Math.imul(z, 1664525) + 1013904223) >>> 0) / 4294967296), N = w.P.length, high = Math.abs(w.H), ch = this._chapter(w.s), many = q.plants * ch.plants * this.step / 2 * Math.min(10, high) * (kind === 'wall' ? .80 : .50); if (bare(w.s)) continue;
      if (q.lip) for (let a = 0; a < Math.floor(q.lip * ch.plants * this.step + r()); a++) { const l = kind === 'drop' ? q.edgeM - .72 + .45 * r() : w.foot - .75 + .5 * r(), [x, zz] = w.at(l), dir = kind === 'wall' ? -sd : sd, o = [-w.f.fz * dir, 0, w.f.fx * dir], t = (r() - .5) * this.step, p = [x + w.f.fx * t, w.f.y + (kind === 'drop' ? -.30 : -.02), zz + w.f.fz * t], pick = r(); if (pick < .74) tuft(L, p, o, .20 + .30 * r() * r() + .06, r, this.G, fine); else fern(L, p, o, .30 + .3 * r(), r, this.G, fine); }
      for (let a = 0; a < Math.floor(many + r()); a++) {
        const u = (kind === 'wall' ? 1.9 + r() ** .9 * (N - 5.2) : .6 + r() ** 1.7 * (N - 3.5)), j = Math.floor(u), f = u - j, A = w.P[j], B = w.P[Math.min(N - 1, j + 1)], l = mix(A[0], B[0], f), y = mix(A[1], B[1], f); if (kind === 'wall' && (y < .35 || (l < 2.6 && y < 7))) { r(); r(); continue; }
        if (face2(w.s / 7, y / 6, q.seed + 6) + (r() - .5) * 1.1 < -.30 - ch.grow * 2) { r(); continue; } const [x, zz] = w.at(l + (kind === 'wall' ? .05 : -.05)), dir = kind === 'wall' ? -sd : sd, o = [-w.f.fz * dir, 0, w.f.fx * dir], p = [x, w.f.y + y, zz], under = B[0] < A[0] - .1 && kind === 'wall', pick = r();
        if (under && q.hang === 0) continue; if (q.cushions) { cushion(L, p, o, .34 + .50 * r() * r(), r, this.G, fine, r() < ch.red ? (this._bloom ||= new THREE.Color(q.cushions)) : null); continue; } if (!under && ch.red > 0 && r() < ch.red * .4) bromeliad(L, p, o, .42 + .3 * r(), r, this.G, fine); else if (under || pick < ch.vines) vine(L, p, o, (under ? 1.2 : 2.2) * (.6 + .8 * r()), r, this.G, fine); else if (pick < .82) fern(L, p, o, .95 + 1.05 * r() * r(), r, this.G, fine); else broad(L, p, o, .38 + .34 * r(), r, this.G, fine);
      }
      if (++n % (fine ? 4 : 14) === 0) yield;
    }
    if (!L.p.length) return null; const m = new THREE.Mesh(L.geometry(), this.leaf); m.geometry.computeBoundingSphere(); m.name = 'Ledge rock plants'; m.receiveShadow = true; m.castShadow = false; m.userData.bake = false; m.userData.engS = 1; piece.group.add(m); return m;
  }
  *_work(jobs) { for (const [k, what] of jobs) { let p = this.pieces.get(k); if (!p) { p = yield* this._make(k); if (this.gone) { p.rock?.geometry.dispose(); return; } this.pieces.set(k, p); if (p.group) this.group.add(p.group); } if (p.group && what >= 0 && !p.leaves[what]) { p.leaves[what] = (yield* this._grow(p, what === 0)) || { visible: false }; } yield; } }
  tick(dt, camera) {
    const c = camera?.position; if (!c) return; const far = this.low ? 420 : 820, D = this.mid.map(([x, z]) => Math.hypot(x - c.x, z - c.z) - PIECE / 2), NEAR = this.low ? -1e9 : 46; let first = 1e9; const need = [];
    for (let k = 0; k < this.count; k++) {
      const d = D[k], p = this.pieces.get(k); if (d > far + 260) { if (p) { this._drop(p); this.pieces.delete(k); } continue; } if (d > far) { if (p?.group) p.group.visible = false; continue; }
      if (p?.group) { p.group.visible = true; const fine = d < NEAR && p.leaves[0]; if (p.leaves[0]) p.leaves[0].visible = !!fine; if (p.leaves[1]) p.leaves[1].visible = !fine && d < far * .62; p.rock.castShadow = d < 150; }
      const want = d < NEAR + 50 ? 0 : 1; if (!p || (p.group && (!p.leaves[1] || (want === 0 && NEAR > 0 && !p.leaves[0])))) { need.push([d, k, !p || !p.leaves?.[1] ? 1 : 0]); first = Math.min(first, p ? 1e9 : d); } else if (p.group && p.leaves[0]?.geometry && d > 260) { p.leaves[0].geometry.dispose(); p.leaves[0].removeFromParent(); p.leaves[0] = null; }
    }
    if (!need.length && !this.job) return; if (!this.job) { need.sort((a, b) => a[0] - b[0]); const [, k, what] = need[0]; this.job = this._work([[k, what]]); }
    const t0 = performance.now(), bald = this.count && NEAR > 0 && need.some((q) => q[0] < 12 && q[2] === 0), room = first < 230 || bald ? 60 : 3; while (performance.now() - t0 < room) { if (this.job.next().done) { this.job = null; break; } }
    this.busy = need.length;
  }
  _drop(p) { if (!p.group) return; p.rock.geometry.dispose(); for (const m of p.leaves) m?.geometry?.dispose(); p.group.removeFromParent(); }
  dispose() { this.gone = true; for (const p of this.pieces.values()) this._drop(p); this.pieces.clear(); this.rock.dispose(); this.leaf.dispose(); this.group.removeFromParent(); }
}
