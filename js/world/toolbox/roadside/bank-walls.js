// Low walls that hold a hillside back from a street's pavement, as high as the land behind them asks, and parapets where it falls away. [patios treatment, 23 Dec 2026]
//
//   scene "bankWalls": [{ "fromM", "toM", "side": "left" | "right" (both if left out), "offM": how far beyond the pavement's edge (or the road's, where there is none), .3; "minM": no wall where the land rises less, .5; "maxM": 2.6;
//     "parapetM": a parapet this high where the land falls more than "fallM" (1.2) within two metres; 0 for none; "color", "cap", "bed": the wall, its coping, the planted earth between its top and the slope; "closeM": 2.4, no wall where a house stands this near }]
//   const W = new BankWalls(parent, list, { avenue, frameAt, heightAt, buildings, end, low })      W.group · W.topAt(s, side) height of the coping or null · W.dispose()
// The avenue (roadside/avenue.js) lays the pavement and leaves the ground beyond it as it is: on a slope that is a raw bank. One draw per 640 m. Open where a side street leaves; both ends closed.
import * as THREE from '../../../../vendor/three.js';

const STEP = 2, THICK = .34, SLOPE = .24;
/** how high a wall must be for the bank behind it to rise no steeper than `slope`: ground = [[metres behind the wall, metres over the pavement], …]        pure */
export const wallFor = (ground, slope = SLOPE) => ground.reduce((h, [d, y]) => Math.max(h, y - slope * d), 0);
/** heights along a wall made even: holes of up to `hole` steps closed (never where shut[i]), runs shorter than `least` left out, both ends brought down to `low` (0: no wall there)        pure */
export function even(H0, shut = [], { r = 3, hole = 9, least = 5, low = .42 } = {}) {
  const H = [...H0], n = H.length; for (let i = 1; i < n; i++) if (!H[i] && H[i - 1]) { let j = i; while (j < n && !H[j]) j++; if (j < n && j - i <= hole && !shut.slice(i, j).some(Boolean)) for (let k = i; k < j; k++) H[k] = low + (Math.min(H[i - 1], H[j]) - low) * .4; i = j; }
  const out = H.map((h, i) => { if (!h) return 0; let a = 0, m = 0; for (let k = -r; k <= r; k++) { const q = H[i + k]; if (q) { a += q; m++; } } return a / m; });
  for (let i = 0; i < n;) { if (!out[i]) { i++; continue; } let j = i; while (j < n && out[j]) j++; if (j - i < least) out.fill(0, i, j); else for (let k = i; k < j; k++) { const e = Math.min(k - i, j - 1 - k) / 4; if (e < 1) out[k] = Math.min(out[k], low + (out[k] - low) * e); } i = j; }
  return out;
}

