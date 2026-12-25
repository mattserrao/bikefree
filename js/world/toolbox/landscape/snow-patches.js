// What is left of the winter in early summer: fields of old snow lying on the ground beside a road, each following the slope under it, smooth on top, thin and gritty at its melting edge. [goingtothesun treatment, 24 Dec 2026]
//
//   scene "snowPatches": [{ "atM", "side": "left" | "right", "lat": its middle, metres from the road's middle, "longM": along the road, "wideM": across, "deepM": how thick in the middle, .6, "turn": degrees off the road's line, 0, "seed" }]
//   const S = new SnowPatches(parent, list, { frameAt, heightAt, low, gain })      S.group · S.tick(dt, camera) · S.dispose()
// It keeps 5 m clear of the road's middle. One draw for all that lie within 500 m of each other.
import * as THREE from '../../../../vendor/three.js';
import { chance, wave } from './bedrock.js';

/** How far the edge reaches at an angle, about 1        pure */
export const rim = (a, seed = 0) => 1 + .17 * Math.sin(3 * a + seed) + .10 * Math.sin(5 * a + seed * 2.3) + .05 * Math.sin(11 * a + seed * 1.7);
/** Its thickness from the middle (0) to the edge (1), as a share of the deepest: flat on top, rounded off, nothing at the edge        pure */
export const thick = (t) => Math.max(0, 1 - Math.min(1, t) ** 3) ** .7;

export class SnowPatches {
  constructor(parent, list, { frameAt, heightAt, low = false, gain = 1 }) {
    this.group = new THREE.Group(); this.group.name = 'Snow patches'; parent.add(this.group); this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .82, metalness: 0 }); this.mat.color.setScalar(gain);
    const snow = new THREE.Color('#e9eff6'), grit = new THREE.Color('#8f8a82'), c = new THREE.Color(), chunks = new Map(), n = low ? 6 : 14, k = low ? 20 : 56;
    list.forEach((q, qi) => {
      const f = frameAt(q.atM); if (!f) return; const sd = q.side === 'left' ? -1 : 1, T = (q.turn || 0) * Math.PI / 180, seed = q.seed ?? qi * 1.37, A = (q.longM ?? 24) / 2, B = (q.wideM ?? 12) / 2, deep = q.deepM ?? .6, key = Math.floor(q.atM / 500), G = chunks.get(key) || chunks.set(key, { p: [], c: [], i: [] }).get(key), b0 = G.p.length / 3;
      for (let j = 0; j <= n; j++) for (let i = 0; i < k; i++) {
        const t = j / n, a = i / k * 6.28319, r = t * rim(a, seed), u0 = Math.cos(a) * A * r, v0 = Math.sin(a) * B * r, u = u0 * Math.cos(T) - v0 * Math.sin(T), l = Math.max(5 + .5 * wave((q.atM + u0) / 5, 3), (q.lat ?? 16) + u0 * Math.sin(T) + v0 * Math.cos(T)), x = f.x + f.fx * u - f.fz * sd * l, z = f.z + f.fz * u + f.fx * sd * l;
        const y = heightAt(x, z) + deep * thick(t) * (.86 + .14 * wave(u0 / 4.3 + v0 / 6.1, qi)) + (j === n ? -.12 : .03 + .05 * wave(u0 / 1.7, qi + 5) * wave(v0 / 1.9, qi + 6)); G.p.push(x, y, z);
        const dirt = Math.min(.8, Math.max(0, (t - .80) / .20) * (.5 + .5 * wave(a * 7, qi)) * .9 + (chance(i, j, qi) > .985 ? .35 : 0) + .10 * Math.max(0, wave(u0 / 3 + v0 / 2.2, qi + 9))); c.copy(snow).lerp(grit, dirt); G.c.push(c.r, c.g, c.b);
      }
      for (let j = 0; j < n; j++) for (let i = 0; i < k; i++) { const p = b0 + j * k + i, r = b0 + j * k + (i + 1) % k, s = p + k, w = r + k; if (sd > 0) G.i.push(p, r, s, r, w, s); else G.i.push(p, s, r, r, s, w); }
    });
    for (const [key, G] of chunks) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(G.p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(G.c, 3)); g.setIndex(G.i); g.computeVertexNormals(); const N = g.attributes.normal; let up = 0; for (let i = 0; i < N.count; i++) up += N.getY(i); if (up < 0) { g.setIndex(G.i.map((_, i, a) => a[i - i % 3 + [0, 2, 1][i % 3]])); g.computeVertexNormals(); } g.computeBoundingSphere(); const m = new THREE.Mesh(g, this.mat); m.name = `Snow patches ${key}`; m.receiveShadow = true; m.castShadow = false; m.userData.engS = 1; m.userData.bake = false; this.group.add(m); }
  }
  tick(dt, camera) { const c = camera?.position; if (c) for (const m of this.group.children) { const s = m.geometry.boundingSphere; m.visible = Math.hypot(s.center.x - c.x, s.center.z - c.z) < s.radius + 1600; } }
  dispose() { for (const m of this.group.children) m.geometry.dispose(); this.mat.dispose(); this.group.removeFromParent(); }
}
