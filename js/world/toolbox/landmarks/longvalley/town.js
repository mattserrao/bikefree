// Long Valley — Kerbrume (user, 5 Dec 2026: "a town with cobblestone roads for a classic sprint"; Project doc
// claude/long-valley-kerbrume.md): the town's landmarks, placed by tools/longvalley/placements/town.py (model lv_kerbrume).
//
//   the borrowed pieces   models/longvalley/kerbrume.json (tools/longvalley/slice_kerbrume.py): Osnabrück's gable houses,
//                         Rathaus, Marienkirche, Stadtwaage, Steinwerk, Ledenhof, Kleine Kirche, towers, the Schoeller mill,
//                         the Westpark fan-zone pieces; NYC's lamps, benches, bins, carts, pedicab, awnings — their own
//                         colours (user: "use as they are"), on the ground's lowest point under their footprint
//   the ramparts          the old town's ring wall (crenellated, following the ground) with its two gates over the ways
//   the finish            the gantry and its banner, the line on the road, the podium, the 500/300/200/100 m boards,
//                         the flamme rouge over Rue Basse at 1 km, barriers with sponsor skirts along the boulevard
//   the life              spectators behind the barriers, on the Côte and round the square (the figures kit's static
//                         crowd, one draw), bunting over the Côte and Rue Basse, the square's market stalls
//
// Static parts merge into the landmarks' solid builder (S); the signs' printed faces are one textured mesh (a canvas
// atlas: fictional names only); the line a decal; the lamps glow at night (glows). Heights at run time (L.heightAt).
import * as THREE from '../../../../../vendor/three.js';
import { MeshBuilder } from '../../core/mesh-builder.js';
import { randomSequence } from '../../core/random.js';
import { appendKit, placeAt } from '../../city/kit-loader.js';
import { V } from '../../city/hero-geom.js';
import { setTrim } from '../../materials/lv-trim.js';
import { litMaterial } from '../../materials/lit.js';
const CROWD_PIECE_M = 120, CROWD_LO_M = 60, CROWD_FAR_M = 1600;   // ([perf pass] the crowd's pieces and reach, as pic.js / island.js; [10 Dec, audit item 3] the crowd in 120 m pieces, the full figures to 60 m, not 260: the boulevard's crowd had been ~0.8 M triangles of Balanced's 2.9 M)
import { roadPaint } from '../../effects/road-paint.js';   // [7 Dec] the fans' spray paint on the Côte and the finish straight

// the sign atlas: 2 columns × 16 rows of 512 × 128 cells (fictional names only)
const CELLS = [
  ['ARRIVÉE · KERBRUME', '#c8102e', '#ffffff'], ['500 m', '#ffffff', '#1b2a4a'], ['300 m', '#ffffff', '#1b2a4a'], ['200 m', '#ffffff', '#1b2a4a'],
  ['100 m', '#ffffff', '#1b2a4a'], ['CIDRE DE LA BRUME', '#f2c12e', '#2b2b2b'], ['MOULIN DE LA BRUME', '#1b2a4a', '#ffffff'], ['PORT LANTERN', '#007a3d', '#ffffff'],
  ['CRÊPERIE KERBRUME', '#ffffff', '#c8102e'], ['VÉLO-CLUB KERBRUME', '#c8102e', '#ffffff'], ['GRAND PRIX DE KERBRUME', '#1b2a4a', '#f2c12e'], ['1 KM', '#c8102e', '#ffffff'],
  // [7 Dec] the street names: blue enamel plates on the corner houses (cells 12–19, by STREET_CELL)
  ['CÔTE DE LA VILLE-CLOSE', '#1d3f8f', '#ffffff'], ['RUE DES REMPARTS', '#1d3f8f', '#ffffff'], ['RUE BASSE', '#1d3f8f', '#ffffff'], ['RUE DES HALLES', '#1d3f8f', '#ffffff'],
  ['RUE DU FAUBOURG', '#1d3f8f', '#ffffff'], ['QUAI DE LA BRUME', '#1d3f8f', '#ffffff'], ['BOULEVARD DE LA BRUME', '#1d3f8f', '#ffffff'], ['PLACE DU MARCHÉ', '#1d3f8f', '#ffffff'],
];
const STREET_CELL = { 'Côte de la Ville-Close': 12, 'Rue des Remparts': 13, 'Rue Basse': 14, 'Rue des Halles': 15, 'Rue du Faubourg': 16, 'Quai de la Brume': 17, 'Boulevard de la Brume': 18 };
const ROWS = 16;
const hash = (v) => { const s = Math.sin(v * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); };
const SKIRTS = [5, 6, 7, 8, 9];
const cellUV = (k) => { const c = k % 2, r = Math.floor(k / 2); return [c * .5, 1 - (r + 1) / ROWS, c * .5 + .5, 1 - r / ROWS]; };   // u0, v0, u1, v1 (flipY)

