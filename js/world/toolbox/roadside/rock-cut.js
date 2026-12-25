// Where a mountain road is blasted into the hillside: a wall of bare rock in level beds, as high as the land behind it asks, water running down it here and there. [trollstigen treatment, 24 Dec 2026]
//
//   scene "rockCuts": [{ "fromM", "toM", "side": "left" | "right", "footM": how far from the road's middle its foot stands, 7.2; "maxM": no higher than this, 9; "minM": no wall where the land rises less, 1.5; "backM": how far behind the foot the land is asked for its height, 9;
//     "bedM": a bed's thickness, 1.3; "jointM": 3.6; "deepM": how far blocks stand out, .8; "color", "color2": its two greys; "wet": 0–1 how much of it runs with water, .5; "seed"; "phone": its paint's share of brightness on the phone renderer, for pale rock that comes out white there, 1; [hardknott treatment] "plain" (on the first): a finer stone picture, without the great cracks }]
//     "bands": [[from this height above the sea (m), "#hex"], …] beds of different colours that run on level along the wall and from one leg of the road to the next (lava, ash), in place of the two greys; "wander": how far their edges rise and fall, 1.5 [santorini treatment, 25 Dec 2026]
//   C.walls: [{ q, line(s) }]: each wall's outline, for water that runs over it (landscape/weep-wall.js)
//   const C = new RockCuts(parent, list, { frameAt, heightAt, end, low, gain: how much brighter its rock is painted (a renderer without a stone skin of its own) })      C.group · C.dispose()
// Its top leans back into the slope and ends under the grass; both ends run out into the ground. It keeps clear of every other leg of the road. One draw per 400 m.
import * as THREE from '../../../../vendor/three.js';
import { Faces, bedRows, blockOut, blockTone, wave } from '../landscape/bedrock.js';

/** a line of numbers made even over ±r places        pure */
export const smooth = (a, r) => a.map((_, i) => { let s = 0, n = 0; for (let k = Math.max(0, i - r); k <= Math.min(a.length - 1, i + r); k++) { s += a[k]; n++; } return s / n; });
/** the wall's height at each place: what the land asks, none under `min`, both ends of every run brought down over `ease` places, evenly        pure */
export function heights(rise, { min = 1.5, max = 9, ease = 5, least = 6 } = {}) {
  const H = smooth(rise.map((v) => Math.min(max, Math.max(0, v))), 2), on = H.map((v) => v >= min), out = H.map(() => 0);
  for (let i = 0; i < H.length;) { if (!on[i]) { i++; continue; } let j = i; while (j < H.length && on[j]) j++; if (j - i >= least) for (let k = i; k < j; k++) { const e = Math.min(1, (Math.min(k - i, j - 1 - k)) / ease); out[k] = Math.max(.01, H[k] * e * e * (3 - 2 * e)); } i = j; }
  return out;
}

