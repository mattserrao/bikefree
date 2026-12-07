// Osnabrück detail pass 4, item 3 · Schlossgarten, after the 2021 POLA redesign (hero os_garden_plus; extends os_gates_fountain / os_gates_parterre, which stay).
// OSM positions (routes/scenes/osnabrueck-extras.json "garden"): the circular fountain field with jets and gargoyles on the palace axis, symmetric lawns with
// clipped low hedges and autumn perennial / grass beds behind low railings, water-bound gravel paths (no asphalt), iron-grey curved benches (some in rows),
// round bins, young trees from the tree engine (city.dressTrees), students on blankets, people on the fountain edge, bikes on stands, and the play lawn:
// a pergola on the axis, a sand area, coloured hills with trampolines.
import * as THREE from '../../../../../vendor/three.js';
import { hash, ribbon } from '../../core/mesh-builder.js';
import { centroid, inPoly, V, cap } from '../../city/hero-geom.js';
import { kitOf, col, person, rackRow, roundBin, curvedBench, railing, tuft, TAU } from './extras-lib.js';

const GRAVEL = '#b9a98a', AUTUMN = ['#b5512c', '#c9892d', '#8c3d2a', '#d1a63a', '#7d5a2c', '#a0602e'], GRASSES = ['#c9b27a', '#bfa566', '#d4c08a'];

