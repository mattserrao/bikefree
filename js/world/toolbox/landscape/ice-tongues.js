// The tongue of a glacier coming down between its mountains to the plain: a crevassed white back, blue in its cracks, bands of ash, and a broken wall where it ends. [jokulsarlon treatment, 25 Dec 2026]
//
//   scene "iceTongues": { "origin": [lat, lon], "list": [{ "name", "path": [[x, y, half width, height of the ice's middle], …] metres east and north of the origin, from high in the valley down to the snout, "footM": the height its margins run down to,
//     "raggedM": how far its edge wanders, 60, "edge": how much lower it is at its margin, 0–1, .55, "reachM": how much of it is drawn, up from the snout, 2200 (above that the land itself lies as high and is painted white), "cellM": its finest cells, 7,
//     "seracM": how high its broken blocks stand near the snout, 5, "ash": [[across −1…1, how wide 0–1, how dark 0–1], …] dark bands along the flow, "dirt": ash on the whole of it, .15, "openM": [from, to] metres of the road it leaves free (landscape/ice-cave.js stands there) }] }
//   const T = new IceTongues(parent, spec, { toLocal, heightAt, roadNear: (x, z, r) => { d, s } or null, uTime, low, engine })      T.tick(dt, camera) · T.dispose()
// The land under it is to lie some 5 m below its surface (iceAt() is the same sum as in tools/jokulsarlon/land.py: keep the two alike). One draw a tongue.
import * as THREE from '../../../../vendor/three.js';
import { iceMaterial, glowFor } from '../materials/ice.js';

const ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** smooth noise −1…1 by the metre, the same as noise() in tools/paine/ground.py        pure */
export function metreNoise(x, y, cell, seed) {
  const i = Math.floor(x / cell), j = Math.floor(y / cell); let u = x / cell - i, v = y / cell - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
  const h = (a, b) => { let n = (Math.imul(a, 374761393) + Math.imul(b, 668265263) + Math.imul(seed, 1442695041)) & 0x7fffffff; n = Math.imul(n ^ (n >> 13), 1274126177) & 0x7fffffff; return ((n ^ (n >> 16)) & 0xffff) / 32767.5 - 1; };
  return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v;
}
/** A path as a smooth line of points every few metres: [{ x, y, half, top, gx, gy, d }]        pure */
export function flowLine(path, step = 30) {
  const P = [], n = path.length; for (let i = 0; i < n - 1; i++) { const a = path[Math.max(0, i - 1)], b = path[i], c = path[i + 1], d = path[Math.min(n - 1, i + 2)], m = Math.max(2, Math.floor(Math.hypot(c[0] - b[0], c[1] - b[1]) / step)); for (let q = 0; q < m; q++) { const t = q / m; P.push(b.map((_, k) => .5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3))); } } P.push(path[n - 1]);
  const D = [0]; for (let i = 1; i < P.length; i++) D.push(D[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const out = [], L = D[D.length - 1]; let j = 0;
  for (let d = 0; d < L; d += 5) { while (D[j + 1] < d) j++; const t = (d - D[j]) / (D[j + 1] - D[j] || 1), q = P[j].map((v, k) => v + (P[j + 1][k] - v) * t); out.push({ x: q[0], y: q[1], half: q[2], top: q[3], d }); }
  out.forEach((q, i) => { const a = out[Math.max(0, i - 1)], b = out[Math.min(out.length - 1, i + 1)], l = Math.hypot(b.x - a.x, b.y - a.y) || 1; q.gx = (b.x - a.x) / l; q.gy = (b.y - a.y) / l; }); return out;
}
/** The surface at a place `v` metres right of the flow and `past` metres beyond the snout (0 upstream of it): { y, into: metres in from the margin, under 0 outside }        pure */
export function iceAt(q, p, x, y, v, past) {
  const R = q.raggedM ?? 60, rag = R * metreNoise(x, y, R * 4.2, 11) + R * .4 * metreNoise(x, y, R * 1.7, 12), into = Math.min(p.half - Math.abs(v), -past) + rag, e = Math.max(0, Math.min(1, 1 - into / Math.max(p.half * .75, 60)));
  return { into, y: q.footM + Math.max(0, p.top - q.footM) * (1 - (q.edge ?? .55) * e ** 3) };
}

export class IceTongues {
  constructor(parent, spec, { toLocal, heightAt, roadNear = () => null, uTime, low = false, engine = true }) {
    this.group = new THREE.Group(); this.group.name = 'Ice tongues'; parent.add(this.group); this.mat = iceMaterial({ kind: 'tongue', gain: engine ? 1 : 1.25, glow: glowFor(engine), uTime });
    const [la, lo] = spec.origin, o = toLocal(la, lo), e = toLocal(la, lo + .01), n = toLocal(la + .01, lo), ky = 6378137 * Math.PI / 180, kx = ky * Math.cos(la * Math.PI / 180), ex = (e.x - o.x) / (.01 * kx), nz = (n.z - o.z) / (.01 * ky); this.place = (x, y) => [o.x + x * ex, o.z + y * nz];
    for (const q of spec.list) this._tongue(q, roadNear, heightAt, low);
  }
  _tongue(q, roadNear, heightAt, low) {
    const F = flowLine(q.path), end = F.at(-1), L = end.d, R = q.raggedM ?? 60, c0 = (q.cellM ?? 7) * (low ? 1.9 : 1), rows = [], wide = Math.max(...F.map((p) => p.half)) + R * 1.4; let d = L + R * 1.4 + c0 * 2; while (d > L - (q.reachM ?? 2200) && d > 0) { rows.push(d); d -= c0 * (1 + 2.6 * ss(L - 160, L - 1100, d)); }
    const cols = Math.ceil(wide * 2 / (c0 * 1.15)), pos = [], ice = [], flow = [], keep = [], W = cols + 1, S = q.seracM ?? 5;
    for (const dd of rows) {
      const p = F[Math.max(0, Math.min(F.length - 1, Math.round(dd / 5)))], past = Math.max(0, dd - end.d);
      for (let c = 0; c <= cols; c++) {
        const v0 = (c / cols - .5) * 2 * wide, off = (metreNoise(dd, v0, 11, 71) * .32) * c0, v = v0 + off, x = p.x + p.gx * past + p.gy * v, y = p.y + p.gy * past - p.gx * v, I = iceAt(q, p, x, y, v, past), jag = I.into + c0 * (.85 * metreNoise(x, y, c0 * 1.9, 77) + .35 * metreNoise(x, y, c0 * .9, 78)), [X, Z] = this.place(x, y), near = ss(420, 60, L - dd + Math.max(0, 0)) * ss(-2, 26, I.into);
        const cx = Math.floor((dd + 9 * metreNoise(dd, v, 40, 5)) / 17), cy = Math.floor((v + 9 * metreNoise(dd, v, 37, 6)) / 15), blk = metreNoise(cx * 7.31, cy * 5.17, 1, 9); let h = I.y + (blk * .9 + .5 * metreNoise(dd, v, 9, 8)) * S * near + 1.6 * metreNoise(dd, v, 60, 13); const inIce = jag > 0;
        const rd = q.openM ? roadNear(X, Z, 26) : null, gate = rd && rd.s > q.openM[0] - 30 && rd.s < q.openM[1] + 30 ? rd.d : 99; if (!inIce) h = Math.min(q.footM, heightAt(X, Z)) - 3; else if (gate < 10.5 && h < rd.y + 12.5) keep[pos.length / 3] = 1; pos.push(X, h, Z); flow.push(dd, v);
        const a = v / p.half; let ash = q.dirt ?? .15; for (const [at, w, k] of q.ash || []) ash = Math.max(ash, k * Math.exp(-(((a - at - .05 * metreNoise(dd, 0, 260, 15)) / w) ** 2))); ash = Math.max(ash, .75 * ss(46, 8, I.into) * ss(L - 90, L - 260, dd)); ice.push(.12 + .5 * ss(30, 0, I.into), Math.min(1, ash), .25 + .75 * near, inIce ? 1 : 0);
      }
    }
    const ix = [], ok = (i) => ice[i * 4 + 3] > .5; for (let r = 0; r + 1 < rows.length; r++) for (let c = 0; c < cols; c++) { const a = r * W + c, b = a + 1, k = a + W, l = k + 1; if (!ok(a) && !ok(b) && !ok(k) && !ok(l) || keep[a] || keep[b] || keep[k] || keep[l]) continue; ix.push(a, b, k, b, l, k); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('aIce', new THREE.Float32BufferAttribute(ice, 4)); g.setAttribute('aFlow', new THREE.Float32BufferAttribute(flow, 2)); g.setIndex(ix); g.computeVertexNormals(); let up = 0; const N = g.attributes.normal; for (let i = 0; i < N.count; i += 17) up += N.getY(i); if (up < 0) { for (let i = 0; i < ix.length; i += 3) { const t = ix[i + 1]; ix[i + 1] = ix[i + 2]; ix[i + 2] = t; } g.setIndex(ix); g.computeVertexNormals(); }
    // (only the corners in use)
    const used = new Map(), m2 = []; for (const i of ix) { if (!used.has(i)) used.set(i, used.size); m2.push(used.get(i)); } const pack = (name, s) => { const A = g.attributes[name].array, B = new Float32Array(used.size * s); for (const [i, k] of used) for (let c = 0; c < s; c++) B[k * s + c] = A[i * s + c]; return new THREE.BufferAttribute(B, s); }, G2 = new THREE.BufferGeometry(); for (const [n, s] of [['position', 3], ['normal', 3], ['aIce', 4], ['aFlow', 2]]) G2.setAttribute(n, pack(n, s)); G2.setIndex(m2); g.dispose(); G2.computeBoundingSphere();
    const m = new THREE.Mesh(G2, this.mat); m.name = `Ice tongue ${q.name || this.group.children.length}`; m.receiveShadow = true; m.userData.bake = false; m.userData.seeM = q.seeM ?? 9000; this.group.add(m);
  }
  tick(dt, camera) { const c = camera?.position; if (c) for (const m of this.group.children) { const s = m.geometry.boundingSphere; m.visible = Math.hypot(s.center.x - c.x, s.center.z - c.z) < s.radius + m.userData.seeM; } }
  dispose() { for (const m of this.group.children) m.geometry.dispose(); this.mat.dispose(); this.group.removeFromParent(); }
}
