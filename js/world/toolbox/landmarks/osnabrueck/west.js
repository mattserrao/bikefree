// Osnabrück · west (work package B of v2, docs/osnabrueck/AGENTS.md): the Westerberg, 4200–6450 m outbound — the owner
// rode it: after the lake and the Heger Holz the ride "opens into field and passes the university".
// ctx: { city, L, W, S, N, glows, beacons, out, claim, clearUnder, ground, groundMax, wall, local } (city/heroes.js)
// The Blender kit is models/osnabrueck/west.json (tools/blender/osnabrueck/west.py); the map's features are in
// ./west-osm.js and the scene's `fields` (tools/osnabrueck/west_osm.py). Sources and photos: docs/osnabrueck/REFERENCES.md,
// "Fields, Westerberg and the university".
//
//   os_west_fields      the farmland and meadows (scene `fields`: each crop's colour and rows are the ground shader's,
//                       materials/surfaces.js BF_FIELDS from city/landscape.js fieldRaster — [osn-v2e]); near the ride the
//                       ploughed fields' furrow ridges and the maize stubble's stumps in 3D on the shader's rows (their
//                       own meshes, drawn within ~650 m of the camera); hedgerows along the field edges away from the path and the map's
//                       hedges (kit os_west_hedge), oaks in them and the map's tree rows (the city's trees: out.trees)
//   os_west_allotments  the Kleingärten (KGV West, KGV Natruper Tor; OSM landuse=allotments): plots of ~14 × 20 m (BKleingG:
//                       an arbour of at most 24 m²), each with its low hedges, an arbour (kit os_west_laube), a dug bed and
//                       one or two fruit trees. No photo of these plots was found: the form is the law's and the map's
//   os_west_weltacker   the Weltacker Osnabrück (OSM way 223409313; 2000 m², photo 2000m2.eu): beds of many crops in strips,
//                       the wood-chip yard at the gate, the green Bauwagen (kit), the sign boards, the post-and-wire fence
//   os_west_muesenburg  Gut Muesenburg (OSM farmyard way 367178539): its four mapped buildings in the yellow-grey sandstone
//                       with red pantile roofs (photos: komoot highlight 6418487), the Hofladen's sign (node 3721806048)
//   os_west_buedchen    the Büdchen am Westerberg and its Biergarten (OSM nodes 2417844833, 6278371872; photo: destination.one):
//                       the white hut, a taupe stretch tent on poles over beer-tent sets on wood chips, deckchairs, the
//                       spotlights on the poles (lit at dusk). (Parasols and string lights: not in the photo, not drawn)
//   os_west_caprivi     the Caprivi-Kaserne (1898–1900; Hochschule Osnabrück's Caprivicampus since 1997: CA–CJ, the CG
//                       Mehrzweckhalle) and the Von-Stein-Kaserne's buildings SB, SD, SE, SG, the Reithalle (Gebäude 66),
//                       on their OSM footprints, levels and roof shapes (Wikimedia Commons photos: yellow-ochre sandstone
//                       rubble, red sandstone quoins, plinths and string courses, black slate, stepped gables with finials)
//   os_west_science     the university's buildings 38 (CellNanOs: stone, a green roof), 39, 61–63, 64 (Bohnenkamp-Haus) and
//                       67 (Biologie) as masses from OSM (levels, roof shape, material); the Hochbehälter Westerberg (OSM
//                       way 194291876, 1891: a round, ivy-grown wall under a grassed top with a railing; photo: swo.de)
//   os_west_art         Benoit Tremsal's "Gekippte Flächen" (2007; OSM node 1693855059, photo on Wikimedia Commons): a
//                       patinated steel wedge and a grassed slab, both tipped up out of the lawn.
//                       Not built: "Das Rohe und das Gekochte" (Hawoli, 1986) and the Fledermausstollen's portal — no photo found
import * as THREE from '../../../../../vendor/three.js';
import { MeshBuilder } from '../../core/mesh-builder.js';
import { appendKit, placeAt } from '../../city/kit-loader.js';
import { V, centroid, prism, cap, frameOf, faceOut, scaleRing, inPoly, gable } from '../../city/hero-geom.js';
import { routePoint } from '../../core/road-frame.js';
import { HEDGES, TREE_ROWS, ALLOTMENTS, FARM_BUILDINGS, CAMPUS, HOCHBEHAELTER } from './west-osm.js';

const SHOP = [52.2799753, 8.0224327];
const BUEDCHEN = [52.2826517, 8.0139773], BIERGARTEN = [52.282588, 8.014122];
const GEKIPPT = [52.2800184, 8.0265266];
const hash = (k) => { const s = Math.sin(k * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); };

// [osn-v2e] the rows themselves are the ground shader's (surfaces.js BF_FIELDS, in the same field-local coordinates:
// landscape.js rowBearing); near the ride the ploughed furrows are real ridges, and maize stubble has real stumps
const FURROW = { per: 1.1, crest: .62, h: .22, reach: 38, col: '#2e2a26', lit: '#5c5650' };   // the shader's furrow profile
const STUMPS = { per: .75, step: .42, reach: 13, col: '#bdb49a' };
const ROWS_DRAW_M = 650;    // drawn within this of the camera

// the Caprivi-Kaserne and the Von-Stein-Kaserne: Osnabrück's yellow-ochre sandstone, the dressings in a red sandstone
const OCHRE = '#c3a46c', OCHRE_D = '#b39460', DRESS = '#8e5a44', SLATE = '#3b3e44';