export class BankWalls {
  constructor(parent, list, { avenue = null, frameAt, heightAt, buildings = [], end, low = false }) {
    this.group = new THREE.Group(); this.group.name = 'Bank walls'; parent.add(this.group); this.tops = new Map(); const step = low ? STEP * 1.5 : STEP;
    const cells = new Map(), key = (i, j) => `${i},${j}`; for (const b of buildings) if (b.pts) { const xs = b.pts.map((p) => p[0]), zs = b.pts.map((p) => p[1]); for (let i = Math.floor(Math.min(...xs) / 24); i <= Math.floor(Math.max(...xs) / 24); i++) for (let j = Math.floor(Math.min(...zs) / 24); j <= Math.floor(Math.max(...zs) / 24); j++) (cells.get(key(i, j)) || cells.set(key(i, j), []).get(key(i, j))).push(b.pts); }
    const built = (x, z) => (cells.get(key(Math.floor(x / 24), Math.floor(z / 24))) || []).some((P) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > z) !== (P[j][1] > z) && x < (P[j][0] - P[i][0]) * (z - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; });
    const F = (s) => { const f = frameAt(s), k = avenue?.fr?.[Math.max(0, Math.min(avenue.fr.length - 1, Math.round(s / avenue.step)))]; return k ? { x: f.x, y: f.y, z: f.z, fx: k.fx, fz: k.fz } : f; };
    const chunks = new Map(), into = (s) => { const k = Math.floor(s / 640); return chunks.get(k) || chunks.set(k, { p: [], c: [], bp: [], bc: [] }).get(k); }, col = (h) => new THREE.Color(h);
    for (const q of list || []) for (const sd of q.side ? [q.side === 'left' ? -1 : 1] : [-1, 1]) {
      const wall = col(q.color || '#a5674c'), cap = col(q.cap || '#cbbfae'), bed = col(q.bed || '#5c6b3a'), min = q.minM ?? .5, max = q.maxM ?? 2.6, par = q.parapetM ?? .9, fall = q.fallM ?? 1.2, close = q.closeM ?? 2.4, R = [];
      for (let s = Math.max(1, q.fromM); s <= Math.min(end - 1, q.toM) + .01; s += step) {
        const f = F(s), p = avenue?.profile(s), walk = p ? (sd < 0 ? p.walkL : p.walkR) : 0, e = (p ? (sd < 0 ? p.left : p.right) : 3.5) + walk + (q.offM ?? .3), y0 = f.y + (walk > .4 ? .27 : .02), at = (l) => [f.x - f.fz * sd * l, f.z + f.fx * sd * l], g = (l) => { const [x, z] = at(l); return heightAt(x, z) - y0; };
        const r = { s, f, e, y0, at, h: 0, low: 0, fallen: false, shut: true }, gaps = avenue?.side?.gaps?.[sd] || [], [cx, cz] = at(e + .8); R.push(r);
        if (gaps.some((w) => s > w[0] - 1.2 && s < w[1] + 1.2) || avenue?.side?.covers(cx, cz, 1.2)) continue; let house = false; for (let l = .3; l <= close; l += .6) if (built(...at(e + l))) { house = true; break; } if (house) continue; r.shut = false;
        const G = [.6, 1.4, 2.4, 3.6, 5, 7].map((d) => [d, g(e + d)]), h = wallFor(G); r.G = G;
        if (h >= min) r.h = Math.min(max, h + .12); else if (par && G[1][1] < -fall) { r.h = par; r.low = Math.max(-3.4, G[0][1] - .5); r.fallen = true; }
      }
      const H = even(R.map((r) => r.h), R.map((r) => r.shut)); R.forEach((r, i) => { r.h = H[i]; });
      this.tops.set(`${q.fromM},${sd}`, R.map((r) => [r.s, r.h ? r.y0 + r.h : null]));
      const V = (r, l, y) => { const [x, z] = r.at(r.e + l); return [x, r.y0 + y, z]; };
      for (let i = 0; i + 1 < R.length; i++) {
        const a = R[i], b = R[i + 1]; if (!a.h || !b.h) continue; const C = into(a.s), quad = (P, L, A, B, D, E, c) => { const T = sd > 0 ? [A, D, B, A, E, D] : [A, B, D, A, D, E]; for (const v of T) { P.push(...v); L.push(c.r, c.g, c.b); } }, W = (...v) => quad(C.p, C.c, ...v), foot = wall.clone().multiplyScalar(.72), tone = wall.clone().multiplyScalar(.93 + .14 * Math.abs(Math.sin(i * 2.7 + sd)));
        const base = -.5, m = Math.min(.45, a.h * .4, b.h * .4), T = THICK, out = a.fallen || b.fallen;
        W(V(a, 0, base), V(b, 0, base), V(b, 0, m), V(a, 0, m), foot); for (let k = 0, rows = Math.max(1, Math.round((Math.max(a.h, b.h) - m) / .38)); k < rows; k++) { const y = (r, t) => m + (r.h - m) * t; W(V(a, 0, y(a, k / rows)), V(b, 0, y(b, k / rows)), V(b, 0, y(b, (k + 1) / rows)), V(a, 0, y(a, (k + 1) / rows)), tone.clone().multiplyScalar(.90 + .18 * Math.abs(Math.sin(i * 5.1 + k * 2.3)))); }      // the face to the street
        if (i % 3 === 0 && a.h > .7) { const w = .19, f = a.f, [x, z] = a.at(a.e - .07), Q = (t, y) => [x + f.fx * t, a.y0 + y, z + f.fz * t], top = a.h - .02, E = (t, y) => { const [u, v] = a.at(a.e + .02); return [u + f.fx * t, a.y0 + y, v + f.fz * t]; }; W(Q(-w, base), Q(w, base), Q(w, top), Q(-w, top), tone.clone().multiplyScalar(1.08)); W(E(-w, base), Q(-w, base), Q(-w, top), E(-w, top), tone); W(Q(w, base), E(w, base), E(w, top), Q(w, top), tone); }      // a pier every six metres
        W(V(a, -.05, a.h), V(b, -.05, b.h), V(b, -.05, b.h + .11), V(a, -.05, a.h + .11), cap); W(V(a, -.05, a.h + .11), V(b, -.05, b.h + .11), V(b, T + .05, b.h + .11), V(a, T + .05, a.h + .11), cap);      // its coping
        const la = out ? Math.min(a.low, -.6) : a.h - .5, lb = out ? Math.min(b.low, -.6) : b.h - .5; W(V(b, T, lb), V(a, T, la), V(a, T, a.h + .11), V(b, T, b.h + .11), tone);      // the back: to the ground where it falls
        for (const [r, on, flip] of [[a, !(R[i - 1]?.h), 0], [b, !(R[i + 2]?.h), 1]]) if (on) { const u = out ? Math.min(r.low, -.6) : base, Q = [V(r, 0, u), V(r, T, u), V(r, T, r.h + .11), V(r, 0, r.h + .11)]; if (flip) W(Q[1], Q[0], Q[3], Q[2], tone); else W(...Q, tone); }
        if (!out) {      // the planted bed from the coping back to the slope
          const run = (r) => { let d = .6; while (d < 8) { const [x, z] = r.at(r.e + T + d); if (heightAt(x, z) - r.y0 >= r.h - .06 + SLOPE * d * .8) break; d += .5; } return Math.min(d + .4, 8); }, da = run(a), db = run(b), yb = (r, d) => r.h - .06 + SLOPE * d * .8, B = (...v) => quad(C.bp, C.bc, ...v);
          B(V(a, T, a.h - .06), V(b, T, b.h - .06), V(b, T + db, yb(b, db)), V(a, T + da, yb(a, da)), bed.clone().multiplyScalar(.9 + .2 * Math.abs(Math.sin(i * 1.3))));
          for (const [r, on, d] of [[a, !(R[i - 1]?.h), da], [b, !(R[i + 2]?.h), db]]) if (on) { for (const rev of [0, 1]) { const Q = [V(r, T, -.5), V(r, T + d, -.5), V(r, T + d, yb(r, d)), V(r, T, r.h - .06)]; if (rev) B(Q[1], Q[0], Q[3], Q[2], bed); else B(...Q, bed); } }
        }
      }
    }
    const make = (p, c, name, mat) => { if (!p.length) return null; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); g.computeVertexNormals(); g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat); m.name = name; m.receiveShadow = true; m.castShadow = true; m.userData.bake = false; this.group.add(m); return m; };
    this.mats = [new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .92, metalness: 0 }), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 0 })];
    for (const [k, C] of chunks) { make(C.p, C.c, `Street abutment ${k}`, this.mats[0]); make(C.bp, C.bc, `Planted front bank ${k}`, this.mats[1]); }
  }
  topAt(s, side) { for (const [k, T] of this.tops) if (k.endsWith(`,${side}`)) { const t = T.find((q) => Math.abs(q[0] - s) <= 1.6); if (t?.[1] != null) return t[1]; } return null; }
  tick() {}
  dispose() { for (const m of this.group.children) m.geometry.dispose(); this.mats.forEach((m) => m.dispose()); this.group.removeFromParent(); }
}
