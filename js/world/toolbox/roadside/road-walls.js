// Toolbox roadside: retaining walls that follow the road, with graffiti. [km18 feel, 13 Dec 2026]
//
// Street View at La curva de San Ignacio (KM 18, 2.95 km): a long concrete retaining wall beside the road, painted end to
// end with graffiti. A Blender piece is straight and would cut the bend, so the wall is built here along the drawn road
// (roadFrame), between two distances, on one side, a set distance beyond the road's edge.
//
//   "roadWalls": [ { "fromM": 2880, "toM": 3020, "side": -1, "offM": 1.4, "heightM": 2.8, "graffiti": 0.85, "seed": 7 } ]
//     side      −1 / +1: the road frame's lateral sign (−1 is the rider's left)
//     offM      the wall's face, metres beyond the road's edge (behind a walk, if there is one)
//     graffiti  0–1: how much of the face is painted (pieces: bubble letters with an outline and a highlight; tags: thin
//               strokes) — invented shapes and no words, drawn into vertex colours on a 15 cm grid; 0 = plain concrete
// Runs of one colour along a row are merged (≤ 1.2 m, so the face still follows the bend). One mesh per wall.
import * as THREE from '../../../../vendor/three.js';
import { roadFrame } from './details.js';
import { randomSequence } from '../core/random.js';

const ROAD_HALF = 3.5, CELL = .15, MAX_RUN = 8;
const CONC = [[.62, .61, .58], [.58, .57, .54], [.65, .64, .61], [.55, .55, .52]];
const FILLS = [[.95, .78, .12], [.18, .55, .85], [.86, .25, .32], [.32, .72, .38], [.93, .45, .62], [.55, .32, .78], [.96, .55, .18], [.2, .75, .78]];
const INK = [.07, .07, .08], WHITE = [.94, .94, .92];

/** The face as a colour grid (rows bottom to top) — concrete, stains, pieces and tags. */
export function graffitiGrid(nx, ny, amount, rand) {
  const g = new Array(nx * ny);
  for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) {
    const c = CONC[(Math.floor(x / 8) + (y > ny * .5 ? 1 : 0)) % CONC.length];
    const stain = y < 3 ? .82 : 1;   // the damp foot of the wall
    g[y * nx + x] = [c[0] * stain, c[1] * stain, c[2] * stain];
  }
  if (!(amount > 0)) return g;
  const paint = (x, y, col) => { if (x >= 0 && x < nx && y >= 0 && y < ny) g[y * nx + x] = col; };
  // pieces: a run of 3–6 overlapping round "letters", filled, outlined in ink, a white highlight top-left
  for (let x0 = 2 + Math.floor(rand() * 10); x0 < nx - 10; x0 += 10 + Math.floor(rand() * 26)) {
    if (rand() > amount) continue;
    const fill = FILLS[Math.floor(rand() * FILLS.length)], n = 3 + Math.floor(rand() * 4);
    const cy = ny * (.35 + rand() * .25), ry = ny * (.18 + rand() * .14);
    const blobs = [];
    let x = x0;
    for (let k = 0; k < n; k++) { const rx = 2.5 + rand() * 3.2; blobs.push([x + rx, cy + (rand() - .5) * ry * .5, rx, ry * (.8 + rand() * .4)]); x += rx * (1.3 + rand() * .4); }
    const inside = (px, py, grow = 0) => blobs.some(([bx, by, rx, ry2]) => ((px - bx) / (rx + grow)) ** 2 + ((py - by) / (ry2 + grow)) ** 2 <= 1);
    for (let py = 0; py < ny; py++) for (let px = Math.floor(x0); px < Math.ceil(x + 2) && px < nx; px++) {
      if (inside(px, py)) paint(px, py, inside(px, py, -1.4) ? fill : INK);
      else if (inside(px, py, .9)) paint(px, py, INK);
    }
    for (const [bx, by, rx, ry2] of blobs) paint(Math.round(bx - rx * .4), Math.round(by + ry2 * .45), WHITE);
  }
  // tags: thin random-walk strokes in ink or white, a hand's height up
  const tags = Math.round(nx / 30 * amount);
  for (let t = 0; t < tags; t++) {
    let x = rand() * nx, y = ny * (.2 + rand() * .45);
    const col = rand() < .7 ? INK : WHITE, len = 12 + rand() * 20;
    let dx = 1, dy = (rand() - .5) * 2;
    for (let i = 0; i < len; i++) { paint(Math.round(x), Math.round(y), col); x += dx * .8; y += dy * .8; dy += (rand() - .5) * 1.4; dy = Math.max(-1.6, Math.min(1.6, dy)); if (y < 2 || y > ny - 3) dy = -dy; }
  }
  return g;
}

