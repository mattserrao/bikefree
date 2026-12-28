// A procession on the road at dusk: people walk in two files with candles, dressed for a feast, and draw apart to the pavements as a rider comes near. [guanajuato, 28 Dec 2026]
//
//   scene "procession": [{ "fromM", "toM": the stretch they fill, "count": 60, "speed": .55 (m/s, the way the rider goes), "lat": [2.7, 3.5] their files, m from the road's middle, "side": [4.6, 5.6] where they stand aside, "partM": [78, 34] they begin to and have stepped aside so far ahead of him,
//                          "tops", "bottoms": colours, "sleeves": .8, "candle": "#ffc470", "roadYM": .02, "sideYM": .16, "k": 1 }]
//   const P = new Procession(parent, list, { frameAt, index, dist, uTime, quality, dusk })      P.tick(dt, camera) · P.dispose()      asideAt(ahead, from, to) pure
// The files keep the middle 5 m of the road free at all times, so a bunch ahead of the rider finds the way open too. Their candles burn by day as well, brighter in the evening. Two draws: the people (life/figures/people.js) and their candles. Drawn only near the stretch.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Crowd, CLIP, clipRate, randomLook } from './figures/people.js';

const ease = (t) => { const k = Math.max(0, Math.min(1, t)); return k * k * (3 - 2 * k); };
/** how far (0–1) someone has stepped aside who is `ahead` m in front of the rider: all the way from `to` m on, and still while he passes        pure */
export const asideAt = (ahead, from = 78, to = 34) => (ahead < -26 ? 1 - ease((-26 - ahead) / 30) : ease((from - ahead) / Math.max(1, from - to)));
const FLAME_V = '#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute float aP; uniform float uH, uT, uB; varying float vA; void main(){ vec4 v = viewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * v; float px = .20 * uH / max(1., -v.z); gl_PointSize = clamp(px * (1. + .12 * sin(uT * 9. + aP * 40.)), 2.5, 64.); vA = uB * smoothstep(1.2, 3.5, -v.z);\n#include <logdepthbuf_vertex>\n}';
const FLAME_F = '#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform vec3 uC; varying float vA; void main(){\n#include <logdepthbuf_fragment>\nvec2 q = gl_PointCoord - .5; float r = length(q * vec2(1.25, .85)) * 2.; float a = (1.5 * (1. - smoothstep(.05, .26, r)) + .34 * (1. - smoothstep(0., 1., r))) * vA; if (a < .006) discard; gl_FragColor = vec4(mix(uC, vec3(1., .93, .76), 1. - smoothstep(.0, .3, r)) * 1.5, min(1., a));\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}';

