// Osnabrück · ends (work package D, docs/osnabrueck/AGENTS.md): the lollipop's two ends and the sights along its stick.
// ctx: { city, L, W, S, N, glows, beacons, out, claim, clearUnder, ground, groundMax, wall, local } (js/world/toolbox/city/heroes.js)
// The Blender kit is models/osnabrueck/ends.json (tools/blender/osnabrueck/ends.py): city.kits, appended into S (one draw).
//
//   os_ends_lake        Rubbenbruchsee (0–2940 m): the benches where OSM maps them (amenity=bench, 20 along the path), reeds
//                       along the shore wherever the path runs within 40 m of the water, the Café-Bistro am Rubbenbruchsee
//                       (OSM way 156297370) with its lakeside terrace, the Tretbootverleih (way 155334957): a landing stage
//                       and its pedal boats. Lake: 24 ha, ~1 km north–south, pedal boats and restaurants on the north side,
//                       "numerous benches" round its 3.2 km path (en.wikipedia "Rubbenbruchsee")
//   os_ends_echo        Hermann Pohlmann's "Erdskulptur II (1)" (Echo project, 1989): five sandstone blocks standing across
//                       the Westerberg path (Kunsthalle Osnabrück, Kunst im öffentlichen Raum; OSM nodes 10840487172–76)
//   os_ends_botanic     the Botanischer Garten in its old Muschelkalk quarry (OSM way 24697501) and the Steinbruch Westerberg
//                       (way 65279618): limestone faces where the DEM drops into them; the Regenwaldhaus (1998, 600 m², 21 m:
//                       de.wikipedia "Botanischer Garten Osnabrück"; OSM way 43315547, greenhouse, gabled)
//   os_ends_museums     the Kulturgeschichtliches Museum (1888–90; OSM way 24865562 and its brick parts, black hipped roofs)
//                       and Daniel Libeskind's Felix-Nussbaum-Haus (1998; OSM relation 7636918 and its parts: the oak-clad
//                       main wing, the 13 m concrete Nussbaum-Gang, the zinc bridge on a storey of air, the glass link and
//                       the grey 2011 entrance; de.wikipedia "Felix-Nussbaum-Haus"): the slanted window cuts drawn on oak and zinc
//   os_ends_hase        the Hase along the Hase-Ufer-Weg (~9.6–10.0 km, ~10.3–10.4 km): the walled bank under the path with
//                       its railing; the Schlagvorder Straße's arch bridge (OSM way 1233875890, bridge:structure=arch) the
//                       path crosses; the railway bridges by the Hauptbahnhof (OSM ways 116828687 Haller Willem, 116828700
//                       Bremer Kurve and six more, bridge=yes layer=2) that the path runs under along the river: the underpass
//   os_ends_watertower  the Wasserturm by the Hauptbahnhof (OSM way 89712323; kit)
//   os_ends_jakobus     the Jakobuskirche (OSM way 163101691, lutheran) and its free-standing campanile (node 8371227244)
//   os_ends_schoeller   the Felix Schoeller works (OSM landuse 37418331 "Felix Schoeller jr."): its mapped halls in profiled
//                       steel cladding with roof ventilators, the chimney (node 3152695261). No silos are mapped: none drawn
//   os_ends_gretesch    the Gretescher Steine (OSM node 56979170, passage grave; Sprockhoff 920): the chamber, south-west to
//                       north-east, its north-east end lost (de.wikipedia "Gretescher Steine")
import * as THREE from '../../../../../vendor/three.js';
import { appendKit, placeAt } from '../../city/kit-loader.js';
import { V, centroid, prism, cap, frameOf, faceOut, scaleRing } from '../../city/hero-geom.js';
import { routePoint, ROAD_WIDTH } from '../../core/road-frame.js';

// ---------------------------------------------------------------- OSM (2 Dec 2026)
const BENCHES = [[52.286248, 7.9915715], [52.2860534, 7.9913329], [52.2847667, 7.9926474], [52.2840336, 7.9924672], [52.2835142, 7.992665],
  [52.2810396, 7.991558], [52.2810342, 7.9914961], [52.2824921, 7.9901547], [52.2854354, 7.9860708], [52.286747, 7.9850571],
  [52.2878844, 7.9841809], [52.2886985, 7.9835747], [52.2896582, 7.9837634], [52.2906281, 7.9865584], [52.2906522, 7.9866258],
  [52.2906537, 7.9865853], [52.2909289, 7.9889325], [52.2896502, 7.9893011], [52.2892898, 7.9889081]];
const CAFE = [52.289174, 7.989449], BOATS = [52.289317, 7.988852];
const ECHO = [[52.281225, 8.0180104], [52.2812624, 8.018038], [52.2813002, 8.0180662], [52.2813385, 8.0181123], [52.2813694, 8.0181681]];
const GARDEN = [[52.282049, 8.02699], [52.281941, 8.026754], [52.281933, 8.026599], [52.281885, 8.026529], [52.281708, 8.026304], [52.281438, 8.026734],
  [52.280542, 8.026433], [52.280381, 8.026576], [52.280339, 8.027543], [52.280412, 8.028593], [52.280404, 8.028773], [52.280576, 8.030808],
  [52.280651, 8.031397], [52.280747, 8.031391], [52.280844, 8.029883], [52.281511, 8.029613], [52.282417, 8.029994], [52.282295, 8.028714],
  [52.282226, 8.028629], [52.282211, 8.028401], [52.2822, 8.028244], [52.282283, 8.028227], [52.282089, 8.028065], [52.281996, 8.027923], [52.2821, 8.027086]];
const QUARRY = [[52.279989, 8.029627], [52.279959, 8.028776], [52.279949, 8.028533], [52.280037, 8.028151], [52.280019, 8.028007], [52.280042, 8.027747],
  [52.280009, 8.027163], [52.280007, 8.026981], [52.280024, 8.026865], [52.280074, 8.026785], [52.280083, 8.02671], [52.280062, 8.026642],
  [52.280008, 8.026617], [52.279962, 8.02646], [52.279911, 8.026399], [52.279557, 8.02657], [52.279411, 8.026691], [52.279306, 8.026839],
  [52.279025, 8.027382], [52.27882, 8.027998], [52.278591, 8.028873], [52.279155, 8.029247], [52.279159, 8.029685]];