export function westModels(ctx) {
  const { city, L, W, S, N, glows, out, clearUnder, ground, groundMax, wall, local } = ctx;
  const zones = (out.zones ||= []), plans = (out.plans ||= []), trees = (out.trees ||= []);
  const route = city.route, index = city.index;
  const stats = (out.osWest ||= { tris: 0, kits: 0, rows: 0, hedges: 0, trees: 0, plots: 0, buildings: 0 });
  const H = (x, z) => L.heightAt(x, z);
  const wet = (x, z) => L.waterAt(x, z) > .5 || !!L.pondAt?.(x, z);
  const roadD = (x, z) => (index.nearest(x, z, 160) || index.nearest(x, z, 720))?.d ?? Infinity;   // (two reaches: the near one is cheap)
  const kit = (name, x, y, z, yaw = 0, s = 1, lodM = 120, tint = null) => {
    const K = city.kits; if (!K) return;
    const d = roadD(x, z);
    const g = (d > lodM * 2.6 && K.get(`${name}-lod2`)) || (d > lodM && K.get(`${name}-lod1`)) || K.get(name);
    if (g) { stats.tris += appendKit(S, g, placeAt(x, y, z, yaw, s), tint); stats.kits++; }
  };
  const northTo = (dx, dz) => Math.atan2(-dx, -dz);   // a kit's +Y (−Z here) turned toward (dx, dz)
  const frontTo = (dx, dz) => Math.atan2(dx, dz);     // a kit's front (−Y, +Z here) turned toward (dx, dz)
  const P = (q, y) => V(q.x, y, q.z);
  const UP = V(0, 1, 0);
  const onStreet = (x, z, r) => (L.streetsNear?.(x, z, r) || []).length > 0;
  /** The map building whose footprint's centre is nearest (lat, lon), within r m (hidden: the hero draws it). */
  const take = (ll, r = 6) => {
    const q = local(ll[0], ll[1]); let best = null, bd = r;
    for (const b of city.buildings) {
      if (Math.abs(b.bb[0] - q.x) > 250 || Math.abs(b.bb[2] - q.z) > 250) continue;
      const c = centroid(b.ring), d = Math.hypot(c.x - q.x, c.z - q.z);
      if (d < bd) { bd = d; best = b; }
    }
    if (best) best.hero = true;
    return best;
  };
  const nearHouse = (x, z, pad = 0) => {
    for (const b of city.buildings) {
      if (b.hidden || b.bb[1] < x - pad - 1 || b.bb[0] > x + pad + 1 || b.bb[3] < z - pad - 1 || b.bb[2] > z + pad + 1) continue;
      if (inPoly(b.ring, x, z)) return true;
      if (pad > 0) for (let i = 0, j = b.ring.length - 1; i < b.ring.length; j = i++) {
        const a = b.ring[j], c = b.ring[i], dx = c.x - a.x, dz = c.z - a.z, t = Math.max(0, Math.min(1, ((x - a.x) * dx + (z - a.z) * dz) / (dx * dx + dz * dz || 1)));
        if (Math.hypot(a.x + dx * t - x, a.z + dz * t - z) < pad) return true;
      }
    }
    return false;
  };
  const ring = (lls) => lls.map(([la, lo]) => local(la, lo));
  /** A flat patch draped on the ground: the rectangle F.rect(a0, a1, b0, b1) cut in ~step m cells, `lift` over it. */
  const patch = (B, F, a0, a1, b0, b1, lift = .06, step = 4) => {
    const na = Math.max(1, Math.ceil((a1 - a0) / step)), nb = Math.max(1, Math.ceil((b1 - b0) / step));
    for (let i = 0; i < na; i++) for (let j = 0; j < nb; j++) {
      const q = [F.at(a0 + (a1 - a0) * i / na, b0 + (b1 - b0) * j / nb), F.at(a0 + (a1 - a0) * (i + 1) / na, b0 + (b1 - b0) * j / nb),
        F.at(a0 + (a1 - a0) * (i + 1) / na, b0 + (b1 - b0) * (j + 1) / nb), F.at(a0 + (a1 - a0) * i / na, b0 + (b1 - b0) * (j + 1) / nb)];
      faceOut(B, q.map((p) => P(p, H(p.x, p.z) + lift)), UP);
    }
  };
  /** A builder of its own, drawn only within `far` m of the camera (THREE.LOD: one draw where it shows, none past it). */
  const lodMesh = (B, name, far) => {
    if (!B.count) return 0;
    B.keepOutOf(L.inRouteTube, { whole: true });
    const g = city.own ? city.own(B.geometry()) : B.geometry();
    g.computeBoundingSphere();
    const c = g.boundingSphere.center.clone();
    g.translate(-c.x, -c.y, -c.z); g.computeBoundingSphere();
    const m = new THREE.Mesh(g, city.kitMaterial); m.receiveShadow = true; m.name = name;
    const lod = new THREE.LOD(); lod.name = name; lod.position.copy(c);
    lod.addLevel(m, 0); lod.addLevel(new THREE.Object3D(), far);
    city.group.add(lod);
    return g.index ? g.index.count / 3 : g.attributes.position.count / 3;
  };
  // package A's stretch ends at 4200 m: nothing of ours behind the line across the ride there
  // (the factory runs for every city map, the graph maps too, which have no route: nothing here may touch it eagerly)
  let p0, p1;   // (worked out on first use, by Osnabrück's own models)
  const mine = (x, z) => {
    if (p0 === undefined) { p0 = routePoint(route, index, 4200); p1 = routePoint(route, index, 4230); }
    return (x - p0.x) * (p1.x - p0.x) + (z - p0.z) * (p1.z - p0.z) > 0;
  };
  const hedgeSegs = [];   // (the hedge pieces placed: trees keep their trunks out of them)
  const inHedge = (x, z, pad) => hedgeSegs.some((h) => { const dx = x - h.x, dz = z - h.z; return Math.abs(dx * h.ex + dz * h.ez) < 3.2 + pad && Math.abs(-dx * h.ez + dz * h.ex) < 1.0 + pad; });
  const onHero = (x, z, pad) => plans.some((R) => inPoly(R, x, z)) || zones.some((o) => o.F
    ? Math.abs((x - o.F.c.x) * o.F.u.x + (z - o.F.c.z) * o.F.u.z) < o.hl + pad && Math.abs((x - o.F.c.x) * o.F.v.x + (z - o.F.c.z) * o.F.v.z) < o.hw + pad
    : Math.hypot(x - o.c.x, z - o.c.z) < o.r + pad);
  const tree = (x, z, s, seed, why) => { if (!mine(x, z) || wet(x, z) || inHedge(x, z, .4) || onHero(x, z, 1) || nearHouse(x, z, 1.5)) return; trees.push({ x, z, s, seed }); stats.trees++; (stats.treesBy ||= {})[why] = ((stats.treesBy ||= {})[why] || 0) + 1; };

  // ---------------------------------------------------------------- hedgerows (shared by the fields and the allotments)
  const hedgeCells = new Set();
  /** A hedgerow along a polyline (local points), 6 m kit pieces; oaks standing in it now and then. */
  const hedgeLine = (pts, { minRoad = 6, gaps = true, oaks = true, seed = 0 } = {}) => {
    let s = 0;
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i], len = Math.hypot(b.x - a.x, b.z - a.z); if (len < 1) continue;
      const ex = (b.x - a.x) / len, ez = (b.z - a.z) / len;
      for (let t = 3; t <= len - 2; t += 6, s += 6) {
        const x = a.x + ex * t, z = a.z + ez * t, key = `${Math.round(x / 4)},${Math.round(z / 4)}`;
        if (hedgeCells.has(key)) continue;
        if (gaps && hash(Math.floor(s / 48) * 31 + seed) < .2 && (s % 48) < 12) continue;   // (a field gate now and then)
        const d = roadD(x, z);
        if (d < minRoad || d > 520 || !mine(x, z) || wet(x, z) || onStreet(x, z, 3.5) || nearHouse(x, z, 2.5)) continue;
        hedgeCells.add(key); hedgeSegs.push({ x, z, ex, ez });
        kit('os_west_hedge', x, H(x, z) - .2, z, northTo(ex, ez), .9 + hash(s + seed) * .25, 45);
        stats.hedges++;
        if (oaks && hash(s * 1.7 + seed) < .16) tree(x + ez * 2.2, z - ex * 2.2, 1.25 + hash(s + 3) * .3, hash(s * 7 + seed), 'hedge oak');
      }
    }
  };

  const models = {
    // ---------------------------------------------------------------- the fields
    os_west_fields() {
      const fields = L.fields || [];
      // near the ride: the ploughed fields' furrow ridges and the maize stubble's stumps, one mesh per field, each drawn
      // within ROWS_DRAW_M of the camera, on the shader's rows (fv = the distance across the rows from the world's origin)
      for (const f of fields) {
        if (f.crop !== 'ploughed' && f.crop !== 'maize') continue;
        const u = { x: Math.cos(f.rowAngle), z: Math.sin(f.rowAngle) }, v = { x: -u.z, z: u.x };
        const at = (a, b) => ({ x: u.x * a + v.x * b, z: u.z * a + v.z * b });
        const AB = f.ring.map((p) => ({ a: p.x * u.x + p.z * u.z, b: p.x * v.x + p.z * v.z }));
        const b0 = Math.min(...AB.map((q) => q.b)), b1 = Math.max(...AB.map((q) => q.b));
        const spans = (b) => {
          const xs = [];
          for (let i = 0, j = AB.length - 1; i < AB.length; j = i++) { const p = AB[i], q = AB[j]; if ((p.b > b) !== (q.b > b)) xs.push(p.a + (q.a - p.a) * (b - p.b) / (q.b - p.b)); }
          xs.sort((x, y) => x - y); const out = [];
          for (let k = 0; k + 1 < xs.length; k += 2) if (xs[k + 1] - xs[k] > 7) out.push([xs[k] + 3.5, xs[k + 1] - 3.5]);   // (the headland and margin left at each end)
          return out;
        };
        const B = city.kitBuilder();
        const inner = (q) => inPoly(f.ring, q.x, q.z) && L.fieldAt?.(q.x, q.z) === f;
        if (f.crop === 'ploughed') {
          const P = FURROW, cLit = new THREE.Color(P.lit), cSh = new THREE.Color(P.col);
          for (let k = Math.ceil(b0 / P.per); k * P.per < b1; k++) {
            const bt = k * P.per, bc = bt + P.crest * P.per, bn = bt + P.per;
            for (const [a0, a1] of spans(bc)) for (let a = a0; a < a1; a += 3) {
              const e = Math.min(a1, a + 3), m = at((a + e) / 2, bc), d = roadD(m.x, m.z);
              if (d > P.reach || d < 4.5 || !mine(m.x, m.z) || !inner(m) || onStreet(m.x, m.z, 1.5)) continue;
              const pt = (aa, bb, y) => { const q = at(aa, bb); return V(q.x, H(q.x, q.z) + y, q.z); };
              const t = hash(k * 3.1 + a * .7) * .05;
              B.color(cLit.clone().multiplyScalar(.95 + t * 2)); faceOut(B, [pt(a, bt, .02), pt(e, bt, .02), pt(e, bc, P.h + t), pt(a, bc, P.h + t)], UP);
              B.color(cSh.clone().multiplyScalar(.95 + t * 2)); faceOut(B, [pt(a, bc, P.h + t), pt(e, bc, P.h + t), pt(e, bn, .02), pt(a, bn, .02)], UP);
            }
          }
        } else {
          const P = STUMPS, c = new THREE.Color(P.col);
          for (let k = Math.ceil(b0 / P.per); k * P.per < b1; k++) {
            const bb = k * P.per;
            for (const [a0, a1] of spans(bb)) for (let a = a0 + hash(k) * P.step; a < a1; a += P.step * (.7 + hash(a * 3.3 + k) * .6)) {
              const m = at(a, bb + (hash(a + k * 7) - .5) * .1), d = roadD(m.x, m.z);
              if (d > P.reach || d < 4.5 || !mine(m.x, m.z) || !inner(m) || onStreet(m.x, m.z, 1.5)) continue;
              const r = .03 + hash(a * 1.7 + k) * .015, ht = .12 + hash(a * 2.9 + k) * .14, y = H(m.x, m.z) - .02, rot = hash(a + k) * 6.28;
              const q = [0, 1, 2].map((i) => V(m.x + Math.cos(rot + i * 2.094) * r, 0, m.z + Math.sin(rot + i * 2.094) * r));
              B.color(c.clone().multiplyScalar(.8 + hash(a * 5.1 + k) * .3));
              for (let i = 0; i < 3; i++) { const p0 = q[i], p1 = q[(i + 1) % 3]; faceOut(B, [V(p0.x, y, p0.z), V(p1.x, y, p1.z), V(p1.x, y + ht, p1.z), V(p0.x, y + ht, p0.z)], V((p0.x + p1.x) / 2 - m.x, 0, (p0.z + p1.z) / 2 - m.z)); }
              B.color(new THREE.Color('#e6d6a4')); faceOut(B, [V(q[0].x, y + ht, q[0].z), V(q[1].x, y + ht, q[1].z), V(q[2].x, y + ht, q[2].z)], UP);
            }
          }
        }
        const n = lodMesh(B, `Westerberg fields (${f.crop}, way ${f.osm})`, ROWS_DRAW_M);
        stats.rows += n;
      }
      // hedgerows: the field edges more than 24 m from the ride (along the path the view stays open: "opens into field"),
      // shared edges once; then the map's hedges
      fields.forEach((f, k) => {
        if (f.crop === 'weltacker' || f.crop === 'meadow') return;   // (the open grass between the fields: no hedges round it)
        hedgeLine([...f.ring, f.ring[0]], { minRoad: 24, seed: k * 17 });
      });
      HEDGES.forEach((h, k) => hedgeLine(ring(h), { minRoad: 6, gaps: false, seed: 900 + k }));
      // the map's tree rows: a tree every ~9 m
      TREE_ROWS.forEach((r, k) => {
        const pts = ring(r);
        for (let i = 1; i < pts.length; i++) {
          const a = pts[i - 1], b = pts[i], len = Math.hypot(b.x - a.x, b.z - a.z);
          for (let t = 2; t < len; t += 9) {
            const x = a.x + (b.x - a.x) * t / len, z = a.z + (b.z - a.z) * t / len;
            if (roadD(x, z) > 3.5 && !onStreet(x, z, 2)) tree(x, z, 1.05 + hash(t + k) * .3, hash(k * 101 + t), 'tree row');
          }
        }
      });
    },

    // ---------------------------------------------------------------- the allotments
    os_west_allotments() {
      const HUTS = [[.62, .78, .55], [.75, .62, .46], [1.0, .98, .93], [.55, .64, .72], [.8, .5, .38], [.72, .76, .6]];   // (tints of the kit's grey-white boards)
      for (const A of ALLOTMENTS) {
        const R = ring(A.ring), F = frameOf(R);
        const PU = 14, PV = 20, WALK = 2.4;
        for (let a = -F.hl + PU / 2; a < F.hl; a += PU) for (let b = -F.hw + PV / 2; b < F.hw; b += PV + WALK) {
          const c = F.at(a, b);
          const corners = [F.at(a - PU / 2, b - PV / 2), F.at(a + PU / 2, b - PV / 2), F.at(a + PU / 2, b + PV / 2), F.at(a - PU / 2, b + PV / 2)];
          if (!corners.every((q) => inPoly(R, q.x, q.z)) || !mine(c.x, c.z) || roadD(c.x, c.z) < 12 || wet(c.x, c.z) || onStreet(c.x, c.z, 8)) continue;
          const s = hash(A.osm * .001 + a * 7.1 + b * 3.3), g = H(c.x, c.z), far = roadD(c.x, c.z);
          stats.plots++;
          // the low hedges between the plots (privet and beech, ~1.2 m), along u on the plot's two long sides
          S.color(s < .5 ? '#4f5d30' : '#86603a');
          for (const side of [-1, 1]) {
            const q = F.at(a, b + side * (PV / 2 - .4));
            if (onStreet(q.x, q.z, 1.5)) continue;
            S.box(q.x, H(q.x, q.z) - .35, q.z, .7, 1.55, PU - 1.6, F.yawU); stats.tris += 12;
          }
          // the arbour at the plot's back, facing in; unless the map has a building there
          const hut = F.at(a + (s - .5) * 5, b + PV / 2 - 3.2);
          if (!nearHouse(hut.x, hut.z, 2.5) && !onStreet(hut.x, hut.z, 3)) kit('os_west_laube', hut.x, H(hut.x, hut.z) - .1, hut.z, frontTo(-F.v.x, -F.v.z), .95 + s * .1, 60, HUTS[Math.floor(s * 997) % HUTS.length]);
          // the dug bed at the front, and one or two fruit trees (apple, plum: small crowns)
          if (far < 260) {
            S.color(new THREE.Color('#5e4430').multiplyScalar(.9 + s * .2));
            const bed = frameOf(F.rect(a - 4.5, a + 3.5, b - PV / 2 + 1.5, b - PV / 2 + 5));
            patch(S, bed, -bed.hl, bed.hl, -bed.hw, bed.hw, .05, 8); stats.tris += 2;
          }
          const t1 = F.at(a + 4.5, b - 2.5);
          tree(t1.x, t1.z, .5 + s * .12, hash(s * 31), 'fruit');
          if (s > .55) { const t2 = F.at(a - 3.5, b - 1); tree(t2.x, t2.z, .45 + s * .1, hash(s * 57), 'fruit'); }
          void g;
        }
      }
    },

    // ---------------------------------------------------------------- the Weltacker
    os_west_weltacker() {
      const f = (L.fields || []).find((x) => x.crop === 'weltacker'); if (!f) return;
      const F = frameOf(f.ring);
      // the beds: strips across the field's length, crop by crop (pulses, cereals, potatoes, vegetables, oil plants)
      const BEDS = ['#6f7c3c', '#8a6b40', '#a08c4c', '#5c7a3a', '#7a5638', '#b09048', '#68723a', '#8f7a44'];
      const yard = 11;   // (the wood-chip yard at the gate end: u from −hl)
      for (let b = -F.hw + 1, k = 0; b < F.hw - 1; b += 2.6, k++) {
        S.color(new THREE.Color(BEDS[k % BEDS.length]).multiplyScalar(.95 + hash(k) * .1));
        patch(S, F, -F.hl + yard + 1, F.hl - 1, b, Math.min(F.hw - 1, b + 1.9), .07, 6);
      }
      // which end is the gate's? the end nearer the ride
      const e0 = F.at(-F.hl, 0), e1 = F.at(F.hl, 0), G = roadD(e0.x, e0.z) <= roadD(e1.x, e1.z) ? F : F.flipped();
      S.color('#8b6e4b'); patch(S, G, -G.hl + .5, -G.hl + yard, -G.hw + .5, G.hw - .5, .06, 5);
      // the Bauwagen along the yard's side, the boards and the gate
      const bw = G.at(-G.hl + yard / 2, G.hw - 2.2);
      kit('os_west_bauwagen', bw.x, H(bw.x, bw.z) - .05, bw.z, frontTo(-G.v.x, -G.v.z), 1, 60);
      zones.push({ c: bw, r: 4 });
      S.color('#2f6a3a');
      for (const o of [-1.8, 1.8]) {
        const q = G.at(-G.hl + 7.5, o); const y = H(q.x, q.z);
        S.box(q.x, y + .9, q.z, 1.1, .9, .06, G.yawV); S.color('#6a5038'); S.box(q.x, y - .2, q.z, .08, 1.2, .08, 0); S.color('#2f6a3a');
      }
      // the post-and-wire fence round it, the gate in the near end
      const ringPts = [...f.ring, f.ring[0]];
      S.color('#7a6650');
      for (let i = 1; i < ringPts.length; i++) {
        const a = ringPts[i - 1], b = ringPts[i], len = Math.hypot(b.x - a.x, b.z - a.z);
        for (let t = 0; t < len; t += 3.5) {
          const q = { x: a.x + (b.x - a.x) * t / len, z: a.z + (b.z - a.z) * t / len };
          if (roadD(q.x, q.z) < 4) continue;
          const gate = Math.hypot(q.x - G.at(-G.hl, 0).x, q.z - G.at(-G.hl, 0).z) < 2.2;
          const y = H(q.x, q.z);
          S.beam(V(q.x, y - .2, q.z), V(q.x, y + (gate ? 1.9 : 1.25), q.z), .1, .1);
          const t2 = Math.min(len, t + 3.5), q2 = { x: a.x + (b.x - a.x) * t2 / len, z: a.z + (b.z - a.z) * t2 / len };
          if (!gate) S.beam(V(q.x, y + 1.15, q.z), V(q2.x, H(q2.x, q2.z) + 1.15, q2.z), .04, .04);
          stats.tris += 24;
        }
      }
    },

    // ---------------------------------------------------------------- Gut Muesenburg
    os_west_muesenburg() {
      for (const fb of FARM_BUILDINGS) {
        const b = take(fb.at, 6); if (!b) continue;
        const R = b.ring, g = ground(R), F = frameOf(R), farm = fb.tags.building === 'farm';
        const eaves = g + (farm ? 6.4 : 4.8), ridge = eaves + Math.min(F.hw * 1.05, 7);
        clearUnder(scaleRing(R, 1.04, F.c));
        wall(1, hash(fb.osm % 1000), g, 0, OCHRE_D); prism(W, R, g - .6, eaves);
        S.color(DRESS); prism(S, scaleRing(R, 1.012, F.c), g - .6, g + .5);   // (the plinth)
        S.color('#86493a'); gable(S, F, -F.hl - .3, F.hl + .3, F.hw, eaves, ridge, { over: .45, endColor: OCHRE_D });
        plans.push(R); zones.push({ F, c: F.c, r: F.hl + 2, hl: F.hl + 1, hw: F.hw + 1 }); stats.buildings++;
      }
      const q = local(SHOP[0], SHOP[1]); const d = roadD(q.x, q.z);
      const r = index.nearest(q.x, q.z, 200);
      const yaw = r ? frontTo(index.xs[r.i] - q.x, index.zs[r.i] - q.z) : 0;
      if (d > 3) kit('os_west_shopsign', q.x, H(q.x, q.z) - .1, q.z, yaw, 1, 40);
    },

    // ---------------------------------------------------------------- the Büdchen and its beer garden
    os_west_buedchen() {
      const k = local(BUEDCHEN[0], BUEDCHEN[1]), c = local(BIERGARTEN[0], BIERGARTEN[1]);
      // the garden's long axis along the hut-to-garden line, its wood chips under the tent
      let ux = c.x - k.x, uz = c.z - k.z; const l = Math.hypot(ux, uz) || 1; ux /= l; uz /= l;
      // (clear of the mapped houses: the nearest spot round the node where the garden's rectangle stands free)
      const GA = 7, GB = 5, TS = .68;   // half length, half width (m); the tent's scale (the photo's tent spans the garden)
      const free = (cx, cz) => [[-GA, -GB], [GA, -GB], [GA, GB], [-GA, GB], [0, -GB], [0, GB], [-GA, 0], [GA, 0], [0, 0]]
        .every(([a, b]) => !nearHouse(cx + ux * a - uz * b, cz + uz * a + ux * b, 1.2));
      search: for (let r = 0; r <= 14; r += 1) for (let k = 0; k < 8; k++) {
        const a = k / 8 * Math.PI * 2, x = c.x + Math.cos(a) * r, z = c.z + Math.sin(a) * r;
        if (free(x, z)) { c.x = x; c.z = z; break search; }
        if (r === 0) break;
      }
      const F = { c, u: { x: ux, z: uz }, v: { x: -uz, z: ux }, at(a, b) { return { x: c.x + ux * a - uz * b, z: c.z + uz * a + ux * b }; } };
      const fr = frameOf([F.at(-GA, -GB), F.at(GA, -GB), F.at(GA, GB), F.at(-GA, GB)]);
      S.color('#6e5236'); patch(S, fr, -fr.hl, fr.hl, -fr.hw, fr.hw, .05, 3); stats.tris += 48;
      const y = H(c.x, c.z);
      const alongU = Math.atan2(-uz, ux);   // (a kit's x along u)
      kit('os_west_tent', c.x, y - .1, c.z, alongU, TS, 80);
      for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) {
        const q = F.at(-4.2 + i * 4.2, -2.9 + j * 2.9 + (i % 2) * .3);
        kit('os_west_beerset', q.x, H(q.x, q.z) - .02, q.z, alongU + (hash(i * 3 + j) - .5) * .15, 1, 40);
      }
      for (let i = 0; i < 6; i++) {
        const q = F.at(-5.5 + i * 1.1, GB - .6 + hash(i) * .3);
        kit('os_west_deckchair', q.x, H(q.x, q.z) - .02, q.z, frontTo(-F.v.x, -F.v.z) + (hash(i * 5) - .5) * .6, 1, 30);
      }
      const hut = F.at(-l - 1, 0);
      if (!nearHouse(hut.x, hut.z, 3)) { kit('os_west_kiosk', hut.x, H(hut.x, hut.z) - .1, hut.z, frontTo(ux, uz), 1, 60); zones.push({ c: hut, r: 3.5 }); }   // (unless the map's house there is it)
      zones.push({ c, r: 8 });
      plans.push(fr.rect(-fr.hl, fr.hl, -fr.hw, fr.hw));
      for (const [a, b] of [[-6.5, -3.2], [-1.5, -3.6], [3.8, -3.2], [7.2, 1.0], [2.5, 3.4], [-2.8, 3.2]]) {
        const q = F.at(a * TS, b * TS); glows.push({ x: q.x, y: y + 2.6, z: q.z, size: 3.5, color: '#ffb46a' });
      }
    },

    // ---------------------------------------------------------------- the Caprivi-Kaserne, the Von-Stein-Kaserne, the Reithalle
    os_west_caprivi() {
      // key: [eaves height over the ground (m), ridge rise (m) or 0 (flat), roof 'gabled'|'hipped'|'flat', stepped gables?, dormers per side]
      const SPEC = {
        CA: [12.6, 6.5, 'gabled', true, 0], CB: [16.4, 8, 'gabled', true, 7], CC: [5.2, 4.2, 'hipped', false, 0],
        CD: [8.8, 5.5, 'hipped', false, 0], CE: [5.0, 3.6, 'hipped', false, 0], CF: [16.4, 8, 'gabled', true, 7],
        CG: [7.0, 6.0, 'gabled', true, 0], CH: [8.8, 5.5, 'gabled', true, 0], CJ: [8.8, 5.5, 'gabled', true, 0],
        U66: [7.4, 4.2, 'gabled', false, 0],
        SB: [16.4, 7, 'gabled', true, 6], SD: [5.6, 4.5, 'hipped', false, 0], SE: [5.6, 4.8, 'gabled', true, 0], SG: [5.2, 0, 'flat', false, 0],
      };
      for (const [key, [eH, rise, roof, steps, dormers]] of Object.entries(SPEC)) {
        const info = CAMPUS[key]; if (!info) continue;
        const b = take(info.at, 8); if (!b) continue;
        const R = b.ring, g = ground(R), gm = groundMax(R), F = frameOf(R), eaves = gm + eH;
        clearUnder(scaleRing(R, 1.03, F.c));
        const seed = hash(info.osm % 9973);
        wall(4, seed, g, 0, new THREE.Color(OCHRE).offsetHSL(0, 0, (seed - .5) * .04)); prism(W, R, g - .8, eaves);
        // the red sandstone dressings: the plinth, a string course over the ground floor, the cornice, the corner quoins
        S.color(DRESS);
        prism(S, scaleRing(R, 1 + .25 / Math.max(F.hw, 3), F.c), g - .8, gm + .9);
        if (eH > 6) prism(S, scaleRing(R, 1 + .12 / Math.max(F.hw, 3), F.c), gm + 4.4, gm + 4.75);
        prism(S, scaleRing(R, 1 + .3 / Math.max(F.hw, 3), F.c), eaves - .45, eaves);
        for (const q of R) {
          const dx = q.x - F.c.x, dz = q.z - F.c.z, dl = Math.hypot(dx, dz) || 1;
          S.box(q.x + dx / dl * .08, gm + .9, q.z + dz / dl * .08, .75, eaves - gm - 1.35, .75, Math.atan2(dx, dz)); stats.tris += 12;
        }
        // the roof: black slate, on the footprint's rectangle
        S.color(SLATE);
        const hl = F.hl + .35, hw = F.hw + .35;
        if (roof === 'flat') { cap(S, scaleRing(R, 1.01, F.c), eaves + .05); }
        else if (roof === 'hipped') {
          const rl = Math.max(.4, hl - hw), q = (a, bb, yy) => P(F.at(a, bb), yy);
          faceOut(S, [q(-hl, -hw, eaves), q(hl, -hw, eaves), q(rl, 0, eaves + rise), q(-rl, 0, eaves + rise)], V(-F.v.x, 1, -F.v.z));
          faceOut(S, [q(hl, hw, eaves), q(-hl, hw, eaves), q(-rl, 0, eaves + rise), q(rl, 0, eaves + rise)], V(F.v.x, 1, F.v.z));
          faceOut(S, [q(-hl, -hw, eaves), q(-hl, hw, eaves), q(-rl, 0, eaves + rise)], V(-F.u.x, 1, -F.u.z));
          faceOut(S, [q(hl, hw, eaves), q(hl, -hw, eaves), q(rl, 0, eaves + rise)], V(F.u.x, 1, F.u.z));
          cap(S, R, eaves);   // (under the roof: no gap where the footprint pokes out of its rectangle)
        } else {
          gable(S, F, -F.hl - (steps ? 0 : .4), F.hl + (steps ? 0 : .4), F.hw, eaves, eaves + rise, { over: .35, endColor: OCHRE });
          cap(S, R, eaves);
          if (steps) for (const end of [-1, 1]) {   // stepped gables: five steps up each end wall, a finial on each and at the top
            S.color(OCHRE);
            const a = end * (F.hl + .05), n = 5;
            for (let st = 0; st < n; st++) {
              const b0 = F.hw * (1 - st / n), b1 = F.hw * (1 - (st + 1) / n), y0 = eaves + rise * st / n, y1 = eaves + rise * (st + 1) / n + .5;
              for (const sd of [-1, 1]) {
                const q0 = F.at(a, sd * b1), q1 = F.at(a, sd * b0);
                const mid = { x: (q0.x + q1.x) / 2, z: (q0.z + q1.z) / 2 };
                S.box(mid.x, y0, mid.z, Math.abs(b0 - b1) + .05, y1 - y0, .7, F.yawU); stats.tris += 12;
                S.color(DRESS); S.box(q0.x, y1, q0.z, .45, .5, .45, F.yawU); S.color(OCHRE); stats.tris += 12;
              }
            }
            const top = F.at(a, 0); S.color(DRESS); S.box(top.x, eaves + rise + .5, top.z, .6, 1.4, .6, F.yawU); stats.tris += 12;
          }
          // dormers along both slopes (the roof storeys)
          S.color(SLATE);
          for (let d = 0; d < dormers; d++) for (const sd of [-1, 1]) {
            const a = -F.hl + 3 + (F.hl * 2 - 6) * (d + .5) / dormers, q = F.at(a, sd * F.hw * .55), yy = eaves + rise * .45 - .2;
            S.box(q.x, yy, q.z, 1.5, 1.6, 1.6, F.yawU); stats.tris += 12;
          }
        }
        if (key === 'CG') {   // the hall's ridge lantern (Commons "Osnabrueck-FH-CG-Mehrzweckhalle")
          S.color(SLATE); const q = F.at(0, 0); S.box(q.x, eaves + rise - .4, q.z, 1.6, 1.4, F.hl * 1.2, F.yawU);
        }
        plans.push(R); zones.push({ F, c: F.c, r: F.hl + 3, hl: F.hl + 2, hw: F.hw + 2 }); stats.buildings++;
      }
    },

    // ---------------------------------------------------------------- the university's science quarter, the Hochbehälter
    os_west_science() {
      // [key, levels, colour, roof colour] — masses: flat roofs (OSM roof:shape flat, or none on a modern block)
      const MASS = [['U38', 3, '#b9b2a2', '#6e7f45'], ['U39', 1, '#c9c4b8', '#6b6c6a'], ['U61', 1, '#c4bca8', '#6b6c6a'], ['U62', 1, '#c4bca8', '#6b6c6a'],
        ['U63', 1, '#c4bca8', '#6b6c6a'], ['U64B', 1, '#d2cab4', '#6b6c6a'], ['U67', 2, '#c8c4bc', '#6b6c6a'], ['SF', 1, OCHRE_D, '#5a5c5e'], ['U64X', 1, '#c4bca8', '#6b6c6a']];
      for (const [key, lev, col, rc] of MASS) {
        const info = CAMPUS[key]; if (!info) continue;
        const b = take(info.at, 8); if (!b) continue;
        const R = b.ring, g = ground(R), gm = groundMax(R), top = gm + lev * 3.6 + .9, F = frameOf(R);
        clearUnder(scaleRing(R, 1.03, F.c));
        wall(4, hash(info.osm % 7919), g, 0, col); prism(W, R, g - .8, top);
        S.color(new THREE.Color(col).multiplyScalar(.82)); prism(S, scaleRing(R, 1 + .2 / Math.max(F.hw, 3), F.c), top - .1, top + .6);   // (the parapet)
        S.color(rc); cap(S, R, top + .25);
        plans.push(R); zones.push({ F, c: F.c, r: F.hl + 2, hl: F.hl + 1, hw: F.hw + 1 }); stats.buildings++;
      }
      // the Hochbehälter: its round wall out of the hillside, the grassed top, the railing round it
      const R = ring(HOCHBEHAELTER), c = centroid(R), top = groundMax(R) + .6, g = ground(R);
      const ivy = (i) => hash(i * 3.7) < .35;
      for (let i = 0; i < R.length; i++) {
        const a = R[i], b = R[(i + 1) % R.length];
        S.color(ivy(i) ? '#4f6a34' : new THREE.Color('#a39a86').multiplyScalar(.9 + hash(i) * .15));
        faceOut(S, [P(a, g - 1), P(b, g - 1), P(b, top), P(a, top)], V((a.x + b.x) / 2 - c.x, 0, (a.z + b.z) / 2 - c.z));
        S.color('#33373a');
        const ia = { x: a.x + (c.x - a.x) * .02, z: a.z + (c.z - a.z) * .02 }, ib = { x: b.x + (c.x - b.x) * .02, z: b.z + (c.z - b.z) * .02 };
        S.beam(P(ia, top), P(ia, top + 1.1), .06, .06);
        S.beam(P(ia, top + 1.05), P(ib, top + 1.05), .05, .05);
        stats.tris += 26;
      }
      S.color('#667845'); cap(S, R, top + .02);
      plans.push(R); zones.push({ c, r: 16 });
    },

    // ---------------------------------------------------------------- "Gekippte Flächen"
    os_west_art() {
      const q = local(GEKIPPT[0], GEKIPPT[1]), r = index.nearest(q.x, q.z, 100);
      let fx = 1, fz = 0;
      if (r) { const j = Math.min(r.i + 1, index.xs.length - 1); fx = index.xs[j] - index.xs[r.i]; fz = index.zs[j] - index.zs[r.i]; const l = Math.hypot(fx, fz) || 1; fx /= l; fz /= l; }
      const vx = -fz, vz = fx, side = r && ((q.x - index.xs[r.i]) * vx + (q.z - index.zs[r.i]) * vz) < 0 ? -1 : 1;
      // the steel wedge (3.6 × 1.3 m, its top edge rising to ~1.2 m), then the grassed slab beside it (4 × 3.2 m to ~1.3 m)
      const piece = (ox, len, wid, rise, top, side2) => {
        const at = (a, b) => ({ x: q.x + fx * (ox + a) + vx * side * b, z: q.z + fz * (ox + a) + vz * side * b });
        const p0 = at(0, 0), p1 = at(len, 0), p2 = at(len, wid), p3 = at(0, wid), y = H(q.x, q.z) - .05;
        const lift = [0, 0, rise, rise];
        const T = [p0, p1, p2, p3].map((p, i) => P(p, y + lift[i]));
        S.color(top); faceOut(S, T, UP);
        S.color(side2);
        faceOut(S, [P(p3, y - .3), P(p2, y - .3), T[2], T[3]], V(vx * side, 0, vz * side));
        faceOut(S, [P(p1, y - .3), P(p2, y - .3), T[2], T[1]], V(fx, 0, fz));
        faceOut(S, [P(p0, y - .3), P(p3, y - .3), T[3], T[0]], V(-fx, 0, -fz));
        stats.tris += 8;
      };
      piece(-4.2, 3.6, 1.3, 1.2, '#5b5d5c', '#6e4a32');
      piece(.4, 4.0, 3.2, 1.3, '#6f8a44', '#6e4a32');
      zones.push({ c: q, r: 5 });
    },
  };
  return models;
}
