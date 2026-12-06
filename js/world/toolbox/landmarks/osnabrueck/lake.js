// Osnabrück v2, work package A: the lake loop's extras (route scene osnabrueck, docs/osnabrueck/AGENTS.md).
//
//   os_lake_landwehr   the Eversburg Landwehr (~2384 m): the medieval border bank and ditch the lake path cuts through.
//                      The ditch is the mapped Landwehrgraben (OSM way 836948326, "Landwehrgraben/ Birke", 207 m north
//                      from the path); the bank stands behind it on the town's side (east), "as a rule the ramparts were
//                      made from the excavation of the ditches" (Wikipedia, Landwehr (border)): ~1.4 m over the ground,
//                      ~6 m at its foot, a rounded top, old and grassed, under the woods; the path passes through a gap.
//                      The city's information board stands where OSM maps it ("Historische Landwehr Eversburg", node
//                      1677384059). Heights are estimates (no published section): a low, worn bank, not a rampart.
//   os_lake_minigolf   the Minigolfanlage Rubbenbruchsee (~2447 m, 33 m off; OSM way 180709647): 18 concrete lanes of
//                      the standard Beton (Bongni) system, 12 × 1.25 m with flat-iron edges (de.wikipedia "Minigolf"), in
//                      rows inside the mapped area. The site (minigolf-osnabrueck.de) also has Miniaturgolf and Pit-Pat
//                      lanes and a clubhouse (the clubhouse is the city's OSM building); without a photo of the layout the
//                      rows are laid out plainly, not copied hole by hole.
// Sources: docs/osnabrueck/REFERENCES.md (Lake and Heger Holz).
const DITCH = [[52.2908836, 7.9877312], [52.2923871, 7.9873198], [52.2926947, 7.9872805], [52.2927236, 7.9873122], [52.2927376, 7.9874867]];
const BOARD = [52.2909339, 7.9876136];
const GOLF = [[52.2920581, 7.988768], [52.291257, 7.988955], [52.2911889, 7.9889671], [52.2913487, 7.9897397], [52.2915721, 7.9897366],
  [52.2915743, 7.9898329], [52.2916948, 7.9899978], [52.2917486, 7.9898204], [52.2920122, 7.9897952], [52.2920059, 7.9893589],
  [52.2920398, 7.9891034], [52.2921285, 7.9889139]];

const inPoly = (P, x, z) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const a = P[i], b = P[j]; if ((a.z > z) !== (b.z > z) && x < (b.x - a.x) * (z - a.z) / (b.z - a.z) + a.x) c = !c; } return c; };

