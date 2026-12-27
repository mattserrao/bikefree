// A field of sand dunes as one skin over the land, from a small file of heights: sharp crests near and far, no dune cut off by the coarse land, each one's foot run out into the plain. [merzouga treatment, 26 Dec 2026]
//
//   scene "duneField": { "file": "models/<route>/erg.bin.gz", "nearM": every corner up to so many metres, 300; "farM": every second one up to here, 1100 (every fourth past it); "color": the sand on phones, "#d99a68"; "phone": how bright it is there, 1 }
//   The file (tools/merzouga/dunes.py writes one): gzip of [uint32 length of the JSON][JSON, padded to 4][bytes]. JSON: { "at": [lat, lon] of its zero, "n": cells along a tile, "scale": metres a step, "base", "zero", "tiles": [[metres east, metres south, cell in metres, level, offset], …] }
//   A tile: (n + 3)² heights (int16, low bytes first, then high ones), each less its neighbours before it, one row more on every side than is drawn; then one bit a corner: nothing there.
//   const D = await duneField(parent, cfg, { toLocal, low, engine: true where the engine dresses it })      D.tick(dt, camera) · D.dispose()
// One draw for the whole field (and one a shadow map): its tiles are parts of a batch, those out of view left out. The land under it has to lie a little lower (the route's ground script sees to that).
import * as THREE from '../../../../vendor/three.js';

/** one tile's heights over the sea, m, and where there is none        pure */
export function readTile(J, t, bytes) {
  const w = J.n + 3, N = w * w, o = t[4], h = new Float32Array(N), hole = new Uint8Array(N), row = new Int32Array(w), pack = Math.ceil(w / 8);
  for (let j = 0; j < w; j++) { let run = 0; for (let i = 0; i < w; i++) { const k = j * w + i, d = ((bytes[o + k] | (bytes[o + N + k] << 8)) << 16) >> 16; run += d; row[i] += run; h[k] = (row[i] + t[3] + J.zero) * J.scale + J.base; hole[k] = (bytes[o + 2 * N + j * pack + (i >> 3)] >> (7 - (i & 7))) & 1; } }
  return { h, hole, w };
}
/** The corners and triangles of a tile when every `step`-th corner is kept. Slopes are read from the whole grid, so a tile looks alike at every distance and has no seam with its neighbour; its outermost row is turned down as an apron, which hides the crack between a fine tile and a coarse one.        pure */
export function tileMesh({ h, hole, w }, cell, step) {
  const n = w - 3, K = [0]; for (let i = 0; i <= n; i += step) K.push(i + 1); K.push(w - 1); const m = K.length, at = new Int32Array(m * m).fill(-1), pos = [], nor = [], idx = [], gone = (a, b) => hole[K[b] * w + K[a]];
  const add = (a, b) => { const q = b * m + a; if (at[q] >= 0) return at[q]; const edge = a === 0 || b === 0 || a === m - 1 || b === m - 1, i = Math.min(w - 2, Math.max(1, K[a])), j = Math.min(w - 2, Math.max(1, K[b])), k = j * w + i; let x = (h[k - 1] - h[k + 1]) / (2 * cell), z = (h[k - w] - h[k + w]) / (2 * cell); const l = Math.hypot(x, 1, z); pos.push((i - 1) * cell, h[k] - (edge ? .6 * cell * step + 1 : 0), (j - 1) * cell); nor.push(Math.round(x / l * 127), Math.round(127 / l), Math.round(z / l * 127), 0); return (at[q] = pos.length / 3 - 1); };
  for (let b = 0; b < m - 1; b++) for (let a = 0; a < m - 1; a++) { if (gone(a, b) || gone(a + 1, b) || gone(a, b + 1) || gone(a + 1, b + 1)) continue; const p = add(a, b), q = add(a + 1, b), r = add(a, b + 1), s = add(a + 1, b + 1), c = Math.abs(h[K[b] * w + K[a]] - h[K[b + 1] * w + K[a + 1]]) < Math.abs(h[K[b] * w + K[a + 1]] - h[K[b + 1] * w + K[a]]); if (c) idx.push(p, r, s, p, s, q); else idx.push(p, r, q, q, r, s); }      // (each square is cut the way its crest runs)
  return { pos: new Float32Array(pos), nor: new Int8Array(nor), idx: new Uint32Array(idx) };
}

export class DuneField {
  constructor(parent, cfg, data, { toLocal, low = false, engine = false }) {
    this.cfg = { nearM: 300, farM: 1100, ...cfg }; this.group = new THREE.Group(); this.group.name = 'Dune field'; parent.add(this.group);
    const n = new DataView(data.buffer, data.byteOffset).getUint32(0, true), J = JSON.parse(new TextDecoder().decode(data.subarray(4, 4 + n))), body = data.subarray(4 + n), O = toLocal(...J.at), steps = low ? [2, 4, 8] : [1, 2, 4], parts = [];
    for (const t of J.tiles) { const T = readTile(J, t, body), L = steps.map((s) => tileMesh(T, t[2], s)); if (L.every((q) => q.idx.length)) parts.push({ t, L }); }
    let v = 0, i = 0; for (const p of parts) for (const q of p.L) { v += q.pos.length / 3; i += q.idx.length; }
    const mat = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 }); mat.color.set(engine ? '#ffffff' : this.cfg.color || '#d99a68').multiplyScalar(engine ? 1 : this.cfg.phone ?? 1); mat.userData.overLand = true;
    const B = this.mesh = new THREE.BatchedMesh(parts.length, v, i, mat); B.name = 'Dune field'; B.sortObjects = false; B.receiveShadow = true; B.castShadow = !low; B.userData.bake = false; B.frustumCulled = false; const M = new THREE.Matrix4();
    this.tiles = parts.map(({ t, L }) => { const ids = L.map((q) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(q.pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(q.nor, 4, true)); g.setIndex(new THREE.BufferAttribute(q.idx, 1)); return B.addGeometry(g); }), id = B.addInstance(ids[2]), x = O.x + t[0], z = O.z + t[1], s = J.n * t[2]; B.setMatrixAt(id, M.makeTranslation(x, 0, z)); return { id, ids, x: x + s / 2, z: z + s / 2, r: s * .6, on: 2 }; });
    this.group.add(B);
  }
  tick(dt, camera) {
    const p = camera?.position || camera; if (!p) return; const q = this.cfg;
    for (const t of this.tiles) { const d = Math.max(0, Math.hypot(t.x - p.x, t.z - p.z) - t.r), k = d < q.nearM * (t.on === 0 ? 1.1 : 1) ? 0 : d < q.farM * (t.on === 1 ? 1.06 : 1) ? 1 : 2; if (k !== t.on) { t.on = k; this.mesh.setGeometryIdAt(t.id, t.ids[k]); } }
  }
  dispose() { this.mesh.dispose(); this.mesh.material.dispose(); this.group.removeFromParent(); }
}

export async function duneField(parent, cfg, o) {
  const res = await fetch(new URL(`../../../../${cfg.file}`, import.meta.url)); if (!res.ok) throw new Error(`${cfg.file}: ${res.status}`); let b = new Uint8Array(await res.arrayBuffer());
  if (b[0] === 0x1f && b[1] === 0x8b) b = new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  return new DuneField(parent, cfg, b, o);
}
