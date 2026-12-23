// Toolbox structures: a garden railway and animals clipped from fir, for the winter glasshouse. [pittsburgh showcase, second polish, 22 Dec 2026] (owner: "Phipps extras")
//
// A small steam train, lit, goes round and round a loop on timber trestles through the planting beside the way, past a village of little lit houses; where the line meets a glass wall it goes through a hill.
// The animals stand in the snow and in the winter room; some of them skate. The models are a street kit's (tools/pghoakland/magic_kit.py), all in one draw; the trestle is the house's own iron-and-timber mesh.
//   scene, in a glasshouse: "railway": { "loop": [u0, u1, v0, v1], "r": m, "upM": over the floor, "speed": m/s, "trains": n, "dir": 1 | -1, "tunnels": [[u, v]], "village": [[u, v, asset, [du, dv] the way it faces]] }
//                           "animals": [{ asset, atM, off (m right of the way, left < 0), turn?, scale?, scheme? }]
//   const R = gardenRailway(spec, y)      pure: R.near(u, v) how far a spot is from the line · R.at(m) → { u, v, tu, tv } · R.length
import * as THREE from '../../../../vendor/three.js';

export const SCHEME = { tp_bear: 'ice', tp_skater: 'ice', tp_fox: 'fox', tp_fox2: 'fox', tp_owl: 'gold', tp_deer: 'warm', tp_doe: 'warm' };
/** The line: a rectangle with round corners. */
export function gardenRailway({ loop: [u0, u1, v0, v1], r = 6 }) {
  const W = u1 - u0 - 2 * r, H = v1 - v0 - 2 * r, Q = Math.PI * r / 2, L = 2 * (W + H) + 4 * Q, cu = (u0 + u1) / 2, cv = (v0 + v1) / 2, hu = (u1 - u0) / 2, hv = (v1 - v0) / 2;
  const legs = [[W, u0 + r, v1, 1, 0], [H, u1, v1 - r, 0, -1], [W, u1 - r, v0, -1, 0], [H, u0, v0 + r, 0, 1]];
  const at = (m, o = {}) => { let q = ((m % L) + L) % L; for (const [l, a, b, x, y] of legs) { if (q < l) { o.u = a + x * q; o.v = b + y * q; o.tu = x; o.tv = y; return o; } q -= l; if (q < Q) { const t = q / r, c = Math.cos(t), s = Math.sin(t), px = y, py = -x; o.u = a + x * l + x * s * r + px * (1 - c) * r; o.v = b + y * l + y * s * r + py * (1 - c) * r; o.tu = x * c + px * s; o.tv = y * c + py * s; return o; } q -= Q; } return at(0, o); };
  const near = (u, v) => { const x = Math.abs(u - cu) - hu + r, y = Math.abs(v - cv) - hv + r; return Math.abs(Math.hypot(Math.max(x, 0), Math.max(y, 0)) + Math.min(Math.max(x, y), 0) - r); };
  return { length: L, at, near };
}

/** Trestle, rails, bulbs along them. B: the iron's builder (bar, lathe, color) · P(u, v, y) · ground(u, v) · skip(u, v): no bents there */
export function layTrack(B, R, { P, y, ground, strings, k: K = 1, skip = () => false }) {
  const n = Math.round(R.length / .84), pt = (m, o, h) => { const q = R.at(m); o *= K; return P(q.u - q.tv * o, q.v + q.tu * o, h); }, st = R.length / n; let bulbs = [[], []];
  for (let k = 0; k < n; k++) {
    const a = k * st, b = a + st; B.color('#aeb6be'); for (const o of [-.27, .27]) B.bar(pt(a, o, y - .02), pt(b, o, y - .02), .035, .06); B.color('#6a4a30'); for (const o of [-.3, .3]) B.bar(pt(a, o, y - .2), pt(b, o, y - .2), .1, .18);
    B.color('#8a6a48'); for (const e of [0, .5]) B.bar(pt(a + e * st, -.48, y - .08), pt(a + e * st, .48, y - .08), .13, .06);
    const q = R.at(a); for (const [j, o] of [[0, -.52], [1, .52]]) { const p = pt(a, o, y - .16); bulbs[j].push([p.x, p.y, p.z]); }
    if (k % 3 || skip(q.u, q.v)) continue; const g = ground(q.u, q.v) - .15, h = y - .3 - g; if (h < .25) continue; B.color('#6a4a30'); B.bar(pt(a, -.58, y - .34), pt(a, .58, y - .34), .13, .13); for (const s of [-1, 1]) { B.bar(pt(a, s * .34, y - .36), pt(a, s * (.34 + h * .2), g), .1); if (h > .9) B.bar(pt(a, s * (.34 + h * .03), y - .5), pt(a, -s * (.34 + h * .16), g + h * .15), .05, .07); }
  }
  for (const l of bulbs) { l.push(l[0]); strings.push({ pts: l, every: .42, scheme: 'gold', size: .075, twinkle: .1 }); }
}

