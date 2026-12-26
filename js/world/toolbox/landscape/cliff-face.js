// A great rock wall as rock, not as steep ground with a pattern on it: beds, joints and blocks standing out of the hillside wherever it is steep, wet in long streaks. [trollstigen treatment, 24 Dec 2026]
//
//   scene "cliffFaces": [{ "from": [lat, lon], "to": [lat, lon]: a line along the foot, before the wall, "into": the compass way into the mountain, "reachM": how far in to look, 260; "low", "high": heights above the sea it is drawn between;
//     "steep": least slope (rise per metre) that is bare rock, .95; "stepM": a column every so many metres, 3.4; "bedM": 3.6; "jointM": 8; "deepM": 1.9; "dip": the beds' rise per metre along it, .06; "color", "color2"; "rim": the grey it takes on at its edges; "wet": 0–1, .5; "roadM": kept so far from any road, 10; "seed"; "merge": 0–1, how many beds have grown together; "bare": no turf on its ledges }]
//     "phone" (on the first): its paint's share of brightness on the phone renderer, for warm rock that comes out white there, 1 [iten treatment]
//   const C = new CliffFaces(parent, list, { heightAt, toLocal, roadNear: (x, z, r) => a road within r m, low, gain: how much brighter its rock is painted (a renderer without a stone skin of its own) })      C.group · C.dispose()
// Each column looks into the mountain and finds where the ground reaches every bed's edge. Gentler ground between stays grass. One draw a wall.
import * as THREE from '../../../../vendor/three.js';
import { Faces, bedRows, blockOut, blockTone, chance, wave } from './bedrock.js';

/** along one line into the hill, the first place the ground reaches each height: heights rising, ground(t), far, step → [t or null, …]        pure */
export function reachAt(ys, ground, far, step = 1.5) {
  const out = []; let t = 0, g = ground(0), was = g, k = 0; for (; k < ys.length && ys[k] <= g; k++) out.push(null);
  for (t = step; t <= far && k < ys.length; t += step) { was = g; g = Math.max(g, ground(t)); while (k < ys.length && ys[k] <= g) { out.push(t - step + step * (g > was ? (ys[k] - was) / (g - was) : 1)); k++; } }
  while (out.length < ys.length) out.push(null); return out;
}

/** some beds grown together into thick ones, so the courses never look laid: share of the edges that go        pure */
export function uneven(rows, share) {
  if (!share) return rows; const out = [rows[0]]; let id = rows[0][1]; for (let i = 1; i + 1 < rows.length - 1; i += 2) { const k = rows[i + 1][1]; if (chance(k, 23) < share) continue; out.push([rows[i][0], id], [rows[i + 1][0], k]); id = k; } out.push([rows.at(-1)[0], id]); return out;
}

export class CliffFaces {
  constructor(parent, list, { heightAt, toLocal, roadNear = () => false, low = false, gain = 1 }) {
    this.group = new THREE.Group(); this.group.name = 'Cliff faces'; parent.add(this.group); this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .66, metalness: 0 }); this.mat.color.setScalar(gain); const c = new THREE.Color();
    (list || []).forEach((q, w) => {
      const a = toLocal(...q.from), b = toLocal(...q.to), L = Math.hypot(b.x - a.x, b.z - a.z), step = (q.stepM ?? 3.4) * (low ? 2 : 1), n = Math.max(2, Math.round(L / step)), e = q.into * Math.PI / 180, ix = Math.sin(e), iz = -Math.cos(e), sx = (b.x - a.x) / L, sz = (b.z - a.z) / L, hand = sx * iz - sz * ix > 0;
      const bed = (q.bedM ?? 3.6) * (low ? 1.8 : 1), o = { jointM: q.jointM ?? 8, deepM: q.deepM ?? 1.9, seed: q.seed ?? w }, A = new THREE.Color(q.color || '#24282a'), B = new THREE.Color(q.color2 || '#43494a'), steep = q.steep ?? .95, dip = q.dip ?? .06, F = new Faces(), rows = uneven(bedRows(q.low, q.high, bed, 0, .16), q.merge ?? 0), COL = [];
      for (let i = 0; i <= n; i++) {
        const u = L * i / n, x0 = a.x + sx * u, z0 = a.z + sz * u, lift = dip * (u - L / 2) + 3 * wave(u / 60, o.seed), ys = rows.map(([y]) => y + lift), T = reachAt(ys, (t) => heightAt(x0 + ix * t, z0 + iz * t), q.reachM ?? 260);
        COL.push(rows.map(([, k], j) => { const t = T[j]; if (t === null) return null; const x = x0 + ix * t, z = z0 + iz * t, j0 = Math.max(0, j - 3), j1 = Math.min(rows.length - 1, j + 3), dt = (T[j1] ?? t) - (T[j0] ?? t), rise = (ys[j1] - ys[j0]) / Math.max(.2, dt); return { x, y: ys[j], z, u, k, on: rise > steep && !roadNear(x, z, q.roadM ?? 10) }; }));
      }
      // how many cells in from its edge each corner is, up to 5: there the wall comes out of the ground bit by bit, in the ground's own grey
      const on = (i, j) => COL[i]?.[j]?.on, E = COL.map((R) => R.map((p) => (p?.on ? 5 : 0))); for (let k = 1; k <= 5; k++) for (let i = 0; i <= n; i++) for (let j = 0; j < rows.length; j++) if (E[i][j] > k - 1 && [[i - 1, j], [i + 1, j], [i, j - 1], [i, j + 1]].some(([f, g]) => (E[f]?.[g] ?? 0) <= k - 1)) E[i][j] = Math.min(E[i][j], k);
      const P = COL.map((R, i) => R.map((p, j) => { if (!p) return null; const full = 1.7 + blockOut(p.k, p.u, o) + 1.3 * wave(p.u / 26, o.seed + 2) * Math.max(0, wave(p.y / 31, o.seed + 3) + .4), t = Math.max(0, Math.min(1, (E[i][j] - 1) / 4)), out = -1.4 + (full + 1.4) * t; return [p.x - ix * out, p.y, p.z - iz * out]; })), rim = new THREE.Color(q.rim || '#454a4b');
      for (let i = 0; i < n; i++) {
        const s = COL[i].find(Boolean)?.u ?? 0, run = wave(s / 7.3, o.seed + 9) * .65 + wave(s / 2.6, o.seed + 10) * .35, damp = Math.max(0, Math.min(1, (run - .5 + (q.wet ?? .5)) * 2));
        for (let j = 0; j + 1 < rows.length; j++) {
          if (!(on(i, j) && on(i + 1, j) && on(i, j + 1) && on(i + 1, j + 1))) continue; const p = COL[i][j], lip = COL[i][j + 1].k !== p.k, tone = blockTone(p.k, p.u, o); c.copy(A).lerp(B, tone - .74).multiplyScalar(tone * (lip ? 1.18 : 1) * (1 - .48 * damp)).lerp(rim, .8 * (1 - Math.min(E[i][j], E[i + 1][j + 1]) / 5));
          const [k, l, m, r] = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]; if (hand) F.quad(l, k, r, m, c); else F.quad(k, l, m, r, c);
        }
      }
      const m = F.mesh(`${q.bare ? 'Wall_wornrock' : 'Wall_crag'} ${w}`, this.mat); if (m) this.group.add(m);
    });
  }
  tick() {}
  dispose() { for (const m of this.group.children) m.geometry.dispose(); this.mat.dispose(); this.group.removeFromParent(); }
}