function signAtlas() {
  const W = 1024, Hh = 128 * ROWS;
  let cv = null;
  if (typeof document !== 'undefined') { cv = document.createElement('canvas'); cv.width = W; cv.height = Hh; }
  else if (typeof OffscreenCanvas !== 'undefined') cv = new OffscreenCanvas(W, Hh);
  const g = cv?.getContext?.('2d');
  if (!g) return null;
  CELLS.forEach(([text, bg, fg], k) => {
    const x = (k % 2) * 512, y = Math.floor(k / 2) * 128;
    g.fillStyle = bg; g.fillRect(x, y, 512, 128);
    g.strokeStyle = fg; g.lineWidth = 6; g.strokeRect(x + 6, y + 6, 500, 116);
    g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
    let size = 72; g.font = `bold ${size}px sans-serif`;
    while (g.measureText(text).width > 470 && size > 20) { size -= 4; g.font = `bold ${size}px sans-serif`; }
    g.fillText(text, x + 256, y + 66);
  });
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

export function townModels(ctx) {
  const { S, glows, local, L, host } = ctx;
  const H = (x, z) => L.heightAt(x, z);
  const P = (ll) => local(ll[0], ll[1]);
  const D = (d) => ({ x: d[0], z: -d[1] });          // a map direction [east, north] → the scene's (x, z)
  const kit = (n) => host.kits?.get(n) || null;
  const wayD = (x, z, r) => (L.wayDist ? L.wayDist(x, z, r + 2) : 99);
  // ([5 Dec] user: "street signs are too low as are crowds cheering") Where things stand: on a street's sidewalk top
  // (0.15 m over the road, out to its width — the placements' walks by way name) when beside one, on the road itself in
  // it, else on the ground (cut 0.35 m under the road beside a way, so a sidewalk beside them used to bury their feet)
  let walks = {};
  const segs = new Map();
  const segGrid = () => {
    if (segs.size || !L.edges) return segs;
    for (const e of L.edges) for (let i = 0; i + 1 < e.x.length; i++) {
      const k = `${Math.floor((e.x[i] + e.x[i + 1]) / 40)},${Math.floor((e.z[i] + e.z[i + 1]) / 40)}`;
      if (!segs.has(k)) segs.set(k, []); segs.get(k).push(e, i);
    }
    return segs;
  };
  const standY = (x, z) => {
    const g = H(x, z), G = segGrid();
    let best = null;
    const gx = Math.floor(x / 20), gz = Math.floor(z / 20);
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) {
      const arr = G.get(`${gx + a},${gz + b}`); if (!arr) continue;
      for (let q = 0; q < arr.length; q += 2) {
        const e = arr[q], i = arr[q + 1], ax = e.x[i], az = e.z[i], dx = e.x[i + 1] - ax, dz = e.z[i + 1] - az, l2 = dx * dx + dz * dz || 1;
        const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l2)), d = Math.hypot(x - ax - dx * t, z - az - dz * t);
        if (!best || d < best.d) best = { d, e, y: e.ele ? e.ele[i] + (e.ele[i + 1] - e.ele[i]) * t : null };
      }
    }
    if (!best || best.y == null) { standY.on = 'ground'; return g; }
    const hw = (L.wOf ? L.wOf(best.e) : 7) / 2, walk = best.e._walk || walks[best.e.name] || 0;
    if (best.d <= hw) { standY.on = 'road'; return Math.max(g, best.y + .03); }
    if (best.d <= hw + walk + .05) { standY.on = 'walk'; return Math.max(g, best.y + .17); }
    standY.on = 'ground';
    return g;
  };
  host.kbStandY = (x, z) => [standY(x, z), standY.on];   // (QC and debugging)
  const tris = {};
  const placed = [];
  const pieceNear = (x, z, pad = 0) => placed.some((o) => Math.hypot(x - o.x, z - o.z) < o.r + pad);
  /** ([7 Dec]) A house's wall at (x, z) (within r): the town's footprints only — not the keep-out discs the paving and the
   *  boulevard's sidewalks lay down for the city's trees (buildingNear answers those too). */
  const wallAt = (x, z, r = 0) => { const kg = host.keepGrid; host.keepGrid = null; try { return host.buildingNear?.(x, z, r) || null; } finally { host.keepGrid = kg; } };
  const counted = (name, f) => { const t0 = S.i.length; f(); tris[name] = (tris[name] || 0) + (S.i.length - t0) / 3; };
  const T = new MeshBuilder();    // the signs' printed faces (uv into the atlas)
  const Dc = new MeshBuilder();   // the line on the road (a decal)
  const Pn = new MeshBuilder();   // [7 Dec] the fans' spray paint on the road
  const RP = roadPaint({ seed: 23, words: ['ALLEZ !', 'VAS-Y', 'KERBRUME', 'ALLEZ LA BRUME', 'COURAGE', 'HOP HOP', 'BRAVO', 'ALLEZ ALLEZ', 'LA CÔTE !', 'DANSE !',
    'ALLEZ YANN', 'FORZA', 'ON Y VA', 'ALLEZ MAËLLE', 'ATTAQUE !', 'TOUS À FOND', 'GWENN ♥', 'KENAVO', 'MERCI !', 'GO GO GO'] });
  const crowd = [];               // figures for the static crowd
  const own = [];
  let spec = null;

  /** A printed face: the quad a-b-c-d (counter-clockwise from the front) with atlas cell k; both sides. */
  const print = (a, b, c, d, k, rep = 1) => {
    const [u0, v0, u1, v1] = cellUV(k), du = (u1 - u0);
    const uv = [u0, v0, u0 + du * rep, v0, u0 + du * rep, v1, u0, v1];
    T.quad(a, b, c, d, uv); T.quad(b, a, d, c, uv);   // (the back face: b takes a's u, so it reads left to right from behind too)
  };

  /** A borrowed piece at its spot: turned by its +x (pc.x) or its front (pc.z), down to the lowest ground under it. */
  const placePiece = (pc) => {
    const g = kit(pc.k); if (!g) { tris.missing = (tris.missing || 0) + 1; return; }
    const q = P(pc.p);
    let yaw = 0;
    if (pc.x) { const d = D(pc.x); yaw = Math.atan2(-d.z, d.x); } else if (pc.z) { const n = D(pc.z); yaw = Math.atan2(n.x, n.z); }
    if (!g.boundingBox) g.computeBoundingBox();
    const b = g.boundingBox, c = Math.cos(yaw), s = Math.sin(yaw);
    let lo = Infinity;
    for (const fx of [0, .5, 1]) for (const fz of [0, .5, 1]) {
      const a = b.min.x + (b.max.x - b.min.x) * fx, bz = b.min.z + (b.max.z - b.min.z) * fz;
      lo = Math.min(lo, H(q.x + a * c + bz * s, q.z - a * s + bz * c));
    }
    appendKit(S, g, placeAt(q.x, lo - .12, q.z, yaw));
    const r = Math.max(b.max.x - b.min.x, b.max.z - b.min.z) / 2;
    placed.push({ x: q.x, z: q.z, r: Math.min(b.max.x - b.min.x, b.max.z - b.min.z) / 2 + .5 });   // ([7 Dec] the square's trees and tables keep off them)
    if (r > 2) host.addKeepOut?.(q.x, q.z, r + 1);
  };

  /** The crowd along runs of points (each run a line beside a way): figures facing the way, scattered back from it. */
  const crowdAlong = (runs, dens, rand, backM = 1.3) => {
    for (const run of runs) {
      const pts = run.map(P);
      for (let i = 0; i + 1 < pts.length; i++) {
        const a = pts[i], b = pts[i + 1], dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz) || 1;
        let nx = -dz / l, nz = dx / l;
        if (wayD(a.x + nx * 2, a.z + nz * 2, 4) < wayD(a.x - nx * 2, a.z - nz * 2, 4)) { nx = -nx; nz = -nz; }   // (outward: away from the way)
        for (let j = 0; j < Math.ceil(l * 1.4); j++) {
          if (rand() > dens) continue;
          const f = rand(), back = rand() * backM;
          const x = a.x + dx * f + nx * back, z = a.z + dz * f + nz * back;
          if (host.buildingNear?.(x, z, .4)) continue;
          const g = standY(x, z), on = standY.on;
          if (on === 'road' || (on === 'ground' && wayD(x, z, 3) < 1.0)) continue;   // (off the carriageway; on a sidewalk up to its kerb)
          if (on === 'ground' && (Math.abs(H(x + .5, z) - g) > .5 || Math.abs(H(x, z + .5) - g) > .5)) continue;   // (not on a bank)
          crowd.push({ x, y: g, z, yaw: Math.atan2(-nx, -nz) + (rand() - .5) * .7 });   // ([7 Dec] user: "crowds facing wrong way" — n runs away from the way; the figure faces along its yaw)   // (the figures kit's yaw, as the coast's crowd: toward the way)
        }
      }
    }
  };

  const models = {
    lv_kerbrume(l) {
      spec = l;
      walks = l.walks || {};
      const rand = randomSequence(9157);
      counted('pieces', () => { for (const pc of l.pieces) placePiece(pc); });


      // ---- the squares' setts: a ground-hugging grid over each paved ring (the trim sheet's sett cell near the camera)
      counted('paving', () => {
        setTrim(S, 'sett');
        for (const ring0 of l.paved || []) {
          const ring = ring0.map(P), inside = (x, z) => { let c = false; for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) if ((ring[i].z > z) !== (ring[j].z > z) && x < ring[i].x + (z - ring[i].z) * (ring[j].x - ring[i].x) / (ring[j].z - ring[i].z)) c = !c; return c; };
          let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
          for (const p of ring) { x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); z0 = Math.min(z0, p.z); z1 = Math.max(z1, p.z); }
          const st = 2.5;
          for (let x = x0; x < x1; x += st) for (let z = z0; z < z1; z += st) {
            if (!inside(x + st / 2, z + st / 2)) continue;
            if ((Math.round(x / st) + Math.round(z / st)) % 3 === 0) host.addKeepOut?.(x + st / 2, z + st / 2, 3);   // (no city tree on the setts)
            const y = (a, b) => H(a, b) + .07;
            S.color(new THREE.Color('#9b968c').offsetHSL(0, 0, (rand() - .5) * .03));
            S.quad(V(x, y(x, z + st), z + st), V(x + st, y(x + st, z + st), z + st), V(x + st, y(x + st, z), z), V(x, y(x, z), z));
          }
        }
        setTrim(S, null);
      });

      // ---- the ramparts: a crenellated ring wall following the ground, 7 m over it, 1.8 m thick
      counted('ramparts', () => {
        setTrim(S, 'ashlar');
        for (const [a0, b0] of l.walls) {
          const a = P(a0), b = P(b0), len = Math.hypot(b.x - a.x, b.z - a.z), n = Math.max(1, Math.ceil(len / 3));
          const yaw = Math.atan2(b.x - a.x, b.z - a.z);
          for (let k = 0; k < n; k++) {
            const p = { x: a.x + (b.x - a.x) * k / n, z: a.z + (b.z - a.z) * k / n }, q = { x: a.x + (b.x - a.x) * (k + 1) / n, z: a.z + (b.z - a.z) * (k + 1) / n };
            const gp = H(p.x, p.z), gq = H(q.x, q.z);
            S.color(new THREE.Color('#9d968a').offsetHSL(0, 0, (rand() - .5) * .04));
            S.beam(V(p.x, gp + 3, p.z), V(q.x, gq + 3, q.z), 1.8, 8.4);
            if (k % 2 === 0) { const m = { x: (p.x + q.x) / 2, z: (p.z + q.z) / 2 }; S.color('#a8a194'); S.box(m.x, (gp + gq) / 2 + 7.1, m.z, 1.9, 1.1, 1.4, yaw); }
          }
        }
        // the gates: a tower each side, the arch's lintel high over the way, the piers
        for (const gt of l.gates) {
          const c = P(gt.p), w = D(gt.wall), y = H(c.x, c.z), hw = gt.hw;
          const tw = kit('kb_os_town2_pluemersturm');
          for (const sd of [-1, 1]) {
            const tx = c.x + w.x * sd * (hw + 8), tz = c.z + w.z * sd * (hw + 8);
            if (tw) appendKit(S, tw, placeAt(tx, Math.min(H(tx, tz), H(tx + 3, tz), H(tx - 3, tz), H(tx, tz + 3), H(tx, tz - 3)) - .15, tz, 0));
            const px = c.x + w.x * sd * (hw + 2.8), pz = c.z + w.z * sd * (hw + 2.8);
            S.color('#958e82'); S.box(px, H(px, pz) - .5, pz, 2.2, y + 7.2 - H(px, pz) + .5, 3.2, Math.atan2(w.x, w.z));
          }
          const a = V(c.x - w.x * (hw + 4.2), y + 8.6, c.z - w.z * (hw + 4.2)), b = V(c.x + w.x * (hw + 4.2), y + 8.6, c.z + w.z * (hw + 4.2));
          S.color('#a29b8e'); S.beam(a, b, 3.4, 3.0);
          S.color('#b0a99c');
          for (let k = -2; k <= 2; k++) { const m = a.clone().lerp(b, .5 + k * .2); S.box(m.x, y + 10.1, m.z, 1.0, 1.0, 3.4, Math.atan2(w.x, w.z)); }
          host.addKeepOut?.(c.x, c.z, hw + 11);
        }
        setTrim(S, null);
      });

      // ---- the boulevard: lamps (they glow at night), awnings on the shop fronts
      counted('boulevard', () => {
        const lamp = kit('kb_nyc_lamp');
        for (const lp of l.lamps) {
          const q = P(lp.p); if (wayD(q.x, q.z, 2) < 1.2) continue;
          const g = standY(q.x, q.z);
          if (lamp) appendKit(S, lamp, placeAt(q.x, g, q.z, 0)); else { S.color('#2d3b35'); S.cylinder(q.x, g, q.z, .08, 3.4, 6); }
          glows.push({ x: q.x, y: g + 3.3, z: q.z, size: 6, color: '#ffe2a8' });
        }
        const aw = kit('kb_nyc_fr_awning');
        if (aw) for (const a of l.awnings) {
          const q = P(a.p), n = D(a.wall);
          if (!host.buildingNear?.(q.x + n.x * 1.2, q.z + n.z * 1.2, 0)) continue;   // (a shop front behind it)
          appendKit(S, aw, placeAt(q.x, standY(q.x, q.z), q.z, Math.atan2(n.x, n.z)));
        }
        // the market stalls on the square
        for (const st of l.stalls || []) {
          const q = P(st.p), f = D(st.face), g = kit(`lv_stall${1 + st.v}`);
          if (g) appendKit(S, g, placeAt(q.x, H(q.x, q.z), q.z, Math.atan2(f.x, f.z)));
        }
      });

      // ---- the barriers (2.4 m sections: a steel frame, a printed skirt toward the way) and the crowd behind them
      counted('barriers', () => {
        let k = 0;
        for (const br of l.barriers) for (const run of br.runs) {
          // (the run resampled every 2.4 m: one section between each pair)
          const pts = run.map(P), sec = [pts[0]];
          let need = 2.4;
          for (let i = 0; i + 1 < pts.length; i++) {
            const a = pts[i], b = pts[i + 1], l2 = Math.hypot(b.x - a.x, b.z - a.z);
            let t = 0;
            while (l2 - t >= need) { t += need; sec.push({ x: a.x + (b.x - a.x) * t / l2, z: a.z + (b.z - a.z) * t / l2 }); need = 2.4; }
            need -= l2 - t;
          }
          for (let i = 0; i + 1 < sec.length; i++) {
            const p0 = sec[i], p1 = sec[i + 1], y0 = standY(p0.x, p0.z), y1 = standY(p1.x, p1.z);
            const e0 = { x: p0.x + (p1.x - p0.x) * .02, z: p0.z + (p1.z - p0.z) * .02 }, e1 = { x: p1.x - (p1.x - p0.x) * .02, z: p1.z - (p1.z - p0.z) * .02 };
            S.color('#c9ccce');
            S.beam(V(e0.x, y0 + 1.1, e0.z), V(e1.x, y1 + 1.1, e1.z), .05, .05);
            S.beam(V(e0.x, y0 + .12, e0.z), V(e1.x, y1 + .12, e1.z), .05, .05);
            S.beam(V(e0.x, y0, e0.z), V(e0.x, y0 + 1.12, e0.z), .05, .05);
            S.beam(V(e1.x, y1, e1.z), V(e1.x, y1 + 1.12, e1.z), .05, .05);
            const dx = p1.x - p0.x, dz = p1.z - p0.z, ll = Math.hypot(dx, dz) || 1, nx = -dz / ll * .35, nz = dx / ll * .35;
            S.beam(V(e0.x - nx, y0 + .02, e0.z - nz), V(e0.x + nx, y0 + .02, e0.z + nz), .06, .04);   // (the feet)
            print(V(e0.x, y0 + .2, e0.z), V(e1.x, y1 + .2, e1.z), V(e1.x, y1 + 1.0, e1.z), V(e0.x, y0 + 1.0, e0.z), SKIRTS[k++ % SKIRTS.length]);
          }
        }
        for (const c of l.crowds) crowdAlong(c.runs, c.dens, rand, c.back ?? 1.3);
      });

      // ---- the finish: gantry, banner, line, podium; the boards; the flamme rouge
      counted('finish', () => {
        const f = l.finish, c = P(f.p), d = D(f.dir), n = { x: -d.z, z: d.x }, y = H(c.x, c.z), half = f.hw + 1.6;
        const leg = (sd) => ({ x: c.x + n.x * sd * half, z: c.z + n.z * sd * half });
        S.color('#e8e8e6');
        for (const sd of [-1, 1]) { const q = leg(sd), g0 = standY(q.x, q.z); S.box(q.x, g0, q.z, .8, y + 7.6 - g0, .8, Math.atan2(d.x, d.z)); }
        const A = leg(-1), B = leg(1);
        S.color('#d9d9d6'); S.beam(V(A.x, y + 7.3, A.z), V(B.x, y + 7.3, B.z), .9, .9);
        // the banner (both faces), and the clock box on top
        print(V(A.x, y + 5.7, A.z), V(B.x, y + 5.7, B.z), V(B.x, y + 6.8, B.z), V(A.x, y + 6.8, A.z), 0);
        S.color('#141414'); S.box(c.x, y + 7.75, c.z, 3.2, 1.2, .6, Math.atan2(n.x, n.z));
        // the line: white with a checkered band each side (a decal on the road)
        const seg = 20, wide = f.hw;
        for (let k = 0; k < seg; k++) {
          for (const [o0, o1, col] of [[-.3, .3, '#f4f4f2'], [.3, .55, null], [-.55, -.3, null]]) {
            const t0 = -wide + 2 * wide * k / seg, t1 = -wide + 2 * wide * (k + 1) / seg;
            for (let h = 0; h < (col ? 1 : 2); h++) {
              const u0 = col ? o0 : o0 + (o1 - o0) * h / 2, u1 = col ? o1 : o0 + (o1 - o0) * (h + 1) / 2;
              Dc.color(col || ((k + h) % 2 ? '#111111' : '#f4f4f2'));
              const pt = (t, u) => V(c.x + n.x * t + d.x * u, H(c.x + n.x * t + d.x * u, c.z + n.z * t + d.z * u) + .05, c.z + n.z * t + d.z * u);
              Dc.quad(pt(t0, u0), pt(t1, u0), pt(t1, u1), pt(t0, u1));
            }
          }
        }
        // the podium and its backdrop
        if (l.podium) {
          const q = P(l.podium), g = H(q.x, q.z), yaw = Math.atan2(d.x, d.z);
          S.color('#f2f2ef'); S.box(q.x, g, q.z, 1.6, 1.0, 1.4, yaw);
          S.box(q.x - d.x * 1.7, g, q.z - d.z * 1.7, 1.6, .7, 1.4, yaw); S.box(q.x + d.x * 1.7, g, q.z + d.z * 1.7, 1.6, .5, 1.4, yaw);
          const bk = { x: q.x - n.x * 1.6, z: q.z - n.z * 1.6 };
          S.color('#3a3a3a'); for (const sd of [-1, 1]) S.beam(V(bk.x + d.x * sd * 3.2, g, bk.z + d.z * sd * 3.2), V(bk.x + d.x * sd * 3.2, g + 3.6, bk.z + d.z * sd * 3.2), .1, .1);
          print(V(bk.x - d.x * 3.2, g + 1.4, bk.z - d.z * 3.2), V(bk.x + d.x * 3.2, g + 1.4, bk.z + d.z * 3.2), V(bk.x + d.x * 3.2, g + 3.4, bk.z + d.z * 3.2), V(bk.x - d.x * 3.2, g + 3.4, bk.z - d.z * 3.2), 10);
        }
        // the boards: a post and a printed panel facing the riders
        for (const bd of l.boards) {
          const q = P(bd.p), dd = D(bd.dir), nn = { x: -dd.z, z: dd.x }, g = standY(q.x, q.z);
          // ([5 Dec] user: too low) the panel 2.5–3.4 m up, over the crowd's heads, on a post from the sidewalk
          S.color('#4a4a4a'); S.beam(V(q.x, g, q.z), V(q.x, g + 3.45, q.z), .12, .12);
          const k = { 500: 1, 300: 2, 200: 3, 100: 4 }[bd.m];
          print(V(q.x - nn.x * 1.0, g + 2.5, q.z - nn.z * 1.0), V(q.x + nn.x * 1.0, g + 2.5, q.z + nn.z * 1.0), V(q.x + nn.x * 1.0, g + 3.4, q.z + nn.z * 1.0), V(q.x - nn.x * 1.0, g + 3.4, q.z - nn.z * 1.0), k);
        }
        // the flamme rouge: an arch over the way and the red triangle under it
        if (l.flamme) {
          const fl = l.flamme, q = P(fl.p), dd = D(fl.dir), nn = { x: -dd.z, z: dd.x }, g = H(q.x, q.z), hh = fl.hw + 1.4;
          S.color('#c8102e');
          // ([cdb polish, 11 Dec] review item 6: its legs run down to the ground under the sidewalk too — 1.6 m up in the QC)
          for (const sd of [-1, 1]) { const x = q.x + nn.x * sd * hh, z = q.z + nn.z * sd * hh, g0 = Math.min(standY(x, z), H(x, z), L.terrainAt?.(x, z) ?? 1e9) - .3; S.box(x, g0 - .05, z, .6, g + 7 - g0 + .05, .6, Math.atan2(dd.x, dd.z)); }
          S.beam(V(q.x - nn.x * hh, g + 7, q.z - nn.z * hh), V(q.x + nn.x * hh, g + 7, q.z + nn.z * hh), .7, .7);
          const a = V(q.x - nn.x * 2.4, g + 6.65, q.z - nn.z * 2.4), b = V(q.x + nn.x * 2.4, g + 6.65, q.z + nn.z * 2.4), m = V(q.x, g + 5.3, q.z);
          S.triangle(a, b, m); S.triangle(b, a, m);
          print(V(q.x - nn.x * 1.2, g + 7.45, q.z - nn.z * 1.2), V(q.x + nn.x * 1.2, g + 7.45, q.z + nn.z * 1.2), V(q.x + nn.x * 1.2, g + 8.15, q.z + nn.z * 1.2), V(q.x - nn.x * 1.2, g + 8.15, q.z - nn.z * 1.2), 11);
        }
      });

      // the boulevard's sidewalks: no city tree on the barriers', the crowd's or the lamps' line ([5 Dec] registered after
      // the crowd: a keep-out reads as a building to buildingNear, which kept every spectator off the boulevard)
      for (const run of l.keep || []) { const pts = run.map(P); for (let i = 0; i < pts.length; i++) host.addKeepOut?.(pts[i].x, pts[i].z, 3); }

      // ---- bunting over the Côte and Rue Basse
      counted('bunting', () => {
        const BUNT = ['#c8102e', '#ffffff', '#1b2a4a', '#f2c12e', '#ffffff', '#007a3d'];
        l.bunting.forEach((bt, k) => {
          const c = P(bt.p), dir = D(bt.dir), n = { x: -dir.z, z: dir.x }, y0 = H(c.x, c.z);
          const ends = [];
          for (const sd of [-1, 1]) {
            let o = 5, q = null;
            for (; o < 11; o += .5) { q = { x: c.x + n.x * sd * o, z: c.z + n.z * sd * o }; if (host.buildingNear?.(q.x, q.z, 0) || wayD(q.x, q.z, 1.6) >= 1.6) break; }
            // ([cdb polish, 11 Dec] review item 6, "cylinders 1.1–1.9 m up" on the Côte and the Remparts: the pole into the ground)
            if (!host.buildingNear?.(q.x, q.z, 0)) { const g0 = Math.min(standY(q.x, q.z), H(q.x, q.z), H(q.x + 1, q.z), H(q.x - 1, q.z), H(q.x, q.z + 1), H(q.x, q.z - 1), L.terrainAt?.(q.x, q.z) ?? 1e9) - .3; S.color('#5d4a36'); S.cylinder(q.x, g0 - .05, q.z, .07, y0 + 6.9 - g0 + .05, 6, .05); }
            ends.push(V(q.x, y0 + 6.7 + (k % 2) * .3, q.z));
          }
          const [A, B] = ends, nF = 18, len = A.distanceTo(B), sag = .8;
          const pt = (t) => A.clone().lerp(B, t).setY(A.y + (B.y - A.y) * t - sag * 4 * t * (1 - t));
          S.color('#e8e1d2'); for (let i = 0; i < 8; i++) S.beam(pt(i / 8), pt((i + 1) / 8), .02, .02);
          for (let i = 1; i < nF; i++) {
            const t0 = i / nF - .3 / len, t1 = i / nF + .3 / len, a = pt(t0), b = pt(t1), m = pt(i / nF).setY(pt(i / nF).y - .5);
            S.color(BUNT[(i + k) % BUNT.length]); S.triangle(a, b, m); S.triangle(b, a, m);
          }
        });
      });

      // ================================================================== [7 Dec] the review's pass
      // (Project doc claude/kerbrume-review-2026-12-07.md; user: "the area near the river looks quite plain", "what else
      //  is missing from ensuring this is a high quality part of the map?") Everything here merges into S — no new draws.
      const face = (a, b, c, d, nx, ny, nz) => {   // a quad facing (nx, ny, nz), whichever way round its corners come
        const ux = b.x - a.x, uy = b.y - a.y, uz = b.z - a.z, vx = d.x - a.x, vy = d.y - a.y, vz = d.z - a.z;
        if ((uy * vz - uz * vy) * nx + (uz * vx - ux * vz) * ny + (ux * vy - uy * vx) * nz < 0) S.quad(a, d, c, b); else S.quad(a, b, c, d);
      };
      const life = L.lifeSpots || null;
      const line = (pts) => pts.map((p, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], d = Math.hypot(b.x - a.x, b.z - a.z) || 1; return { x: p.x, z: p.z, tx: (b.x - a.x) / d, tz: (b.z - a.z) / d, nx: -(b.z - a.z) / d, nz: (b.x - a.x) / d }; });
      // a plane tree: the valley kit's round-crowned apple tree grown to a street tree — its fruit taken off (the
      // triangles in the apples' red and yellow) and its leaves darkened
      const planes = {};
      const planeOf = (v) => {
        if (planes[v] !== undefined) return planes[v];
        const g = kit(`lv_apple_${v}`); if (!g) return (planes[v] = null);
        const P = g.attributes.position, C = g.attributes.color, keep = [];
        for (let i = 0; i + 2 < P.count; i += 3) { let fruit = true; for (let j = i; j < i + 3; j++) if (!(C.getX(j) > .4 && C.getX(j) > C.getY(j) * 1.15)) fruit = false; if (!fruit) keep.push(i); }
        const out = new THREE.BufferGeometry();
        for (const [name, a] of Object.entries(g.attributes)) {
          const arr = new a.array.constructor(keep.length * 3 * a.itemSize);
          keep.forEach((i, k) => { for (let j = 0; j < 3 * a.itemSize; j++) arr[k * 3 * a.itemSize + j] = a.array[i * a.itemSize + j]; });
          out.setAttribute(name, new THREE.BufferAttribute(arr, a.itemSize, a.normalized));
        }
        return (planes[v] = out);
      };
      const tree = (x, z, s, k) => {
        const g = H(x, z), v = 'abc'[k % 3];
        appendKit(S, planeOf(v), placeAt(x, g - .12, z, k * 2.39, s), [.5, .7 + (k % 5) * .03, .45]);
        host.addKeepOut?.(x, z, 3.5);
      };

      // ---- the river front: granite quay walls along la Brume, a paved promenade with plane trees, lamps and benches,
      // steps down to the water, bollards on the coping, boats moored along the walls
      counted('quay', () => {
        const rv = l.river; if (!rv) return;
        const hw = rv.hw;
        let nTree = 0, nBoat = 0;
        for (const run of rv.runs) {
          const Q = line(run.map(P));
          // the water as the creek draws it (cny-landmarks.js: the highest of its middle and edges + 0.12, eased)
          for (const q of Q) q.wy = Math.max(H(q.x, q.z), H(q.x + q.nx * hw, q.z + q.nz * hw), H(q.x - q.nx * hw, q.z - q.nz * hw)) + .12;
          for (let pass = 0; pass < 3; pass++) for (let i = 1; i + 1 < Q.length; i++) Q[i].wy = Math.max(Q[i].wy - .3, (Q[i - 1].wy + Q[i].wy * 2 + Q[i + 1].wy) / 4);
          for (const sd of [-1, 1]) {
            const W0 = hw + .15, W1 = hw + 5.2;   // the wall's face, the promenade's back edge
            const top = Q.map((q) => { let t = -Infinity; for (let d = W0 + .3; d <= W1 + 1.6; d += 1.1) t = Math.max(t, H(q.x + q.nx * sd * d, q.z + q.nz * sd * d)); return Math.max(t + .22, q.wy + .9); });
            for (let pass = 0; pass < 2; pass++) for (let i = 1; i + 1 < top.length; i++) top[i] = Math.max(top[i], (top[i - 1] + top[i] + top[i + 1]) / 3);
            const at = (i, d, y) => V(Q[i].x + Q[i].nx * sd * d, y, Q[i].z + Q[i].nz * sd * d);
            const out = (i) => [Q[i].nx * sd, Q[i].nz * sd];
            for (let i = 0; i + 1 < Q.length; i++) {
              const [ox, oz] = out(i), gapStep = i % 38 === 19;   // (steps down every ~150 m)
              setTrim(S, 'granite'); S.color(new THREE.Color('#8f8a80').offsetHSL(0, 0, (hash(i * 1.7 + sd) - .5) * .05));
              face(at(i, W0, Q[i].wy - 1.4), at(i + 1, W0, Q[i + 1].wy - 1.4), at(i + 1, W0, top[i + 1]), at(i, W0, top[i]), -ox, 0, -oz);   // the wall's face to the water
              setTrim(S, 'sett'); S.color('#a29d93');
              face(at(i, W0, top[i]), at(i + 1, W0, top[i + 1]), at(i + 1, W1, top[i + 1]), at(i, W1, top[i]), 0, 1, 0);   // the promenade
              S.color('#8a857b');
              face(at(i, W1, top[i]), at(i + 1, W1, top[i + 1]), at(i + 1, W1, top[i + 1] - 1.6), at(i, W1, top[i] - 1.6), ox, 0, oz);   // its back edge, down into the bank
              setTrim(S, 'granite'); S.color('#a8a296');
              if (!gapStep) {   // the parapet: a low granite wall on the coping, 0.6 m over the promenade
                const A = W0 - .05, B = W0 + .4, t0 = top[i] + .6, t1 = top[i + 1] + .6;
                S.color('#a19c92');
                face(at(i, A, t0), at(i + 1, A, t1), at(i + 1, B, t1), at(i, B, t0), 0, 1, 0);
                face(at(i, B, top[i]), at(i + 1, B, top[i + 1]), at(i + 1, B, t1), at(i, B, t0), ox, 0, oz);
                face(at(i, A, top[i] - .4), at(i + 1, A, top[i + 1] - .4), at(i + 1, A, t1), at(i, A, t0), -ox, 0, -oz);
              }
              else {   // the steps down the wall's face to the water, along it
                const n = Math.max(2, Math.round((top[i] - Q[i].wy) / .2));
                for (let k = 0; k < n; k++) { const f = k / n, y = top[i] - (top[i] - Q[i].wy) * (k + 1) / n, a = at(i, W0 - .6, y), b = at(i + 1, W0 - .6, y); const m = a.clone().lerp(b, .15 + f * .7); const yb = Math.min(H(m.x, m.z), Q[i].wy - .3); S.box(m.x, yb, m.z, 1.2, y + .2 - yb, .9, Math.atan2(ox, oz)); }   // ([cdb polish, 11 Dec] each step a solid block down to the water and the bank — a slab in the air had been the QC's 'floating' box in the Faubourg)
              }
              setTrim(S, null);
              const m = at(i, W1 - 1.2, top[i]);
              // plane trees every 12 m along the promenade's back, lamps between, benches facing the water
              if (i % 3 === 0 && !wallAt(m.x, m.z, 2.5) && wayD(m.x, m.z, 6) > 4) tree(m.x, m.z, 2.3 + hash(i + sd) * .5, nTree++);
              else if (i % 7 === 4) { const lp = kit('kb_nyc_lamp'); const g = top[i]; if (lp) appendKit(S, lp, placeAt(m.x, g, m.z, 0)); glows.push({ x: m.x, y: g + 3.3, z: m.z, size: 6, color: '#ffe2a8' }); }
              else if (i % 7 === 1) { const bn = kit('kb_nyc_bench'), c = at(i, W0 + 1.4, top[i]); if (bn) appendKit(S, bn, placeAt(c.x, top[i], c.z, Math.atan2(-ox, -oz))); if (life && hash(i * 3.1 + sd) < .4) life.push({ x: c.x, z: c.z, y: top[i] + .45, yaw: Math.atan2(-ox, -oz), kind: 'sit' }); }
              if (i % 4 === 0 && !gapStep) { const c = at(i, W0 + .8, top[i]); S.color('#3a3d40'); S.cylinder(c.x, c.y, c.z, .12, .55, 6, .09); }   // a cast-iron mooring post by the parapet
              // boats alongside the wall, now and then a fisherman on the promenade
              if (i % 9 === 5 && hash(i * 7.3 + sd * 2) < .7) {
                const v = 1 + Math.floor(hash(i + sd * 9) * 5), g0 = kit(`lv_boat${v}-lod1`) || kit(`lv_boat${v}`), c = at(i, W0 - 2.1, Q[i].wy - .05);
                const t = [Q[i].tx, Q[i].tz];
                if (g0) { appendKit(S, g0, placeAt(c.x, c.y, c.z, Math.atan2(-t[0], -t[1]), .8)); nBoat++; }
              } else if (life && i % 11 === 3) { const c = at(i, W0 + .6, top[i]); life.push({ x: c.x, z: c.z, y: top[i], yaw: Math.atan2(-ox, -oz), kind: 'fish' }); }
              host.addKeepOut?.(m.x, m.z, 2.2);
            }
          }
        }
        tris.quayTrees = nTree; tris.quayBoats = nBoat;
      });

      // ---- the town's streets: lamps on brackets on the old town's walls, the street names on the corners, retaining
      // walls where the Côte and Rue Basse cut into the knoll, laundry across the lanes
      counted('lanes', () => {
        const lamp = (x, y, z, ox, oz) => {   // a lantern on a bracket off the wall
          S.color('#26282a'); S.beam(V(x, y, z), V(x + ox * .7, y, z + oz * .7), .06, .06); S.beam(V(x, y - .5, z), V(x + ox * .45, y - .02, z + oz * .45), .04, .04);
          S.box(x + ox * .7, y - .55, z + oz * .7, .32, .5, .32, Math.atan2(ox, oz)); S.color('#f4e3b0'); S.box(x + ox * .7, y - .48, z + oz * .7, .26, .34, .26, Math.atan2(ox, oz));
          QC_HOOK.mount?.(2);   // ([cdb polish, 11 Dec] hung from its bracket on the wall: the map QC's "box 1.6 m up" in the Faubourg)
          glows.push({ x: x + ox * .7, y: y - .35, z: z + oz * .7, size: 4, color: '#ffd9a0' });
        };
        for (const ln of l.lanes || []) {
          const Q = line(ln.pts.map(P)), edge = ln.half + ln.walk;
          let lastLamp = -99, plaque = 0;
          for (let i = 1; i + 1 < Q.length; i++) {
            const q = Q[i];
            for (const sd of [-1, 1]) {
              const ox = q.nx * sd, oz = q.nz * sd, wx = q.x + ox * (edge + .05), wz = q.z + oz * (edge + .05);   // the sidewalk's back edge
              const wall = wallAt(wx + ox * .5, wz + oz * .5);
              const top = standY(q.x + ox * (edge - .4), q.z + oz * (edge - .4));
              // a lantern every ~22 m, sides alternating (the old town; the boulevard has its standards)
              if (ln.old && wall && i - lastLamp >= 4 && (i % 2 === (sd > 0 ? 0 : 1))) { lamp(wx, top + 4.1, wz, -ox, -oz); lastLamp = i; }
              // the street's name on the first and last walls along it
              if (wall && plaque < 2 && (i <= 3 || i >= Q.length - 4) && STREET_CELL[ln.name] != null) {
                const tx = q.tx, tz = q.tz, y = top + 3.0;
                print(V(wx - ox * .03 - tx * .45, y, wz - oz * .03 - tz * .45), V(wx - ox * .03 + tx * .45, y, wz - oz * .03 + tz * .45), V(wx - ox * .03 + tx * .45, y + .24, wz - oz * .03 + tz * .45), V(wx - ox * .03 - tx * .45, y + .24, wz - oz * .03 - tz * .45), STREET_CELL[ln.name]);
                plaque++;
              }
              // a retaining wall at the sidewalk's back where there's no house and the knoll stands over it (or falls away)
              if (!wall && ln.walk && (ln.old || ln.name === 'Rue Basse')) {
                const g = H(wx + ox * 1.2, wz + oz * 1.2), q2 = Q[i + 1], wx2 = q2.x + q2.nx * sd * (edge + .05), wz2 = q2.z + q2.nz * sd * (edge + .05), top2 = standY(q2.x + q2.nx * sd * (edge - .4), q2.z + q2.nz * sd * (edge - .4));
                if (wallAt(wx2 + ox * .5, wz2 + oz * .5)) continue;
                setTrim(S, 'ashlar'); S.color(new THREE.Color('#9a9386').offsetHSL(0, 0, (hash(i * 2.1 + sd) - .5) * .05));
                const g2 = H(wx2 + q2.nx * sd * 1.2, wz2 + q2.nz * sd * 1.2);
                if (g > top + .5 && g2 > top2 + .5) {   // (only where the bank stands over the sidewalk at both ends)
                  const y0 = Math.max(top + .6, g + .3), y1 = Math.max(top2 + .6, g2 + .3);   // (each end at its own bank: the next stretch starts where this one ends)
                  face(V(wx, top - .1, wz), V(wx2, top2 - .1, wz2), V(wx2, y1, wz2), V(wx, y0, wz), -ox, 0, -oz);
                  S.color('#a39c8f'); face(V(wx, y0, wz), V(wx2, y1, wz2), V(wx2 + ox * .45, y1, wz2 + oz * .45), V(wx + ox * .45, y0, wz + oz * .45), 0, 1, 0);   // its coping
                }
                setTrim(S, null);
              }
            }
          }
        }
        // laundry: a line between the walls across the lane, shirts and sheets pegged on it
        const CL = ['#f4f1ea', '#9fb7d6', '#d9a5a0', '#f2e3b3', '#ffffff', '#8aa68f'];
        for (const [k, ld] of (l.laundry || []).entries()) {
          const c = P(ld.p), d = D(ld.dir), n = { x: -d.z, z: d.x }, y0 = H(c.x, c.z) + 5.4;
          const ends = [];
          for (const sd of [-1, 1]) { let o = 4; for (; o < 10; o += .5) if (wallAt(c.x + n.x * sd * o, c.z + n.z * sd * o)) break; ends.push(V(c.x + n.x * sd * o, y0 + (k % 2) * .4, c.z + n.z * sd * o)); }
          const [A, B] = ends, len = A.distanceTo(B), pt = (t) => A.clone().lerp(B, t).setY(A.y + (B.y - A.y) * t - .45 * 4 * t * (1 - t));
          S.color('#d8d2c4'); for (let i = 0; i < 6; i++) S.beam(pt(i / 6), pt((i + 1) / 6), .015, .015);
          for (let t = .12; t < .9; t += .9 / Math.max(3, len)) {
            const a = pt(t), b = pt(Math.min(.95, t + .45 / len)), h = .55 + hash(t * 31 + k) * .5;
            // ([cdb polish, 11 Dec] review item 36, "blank rectangles": shapes — a sheet with a band at its hem, a shirt with
            //  sleeves, trousers in two legs — each quad both faces)
            const q2 = (u0, u1, y0, y1) => { const A0 = a.clone().lerp(b, u0), A1 = a.clone().lerp(b, u1); const P0 = V(A0.x, A0.y - y0, A0.z), P1 = V(A1.x, A1.y - y0, A1.z), P2 = V(A1.x, A1.y - y1, A1.z), P3 = V(A0.x, A0.y - y1, A0.z); face(P0, P1, P2, P3, d.x, 0, d.z); face(P0, P1, P2, P3, -d.x, 0, -d.z); };
            const kind = Math.floor(hash(t * 23 + k) * 3), ci = Math.floor(hash(t * 17 + k) * CL.length);
            S.color(CL[ci]);
            if (kind === 0) { q2(0, 1, 0, h - .1); S.color(CL[(ci + 3) % CL.length]); q2(0, 1, h - .1, h); }
            else if (kind === 1) { q2(.15, .85, 0, h * .8); q2(0, .15, 0, .22); q2(.85, 1, 0, .22); }
            else { q2(.1, .9, 0, .14); q2(.1, .45, .14, h); q2(.55, .9, .14, h); }
          }
        }
      });

      // ---- the square: its pollarded planes, a café's terrace, bollards round its edge; café terraces on the boulevard
      counted('square', () => {
        (l.trees || []).forEach((t, k) => { const q = P(t); if (!pieceNear(q.x, q.z, 3) && !wallAt(q.x, q.z, 2) && wayD(q.x, q.z, 4) > 3) tree(q.x, q.z, 1.7 + hash(k) * .3, k + 5); });
        const set = kit('kb_os_west_beerset'), para = kit('kb_os_ends_parasol');
        const table = (q, yaw, k) => {
          const g = standY(q.x, q.z);
          if (set) appendKit(S, set, placeAt(q.x, g, q.z, yaw, .85)); if (para && k % 2 === 0) appendKit(S, para, placeAt(q.x, g, q.z, yaw, .9));
          if (life) for (const sd of [-1, 1]) if (hash(k * 5.3 + sd) < .55) life.push({ x: q.x + Math.sin(yaw) * sd * .55, z: q.z + Math.cos(yaw) * sd * .55, y: g + .45, yaw: Math.atan2(-Math.sin(yaw) * sd, -Math.cos(yaw) * sd), kind: 'sit' });
        };
        (l.cafe || []).forEach((c, k) => { const q = P(c.p); if (!pieceNear(q.x, q.z, 1.5)) table(q, Math.atan2(D(c.x).x, D(c.x).z) + Math.PI / 2, k); });
        (l.terraces || []).forEach((c, k) => { const q = P(c.p); if (!wallAt(q.x, q.z, .6) && wayD(q.x, q.z, 2) > .6) table(q, Math.atan2(D(c.x).x, D(c.x).z), k); });
        // ([cdb polish, 11 Dec] review item 32, "bollards black pills": granite bornes — a squared stone post, a domed top, a
        //  ring cut under it)
        for (const b of l.bollards || []) { const q = P(b); if (pieceNear(q.x, q.z, .3)) continue; const g = H(q.x, q.z), tn = hash(b[0] * 977 + b[1] * 331);
          S.color(tn < .5 ? '#9a958a' : '#8a867d'); S.box(q.x, g - .05, q.z, .3, .78, .3, tn * 3); S.color('#7b776f'); S.box(q.x, g + .62, q.z, .32, .05, .32, tn * 3); S.color(tn < .5 ? '#a39e93' : '#938f86'); S.cylinder(q.x, g + .73, q.z, .16, .1, 8, .04); }
        // people on the square: chatting by the fountain and the stalls, standing in the market
        // ([cdb polish, 11 Dec] review item 34, "empty streets next to a full crowd": townsfolk on the sidewalks of the
        //  boulevard, Rue des Halles and Rue Basse — standing at a door, chatting in twos, on the phone — every ~14 m, a side each)
        if (life) {
          const STREETS = new Set(['Boulevard de la Brume', 'Rue des Halles', 'Rue Basse', 'Rue du Faubourg', 'Rue Haute', 'Quai des Lanternes']), KINDS = ['stand', 'chat', 'stand', 'phone', 'chat'];
          let nLife = 0;
          for (const e of L.edges || []) {
            if (!STREETS.has(e.name)) continue;
            const hw = (L.wOf ? L.wOf(e) : 7) / 2, walk = e._walk || walks[e.name] || 0; if (!walk) continue;
            let acc = 0;
            for (let i = 1; i + 1 < e.x.length; i++) {
              acc += Math.hypot(e.x[i] - e.x[i - 1], e.z[i] - e.z[i - 1]); if (acc < 14) continue; acc = 0;
              const dx = e.x[i + 1] - e.x[i - 1], dz = e.z[i + 1] - e.z[i - 1], l2 = Math.hypot(dx, dz) || 1, nx = -dz / l2, nz = dx / l2, sd = hash(i * 1.7 + e.x[0]) < .5 ? -1 : 1;
              if (hash(i * 3.3 + e.z[0]) > .7) continue;
              const o = hw + walk * (.45 + .3 * hash(i * 9.1)), x = e.x[i] + nx * sd * o, z = e.z[i] + nz * sd * o;
              if (host.buildingNear?.(x, z, .5)) continue;
              const y = standY(x, z); if (standY.on !== 'walk') continue;
              const kind = KINDS[Math.floor(hash(i * 5.7 + sd) * KINDS.length)], yaw = Math.atan2(-nx * sd, -nz * sd) + (hash(i * 2.9) - .5) * 1.6;
              life.push({ x, z, y, yaw, kind }); nLife++;
              if (kind === 'chat') life.push({ x: x + Math.sin(yaw) * .9, z: z + Math.cos(yaw) * .9, y, yaw: yaw + Math.PI, kind: 'chat' });
            }
          }
        }
        if (life && l.stalls) for (const [k, st] of l.stalls.entries()) { const q = P(st.p), f = D(st.face); for (const u of [-1.2, 1.3]) life.push({ x: q.x + f.x * 2.4 + f.z * u, z: q.z + f.z * 2.4 - f.x * u, y: H(q.x, q.z), yaw: Math.atan2(-f.x, -f.z), kind: k % 3 ? 'stand' : 'chat' }); }
      });

      // ---- [7 Dec] the fans' spray paint (user: "add item to cycling decor: logos or slogans spray painted on the
      // ground"): words and symbols up the Côte and on the last 400 m of the boulevard, their foot toward the riders
      counted('paint', () => {
        const fin = l.finish ? P(l.finish.p) : null, fd = l.finish ? D(l.finish.dir) : null;
        for (const ln of l.lanes || []) {
          const climb = ln.name === 'Côte de la Ville-Close', straight = ln.name === 'Boulevard de la Brume';
          if (!climb && !straight) continue;
          const Q = line(ln.pts.map(P));
          for (let i = 2; i + 2 < Q.length; i += climb ? 2 : 3) {   // (the Côte every ~10 m: its 335 m are the fans' wall)
            const q = Q[i];
            if (straight) { const to = fin ? (fin.x - q.x) * fd.x + (fin.z - q.z) * fd.z : -1; if (to < 15 || to > 420) continue; }   // (before the line, not on it)
            if (rand() > (climb ? .75 : .45)) continue;
            const off = (rand() - .5) * ln.half * .9, c = { x: q.x + q.nx * off, z: q.z + q.nz * off };
            const y = standY(c.x, c.z); if (standY.on !== 'road') continue;
            RP.place(Pn, { x: c.x, y, z: c.z }, { x: q.tx, z: q.tz }, RP.pick(rand), climb ? { w: 2.8, h: 5.6, lift: .13 } : { w: 3.6, h: 7, lift: .13 });   // (standY: the way's line + .03; its surface ROAD_LIFT .12 over the line)
          }
        }
      });

      // ---- the ramparts as a walk: an inner parapet along the wall-walk, arrow slits, a battered plinth outside
      counted('rampartWalk', () => {
        setTrim(S, 'ashlar');
        for (const [a0, b0] of l.walls) {
          const a = P(a0), b = P(b0), len = Math.hypot(b.x - a.x, b.z - a.z), n = Math.max(1, Math.ceil(len / 3)), ux = (b.x - a.x) / len, uz = (b.z - a.z) / len, nx = -uz, nz = ux;
          for (let k = 0; k < n; k++) {
            const p = { x: a.x + (b.x - a.x) * k / n, z: a.z + (b.z - a.z) * k / n }, q = { x: a.x + (b.x - a.x) * (k + 1) / n, z: a.z + (b.z - a.z) * (k + 1) / n }, gp = H(p.x, p.z), gq = H(q.x, q.z);
            // (which side is the town: the side the wall's ring centre is on — the old town's houses)
            const inSd = wallAt(p.x + nx * 4, p.z + nz * 4, 2) ? 1 : -1;
            S.color('#a49d90'); S.beam(V(p.x + nx * inSd * .75, gp + 7.6, p.z + nz * inSd * .75), V(q.x + nx * inSd * .75, gq + 7.6, q.z + nz * inSd * .75), .3, .55);
            S.color('#908a7e'); S.beam(V(p.x - nx * inSd * .2, gp - .5, p.z - nz * inSd * .2), V(q.x - nx * inSd * .2, gq - .5, q.z - nz * inSd * .2), 2.5, 2.2);   // the batter at its foot
            if (k % 2 === 1) { const m = { x: (p.x + q.x) / 2 - nx * inSd * .92, z: (p.z + q.z) / 2 - nz * inSd * .92 }; S.color('#2a2723'); S.box(m.x, (gp + gq) / 2 + 4.2, m.z, .16, 1.1, .06, Math.atan2(ux, uz)); }
          }
        }
        setTrim(S, null);
      });
    },
  };

  return {
    models,
    tris,
    finish() {
      host.lvTownStats = tris;   // (QC: triangles per part of the town)
      if (!spec) return;
      const tex = T.count ? signAtlas() : null;
      if (tex && T.count) {
        const m = new THREE.Mesh(host.own(T.geometry()), host.own(litMaterial({ map: host.own(tex) })));
        m.name = 'Kerbrume signs'; own.push(m); tris.signs = T.i.length / 3;
      }
      if (Dc.count) {
        const m = new THREE.Mesh(host.own(Dc.geometry()), host.own(litMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }, 'paint')));
        m.name = 'Kerbrume finish line'; own.push(m);
      }
      if (Pn.count) {
        const m = new THREE.Mesh(host.own(Pn.geometry()), host.own(RP.material()));
        host.own(RP.texture()); m.name = 'Kerbrume road paint'; own.push(m); tris.paint = Pn.i.length / 3;
      }
      for (const m of own) host.group.add(m);
      if (crowd.length) {
        import('../../life/figures/people.js').then(({ staticCrowdMesh, figureMaterial, randomLook, CLIP, clipRate }) => {
          const rand = randomSequence(733);
          // ([cdb polish, 11 Dec] review item 35, "nearly all both arms raised in the same pose; some overlap": a mixed crowd —
          //  a quarter cheering, the rest clapping, waving, watching, looking down the road, taking a photo — and no two
          //  closer than 0.55 m)
          const POSES = [CLIP.cheer, CLIP.clap, CLIP.wave, CLIP.idle, CLIP.idle, CLIP.look ?? CLIP.idle, CLIP.photo ?? CLIP.idle, CLIP.clap].filter((c) => c != null);
          const kept = [], cellOf = (p) => `${Math.floor(p.x / .55)},${Math.floor(p.z / .55)}`, used = new Set();
          for (const p of crowd) { const k = cellOf(p); if (used.has(k)) continue; used.add(k); kept.push(p); }
          const list = kept.map((p) => { const clip = POSES[Math.floor(rand() * POSES.length)]; const look = randomLook(rand, { kids: .15, jackets: .2 }); return { look, ...p, yaw: p.yaw + (rand() - .5) * .5, clip, phase: rand(), rate: clipRate(clip) * (.8 + rand() * .4) }; });
          // ([perf pass, 8 Dec] as the Pic's and Braise's: in 200 m pieces, the 'lo' figures near, the 'far' ones (~64
          //  triangles) to 1.6 km, none beyond — the whole crowd at 'lo' had been 1.1 M triangles wherever it was in view)
          const mat = host.own(figureMaterial(host.uniforms?.uTime || { value: 0 })), pieces = new Map();
          for (const p of list) { const k = `${Math.floor(p.x / CROWD_PIECE_M)},${Math.floor(p.z / CROWD_PIECE_M)}`; (pieces.get(k) || pieces.set(k, []).get(k)).push(p); }
          for (const people of pieces.values()) {
            const near = staticCrowdMesh(people, mat, 'Kerbrume crowd'), far = staticCrowdMesh(people, mat, 'Kerbrume crowd (far)', 'far');
            for (const m of [near, far]) { host.own(m.geometry); host.group.add(m); }
            const c = near.boundingSphere.center;
            (host.distanceLods ||= []).push({ x: c.x, z: c.z, r: near.boundingSphere.radius, bands: [[near, 0, CROWD_LO_M], [far, CROWD_LO_M, CROWD_FAR_M]] });
          }
          tris.crowd = list.length;
        }).catch((err) => console.warn(`Kerbrume crowd: ${err.message}`));
      }
    },
  };
}
