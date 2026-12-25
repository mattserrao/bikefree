// The last of a boat night on far water, seen from a road above it: rings of boats strung with lamps, their light on the water, the windows along the shore, rockets from a raft; one lamp after the other goes out as the ride climbs into the morning. [kotor treatment, 24 Dec 2026]
//
//   scene "boatNight": { "rings": [{ "lat", "lon", "a", "b": half its length and width m, "headDeg": the way its length lies, "count": 14, "mps": 1.4 (− the other way round), "scale": 3 }], "asset": the boat's model (bow at −z),
//     "shore": [[lat, lon, m over the ground], …], "offM": [from, to]: the ride's metres between which the lamps go out, "colors": [...], "sizeM": 1.1, "k": brightness, 1, "y": the water's height, 0,
//     "rockets": the keys of scene "fireworks" with "from" (effects/fireworks.js): they go up while the ride is on "during" }
//   const N = new BoatNight(parent, cfg, { kits, toLocal, heightAt, metre, low, height: () => the picture's height in px })      N.tick(dt, camera) · N.dispose()
// Two draws for all the lamps and their mirror, one for the hulls, none once the last is out. Off unless a scene asks. Silent.
import * as THREE from '../../../../vendor/three.js';
import { Fireworks } from './fireworks.js';

const MAX = 48, h01 = (a) => { const s = Math.sin(a * 91.7 + 1.3) * 437.5; return s - Math.floor(s); };
/** where boat i of a ring is at time t: { x, z, yaw } (x east, z south, the ring's middle 0)        pure */
export function onRing(r, i, t) { const n = r.count || 14, L = Math.PI * (r.a + r.b), w = (i / n + t * (r.mps ?? 1.4) / L) * Math.PI * 2, e = (r.headDeg || 0) * Math.PI / 180, u = Math.cos(w) * r.a, v = Math.sin(w) * r.b, du = -Math.sin(w) * r.a, dv = Math.cos(w) * r.b, sg = (r.mps ?? 1.4) < 0 ? -1 : 1, X = (p, q) => p * Math.sin(e) + q * Math.cos(e), Z = (p, q) => -p * Math.cos(e) + q * Math.sin(e); return { x: X(u, v), z: Z(u, v), yaw: Math.atan2(-X(du, dv) * sg, -Z(du, dv) * sg) }; }
/** a boat's lamps, in its own metres: up one stay, down the other, along the rail        pure */
export const garland = (n = 9) => { const P = []; for (const z of [-4.9, 4.7]) for (let i = 0; i < n; i++) { const t = i / (n - 1); P.push([0, 6.3 - 5.4 * t - .5 * Math.sin(Math.PI * t), z * t]); } for (let i = 0; i < n; i++) for (const s of [-1, 1]) P.push([s * .95, .95, -4 + 8 * i / (n - 1)]); return P; };
/** how much of the lamps still burn at metre s: 1 before, 0 after        pure */
export const burning = (s, [a, b]) => 1 - Math.max(0, Math.min(1, (s - a) / Math.max(1, b - a)));

