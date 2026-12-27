// A winged horse that rises beside the road, keeps the rider company and flies on ahead: one skin on rigid bones, its wings beaten by a clock, its place told by the ride's own metres. [olympus treatment, 26 Dec 2026]
//
//   scene "wingedHorse": { "file": "models/<route>/pegasus.json", "scale": 2, "beatS": seconds from one wingbeat to the next, 1.5, "keys": [[metre of the ride, m ahead of the rider, m right of the road's middle (− left), m over the road], …] }
//   Between the first key and the last it is there, eased from each to the next; nobody sees it outside them. It heads the way it moves, leans into its turns, gallops on the air, and glides now and then.
//   The file (tools/olympus/pegasus.py writes one): corners, normals, colours, the bone of each corner, and the bones { name, parent, at }: body neck head tail, wl1 wl2 wr1 wr2 (wings, inner and outer half), fl1 fl2 fr1 fr2 hl1 hl2 hr1 hr2 (legs, upper and lower). Its front is −z.
//   const H = await wingedHorse(parent, cfg, { frameAt, whereAt: ({ x, z }) => metres or null })      H.tick(dt, camera) · H.dispose()        One draw. Silent.
import * as THREE from '../../../../vendor/three.js';

const ease = (k) => k * k * (3 - 2 * k), un = (b) => Uint8Array.from(atob(b), (c) => c.charCodeAt(0)).buffer;
/** Where it is when the ride is at s: [ahead, right, up] or null outside its keys        pure */
export function flightAt(keys, s) { if (!(s >= keys[0][0]) || s > keys.at(-1)[0]) return null; let i = 1; while (i < keys.length - 1 && s > keys[i][0]) i++; const a = keys[i - 1], b = keys[i], k = ease(Math.max(0, Math.min(1, (s - a[0]) / Math.max(1, b[0] - a[0])))); return [1, 2, 3].map((j) => a[j] + (b[j] - a[j]) * k); }
/** The turns of its bones t seconds on, in radians: { wing, tip, sweep, neck, head, tail, bob, legs: [upper, lower] × fl fr hl hr }; glide 0–1: wings held out        pure */
export function gaitAt(t, beatS = 1.5) {
  const w = t / beatS * Math.PI * 2, glide = ease(Math.max(0, Math.min(1, Math.sin(t * .37) * 2.2 - 1.1))), k = 1 - .86 * glide, leg = (p, hind) => { const a = w * .92 + p; return [(hind ? .10 : .20) + .52 * Math.sin(a), hind ? .55 + .42 * Math.sin(a - 1.1) : -.62 + .52 * Math.sin(a - 1.2)]; };
  return { wing: .22 + .60 * Math.sin(w) * k, tip: .10 + .46 * Math.sin(w - .95) * k, sweep: .10 * Math.cos(w) * k, neck: -.10 + .07 * Math.sin(w * .92 + .4), head: .16 + .06 * Math.sin(w * .92 + 1), tail: .55 + .16 * Math.sin(w * .5), bob: -.16 * Math.sin(w - .5) * k, legs: [leg(0, false), leg(.55, false), leg(2.7, true), leg(3.2, true)] };
}