export class RockCuts {
  constructor(parent, list, { frameAt, heightAt, end, low = false, gain = 1 }) {
    this.walls = []; this.group = new THREE.Group(); this.group.name = 'Rock cuts'; parent.add(this.group); this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .78, metalness: 0 }); this.mat.color.setScalar(gain);
    const step = low ? 3 : 1.6, road = new Map(), key = (x, z) => `${Math.floor(x / 20)},${Math.floor(z / 20)}`; for (let s = 0; s < end; s += 4) { const f = frameAt(s), k = key(f.x, f.z); (road.get(k) || road.set(k, []).get(k)).push([f.x, f.z, s]); }
    const other = (x, z, s) => { let d = 99; for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (const q of road.get(`${Math.floor(x / 20) + i},${Math.floor(z / 20) + j}`) || []) if (Math.abs(q[2] - s) > 45) d = Math.min(d, Math.hypot(q[0] - x, q[1] - z)); return d; };
    const chunks = new Map(), into = (s) => { const k = Math.floor(s / 400); return chunks.get(k) || chunks.set(k, new Faces()).get(k); }, c = new THREE.Color();
    for (const q of list || []) {
      const sd = q.side === 'left' ? -1 : 1, foot = q.footM ?? 7.2, back = q.backM ?? 9, bed = (q.bedM ?? 1.3) * (low ? 1.7 : 1), o = { jointM: q.jointM ?? 3.6, deepM: q.deepM ?? .8, seed: q.seed ?? 0 }, A = new THREE.Color(q.color || '#43484a'), B = new THREE.Color(q.color2 || '#5b5f5e'), dim = gain > 1 && q.phone ? [A, B].forEach((k) => k.multiplyScalar(q.phone)) : 0, wet = q.wet ?? .5, R = [], bands = q.bands?.map(([h, k]) => [h, new THREE.Color(k).multiplyScalar(gain > 1 && q.phone ? q.phone : 1)]), rib = (y, s) => { const v = y + (q.wander ?? 1.5) * wave(s / 47, 77) + .4 * wave(s / 9, 78); let k = bands[0][1]; for (const [h, b] of bands) if (v >= h) k = b; return k; };
      for (let s = Math.max(1, q.fromM); s <= Math.min(end - 1, q.toM); s += step) {
        const f = frameAt(s), at = (l) => [f.x - f.fz * sd * l, f.z + f.fx * sd * l]; let far = foot + 1; while (far < foot + back + 5 && other(...at(far + 1), s) > 7.6) far += 1;
        const l = Math.min(far, foot + back), g = heightAt(...at(l)); R.push({ s, f, at, far, rise: other(...at(foot + 1.5), s) < 8.4 ? 0 : g - f.y });
      }
      // (how far back it may reach changes at a bend: evenly, and never past the nearer place)
      const F0 = R.map((_, i) => Math.min(...R.slice(Math.max(0, i - 3), i + 4).map((r) => r.far))), F1 = smooth(F0, 3); R.forEach((r, i) => { r.far = Math.min(r.far, F1[i]); r.rise = Math.min(r.rise, Math.max(0, r.far - foot - 1.5) * 1.6); });
      const H = heights(R.map((r) => r.rise), { min: q.minM ?? 1.5, max: q.maxM ?? 9, ease: Math.round(22 / step), least: Math.round(12 / step) });
      // each place: its corners from the foot up, then back over the top into the slope
      const COL = R.map((r, i) => {
        if (!H[i]) return null; const y0 = r.f.y - .7, h = -.6 + (H[i] + .6) * (1 + .10 * wave(r.s / 7, o.seed) + .05 * wave(r.s / 2.7, o.seed + 1)), P = []; return { ...r, y0, h, P };
      });
      const face = (r, y, b) => { const t = (y - r.f.y) / 9; return foot + .45 * wave(r.s / 11, o.seed + 5) + Math.max(0, t) * 1.7 - blockOut(b, r.s, o); };
      // ([goingtothesun treatment] for water over it: the rock's own outline at metre s, top first: [[height over the road, how far from its middle]], the nearer of the two columns beside s; null where no wall stands)
      this.walls.push({ q, line: (s) => { const u = (s - (R[0]?.s ?? 0)) / step, two = [COL[Math.floor(u)], COL[Math.ceil(u)]]; if (!two[0] || !two[1]) return null; const [m, n] = two.map((r) => bedRows(r.y0, r.f.y + r.h, bed, bands ? 0 : .04 * r.s).map(([y, b]) => [y - r.f.y, face(r, y, b)]).reverse()), at = (L, y) => { for (let i = 1; i < L.length; i++) if (y >= L[i][0]) { const e = (y - L[i][0]) / Math.max(.001, L[i - 1][0] - L[i][0]); return L[i][1] + (L[i - 1][1] - L[i][1]) * Math.min(1, e); } return L.at(-1)[1]; }; return [...m.map(([y]) => y), ...n.map(([y]) => y)].filter((y) => y <= Math.min(m[0][0], n[0][0]) + .01).sort((a, b) => b - a).map((y) => [y, Math.min(at(m, y), at(n, y))]); } });
      for (let i = 0; i + 1 < COL.length; i++) {
        const a = COL[i], b = COL[i + 1]; if (!a || !b) continue; const F = into(a.s), dip = bands ? 0 : .04 * a.s, top = Math.max(a.f.y + a.h, b.f.y + b.h), rows = bedRows(Math.min(a.y0, b.y0), top, bed, dip), V = (r, y, bd) => { const l = face(r, y, bd), [x, z] = r.at(Math.max(foot - .7, l)); return [x, y, z]; };
        const q4 = (p, k, m, n, col) => (sd > 0 ? F.quad(k, p, n, m, col) : F.quad(p, k, m, n, col)), run = wave(a.s / 5.3, o.seed + 9) * .6 + wave(a.s / 1.9, o.seed + 10) * .4, damp = Math.max(0, Math.min(1, (run - .55 + wet) * 2.2));
        for (let k = 0; k + 1 < rows.length; k++) {
          const [ya, ba] = rows[k], [yb, bb] = rows[k + 1], ta = a.f.y + a.h, tb = b.f.y + b.h; if (ya >= ta && ya >= tb) break; const lip = ba !== bb;
          (bands ? c.copy(rib((ya + yb) / 2, a.s)) : c.copy(A).lerp(B, blockTone(ba, a.s, o) - .75)).multiplyScalar(blockTone(ba, a.s, o) * (lip ? (bands ? .86 : 1.12) : 1) * (1 - .42 * damp) * (.72 + .28 * Math.min(1, Math.max(0, (ya - a.f.y + .4) / 1.6))));
          q4(V(a, Math.min(ya, ta), ba), V(b, Math.min(ya, tb), ba), V(b, Math.min(yb, tb), bb), V(a, Math.min(yb, ta), bb), c);
        }
        // over its edge: a strip of broken rock back to where the slope takes over, a little under the grass there
        const bt = rows.at(-1)[1], edge = (r) => V(r, r.f.y + r.h, bt), back2 = (r, t) => { const y0 = r.f.y + r.h, l0 = Math.max(foot - .7, face(r, y0, bt)); let l = l0 + .8; while (l < r.far && heightAt(...r.at(l)) < y0 + .15 * (l - l0)) l += .5; const m = l0 + (l - l0) * t, [x, z] = r.at(m); return [x, t < 1 ? Math.max(heightAt(x, z) + (bands ? .5 : .1), y0 + .15 * (m - l0) + .35 * wave(r.s / 2.1 + t * 9, o.seed + 4)) : heightAt(x, z) - .5, z]; };
        for (const [t0, t1] of [[0, .18], [.18, .38], [.38, .58], [.58, .8], [.8, 1]]) { if (bands) c.copy(rib(a.f.y + a.h, a.s)).multiplyScalar(.95 + .1 * wave(a.s / 1.7 + t0 * 5, o.seed + 6)); else c.copy(A).lerp(B, .5 + .4 * wave(a.s / 1.7 + t0 * 5, o.seed + 6)); const p = t0 ? back2(a, t0) : edge(a), q2 = t0 ? back2(b, t0) : edge(b); q4(p, q2, back2(b, t1), back2(a, t1), c); }
      }
    }
    for (const [k, F] of chunks) { const m = F.mesh(`${list?.[0]?.plain ? 'Road cut crag' : 'Road_wornrock cut'} ${k}`, this.mat); if (m) this.group.add(m); }
  }
  /** what is far from the eye is left out: from there the slope reads the same */
  tick(dt, camera) { const c = camera?.position; if (!c) return; for (const m of this.group.children) { const s = m.geometry.boundingSphere; m.visible = Math.hypot(s.center.x - c.x, s.center.z - c.z) < s.radius + 1100; } }
  dispose() { for (const m of this.group.children) m.geometry.dispose(); this.mat.dispose(); this.group.removeFromParent(); }
}
