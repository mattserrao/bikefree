// Osnabrück detail pass 4, item 1 · Hauptbahnhof front (hero os_hbf_front). Real positions from OSM (routes/scenes/osnabrueck-extras.json "hbf",
// tools/osnabrueck/extras_osm.py): the Bahnhofs-Garage (the plain white box of the city data becomes a parking garage: slab bands, dark open bays,
// columns, a parapet and light masts, the blue P), the platform-front canopies and bus shelters, bus stop poles, a taxi rank, bike hoops with bikes,
// bins, bollards, guide posts and a few people. One kit mesh.
import * as THREE from '../../../../../vendor/three.js';
import { hash } from '../../core/mesh-builder.js';
import { centroid, inPoly, scaleRing, V } from '../../city/hero-geom.js';
import { kitOf, col, person, rackRow, roundBin, bollard, car, curvedBench } from './extras-lib.js';

export function stationModels(ctx) {
  const { claim, clearUnder } = ctx;
  return {
    os_hbf_front() {
      const k = kitOf(ctx, 'Hauptbahnhof front'); if (!k) return;
      const { S, extras, P, ring, H, free, city } = k, X = extras.hbf; if (!X) return;
      const dist = (p, q) => Math.hypot(p.x - q.x, p.z - q.z);

      // 1. the Parkhaus
      if (X.garage?.ring) {
        const g = ring(X.garage.ring), c = centroid(g);
        claim(c, 14); clearUnder(scaleRing(g, 1.02, c));
        let base = Infinity; for (const p of g) base = Math.min(base, H(p.x, p.z)); base -= .3;
        const LV = 4, FH = 3.05, top = base + LV * FH + .3;
        col(S, '#2c2f32'); for (let i = 0; i < g.length; i++) {            // the dark interior seen through the open bays
          const a = scaleRing(g, .985, c)[i], b = scaleRing(g, .985, c)[(i + 1) % g.length];
          S.quad(V(a.x, base, a.z), V(b.x, base, b.z), V(b.x, top, b.z), V(a.x, top, a.z));
        }
        const inner = scaleRing(g, .985, c);
        for (let i = 0; i < inner.length; i++) {
          const a = g[i], b = g[(i + 1) % g.length], len = Math.hypot(b.x - a.x, b.z - a.z); if (len < .3) continue;
          const yaw = Math.atan2(b.x - a.x, b.z - a.z), mx = (a.x + b.x) / 2, mz = (a.z + b.z) / 2;
          col(S, '#a8a7a0');
          for (let l = 0; l <= LV; l++) S.box(mx, base + l * FH, mz, .5, l === LV ? 1.1 : .95, len + .05, yaw);   // slab edges and the parapet
          const n = Math.max(1, Math.round(len / 4.8));
          col(S, '#b4b3ab'); for (let j = 0; j <= n; j++) { const t = j / n; S.box(a.x + (b.x - a.x) * t, base, a.z + (b.z - a.z) * t, .5, LV * FH, .5, yaw); }   // columns
          col(S, '#4c5156'); for (let l = 0; l < LV; l++) S.box(mx, base + l * FH + 1.0, mz, .08, .14, len * .98, yaw);   // the guard rail glimpsed in each bay
        }
        col(S, '#a8a7a0'); const r = scaleRing(g, 1, c);   // the roof deck
        for (let i = 0; i < r.length; i++) { /* flat deck: a fan from the centroid */
          const a = r[i], b = r[(i + 1) % r.length]; S.triangle(V(c.x, top - .1, c.z), V(b.x, top - .1, b.z), V(a.x, top - .1, a.z)); S.triangle(V(c.x, top - .1, c.z), V(a.x, top - .1, a.z), V(b.x, top - .1, b.z));
        }
        for (let i = 0; i < g.length; i += Math.max(1, Math.round(g.length / 5))) { col(S, '#4a4f54'); S.cylinder(g[i].x * .94 + c.x * .06, top, g[i].z * .94 + c.z * .06, .1, 5, 6); }
        // the blue P sign on the road-side corner (the corner nearest the station forecourt)
        const sp = P([52.2722, 8.0599]); let best = 0, bd = 1e9; g.forEach((p, i) => { const d = dist(p, sp); if (d < bd) { bd = d; best = i; } });
        const q = g[best], out = { x: q.x - c.x, z: q.z - c.z }, ol = Math.hypot(out.x, out.z) || 1, yaw = Math.atan2(out.x, out.z);
        col(S, '#1f4f9e'); S.box(q.x + out.x / ol * .5, base + LV * FH - 1.6, q.z + out.z / ol * .5, 1.6, 1.6, .2, yaw);
        col(S, '#f2f2f2'); S.box(q.x + out.x / ol * .62, base + LV * FH - 1.2, q.z + out.z / ol * .62, .22, .8, .08, yaw); S.box(q.x + out.x / ol * .62, base + LV * FH - .75, q.z + out.z / ol * .62, .6, .22, .08, yaw);
      }

      // 2. platform-front canopies and bus shelters: a thin flat roof on posts
      const roofOver = (rg, y, c1, c2) => {
        const c = centroid(rg); col(S, c1);
        for (let i = 0; i < rg.length; i++) { const a = rg[i], b = rg[(i + 1) % rg.length]; S.triangle(V(c.x, y, c.z), V(b.x, y, b.z), V(a.x, y, a.z)); S.triangle(V(c.x, y, c.z), V(a.x, y, a.z), V(b.x, y, b.z)); }
        col(S, c2);
        for (let i = 0; i < rg.length; i++) {
          const a = rg[i], b = rg[(i + 1) % rg.length], len = Math.hypot(b.x - a.x, b.z - a.z); if (len < .2) continue;
          S.box((a.x + b.x) / 2, y - .12, (a.z + b.z) / 2, .16, .26, len, Math.atan2(b.x - a.x, b.z - a.z));
          const n = Math.max(1, Math.round(len / 6)); for (let j = 0; j < n; j++) { const t = (j + .5) / n, x = a.x + (b.x - a.x) * t, z = a.z + (b.z - a.z) * t; if (free(x, z, .3)) S.box(x, H(x, z), z, .16, y - H(x, z) - .12, .16, 0); }
        }
      };
      for (const cn of X.canopies || []) { const rg = ring(cn.ring.slice(0, -1)); if (rg.length < 3) continue; const c = centroid(rg); if (dist(c, P([52.2726, 8.0602])) > 160) continue; roofOver(rg, Math.max(...rg.map((p) => H(p.x, p.z))) + 4.6, '#cfd2d4', '#7c8286'); }
      for (const sh of X.shelters || []) {
        const rg = ring(sh.ring.slice(0, -1)); if (rg.length < 3) continue;
        roofOver(rg, Math.max(...rg.map((p) => H(p.x, p.z))) + 3.1, '#bcc1c4', '#5d646a');
        const c = centroid(rg), a = rg[0], b = rg[1], yaw = Math.atan2(b.x - a.x, b.z - a.z), len = Math.hypot(b.x - a.x, b.z - a.z);
        if (len > 10) { col(S, '#9cb6bd'); S.box(c.x, H(c.x, c.z) + .5, c.z, .05, 1.8, len * .86, yaw); }   // glass back panel
      }

      // 3. bus stop poles with H signs and a bench
      for (const [i, s] of (X.busStops || []).entries()) {
        const p = P(s.p); if (!free(p.x, p.z, .4)) continue; const y = H(p.x, p.z);
        col(S, '#4a4f54'); S.cylinder(p.x, y, p.z, .04, 2.8, 6); col(S, '#f3d21c'); S.box(p.x, y + 2.35, p.z, .5, .5, .05, i);
        col(S, '#1f6b35'); S.box(p.x, y + 2.0, p.z, .4, .12, .05, i);
      }

      // 4. taxi rank and a few cars at the kerb
      if (X.taxi?.[0]) {
        const t = P(X.taxi[0]), sh = X.shelters?.[0] ? ring(X.shelters[0].ring) : null;
        const yaw = sh ? Math.atan2(sh[1].x - sh[0].x, sh[1].z - sh[0].z) : 0, f = { x: Math.sin(yaw), z: Math.cos(yaw) };
        for (let n = 0; n < 3; n++) { const x = t.x + f.x * n * 5.6, z = t.z + f.z * n * 5.6; if (free(x, z, 2.4)) car(S, x, H(x, z), z, yaw, n === 1 ? '#d8d8d4' : '#ead9a6', true); }
        col(S, '#2a5aa8'); S.cylinder(t.x - f.x * 3.4, H(t.x, t.z), t.z - f.z * 3.4, .04, 2.6, 6); S.box(t.x - f.x * 3.4, H(t.x, t.z) + 2.15, t.z - f.z * 3.4, .5, .5, .05, yaw);
      }

      // 5. bike hoops with bikes, bins, bollards, guide posts
      for (const [i, b] of (X.bikeParking || []).entries()) {
        if (b.type === 'building') continue; const p = P(b.p); if (!free(p.x, p.z, 2)) continue;
        const n = Math.min(12, Math.max(6, Math.round(b.cap / 5))); rackRow(S, p.x, H(p.x, p.z), p.z, .35 + i, n, .72, 11 + i * 17);
        if (b.covered) { col(S, '#8aa0a6'); S.box(p.x, H(p.x, p.z) + 2.4, p.z, 2.4, .08, n * .72 + 1, .35 + i); }
      }
      for (const b of X.bins || []) { const p = P(b); if (free(p.x, p.z, .4)) roundBin(S, p.x, H(p.x, p.z), p.z); }
      for (const b of X.bollards || []) { const p = P(b); if (free(p.x, p.z, .4)) bollard(S, p.x, H(p.x, p.z), p.z); }
      for (const b of X.guideposts || []) { const p = P(b); if (free(p.x, p.z, .5)) { col(S, '#8a8f93'); S.box(p.x, H(p.x, p.z), p.z, .35, 2.1, .12, hash(p.x) * 3); col(S, '#d6a21c'); S.box(p.x, H(p.x, p.z) + 1.5, p.z, .3, .3, .14, hash(p.x) * 3); } }

      // 6. people waiting at the shelters and crossing the forecourt
      let seed = 1;
      for (const sh of (X.shelters || []).slice(0, 4)) {
        const rg = ring(sh.ring.slice(0, -1)), c = centroid(rg);
        for (let j = 0; j < 4; j++) {
          const x = c.x + (hash(seed * 4.1) - .5) * 16, z = c.z + (hash(seed * 6.7) - .5) * 16; seed++;
          if (inPoly(rg, x, z) || dist({ x, z }, c) < 14) if (free(x, z, .5)) person(S, x, H(x, z), z, hash(seed) * 6.28, 'stand', seed);
        }
      }
      k.finish();
    },
  };
}
