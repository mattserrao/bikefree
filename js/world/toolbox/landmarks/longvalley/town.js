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

// the sign atlas: 2 columns × 8 rows of 512 × 128 cells (fictional names only)
const CELLS = [
  ['ARRIVÉE · KERBRUME', '#c8102e', '#ffffff'], ['500 m', '#ffffff', '#1b2a4a'], ['300 m', '#ffffff', '#1b2a4a'], ['200 m', '#ffffff', '#1b2a4a'],
  ['100 m', '#ffffff', '#1b2a4a'], ['CIDRE DE LA BRUME', '#f2c12e', '#2b2b2b'], ['MOULIN DE LA BRUME', '#1b2a4a', '#ffffff'], ['PORT LANTERN', '#007a3d', '#ffffff'],
  ['CRÊPERIE KERBRUME', '#ffffff', '#c8102e'], ['VÉLO-CLUB KERBRUME', '#c8102e', '#ffffff'], ['GRAND PRIX DE KERBRUME', '#1b2a4a', '#f2c12e'], ['1 KM', '#c8102e', '#ffffff'],
];
const SKIRTS = [5, 6, 7, 8, 9];
const cellUV = (k) => { const c = k % 2, r = Math.floor(k / 2); return [c * .5, 1 - (r + 1) / 8, c * .5 + .5, 1 - r / 8]; };   // u0, v0, u1, v1 (flipY)

function signAtlas() {
  const W = 1024, Hh = 1024;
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
  const counted = (name, f) => { const t0 = S.i.length; f(); tris[name] = (tris[name] || 0) + (S.i.length - t0) / 3; };
  const T = new MeshBuilder();    // the signs' printed faces (uv into the atlas)
  const Dc = new MeshBuilder();   // the line on the road (a decal)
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
          crowd.push({ x, y: g, z, yaw: Math.atan2(nx, nz) + (rand() - .5) * .7 });   // (the figures kit's yaw, as the coast's crowd: toward the way)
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
          for (const sd of [-1, 1]) { const x = q.x + nn.x * sd * hh, z = q.z + nn.z * sd * hh, g0 = standY(x, z); S.box(x, g0 - .05, z, .6, g + 7 - g0 + .05, .6, Math.atan2(dd.x, dd.z)); }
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
            if (!host.buildingNear?.(q.x, q.z, 0)) { const g0 = standY(q.x, q.z); S.color('#5d4a36'); S.cylinder(q.x, g0 - .05, q.z, .07, y0 + 6.9 - g0 + .05, 6, .05); }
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
      for (const m of own) host.group.add(m);
      if (crowd.length) {
        import('../../life/figures/people.js').then(({ staticCrowdMesh, figureMaterial, randomLook, CLIP, clipRate }) => {
          const rand = randomSequence(733);
          const list = crowd.map((p) => { const clip = [CLIP.cheer, CLIP.clap, CLIP.wave, CLIP.idle, CLIP.cheer][Math.floor(rand() * 5)]; return { look: randomLook(rand, { kids: .15, jackets: .2 }), ...p, clip, phase: rand(), rate: clipRate(clip) }; });
          const m = staticCrowdMesh(list, host.own(figureMaterial(host.uniforms?.uTime || { value: 0 })), 'Kerbrume crowd');
          host.own(m.geometry); host.group.add(m); tris.crowd = list.length;
        }).catch((err) => console.warn(`Kerbrume crowd: ${err.message}`));
      }
    },
  };
}
