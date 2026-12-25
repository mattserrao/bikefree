// Boats that live on a lake beside the ride: one that keeps the rider company along the shore, with its wake, and sailing boats racing round their marks. [skaneateles treatment, 24 Dec 2026]
//
//   scene "lakeFleet": { "waterM": the lake's height,
//     "pace": [{ "asset": a kit's model (bow at −z, y 0 the water), "fromM", "toM": the ride's metres between which it keeps beside the rider, "side", "leadM": how far ahead of him, 40, "scale", "shore": [m from the road to the water, every shoreStepM from shoreFromM on], "clearM": how far off the
//               shore it keeps, 45 (or "lat": one distance from the road for all) }],
//     "sails": [{ "lat", "lon": the middle of their course, "headDeg": the way its long legs run, "longM": 600, "wideM": 130, "count": 8, "assets": [models], "scale", "mps": 3.4 }], "windDeg": where the wind comes from, 250, "heelDeg": 13 }
//   const F = new LakeFleet(parent, cfg, { frameAt, kits, toLocal, where, low })      F.tick(dt, camera) · F.dispose()
// One draw a model (sails: one for all boats of a kind), one a wake; nothing while the rider is far off. Off unless a scene asks.
import * as THREE from '../../../../vendor/three.js';

/** how far right of the road's middle the boat runs at metre s: the shore smoothed over some 400 m, so that it doesn't follow every bay        pure */
export function laneAt(c, s) {
  if (!c.shore) return c.lat ?? 60; const st = c.shoreStepM || 50, at = (m) => { const k = Math.max(0, Math.min(c.shore.length - 1.001, (m - (c.shoreFromM || 0)) / st)), i = Math.floor(k); return c.shore[i] + (c.shore[i + 1] - c.shore[i]) * (k - i); };
  let w = 0, v = 0, top = 0; for (let d = -300; d <= 300; d += 50) { const g = Math.exp(-((d / 170) ** 2)); w += g; v += g * at(s + d); if (Math.abs(d) <= 50) top = Math.max(top, at(s + d)); } return Math.max(v / w, top - 6) + (c.clearM ?? 45);
}
/** a racer's place on its course at time t: a long oval → { u (along), v (across), a (its way, radians from the long legs) }        pure */
export function onCourse(t, k, n, { longM = 600, wideM = 130, mps = 3.4 }) {
  const r = wideM / 2, L = 2 * longM + 2 * Math.PI * r, v = mps * (1 + .10 * Math.sin(k * 2.4)), row = ((k * .618) % 1 - .5) * 34; let s = ((t * v + (k / n) * L * .42 + (k % 3) * 11) % L + L) % L;
  if (s < longM) return { u: s - longM / 2, v: -r + row, a: 0 }; s -= longM; if (s < Math.PI * r) { const q = s / r; return { u: longM / 2 + Math.sin(q) * (r - row), v: -Math.cos(q) * (r - row), a: q }; } s -= Math.PI * r;
  if (s < longM) return { u: longM / 2 - s, v: r - row, a: Math.PI }; s -= longM; const q = s / r; return { u: -longM / 2 - Math.sin(q) * (r - row), v: Math.cos(q) * (r - row), a: Math.PI + q };
}