export class Procession {
  constructor(parent, list, { frameAt, index, dist, uTime, quality = 'balanced', dusk = null }) {
    this.o = { frameAt, index, dist, dusk }; this.group = new THREE.Group(); this.group.name = 'Procession'; parent.add(this.group); const low = quality === 'low'; this.at = null; this.t = 0; this.near = { value: new THREE.Vector4(0, 0, 0, 170) };
    this.sets = list.map((c, i) => { const R = randomSequence(1741 + i * 53), n = Math.round((c.count || 60) * (low ? .55 : 1)), L = c.toM - c.fromM, P = [], pick = (a) => (a?.length ? new THREE.Color(a[Math.floor(R() * a.length)]) : null);
      for (let k = 0; k < n; k++) { const look = randomLook(R, { kids: .14, packs: 0, caps: .0, sleeves: c.sleeves ?? .8, skirts: .5, longHair: .4 }), top = pick(c.tops), low_ = pick(c.bottoms), l = c.lat || [2.7, 3.5], s = c.side || [4.6, 5.6]; if (top) look.shirt = top; if (low_) look.pants = low_; P.push({ m0: L * (k + R() * .7) / n, side: k % 2 ? 1 : -1, lat: l[0] + (l[1] - l[0]) * R(), out: s[0] + (s[1] - s[0]) * R(), v: .92 + .16 * R(), phase: R(), look, h: 1.16 + .1 * R(), k: 0 }); }
      return { c, P, L }; });
    const N = Math.max(...this.sets.map((q) => q.P.length));
    this.crowd = new Crowd(this.group, { uTime, name: 'Procession', capacity: N, nearM: low ? 10 : 24, farM: 80, nearCapacity: N, shadows: !low, cloth: !low, card: { near: this.near, ease: { value: new THREE.Vector2(-2, -1) } } });
    const g = this.g = new THREE.BufferGeometry(); this.pos = new Float32Array(N * 3); g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3)); g.setAttribute('aP', new THREE.BufferAttribute(Float32Array.from({ length: N }, (_, i) => (i * .618) % 1), 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e9);
    this.m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uH: { value: 900 }, uT: { value: 0 }, uB: { value: 1 }, uC: { value: new THREE.Color(list[0].candle || '#ffb45a') } }, vertexShader: FLAME_V, fragmentShader: FLAME_F }); this.p = new THREE.Points(g, this.m); this.p.name = 'Candles in their hands'; this.p.frustumCulled = false; this.group.add(this.p);
  }
  tick(dt, camera) {
    const c = camera?.position || camera; if (!c) return; const hit = this.o.index.nearest(c.x, c.z, 60); if (!hit) return; const s = this.o.dist[hit.i] + 5, was = this.at ?? s; this.at = Math.abs(s - was) > 40 ? s : was + (s - was) * (1 - Math.exp(-dt * 6)); const at = this.at; this.t += Math.min(.1, dt || 0);
    const q = this.sets.find((q) => at > q.c.fromM - 210 && at < q.c.toM + 60); if (!q) { if (this.group.visible) { this.crowd.begin(c); this.crowd.end(); this.group.visible = false; } return; }
    this.group.visible = true; this.near.value.set(c.x, c.y, c.z, 170); this.crowd.begin(c); let i = 0; const [pa, pb] = q.c.partM || [78, 34], v = q.c.speed ?? .55, clip = CLIP.walk;
    for (const p of q.P) {
      const go = this.t * v * p.v + p.m0, m = q.c.fromM + go % q.L, want = asideAt(m - at, pa, pb); p.k += (want - p.k) * Math.min(1, dt * 2.2 + (Math.abs(want - p.k) > .97 && m - at < 5 ? 1 : 0)); const f = this.o.frameAt(m), out = (p.lat + (p.out - p.lat) * p.k) * p.side, x = f.x - f.fz * out, z = f.z + f.fx * out, y = f.y + (q.c.roadYM ?? .02) + ((q.c.sideYM ?? .16) - (q.c.roadYM ?? .02)) * ease((Math.abs(out) - 3.9) / .5);
      const yaw = Math.atan2(f.fx, f.fz) + p.side * .5 * Math.max(0, want - p.k) * -1; this.crowd.add(p.look, x, y, z, yaw, clip, p.phase, clipRate(clip) * .62 * v / .55);
      const h = p.h * (p.look.h || 1) * .94, a = .34; this.pos[i * 3] = x + f.fx * a - f.fz * .1; this.pos[i * 3 + 1] = y + h; this.pos[i * 3 + 2] = z + f.fz * a + f.fx * .1; i++;
    }
    this.crowd.end(); this.g.setDrawRange(0, i); this.g.attributes.position.needsUpdate = true; const D = this.o.dusk?.(); this.m.uniforms.uB.value = (q.c.k ?? 1) * (.5 + .5 * (D ?? 1)); this.m.uniforms.uT.value = this.t;
    if (camera?.projectionMatrix && globalThis.innerHeight) this.m.uniforms.uH.value = globalThis.innerHeight * camera.projectionMatrix.elements[5] / 2;
  }
  dispose() { this.crowd.dispose(); this.g.dispose(); this.m.dispose(); this.group.removeFromParent(); }
}