export function gardenModels(ctx) {
  const { L, city } = ctx;
  return {
    os_garden_plus() {
      const k = kitOf(ctx, 'Schlossgarten'); if (!k) return;
      const { S, extras, P, ring, H, free } = k, X = extras.garden; if (!X) return;
      const fr = ring(X.fountain.slice(0, -1)), fc = centroid(fr); let fR = 0; for (const p of fr) fR += Math.hypot(p.x - fc.x, p.z - fc.z); fR /= fr.length;
      const fy = H(fc.x, fc.z), park = ring(X.park.slice(0, -1));
      const inPark = (x, z) => inPoly(park, x, z) && !inPoly(fr, x, z) && L.routeDist ? L.routeDist(x, z) > 4.5 : true;
      const ok = (x, z, r = .5) => free(x, z, r) && inPoly(park, x, z);
      const lift = (x, z, a = .06) => H(x, z) + a;
      const near = (x, z, c, r) => Math.hypot(x - c.x, z - c.z) < r;
      S.cur.aTS = [0, 0];

      // 1. the fountain field: a gravel apron round the basin, a stone rim, the jets, gargoyle spouts
      const ap = [];
      for (let i = 0; i <= 32; i++) { const a = i / 32 * TAU; ap.push({ x: fc.x + Math.cos(a) * (fR + 5.5), y: 0, z: fc.z + Math.sin(a) * (fR + 5.5) }); }
      col(S, GRAVEL); for (let r = fR + 1.4; r < fR + 5.5; r += 2.8) {
        const pts = []; for (let i = 0; i <= 32; i++) { const a = i / 32 * TAU, x = fc.x + Math.cos(a) * r, z = fc.z + Math.sin(a) * r; pts.push({ x, y: lift(x, z, .04), z }); }
        ribbon(S, pts, 2.9, 0, 6);
      }
      col(S, '#a7a49b'); for (let i = 0; i < 24; i++) { const a = i / 24 * TAU, b = (i + 1) / 24 * TAU, x = fc.x + Math.cos((a + b) / 2) * (fR + .3), z = fc.z + Math.sin((a + b) / 2) * (fR + .3); S.box(x, fy - .1, z, .55, .62, TAU * (fR + .3) / 24 + .06, Math.atan2(-Math.sin((a + b) / 2), Math.cos((a + b) / 2)) + Math.PI / 2 * 0 + 0); }
      col(S, '#e8f0f2'); for (const [r, h] of [[0, 4.2], [2.6, 2.2], [-2.6, 2.2], [0, 2.0]]) { const a = r ? (r > 0 ? 0 : Math.PI) : 0, rr = Math.abs(r) || .01; S.pyramid(fc.x + Math.cos(a) * rr, fy + .3, fc.z + Math.sin(a) * rr, .32, h, .32, 0); }
      col(S, '#e8f0f2'); for (let i = 0; i < 8; i++) { const a = i / 8 * TAU, rr = fR * .62; S.pyramid(fc.x + Math.cos(a) * rr, fy + .2, fc.z + Math.sin(a) * rr, .22, 1.3 + hash(i) * .5, .22, 0); }
      col(S, '#6f7a68'); for (let i = 0; i < 6; i++) { const a = i / 6 * TAU, x = fc.x + Math.cos(a) * (fR + .1), z = fc.z + Math.sin(a) * (fR + .1); S.box(x, fy + .45, z, .3, .3, .45, -a + Math.PI / 2); }   // gargoyles
      // people on the rim
      for (let i = 0; i < 9; i++) { const a = (i * .7 + .3) / 1 + hash(i) * .4, x = fc.x + Math.cos(a) * (fR + 1.05), z = fc.z + Math.sin(a) * (fR + 1.05); person(S, x, fy + .5, z, -a - Math.PI / 2 + Math.PI, 'sit', 40 + i); }

      // 2. the palace axis (toward the Schloss: local -z of the fountain) and its lawns; low clipped hedges framing the parterre, beds with railings
      const ax = { x: 0, z: -1 }, sx = { x: 1, z: 0 };
      const bed = (cx, cz, w, l, seed, railed) => {
        if (!ok(cx, cz, 1)) return;
        const y = H(cx, cz);
        col(S, '#6a5a38'); S.box(cx, y, cz, w, .06, l, 0);   // the soil
        const n = Math.round(w * l / 1.8);
        for (let i = 0; i < n; i++) {
          const x = cx + (hash(seed + i * 3.1) - .5) * (w - .4), z = cz + (hash(seed + i * 5.3) - .5) * (l - .4);
          if (hash(seed + i * 9.1) < .45) tuft(S, x, y, z, .5 + hash(i + seed) * .35, .45 + hash(i * 2 + seed) * .55, GRASSES[i % 3]);
          else tuft(S, x, y, z, .55, .35 + hash(i + seed) * .3, AUTUMN[Math.floor(hash(seed + i * 7.7) * AUTUMN.length)]);
        }
        col(S, '#2f5a30'); for (const [dx, dz, ww, ll] of [[0, -l / 2 - .3, w + .9, .5], [0, l / 2 + .3, w + .9, .5], [-w / 2 - .3, 0, .5, l], [w / 2 + .3, 0, .5, l]]) S.box(cx + dx, y, cz + dz, ww, .55, ll, 0);   // the low clipped hedge
        if (railed) railing(S, [{ x: cx - w / 2 - .9, z: cz - l / 2 - .9 }, { x: cx + w / 2 + .9, z: cz - l / 2 - .9 }, { x: cx + w / 2 + .9, z: cz + l / 2 + .9 }, { x: cx - w / 2 - .9, z: cz + l / 2 + .9 }], H, true, .5);
      };
      let n = 0;
      for (const side of [-1, 1]) for (const d of [fR + 12, fR + 25]) { bed(fc.x + side * 9.5 + ax.x * d, fc.z + ax.z * d, 5.5, 9, 3 + n * 17, n % 2 === 0); n++; }
      for (const h of X.hedges) { const pts = h.map(P); col(S, '#335f33'); for (let i = 0; i + 1 < pts.length; i++) { const a = pts[i], b = pts[i + 1], len = Math.hypot(b.x - a.x, b.z - a.z); if (len > .1 && free((a.x + b.x) / 2, (a.z + b.z) / 2, .5)) S.box((a.x + b.x) / 2, H(a.x, a.z), (a.z + b.z) / 2, .55, .7, len, Math.atan2(b.x - a.x, b.z - a.z)); } }
      // perennial / grass patches in the OSM grass areas
      for (const [gi, g] of X.grass.entries()) { const rg = ring(g.slice(0, -1)); const c = centroid(rg); let cnt = 0; for (let t = 0; t < 40 && cnt < 12; t++) { const x = c.x + (hash(gi * 7 + t * 2.3) - .5) * 14, z = c.z + (hash(gi * 3 + t * 4.1) - .5) * 14; if (inPoly(rg, x, z) && ok(x, z, .4)) { tuft(S, x, H(x, z), z, .7, .6 + hash(t) * .6, hash(t + gi) < .5 ? GRASSES[t % 3] : AUTUMN[t % 6]); cnt++; } } }

      // 3. water-bound gravel paths (not the asphalt ones): ribbons in warm grey-tan
      col(S, GRAVEL);
      for (const p of X.paths) {
        if (/asphalt|concrete/.test(p.surface || '') ) continue;
        const pts = p.pts.map(P).filter((q) => inPoly(park, q.x, q.z)).map((q) => ({ x: q.x, y: lift(q.x, q.z, .07), z: q.z }));
        if (pts.length > 1) ribbon(S, pts, 2.2, 0, 4);
      }

      // 4. young trees (engine): the OSM trees + rows, ~40, in a mix of the town species, kept low and young
      const SP = ['tt_beech', 'tt_birch', 'tt_redoak', 'tt_sugarmaple', 'tt_elm'];
      let trees = 0; const grow = (x, z, i) => { if (trees >= 42 || !ok(x, z, 1.2) || near(x, z, fc, fR + 1)) return; (city.dressTrees ||= []).push({ x, z, seed: 900 + i, y: H(x, z) - .1, sp: SP[i % SP.length], s: .26 + .06 * hash(i), near: true }); trees++;
        col(S, '#3a3a3a'); railing(S, [{ x: x - 1, z: z - 1 }, { x: x + 1, z: z - 1 }, { x: x + 1, z: z + 1 }, { x: x - 1, z: z + 1 }], H, true, .45); };   // a low railing guards each
      X.trees.forEach((t, i) => { const q = P(t); grow(q.x, q.z, i); });
      X.treeRows.forEach((r, ri) => { const pts = r.map(P); for (let i = 0; i + 1 < pts.length; i++) { const a = pts[i], b = pts[i + 1], len = Math.hypot(b.x - a.x, b.z - a.z), m = Math.floor(len / 9); for (let j = 1; j <= m; j++) grow(a.x + (b.x - a.x) * j / (m + 1), a.z + (b.z - a.z) * j / (m + 1), 100 + ri * 10 + j); } });

      // 5. furniture: iron-grey curved benches (rows near the axis), round bins, bikes on stands
      X.benches.forEach((b, i) => { const q = P(b); if (!ok(q.x, q.z, .8)) return; const to = { x: fc.x - q.x, z: fc.z - q.z }; curvedBench(S, q.x, H(q.x, q.z), q.z, Math.atan2(to.x, to.z) + (hash(i) < .5 ? 0 : Math.PI), i % 5 === 0 ? 2 : 1); if (i % 3 === 0) roundBin(S, q.x + 1.6, H(q.x, q.z), q.z + .6); });
      for (let i = 0; i < 6; i++) { const a = i / 6 * TAU + .3, x = fc.x + Math.cos(a) * (fR + 8.5), z = fc.z + Math.sin(a) * (fR + 8.5); if (ok(x, z, 1)) curvedBench(S, x, H(x, z), z, a + Math.PI, 2); }
      for (const [i, b] of X.bikeParking.entries()) { const q = P(b.p); if (ok(q.x, q.z, 1.5)) rackRow(S, q.x, H(q.x, q.z), q.z, 0, 8, .6, 70 + i * 13); }

      // 6. students on blankets on the lawns
      const blanket = (x, z, i) => { const y = H(x, z); col(S, ['#a64a3a', '#3a6a8a', '#d0b04a', '#6a8a52'][i % 4]); S.box(x, y, z, 1.7, .04, 1.4, hash(i) * 3); const ys = hash(i) * 3;
        person(S, x - .35, y + .04, z, ys, 'sit', 200 + i); person(S, x + .45, y + .04, z + .1, ys + 1, 'lie', 300 + i); if (i % 2) person(S, x, y + .04, z - .5, ys + 3, 'sit', 400 + i); };
      let b = 0; for (let t = 0; t < 60 && b < 7; t++) { const d = fR + 10 + hash(t * 2.1) * 30, side = hash(t * 3.7) < .5 ? -1 : 1, x = fc.x + side * (14 + hash(t) * 14), z = fc.z - d; if (ok(x, z, 2) && !near(x, z, fc, fR + 7)) blanket(x, z, b++); }

      // 7. the play lawn: pergola on the axis, sand, coloured hills with trampolines
      const pg = ring(X.playground.slice(0, -1)), pc = centroid(pg);
      col(S, '#b8a77c'); cap(S, pg.map((p) => ({ x: p.x * .86 + pc.x * .14, z: p.z * .86 + pc.z * .14 })), H(pc.x, pc.z) + .08);
      { const y = H(pc.x, pc.z); col(S, '#8a6a46'); for (const [dx, dz] of [[-3, -2.2], [3, -2.2], [-3, 2.2], [3, 2.2]]) S.box(pc.x + dx, y, pc.z + dz, .22, 3.2, .22, 0);
        for (let i = -3; i <= 3; i++) S.box(pc.x + i * .95, y + 3.1, pc.z, .12, .16, 5.2, 0); S.box(pc.x - 3, y + 3, pc.z - 2.2, .22, .2, 4.8, 0); S.box(pc.x + 3, y + 3, pc.z - 2.2, .22, .2, 4.8, 0);
        [['#d94f3d', -9, 3], ['#e5b92e', -4, 6.5], ['#3d8fd1', 8, 4], ['#5aa84a', 3.5, 7.5]].forEach(([c, dx, dz], i) => { const x = pc.x + dx, z = pc.z + dz; if (!inPoly(pg, x, z) && !ok(x, z, 2)) return; col(S, c); S.cylinder(x, H(x, z), z, 2.6, .9, 14, 1.6); col(S, '#1c1c20'); S.cylinder(x, H(x, z) + .88, z, 1.1, .06, 12);
          col(S, '#5a5f66'); S.cylinder(x, H(x, z) + .88, z, 1.14, .02, 12); if (i % 2 === 0) person(S, x, H(x, z) + .94, z, i, 'stand', 500 + i); });
        for (let i = 0; i < 5; i++) person(S, pc.x - 4 + i * 2, y + .08, pc.z - 6, i * 1.3, 'stand', 520 + i);
      }
      k.finish();
    },
  };
}