const REGENWALD = [52.281857, 8.028261];
// the museum quarter's parts (OSM building:part centroids, material, levels → colour, height)
const MUSEUM_PARTS = [
  { at: [52.275527, 8.038682], kind: 'brick', h: 13.5, roof: 'hipped' }, { at: [52.275503, 8.038579], kind: 'brick', h: 13.5, roof: 'gabled' },
];
const FNH_PARTS = [
  { at: [52.275521, 8.037995], kind: 'concrete', h: 13 }, { at: [52.275327, 8.038471], kind: 'concrete', h: 13 },   // the Nussbaum-Gang
  { at: [52.275506, 8.038093], kind: 'glass', h: 3.6 }, { at: [52.275676, 8.038422], kind: 'grey', h: 7.6 },
  { at: [52.275199, 8.038446], kind: 'oak', h: 9.7, slits: 3 }, { at: [52.275101, 8.038453], kind: 'concrete', h: 9.7 },
  { at: [52.275179, 8.03862], kind: 'zinc', h: 9.7, slits: 1 }, { at: [52.275304, 8.038681], kind: 'zinc', h: 9.7, slits: 1 },
  { at: [52.275065, 8.038987], kind: 'limestone', h: 11.4 }, { at: [52.274992, 8.038864], kind: 'glass', h: 3.6 },
];
const SCHLAGVORDER_ARCH = [[52.2729141, 8.0540137], [52.273078, 8.0541066], [52.273094, 8.0540891], [52.2731376, 8.0538837], [52.2729626, 8.0537846], [52.2729177, 8.0539967]];
const RAIL_BRIDGES = [
  [[52.2708589, 8.0599357], [52.2708889, 8.0599583], [52.2710516, 8.0600808], [52.2711461, 8.0601519]],
  [[52.2711649, 8.0600867], [52.2709677, 8.0599391], [52.2708768, 8.0598753]],
  [[52.2711044, 8.0603758], [52.2709649, 8.0602407], [52.2709325, 8.0602059], [52.270843, 8.0601236], [52.2708133, 8.0600907]],   // Haller Willem
  [[52.2707971, 8.0601504], [52.2709171, 8.060269], [52.2710789, 8.0604388]],
  [[52.270837, 8.0600049], [52.2710341, 8.0601513], [52.2711411, 8.060243]],
  [[52.271063, 8.0605235], [52.2709033, 8.060368], [52.270765, 8.0602596]],   // Bremer Kurve
  [[52.2708353, 8.060021], [52.271025, 8.060172], [52.2711263, 8.0602693]],
];
const HASE_PATH = [[9616, 9998]];   // outbound metres: the Hase-Ufer-Weg on the river's wall (scene pondBanks, groundBridges)
const HASE_WALL_M = 5.4;            // the wall's face from the path's centre line (scene pondBanks clearM 4.4, slope 8)
const WATERTOWER = [52.27435, 8.061322];
const JAKOBUS = [52.278707, 8.099624], CAMPANILE = [52.2788241, 8.0999473];
const SCHOELLER = [[52.275115, 8.118091, 21], [52.27381, 8.117689, 16], [52.272632, 8.119486, 14], [52.275492, 8.119613, 12],
  [52.273979, 8.119164, 10], [52.274094, 8.120679, 8], [52.273303, 8.120583, 8]];   // (centroid, cladding height m)
const CHIMNEY = [52.2746935, 8.1199512];
const GRAVE = [52.2703195, 8.1181973];

const hash = (k) => { const s = Math.sin(k * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); };

