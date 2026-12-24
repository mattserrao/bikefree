// A concrete bridge cast in one long curve: a box girder that swells down to its piers and thins to the middle of each span, slanting sides under a thin overhanging deck, tall tapered piers, steel rails one sees the water through. [atlantic treatment, 23 Dec 2026]
//
//   scene "bridges": [{ "style": "haunch", "girder": { "midM": 2.6 how deep at mid-span, "pierM": 9 at a main pier, "sidePierM": 4 at the others, "wideM": 10.4 deck, "footM": 5.2 the box's underside }, "piers": [metres along], "mainPiers": [metres along] }]
//   girderParts(b, { frameAt, ground }) → { deck, rails } geometries, built once; ArchBridges (structures/arch-bridges.js) draws them in its own concrete and steel
import * as THREE from '../../../../vendor/three.js';

/** How deep the girder is at m: a parabola in every span, deepest over the piers        pure */
export function depthAt(m, b) {
  const g = b.girder, main = new Set(b.mainPiers || b.piers), K = [[b.fromM, g.midM], ...b.piers.map((q) => [q, main.has(q) ? g.pierM : g.sidePierM ?? g.pierM]), [b.toM, g.midM]]; let i = 0; while (i < K.length - 2 && m > K[i + 1][0]) i++;
  const [a, p] = K[i], [c, q] = K[i + 1], t = Math.max(0, Math.min(1, (m - a) / Math.max(1, c - a))), end0 = i === 0, end1 = i === K.length - 2; if (end0) return g.midM + (q - g.midM) * t ** 2; if (end1) return g.midM + (p - g.midM) * (1 - t) ** 2;
  return g.midM + (p - g.midM) * Math.max(0, 1 - 2 * t) ** 2 + (q - g.midM) * Math.max(0, 2 * t - 1) ** 2;
}

class Mesh {
  constructor() { this.P = []; this.N = []; }
  quad(a, b, c, d, n) { const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [d[0] - a[0], d[1] - a[1], d[2] - a[2]], k = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], out = k[0] * n[0][0] + k[1] * n[0][1] + k[2] * n[0][2] >= 0, o = out ? [0, 1, 2, 0, 2, 3] : [0, 2, 1, 0, 3, 2], p = [a, b, c, d]; for (const i of o) { this.P.push(...p[i]); this.N.push(...(n.length > 1 ? n[i] : n[0])); } }
  /** A closed outline carried along the frames F: O(i) → [[right, up] …]; every side keeps its own flat light across, smooth along. */
  sweep(F, O) {
    const at = (f, [r, u]) => [f.x - f.fz * r, f.y + u, f.z + f.fx * r]; for (let i = 0; i < F.length - 1; i++) { const A = O(i), B = O(i + 1), n = A.length; for (let j = 0; j < n; j++) { const k = (j + 1) % n, nn = [F[i], F[i + 1]].map((f, w) => { const S = w ? B : A, dr = S[k][0] - S[j][0], du = S[k][1] - S[j][1], l = Math.hypot(dr, du) || 1, r = -du / l, u = dr / l; return [-f.fz * r, u, f.fx * r]; }).map((v) => v.map((x) => -x)); this.quad(at(F[i], A[j]), at(F[i + 1], B[j]), at(F[i + 1], B[k]), at(F[i], A[k]), [nn[0], nn[1], nn[1], nn[0]]); } }
    for (const [i, s] of [[0, -1], [F.length - 1, 1]]) { const f = F[i], S = O(i).map((q) => at(f, q)), n = [[f.fx * s, 0, f.fz * s]]; for (let j = 1; j < S.length - 1; j++) this.quad(S[0], S[j], S[j + 1], S[j + 1], n); }
  }
  box(f, r, y0, y1, w, d, w0 = w, d0 = d) { const c = (sr, sf, y, W, D) => { const a = r + sr * W / 2, b = sf * D / 2; return [f.x - f.fz * a + f.fx * b, y, f.z + f.fx * a + f.fz * b]; }, R = [-f.fz, 0, f.fx], G = [f.fx, 0, f.fz]; for (const s of [-1, 1]) { this.quad(c(s, -1, y0, w0, d0), c(s, 1, y0, w0, d0), c(s, 1, y1, w, d), c(s, -1, y1, w, d), [R.map((v) => v * s)]); this.quad(c(-1, s, y0, w0, d0), c(1, s, y0, w0, d0), c(1, s, y1, w, d), c(-1, s, y1, w, d), [G.map((v) => v * s)]); } this.quad(c(-1, -1, y1, w, d), c(1, -1, y1, w, d), c(1, 1, y1, w, d), c(-1, 1, y1, w, d), [[0, 1, 0]]); }
  geometry() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.N, 3)); g.computeBoundingSphere(); return g; }
}

export function girderParts(b, { frameAt, ground }) {
  const g = b.girder, half = (g.wideM ?? 10.4) / 2, foot = (g.footM ?? 5.2) / 2, F = [], D = [], a = b.fromM - 6, z = b.toM + 6, n = Math.ceil((z - a) / 3); for (let i = 0; i <= n; i++) { const m = a + (z - a) * i / n, p = frameAt(m); F.push({ x: p.x, y: p.y, z: p.z, fx: p.fx, fz: p.fz, m }); D.push(depthAt(m, b)); }
  const deck = new Mesh(), rails = new Mesh();
  deck.sweep(F, () => [[-half, -.06], [half, -.06], [half, -.62], [half - .5, -.70], [-half + .5, -.70], [-half, -.62]]);      // the slab, its edge a hand's breadth under the road's
  for (const s of [-1, 1]) deck.sweep(F, () => [[s * half, .16], [s * (half - .42), .16], [s * (half - .42), -.1], [s * half, -.1]]);      // the kerbs the rails stand on
  deck.sweep(F, (i) => { const d = D[i] + .7, w = foot + Math.min(.9, d * .09); return [[-w - .55, -.68], [w + .55, -.68], [w, -1.15], [foot, -d], [-foot, -d], [-w, -1.15]]; });      // the box: a short bracket under the slab, sides that lean in to its foot
  for (const m of b.piers) { const p = frameAt(m), big = (b.mainPiers || b.piers).includes(m), y1 = p.y - depthAt(m, b) - .5, y0 = Math.min(-3, ground(p.x, p.z) - 2), w = foot * 2 - .3, t = big ? 3.4 : 2.2; deck.box(p, 0, y0, y1, w, t, w * 1.12, t * 1.3); deck.box(p, 0, y0, Math.min(y1 - .4, Math.max(1.6, ground(p.x, p.z) + .8)), w * 1.5, t * 2.1); }
  const o = half - .21; for (const s of [-1, 1]) for (const [y, t] of [[.50, .04], [.80, .04], [1.16, .065]]) rails.sweep(F, () => [[s * o - t, y - t], [s * o + t, y - t], [s * o + t, y + t], [s * o - t, y + t]]);
  for (let m = a + 1; m < z; m += 2.5) { const p = frameAt(m); for (const s of [-1, 1]) rails.box(p, s * o, p.y + .1, p.y + 1.14, .1, .13); }
  return { deck: deck.geometry(), rails: rails.geometry() };
}