/** What moves: trains of cars on the line, a wisp of steam and a lamp ahead of each. */
export class GardenTrains {
  constructor(parent, kit, items, R, { F, y, k = 1, trains = 2, speed = 2.7, dir = 1, own }) {
    this.k = k;
    this.kit = kit; this.R = R; this.F = F; this.y = y; this.v = speed; this.dir = dir; this.n = trains; this.t = 0; this.items = items; this.o = {}; const N = trains * 13; this.N = N; this.pos = new Float32Array(N * 3); this.a = new Float32Array(N * 2);
    const g = own(new THREE.BufferGeometry()); g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('aS', new THREE.BufferAttribute(this.a, 2).setUsage(THREE.DynamicDrawUsage)); this.uPx = { value: 900 };
    const m = own(new THREE.ShaderMaterial({ uniforms: { uPx: this.uPx }, transparent: true, depthWrite: false, vertexShader: `#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute vec2 aS; uniform float uPx; varying float vA; void main() { vec4 q = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * q;\n#include <logdepthbuf_vertex>\nvA = aS.y * smoothstep(110., 70., -q.z); gl_PointSize = min(120., aS.x * uPx / max(.5, -q.z)); }`,
      fragmentShader: `#include <common>\n#include <logdepthbuf_pars_fragment>\nvarying float vA; void main() {\n#include <logdepthbuf_fragment>\nfloat r = length(gl_PointCoord - .5) * 2.; if (r > 1.) discard; float f = (1. - r) * (1. - r); gl_FragColor = vA > 1. ? vec4(vec3(1., .86, .6) * f * 1.2, f * .8) : vec4(vec3(.62, .60, .58), f * vA);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` }));
    this.steam = new THREE.Points(g, m); this.steam.name = 'Garden railway steam'; this.steam.frustumCulled = false; this.steam.renderOrder = 6; this.steam.userData.bake = false; parent.add(this.steam);
  }
  tick(dt, height, fov) {
    this.t += Math.min(.2, dt || 0); if (fov) this.uPx.value = height / (2 * Math.tan(fov * Math.PI / 360)); const { R, o, F } = this;
    const place = (m, lat, up, q) => { R.at(m, o); const k = this.dir; q.x = F.toXZ(o.u, o.v).x; q.z = F.toXZ(o.u, o.v).z; q.y = this.y + up; const e = F.toXZ(o.u + o.tu, o.v + o.tv); q.fx = (e.x - q.x) * k; q.fz = (e.z - q.z) * k; return q; }, tmp = this._q ||= {};
    for (const it of this.items) { const m = this.dir * (this.t * this.v + it.train * R.length / this.n - it.back); place(m, 0, 0, tmp); this.kit.move(it, tmp.x, tmp.y, tmp.z, Math.atan2(-tmp.fx, -tmp.fz) * 180 / Math.PI); }
    for (let k = 0, i = 0; k < this.n; k++) for (let j = 0; j < 13; j++, i++) {      // (a puff stays where the chimney was, and rises)
      const lamp = j === 12, age = lamp ? 0 : ((this.t * 1.6 + j) % 12) / 1.6, m = this.dir * ((this.t - age) * this.v + k * R.length / this.n + (lamp ? 1.15 : .82) * this.k); place(m, 0, lamp ? .98 * this.k : 1.35 * this.k + age * .42 * (1 - age * .04), tmp); this.pos[i * 3] = tmp.x + (lamp ? 0 : Math.sin(j * 2.4) * .06 * age); this.pos[i * 3 + 1] = tmp.y; this.pos[i * 3 + 2] = tmp.z + (lamp ? 0 : Math.cos(j * 2.4) * .06 * age); this.a[i * 2] = lamp ? 1.8 : .42 + age * .26; this.a[i * 2 + 1] = lamp ? 2 : .42 * Math.max(0, 1 - age / 7.5) * Math.min(1, age * 3);
    }
    const g = this.steam.geometry.attributes; g.position.needsUpdate = g.aS.needsUpdate = true;
  }
}
