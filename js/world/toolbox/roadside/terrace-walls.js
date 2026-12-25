// The stone walls that hold up a mountain road on its falling side: a coped parapet at the road's edge, a leaning face of laid stone down to the slope below, piers at even steps. Drawn far off too, so that a stack of bends reads as one sight. [stelvio treatment, 25 Dec 2026]
//
//   scene "terraceWalls": [{ "fromM", "toM", "side": "fall" (whichever side the land falls on, metre by metre) | "left" | "right", "offM": how far from the road's middle its inner face stands, 4.7; "parapetM": its height over the road, .72; "thickM": .46;
//     "minDropM": no wall where the land lies less than this below the road, .9; "maxM": its face no higher than this, 9; "pierM": a pier every so many metres, 9 (0: none); "color", "cope": its stone and its coping; "snow": 0–1 how much of the coping lies under snow; "gaps": [[fromM, toM], …] left open }]
//   const T = new TerraceWalls(parent, list, { frameAt, heightAt, end, low })      T.dispose()
// It follows the app's own road line and keeps out of every other leg of the road. One draw each 1,500 m, both sides together.
import * as THREE from '../../../../vendor/three.js';

const STEP = 2, CHUNK = 1500, ez = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, hash = (n) => { let q = Math.imul(n | 0, 374761393) ^ 0x5bd1e995; q = Math.imul(q ^ (q >>> 13), 1274126177); return ((q ^ (q >>> 16)) >>> 0) / 4294967295; };
/** runs of metres where a wall stands, short gaps closed, short pieces left out        pure */
export function runsOf(on, { close = 5, least = 8 } = {}) { const a = on.slice(); for (let i = 0; i < a.length;) { if (a[i]) { i++; continue; } let j = i; while (j < a.length && !a[j]) j++; if (i > 0 && j < a.length && j - i <= close) a.fill(true, i, j); i = j; } const out = []; for (let i = 0; i < a.length;) { if (!a[i]) { i++; continue; } let j = i; while (j < a.length && a[j]) j++; if (j - i >= least) out.push([i, j - 1]); i = j; } return out; }