export class BoatNight {
  constructor(parent, cfg, { kits, toLocal, heightAt, metre, low = false, height = () => 900 }) {
    this.c = { offM: [3000, 6000], sizeM: 1.1, k: 1, y: 0, colors: ['#ffb35a', '#ff8a3a', '#ffd27a', '#ff6a4a', '#fff0cf'], ...cfg }; this.metre = metre; this.height = height; this.t = 0; this.s = 0; this.group = new THREE.Group(); this.group.name = 'Boat night'; parent.add(this.group);
    this.boats = []; for (const r of cfg.rings || []) { const o = toLocal(r.lat, r.lon); for (let i = 0; i < (r.count || 14) && this.boats.length < MAX; i++) this.boats.push({ r, i, o, scale: r.scale || 3 }); }
    const G = garland(low ? 5 : 9), pos = [], who = [], col = [], C = new THREE.Color(), put = (p, b, id, c) => { pos.push(...p); who.push(b, id); C.set(this.c.colors[c % this.c.colors.length]); col.push(C.r, C.g, C.b); };
    this.boats.forEach((b, j) => G.forEach((p, i) => put(p.map((v) => v * b.scale), j, h01(j * 7 + 3), j))); (cfg.shore || []).forEach(([la, lo, up], i) => { const q = toLocal(la, lo); put([q.x, Math.max(this.c.y, heightAt(q.x, q.z)) + up, q.z], -1, h01(i + 900), i % 3 ? 2 : 4); });
    const g = this.g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('aW', new THREE.Float32BufferAttribute(who, 2)); g.setAttribute('aC', new THREE.Float32BufferAttribute(col, 3));
    this.u = { uB: { value: Array.from({ length: MAX }, () => new THREE.Vector4()) }, uK: { value: 1 }, uS: { value: this.c.sizeM }, uL: { value: this.c.k }, uH: { value: 900 }, uY: { value: this.c.y }, uT: { value: 0 } };
    const mat = (mirror) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: this.u, defines: mirror ? { MIRROR: 1 } : {}, vertexShader: `#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute vec2 aW; attribute vec3 aC; uniform vec4 uB[${MAX}]; uniform float uK, uS, uH, uY, uT; varying vec3 vC; varying float vA;
      void main() { vec3 p = position; if (aW.x > -.5) { vec4 b = uB[int(aW.x + .5)]; float s = sin(b.z), c = cos(b.z); p = vec3(p.x * c + p.z * s + b.x, p.y + uY, -p.x * s + p.z * c + b.y); }
        float a = smoothstep(aW.y * .85, aW.y * .85 + .15, uK * 1.0001);
        #ifdef MIRROR
          vec3 q = vec3(p.x + sin(p.y * 1.3 + uT * 1.9 + p.x) * 1.2, 2. * uY - p.y, p.z); float t = clamp((uY + .5 - cameraPosition.y) / min(q.y - cameraPosition.y, -.01), 0., 1.); p = cameraPosition + (q - cameraPosition) * t; a *= aW.x > -.5 ? .34 : 0.;
        #endif
        vec4 v = viewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * v; float px = uS * uH / max(1., -v.z); gl_PointSize = a > 0. ? clamp(px * 5., 3.6, 26.) : 0.; vC = aC; vA = a * clamp(.4 + px, .4, 1.) * smoothstep(20., 90., -v.z);\n#include <logdepthbuf_vertex>\n}`,
      fragmentShader: '#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform float uL; varying vec3 vC; varying float vA; void main(){\n#include <logdepthbuf_fragment>\nfloat r = length(gl_PointCoord - .5) * 2.; float a = (1. - smoothstep(.10, .36, r)) + .22 * (1. - smoothstep(0., 1., r)); a *= vA; if (a < .006) discard; gl_FragColor = vec4(vC * uL * 1.7, a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
    this.mats = [mat(false), mat(true)]; this.pts = this.mats.map((m, i) => { const p = new THREE.Points(g, m); p.name = i ? 'Boat night, on the water' : 'Boat night, lamps'; p.frustumCulled = false; p.renderOrder = 6; p.userData.bake = false; this.group.add(p); return p; });
    const k = cfg.asset && (kits.get?.(`${cfg.asset}-lod1`) || kits.get?.(cfg.asset)), geo = k?.isBufferGeometry ? k : k?.geometry; if (geo && this.boats.length) { this.hullMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .7, side: THREE.DoubleSide }); this.hulls = new THREE.InstancedMesh(geo, this.hullMat, this.boats.length); this.hulls.name = 'Boat night, hulls'; this.hulls.frustumCulled = false; this.hulls.castShadow = false; this.hulls.userData.bake = false; this.group.add(this.hulls); }
    const R = cfg.rockets; if (R?.from) { this.fw = new Fireworks(this.group, [], { low, seconds: R.seconds || 26 }); this.fw.risesFrom(R.from.map(([la, lo, y]) => ({ ...toLocal(la, lo), y })), R); }
    this.o = new THREE.Object3D(); this._set();
  }
  _set() { const o = this.o; this.boats.forEach((b, j) => { const p = onRing(b.r, b.i, this.t); this.u.uB.value[j].set(b.o.x + p.x, b.o.z + p.z, p.yaw, 0); if (!this.hulls) return; o.position.set(b.o.x + p.x, this.c.y + .1 * Math.sin(this.t + j), b.o.z + p.z); o.rotation.set(0, p.yaw, 0); o.scale.setScalar(b.scale); o.updateMatrix(); this.hulls.setMatrixAt(j, o.matrix); }); if (this.hulls) this.hulls.instanceMatrix.needsUpdate = true; }
  tick(dt, camera) {
    this.t += Math.min(.1, dt || 0); const c = camera?.position || camera, s = c ? this.metre?.(c) : null; if (s != null) this.s = s; const k = burning(this.s, this.c.offM), on = k > 0; this.u.uK.value = k; this.u.uT.value = this.t; for (const p of this.pts) p.visible = on; if (this.hulls) this.hulls.visible = this.s < this.c.offM[1] + 1200;
    if (camera?.projectionMatrix) this.u.uH.value = this.height() * camera.projectionMatrix.elements[5] / 2; if (on || this.hulls?.visible) this._set(); if (this.fw) { if (s != null) this.fw.ride(s); this.fw.tick(dt, camera, this.height()); const D = this.fw.during; if (D && this.fw.group.visible && (this.s < D[0] - 300 || this.s > D[1] + 700)) { this.fw.group.visible = false; this.fw.busy = false; } }
  }
  dispose() { this.g.dispose(); for (const m of this.mats) m.dispose(); this.hulls?.dispose(); this.hullMat?.dispose(); this.fw?.dispose(); this.group.removeFromParent(); }
}
