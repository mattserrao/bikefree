// Osnabrück detail pass 4, item 4 · round the Schoeller works, east loop (hero os_works_east; nothing of the works site itself). OSM positions
// (osnabrueck-extras.json "works"): the TSG 07 Burg Gretesch ground beside Am Gretescher Turm (a regulation pitch laid on the OSM pitch's axis, ball-stop
// fencing, four floodlight masts, a small clubhouse and dugouts), willows and alder along the Belmer Bach with timber rails on its street decks, and
// the Bornheide wood's edge from the tree engine. The detached houses along Gretescher Weg, Strothmannsweg and Belmer Straße are in the city data
// (tools/osnabrueck/extras_osm.py), dressed by the building engine.
import * as THREE from '../../../../../vendor/three.js';
import { hash } from '../../core/mesh-builder.js';
import { centroid, inPoly, V } from '../../city/hero-geom.js';
import { kitOf, col, railing, person, car, TAU } from './extras-lib.js';

export function worksModels(ctx) {
  const { city } = ctx;
  return {
    os_works_east() {
      const k = kitOf(ctx, 'Gretesch east'); if (!k) return;
      const { S, extras, P, ring, H, free } = k, X = extras.works; if (!X) return;
      const nearRoute = (x, z, r) => !!city.index.nearest(x, z, r);
      S.cur.aTS = [0, 0];

      // 1. the TSG 07 ground: 68 x 44 m pitch on the OSM pitch's axis, centred on it
      const pr = ring(X.pitch.ring.slice(0, -1)), pc = centroid(pr);
      let best = 0, ax = { x: 1, z: 0 }; for (let i = 0; i < pr.length; i++) { const a = pr[i], b = pr[(i + 1) % pr.length], l = Math.hypot(b.x - a.x, b.z - a.z); if (l > best) { best = l; ax = { x: (b.x - a.x) / l, z: (b.z - a.z) / l }; } }
      const yaw = Math.atan2(ax.x, ax.z), nz = { x: -ax.z, z: ax.x };
      const PL = 68, PW = 44;
      // the ground slopes here: lay the pitch on a levelled platform (the highest ground under the pitch and the fence ring, its sides a green bank down to the hill)
      let lo = 1e9, hi = -1e9; for (let u = -PL / 2 - 8; u <= PL / 2 + 8; u += 6) for (let v = -PW / 2 - 8; v <= PW / 2 + 8; v += 6) { const g = H(pc.x + ax.x * u + nz.x * v, pc.z + ax.z * u + nz.z * v); lo = Math.min(lo, g); hi = Math.max(hi, g); }
      const y0 = hi + .1, inPad = (x, z) => { const d = { x: x - pc.x, z: z - pc.z }, u = d.x * ax.x + d.z * ax.z, v = d.x * nz.x + d.z * nz.z; return Math.abs(u) < PL / 2 + 9 && Math.abs(v) < PW / 2 + 9; };
      const H0 = H; const Hp = (x, z) => (inPad(x, z) ? y0 : H0(x, z));
      const at = (u, v) => ({ x: pc.x + ax.x * u + nz.x * v, z: pc.z + ax.z * u + nz.z * v });
      col(S, '#4a7a35'); S.box(pc.x, lo - .6, pc.z, PW + 20, y0 - lo + .6 - .02, PL + 20, yaw);   // the platform
      col(S, '#4f8a3a'); S.box(pc.x, y0 - .02, pc.z, PW + 16, .08, PL + 16, yaw);                    // the grass
      col(S, '#4a8035'); for (let i = -5; i <= 5; i += 2) { const q = at(0, 0); S.box(q.x + ax.x * i * PL / 12, y0 + .07, q.z + ax.z * i * PL / 12, PW + 6, .01, PL / 12, yaw); }   // mown stripes
      col(S, '#f1f1ec'); const line = (u, v, w, l) => { const q = at(u, v); S.box(q.x, y0 + .1, q.z, w, .012, l, yaw); };
      line(0, PW / 2, PL, .12); line(0, -PW / 2, PL, .12); line(PL / 2, 0, .12, PW); line(-PL / 2, 0, .12, PW); line(0, 0, .12, PW);
      for (const s of [-1, 1]) { line(s * (PL / 2 - 5.5), 0, .12, 18); line(s * (PL / 2 - 2.5), 0, .12, 9); line(s * (PL / 2 - 16.5), 0, .12, 40); }
      for (const s of [-1, 1]) { const g = at(s * PL / 2, 0); col(S, '#f4f4f0'); for (const o of [-3.66, 3.66]) S.box(g.x + nz.x * o, y0, g.z + nz.z * o, .12, 2.44, .12, yaw); S.box(g.x, y0 + 2.4, g.z, 7.4, .12, .12, yaw + Math.PI / 2 * 0); }
      // ball-stop fencing round it (4 m behind the touchlines, 6 m high behind the goals), the floodlights, the clubhouse
      col(S, '#3f4a44'); const corners = [at(-PL / 2 - 4, -PW / 2 - 4), at(PL / 2 + 4, -PW / 2 - 4), at(PL / 2 + 4, PW / 2 + 4), at(-PL / 2 - 4, PW / 2 + 4)];
      railing(S, corners, Hp, true, 2.2, '#4a524e');
      col(S, '#2c3a32'); for (const s of [-1, 1]) { const g = at(s * (PL / 2 + 4), 0); S.box(g.x, Hp(g.x, g.z), g.z, 24, 4.5, .08, yaw + Math.PI / 2 * 0 + Math.PI / 2 * 0); }
      col(S, '#8a8f92'); for (const [su, sv] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
        const m = at(su * (PL / 2 - 6), sv * (PW / 2 + 6)), y = Hp(m.x, m.z); S.cylinder(m.x, y, m.z, .18, 16, 8, .12);
        col(S, '#3a3d40'); S.box(m.x, y + 15.8, m.z, 3.2, .6, .5, yaw); col(S, '#fff6d8'); S.box(m.x, y + 15.7, m.z, 3, .08, .4, yaw); col(S, '#8a8f92');
      }
      { const c = at(-PL / 2 - 14, PW / 2 - 4), y = Hp(c.x, c.z);   // clubhouse: low, flat-roofed with a pent canopy
        col(S, '#d9d3c4'); S.box(c.x, y, c.z, 14, 3.2, 7, yaw + Math.PI / 2); col(S, '#555a60'); S.box(c.x, y + 3.2, c.z, 14.8, .25, 7.8, yaw + Math.PI / 2);
        col(S, '#3c4650'); const f = at(-PL / 2 - 14 + 3.6, PW / 2 - 4); for (let i = -2; i <= 2; i++) { const w = at(-PL / 2 - 14 - 3.55, PW / 2 - 4 + i * 2.6); S.box(w.x, y + 1.2, w.z, .06, 1.1, 1.5, yaw + Math.PI / 2); }
        col(S, '#2f5a8a'); S.box(c.x, y + 3.45, c.z, 5, .6, .1, yaw + Math.PI / 2); void f; }
      for (const s of [-1, 1]) { const d = at(0, s * (PW / 2 + 2)); col(S, '#4a6a8a'); S.box(d.x, Hp(d.x, d.z), d.z, .8, 2.1, 5, yaw); col(S, '#9aa8b0'); S.box(d.x, Hp(d.x, d.z) + 2.1, d.z, 1.6, .06, 5.4, yaw); }   // dugouts
      for (let i = 0; i < 6; i++) { const q = at(-PL / 2 - 8 + i * 1.2, PW / 2 + 3.5); if (free(q.x, q.z, 1)) person(S, q.x, Hp(q.x, q.z), q.z, yaw + 2, 'stand', 600 + i); }
      for (let i = 0; i < 4; i++) { const q = at(-PL / 2 - 16, -PW / 2 + 2 + i * 3); if (free(q.x, q.z, 2.5)) car(S, q.x, Hp(q.x, q.z), q.z, yaw + Math.PI / 2, ['#6a7a8a', '#9a3a30', '#d8d8d4', '#2f3a4a'][i]); }

      // 2. the Belmer Bach: willows and alder on its banks (the engine's willow), timber rails on the street decks it runs under
      let t = 0; const grow = (x, z, i, sp, s) => { if (t > 160 || !nearRoute(x, z, 260) || city.buildingNear(x, z, 3) || !free(x, z, 2.2)) return; (city.dressTrees ||= []).push({ x, z, seed: 1500 + i, y: H(x, z) - .1, sp, s, near: true }); t++; };
      X.stream.forEach((st, si) => {
        if (st.tunnel) return; const pts = st.pts.map(P);
        for (let i = 0; i + 1 < pts.length; i++) { const a = pts[i], b = pts[i + 1], len = Math.hypot(b.x - a.x, b.z - a.z); if (len < 1) continue;
          const tx = (b.x - a.x) / len, tz = (b.z - a.z) / len, n = Math.floor(len / 9);
          for (let j = 0; j < n; j++) { const f = (j + .4 + hash(si * 5 + i + j) * .4) / n, side = (j + i) % 2 ? 1 : -1, off = 4.5 + hash(j * 3 + i) * 3, x = a.x + (b.x - a.x) * f - tz * off * side, z = a.z + (b.z - a.z) * f + tx * off * side;
            const w = hash(si + i * 7 + j * 3) < .6; grow(x, z, si * 1000 + i * 30 + j, w ? 'tt_willow' : 'tt_birch', w ? .36 + hash(j) * .1 : .3); } }
      });
      for (const c of X.crossings) { if (!c.bridge) continue; const q = P(c.p); if (!nearRoute(q.x, q.z, 120)) continue; const yw = c.yaw, f = { x: Math.sin(yw), z: Math.cos(yw) }, a = { x: Math.cos(yw), z: -Math.sin(yw) }, hw = 4.2;
        for (const s of [-1, 1]) railing(S, [-6, 6].map((e) => ({ x: q.x + f.x * e + a.x * hw * s, z: q.z + f.z * e + a.z * hw * s })), (x, z) => H(q.x, q.z) + .12, false, 1.0, '#7a5f40'); }

      // 3. the Bornheide: its edge, a ragged line of young oak and birch trees inside the ring, only near the ride
      const bh = X.bornheide[0], br = ring(bh.ring.slice(0, -1)); let e = 0;
      for (let i = 0; i < br.length; i++) { const a = br[i], b = br[(i + 1) % br.length], len = Math.hypot(b.x - a.x, b.z - a.z), n = Math.floor(len / 7); for (let j = 0; j < n; j++) { const f = (j + hash(i * 9 + j) * .6) / n, x = a.x + (b.x - a.x) * f, z = a.z + (b.z - a.z) * f; if (e < 70 && nearRoute(x, z, 240)) { const px = x + (centroid(br).x - x) * .02, pz = z + (centroid(br).z - z) * .02; const before = t; grow(px, pz, 4000 + i * 20 + j, hash(j + i) < .5 ? 'tt_redoak' : 'tt_birch', .42 + hash(i + j * 3) * .14); if (t > before) e++; } } }
      k.finish();
    },
  };
}
