// A canal boat drawn by mules: it glides along the canal beside the rider at his own pace, the tow line sagging from its bow to the team that walks ahead of it on the towpath. [eriecanal treatment, 25 Dec 2026]
//
//   scene "towBoat": [{ "asset": a kit's model (bow at −z, y 0 the water), "fromM", "toM": the ride's metres between which the boat travels (it waits at one and stays at the other), "side", "lat": m from the road's middle to the boat's, 14, "waterM": the water's height, "leadM": how far its middle is ahead of the rider, 16,
//     "bowM": from its middle to the bow, 11, "bowUpM": where the line is made fast, over the water, 1.4, "team": { "kind": a name in figures/animals.js ANIMALS, "count": 2, "aheadM": the last one ahead of the bow, 26, "lat": 4.9, "gapM": 3.4, "scale": 1.3, "driver": a kit's model that sits on the last one (y 0 its back, looking to −z) } }]
//   const B = new TowBoats(parent, list, { frameAt, heightAt, kits, where })      B.tick(dt, camera) · B.dispose()
// Boat, line and team follow one place on the ride, eased, so they never part. One draw each, within 700 m; nothing else. Off unless a scene asks. Silent.
import * as THREE from '../../../../vendor/three.js';
import { rider } from '../core/ride-spot.js';
import { Herds } from './figures/animals.js';

/** Where the boat's middle wants to be for a rider at s, and where each of its team walks        pure */
export const boatAt = (c, s) => Math.max(c.fromM, Math.min(c.toM, s + (c.leadM ?? 16)));
export const teamAt = (c, m) => { const t = c.team || {}, n = t.count ?? 2; return Array.from({ length: n }, (_, k) => m + (c.bowM ?? 11) + (t.aheadM ?? 26) + k * (t.gapM ?? 3.4)); };
const N = 14, geoOf = (kits, n) => { const g = kits?.get?.(n); return g?.isBufferGeometry ? g : g?.geometry || null; };

