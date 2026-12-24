// What lives on a rough sea: a fishing boat that climbs the swell and drops its bow into the next, backs and fins that come up, blow and go under, a lighthouse that turns its beam your way. [atlantic treatment, 23 Dec 2026]
//
//   scene "afloat": [{ "asset": a kit's model (bow or head at −z, y 0 the water), "kind": "boat" | "surface" | "rotor" | "lamp", "atM", "right" (+ right of the road, − left) or "lat", "lon", "headDeg": compass way it points, "scale", "phase": 0–1,
//       boat:    "heaveM": 1.2 how far it rises and falls, "pitchDeg": 9, "rollDeg": 6, "everyS": 5.2, "goM": metres to and fro along its way (0)
//       surface: "everyS": 14 from one breath to the next, "upS": 4 how long it shows, "deepM": 3 how far down it waits, "goM": 22 how far it swims while it shows
//       rotor:   a wind turbine's blades (made in the x-y plane round 0, 0, 0, their front to −z): "y": the hub's height over the sea, "rpm": 14; seen to 5,000 m
//       lamp:    no asset; "y": its height over the sea, "everyS": 6, "sizeM": 9, "color" }]
//   const A = new Afloat(parent, list, { frameAt, kits, toLocal, low })      A.tick(dt, eye: { x, z }) · A.dispose()
// One draw a thing, only within 1,600 m of the rider (lamps: 4,000 m). Nothing stands in the lane: that is up to the scene.
import * as THREE from '../../../../vendor/three.js';

const TAU = Math.PI * 2;
/** a boat at time t: { y, pitch, roll, go }: up the face, a hang at the top, down with its bow first        pure */
export function boatAt(q, t) { const T = q.everyS || 5.2, a = (t / T + (q.phase || 0)) * TAU, w = a * .61 + 1.3; return { y: (q.heaveM ?? 1.2) * (.72 * Math.sin(a) + .28 * Math.sin(w * 1.7)), pitch: (q.pitchDeg ?? 9) * Math.PI / 180 * (.8 * Math.cos(a) + .2 * Math.cos(w * 1.7)), roll: (q.rollDeg ?? 6) * Math.PI / 180 * Math.sin(w), go: (q.goM || 0) * Math.sin(t / 47 + (q.phase || 0) * TAU) }; }
/** a back at time t: { y, pitch, go, up }: rolls up nose first, shows, goes down        pure */
export function backAt(q, t) { const T = q.everyS || 14, U = Math.min(q.upS || 4, T - .5), u = ((t + (q.phase || 0) * T) % T + T) % T / U, up = u < 1; return { up, y: up ? -(q.deepM ?? 3) * (1 - Math.sin(Math.PI * u) ** .7) : -(q.deepM ?? 3), pitch: up ? .42 * Math.cos(Math.PI * u) : 0, go: (q.goM ?? 22) * (Math.min(u, 1) - .5) }; }
/** a turning lamp's strength at time t: a slow glow, then the flash        pure */
export const lampAt = (q, t) => { const T = q.everyS || 6, u = ((t / T + (q.phase || 0)) % 1 + 1) % 1, d = Math.min(u, 1 - u) * T; return .10 + .90 * Math.exp(-((d / .34) ** 2)); };

const disc = () => { const n = 32, a = new Uint8Array(n * n * 4); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const r = Math.hypot(i - 15.5, j - 15.5) / 15.5, v = Math.max(0, 1 - r) ** 2.4 + (r < .16 ? .6 : 0); a.set([255, 255, 255, Math.min(255, v * 255)], (j * n + i) * 4); } const t = new THREE.DataTexture(a, n, n); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t; };

export class Afloat {
  constructor(parent, list, { frameAt, kits, toLocal, low = false }) {
    this.t = 0; this.group = new THREE.Group(); this.group.name = 'Afloat'; parent.add(this.group); this.items = []; this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .62 });
    for (const q of list) {
      let x, z; if (q.lat != null) ({ x, z } = toLocal(q.lat, q.lon)); else { const f = frameAt(q.atM), r = q.right || 0; x = f.x - f.fz * r; z = f.z + f.fx * r; }
      let o; if (q.kind === 'lamp') { this.disc ||= disc(); o = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.disc, color: q.color || '#ffe9b8', blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false })); o.scale.setScalar(q.sizeM || 9); o.position.set(x, q.y ?? 12, z); }
      else { const g = kits.get?.(q.asset), geo = g?.isBufferGeometry ? g : g?.geometry; if (!geo) continue; o = new THREE.Mesh(geo, this.mat); o.castShadow = false; o.receiveShadow = true; o.scale.setScalar(q.scale || 1); o.rotation.order = 'YXZ'; }
      const a = (q.headDeg || 0) * Math.PI / 180; o.name = `Afloat ${q.asset || q.kind}`; o.userData.bake = false; this.items.push({ q, o, x, z, dx: Math.sin(a), dz: -Math.cos(a), yaw: -a }); this.group.add(o);
    }
    this.low = low; this.tick(0);
  }
  tick(dt, eye = null) {
    this.t += Math.min(.1, dt || 0); const t = this.t;
    for (const { q, o, x, z, dx, dz, yaw } of this.items) {
      const far = eye ? Math.hypot(x - eye.x, z - eye.z) : 0; if (q.kind === 'lamp') { o.visible = far < 4000; o.material.opacity = lampAt(q, t); continue; }
      if (q.kind === 'rotor') { o.visible = far < 5000; o.position.set(x, q.y || 0, z); o.rotation.set(0, yaw, -((t * (q.rpm ?? 14)) / 60 + (q.phase || 0)) * TAU); continue; }
      const s = q.kind === 'surface' ? backAt(q, t) : boatAt(q, t); o.visible = far < 1600 && s.up !== false; if (!o.visible) continue; o.position.set(x + dx * s.go, s.y + (q.y || 0), z + dz * s.go); o.rotation.set(s.pitch, yaw, s.roll || 0);
    }
  }
  dispose() { this.group.removeFromParent(); this.mat.dispose(); this.disc?.dispose(); for (const { o } of this.items) if (o.isSprite) o.material.dispose(); }
}