export function endsModels(ctx) {
  const { city, L, W, S, out, claim, clearUnder, ground, wall, local } = ctx;
  const zones = (out.zones ||= []);
  const route = city.route, index = city.index, turn = route.turnS || route.total;
  const stats = (out.osEnds ||= { tris: 0, kits: 0 });
  const H = (x, z) => L.heightAt(x, z);
  const wet = (x, z) => L.waterAt(x, z) > .5 || !!L.pondAt?.(x, z);
  const roadD = (x, z) => index.nearest(x, z, 600)?.d ?? Infinity;   // (from the road: the LOD a kit piece is drawn at)
  /** A kit piece: LOD by its distance from the route (the rider's), at (x, y, z) turned yaw. */
  const kit = (name, x, y, z, yaw = 0, s = 1, lodM = 170) => {
    const K = city.kits; if (!K) return;
    const d = roadD(x, z);
    const g = (d > lodM * 2.6 && K.get(`${name}-lod2`)) || (d > lodM && K.get(`${name}-lod1`)) || K.get(name);
    if (g) { stats.tris += appendKit(S, g, placeAt(x, y, z, yaw, s)); stats.kits++; (stats.byKit ||= {})[name] = (stats.byKit[name] || 0) + 1; }
  };
  const northTo = (dx, dz) => Math.atan2(-dx, -dz);   // a kit's north (Blender +Y, −Z here) turned toward (dx, dz)
  const frontTo = (dx, dz) => Math.atan2(dx, dz);     // a kit's front (Blender −Y, +Z here) turned toward (dx, dz)
  const at = (s) => {
    const c = routePoint(route, index, s), a = routePoint(route, index, Math.min(turn, s + 2)), b = routePoint(route, index, Math.max(0, s - 2));
    let fx = a.x - b.x, fz = a.z - b.z; const l = Math.hypot(fx, fz) || 1; fx /= l; fz /= l;
    return { c, fx, fz, rx: -fz, rz: fx };
  };
  const SHOULDER = ROAD_WIDTH / 2 + .8;
  /** Out of the road: a point within `clear` of the route's centre line pushed out to it, on its own side. */
  const offRoad = (q, clear = SHOULDER + .9) => {
    const r = L.routeDist?.(q.x, q.z); if (!r || r.d >= clear) return q;
    const cx = index.xs[r.i], cz = index.zs[r.i];
    let dx = q.x - cx, dz = q.z - cz, l = Math.hypot(dx, dz);
    if (l < .3) { const a = at(route.dist[Math.min(r.i, (route.turnIdx || r.i))]); dx = a.rx; dz = a.rz; l = 1; }
    return { x: cx + dx / l * clear, z: cz + dz / l * clear };
  };
  /** The building whose footprint's centre is nearest (lat, lon), within r m (it is hidden: the hero draws it). */
  const take = (ll, r = 6) => {
    const q = local(ll[0], ll[1]); let best = null, bd = r;
    for (const b of city.buildings) {
      if (Math.abs(b.bb[0] - q.x) > 200 || Math.abs(b.bb[2] - q.z) > 200) continue;
      const c = centroid(b.ring), d = Math.hypot(c.x - q.x, c.z - q.z);
      if (d < bd) { bd = d; best = b; }
    }
    if (best) best.hero = true;
    return best;
  };
  /** [osn-h] Whether a map building (not one a hero draws) stands within `pad` m of (x, z). */
  const nearHouse = (x, z, pad = 0) => {
    for (const b of city.buildings) {
      if (b.hero || b.hidden) continue;
      const ring = b.ring; let mnx = Infinity, mxx = -Infinity, mnz = Infinity, mxz = -Infinity;
      for (const p of ring) { if (p.x < mnx) mnx = p.x; if (p.x > mxx) mxx = p.x; if (p.z < mnz) mnz = p.z; if (p.z > mxz) mxz = p.z; }
      if (x < mnx - pad || x > mxx + pad || z < mnz - pad || z > mxz + pad) continue;
      let inside = false;
      for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
        const a = ring[i], c = ring[j];
        if ((a.z > z) !== (c.z > z) && x < (c.x - a.x) * (z - a.z) / (c.z - a.z) + a.x) inside = !inside;
      }
      if (inside) return true;
      for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {   // (or within pad of its walls)
        const a = ring[j], c = ring[i], dx = c.x - a.x, dz = c.z - a.z, l2 = dx * dx + dz * dz || 1;
        const t = Math.max(0, Math.min(1, ((x - a.x) * dx + (z - a.z) * dz) / l2));
        if (Math.hypot(a.x + dx * t - x, a.z + dz * t - z) < pad) return true;
      }
    }
    return false;
  };
  /** Which way the water lies from q (within `reach` m): {dx, dz, d} or null. */
  const toWater = (q, reach = 70) => {
    let best = null;
    for (let k = 0; k < 24; k++) {
      const a = k / 24 * Math.PI * 2, dx = Math.cos(a), dz = Math.sin(a);
      for (let d = 2; d <= reach; d += 3) if (wet(q.x + dx * d, q.z + dz * d)) { if (!best || d < best.d) best = { dx, dz, d }; break; }
    }
    return best;
  };
  const P = (q, y) => V(q.x, y, q.z);
  // [osn-h] a quay wall between two stations {a (route frame), n (unit, out of the face into the water), w (the face's line),
  // top, level (the water's), cope (coping depth back from the face), plates (optional: the walk's inner edge)}: the
  // sandstone face from under the water up to the top, a wet band at the waterline, the walk's concrete plates out to it,
  // a 0.15 m proud coping as one strip (no stepped beam ends on the bends) and a steel railing on it
  // [osn detail] the trim sheet's cells on the quay (when the scene has one): the face 15 (dark and wet at the water, a moss band: its height above the
  // water carried in aTS.y as −1000 − level), the walk's plates 11 and the coping 2 (world heights); none for the rest
  const ts = (id, y = -1000) => { if (S.extra?.aTS) S.cur.aTS = [id + (id ? .35 : 0), id ? y : 0]; };
  const quay = (p, q, t) => {
    const at = (s, d) => ({ x: s.w.x + s.n.x * d, z: s.w.z + s.n.z * d }), o = V(q.n.x, 0, q.n.z), back = V(-q.n.x, 0, -q.n.z);
    S.color(new THREE.Color('#a88f68').offsetHSL(0, 0, (t - .5) * .05));
    ts(15, -1000 - p.level); faceOut(S, [P(p.w, p.level - .4), P(q.w, q.level - .4), P(q.w, q.top), P(p.w, p.top)], o);
    ts(0); S.color('#6f5f47'); faceOut(S, [P(at(p, .03), p.level - .4), P(at(q, .03), q.level - .4), P(at(q, .03), q.level + .3), P(at(p, .03), p.level + .3)], o);
    if (p.plates && q.plates) { ts(11); S.color('#918d85'); faceOut(S, [P(p.plates, p.top), P(q.plates, q.top), P(q.w, q.top), P(p.w, p.top)], V(0, 1, 0)); }
    ts(2); S.color('#c2ad86');
    faceOut(S, [P(at(p, -p.cope), p.top + .15), P(at(q, -q.cope), q.top + .15), P(at(q, .13), q.top + .15), P(at(p, .13), p.top + .15)], V(0, 1, 0));
    faceOut(S, [P(at(p, .13), p.top - .3), P(at(q, .13), q.top - .3), P(at(q, .13), q.top + .15), P(at(p, .13), p.top + .15)], o);
    faceOut(S, [P(at(p, -p.cope), p.top - .3), P(at(q, -q.cope), q.top - .3), P(at(q, -q.cope), q.top + .15), P(at(p, -p.cope), p.top + .15)], back);
    ts(0); S.color('#33373a');
    const rp = at(p, -.25), rq = at(q, -.25);
    S.beam(P(rp, p.top + 1.12), P(rq, q.top + 1.12), .07, .07);
    S.beam(P(rp, p.top + .6), P(rq, q.top + .6), .04, .04);
    S.beam(P(rq, q.top + .1), P(rq, q.top + 1.15), .06, .06);   // (a post every 2 m)
  };
  /** The wall's end face, back into its bank (dir −1: the run's start, +1: its end). */
  const quayEnd = (q, dir) => {
    const b = { x: q.w.x - q.n.x * q.back, z: q.w.z - q.n.z * q.back };
    ts(15, -1000 - q.level); S.color('#a88f68'); faceOut(S, [P(b, q.level - .4), P(q.w, q.level - .4), P(q.w, q.top + .15), P(b, q.top + .15)], V(q.a.fx * dir, 0, q.a.fz * dir)); ts(0);
  };

  const models = {
    // ---------------------------------------------------------------- Rubbenbruchsee
    os_ends_lake() {
      const level = L.level ?? city.landscape?.level ?? 60.3;
      const busy = [];   // (the café's terrace and the landing stage: no reeds there)
      // the café: one storey, glazed all round, a flat roof with a deep overhang; its terrace toward the water
      const cafe = take(CAFE, 10);
      if (cafe) {
        const ring = cafe.ring, g = ground(ring), c = centroid(ring);
        clearUnder(scaleRing(ring, 1.05, c));
        wall(2, .41, g, 0, '#ece4d4'); prism(W, ring, g - .6, g + 4.0);
        const eaves = scaleRing(ring, 1.12, c);
        wall(2, .41, g, 1, '#4d5155'); prism(W, eaves, g + 3.9, g + 4.35); cap(W, eaves, g + 4.35);
        const w = toWater(c, 140);
        if (w) {
          const F = frameOf(ring), ux = -w.dz, uz = w.dx;
          for (let k = 0; k < 6; k++) {
            const row = Math.floor(k / 3), col = (k % 3) - 1, dist = Math.max(F.hl, F.hw) + 4 + row * 4.2;
            const x = c.x + w.dx * dist + ux * col * 4.4, z = c.z + w.dz * dist + uz * col * 4.4;
            if (wet(x, z)) continue;
            kit('os_ends_parasol', x, H(x, z), z, hash(k + 3) * 1.2);
          }
          busy.push({ x: c.x + w.dx * (F.hl + 8), z: c.z + w.dz * (F.hl + 8), r: 16 });
        }
        zones.push({ c, r: Math.max(frameOf(ring).hl, 8) + 2 });
      }
      // the boat rental: a landing stage out into the lake, the pedal boats moored along it and two out on the water
      const bq = local(BOATS[0], BOATS[1]), bw = toWater(bq, 140);
      if (bw) {
        const sx = bq.x + bw.dx * (bw.d - 1.5), sz = bq.z + bw.dz * (bw.d - 1.5);
        kit('os_ends_jetty', sx, level, sz, northTo(bw.dx, bw.dz));
        const ux = -bw.dz, uz = bw.dx;
        [[4.5, -2.1], [6.6, -2.1], [8.7, -2.1], [4.5, 2.1], [6.6, 2.1], [10.8, 2.1]].forEach(([a, b], k) => {
          const x = sx + bw.dx * a + ux * b, z = sz + bw.dz * a + uz * b;
          kit('os_ends_pedalo', x, level, z, northTo(bw.dx, bw.dz) + (hash(k) - .5) * .25);
        });
        for (const [a, b, k] of [[38, -14, 1], [64, 22, 2]]) {
          const x = sx + bw.dx * a + ux * b, z = sz + bw.dz * a + uz * b;
          if (wet(x, z)) kit('os_ends_pedalo', x, level, z, hash(k + 9) * Math.PI * 2);
        }
        busy.push({ x: sx, z: sz, r: 18 });
      }
      // benches where OSM maps them, their backs to the path (facing the lake); off the road
      for (const [la, lo] of BENCHES) {
        const q = offRoad(local(la, lo), SHOULDER + 1.2), r = L.routeDist?.(q.x, q.z);
        if (wet(q.x, q.z)) continue;
        const dx = r ? q.x - index.xs[r.i] : 1, dz = r ? q.z - index.zs[r.i] : 0;
        kit('os_ends_bench', q.x, H(q.x, q.z), q.z, frontTo(dx, dz));
      }
      // reeds: along the visible shore (where the drawn ground goes under the water: the map's water reaches the path
      // across the lake's bank at ~1.3 km, the bank's lawn over it) wherever the path runs within 45 m of it, in clumps
      // at the waterline, a few sandstone riprap stones among them
      let n = 0, rocks = 0;
      const shows = (x, z) => { if (!wet(x, z)) return false; const lv = L.waterLevelAt(x, z); return Number.isFinite(lv) && H(x, z) < lv + .05; };
      for (let s = 3; s < Math.min(2940, turn); s += 5) {
        const a = at(s);
        for (const side of [-1, 1]) {
          if (hash(s * 1.7 + side) < .3) continue;
          for (let o = SHOULDER + .8; o <= 45; o += 1) {
            const x = a.c.x + a.rx * side * o, z = a.c.z + a.rz * side * o;
            if (!shows(x, z)) continue;
            const j = .4 + hash(s + o) * 2.0, sl = (hash(s * 3 + side) - .5) * 3;
            const rx = x + a.rx * side * j + a.fx * sl, rz = z + a.rz * side * j + a.fz * sl;
            if (!busy.some((b) => Math.hypot(rx - b.x, rz - b.z) < b.r) && roadD(rx, rz) > SHOULDER + .8) {
              const lv = L.waterLevelAt(rx, rz), y = (Number.isFinite(lv) ? lv : level) - .05;
              kit('os_ends_reeds', rx, y, rz, hash(s + side * 7) * 6.3, .8 + hash(s * 5 + side) * .5, 22);   // (past 22 m off the road: the lighter clump)
              n++;
              if (hash(s * 9 + side) < .18) {   // riprap: two or three blocks laid at the waterline, a little inshore
                for (let k = 0; k < 2 + (hash(s + 1) < .5); k++) {
                  const t = (k - 1) * 1.3, qx = x - a.rx * side * .6 + a.fx * (t - sl * .3), qz = z - a.rz * side * .6 + a.fz * (t - sl * .3);
                  if (roadD(qx, qz) < SHOULDER + .8) continue;
                  kit('os_ends_echo', qx, y - .25, qz, hash(s + k) * 6.3, .32 + hash(s * 2 + k) * .12, 15); rocks++;
                }
              }
            }
            break;
          }
        }
      }
      stats.rocks = rocks;
      stats.reeds = n;
    },

    // ---------------------------------------------------------------- the Westerberg
    os_ends_echo() {
      ECHO.forEach(([la, lo], k) => {
        const q = offRoad(local(la, lo), SHOULDER + 1.4);
        kit('os_ends_echo', q.x, H(q.x, q.z) - .1, q.z, hash(k * 11) * Math.PI, .9 + hash(k * 7) * .3);
      });
    },
    os_ends_botanic() {
      // the Regenwaldhaus on its footprint, its long side along the footprint's
      const b = take(REGENWALD, 10);
      if (b) {
        const F = frameOf(b.ring), g = ground(b.ring);
        clearUnder(scaleRing(b.ring, 1.06, F.c));
        kit('os_ends_regenwald', F.c.x, g - .3, F.c.z, northTo(F.u.x, F.u.z), Math.max(.85, Math.min(1.15, F.hl * 2 / 31.2)));
        zones.push({ c: F.c, r: F.hl + 3 });
      }
      // the quarry faces: along the edges of the garden's and the old quarry's outlines where the ground falls into them
      for (const R of [GARDEN, QUARRY]) {
        const ring = R.map(([la, lo]) => local(la, lo)), c = centroid(ring);
        for (let i = 0; i < ring.length; i++) {
          const p = ring[i], q = ring[(i + 1) % ring.length], len = Math.hypot(q.x - p.x, q.z - p.z);
          if (len < 12) continue;
          const ex = (q.x - p.x) / len, ez = (q.z - p.z) / len;
          let nx = -ez, nz = ex; const m = { x: (p.x + q.x) / 2, z: (p.z + q.z) / 2 };
          if ((c.x - m.x) * nx + (c.z - m.z) * nz < 0) { nx = -nx; nz = -nz; }   // (inward)
          for (let t = 10; t < len - 4; t += 18) {
            const e = { x: p.x + ex * t, z: p.z + ez * t }, top = H(e.x, e.z), floor = H(e.x + nx * 22, e.z + nz * 22), drop = top - floor;
            if (drop < 2.5 || roadD(e.x, e.z) < 14) continue;
            const s = Math.max(.55, Math.min(1.15, (drop + 1) / 9));
            kit('os_ends_quarry', e.x + nx * 1.5 * s, top - 9 * s + .6, e.z + nz * 1.5 * s, Math.atan2(-ez, ex), s);
          }
        }
      }
    },

    // ---------------------------------------------------------------- the museum quarter (Heger Tor)
    os_ends_museums() {
      const COL = { brick: '#9a5340', concrete: '#a19f99', glass: '#46566a', grey: '#8b8e90', oak: '#9a9277', zinc: '#7d888d', limestone: '#d8c99f' };
      // the Kulturgeschichtliches Museum: brick with sandstone dressings, black slate roofs
      for (const part of MUSEUM_PARTS) {
        const b = take(part.at, 6); if (!b) continue;
        const ring = b.ring, g = ground(ring), F = frameOf(ring), top = g + part.h;
        clearUnder(scaleRing(ring, 1.02, F.c));
        wall(2, .53, g, 0, COL.brick); prism(W, ring, g - .6, top);
        S.color('#cdb98f'); prism(S, scaleRing(ring, 1.015, F.c), g - .6, g + 1.1); prism(S, scaleRing(ring, 1.025, F.c), top - .55, top);   // plinth, cornice
        S.color('#cdb98f'); prism(S, scaleRing(ring, 1.012, F.c), g + 4.6, g + 4.9);   // string course
        S.color('#3c4045');
        const hw = F.hw + .4, hl = F.hl + .4, rise = Math.min(hw * .8, 6.5), q = (a, bb, y) => { const r = F.at(a, bb); return V(r.x, y, r.z); };
        if (part.roof === 'hipped') {
          const rl = Math.max(.5, hl - hw);
          faceOut(S, [q(-hl, -hw, top), q(hl, -hw, top), q(rl, 0, top + rise), q(-rl, 0, top + rise)], V(-F.v.x, 1, -F.v.z));
          faceOut(S, [q(hl, hw, top), q(-hl, hw, top), q(-rl, 0, top + rise), q(rl, 0, top + rise)], V(F.v.x, 1, F.v.z));
          faceOut(S, [q(-hl, -hw, top), q(-hl, hw, top), q(-rl, 0, top + rise)], V(-F.u.x, 1, -F.u.z));
          faceOut(S, [q(hl, hw, top), q(hl, -hw, top), q(rl, 0, top + rise)], V(F.u.x, 1, F.u.z));
        } else {
          faceOut(S, [q(-hl, -hw, top), q(hl, -hw, top), q(hl, 0, top + rise), q(-hl, 0, top + rise)], V(-F.v.x, 1, -F.v.z));
          faceOut(S, [q(hl, hw, top), q(-hl, hw, top), q(-hl, 0, top + rise), q(hl, 0, top + rise)], V(F.v.x, 1, F.v.z));
          S.color(COL.brick);
          faceOut(S, [q(-hl + .4, -hw + .4, top), q(-hl + .4, hw - .4, top), q(-hl + .4, 0, top + rise - .3)], V(-F.u.x, 0, -F.u.z));
          faceOut(S, [q(hl - .4, hw - .4, top), q(hl - .4, -hw + .4, top), q(hl - .4, 0, top + rise - .3)], V(F.u.x, 0, F.u.z));
        }
        zones.push({ F, hl: F.hl + 2, hw: F.hw + 2, r: Math.hypot(F.hl, F.hw) + 3 });
      }
      // the Felix-Nussbaum-Haus: each part in its own material, the oak and zinc cut by slanted window slits
      for (const part of FNH_PARTS) {
        const b = take(part.at, 5); if (!b) continue;
        const ring = b.ring, g = ground(ring), y0 = g + (b.mh || 0) - (b.mh ? 0 : .6), y1 = g + Math.max(part.h, b.mh + 2.5);
        clearUnder(scaleRing(ring, 1.02, centroid(ring)));
        S.color(COL[part.kind]); prism(S, ring, y0, y1);
        S.color(part.kind === 'oak' || part.kind === 'concrete' ? '#6f7b58' : '#9da19d'); cap(S, ring, y1);   // (grass roofs: OSM roof:material=grass)
        if (!part.slits) continue;
        S.color('#24292d');
        for (let i = 0; i < ring.length; i++) {
          const a = ring[i], c = ring[(i + 1) % ring.length], len = Math.hypot(c.x - a.x, c.z - a.z);
          if (len < 7) continue;
          const ux = (c.x - a.x) / len, uz = (c.z - a.z) / len, ct = centroid(ring);
          let nx = uz, nz = -ux; if ((a.x - ct.x) * nx + (a.z - ct.z) * nz < 0) { nx = -nx; nz = -nz; }
          for (let k = 0; k < part.slits; k++) {
            const t0 = len * (.12 + .27 * k + hash(i * 7 + k) * .1), t1 = Math.min(len - .5, t0 + len * (.25 + hash(i + k * 3) * .2));
            const ya = y0 + 2 + (y1 - y0 - 4) * hash(i * 3 + k), yb = Math.max(y0 + 1.2, Math.min(y1 - 1, ya + (hash(i + k) - .5) * 4.5));
            const o = .06, p0 = { x: a.x + ux * t0 + nx * o, z: a.z + uz * t0 + nz * o }, p1 = { x: a.x + ux * t1 + nx * o, z: a.z + uz * t1 + nz * o };
            faceOut(S, [P(p0, ya - .22), P(p1, yb - .22), P(p1, yb + .22), P(p0, ya + .22)], V(nx, 0, nz));
          }
        }
      }
    },

    // ---------------------------------------------------------------- the Hase and its bridges
    os_ends_hase() {
      // [osn-h] the Hase-Ufer-Weg on the river's wall: the path (OSM: concrete plates, mapped as a bridge where it is hung on
      // the wall; the scene draws it as ground, groundBridges) runs along the top of a vertical sandstone quay wall with a
      // steel railing, the Hase ~4.8 m below. The scene's pondBanks drop the ground behind the wall's line (clearM 4.4,
      // slope 8: the ground mesh is down to the basin by the wall's foot), so the wall stands in the water: its face from
      // under the water's level to the path's, a coping on it, the railing on the coping, and the walk's concrete plates
      // from under the paved strip out to the coping over the gap where the ground falls away. Only where the river is
      // beside the wall (a pond within 8 m past it), on the side it is on most; gaps of up to 6 m are walled through.
      // (Before: the wall's foot was read 3 m past it, off the water every few metres, so it was a row of stepped
      // trapezoids; a 9.2 m slab under the whole path showed as grey bands across the verges.)
      for (const [s0, s1] of HASE_PATH) {
        if (s0 > turn) continue;
        const rows = [];
        for (let s = s0; s <= Math.min(s1, turn); s += 2) {
          const a = at(s), edge = {}, lv = {};
          for (const sd of [-1, 1]) for (let o = 0; o <= 7; o += .25) {
            const x = a.c.x + a.rx * sd * o, z = a.c.z + a.rz * sd * o;
            if (!wet(x, z)) continue;
            const l = L.waterLevelAt(x, z);
            if (Number.isFinite(l) && l < a.c.y - 1.5) { edge[sd] = o; lv[sd] = l; }
            break;
          }
          rows.push({ s, a, edge, lv });
        }
        const count = (sd) => rows.filter((r) => r.lv[sd] != null).length, side = count(1) >= count(-1) ? 1 : -1;
        if (!count(side)) continue;
        // through short gaps (up to 6 m): the nearest wet row's water
        const wetRows = rows.map((r, k) => (r.lv[side] != null ? k : -1)).filter((k) => k >= 0);
        for (let k = 0; k < rows.length; k++) {
          const r = rows[k];
          if (r.lv[side] != null) { r.level = r.lv[side]; r.edge0 = r.edge[side]; continue; }
          const pk = [...wetRows].reverse().find((j) => j < k), nk = wetRows.find((j) => j > k);
          if (pk != null && nk != null && (nk - pk) * 2 <= 8) { r.level = rows[pk].lv[side]; r.edge0 = Math.max(rows[pk].edge[side], rows[nk].edge[side]); }
        }
        // the wall's line: 5.4 m out, or 1 m into the water where its mapped edge is further out (there the ground stays
        // up to the edge, then falls at the bank's slope: the wall stands past it, in the water); eased along the path
        for (let k = 0; k < rows.length; k++) {
          let m = 0;
          for (let j = Math.max(0, k - 3); j <= Math.min(rows.length - 1, k + 3); j++) if (rows[j].edge0 != null) m = Math.max(m, rows[j].edge0);
          rows[k].off = Math.max(HASE_WALL_M, m + 1);
        }
        for (let k = 0; k < rows.length; k++) {   // (a running mean: no kinks where the edge steps)
          let t = 0, n = 0;
          for (let j = Math.max(0, k - 2); j <= Math.min(rows.length - 1, k + 2); j++) { t += rows[j].off; n++; }
          rows[k].wallM = t / n;
        }
        // the near wall (under the path) and, where the far bank stands high over the water (the map's edge meets ground
        // 1.5 m and more above the river: a cliff of the 1.5 m mesh, drawn as stepped bluff-coloured prisms), the far wall
        // facing it, 1.2 m out into the water from the mapped edge so the mesh's fall to the basin stays behind it; its
        // coping reaches back over the edge
        for (const r of rows) {
          if (r.level == null || Math.abs(r.s - 9860) < 26) continue;   // (not round the Schlagvorder Straße's arch: its spandrels and the street)
          const a = r.a;
          let fe = null;
          for (let o = r.wallM + .5; o <= 40; o += .25) if (!wet(a.c.x + a.rx * side * o, a.c.z + a.rz * side * o)) { fe = o; break; }
          if (fe == null || fe - r.wallM < 5 || fe - r.wallM > 20) continue;
          const g = (o) => H(a.c.x + a.rx * side * o, a.c.z + a.rz * side * o);
          const hi = Math.max(g(fe + .5), g(fe + 1.5));
          // (not where a house stands on the far bank: its own wall fronts the river there — clipping QC 9.67–9.80 km)
          const fx = a.c.x + a.rx * side * (fe - 1.2), fz = a.c.z + a.rz * side * (fe - 1.2);
          if (hi - r.level > 1.5 && !nearHouse(fx, fz, 3)) r.far = { off: fe - 1.2, top: hi + .05 };
        }
        rows.forEach((r, k) => {   // (eased along the bank, as the near wall)
          if (!r.far) return;
          let o = 0, t = 0, n = 0;
          for (let j = Math.max(0, k - 2); j <= Math.min(rows.length - 1, k + 2); j++) if (rows[j].far) { o += rows[j].far.off; t += rows[j].far.top; n++; }
          r.farM = { off: o / n, top: t / n };
        });
        const run = (wallOf, key) => {
          let prev = null;
          for (const r of [...rows, { level: null }]) {
            const q = r.level == null ? null : wallOf(r);
            if (!q) { if (prev) quayEnd(prev, 1); prev = null; continue; }
            if (!prev) quayEnd(q, -1); else quay(prev, q, hash(r.s + key));
            prev = q;
          }
        };
        run((r) => {
          const a = r.a, n = { x: a.rx * side, z: a.rz * side };
          return { a, n, w: { x: a.c.x + n.x * r.wallM, z: a.c.z + n.z * r.wallM }, top: a.c.y + .02, level: r.level, back: r.wallM - 1.6, cope: .37,
            plates: { x: a.c.x + n.x * 1.6, z: a.c.z + n.z * 1.6 } };
        }, 0);
        run((r) => {
          if (!r.farM) return null;
          const a = r.a, n = { x: -a.rx * side, z: -a.rz * side }, o = r.farM.off;
          return { a, n, w: { x: a.c.x - n.x * o, z: a.c.z - n.z * o }, top: r.farM.top, level: r.level, back: 1.4, cope: 1.45 };
        }, 7);
      }
      // the Schlagvorder Straße's arch bridge: its two spandrel faces over the river (sandstone, a segmental arch)
      {
        const ring = SCHLAGVORDER_ARCH.map(([la, lo]) => local(la, lo)), F = frameOf(ring);
        const deck = H(F.c.x, F.c.z) > 0 ? Math.max(...ring.map((q) => H(q.x, q.z))) : 0;
        const r = L.routeDist?.(F.c.x, F.c.z), road = r ? r.y : deck;
        // (the water under it: the outline's centre is on its bank; looked for along its length)
        let lv = -Infinity; for (let u = -F.hl; u <= F.hl && !Number.isFinite(lv); u += 1) { const q = F.at(u, 0); lv = L.waterLevelAt(q.x, q.z); }
        const water = Number.isFinite(lv) ? lv : road - 3.5;
        // [osn-h] the Hase-Ufer-Weg crosses the street at the bridge's north end, inside the mapped outline: the spandrels and
        // parapets stop short of the path (they ran on across it, cut by the rider's tube into an ochre wedge beside it, 9.85 km)
        const clear = (q) => (L.routeDist?.(q.x, q.z)?.d ?? Infinity) > SHOULDER + 1.2;
        const yTop = road + .35, span = Math.min(F.hl * 1.5, 14), crown = yTop - 1.1, spring = water + .4;
        // [osn pass 3] the old sandstone arch bridge: ashlar spandrels (the trim sheet's sandstone, courses from the water up), a lighter arch ring of
        // voussoirs with a keystone, a string course under the parapet, a capped stone parapet, and the barrel's soffit so the arch is never a hole
        const sand = '#b2a68c', ring2 = '#c5baa0', soffit = '#8d846f', cap2 = '#c9bea6';
        const archAt = (u) => (Math.abs(u) < span / 2 ? spring + (crown - spring) * Math.sqrt(Math.max(0, 1 - (2 * u / span) ** 2)) : water - .8);
        const m = 18, ua0 = -span / 2, ub0 = span / 2;
        for (const sd of [-1, 1]) {
          const out = V(F.v.x * sd, 0, F.v.z * sd), n = 16, hw = F.hw + .05;
          ts(2, -1000 - water); S.color(sand);
          for (let k = 0; k < n; k++) {
            const u0 = -F.hl + 2 * F.hl * k / n, u1 = -F.hl + 2 * F.hl * (k + 1) / n;
            const b0 = archAt(u0), b1 = archAt(u1), p0 = F.at(u0, sd * hw), p1 = F.at(u1, sd * hw);
            if (!clear(p0) || !clear(p1)) continue;
            faceOut(S, [P(p0, b0), P(p1, b1), P(p1, yTop - .3), P(p0, yTop - .3)], out);
          }
          // the arch ring: .55 m of voussoirs round the opening, standing .1 m proud
          ts(2, -1000 - water); S.color(ring2);
          for (let k = 0; k < m; k++) {
            const u0 = ua0 + span * k / m, u1 = ua0 + span * (k + 1) / m;
            const p0 = F.at(u0, sd * (hw + .1)), p1 = F.at(u1, sd * (hw + .1));
            if (!clear(p0) || !clear(p1)) continue;
            const r0 = Math.min(archAt(u0) + .55, yTop - .35), r1 = Math.min(archAt(u1) + .55, yTop - .35);
            faceOut(S, [P(p0, archAt(u0)), P(p1, archAt(u1)), P(p1, r1), P(p0, r0)], out);
            const q0 = F.at(u0, sd * hw), q1 = F.at(u1, sd * hw);   // (its reveal: the ring's edge back to the spandrel)
            faceOut(S, [P(p0, r0), P(p1, r1), P(q1, r1), P(q0, r0)], V(0, 1, 0));
          }
          const kp = F.at(0, sd * (hw + .1)); if (clear(kp)) { ts(2, -1000 - water); S.color(ring2); S.box(kp.x, crown - .1, kp.z, .5, .9, .5, Math.atan2(F.u.x, F.u.z)); }
          // the string course and the parapet over the clear part of the side
          let ua = null, ub = null;
          for (let u = -F.hl; u <= F.hl; u += .5) if (clear(F.at(u, sd * F.hw))) { ua ??= u; ub = u; } else if (ua != null) break;
          if (ua != null && ub - ua > 1) {
            const A = F.at(ua, sd * (F.hw + .02)), B = F.at(ub, sd * (F.hw + .02));
            ts(2, -1000 - water); S.color(ring2); S.beam(P(A, yTop - .17), P(B, yTop - .17), .62, .28);
            S.color(sand); S.beam(P(F.at(ua, sd * F.hw), yTop + .42), P(F.at(ub, sd * F.hw), yTop + .42), .5, .9);
            S.color(cap2); S.beam(P(F.at(ua, sd * F.hw), yTop + .93), P(F.at(ub, sd * F.hw), yTop + .93), .7, .13);
          }
          ts(0);
        }
        // the barrel's soffit between the spandrels, dark stone
        ts(0); S.color(soffit);
        for (let k = 0; k < m; k++) {
          const u0 = ua0 + span * k / m, u1 = ua0 + span * (k + 1) / m;
          const a0 = F.at(u0, -F.hw), a1 = F.at(u1, -F.hw), c0 = F.at(u0, F.hw), c1 = F.at(u1, F.hw);
          if (![a0, a1, c0, c1].every(clear)) continue;
          faceOut(S, [P(a0, archAt(u0)), P(a1, archAt(u1)), P(c1, archAt(u1)), P(c0, archAt(u0))], V(0, -1, 0));
        }
      }
      // the railway bridges by the Hauptbahnhof over the river and the path: steel girder decks on the tracks' lines, their
      // soffits 4.6 m over the path, piers at their ends down to the ground
      for (const way of RAIL_BRIDGES) {
        const pts = way.map(([la, lo]) => local(la, lo));
        let road = null; for (const q of pts) { const r = L.routeDist?.(q.x, q.z); if (r && r.d < 25 && (road == null || r.y > road)) road = r.y; }
        if (road == null) continue;
        const soffit = road + 4.6, top = soffit + 1.25;
        for (let i = 0; i + 1 < pts.length; i++) {
          const a = pts[i], b = pts[i + 1];
          S.color('#59606a'); S.beam(P(a, soffit + .6), P(b, soffit + .6), 4.2, 1.2);         // the girders
          S.color('#6f6a63'); S.beam(P(a, top - .05), P(b, top - .05), 3.8, .22);              // ballast
          S.color('#3a3c3f'); for (const o of [-.72, .72]) { const len = Math.hypot(b.x - a.x, b.z - a.z) || 1, nx = -(b.z - a.z) / len * o, nz = (b.x - a.x) / len * o; S.beam(V(a.x + nx, top + .12, a.z + nz), V(b.x + nx, top + .12, b.z + nz), .1, .14); }
          S.color('#2f3235'); for (const o of [-2.05, 2.05]) { const len = Math.hypot(b.x - a.x, b.z - a.z) || 1, nx = -(b.z - a.z) / len * o, nz = (b.x - a.x) / len * o; S.beam(V(a.x + nx, top + .55, a.z + nz), V(b.x + nx, top + .55, b.z + nz), .08, .08); }
        }
        S.color('#8f8a80');
        for (const q of [pts[0], pts[pts.length - 1]]) { if (roadD(q.x, q.z) < SHOULDER + 1.5) continue; const g = H(q.x, q.z); S.box(q.x, Math.min(g, road) - 1, q.z, 4.4, soffit - Math.min(g, road) + 1, 1.6, Math.atan2(pts[1].x - pts[0].x, pts[1].z - pts[0].z) + Math.PI / 2); }
        // [osn pass 4] the deck floated: the yard's tracks lie on the ground and the deck stands 5.9 m over the path, with only an abutment
        // block under each end (none where it is near the road) and nothing between. Each end now gets a ballast embankment ramping
        // from the deck's level down to the ground along the track's line (1:7, sides sloped 1:1.5), with the rails on it, and a
        // bearing pier every 13 m under a long span where the path is not (the path runs under the deck)
        const ramp = (q, nq) => {
          let dx = q.x - nq.x, dz = q.z - nq.z; const dl = Math.hypot(dx, dz) || 1; dx /= dl; dz /= dl;
          const px = -dz, pz = dx, slope = .14, hw = 1.9;
          let prev = null;
          for (let d = 0; d <= 48; d += 2.4) {
            const x = q.x + dx * d, z = q.z + dz * d, g = H(x, z), y = top - .25 - slope * d;
            if (roadD(x, z) < SHOULDER + 2.2 && d > 0) break;           // never across the route's road
            const yy = Math.max(y, g + .12);
            const st = { x, z, y: yy, g, L: { x: x + px * hw, z: z + pz * hw }, R: { x: x - px * hw, z: z - pz * hw } };
            const run = 1.5 * Math.max(0, yy - g) + .4;
            st.tl = { x: x + px * (hw + run), z: z + pz * (hw + run) }; st.tr = { x: x - px * (hw + run), z: z - pz * (hw + run) };
            st.gl = H(st.tl.x, st.tl.z); st.gr = H(st.tr.x, st.tr.z);
            if (prev) {
              S.color('#6f6a63'); faceOut(S, [P(prev.L, prev.y), P(st.L, st.y), P(st.R, st.y), P(prev.R, prev.y)], V(0, 1, 0));            // the ballast
              S.color('#6e6c55');                                                                                                         // the sloped sides
              faceOut(S, [P(prev.L, prev.y - .05), P(st.L, st.y - .05), P(st.tl, Math.min(st.y - .05, st.gl)), P(prev.tl, Math.min(prev.y - .05, prev.gl))], V(px, .6, pz));
              faceOut(S, [P(prev.R, prev.y - .05), P(prev.tr, Math.min(prev.y - .05, prev.gr)), P(st.tr, Math.min(st.y - .05, st.gr)), P(st.R, st.y - .05)], V(-px, .6, -pz));
              S.color('#3a3c3f');
              for (const o of [-.72, .72]) S.beam(V(prev.x + px * o, prev.y + .1, prev.z + pz * o), V(st.x + px * o, st.y + .1, st.z + pz * o), .1, .14);
            }
            prev = st;
            if (y <= g + .12) break;
          }
        };
        ramp(pts[0], pts[1]); ramp(pts[pts.length - 1], pts[pts.length - 2]);
        for (let i = 0; i + 1 < pts.length; i++) {
          const a = pts[i], b = pts[i + 1], len = Math.hypot(b.x - a.x, b.z - a.z), n = Math.floor(len / 13);
          for (let k = 1; k <= n; k++) {
            const f = k / (n + 1), x = a.x + (b.x - a.x) * f, z = a.z + (b.z - a.z) * f;
            if (roadD(x, z) < SHOULDER + 3) continue;
            const g = H(x, z); if (soffit - g < 2) continue;
            S.color('#8f8a80'); S.box(x, g - .6, z, 4.4, soffit - g + .6, 1.4, Math.atan2(b.x - a.x, b.z - a.z) + Math.PI / 2);
          }
        }
      }
    },

    // ---------------------------------------------------------------- the Wasserturm
    os_ends_watertower() {
      const b = take(WATERTOWER, 8), q = b ? frameOf(b.ring) : null, c = q ? q.c : local(WATERTOWER[0], WATERTOWER[1]);
      const g = b ? ground(b.ring) : H(c.x, c.z);
      if (b) clearUnder(scaleRing(b.ring, 1.08, c));
      kit('os_ends_watertower', c.x, g - .2, c.z, q ? northTo(q.u.x, q.u.z) : 0);
      zones.push({ c, r: 11 });
    },

    // ---------------------------------------------------------------- the Jakobuskirche
    os_ends_jakobus() {
      const b = take(JAKOBUS, 10);
      if (b) {
        const ring = b.ring, g = ground(ring), F = frameOf(ring), eaves = g + 8.5;
        clearUnder(scaleRing(ring, 1.03, F.c));
        wall(7, .29, g, 0, '#93604a'); prism(W, ring, g - .6, eaves);
        wall(7, .29, g, 1, '#5d5752'); cap(W, ring, eaves);
        // a low-pitched roof over the hall's long axis (the form isn't documented: kept plain)
        S.color('#5d5752');
        const hw = F.hw * .8, hl = F.hl * .8, q = (a, bb, y) => { const r = F.at(a, bb); return V(r.x, y, r.z); };
        faceOut(S, [q(-hl, -hw, eaves), q(hl, -hw, eaves), q(hl, 0, eaves + 4.5), q(-hl, 0, eaves + 4.5)], V(-F.v.x, 1, -F.v.z));
        faceOut(S, [q(hl, hw, eaves), q(-hl, hw, eaves), q(-hl, 0, eaves + 4.5), q(hl, 0, eaves + 4.5)], V(F.v.x, 1, F.v.z));
        S.color('#93604a');
        faceOut(S, [q(-hl, -hw, eaves), q(-hl, hw, eaves), q(-hl, 0, eaves + 4.5)], V(-F.u.x, 0, -F.u.z));
        faceOut(S, [q(hl, hw, eaves), q(hl, -hw, eaves), q(hl, 0, eaves + 4.5)], V(F.u.x, 0, F.u.z));
        zones.push({ F, hl: F.hl + 2, hw: F.hw + 2, r: Math.hypot(F.hl, F.hw) + 3 });
      }
      const t = local(CAMPANILE[0], CAMPANILE[1]);
      kit('os_ends_campanile', t.x, H(t.x, t.z) - .3, t.z, b ? northTo(frameOf(b.ring).u.x, frameOf(b.ring).u.z) : 0);
      zones.push({ c: t, r: 3 });
    },

    // ---------------------------------------------------------------- the Felix Schoeller works
    os_ends_schoeller() {
      for (const [la, lo, hM] of SCHOELLER) {
        const b = take([la, lo], 12); if (!b) continue;
        const ring = b.ring, g = ground(ring), F = frameOf(ring), top = g + Math.max(b.h, hM);
        clearUnder(scaleRing(ring, 1.02, F.c));
        wall(3, hash(la * 1e4) * .9, g, 0, '#b9c1c6'); prism(W, ring, g - .6, top);
        wall(3, .2, g, 1, '#8d969c'); cap(W, ring, top);
        S.color('#9aa3a9'); prism(S, scaleRing(ring, 1.01, F.c), top - 1.2, top);   // the steel fascia
        // roof ventilators and, on the big halls, the machine hall's raised monitor
        if (F.hl > 30) {
          S.color('#a6aeb3'); S.box(F.c.x, top, F.c.z, F.hw * .5, 3.2, F.hl * 1.5, F.yawU);
          S.color('#7c858b'); S.box(F.c.x, top + 3.2, F.c.z, F.hw * .55, .35, F.hl * 1.52, F.yawU);
        }
        S.color('#6f777d');
        for (let k = 0; k < Math.min(10, Math.floor(F.hl / 9)); k++) { const p = F.at(-F.hl + 9 + k * 18 * (F.hl > 40 ? 1 : .6), F.hw * .55 * (k % 2 ? 1 : -1)); S.box(p.x, top, p.z, 2.2, 1.6, 2.2, F.yawU); }
        zones.push({ F, hl: F.hl + 2, hw: F.hw + 2, r: Math.hypot(F.hl, F.hw) + 3 });
      }
      const c = local(CHIMNEY[0], CHIMNEY[1]);
      kit('os_ends_chimney', c.x, H(c.x, c.z) - .3, c.z, 0);
      zones.push({ c, r: 5 });
    },

    // ---------------------------------------------------------------- the Gretescher Steine
    os_ends_gretesch() {
      const c = local(GRAVE[0], GRAVE[1]);
      kit('os_ends_megalith', c.x, H(c.x, c.z) - .15, c.z, northTo(Math.SQRT1_2, -Math.SQRT1_2));   // its length south-west → north-east
      zones.push({ c, r: 9 });
    },
  };
  // (what each costs: triangles added to the shared builders, out.osEnds.byModel — the package's budget, AGENTS.md)
  const tri = () => (S.i.length + W.i.length) / 3;
  for (const [k, fn] of Object.entries(models)) models[k] = (p, h) => { const t0 = tri(); fn(p, h); (stats.byModel ||= {})[k] = Math.round(tri() - t0); };
  return models;
}
