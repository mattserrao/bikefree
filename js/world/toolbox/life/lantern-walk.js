// People out in the dark with lanterns in their hands: along the crest of a banked track, on their way beside the road, on the steps of a stand. They come after dusk, one light after the other ahead of the rider, and stay for the rest of the night. [monza, 28 Dec 2026]
//
//   scene "lanternWalk": { "colors": ["#ffb65c", …], "sizeM": .34, "look": randomLook's options, "groups": [
//       { "crest": 0: which bankedTrack, "fromM", "toM": metres of the lap, "everyM": 2.4, "wakeM": the ride's metre (laps counted on) from which its lamps come on ahead of him, "aheadM": how far ahead (170), "early": the share that is there from "earlyM" on (.1) }
//     | { "fromM", "toM", "lat": [from, to] m right of the road (minus: left), "count", "mps": 1.1 (they go with the rider; below 0: towards him), "wakeM" }
//     | { "places": [[lat, lon, y, yaw°], …], "wakeM", "fullM" } ] }
//   const L = new LanternWalk(parent, cfg, { frameAt, heightAt, toLocal, crest: (n, s) → { x, y, z, rx, rz } or null, ride: () → the ride's metre, lap: its length, light: (n, front, k): the glow on the slab below, uTime, low })      L.tick(dt, camera) · L.dispose()
// One draw for all the lanterns, one for the light at their feet, the game's own figures for the nearest eighty people. Both renderers.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Crowd, CLIP, clipRate, randomLook } from './figures/people.js';

const POINT_V = /* glsl */`#include <common>
#include <logdepthbuf_pars_vertex>
attribute vec3 aC; attribute vec2 aL; uniform float uS, uH, uT; varying vec3 vC; varying float vA; varying float vN;
void main(){ vec4 v = viewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * v; float d = max(1., -v.z), px = uS * uH / d; vN = clamp(px / 9., 0., 1.); gl_PointSize = clamp(px * 6.5, 4.6, 190.); vC = aC; vA = aL.x * (.90 + .10 * sin(uT * 5.1 + aL.y * 40.)) * clamp(.42 + px * .5, .42, 1.) * smoothstep(.8, 2.5, d);
#include <logdepthbuf_vertex>
}`;
const POINT_F = /* glsl */`#include <common>
#include <logdepthbuf_pars_fragment>
varying vec3 vC; varying float vA; varying float vN;
void main(){
#include <logdepthbuf_fragment>
  vec2 q = (gl_PointCoord - .5) * 2.; float r = length(q), core = 1. - smoothstep(.13, .24, length(q * vec2(1.25, .95))), halo = pow(max(0., 1. - r), 2.6), cap = step(.0, vN) * smoothstep(.5, 1., vN) * (1. - smoothstep(.10, .13, abs(q.x))) * (1. - smoothstep(.02, .05, abs(q.y + .24)));
  float a = (core * 1.25 + halo * .42) * vA; if (a < .004) discard; vec3 c = mix(vC, vec3(1., .93, .74), core * .62); gl_FragColor = vec4(c * (1.35 * (1. - .8 * cap)), min(1., a));
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`;
const DISC_V = /* glsl */`#include <common>
#include <logdepthbuf_pars_vertex>
attribute vec4 aP; attribute vec3 aC; varying vec2 vQ; varying vec3 vC; varying float vA; void main(){ vQ = position.xz; vC = aC; vA = aP.w; gl_Position = projectionMatrix * viewMatrix * vec4(aP.xyz + vec3(position.x * 2.6, 0., position.z * 2.6), 1.);
#include <logdepthbuf_vertex>
}`;
const DISC_F = /* glsl */`#include <common>
#include <logdepthbuf_pars_fragment>
varying vec2 vQ; varying vec3 vC; varying float vA; void main(){
#include <logdepthbuf_fragment>
  float r = dot(vQ, vQ), a = pow(max(0., 1. - r), 2.) * vA; if (a < .004) discard; gl_FragColor = vec4(vC * vec3(.80, .56, .26), a * .30);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`;
/** how much a lantern shines (0–1): its place at metre m, the rider at ride metre s, woken from wake on, ahead metres before him; seed 0–1        pure */
export function litAt(m, s, wake, ahead, seed, early = 0, earlyM = Infinity) { if (seed < early && s >= earlyM) return Math.min(1, (s - earlyM) / 60 + (seed < early * .5 ? 1 : 0)); const front = s + ahead * (.55 + .45 * seed); return s < wake ? 0 : Math.max(0, Math.min(1, (front - m) / 16)); }

