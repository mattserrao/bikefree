// A dry creek's bed of pale sand that winds across the road: ripples, a darker damp line in the middle, stones at its edges, bare of grass. [silverton treatment, 23 Dec 2026]
//
//   scene "dryCreeks": [{ "atM": where it meets the road, "widthM": 26, "reachM": how far out on each side, "bends": [[m along the road, wave length m, phase], …], "color": sand, "edge": the bank's earth, "roadM": half the width left free for the road, 5;
//     "turn": degrees its course is turned from square across the road, "sides": [-1, 1], "stepM": the length of its pieces, 3, "liftM": how far it lies over the ground, .1 (more for one seen from far above) }]
//   const C = new DryCreeks(parent, list, { frameAt, heightAt, low })      C.group · C.laid (what the engine keeps its land under) · C.dispose()
// The bed itself is cut in the ground beforehand (citylib/grid_edit.py; tools/silverton/ground.py for one). One draw for all of them.
import * as THREE from '../../../../vendor/three.js';

/** how far along the road the bed's middle has wandered, v metres out from it (0 at the road)        pure */
export const wander = (bends, v) => (bends || []).reduce((o, [a, l, p = 0]) => o + a * (Math.sin(v / l + p) - Math.sin(p)), 0);
const noise = (a, b) => { const x = Math.sin(a * 1.73 + b * .61) + Math.sin(a * .47 - b * 1.31 + 2) + Math.sin((a + b) * .29 + 5); return x / 3; };

export class DryCreeks {
  constructor(parent, list, { frameAt, heightAt, low = false }) {
    const P = [], C = [], I = [], sand = new THREE.Color(), edge = new THREE.Color(), c = new THREE.Color(), dl = low ? 6 : 3, N = low ? 8 : 14;
    for (const q of list) {
      const f0 = frameAt(q.atM), rt = (q.turn || 0) * Math.PI / 180, cs = Math.cos(rt), sn = Math.sin(rt), f = { x: f0.x, z: f0.z, fx: f0.fx * cs - f0.fz * sn, fz: f0.fz * cs + f0.fx * sn }, up = q.liftM ?? .1, step = q.stepM || dl, w = (q.widthM || 26) / 2, reach = q.reachM || 200, clear = q.roadM ?? 5; sand.set(q.color || '#d9b48a'); edge.set(q.edge || '#a5673f');
      for (const sd of q.sides || [-1, 1]) {
        let row = -1; for (let d = clear; d <= reach; d += step) {
          const v = sd * d, u0 = wander(q.bends, v), half = w * (.86 + .14 * noise(v * .11, 3)) * Math.min(1, (reach - d) / 40 + .02, clear > 20 ? (d - clear) / 130 + .02 : 1), o = P.length / 3;
          for (let i = 0; i <= N; i++) {
            const t = i / N * 2 - 1, u = u0 + t * half, x = f.x + f.fx * u - f.fz * v, z = f.z + f.fz * u + f.fx * v, a = Math.abs(t), r = noise(u * .9 + v * .12, v * .5), damp = Math.max(0, 1 - Math.abs(t - .35 * Math.sin(v / 31)) / .22);
            P.push(x, heightAt(x, z) + (a > .99 ? -.10 : up + .05 * r * (1 - a)), z); c.copy(sand).multiplyScalar(1 + .09 * r).lerp(edge, Math.max(0, a - .72) / .28 * .85 + damp * .26); C.push(c.r, c.g, c.b);
          }
          if (row >= 0) for (let i = 0; i < N; i++) { const a = row + i, b = o + i; if (sd > 0) I.push(a, a + 1, b, b, a + 1, b + 1); else I.push(a, b, a + 1, b, b + 1, a + 1); } row = o;
        }
      }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals();
    if (g.attributes.normal.getY(0) < 0) { for (let i = 0; i < I.length; i += 3) [I[i], I[i + 1]] = [I[i + 1], I[i]]; g.setIndex(I); g.computeVertexNormals(); }
    this.group = new THREE.Group(); this.group.name = 'Dry creeks'; this.mesh = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .97, metalness: 0 })); this.mesh.name = 'Dry creek sand'; this.mesh.receiveShadow = true; this.group.add(this.mesh); this.laid = [this.mesh]; parent.add(this.group);
  }
  dispose() { this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.group.removeFromParent(); }
}