export function lakeModels(ctx) {
  const { city, L, S, out, local } = ctx;
  const zones = (out.zones ||= []);
  const H = (x, z) => L.heightAt(x, z);
  const stats = (out.osLake ||= { tris: 0 });
  const t0 = () => S.i.length;
  return {
    os_lake_landwehr() {
      const start = t0();
      const P = DITCH.map(([a, b]) => local(a, b));
      // the bank: a rounded ridge 4–9 m east of the ditch's line, cross-section in 5 strips, cut where the route passes
      const prof = [[3.2, 0], [4.6, .8], [5.8, 1.35], [7.0, 1.35], [8.2, .8], [9.6, 0]];
      const cols = ['#5f5536', '#5d5a34', '#56592f', '#56592f', '#5d5a34', '#5f5536'];
      const pts = [];
      for (let i = 1; i < P.length; i++) {
        const a = P[i - 1], b = P[i], len = Math.hypot(b.x - a.x, b.z - a.z), n = Math.max(1, Math.round(len / 3));
        for (let k = i === 1 ? 0 : 1; k <= n; k++) pts.push({ x: a.x + (b.x - a.x) * k / n, z: a.z + (b.z - a.z) * k / n });
      }
      const across = pts.map((p, i) => {
        const q = pts[Math.min(pts.length - 1, i + 1)], r = pts[Math.max(0, i - 1)], dx = q.x - r.x, dz = q.z - r.z, l = Math.hypot(dx, dz) || 1;
        let nx = dz / l, nz = -dx / l; if (nx < 0) { nx = -nx; nz = -nz; }   // (the east side: the town's)
        return prof.map(([o, h]) => { const x = p.x + nx * o, z = p.z + nz * o; return { x, y: H(x, z) + h - .05, z }; });
      });
      const open = (p) => (L.routeDist?.(p.x, p.z)?.d ?? 99) < 4.2 || L.onStreet?.(p.x, p.z, .5);
      for (let i = 1; i < across.length; i++) {
        const A = across[i - 1], B = across[i];
        if (A.some(open) || B.some(open)) continue;   // the path's gap through the bank
        for (let k = 1; k < prof.length; k++) { S.color(cols[k - 1]); S.quad(A[k - 1], B[k - 1], B[k], A[k]); }
        // the bank's ends: closed where the gap begins (a sloped cap)
      }
      // the ditch: a dark, damp strip along its line (the ground is not cut: a wet bottom and its banks' shade)
      S.color('#3b3a2a');
      for (let i = 1; i < pts.length; i++) {
        const a = pts[i - 1], b = pts[i], dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz) || 1, nx = dz / l * .9, nz = -dx / l * .9;
        if (open(a) || open(b)) continue;
        const v = (p, s) => ({ x: p.x + nx * s, y: H(p.x + nx * s, p.z + nz * s) + .03, z: p.z + nz * s });
        S.quad(v(a, -1), v(b, -1), v(b, 1), v(a, 1));
      }
      // the information board (two posts, a sloped board)
      const q = local(BOARD[0], BOARD[1]), g = H(q.x, q.z), r = L.routeDist?.(q.x, q.z);
      const yaw = r ? Math.atan2(city.index.xs[r.i] - q.x, city.index.zs[r.i] - q.z) : 0;
      S.color('#5a4630'); S.box(q.x - Math.cos(yaw) * .45, g, q.z + Math.sin(yaw) * .45, .09, 1.5, .09, yaw); S.box(q.x + Math.cos(yaw) * .45, g, q.z - Math.sin(yaw) * .45, .09, 1.5, .09, yaw);
      S.color('#2f4a3a'); S.box(q.x, g + .95, q.z, 1.15, .75, .05, yaw);
      zones.push({ c: q, r: 1.2 });
      stats.tris += (S.i.length - start) / 3;
    },
    os_lake_minigolf() {
      const start = t0();
      const P = GOLF.map(([a, b]) => local(a, b));
      let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity; for (const p of P) { x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); z0 = Math.min(z0, p.z); z1 = Math.max(z1, p.z); }
      // lanes along the area's long axis (north–south), in rows 3.2 m apart; 18 placed where a whole lane fits
      let placed = 0;
      for (let x = x0 + 3; x < x1 - 2 && placed < 18; x += 3.2) for (let z = z0 + 8; z + 6.5 < z1 && placed < 18; z += 14) {
        const ends = [[x, z - 6.2], [x, z + 6.2], [x - .8, z], [x + .8, z]];
        if (!ends.every(([a, b]) => inPoly(P, a, b)) || city.buildingNear(x, z, 2)) continue;
        const g = Math.min(H(x, z - 6), H(x, z + 6), H(x, z)) - .02;
        S.color('#8d8f86'); S.box(x, g, z, 1.25, .16, 12);              // the concrete piste
        S.color('#3f6b45'); S.box(x, g + .16, z, 1.05, .01, 11.8);      // its painted face
        S.color('#6a6d6e'); S.box(x - .64, g, z, .05, .26, 12); S.box(x + .64, g, z, .05, .26, 12);   // flat-iron edges
        const kind = placed % 6;   // an obstacle mid-lane: a bump, a ramp, gates, a block
        S.color('#a4a39a');
        if (kind === 0) S.box(x, g + .16, z, .9, .12, 1.2); else if (kind === 1) S.box(x, g + .16, z + 2, .3, .22, .3);
        else if (kind === 2) { S.box(x - .35, g + .16, z, .3, .25, .3); S.box(x + .35, g + .16, z, .3, .25, .3); } else if (kind === 3) S.box(x, g + .16, z - 1, 1.05, .08, 2.5);
        S.color('#e8e6dc'); S.cylinder(x, g + .17, z + 5.4, .05, .01, 6);   // the hole's ring
        placed++;
      }
      zones.push({ c: { x: (x0 + x1) / 2, z: (z0 + z1) / 2 }, r: Math.hypot(x1 - x0, z1 - z0) / 2 });
      stats.tris += (S.i.length - start) / 3; stats.lanes = placed;
    },
  };
}