export class LanternWalk {
  constructor(parent, cfg, o) {
    Object.assign(this, { cfg, o }); const low = o.low; this.group = new THREE.Group(); this.group.name = 'Lantern walk'; parent.add(this.group); this.clock = 0; this.list = []; const R = randomSequence(1922), look = { jackets: .6, sleeves: 1, hoodies: .3, beanies: .3, caps: .1, packs: .1, skirts: .1, longHair: .4, ...(cfg.look || {}) };
    for (const [gi, g] of (cfg.groups || []).entries()) {
      const add = (q) => this.list.push({ g, gi, seed: R(), phase: R(), look: randomLook(R, { ...look, kids: R() < .16 ? 1 : 0 }), ...q });
      if (g.crest != null) for (let s = g.fromM; s < g.toM; s += (g.everyM ?? 2.4) * (low ? 2 : 1) * (.72 + .56 * R())) { const c = o.crest(g.crest, s); if (c) add({ m: s, x: c.x + c.rx * -.55, y: c.y, z: c.z + c.rz * -.55, yaw: Math.atan2(c.rx, c.rz) + (R() - .5) * .7, up: R() < .22 }); }
      else if (g.places) for (const [i, [la, lo, y, yaw]] of g.places.entries()) { if (low && i % 2) continue; const p = o.toLocal(la, lo); add({ m: i / g.places.length, place: 1, x: p.x, y, z: p.z, yaw: yaw * Math.PI / 180, up: R() < .15 }); }
      else for (let i = 0; i < (low ? g.count >> 1 : g.count); i++) add({ walk: 1, u: (i + R() * .8) / g.count, lat: g.lat[0] + (g.lat[1] - g.lat[0]) * R(), up: false });
    }
    const n = this.n = this.list.length, C = new THREE.Color(), tones = cfg.colors || ['#ffb65c', '#ffa54a', '#ffc87c', '#ff9440'], col = new Float32Array(n * 3); this.pos = new Float32Array(n * 3); this.lit = new Float32Array(n * 2); this.disc = new Float32Array(n * 4); this.k = new Float32Array(n);
    this.list.forEach((q, i) => { C.set(tones[Math.floor(q.seed * 97) % tones.length]); C.toArray(col, i * 3); this.lit[i * 2 + 1] = q.phase; });
    const g = this.g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('aC', new THREE.BufferAttribute(col, 3)); g.setAttribute('aL', new THREE.BufferAttribute(this.lit, 2).setUsage(THREE.DynamicDrawUsage)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6);
    this.m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uS: { value: cfg.sizeM ?? .34 }, uH: { value: 900 }, uT: o.uTime || { value: 0 } }, vertexShader: POINT_V, fragmentShader: POINT_F }); this.p = new THREE.Points(g, this.m); this.p.name = 'Lanterns'; this.p.renderOrder = 4; this.p.frustumCulled = false; this.group.add(this.p);
    const d = this.d = new THREE.InstancedBufferGeometry(); d.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, -1, 1, 0, -1, 1, 0, 1, -1, 0, 1], 3)); d.setIndex([0, 2, 1, 0, 3, 2]); d.setAttribute('aP', new THREE.InstancedBufferAttribute(this.disc, 4).setUsage(THREE.DynamicDrawUsage)); d.setAttribute('aC', new THREE.InstancedBufferAttribute(col, 3)); d.instanceCount = n; d.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6);
    this.dm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6, vertexShader: DISC_V, fragmentShader: DISC_F }); this.dp = new THREE.Mesh(d, this.dm); this.dp.name = 'Lanterns’ light'; this.dp.frustumCulled = false; this.dp.renderOrder = 3; this.group.add(this.dp);
    this.cap = low ? 26 : 84; this.crowd = new Crowd(this.group, { uTime: o.uTime, name: 'Lantern bearers', capacity: this.cap, nearM: low ? 9 : 20, farM: low ? 34 : 64, shadows: false }); this.group.visible = false;
  }
  tick(dt, camera) {
    const cam = camera?.position; if (!cam) return; const s = this.o.ride() ?? 0, L = this.o.lap; this.clock += dt; const want = Math.min(...(this.cfg.groups || []).map((g) => Math.min(g.wakeM ?? 0, g.earlyM ?? Infinity))); if (!(this.group.visible = s >= want)) { for (const [i, g] of (this.cfg.groups || []).entries()) if (g.crest != null) this.o.light?.(g.crest, -1, 0, i); return; }
    const lapAt = Math.floor(s / L) * L, near = []; if (camera.projectionMatrix && globalThis.innerHeight) this.m.uniforms.uH.value = globalThis.innerHeight * camera.projectionMatrix.elements[5] / 2;
    for (const g of this.cfg.groups) if (g.crest != null) { const wake = g.wakeM ?? 0, f = s < wake ? -1 : s >= wake + (g.toM - g.fromM) + 400 ? 1e6 : (s - lapAt) + (g.aheadM ?? 170) * .8; this.o.light?.(g.crest, f, s < wake ? 0 : Math.min(1, (s - wake) / 60), 0); }
    for (let i = 0; i < this.n; i++) {
      const q = this.list[i], g = q.g; let want = 0; if (q.walk) {
        const T = g.toM - g.fromM; let m = g.fromM + ((q.u * T + this.clock * (g.mps ?? 1.1) * (.92 + .16 * q.seed)) % T + T) % T; const f = this.o.frameAt(m), d = q.lat + .5 * Math.sin(m / 9 + q.seed * 7); q.x = f.x + f.rx * d; q.z = f.z + f.rz * d; if (Math.abs(q.x - cam.x) < 260 && Math.abs(q.z - cam.z) < 260) q.y = this.o.heightAt(q.x, q.z); q.y ??= f.y; q.yaw = Math.atan2(f.fx, f.fz) + ((g.mps ?? 1) < 0 ? Math.PI : 0); want = s >= (g.wakeM ?? 0) + q.seed * 120 ? Math.min(1, Math.min(m - g.fromM, g.toM - m) / 8) : 0;
      } else if (q.place) want = Math.max(0, Math.min(1, ((s - (g.wakeM ?? 0)) / Math.max(1, (g.fullM ?? 0) - (g.wakeM ?? 0)) - q.seed * .9) * 10)); else want = s >= (g.wakeM ?? 0) + (g.toM - g.fromM) + 400 ? 1 : litAt(q.m, s - lapAt, (g.wakeM ?? 0) - lapAt, g.aheadM ?? 170, q.seed, g.early ?? .1, (g.earlyM ?? Infinity) - lapAt);
      const k = this.k[i] += (want - this.k[i]) * Math.min(1, dt > 0 ? dt * 2.2 : 1), a = q.yaw, sw = Math.sin(this.clock * 1.7 + q.phase * 6) * .05, fx = Math.sin(a), fz = Math.cos(a), hx = fz, hz = -fx, size = q.look.h || 1, hy = q.up ? 1.98 : .92; this.pos[i * 3] = q.x + hx * (.27 + sw) + fx * .16; this.pos[i * 3 + 1] = q.y + hy * size + (q.up ? 0 : .02 * Math.sin(this.clock * 6 + q.phase * 9)); this.pos[i * 3 + 2] = q.z + hz * (.27 + sw) + fz * .16; this.lit[i * 2] = k;
      this.disc[i * 4] = q.x + fx * .2; this.disc[i * 4 + 1] = q.y + .06; this.disc[i * 4 + 2] = q.z + fz * .2; this.disc[i * 4 + 3] = k * (q.g.crest != null ? .5 : 1); if (k > .05) { const D = (q.x - cam.x) ** 2 + (q.z - cam.z) ** 2; if (D < 21000) near.push([D, q]); }
    }
    for (const a of [this.g.attributes.position, this.g.attributes.aL, this.d.attributes.aP]) a.needsUpdate = true;
    if (near.length > this.cap) { near.sort((a, b) => a[0] - b[0]); near.length = this.cap; }
    this.crowd.begin(cam); for (const [, q] of near) { const clip = q.walk ? CLIP.stroll : q.up ? CLIP.wave ?? CLIP.idle : CLIP.idle; this.crowd.add(q.look, q.x, q.y, q.z, q.yaw, clip, q.phase, q.walk ? clipRate(clip, Math.abs(q.g.mps ?? 1.1)) : .25); } this.crowd.end();
  }
  dispose() { this.g.dispose(); this.m.dispose(); this.d.dispose(); this.dm.dispose(); this.crowd.dispose?.(); this.group.removeFromParent(); }
}