const geoOf = (kits, n) => { const g = kits?.get?.(n); return g?.isBufferGeometry ? g : g?.geometry || null; };
export class LakeFleet {
  constructor(parent, cfg, { frameAt, kits, toLocal, where, low = false }) {
    this.c = { windDeg: 250, heelDeg: 13, waterM: 0, ...cfg }; this.frameAt = frameAt; this.where = where; this.t = 40; this.s = null; this.group = new THREE.Group(); this.group.name = 'Lake fleet'; parent.add(this.group); this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .6, side: THREE.DoubleSide });
    this.pace = (this.c.pace || []).map((c) => { const g = geoOf(kits, c.asset); if (!g) return null; const o = new THREE.Mesh(g, this.mat); o.name = `Lake fleet ${c.asset}`; o.scale.setScalar(c.scale || 1); o.rotation.order = 'YXZ'; o.userData.bake = false; g.computeBoundingBox(); const len = (g.boundingBox.max.z - g.boundingBox.min.z) * (c.scale || 1), w = this._wake(len); this.group.add(o, w); return { c, o, w, at: null, v: 0, len }; }).filter(Boolean);
    this.boats = []; const by = new Map(); for (const c of this.c.sails || []) { const p = toLocal(c.lat, c.lon), n = low ? Math.ceil((c.count || 8) * .6) : c.count || 8, h = (c.headDeg || 0) * Math.PI / 180; for (let k = 0; k < n; k++) { const a = c.assets[k % c.assets.length], q = { c, k, n, x: p.x, z: p.z, dx: Math.sin(h), dz: -Math.cos(h) }; (by.get(a) || by.set(a, []).get(a)).push(q); } }
    for (const [a, list] of by) { const g = geoOf(kits, low ? `${a}-lod2` : `${a}-lod1`) || geoOf(kits, a); if (!g) continue; const m = new THREE.InstancedMesh(g, this.mat, list.length); m.name = `Lake fleet ${a}`; m.frustumCulled = false; m.castShadow = false; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.count = 0; this.group.add(m); this.boats.push({ m, list }); }
    this.tick(0);
  }
  /** its wake: two arms that spread and fade behind it, foam at the stern */
  _wake(len) {
    const g = new THREE.PlaneGeometry(46, 120, 1, 1).rotateX(-Math.PI / 2).translate(0, 0, 60 - len * .5), m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uT: { value: 0 }, uK: { value: 0 }, uL: { value: len } }, vertexShader: '#include <common>\n#include <logdepthbuf_pars_vertex>\nvarying vec2 vP; void main(){ vP = position.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);\n#include <logdepthbuf_vertex>\n}',
      fragmentShader: `#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform float uT, uK, uL; varying vec2 vP; float w_(vec2 p){ return sin(p.x * 2.1 + sin(p.y * .9 + uT)) * sin(p.y * 1.3 - uT * 2.2) * .5 + .5; }
        void main(){\n#include <logdepthbuf_fragment>\nfloat z = vP.y + uL * .5, x = abs(vP.x), arm = uL * .10 + z * .17, d = abs(x - arm), a = smoothstep(.5 + z * .022, 0., d) * smoothstep(0., 5., z) * exp(-z / 46.) * (.45 + .55 * w_(vP * .9)); float st = z - uL * .96; a += step(0., st) * smoothstep(uL * .10 + st * .02, 0., x) * exp(-st / 26.) * (.3 + .6 * w_(vP * 1.7)); a *= uK * smoothstep(23., 17., x) * smoothstep(118., 90., z); if (a < .01) discard; gl_FragColor = vec4(vec3(.93, .96, .97) * 1.25, min(.85, a));
        #include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` })); m.name = 'Lake fleet wake'; m.renderOrder = 3; m.userData.replaced = false; return m;
  }
  tick(dt, camera = null) {
    this.t += Math.min(.1, dt || 0); const eye = camera?.position, t = this.t, y = this.c.waterM, W = this.c.windDeg * Math.PI / 180, wx = -Math.sin(W), wz = Math.cos(W); if (eye) this.s = this.where?.(eye) ?? this.s;
    for (const p of this.pace) {
      const { c, o, w } = p, s = this.s; const near = s != null && s > c.fromM - 900 && s < c.toM + 700; o.visible = near; w.visible = near; if (!near) continue;
      const want = Math.max(c.fromM, Math.min(c.toM, s + (c.leadM ?? 40))); if (p.at == null || Math.abs(want - p.at) > 320 || !dt) { p.v = p.at == null || !dt ? 0 : p.v; p.at = want; } else { const v = Math.max(0, Math.min(17, (want - p.at) * .5)); p.v += Math.max(-2.2 * dt, Math.min(2.2 * dt, v - p.v)); p.at += p.v * dt; }
      const sg = c.side === 'left' ? -1 : 1, P = (m) => { const f = this.frameAt(m), l = laneAt(c, m) * sg; return [f.x - f.fz * l, f.z + f.fx * l]; }, a = P(p.at - 24), b = P(p.at + 24), q = P(p.at), yaw = Math.atan2(-(b[0] - a[0]), -(b[1] - a[1])), rides = p.at > c.fromM + 1 && p.at < c.toM - 1;
      o.position.set(q[0], y + .10 * Math.sin(t * .9), q[1]); o.rotation.set(.012 * Math.sin(t * .8), yaw, .022 * Math.sin(t * .63)); w.position.set(q[0], y + .16, q[1]); w.rotation.y = yaw; w.material.uniforms.uT.value = t % 600; const k = w.material.uniforms.uK; k.value += ((rides ? 1 : 0) - k.value) * Math.min(1, (dt || 1) * 1.2);
    }
    const M = this._M ||= new THREE.Matrix4(), Q = this._Q ||= new THREE.Quaternion(), E = this._E ||= new THREE.Euler(0, 0, 0, 'YXZ'), V = this._V ||= new THREE.Vector3(), K = this._K ||= new THREE.Vector3();
    for (const { m, list } of this.boats) {
      let i = 0; for (const q of list) {
        if (eye && (q.x - eye.x) ** 2 + (q.z - eye.z) ** 2 > 3200 ** 2) continue; const u = onCourse(t, q.k, q.n, q.c), ca = Math.cos(u.a), sa = Math.sin(u.a), hx = q.dx * ca - q.dz * sa, hz = q.dz * ca + q.dx * sa, lee = hx * wz - hz * wx, k = q.c.scale || 1;
        E.set(.02 * Math.sin(t * .9 + q.k), Math.atan2(-hx, -hz), Math.max(-1, Math.min(1, lee * 1.6)) * this.c.heelDeg * Math.PI / 180 * (1 + .18 * Math.sin(t * .5 + q.k * 1.7))); V.set(q.x + q.dx * u.u - q.dz * u.v, y - .1 + .07 * Math.sin(t * 1.1 + q.k), q.z + q.dz * u.u + q.dx * u.v); m.setMatrixAt(i++, M.compose(V, Q.setFromEuler(E), K.setScalar(k)));
      }
      m.count = i; m.visible = i > 0; m.instanceMatrix.needsUpdate = true;
    }
  }
  dispose() { this.group.removeFromParent(); this.mat.dispose(); for (const p of this.pace) { p.w.geometry.dispose(); p.w.material.dispose(); } for (const { m } of this.boats) m.dispose(); }
}