export class TerraceWalls {
  constructor(parent, list, { frameAt, heightAt, end, low = false }) {
    this.group = new THREE.Group(); this.group.name = 'Terrace walls'; parent.add(this.group); this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .92, metalness: 0 }); const chunks = new Map(), step = low ? 4 : STEP;
    const road = new Map(), key = (x, z) => `${Math.floor(x / 20)},${Math.floor(z / 20)}`; for (let s = 0; s < end; s += 3) { const f = frameAt(s), k = key(f.x, f.z); (road.get(k) || road.set(k, []).get(k)).push([f.x, f.z, s]); }
    const other = (x, z, s) => { let d = 99; for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (const q of road.get(`${Math.floor(x / 20) + i},${Math.floor(z / 20) + j}`) || []) if (Math.abs(q[2] - s) > 14) d = Math.min(d, Math.hypot(q[0] - x, q[1] - z)); return d; };
    // (the road's own frames turn in steps at its points: the wall goes by the way between two metres before and after)
    const way = (s) => { const p = frameAt(s), a = frameAt(Math.max(0, s - 3)), b = frameAt(Math.min(end, s + 3)), x = b.x - a.x, z = b.z - a.z, d = Math.hypot(x, z) || 1; return { x: p.x, y: p.y, z: p.z, fx: x / d, fz: z / d }; };
    for (const q of list || []) for (const sd of q.side === 'left' ? [-1] : q.side === 'right' ? [1] : [1, -1]) {
      const off = q.offM ?? 4.7, thick = q.thickM ?? .46, par = q.parapetM ?? .72, R = [], base = new THREE.Color(q.color || '#6f6c67'), cope = new THREE.Color(q.cope || '#8d8a84'), white = new THREE.Color('#e9eef4');
      for (let s = Math.max(2, q.fromM); s <= Math.min(end - 2, q.toM); s += step) {
        const f = way(s), at = (l) => [f.x - f.fz * sd * l, f.z + f.fx * sd * l], g = Math.min(heightAt(...at(off + thick + .7)), heightAt(...at(off + thick + 2.2))), far = heightAt(...at(off + 6)); const clear = other(...at(off + thick), s) > 4.3;
        R.push({ s, f, at, g, on: clear && f.y - Math.min(g, far) > (q.minDropM ?? .9) && !q.gaps?.some(([a, b]) => s > a && s < b) });
      }
      for (const [i0, i1] of runsOf(R.map((r) => r.on), { close: Math.round(10 / step), least: Math.round(14 / step) })) for (let c = Math.floor(R[i0].s / CHUNK); c <= Math.floor(R[i1].s / CHUNK); c++) {
        const M = chunks.get(c) || chunks.set(c, { P: [], N: [], C: [], I: [] }).get(c), put = (x, y, z, nx, ny, nz, k) => { M.P.push(x, y, z); M.N.push(nx, ny, nz); M.C.push(k.r, k.g, k.b); return M.P.length / 3 - 1; }, col = new THREE.Color();
        let had = -1; const from = Math.max(i0, R.findIndex((r) => r.s >= c * CHUNK) - 1), to = Math.min(i1, R.findLastIndex((r) => r.s < (c + 1) * CHUNK));
        for (let i = Math.max(from, i0); i <= to; i++) {
          const { s, f, at, g } = R[i], rx = -f.fz * sd, rz = f.fx * sd, foot = Math.max(f.y - (q.maxM ?? 9), Math.min(g, f.y)) - 1.1, hi = f.y + par * ez(0, 4, Math.min(s - R[i0].s, R[i1].s - s) + 1.4), lean = .13, tone = .90 + .2 * hash(Math.round(s / 6) + sd * 77), low_ = off + thick + (f.y - foot) * lean;
          const lip = .09, ring = [[off - lip, hi - .16, -1, 0, cope], [off - lip, hi, -1, 0, cope], [off - lip, hi, 0, 1, cope], [off + thick + lip, hi, 0, 1, cope], [off + thick + lip, hi, 1, 0, cope], [off + thick + lip, hi - .16, 1, 0, cope], [off, hi - .16, -1, 0, base], [off, f.y - .35, -1, 0, base], [off + thick, hi - .16, 1, .12, base], [off + thick + (hi - f.y) * .05 + .3, f.y - 1.4, 1, .12, base], [low_, foot, 1, .12, base]];
          const b0 = M.P.length / 3; ring.forEach(([l, y, n, up, k], j) => { const [x, z] = at(l); col.copy(k).multiplyScalar(tone * (j === 10 ? .72 : j === 8 ? .84 : 1)); if (q.snow && (j > 0 && j < 5)) col.lerp(white, q.snow * ez(.18, .5, hash(Math.round(s / 5) + 9))); put(x, y, z, rx * n, up, rz * n, col); });
          if (had >= 0) for (const [a, b] of [[0, 1], [2, 3], [4, 5], [7, 6], [8, 9], [9, 10]]) { const p = had + a, r = had + b, u = b0 + a, v = b0 + b; if (sd > 0) M.I.push(p, r, u, r, v, u); else M.I.push(p, u, r, r, u, v); }
          for (const [end_, j] of [[i === i0, -1], [i === i1, 1]]) if (end_) { const e = M.P.length / 3; for (const [l, y] of [[off, foot], [off, hi], [off + thick, hi], [low_, foot]]) { const [x, z] = at(l); put(x, y, z, f.fx * j, 0, f.fz * j, base); } const w = sd * j > 0; M.I.push(...(w ? [e, e + 2, e + 1, e, e + 3, e + 2] : [e, e + 1, e + 2, e, e + 2, e + 3])); }
          had = b0;
          // a pier on the face
          if (q.pierM !== 0 && !low && f.y - foot > 2.6 && Math.floor(s / (q.pierM ?? 9)) !== Math.floor((s - step) / (q.pierM ?? 9))) { const w = .5, top = f.y - .25, o = .42, e = M.P.length / 3, A = (l, y, t) => { const [x, z] = at(l); return [x + f.fx * t, y, z + f.fz * t]; }, t0 = off + thick + .02, b1 = low_ + o; for (const [pts, n] of [[[A(t0 + o, top, -w), A(t0 + o, top, w), A(b1, foot, w), A(b1, foot, -w)], [rx, .1, rz]], [[A(t0, top, -w), A(t0 + o, top, -w), A(b1, foot, -w), A(low_, foot, -w)], [-f.fx, 0, -f.fz]], [[A(t0 + o, top, w), A(t0, top, w), A(low_, foot, w), A(b1, foot, w)], [f.fx, 0, f.fz]], [[A(t0, top + .2, -w), A(t0, top + .2, w), A(t0 + o, top, w), A(t0 + o, top, -w)], [0, 1, 0]]]) { const v = M.P.length / 3; col.copy(base).multiplyScalar(tone * 1.06); pts.forEach((p) => put(...p, ...n, col)); const a = new THREE.Vector3(...pts[0]), u = new THREE.Vector3(...pts[1]).sub(a), y = new THREE.Vector3(...pts[2]).sub(a); M.I.push(...(u.cross(y).dot(new THREE.Vector3(...n)) > 0 ? [v, v + 1, v + 2, v, v + 2, v + 3] : [v, v + 2, v + 1, v, v + 3, v + 2])); } void e; }
        }
      }
    }
    for (const [c, M] of chunks) { if (!M.I.length) continue; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(M.P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(M.N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(M.C, 3)); g.setIndex(M.I); g.computeBoundingSphere(); const m = new THREE.Mesh(g, this.mat); m.name = `Terrace walls (abutment) ${c * 1.5} km`; m.castShadow = m.receiveShadow = true; this.group.add(m); }
  }
  dispose() { this.group.traverse((o) => o.geometry?.dispose()); this.mat.dispose(); this.group.removeFromParent(); }
}
