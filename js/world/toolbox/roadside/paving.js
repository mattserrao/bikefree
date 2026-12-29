// [italy, 15 Dec] A town's paved ground (scene "paving": [{ fromM, toM, reachM, color, pattern }]): the lanes, squares and promenades
// beside the road, laid as a draped surface of stone slabs or brick over the ground — between the houses, under the road's own
// edge. landscape.pavedAt (real-terrain.js) keeps trees, grass and flowers off the same ground; this draws the stone.
//
// One mesh per 400 m of road, so what is behind the rider is not drawn; heights come from the landscape, a few centimetres up.
import * as THREE from '../../../../vendor/three.js';
import { pavedGround } from '../materials/paved-ground.js';
import { randomSequence } from '../core/random.js';

const CHUNK = 400, LIFT = .07, TILE_M = { slab: 4, brick: 3.2, sett: 3, plain: 6, lawn: 7 };   // (lawn: mown grass, a park's [tokyo's park]; [france] sett: small granite cubes in fans' place, coursed; plain: asphalt or rolled gravel)

/** A tiling grey-scale stone pattern (its colour comes from the scene): long slabs laid in courses, or herringbone brick. */
function pattern(kind) {
  const S = 512, cv = document.createElement('canvas'); cv.width = cv.height = S;
  const g = cv.getContext('2d'), R = randomSequence(kind === 'brick' ? 71 : 37);
  g.fillStyle = kind === 'brick' ? '#a59c94' : '#a39f98'; g.fillRect(0, 0, S, S);
  const stone = (x, y, w, h, spread) => {
    const v = 226 + (R() - .5) * spread | 0; g.fillStyle = `rgb(${v},${v - 2},${v - 5})`;
    for (const dx of [0, -S, S]) for (const dy of [0, -S, S]) g.fillRect(x + dx + 1.2, y + dy + 1.2, w - 2.4, h - 2.4);
  };
  if (kind === 'brick') {
    const u = 32;   // herringbone: 1 × 2 bricks on a grid that repeats every four cells
    for (let j = 0; j < S / u; j++) for (let i = 0; i < S / u; i++) {
      const k = (i - j + 64) % 4;
      if (k === 0) stone(i * u, j * u, u * 2, u, 46); else if (k === 2) stone(i * u, j * u - u, u, u * 2, 46);
    }
  } else if (kind === 'plain') {
    g.fillStyle = '#dcdad6'; g.fillRect(0, 0, S, S);
    for (let k = 0; k < 9000; k++) { const v = 200 + R() * 50 | 0; g.fillStyle = `rgba(${v},${v},${v},.5)`; g.fillRect(R() * S, R() * S, 2, 2); }
  } else if (kind === 'lawn') {
    g.fillStyle = '#c4c4c4'; g.fillRect(0, 0, S, S); for (let k = 0; k < 90; k++) { const v = 170 + R() * 70 | 0, r = 24 + R() * 50, x = R() * S, y = R() * S; for (const dx of [0, -S, S]) for (const dy of [0, -S, S]) { const q = g.createRadialGradient(x + dx, y + dy, 0, x + dx, y + dy, r); q.addColorStop(0, `rgba(${v},${v + 6},${v - 18},.35)`); q.addColorStop(1, `rgba(${v},${v + 6},${v - 18},0)`); g.fillStyle = q; g.fillRect(x + dx - r, y + dy - r, r * 2, r * 2); } }
    for (let k = 0; k < 26000; k++) { const v = 120 + R() * 135 | 0, x = R() * S, y = R() * S, a = R() * 6.28, l = 2 + R() * 5; g.strokeStyle = `rgba(${v},${v + 8 > 255 ? 255 : v + 8},${v - 25 < 0 ? 0 : v - 25},.5)`; g.lineWidth = .8; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
  } else if (kind === 'sett') {
    const rows = 22, h = S / rows;
    for (let j = 0; j < rows; j++) { const o = (j % 2) * 14 + R() * 6, n = 17, w = S / n; for (let i = 0; i < n; i++) stone((i * w + o) % S, j * h, w, h, 58); }
  } else {
    const rows = 8, h = S / rows;
    for (let j = 0; j < rows; j++) {
      const cuts = [0]; while (cuts[cuts.length - 1] < S - 70) cuts.push(cuts[cuts.length - 1] + 78 + R() * 80);
      cuts[cuts.length - 1] = S; const o = R() * S;
      for (let i = 0; i + 1 < cuts.length; i++) stone((cuts[i] + o) % S, j * h, cuts[i + 1] - cuts[i], h, 34);
    }
  }
  const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}

export class Paving {
  constructor(parent, landscape, route, index, list, { low = false } = {}) {
    this.group = new THREE.Group(); this.group.name = 'Paving'; parent.add(this.group);
    this.owned = []; this.parts = []; this.tris = 0;
    const own = Math.min(...list.map((p) => p.cellM || 2.5)), cell = Math.max(own, low ? 4 : 0),   // ([france] cellM: a flat city's whole ride, coarser)
       chunks = new Map(), total = (route.turnS || route.total) - .5;
    const seen = new Set(), H = new Map();
    const h = (i, j) => { const k = `${i},${j}`; let v = H.get(k); if (v === undefined) H.set(k, v = landscape.heightAt(i * cell, j * cell)); return v; };
    // [sleepy hollow, third round] flush [from, to] (metres of the ride): there never lower than the engine brings the ground up to beside the road (it came through the setts): level to 5.9 m out, then falling to the gutter
    const floor = (x, z, [a0, a1]) => { const n = index.nearest(x, z, 14); if (!n) return -1e9; let a = n.i, best = 1e9, y = 0, d = 0; for (const k of [a - 1, a]) { if (k < 0 || k + 1 >= index.xs.length) continue; const ux = index.xs[k + 1] - index.xs[k], uz = index.zs[k + 1] - index.zs[k], t = Math.max(0, Math.min(1, ((x - index.xs[k]) * ux + (z - index.zs[k]) * uz) / (ux * ux + uz * uz || 1))), e = Math.hypot(x - index.xs[k] - ux * t, z - index.zs[k] - uz * t); if (e < best) { best = d = e; a = k; y = route.ele[k] + (route.ele[k + 1] - route.ele[k]) * t; } } const s = route.dist[a], k = Math.max(0, Math.min(1, (s - a0) / 10, (a1 - s) / 10 + 1)); return d < 10.5 && k > 0 ? y - .09 - .145 * Math.max(0, Math.min(2.1, d - 5.9)) - .5 * (1 - k) : -1e9; };
    for (const p of list) {
      if (p.mesh === false) continue;
      const reach = p.reachM || 30, n = Math.ceil(reach / cell), kind = p.pattern || 'slab', col = new THREE.Color(p.color || '#b5a48c');
      // the road's samples in the stretch: every cell near one, once
      for (let a = 0; a < route.dist.length; a++) {
        const s = route.dist[a]; if (s < p.fromM || s > p.toM || s > total) continue;
        const ci = Math.round(index.xs[a] / cell), cj = Math.round(index.zs[a] / cell), key = `${kind}|${Math.floor(s / CHUNK)}`;
        for (let i = ci - n; i <= ci + n; i++) for (let j = cj - n; j <= cj + n; j++) {
          const id = `${i},${j}`; if (seen.has(id)) continue;
          const x = (i + .5) * cell, z = (j + .5) * cell;
          if (Math.hypot(x - index.xs[a], z - index.zs[a]) > reach || landscape.pavedAt(x, z) !== p) continue;
          seen.add(id);
          const q = [h(i, j), h(i + 1, j), h(i, j + 1), h(i + 1, j + 1)];
          if (Math.max(...q) - Math.min(...q) > cell * .62) continue;   // (a bank is a bank)
          const w = landscape.waterLevelAt?.(x, z); if (w != null && Math.min(...q) < w + .25) continue;
          let c = chunks.get(key); if (!c) chunks.set(key, c = { kind, pos: [], col: [], uv: [], idx: [], v: new Map() });
          const T = TILE_M[kind] || 4;
          const vert = (ii, jj) => {
            const k = `${ii},${jj}`; let v = c.v.get(k);
            if (v === undefined) {
              c.v.set(k, v = c.pos.length / 3); c.pos.push(ii * cell, Math.max(h(ii, jj), p.flush ? floor(ii * cell, jj * cell, p.flush) : -1e9) + LIFT, jj * cell); c.uv.push(ii * cell / T, jj * cell / T);
              const m = .93 + .12 * (.5 + .5 * Math.sin(ii * .7 + jj * 1.3) * Math.sin(ii * .23 - jj * .31)); c.col.push(col.r * m, col.g * m, col.b * m);
            }
            return v;
          };
          const A = vert(i, j), B = vert(i + 1, j), C = vert(i, j + 1), D = vert(i + 1, j + 1);
          c.idx.push(A, C, B, B, C, D);
        }
      }
    }
    const mats = new Map();
    const mat = (kind) => {
      if (!mats.has(kind)) {
        const map = pattern(kind), m = new THREE.MeshStandardMaterial({ map, vertexColors: true, roughness: .88, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 });
        pavedGround(m, kind === 'plain' ? 1 : .6);
        this.owned.push(map, m); mats.set(kind, m);
      }
      return mats.get(kind);
    };
    for (const [key, c] of chunks) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(c.pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c.col, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(c.uv, 2));
      g.setIndex(c.idx); g.computeVertexNormals(); g.computeBoundingSphere();
      const m = new THREE.Mesh(g, mat(c.kind)); m.name = `Paving ${key}`; m.receiveShadow = true; this.group.add(m); this.parts.push(m); this.owned.push(g); this.tris += c.idx.length / 3;
    }
  }

  cull(x, z, reach = 700) { for (const m of this.parts) { const b = m.geometry.boundingSphere; m.visible = Math.hypot(b.center.x - x, b.center.z - z) - b.radius < reach; } }

  dispose() { for (const o of this.owned) o.dispose(); this.group.removeFromParent(); }
}