export class TowBoats {
  constructor(parent, list, { frameAt, heightAt, kits, where }) {
    this.group = new THREE.Group(); this.group.name = 'Tow boats'; parent.add(this.group); this.frameAt = frameAt; this.heightAt = heightAt; this.where = where; this.t = 0; this._m = new THREE.Matrix4(); this._v = new THREE.Vector3(); this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .7, side: THREE.DoubleSide }); this.rope = new THREE.MeshStandardMaterial({ color: '#c9b48a', roughness: 1, side: THREE.DoubleSide });
    this.sets = list.map((c) => {
      const g = geoOf(kits, c.asset); if (!g) return null; const boat = new THREE.Mesh(g, this.mat); boat.name = `Tow boat ${c.asset}`; boat.castShadow = true; boat.userData.bake = false; boat.rotation.order = 'YXZ';
      const T = c.team || {}, H = new Herds(), clock = { value: 0 }, mats = new Map(); for (let k = 0; k < (T.count ?? 2); k++) H.add(T.kind || 'donkeyBrown', 0, 0, 0, 0, { walk: true, radius: 0, phase: k * .37 }); const team = H.meshes(mats, clock, 'Towing team')[0]; for (const m of mats.values()) { m.userData.runs = true; const w = (m.userData.uniforms || {}).uWalk; if (w) w.value = -Math.abs(w.value || .6); } team.frustumCulled = false;
      const rg = new THREE.BufferGeometry(); rg.setAttribute('position', new THREE.BufferAttribute(new Float32Array((N + 1) * 6), 3)); rg.setAttribute('normal', new THREE.BufferAttribute(new Float32Array((N + 1) * 6).map((_, i) => (i % 3 === 1 ? 1 : 0)), 3)); const ix = []; for (let i = 0; i < N; i++) { const a = i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } rg.setIndex(ix); const line = new THREE.Mesh(rg, this.rope); line.name = 'Tow line'; line.frustumCulled = false; line.userData.bake = false;
      const dg = T.driver && geoOf(kits, T.driver), driver = dg ? new THREE.Mesh(dg, this.mat) : null; if (driver) { driver.name = 'Mule driver'; driver.castShadow = true; driver.userData.bake = false; this.group.add(driver); }
      this.group.add(boat, team, line); return { c, boat, team, line, driver, mats, clock, at: null, v: 0 };
    }).filter(Boolean);
    this.tick(0);
  }
  tick(dt, camera = null) {
    const eye = camera?.position; this.t += Math.min(.1, dt || 0); if (eye) this.s = rider.ride ?? this.where?.(eye) ?? this.s;      // (the ride's own metre: a camera swung out may be nearer to another leg of the road)
    const s = this.s;
    for (const q of this.sets) {
      const { c } = q, on = s != null && s > c.fromM - 700 && s < c.toM + 700; q.boat.visible = q.team.visible = q.line.visible = on; if (q.driver) q.driver.visible = on; if (!on) { q.at = null; continue; }
      const want = boatAt(c, s), was = q.at; if (was == null || Math.abs(want - was) > 200 || !dt) { q.at = want; q.v = 0; } else { const v = Math.max(0, Math.min(16, (want - was) * .9)); q.v += Math.max(-2.4 * dt, Math.min(2.4 * dt, v - q.v)); q.at += q.v * dt; } q.clock.value += Math.abs(q.at - (was ?? q.at)) * .62;
      const sg = c.side === 'right' ? 1 : -1, P = (m, l) => { const f = this.frameAt(m); return { x: f.x - f.fz * l * sg, z: f.z + f.fx * l * sg, y: f.y, fx: f.fx, fz: f.fz }; }, lat = c.lat ?? 14, b = P(q.at, lat), f0 = P(q.at - 9, lat), f1 = P(q.at + 9, lat), yaw = Math.atan2(-(f1.x - f0.x), -(f1.z - f0.z)), y = c.waterM + .035 * Math.sin(this.t * .8);
      q.boat.position.set(b.x, y, b.z); q.boat.rotation.set(0, yaw, .008 * Math.sin(this.t * .6));
      const T = c.team || {}, k = T.scale ?? 1.3; teamAt(c, q.at).forEach((m, i) => { const p = P(m, T.lat ?? 4.9), g = Math.max(this.heightAt(p.x, p.z), p.y - .12), bob = Math.abs(Math.sin(q.clock.value * 4.2 + i * 1.7)) * .05 * Math.min(1, q.v / 2); q.team.setMatrixAt(i, this._m.makeRotationY(Math.atan2(p.fx, p.fz)).scale(this._v.set(k, k, k)).setPosition(p.x, g + bob, p.z)); if (!i) { q.hitch = [p.x - p.fx * .79 * k, g + .86 * k, p.z - p.fz * .79 * k]; if (q.driver) { q.driver.position.set(p.x, g + bob + 1.27 * k, p.z); q.driver.rotation.y = Math.atan2(-p.fx, -p.fz); } } }); q.team.instanceMatrix.needsUpdate = true;
      const h = q.hitch, B = (c.bowM ?? 11), o = [b.x - Math.sin(yaw) * B, y + (c.bowUpM ?? 1.4), b.z - Math.cos(yaw) * B], A = q.line.geometry.attributes.position; if (h) { for (let i = 0; i <= N; i++) { const u = i / N, x = o[0] + (h[0] - o[0]) * u, z = o[2] + (h[2] - o[2]) * u, yy = o[1] + (h[1] - o[1]) * u - 1.5 * u * (1 - u) * 1.6; A.setXYZ(i * 2, x, yy - .034, z); A.setXYZ(i * 2 + 1, x, yy + .034, z); } A.needsUpdate = true; }
    }
  }
  dispose() { this.group.removeFromParent(); this.mat.dispose(); this.rope.dispose(); for (const q of this.sets) { q.line.geometry.dispose(); q.team.dispose(); for (const m of q.mats.values()) { m.userData.depth?.dispose(); m.dispose(); } } }
}
