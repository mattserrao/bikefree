// People at work among the bushes of a tea garden (or in any crop up to the waist): small groups who pluck, straighten up and bend again, each in a rhythm of her own. [nuwaraeliya treatment, 26 Dec 2026]
//
//   scene "teaPickers": { "assets": [models of the scene's kits, front −z, a "-lod1" beside each: arms reach forward past z −.3], "sizeK": 1.15, "reachM": 420,
//     "spots": [{ "atM", "side", "lat": m from the road's middle, "count": 6, "spreadM": 10, "sinkM": .12 (how far their feet stand between the bushes) }] }
//   const T = new TeaPickers(parent, cfg, { frameAt, heightAt, kits, low })      T.tick(dt, camera) · T.dispose()
// One draw a model while a group is in reach, moved in the shader. Set down on the ground once. Silent.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { anchor } from '../core/shader-patch.js';

/** Where a group stands: loosely side by side along the rows, never nearer the road than 9 m        pure: [{ x, z, yaw }] */
export function spotsOf(c, f, seed = 1) {
  const R = randomSequence(4111 + seed * 7), sg = c.side === 'left' ? -1 : 1, n = c.count || 6, w = c.spreadM || 10, out = [];
  for (let q = 0; out.length < n && q < n * 40; q++) { const along = (R() * 2 - 1) * w, off = Math.max(9, (c.lat || 14) + (R() * 2 - 1) * w * .45), x = f.x + f.fx * along - f.fz * off * sg, z = f.z + f.fz * along + f.fx * off * sg; if (out.some((o) => Math.hypot(o.x - x, o.z - z) < 1.7)) continue; out.push({ x, z, yaw: Math.atan2(-(-f.fz * sg), -(f.fx * sg)) + (R() - .5) * 2.4 + (R() < .3 ? Math.PI : 0) }); }
  return out;
}
export class TeaPickers {
  constructor(parent, cfg, { frameAt, heightAt, kits, low = false }) {
    this.cfg = cfg; this.group = new THREE.Group(); this.group.name = 'Tea pickers'; parent.add(this.group); this.n = 0; const T = this.uT = { value: 0 }, mat = this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9, metalness: 0 });
    mat.onBeforeCompile = (s) => { s.uniforms.uPickT = T; s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nuniform float uPickT; attribute float aPhase;').replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
      { float up = smoothstep(.82, .98, sin(uPickT * .37 + aPhase * 9.)), t = uPickT * 5.2 + aPhase * 40., arm = smoothstep(-.28, -.62, position.z) * step(.86, position.y) * step(position.y, 1.2), high = smoothstep(.75, 1.7, position.y); transformed.z += high * (.13 * up - .025 * sin(uPickT * .9 + aPhase * 20.)); transformed.y += arm * (.045 * sin(t + step(0., position.x) * 2.6) * (1. - up) + .10 * up); transformed.x += arm * .05 * sin(t * .5 + step(0., position.x) * 2.) + high * .03 * sin(uPickT * .6 + aPhase * 12.); }`); }; mat.customProgramCacheKey = () => 'tea-pickers-1';
    this.sets = (cfg.spots || []).map((c, i) => {
      const f = frameAt(c.atM), P = spotsOf({ ...c, count: low ? Math.ceil((c.count || 6) / 2) : c.count }, f, i), R = randomSequence(91 + i), by = new Map(); P.forEach((p, k) => { const a = cfg.assets[(k + i) % cfg.assets.length]; (by.get(a) || by.set(a, []).get(a)).push(p); });
      const meshes = [...by].map(([a, L]) => { const near = kits?.get(a), far = kits?.get(`${a}-lod1`) || near; if (!near) { console.warn(`teaPickers: no model ${a}`); return null; } const give = (g) => { const q = new THREE.BufferGeometry(); q.index = g.index; for (const k in g.attributes) q.setAttribute(k, g.attributes[k]); q.setAttribute('aPhase', new THREE.InstancedBufferAttribute(new Float32Array(L.map(() => R())), 1)); return q; }, G = [give(near), give(far)], m = new THREE.InstancedMesh(low ? G[1] : G[0], mat, L.length), M = new THREE.Matrix4(), S = new THREE.Vector3(), q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0); L.forEach((p, k) => { const s = (cfg.sizeK ?? 1.1) * (.94 + .12 * R()); M.compose(new THREE.Vector3(p.x, heightAt(p.x, p.z) - (c.sinkM ?? .12), p.z), q.setFromAxisAngle(Y, p.yaw), S.setScalar(s)); m.setMatrixAt(k, M); }); m.name = 'Tea pickers'; m.castShadow = true; m.receiveShadow = true; m.visible = false; m.userData.G = G; m.computeBoundingSphere(); this.group.add(m); return m; }).filter(Boolean);
      return { x: f.x, z: f.z, meshes };
    }); this.low = low;
  }
  tick(dt, camera) { this.uT.value = (this.uT.value + (dt || 0)) % 6000; if (this.n++ % 10) return; const c = camera?.position || camera; if (!c) return; for (const s of this.sets) { const d = Math.hypot(s.x - c.x, s.z - c.z), on = d < (this.cfg.reachM ?? 420); for (const m of s.meshes) { m.visible = on; const g = m.userData.G[d > 90 || this.low ? 1 : 0]; if (m.geometry !== g) m.geometry = g; m.castShadow = d < 90; } } }
  dispose() { for (const s of this.sets) for (const m of s.meshes) { m.userData.G.forEach((g) => g.dispose()); m.dispose(); } this.mat.dispose(); this.group.removeFromParent(); }
}