export class WingedHorse {
  constructor(parent, cfg, d, { frameAt, whereAt }) {
    this.cfg = cfg; this.frameAt = frameAt; this.whereAt = whereAt; const g = new THREE.BufferGeometry(), n = d.n, p = new Int16Array(un(d.p)), b = new Uint8Array(un(d.b)), pos = new Float32Array(n * 3), c = new Uint8Array(un(d.c)), col = new Float32Array(n * 3), sk = new Uint16Array(n * 4), wt = new Float32Array(n * 4);
    for (let i = 0; i < n * 3; i++) { pos[i] = p[i] / d.scale; const v = c[i] / 255; col[i] = v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; } for (let i = 0; i < n; i++) { sk[i * 4] = b[i]; wt[i * 4] = 1; }
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(un(d.m)), 3, true)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setAttribute('skinIndex', new THREE.BufferAttribute(sk, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(wt, 4)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(un(d.i)), 1));
    this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5, metalness: 0, emissive: '#2a2016', emissiveIntensity: .5 }); this.mesh = new THREE.SkinnedMesh(g, this.mat); this.mesh.name = 'Winged horse'; this.mesh.frustumCulled = false; this.mesh.castShadow = true; this.mesh.userData.bake = false;
    const bones = d.bones.map((q) => { const o = new THREE.Bone(); o.name = q.name; o.rotation.order = 'YZX'; return o; }); d.bones.forEach((q, i) => { const a = q.at, z = q.parent < 0 ? [0, 0, 0] : d.bones[q.parent].at; bones[i].position.set(a[0] - z[0], a[1] - z[1], a[2] - z[2]); (q.parent < 0 ? this.mesh : bones[q.parent]).add(bones[i]); });
    this.B = Object.fromEntries(bones.map((o) => [o.name, o])); this.rest = this.B.body.position.y; this.mesh.updateMatrixWorld(true); this.mesh.bind(new THREE.Skeleton(bones)); this.group = new THREE.Group(); this.group.name = 'Winged horse flight'; this.group.rotation.order = 'YXZ'; this.group.scale.setScalar(cfg.scale || 1); this.group.add(this.mesh); this.group.visible = false; parent.add(this.group); this.t = 0; this.turn = 0;
  }
  _at(s) { const f = flightAt(this.cfg.keys, s); if (!f) return null; const q = this.frameAt(s + f[0]); return q && { x: q.x - q.fz * f[1], y: q.y + f[2], z: q.z + q.fx * f[1] }; }
  tick(dt, camera) {
    const e = camera?.position || camera, s = e && this.whereAt?.(e); if (s == null) return; const h = Math.min(.1, dt || 0), ride = s + 5, o = this._at(ride), G = this.group; this.t += h; if (!o) { this.group.visible = false; this.was = null; return; }
    // (the eye's metre goes in steps: it is followed softly)
    if (this.was && Math.hypot(o.x - this.was.x, o.z - this.was.z) > 130) this.was = null; const soft = this.was ? 1 - Math.exp(-h * 3.2) : 1; if (!this.was) this.was = { ...o }; else for (const k of ['x', 'y', 'z']) this.was[k] += (o[k] - this.was[k]) * soft; const w = this.was, to = this._at(Math.min(ride + 14, this.cfg.keys.at(-1)[0])) || o, dx = to.x - o.x, dz = to.z - o.z, d = Math.hypot(dx, dz); G.visible = true; G.position.set(w.x, w.y, w.z);
    if (d > .5) { const yaw = Math.atan2(-dx, -dz), pitch = Math.max(-.5, Math.min(.6, Math.atan2(to.y - o.y, d))), k = 1 - Math.exp(-h * 2.2); if (this.yaw == null) { this.yaw = yaw; this.pitch = pitch; } const q = Math.atan2(Math.sin(yaw - this.yaw), Math.cos(yaw - this.yaw)); this.yaw += q * k; this.pitch += (pitch - this.pitch) * k; this.turn += (Math.max(-.35, Math.min(.35, q * 1.4)) - this.turn) * k; }
    G.rotation.set(this.pitch || 0, this.yaw || 0, this.turn); this.pose(this.t);
  }
  pose(t) {
    const m = gaitAt(t, this.cfg.beatS), B = this.B; B.body.position.y = this.rest + m.bob; B.neck.rotation.x = m.neck; B.head.rotation.x = m.head; B.tail.rotation.x = m.tail;
    B.wl1.rotation.set(0, m.sweep, -m.wing); B.wl2.rotation.set(0, 0, -m.tip); B.wr1.rotation.set(0, -m.sweep, m.wing); B.wr2.rotation.set(0, 0, m.tip); ['fl', 'fr', 'hl', 'hr'].forEach((n, i) => { B[n + 1].rotation.x = m.legs[i][0]; B[n + 2].rotation.x = m.legs[i][1] * (i < 2 ? 1 : -1); });
  }
  dispose() { this.group.removeFromParent(); this.mesh.geometry.dispose(); this.mesh.skeleton.dispose(); this.mat.dispose(); }
}
export async function wingedHorse(parent, cfg, o) { const r = await fetch(new URL(`../../../../${cfg.file}`, import.meta.url)); if (!r.ok) throw new Error(`${cfg.file}: ${r.status}`); return new WingedHorse(parent, cfg, await r.json(), o); }