export class RoadWalls {
  constructor(parent, route, index, landscape, walls = []) {
    this.group = new THREE.Group(); this.group.name = 'Road walls'; parent.add(this.group);
    this.material = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .92, metalness: 0, side: THREE.DoubleSide });
    this.meshes = [];
    const end = (route.turnS || route.total) - 2;
    for (const w of [].concat(walls || [])) {
      const from = Math.max(0, w.fromM), to = Math.min(end, w.toM); if (!(to > from)) continue;
      const side = w.side < 0 ? -1 : 1, lat = side * (ROAD_HALF + (w.offM ?? 1)), H = w.heightM ?? 2.6, T = .3;
      const nx = Math.max(2, Math.round((to - from) / CELL)), ny = Math.max(2, Math.round(H / CELL));
      const grid = graffitiGrid(nx, ny, w.graffiti ?? 0, randomSequence(w.seed ?? 7));
      const P = [], C = [], N = [];
      const quad = (a, b, c, d, col) => {
        const ux = b.x - a.x, uy = b.y - a.y, uz = b.z - a.z, vx = d.x - a.x, vy = d.y - a.y, vz = d.z - a.z;
        let nx2 = uy * vz - uz * vy, ny2 = uz * vx - ux * vz, nz2 = ux * vy - uy * vx; const L = Math.hypot(nx2, ny2, nz2) || 1;
        for (const v of [a, b, c, a, c, d]) { P.push(v.x, v.y, v.z); N.push(nx2 / L, ny2 / L, nz2 / L); C.push(col[0], col[1], col[2]); }
      };
      // the wall's line, cell by cell: its foot at the road's height (10 cm under), its top level with it
      const line = [];
      for (let i = 0; i <= nx; i++) { const f = roadFrame(route, index, from + i * CELL, lat); line.push(f.position); }
      const at = (i, j, out = 0) => { const p = line[i]; const f = out ? roadFrame(route, index, from + i * CELL, lat + side * out).position : p; return { x: f.x, y: p.y - .1 + j * CELL, z: f.z }; };
      // the face (toward the road), runs of one colour merged along each row
      for (let j = 0; j < ny; j++) {
        for (let i = 0; i < nx;) {
          const col = grid[j * nx + i]; let e = i + 1;
          while (e < nx && e - i < MAX_RUN && grid[j * nx + e] === col) e++;
          const a = at(i, j), b = at(e, j), c = at(e, j + 1), d = at(i, j + 1);
          if (side > 0) quad(b, a, d, c, col); else quad(a, b, c, d, col);
          i = e;
        }
      }
      // the cap and the back (plain), in 1.2 m pieces
      const cap = CONC[0], back = CONC[3];
      for (let i = 0; i < nx; i += MAX_RUN) {
        const e = Math.min(nx, i + MAX_RUN);
        const a = at(i, ny), b = at(e, ny), c = at(e, ny, T), d = at(i, ny, T);
        if (side > 0) quad(b, a, d, c, cap); else quad(a, b, c, d, cap);
        const p = at(i, 0, T), q = at(e, 0, T);
        if (side > 0) quad(p, q, c, d, back); else quad(q, p, d, c, back);
      }
      // the ends
      for (const i of [0, nx]) {
        const a = at(i, 0), b = at(i, 0, T), c = at(i, ny, T), d = at(i, ny);
        if ((i === 0) === (side > 0)) quad(a, b, c, d, cap); else quad(b, a, d, c, cap);
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
      g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
      g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3));
      g.computeBoundingSphere();
      const m = new THREE.Mesh(g, this.material); m.name = `Road wall ${(from / 1000).toFixed(2)} km`;
      m.receiveShadow = true; m.castShadow = true;
      this.group.add(m); this.meshes.push(m);
    }
    this.reach = 1400;
  }

  cull(cx, cz) {
    for (const m of this.meshes) { const b = m.geometry.boundingSphere; m.visible = Math.hypot(b.center.x - cx, b.center.z - cz) - b.radius < this.reach; }
  }

  dispose() { for (const m of this.meshes) m.geometry.dispose(); this.material.dispose(); this.group.removeFromParent(); }
}
