// A ghost ship in full daylight: a bank of fog lies on the sea, a torn three-master slides out of it as you ride by, pale and half see-through, and is gone into the next one. [capepoint treatment, 26 Dec 2026]
//
//   scene "phantomShip": { "asset": a kit's model (bow at −z, y 0 the water), "path": [[metre, lat, lon], …] its way, told by the ride's own metre (effects/ride-boats.js), "keys": [[metre, how much of it is there 0–1], …], "scale": 1, "alpha": .86, "tint": "#dfeee2", "glow": how much brighter, 1,
//     "fog": { "banks": [[lat, lon, width m, height m], …], "count": 90, "color": "#eef3f4", "skirtM": 60 } the banks it comes out of and goes into, and the mist that trails round its hull, "y": the water's height, 0, "rollDeg": 3 }
//   const G = new PhantomShip(parent, cfg, { kits, toLocal, metre, low })      G.tick(dt, camera) · G.dispose()
// Two draws, only from 1.5 km before its first key to its last one. Its place hangs on the rider's metre, so it keeps any pace. Silent. Off unless a scene asks.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { SoftPuffs } from './soft-puffs.js';
import { along, boatOn } from './ride-boats.js';

/** where the puffs of a bank lie: [{ x, y, z, high, wide, thick, phase }], low and long, thickest in its middle        pure */
export function bankPuffs(banks, count, seed = 1) {
  const R = randomSequence(9100 + seed), all = banks.reduce((s, b) => s + b.wide, 0) || 1, out = [];
  for (const b of banks) for (let i = 0, n = Math.max(6, Math.round(count * b.wide / all)); i < n; i++) { const a = R() * 6.283, r = Math.sqrt(R()), k = 1 - r * r; out.push({ x: b.x + Math.cos(a) * r * b.wide * .5, z: b.z + Math.sin(a) * r * b.wide * .30, y: b.high * .5 * k * R(), high: b.high * .20, wide: b.high * (.55 + .5 * R()), thick: .45 + .55 * k, phase: R() }); }
  return out;
}

export class PhantomShip {
  constructor(parent, cfg, { kits, toLocal, metre, low = false }) {
    this.cfg = cfg; this.metre = metre; this.t = 0; this.s = null; this.group = new THREE.Group(); this.group.name = 'Phantom ship'; this.group.visible = false; parent.add(this.group);
    const pick = kits?.get?.(low ? `${cfg.asset}-lod1` : cfg.asset) || kits?.get?.(cfg.asset), geo = pick?.isBufferGeometry ? pick : pick?.geometry, at = (la, lo) => { const p = toLocal(la, lo); return [p.x, p.z]; }; this.P = cfg.path.map(([m, la, lo]) => [m, ...at(la, lo)]);
    this.mat = new THREE.MeshBasicMaterial({ vertexColors: true, color: cfg.tint || '#dfeee2', transparent: true, opacity: 0, side: THREE.DoubleSide, fog: true }); this.mat.color.multiplyScalar(cfg.glow ?? 1); this.mat.userData.eng = 1;
    if (geo) { this.ship = new THREE.Mesh(geo, this.mat); this.ship.name = 'Phantom ship'; this.ship.rotation.order = 'YXZ'; this.ship.scale.setScalar(cfg.scale || 1); this.ship.frustumCulled = false; this.ship.renderOrder = 6; this.ship.userData.bake = false; this.ship.userData.engK = this.ship.userData.eng3 = 1; this.group.add(this.ship); }
    const f = cfg.fog || {}, y = cfg.y || 0, still = bankPuffs((f.banks || []).map(([la, lo, wide, high]) => { const [x, z] = at(la, lo); return { x, z, wide, high }; }), (f.count || 90) * (low ? .5 : 1)); this.y = y; this.skirt = low ? 14 : 34; this.n = still.length;
    this.fog = new SoftPuffs({ max: still.length + this.skirt, color: f.color || '#eef3f4', life: 46, wind: [16, -9], alpha: .8, farM: 6000, periodic: true, name: 'Phantom fog' }); still.forEach((q, i) => this.fog.set(i, q.x, y + q.y, q.z, q.phase, q.high, q.wide, q.thick)); this.fog.mesh.renderOrder = 7; this.group.add(this.fog.mesh);      /* (after the sea, which lies at 5) */ const R = randomSequence(77); this.trail = Array.from({ length: this.skirt }, () => [R() * 2 - 1, R() * 2 - 1, R()]);
    this.fog.light(new THREE.Color(7, 6.7, 6.2), new THREE.Color(1.5, 1.62, 1.76)); this.from = cfg.keys[0][0] - 1500; this.to = cfg.keys.at(-1)[0] + 60;
  }
  sun(x, y, z) { this.fog.sun(x, y, z); }
  tick(dt, camera) {
    const c = camera?.position || camera; if (!c) return; const s = this.metre?.(c); if (s != null) { const d = this.s == null ? 1e9 : s - this.s; this.s = Math.abs(d) > 150 ? s : this.s + d * Math.min(1, (dt || .016) * 1.5); }
    const v = this.s, on = v != null && v > this.from && v < this.to; this.group.visible = on; if (!on) return; this.t += Math.min(.1, dt || 0); this.fog.time = this.t + 500;
    const p = boatOn(this.P, v), k = along(this.cfg.keys, v), yaw = Math.atan2(-p.dx, -p.dz), size = this.cfg.scale || 1, roll = (this.cfg.rollDeg ?? 3) * Math.PI / 180;
    if (this.ship) { this.ship.visible = k > .01; this.mat.opacity = k * (this.cfg.alpha ?? .86); this.ship.position.set(p.x, this.y + .5 * size * Math.sin(this.t * .7), p.z); this.ship.rotation.set(roll * .35 * Math.sin(this.t * .53), yaw, roll * Math.sin(this.t * .41)); }
    const L = (this.cfg.fog?.skirtM ?? 60) * .5; this.trail.forEach(([a, b, r], i) => { const l = a * L * 1.25, w = b * L * .42; this.fog.set(this.n + i, p.x + p.dx * l - p.dz * w, this.y, p.z + p.dz * l + p.dx * w, r, L * .10, L * (.20 + .14 * r), .75 * k); }); this.fog.commit(this.n + this.skirt);
  }
  dispose() { this.fog.dispose(); this.mat.dispose(); this.group.removeFromParent(); }
}
