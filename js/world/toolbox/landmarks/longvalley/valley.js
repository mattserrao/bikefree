// Long Valley — the valley area's landmarks (see index.js), placed by tools/longvalley/placements/valley.py:
//
//   lv_aqueduct    Aqueduc de la Gorge: nine segmental granite arches over la Brume's ravine carrying the canal's
//                  trough (its water meets the canal's ribbons at either end) beside the ridden towpath (the world
//                  draws the towpath's deck; this wraps it in masonry with parapets)
//   lv_locks       the four locks: stone chambers in the canal, mitre gates with balance beams, two chambers full and two emptied, and
//                  a leak spilling over the lower gates to the pound below; the keeper's cottage at Écluse 2
//   lv_tunnel      Tunnel du Chemin de Fer (1887): both portals, the brick lining, lanterns, the road in shade, and the
//                  hill over the bore (the world cuts the ground under every road: the lid puts the hill back)
//   lv_orchards    apple orchards in rows on the valley floor along the Route des Vergers
//   lv_village     Pommeraye: bunting over the cobbled climb, the fountain-trough, the wayside cross
//   lv_barge       a péniche plying the pound between Écluses 2 and 3 (tick); lv_liftbridge over the harbour basin
//   lv_lake        Lac des Brumes: the jetty, the boathouse, reeds, the morning mist over the water (tick)
//
// Static geometry goes into the landmarks' solid builder (ctx.S, one draw) — the Blender kit's pieces with appendKit
// (models/longvalley/valley.json: tools/blender/longvalley/valley.py) and swept parts that follow the ground and the
// ways; every height is read at runtime (L.heightAt, the graph's own deck samples). Own meshes: the water (the canal's
// still-water material), the tunnel's shade, the barge, the lake's water (only if the map has no pool there) and mist.
import * as THREE from '../../../../../vendor/three.js';
import { appendKit, placeAt } from '../../city/kit-loader.js';
import { MeshBuilder } from '../../core/mesh-builder.js';
import { V, faceOut, QC_HOOK } from '../../city/hero-geom.js';
import { canalWaterMaterial, canalAt } from '../cny-landmarks.js';
import { setTrim } from '../../materials/lv-trim.js';   // [4 Dec] the trim sheet: each piece's cell (ashlar, timber, sootbrick…) and the waterline where it meets water

const GRANITE = '#9a958c', GRANITE2 = '#86827a', COPING = '#b7b1a4', LIME = '#e8e1d2';
const hsh = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const sstep = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** placeAt's yaw that runs a kit's +X along (dx, dz). */
const yawOf = (dx, dz) => Math.atan2(-dz, dx);

export function valleyModels(ctx) {
  const { S, glows, local, L, host } = ctx;
  const W = new MeshBuilder();   // the canal's water in the trough and the locks (canalWaterMaterial)
  const tris = {};               // triangles per landmark (QC: host.lvValleyStats)
  const own = [];                // meshes for finish()
  const tickers = [];
  let nightV = 0;
  const poolMat = host.own(new THREE.MeshBasicMaterial({ vertexColors: true, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false, polygonOffset: true, polygonOffsetFactor: -3 }));   // ([4 Dec] the tunnel lanterns' floor pools)
  const H = (x, z) => L.heightAt(x, z);
  const kit = (name, x, y, z, yaw = 0, scale = 1, tint = null) => appendKit(S, host.kits?.get(name), placeAt(x, y, z, yaw, scale), tint);
  const count = (label, f) => { const s0 = S.i.length, w0 = W.i.length; f(); tris[label] = (tris[label] || 0) + (S.i.length - s0 + W.i.length - w0) / 3; };
  const keep = (x, z, r) => host.addKeepOut?.(x, z, r);
  const offWay = (x, z, r) => (L.wayDist ? L.wayDist(x, z, r + 2) >= r : true);

  /** A polyline [{x, z, y?}] resampled every `step` m: stations {x, z, y, tx, tz, nx, nz, s} (n: right of travel). */
  const stations = (P, step = 2) => {
    const out = [];
    let s = 0;
    for (let i = 0; i + 1 < P.length; i++) {
      const a = P[i], b = P[i + 1], d = Math.hypot(b.x - a.x, b.z - a.z), n = Math.max(1, Math.ceil(d / step));
      for (let k = 0; k < n; k++) { const f = k / n; out.push({ x: a.x + (b.x - a.x) * f, z: a.z + (b.z - a.z) * f, y: a.y != null ? a.y + (b.y - a.y) * f : null, s: s + d * f }); }
      s += d;
    }
    const e = P[P.length - 1]; out.push({ x: e.x, z: e.z, y: e.y ?? null, s });
    for (let i = 0; i < out.length; i++) {
      const a = out[Math.max(0, i - 1)], b = out[Math.min(out.length - 1, i + 1)], d = Math.hypot(b.x - a.x, b.z - a.z) || 1;
      out[i].tx = (b.x - a.x) / d; out[i].tz = (b.z - a.z) / d; out[i].nx = -out[i].tz; out[i].nz = out[i].tx;
    }
    return out;
  };
  /** The station at arc length s (linear between neighbours). */
  const at = (St, s) => {
    let lo = 0, hi = St.length - 1;
    if (s <= St[0].s) return St[0]; if (s >= St[hi].s) return St[hi];
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (St[m].s <= s) lo = m; else hi = m; }
    const a = St[lo], b = St[hi], f = (s - a.s) / ((b.s - a.s) || 1);
    return { x: a.x + (b.x - a.x) * f, z: a.z + (b.z - a.z) * f, y: a.y != null ? a.y + (b.y - a.y) * f : null, r: a.r != null ? a.r + (b.r - a.r) * f : undefined, s, tx: a.tx, tz: a.tz, nx: a.nx, nz: a.nz };
  };
  const off = (p, o) => ({ x: p.x + p.nx * o, z: p.z + p.nz * o });
  const P3 = (p, o, y) => V(p.x + p.nx * o, y, p.z + p.nz * o);
  /** Project (x, z) onto stations: arc length s and the offset o. */
  const project = (St, x, z) => {
    let best = null;
    for (let i = 0; i + 1 < St.length; i++) {
      const a = St[i], b = St[i + 1], dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz || 1, t = Math.max(0, Math.min(1, ((x - a.x) * dx + (z - a.z) * dz) / l2));
      const d = Math.hypot(a.x + dx * t - x, a.z + dz * t - z);
      if (!best || d < best.d) best = { d, s: a.s + (b.s - a.s) * t, o: (x - a.x) * a.nx + (z - a.z) * a.nz };
    }
    return best;
  };
  /** The graph's deck run (a bridge or tunnel span: e.bridges) nearest (x, z): { e, a, b } (sample indices). */
  const deckRun = (x, z, r) => {
    const d = L.deckNear?.(x, z, r);
    if (!d) return null;
    const e = d.e;
    let bi = 0, bd = Infinity; for (let i = 0; i < e.x.length; i++) { const q = Math.hypot(e.x[i] - d.x, e.z[i] - d.z); if (q < bd) { bd = q; bi = i; } }
    for (const [a, b] of e.bridges || []) if (bi >= a && bi <= b) return { e, a, b };
    return null;
  };
  const edgePts = (e, i0, i1) => { const P = []; for (let i = Math.max(0, i0); i <= Math.min(e.x.length - 1, i1); i++) P.push({ x: e.x[i], z: e.z[i], y: e.ele[i] }); return P; };
  /** The canal ribbon's level at a point of its line (as cny-landmarks.js canal() sets it: the ground over its width). */
  const ribbonY = (p, hw = 7.5) => { const c = canalAt(p.x, p.z, 3); return c && !c.creek ? c.y : ribbonGround(p, hw); };   // ([2 Dec] the canal's own level where it is built: its pounds)
  const ribbonGround = (p, hw = 7.5) => Math.max(H(p.x, p.z), H(p.x + p.nx * hw, p.z + p.nz * hw), H(p.x - p.nx * hw, p.z - p.nz * hw)) + .12;
  /** A quad along the stations at offsets o0 → o1, at heights y0 (at a) and y1 (at b), facing `want`. */
  const strip = (B, a, b, o0, o1, ya, yb, want) => faceOut(B, [P3(a, o0, ya), P3(b, o0, yb), P3(b, o1, yb), P3(a, o1, ya)], want);
  const wall = (B, a, b, o, y0a, y1a, y0b, y1b, sd) => faceOut(B, [P3(a, o, y0a), P3(b, o, y0b), P3(b, o, y1b), P3(a, o, y1a)], V(a.nx * sd, 0, a.nz * sd));
  const UP = V(0, 1, 0), DOWN = V(0, -1, 0);

  const models = {
    // ------------------------------------------------------------------ Aqueduc de la Gorge
    lv_aqueduct(l) { count('lv_aqueduct', () => {
      const c = local(l.center[0], l.center[1]);
      const run = deckRun(c.x, c.z, 260);
      if (!run) throw new Error('aqueduct: no towpath deck near');
      const St = stations(edgePts(run.e, run.a - 6, run.b + 6), 2);
      const sD0 = project(St, run.e.x[run.a], run.e.z[run.a]).s, sD1 = project(St, run.e.x[run.b], run.e.z[run.b]).s;
      const ends = l.ribbonEnds.map(([a, o]) => local(a, o)).map((q) => ({ q, pr: project(St, q.x, q.z) }));
      const sA = Math.min(...ends.map((e) => e.pr.s)) - .5, sB = Math.max(...ends.map((e) => e.pr.s)) + .5;
      const CO = 12;   // the canal's centre: right of the towpath
      // the ribbons' levels where they end (each end's own), the trough's between them, kept just under the towpath
      const yE = ends.map(({ q, pr }) => { const p = at(St, pr.s); return { s: pr.s, y: ribbonY({ x: q.x, z: q.z, nx: p.nx, nz: p.nz }) }; }).sort((a, b) => a.s - b.s);
      const yTmin = Math.min(...St.filter((p) => p.s >= sD0 && p.s <= sD1).map((p) => p.y));
      const yW = Math.max(yTmin - 1.6, Math.min(yTmin - .55, (yE[0].y + yE[1].y) / 2));
      const waterAt = (s) => { const f0 = sstep(yE[0].s + 18, yE[0].s, s), f1 = sstep(yE[1].s - 18, yE[1].s, s); return yW + (yE[0].y - yW) * f0 + (yE[1].y - yW) * f1; };
      const gAt = (p) => Math.min(H(off(p, -4.9).x, off(p, -4.9).z), H(off(p, 6).x, off(p, 6).z), H(off(p, 18).x, off(p, 18).z));
      // the arcade: nine spans and eight piers between two abutments, over the deck run
      // (the arcade stands where the ravine is deep — the ground more than 8 m under the deck — the rest of the run
      //  on solid abutment walls into the banks)
      let lowA = Infinity, lowB = -Infinity;
      for (const p of St) if (p.s > sD0 && p.s < sD1 && gAt(p) < p.y - 8) { lowA = Math.min(lowA, p.s); lowB = Math.max(lowB, p.s); }
      if (!(lowB - lowA > 60)) { lowA = sD0 + 5; lowB = sD1 - 5; }
      const nA = l.arches || 9, a0 = Math.max(sD0 + 5, lowA - 8), a1 = Math.min(sD1 - 5, lowB + 8), pw = Math.max(3, (a1 - a0) * .035), span = (a1 - a0 - (nA - 1) * pw) / nA;
      const bays = [];
      for (let k = 0; k < nA; k++) {
        const s0 = a0 + k * (span + pw), s1 = s0 + span, half = span / 2, sc = s0 + half;
        let yT = Infinity; for (let s = s0; s <= s1; s += 2) yT = Math.min(yT, at(St, s).y);
        const gRef = (gAt(at(St, s0)) + gAt(at(St, s1))) / 2;
        const yC = yT - 3.2, rise = Math.max(3, Math.min(half, yC - (gRef + 3)));
        const rr = (half * half + rise * rise) / (2 * rise);
        bays.push({ s0, s1, sc, half, yC, rise, rr, cy: yC - rr, spring: yC - rise });
      }
      const archY = (b, s) => { const u = s - b.sc; return b.cy + Math.sqrt(Math.max(0, b.rr * b.rr - u * u)); };
      // the soffit's line: [s, y] with a repeated s where it steps (a pier's side)
      const prof = [];
      const seg = (s0, s1, f, step = 2.5) => { const n = Math.max(1, Math.ceil((s1 - s0) / step)); for (let k = 0; k <= n; k++) { const s = s0 + (s1 - s0) * k / n; prof.push([s, f(s)]); } };
      const solid = (s) => gAt(at(St, s)) - 1.5;
      seg(sA, a0, solid);
      bays.forEach((b, k) => { seg(b.s0, b.s1, (s) => Math.max(archY(b, s), solid(s)), 1.6); if (k < nA - 1) seg(b.s1, b.s1 + pw, solid); });
      seg(a1, sB, solid);
      const topN = (p) => p.y + 1.0, topS = (s) => Math.max(waterAt(s), yW) + .7;
      // the body: the north and south faces, the soffit, the piers' sides
      setTrim(S, 'ashlar');
      for (let i = 0; i + 1 < prof.length; i++) {
        const [s0, y0] = prof[i], [s1, y1] = prof[i + 1], p = at(St, s0), q = at(St, s1);
        if (Math.abs(s1 - s0) < 1e-4) {
          if (Math.abs(y1 - y0) < .01) continue;
          S.color(GRANITE2);
          const want = V(p.tx, 0, p.tz).multiplyScalar(y1 > y0 ? 1 : -1), lo = Math.min(y0, y1), hi = Math.max(y0, y1);
          faceOut(S, [P3(p, -4.9, lo), P3(p, 18, lo), P3(p, 18, hi), P3(p, -4.9, hi)], want);
          continue;
        }
        const tone = (hsh(Math.floor(s0 / 3.1)) - .5) * .06, col = new THREE.Color(GRANITE).offsetHSL(0, 0, tone);
        S.color(col); wall(S, p, q, -4.9, y0, topN(p), y1, topN(q), -1);
        S.color(col); wall(S, p, q, 18, y0, topS(s0), y1, topS(s1), 1);
        S.color(new THREE.Color('#77736b').offsetHSL(0, 0, tone)); strip(S, p, q, -4.9, 18, y0, y1, DOWN);
      }
      // the ends: the body's end faces round the trough's mouth (the canal's ribbon runs on from it)
      for (const [s, sg] of [[sA, -1], [sB, 1]]) {
        const p = at(St, s), y0 = solid(s), want = V(p.tx * sg, 0, p.tz * sg);
        S.color(GRANITE2);
        faceOut(S, [P3(p, -4.9, y0), P3(p, 7.5, y0), P3(p, 7.5, p.y), P3(p, -4.9, p.y)], want);
        faceOut(S, [P3(p, -4.9, p.y), P3(p, -4.2, p.y), P3(p, -4.2, topN(p)), P3(p, -4.9, topN(p))], want);
        faceOut(S, [P3(p, 4.2, p.y), P3(p, 4.9, p.y), P3(p, 4.9, p.y + .95), P3(p, 4.2, p.y + .95)], want);
        faceOut(S, [P3(p, 16.5, y0), P3(p, 18, y0), P3(p, 18, topS(s)), P3(p, 16.5, topS(s))], want);
        faceOut(S, [P3(p, 7.5, y0), P3(p, 16.5, y0), P3(p, 16.5, waterAt(s) - 1.6), P3(p, 7.5, waterAt(s) - 1.6)], want);
        S.color('#a8a397'); S.box(off(p, -4.55).x, p.y - .1, off(p, -4.55).z, 1.1, 1.45, 1.1, Math.atan2(p.tx, p.tz));   // (end pillars)
        S.box(off(p, 4.55).x, p.y - .1, off(p, 4.55).z, 1.0, 1.3, 1.0, Math.atan2(p.tx, p.tz));
      }
      // the top: the parapets, the towpath's bed (under the world's deck), the berm, the trough and its water
      const top = St.filter((p) => p.s > sA && p.s < sB);
      const T = [at(St, sA), ...top, at(St, sB)];
      for (let i = 0; i + 1 < T.length; i++) {
        const p = T[i], q = T[i + 1], wp = waterAt(p.s), wq = waterAt(q.s);
        setTrim(S, 'granite'); S.color('#a8a397'); strip(S, p, q, -4.9, -4.2, topN(p), topN(q), UP);
        setTrim(S, 'ashlar'); S.color(GRANITE); wall(S, p, q, -4.2, p.y - .12, topN(p), q.y - .12, topN(q), 1);
        S.color('#8c877d'); strip(S, p, q, -4.2, 4.2, p.y - .12, q.y - .12, UP);
        S.color(GRANITE); wall(S, p, q, 4.2, p.y - .12, p.y + .95, q.y - .12, q.y + .95, -1);
        S.color('#a8a397'); strip(S, p, q, 4.2, 4.9, p.y + .95, q.y + .95, UP);
        S.color(GRANITE2); wall(S, p, q, 4.9, p.y - .06, p.y + .95, q.y - .06, q.y + .95, 1);
        S.color('#b3ad9f'); strip(S, p, q, 4.9, 7.5, p.y - .06, q.y - .06, UP);   // (the berm: dressed slabs)
        setTrim(S, 'ashlar', (wp + wq) / 2); S.color('#6f6a60'); wall(S, p, q, 7.5, wp - 1.6, p.y - .06, wq - 1.6, q.y - .06, 1);
        S.color('#6f6a60'); wall(S, p, q, 16.5, wp - 1.6, topS(p.s), wq - 1.6, topS(q.s), -1);
        setTrim(S, 'granite'); S.color(COPING); strip(S, p, q, 16.5, 18.15, topS(p.s), topS(q.s), UP);
        W.color(['#121c2e', '#142033', '#101827'][i % 3]); strip(W, p, q, 7.5, 16.5, wp, wq, UP);
        // (green slime and a dark wet band along the trough's walls at the water)
        setTrim(S, null); S.color('#3f4a35'); wall(S, p, q, 7.52, wp - .02, wp + .25, wq - .02, wq + .25, 1); wall(S, p, q, 16.48, wp - .02, wp + .25, wq - .02, wq + .25, -1);
      }
      // the string course under the parapet (north) and under the trough's coping (south), in 8 m beams
      setTrim(S, 'granite');
      for (let s = sA; s < sB - .5; s += 8) {
        const p = at(St, s), q = at(St, Math.min(sB, s + 8));
        S.color(COPING);
        S.beam(P3(p, -5.05, p.y - .85), P3(q, -5.05, q.y - .85), .35, .3);
        S.beam(P3(p, 18.15, topS(s) - 1.1), P3(q, 18.15, topS(Math.min(sB, s + 8)) - 1.1), .35, .3);
        S.beam(P3(p, -4.95, topN(p) + .06), P3(q, -4.95, topN(q) + .06), .2, .12);
      }
      // the voussoirs: a ring of dressed stones round each arch on both faces, alternately granite and limestone
      setTrim(S, 'ashlar');
      for (const b of bays) {
        const n = 26;
        for (let k = 0; k < n; k++) {
          const s0 = b.s0 + (b.s1 - b.s0) * k / n, s1 = b.s0 + (b.s1 - b.s0) * (k + 1) / n;
          const y0 = archY(b, s0), y1 = archY(b, s1);
          if (Math.max(y0, y1) < solid((s0 + s1) / 2) + .2) continue;
          const p = at(St, s0), q = at(St, s1), big = k === n / 2 - 1 || k === n / 2;
          S.color(k % 2 ? '#a39b8a' : '#d2c9b5');
          // ([cdb polish, 11 Dec, bridges review item 8] each voussoir a wedge in the face's plane — intrados to extrados along
          //  the arch's radius — not a beam held level, which went to a thin pale sliver up the arch's sides)
          const D = big ? 1.5 : 1.2, rad = (ss, yy) => { const ux = ss - b.sc, uy = yy - b.cy, ul = Math.hypot(ux, uy) || 1; return [ux / ul, uy / ul]; };
          const [ua, va] = rad(s0, y0), [ub, vb] = rad(s1, y1);
          const pa2 = at(St, s0 + ua * D), pb2 = at(St, s1 + ub * D);
          for (const [o, sd] of [[-4.9, -1], [18, 1]]) {
            const oo = o + sd * .12, A = P3(p, oo, y0), B = P3(q, oo, y1), C = P3(pb2, oo, y1 + vb * D), E = P3(pa2, oo, y0 + va * D);
            S.quad(A, B, C, E); S.quad(B, A, E, C);
          }
        }
        // the piers' cutwaters (both faces): a diamond prism and its cap, up to the springing
        for (const s of [b.s1 + pw / 2]) {
          if (s > a1) continue;
          const p = at(St, s), g = solid(s), top = b.spring + .4;
          if (top - g < 1) continue;
          for (const o of [-4.9, 18]) {
            const q = off(p, o), yaw = Math.atan2(p.tx, p.tz) + Math.PI / 4;
            S.color(GRANITE2); S.box(q.x, g, q.z, 3.4, top - g, 3.4, yaw);
            S.color(COPING); S.pyramid(q.x, top, q.z, 3.5, 1.6, 3.5, yaw);
          }
        }
        // footings
        const pS = at(St, b.s1 + pw / 2);
        if (b.s1 + pw / 2 < a1) { const g = solid(b.s1 + pw / 2) + 1.5; S.color('#7d786f'); const q = off(pS, 6.55); S.box(q.x, g - 1.4, q.z, pw + 1.2, 1.4, 25, Math.atan2(pS.nx, pS.nz)); }
      }
      // lamps on the parapet (night glows)
      setTrim(S, 'iron');
      for (const f of [.25, .5, .75]) {
        const p = at(St, sD0 + (sD1 - sD0) * f), q = off(p, -4.55);
        S.color('#2b2c2e'); S.cylinder(q.x, topN(p), q.z, .06, 2.6, 6); S.box(q.x, topN(p) + 2.6, q.z, .35, .45, .35);
        glows.push({ x: q.x, y: topN(p) + 2.85, z: q.z, size: 2.6, color: '#ffd9a0' });
      }
      for (let s = sA; s <= sB; s += 12) { const q = off(at(St, s), 7); keep(q.x, q.z, 15); }
      setTrim(S, null);
    }); },

    // ------------------------------------------------------------------ the locks
    lv_locks(l) { count('lv_locks', () => {
      for (const [k, lk] of l.locks.entries()) {
        const St = stations(lk.line.map(([a, o]) => local(a, o)), 1);
        for (const p of St) p.r = ribbonY(p);
        const sEnd = St[St.length - 1].s, mid = sEnd / 2;
        const lo = Math.min(...St.filter((p) => p.s < 10).map((p) => p.r)), hi = Math.max(...St.filter((p) => p.s > sEnd - 10).map((p) => p.r));
        let sa = 0, sb = sEnd;
        for (const p of St) { if (p.r < lo + .25) sa = p.s; }
        for (let i = St.length - 1; i >= 0; i--) if (St[i].r > hi - .25) sb = St[i].s;
        if (sb < sa) [sa, sb] = [mid - 10, mid + 10];
        const sLo = Math.max(6, Math.min(sa, mid - 16) - 3), sHi = Math.min(sEnd - 6, Math.max(sb, mid + 16) + 2);
        let yHi = hi; for (const p of St) if (p.s >= sLo - 1 && p.s <= sHi + 1) yHi = Math.max(yHi, p.r);
        yHi += .25;
        const yLo = Math.min(lo, at(St, sLo - 2).r);
        const yTop = yHi + .9;
        // the locks at work (plan item, 2 Dec): Écluses 1 and 3 full (level with the pound above), 2 and 4 emptied (level
        // with the pound below) — the water steps down through the chambers, and the leak runs down whichever gates hold it
        const full = k % 2 === 0, yW = full ? yHi : yLo + .05;
        // how far the lockside may reach toward the towpath (left: −n): 1.5 m off its edge
        const pm = at(St, mid);
        let oN = 3.6; for (let o = 3.6; o <= 8.2; o += .2) { const q = off(pm, -o); if (!offWay(q.x, q.z, 1.6)) break; oN = o; }
        const oS = 8.2;
        const ext = (s0, s1, f) => St.filter((p) => p.s >= s0 && p.s <= s1).concat([at(St, s1)]).sort((a, b) => a.s - b.s);
        const T = ext(sLo - 3, sHi + 3);
        const bot = Math.min(yLo, lo) - 1.2;
        for (let i = 0; i + 1 < T.length; i++) {
          const p = T[i], q = T[i + 1], inC = p.s >= sLo && q.s <= sHi + .01;
          for (const [o0, o1, sd] of [[-oN, -3, -1], [3, oS, 1]]) {
            const oc = sd < 0 ? o1 : o0, oo = sd < 0 ? o0 : o1;   // (the chamber's face, the outer face)
            setTrim(S, 'granite'); S.color('#a8a397'); strip(S, p, q, o0, o1, yTop, yTop, UP);
            setTrim(S, 'ashlar'); S.color(GRANITE); wall(S, p, q, oo, bot, yTop, bot, yTop, sd);
            setTrim(S, 'ashlar', yW); S.color(GRANITE2); wall(S, p, q, oc, bot, yTop, bot, yTop, -sd);   // (the chamber's face: the algae band and the wet stone at its water's own level)
            setTrim(S, 'granite'); S.color('#d0c9b9'); strip(S, p, q, sd < 0 ? o1 - .6 : o0, sd < 0 ? o1 : o0 + .6, yTop + .02, yTop + .02, UP);   // (the coping)
          }
          if (inC && p.s >= sLo + .6) { W.color(['#121c2e', '#142033', '#101827'][i % 3]); strip(W, p, q, -3, 3, yW, yW, UP); }
          setTrim(S, null);
          if (inC) { S.color('#3f4a35'); wall(S, p, q, -2.98, yW - .05, yW + .3, yW - .05, yW + .3, 1); wall(S, p, q, 2.98, yW - .05, yW + .3, yW - .05, yW + .3, -1); }
          // (an emptied chamber: its walls wet and weeded from the upper pound's level down)
          if (inC && !full) { S.color('#5a5d4f'); wall(S, p, q, -2.97, yW + .3, yHi - .1, yW + .3, yHi - .1, 1); wall(S, p, q, 2.97, yW + .3, yHi - .1, yW + .3, yHi - .1, -1); }
        }
        // the lockside's ends (and the wing walls' faces) up- and downstream
        setTrim(S, 'ashlar');
        for (const [s, sg, yb] of [[sLo - 3, -1, yLo - .4], [sHi + 3, 1, hi - .4]]) {
          const p = at(St, s), want = V(p.tx * sg, 0, p.tz * sg);
          S.color(GRANITE2);
          for (const [o0, o1] of [[-oN, -3], [3, oS]]) faceOut(S, [P3(p, o0, yb), P3(p, o1, yb), P3(p, o1, yTop), P3(p, o0, yTop)], want);
        }
        // the gates: the lower pair (tall, the drop on their downstream face), the upper pair; the mitres upstream (+s)
        setTrim(S, null);
        const gl = at(St, sLo), gu = at(St, sHi), yaw = yawOf(gl.tx, gl.tz);
        // ([2 Dec, QC floating] the lower pair down to the chamber's floor: a lift of up to 10 m — the kit stretched to it)
        { const yB = yLo - 1, sy = Math.max(1, (yTop - .15 - yB) / 5.4), g = host.kits?.get('lv_gate_lo');
          if (g) appendKit(S, g, placeAt(gl.x, yB, gl.z, yaw).multiply(new THREE.Matrix4().makeScale(1, sy, 1))); }
        kit('lv_gate_hi', gu.x, yTop - .15 - 2.8, gu.z, yawOf(gu.tx, gu.tz));
        // the leak: sheets of white water down the lower gates' face, foam on the pound below
        S.color('#e6eeeb');
        const gH = full ? gl : gu, sF = full ? sLo : sHi;   // (the gates holding the head: the lower pair when full, the upper when emptied)
        for (const o of [-1.6, -.4, .5, 1.5]) {
          const a = off(gH, o), b = { x: a.x - gH.tx * .45, z: a.z - gH.tz * .45 }, w = .25 + hsh(k * 5 + o) * .3;
          const A = V(a.x - gH.nx * w, yHi - .3, a.z - gH.nz * w), B = V(a.x + gH.nx * w, yHi - .3, a.z + gH.nz * w);
          faceOut(S, [A, B, V(b.x + gH.nx * w, yLo + .05, b.z + gH.nz * w), V(b.x - gH.nx * w, yLo + .05, b.z - gH.nz * w)], V(-gH.tx, .3, -gH.tz));
        }
        for (let j = 0; j < 3; j++) {
          const a = at(St, sF - .6 - j * 1.6), b = at(St, sF - 2.2 - j * 1.6);
          S.color(['#d9e4e1', '#b8cbc8', '#93aba8'][j]); strip(S, a, b, -2.8 + j * .3, 2.8 - j * .3, yLo + .06, yLo + .06, UP);
        }
        // bollards and a capstan on the lockside
        setTrim(S, 'iron'); S.color('#2b2c2e');
        for (const s of [sLo - 2, sHi + 2, mid]) for (const o of [-(oN - .6), oS - .6]) { const q = off(at(St, s), o); S.cylinder(q.x, yTop, q.z, .18, .55, 8, .22); }
        // the lock keeper's cottage beside Écluse 2 (south of the canal, its balcony to the water)
        if (lk.keeper) {
          const p = at(St, mid + 6), q = off(p, oS + 6.2);
          const corners = [[-5, -4.5], [5, -4.5], [5, 4.5], [-5, 4.5]].map(([a, b]) => H(q.x + p.tx * a + p.nx * b, q.z + p.tz * a + p.nz * b));
          const y = Math.min(...corners) - .25;
          kit('lv_lockhouse', q.x, y, q.z, yawOf(-p.tx, -p.tz));
          keep(q.x, q.z, 9);
          // the yard between the cottage and the lockside: a gravel apron
          setTrim(S, 'gravel'); S.color('#a59b84'); const a = at(St, mid - 2), b = at(St, mid + 14);
          strip(S, a, b, oS, oS + 2.2, yTop - .05, yTop - .05, UP);
          glows.push({ x: q.x - p.nx * 4.4, y: y + 3.4, z: q.z - p.nz * 4.4, size: 1.8, color: '#ffcf8a' });
        }
        for (const s of [sLo - 3, mid, sHi + 3]) { const q = at(St, s); keep(q.x, q.z, 12); }
        setTrim(S, null);
      }
    }); },

    // ------------------------------------------------------------------ Tunnel du Chemin de Fer
    lv_tunnel(l) { const lavaT = /Lave/.test(l.label || ''); count('lv_tunnel', () => {
      const c = local(l.center[0], l.center[1]);
      const run = deckRun(c.x, c.z, 200);
      if (!run) throw new Error('tunnel: no bore run near');
      const St = stations(edgePts(run.e, run.a, run.b), 4);
      const total = St[St.length - 1].s;
      const R = 5.4, WALLH = 1.7, NA = 14;
      const pools = new MeshBuilder();   // [4 Dec] the lanterns' light pools on the floor (additive; brighter at night)
      // the lid: the hill over the bore, put back over the world's road cut (the ground under every way is cut to
      // under it — under a deck 7 m — out to 40 m from its edge): the ground 52 m out either side as it is, the crown
      // over the bore as layout's hill (26 m of cover at its middle), never less than 9.5 m over the road
      const OUT = 52, NO = 26;
      const grid = [];
      const lidT = St.filter((_, i) => i % 2 === 0 || i === St.length - 1);
      for (const p of lidT) {
        const f = p.s / total, gL = H(off(p, -OUT).x, off(p, -OUT).z), gR = H(off(p, OUT).x, off(p, OUT).z);
        const crown = 26 * sstep(0, .12, 1 - Math.abs(2 * f - 1));
        const row = [];
        for (let j = 0; j <= NO; j++) {
          const o = -OUT + 2 * OUT * j / NO, q = off(p, o), g = H(q.x, q.z);
          const across = gL + (gR - gL) * (o + OUT) / (2 * OUT);
          const ramp = sstep(0, 45, Math.min(p.s, total - p.s));   // (low over the portals, the hill rising behind them)
          let y = Math.max(across, p.y + 13.2 + (crown - 13.2) * ramp - .22 * Math.abs(o), p.y + 9.5 - .35 * Math.max(0, Math.abs(o) - 9));
          const edge = Math.abs(o) > OUT - 6;
          if (y < g + .1 || edge) y = Math.min(y, g - .3);
          row.push({ x: q.x, z: q.z, y, g, o });
        }
        grid.push({ p, row });
      }
      for (let i = 0; i + 1 < grid.length; i++) for (let j = 0; j < NO; j++) {
        const a = grid[i].row[j], b = grid[i].row[j + 1], d = grid[i + 1].row[j + 1], e = grid[i + 1].row[j];
        const t = hsh(i * 31 + j * 7);
        S.color(t < .5 ? '#3f5130' : t < .8 ? '#4a5a34' : '#55603a');
        faceOut(S, [V(a.x, a.y, a.z), V(b.x, b.y, b.z), V(d.x, d.y, d.z), V(e.x, e.y, e.z)], UP);
      }
      // the lid's ends at the portals: over the portal and behind its wing walls a cut-rock face straight down to the
      // cutting; further out the hill's end slopes down (1 : 1.1) to the ground before the portal
      for (const [G, sg] of [[grid[0], -1], [grid[grid.length - 1], 1]]) {
        const p = G.p, want = V(p.tx * sg, 0, p.tz * sg), ox = p.tx * sg, oz = p.tz * sg;
        const foot = G.row.map((a) => {
          if (Math.abs(a.o) < 15 || a.y < a.g + .2) return { x: a.x + ox * .3, z: a.z + oz * .3, y: Math.abs(a.o) < 9.6 ? p.y + 12.9 : Math.min(a.g, a.y) - .5 };
          let d = 1; for (; d < 60; d += 1.5) if (a.y - d / 1.1 <= H(a.x + ox * d, a.z + oz * d)) break;
          return { x: a.x + ox * d, z: a.z + oz * d, y: H(a.x + ox * d, a.z + oz * d) - .4 };
        });
        for (let j = 0; j < NO; j++) {
          const a = G.row[j], b = G.row[j + 1], fa = foot[j], fb = foot[j + 1];
          if (Math.max(a.y - a.g, b.y - b.g) < .2) continue;
          const steep = Math.abs(a.o) < 15 || Math.abs(b.o) < 15;
          setTrim(S, steep ? 'cliff' : null);   // (the cut rock face: the cliff's slabs)
          S.color(steep ? (hsh(j * 3.3) < .5 ? '#77705f' : '#857d6b') : (hsh(j * 3.3) < .5 ? '#4f5a36' : '#5c6440'));
          faceOut(S, [V(fa.x, fa.y, fa.z), V(fb.x, fb.y, fb.z), V(b.x, b.y, b.z), V(a.x, a.y, a.z)], want.clone().setY(.4));
        }
      }
      // the portals (the kit's face toward −X: +X into the bore)
      setTrim(S, null);
      for (const [p, sg] of [[St[0], 1], [St[St.length - 1], -1]]) {
        kit('lv_tunnelportal', p.x, p.y - .2, p.z, yawOf(p.tx * sg, p.tz * sg));
        for (const sd of [-1, 1]) { const q = off(p, sd * 6.7); glows.push({ x: q.x - p.tx * sg * .75, y: p.y + WALLH + 2.1, z: q.z - p.tz * sg * .75, size: 2.2, color: '#ffd59a' }); }
      }
      // the lining: brick, sooty toward the crown; the walkways either side of the road
      const prof = [];
      for (let k = 0; k <= NA; k++) { const a = Math.PI * k / NA; prof.push([-R * Math.cos(a), WALLH + R * Math.sin(a)]); }
      const ring = [[-R, .15], ...prof, [R, .15]];
      for (let i = 0; i + 1 < St.length; i++) {
        // ([cdb polish, 11 Dec] review item 42: the lava tube on Île de Braise is no railway bore — its lining the cliff's
        //  rock in a lighter grey basalt, not dark sooty brick that read as brown noise)
        setTrim(S, lavaT ? 'cliff' : 'sootbrick');   // (the soot-stained brick lining: the sheet's courses and soot, the vertex colours' sooty crown)
        const p = St[i], q = St[i + 1];
        if (q.s < 1.5) continue;
        const a = p.s < 1.5 ? at(St, 1.5) : p;
        for (let k = 0; k + 1 < ring.length; k++) {
          const [o0, h0] = ring[k], [o1, h1] = ring[k + 1], hm = (h0 + h1) / 2;
          // ([pass 2] the soot grades smoothly up the arch and no longer changes per 4 m panel: pass 1's per-panel lightness jitter
          //  and the 80 % soot read as a brown-and-black chequerboard once the sheet's brick lay over it)
          const soot = Math.min(1, Math.max(0, (hm - 2) / 5)), t = hsh(i * 13 + k) * .012;
          S.color(lavaT ? new THREE.Color('#77736c').lerp(new THREE.Color('#5a5753'), soot * .5).offsetHSL(0, 0, t) : new THREE.Color('#6a4a3c').lerp(new THREE.Color('#3a2f2a'), soot * .6).offsetHSL(0, 0, t - .03));
          const inw = V(-(p.nx * (o0 + o1) / 2), -(hm - WALLH) * .2, -(p.nz * (o0 + o1) / 2));
          faceOut(S, [P3(a, o0, a.y + h0), P3(q, o0, q.y + h0), P3(q, o1, q.y + h1), P3(a, o1, a.y + h1)], inw.lengthSq() > 1e-6 ? inw : DOWN);
        }
        setTrim(S, 'sett'); S.color('#77726a'); for (const sd of [-1, 1]) strip(S, a, q, sd * 4.15, sd * R, a.y + .15, q.y + .15, UP);
        setTrim(S, 'ashlar'); S.color('#5a5650'); for (const sd of [-1, 1]) wall(S, a, q, sd * 4.15, a.y - .9, a.y + .15, q.y - .9, q.y + .15, -sd);
      }
      // lanterns along the walls (alternate sides, 28 m apart): a bracket, the lamp, a glow
      for (let s = 14, k = 0; s < total - 8; s += 28, k++) {
        // ([2 Dec] against the lining: at 3.9 m up the bore's wall is R·cos(asin((3.9 − WALLH) / R)) out — the lamp
        //  just inside it, not in the brick; held by the wall (QC_HOOK.mount: the map QC's floating check passes it)
        const rW = R * Math.cos(Math.asin((3.9 - WALLH) / R)), p = at(St, s), sd = k % 2 ? 1 : -1, q = off(p, sd * (rW - .2));
        setTrim(S, 'iron'); S.color('#2b2c2e'); S.box(q.x, p.y + 3.9, q.z, .3, .5, .3);
        setTrim(S, 'glass'); S.color('#f2d9a0'); S.box(q.x, p.y + 3.95, q.z, .22, .3, .32);   // (the lens: a lit pane at night)
        setTrim(S, null);
        // (the lantern's light pool on the floor: an additive fan, bright under the lamp, none at its rim)
        { const cq = off(p, sd * -1.4), n = 16; const c0 = pools.count;
          pools.color('#ffb35c'); pools.vertex(cq.x, p.y + .1, cq.z, 0, 1, 0);
          pools.color('#000000');
          for (let j = 0; j < n; j++) { const t = j / n * Math.PI * 2, a = 7.5 * Math.cos(t), b = 5.2 * Math.sin(t), pa = at(St, Math.max(0, Math.min(total, s + a))), r = off(pa, sd * -1.4 + b); pools.vertex(r.x, pa.y + .1, r.z, 0, 1, 0); }
          for (let j = 0; j < n; j++) pools.tri(c0, c0 + 1 + j, c0 + 1 + (j + 1) % n); }
        QC_HOOK.mount?.(2);
        glows.push({ x: q.x, y: p.y + 4.15, z: q.z, size: 2.4, color: '#ffcf8a' });
      }
      if (pools.count) { const pm = new THREE.Mesh(host.own(pools.geometry()), poolMat); pm.name = 'Tunnel lantern pools'; pm.renderOrder = 3; own.push(pm); }
      // the road in the bore's shade: a dark film over it, faded at each portal (OW's tunnel)
      const pos = [], col = [], idx = [];
      for (let i = 0; i < St.length; i++) {
        const p = St[i], edge = Math.min(1, Math.min(p.s, total - p.s) / 16);
        for (const sd of [-1, 1]) { pos.push(p.x + p.nx * sd * 5.3, p.y + .07, p.z + p.nz * sd * 5.3); col.push(0, 0, 0, .66 * edge); }
        if (i) { const a = 2 * (i - 1); idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 4)); g.setIndex(idx); g.computeBoundingSphere();
      const film = new THREE.Mesh(host.own(g), host.own(new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })));
      film.name = 'Tunnel du Chemin de Fer shade'; film.renderOrder = 2; own.push(film);
      // nothing of the city's or the forest's on the lid (it stands in the cut); its own trees instead, round-crowned
      // (the apple kit grown to forest size, darkened)
      for (const G of grid) for (let j = 2; j <= NO - 2; j += 4) keep(G.row[j].x, G.row[j].z, 9);
      let n = 0;
      for (let i = 1; i + 1 < grid.length; i++) for (let j = 1; j < NO; j++) {
        const h = hsh(i * 17.3 + j * 3.1); if (h > .34) continue;
        const a = grid[i].row[j]; if (a.y < a.g + .5) continue;
        // ([2 Dec, QC floating] on the lid at its own vertex — the lid is a surface over the road's cut, and it slopes: off
        //  its vertices a tree stood over the slope or sank under it)
        // (a tenth of the way across its cell, off the vertex where the triangles meet; its foot just at the turf — the
        //  lid is one-sided, a foot under it reads as hanging)
        const b = grid[i + 1].row[j + 1], x = a.x * .9 + b.x * .1, z = a.z * .9 + b.z * .1, yF = a.y * .9 + b.y * .1 - .05;
        const grown = kit(`lv_apple_${'abc'[(i + j) % 3]}-lod1`, x, yF, z, h * 40, 2.4 + hsh(i * j + 1) * 1.4, [.3, .62 + h * .25, .4]);
        // ([10 Dec audit, QC floating] its foot is on the lid's diagonal edge, 5 cm into the turf — the lid is one sheet, so
        //  the map QC's rays from there see nothing under it (the Tunnel de Lave's 9): marked held)
        if (grown) QC_HOOK.mount?.(1);
        n++;
      }
    }); },

    // ------------------------------------------------------------------ the orchards
    lv_orchards(l) { count('lv_orchards', () => {
      const pts = [];
      for (const pc of l.parcels) {
        const c = local(pc.c[0], pc.c[1]), b = pc.deg * Math.PI / 180, u = { x: Math.sin(b), z: -Math.cos(b) }, v = { x: -u.z, z: u.x };
        const nRow = Math.max(1, Math.floor(pc.len / pc.row)), nCol = Math.max(1, Math.floor(pc.wid / pc.gap));
        for (let r = 0; r <= nRow; r++) for (let k = 0; k <= nCol; k++) {
          const id = pc.seed * 1000 + r * 37 + k;
          if (hsh(id * 1.3) < .05) continue;   // (a gap where a tree died)
          const a = -pc.len / 2 + r * pc.row + (hsh(id) - .5) * .5, bb = -pc.wid / 2 + k * pc.gap + (hsh(id * 2.1) - .5) * .5;
          pts.push({ x: c.x + v.x * a + u.x * bb, z: c.z + v.z * a + u.z * bb, id });
        }
        keep(c.x, c.z, Math.min(pc.len, pc.wid) / 2);
      }
      const ok = [];
      for (const p of pts) {
        const d = L.wayDist ? L.wayDist(p.x, p.z, 60) : 60;
        if (d < 5 || host.buildingNear?.(p.x, p.z, 3) || L.waterAt?.(p.x, p.z) || canalAt(p.x, p.z, 4)) continue;
        const g = H(p.x, p.z), sl = Math.max(Math.abs(H(p.x + 2, p.z) - H(p.x - 2, p.z)), Math.abs(H(p.x, p.z + 2) - H(p.x, p.z - 2)));
        if (sl > 1.8) continue;
        p.g = g; p.d = d; ok.push(p);
      }
      const cap = 1700, keepF = Math.min(1, cap / Math.max(1, ok.length));
      for (const p of ok) {
        if (hsh(p.id * 7.7) > keepF) continue;
        const v = 'abc'[Math.floor(hsh(p.id * 3.3) * 3)], lod = p.d < 32 ? '' : '-lod1', h = hsh(p.id * 5.9);
        kit(`lv_apple_${v}${lod}`, p.x, p.g - .12, p.z, hsh(p.id * 9.1) * 6.28, 1.3 + h * .45,   // ([2 Dec] old standard trees, 4–5.5 m: at 3 m they read as dots from the road)
           [.92 + h * .14, .95 + hsh(p.id) * .1, .9]);
      }
    }); },

    // ------------------------------------------------------------------ Pommeraye
    lv_village(l) { count('lv_village', () => {
      const BUNT = ['#c8102e', '#ffffff', '#007a3d', '#c8102e', '#f2c12e', '#ffffff'];
      for (const [k, b] of l.bunting.entries()) {
        const c = local(b.p[0], b.p[1]), dir = { x: b.dir[0], z: -b.dir[1] }, n = { x: -dir.z, z: dir.x };
        const y0 = H(c.x, c.z);
        // the string's ends: a house wall where there is one, else a pole 7 m out (off the way)
        const ends = [];
        for (const sd of [-1, 1]) {
          let o = 7, q = null;
          for (; o < 12; o += .5) { q = { x: c.x + n.x * sd * o, z: c.z + n.z * sd * o }; if (host.buildingNear?.(q.x, q.z, 0) || offWay(q.x, q.z, 1.6)) break; }
          const wallAt = host.buildingNear?.(q.x, q.z, 0);
          if (!wallAt) { S.color('#5d4a36'); S.cylinder(q.x, H(q.x, q.z) - .3, q.z, .07, y0 + 6.6 - H(q.x, q.z) + .3, 6, .05); }
          ends.push(V(q.x, y0 + 6.4 + (k % 2) * .3, q.z));
        }
        const [A, B] = ends, nF = 20, len = A.distanceTo(B), sag = .9;
        const pt = (t) => A.clone().lerp(B, t).setY(A.y + (B.y - A.y) * t - sag * 4 * t * (1 - t));
        S.color('#e8e1d2');
        for (let i = 0; i < 8; i++) S.beam(pt(i / 8), pt((i + 1) / 8), .02, .02);
        for (let i = 1; i < nF; i++) {
          const t0 = i / nF - .3 / len, t1 = i / nF + .3 / len, a = pt(t0), bq = pt(t1), m = pt(i / nF).setY(pt(i / nF).y - .55);
          S.color(BUNT[(i + k) % BUNT.length]); S.triangle(a, bq, m); S.triangle(bq, a, m);
        }
      }
      // the fountain-trough and the wayside cross, beside the road (pushed out of the way and off the houses)
      const place = (spec, name, side) => {
        const c = local(spec.p[0], spec.p[1]), dir = { x: spec.dir[0], z: -spec.dir[1] }, n = { x: -dir.z * side, z: dir.x * side };
        let q = c;
        for (let k = 0; k < 16; k++) { if (offWay(q.x, q.z, 2.5) && !host.buildingNear?.(q.x, q.z, 2)) break; q = { x: c.x + n.x * k * .5, z: c.z + n.z * k * .5 }; }
        const y = Math.min(H(q.x - 1.8, q.z), H(q.x + 1.8, q.z), H(q.x, q.z - 1.4), H(q.x, q.z + 1.4)) - .1;
        kit(name, q.x, y, q.z, yawOf(dir.x, dir.z));
        keep(q.x, q.z, 3);
        return { q, y };
      };
      place(l.fountain, 'lv_fountain', -1);   // (left of the road, pushed further left)
      const cr = place(l.cross, 'lv_cross', 1);
      S.color('#c3443a'); for (let k = 0; k < 5; k++) { const a = k / 5 * 6.28; S.box(cr.q.x + Math.cos(a) * 1.6, cr.y + .3, cr.q.z + Math.sin(a) * 1.6, .35, .25, .35); }   // (geraniums round its steps)
    }); },

    // ------------------------------------------------------------------ the barge on its pound
    lv_barge(l) { count('lv_barge', () => {
      const g0 = host.kits?.get('lv_barge'); if (!g0) return;
      const St = stations(l.path.map(([a, o]) => local(a, o)), 4);
      for (const p of St) p.w = ribbonY(p, 6.5);
      for (let pass = 0; pass < 4; pass++) for (let i = 1; i + 1 < St.length; i++) St[i].w = (St[i - 1].w + 2 * St[i].w + St[i + 1].w) / 4;
      const B = new MeshBuilder({ aTrim: 2 }); B.cur.aTrim = [0, -1000]; appendKit(B, g0, new THREE.Matrix4());   // ([4 Dec] the barge's planking on the trim sheet)
      const m = new THREE.Mesh(host.own(B.geometry()), host.lvTrimMaterial || host.solidMaterial); m.name = 'Barge'; own.push(m);
      const total = St[St.length - 1].s, speed = .9, leg = total / speed, PAUSE = 40;
      tickers.push((time) => {
        const T = time % (2 * (leg + PAUSE)); let s, back = false, turn = 0;
        if (T < leg) s = T * speed;
        else if (T < leg + PAUSE) { s = total; turn = (T - leg) / PAUSE; }
        else if (T < 2 * leg + PAUSE) { s = total - (T - leg - PAUSE) * speed; back = true; }
        else { s = 0; back = true; turn = (T - 2 * leg - PAUSE) / PAUSE; }
        const p = at(St, Math.max(13, Math.min(total - 13, s))), i = Math.min(St.length - 1, Math.round(p.s / 4));
        let yaw = yawOf(p.tx, p.tz) + (back ? Math.PI : 0) + sstep(0, 1, turn) * Math.PI;
        m.position.set(p.x, St[i].w - .35 + Math.sin(time * .7) * .02, p.z); m.rotation.set(0, yaw, 0);
      });
      tickers[tickers.length - 1](0);
    }); },

    // ------------------------------------------------------------------ the lift bridge over the basin
    lv_liftbridge(l) { count('lv_liftbridge', () => {
      const a = local(l.from[0], l.from[1]), b = local(l.to[0], l.to[1]), dx = b.x - a.x, dz = b.z - a.z, d = Math.hypot(dx, dz);
      const u = { x: dx / d, z: dz / d };
      // the north abutment's face 1.6 m off the towpath's edge: the deck's middle 7.5 + 2.5 m on from there
      let o = 0; for (; o < d; o += .25) { const q = { x: a.x + u.x * o, z: a.z + u.z * o }; if (offWay(q.x, q.z, 1.6)) break; }
      const c = { x: a.x + u.x * (o + 10), z: a.z + u.z * (o + 10) };
      const p = { x: c.x, z: c.z, nx: -u.z, nz: u.x };
      const yW = ribbonY(p, 6.5);
      kit('lv_liftbridge', c.x, Math.max(yW + .9, H(a.x + u.x * (o + 1), a.z + u.z * (o + 1)) - .6), c.z, yawOf(u.x, u.z));
      keep(c.x, c.z, 11);
    }); },

    // ------------------------------------------------------------------ Lac des Brumes
    lv_lake(l) { count('lv_lake', () => {
      const c = local(l.center[0], l.center[1]), [ax, bz] = l.axes, lvl = l.level;
      // the water: the map's pool where it has one; else drawn here (the lake's bowl is in the ground either way)
      const pool = L.poolAt ? L.poolAt(c.x, c.z) : lvl;
      let yWater = lvl + .1;
      if (!(pool > lvl - 1.5)) {
        const Bw = new MeshBuilder(), seg = 64; Bw.color('#3f6470');
        for (let k = 0; k < seg; k++) {
          const t0 = k / seg * 6.2832, t1 = (k + 1) / seg * 6.2832;
          faceOut(Bw, [V(c.x, yWater, c.z), V(c.x + Math.cos(t0) * ax * 1.01, yWater, c.z - Math.sin(t0) * bz * 1.01), V(c.x + Math.cos(t1) * ax * 1.01, yWater, c.z - Math.sin(t1) * bz * 1.01)], UP);
        }
        const m = new THREE.Mesh(host.own(Bw.geometry()), host.waterMaterial || host.solidMaterial); m.name = 'Lac des Brumes water'; own.push(m);
      } else yWater = pool + .1;
      // the jetty and the boathouse on the north shore (both run their +X out over the water, south)
      { const p = local(l.jetty.p[0], l.jetty.p[1]); kit('lv_jetty', p.x, yWater + .8, p.z, yawOf(l.jetty.dir[0], -l.jetty.dir[1])); keep(p.x, p.z + 15, 18); }
      { const p = local(l.boathouse.p[0], l.boathouse.p[1]); kit('lv_boathouse', p.x, yWater + .1, p.z, yawOf(1, 0)); keep(p.x, p.z, 10); }
      // reeds: clumps of blades in the shallows round the shore
      for (const [k, r] of l.reeds.entries()) {
        const q = local(r[0], r[1]);
        for (let j = 0; j < 14; j++) {
          const id = k * 31 + j, a = hsh(id) * 6.28, rr = hsh(id * 1.7) * 2.6, x = q.x + Math.cos(a) * rr, z = q.z + Math.sin(a) * rr;
          const hgt = 1.1 + hsh(id * 2.3) * .9, lean = (hsh(id * 3.1) - .5) * .5, yaw = hsh(id * 4.7) * 3.14, w = .07;
          const bx = Math.cos(yaw) * w, bz2 = Math.sin(yaw) * w;
          const A = V(x - bx, yWater - .3, z - bz2), B = V(x + bx, yWater - .3, z + bz2), T = V(x + lean, yWater + hgt, z + lean * .6);
          S.color(hsh(id * 5.3) < .3 ? '#a59a5a' : hsh(id * 5.3) < .7 ? '#6f8240' : '#5c7136'); S.triangle(A, B, T); S.triangle(B, A, T);
          if (j % 4 === 0) { S.color('#5a3d26'); S.beam(V(x + lean * .9, yWater + hgt * .86, z + lean * .54), V(x + lean * .97, yWater + hgt * .97, z + lean * .58), .07, .07); }   // (a bulrush head)
        }
      }
      // the morning mist: three soft sheets over the water, drifting, thinning as the day goes on (and gone at night)
      const layers = [];
      for (const [k, hgt] of [[0, .6], [1, 1.6], [2, 3.2]].map(([k, h]) => [k, h])) {
        const pos = [], col = [], idx = [], NU = 24, NV = 12;
        for (let i = 0; i <= NU; i++) for (let j = 0; j <= NV; j++) {
          const u = i / NU * 2 - 1, v = j / NV * 2 - 1, r = Math.hypot(u, v);
          const x = u * ax * 1.05, z = v * bz * 1.05;
          const nz = .5 + .5 * Math.sin(u * 5.1 + k * 2) * Math.sin(v * 4.3 - k) + (hsh(i * 13 + j * 7 + k) - .5) * .4;
          pos.push(x, hgt + (hsh(i + j * 3 + k) - .5) * .3, z); col.push(.93, .95, .96, Math.max(0, (1 - sstep(.55, 1, r)) * nz * (k === 2 ? .12 : .2)));   // ([2 Dec] thinner: three sheets at .35–.55 read as a white lid on the lake from above)
          if (i < NU && j < NV) { const a = i * (NV + 1) + j; idx.push(a, a + 1, a + NV + 1, a + 1, a + NV + 2, a + NV + 1); }
        }
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 4)); g.setIndex(idx); g.computeBoundingSphere();
        const mat = host.own(new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, opacity: 1 }));
        const m = new THREE.Mesh(host.own(g), mat); m.name = `Lac des Brumes mist ${k}`; m.renderOrder = 3; m.position.set(c.x, yWater, c.z);
        own.push(m); layers.push({ m, mat, k });
        tris.lv_lake = (tris.lv_lake || 0) + idx.length / 3;
      }
      tickers.push((time) => {
        for (const { m, mat, k } of layers) {
          m.position.x = c.x + Math.sin(time * .011 + k * 2.1) * 30; m.position.z = c.z + Math.cos(time * .008 + k) * 14;
          m.rotation.y = Math.sin(time * .004 + k) * .06;
          mat.opacity = (1 - nightV) * (.7 + .3 * Math.sin(time * .05 + k * 1.7));
        }
      });
    }); },
  };

  // ([2 Dec, QC edgeDitch] the canal at its levels: where a way runs beside it higher than its bank — the towpath
  //  ramping up beside a lower pound to the lock at its top — a stone quay holds the way's edge: a coping 1.45 m wide
  //  flush with the way, its face down into the water, and a parapet on it where the drop passes 2 m)
  function quays() {
    for (const e of L.edges || []) {
      const hw = (L.wOf ? L.wOf(e) : 7) / 2, N = e.x.length, runs = [];
      // (off its bridges: a deck over the canal is not beside it)
      let i0 = 0; for (const [a, b] of [...(e.bridges || [])].sort((u, v) => u[0] - v[0])) { if (a - 2 > i0) runs.push([i0, a - 2]); i0 = b + 2; }
      if (i0 < N - 1) runs.push([i0, N - 1]);
      for (const [r0, r1] of runs) {
        const St = stations(edgePts(e, r0, r1), 2);
        if (St.length < 2) continue;
        for (const sd of [-1, 1]) {
          // ([canal-edge fix, 4 Dec] Long Valley's canal only — one at its given levels (c.fixed): this runs on every graph
          //  map, and laid a pale stone strip between CNY's Erie Canal towpath and its water — user: "the edge of the canal is
          //  beige - some weird glitch")
          const need = St.map((p) => { const q = off(p, sd * (hw + 1.2)), c = canalAt(q.x, q.z, 4); return !!c && !c.creek && c.fixed && H(q.x, q.z) < p.y + .12 - .7 ? c : null; });
          const on = need.map((_, i) => need.slice(Math.max(0, i - 2), i + 3).some(Boolean));
          for (let i = 0; i + 1 < St.length; i++) {
            if (!on[i] || !on[i + 1]) continue;
            const p = St[i], q = St[i + 1], o1 = sd * (hw - .05), o2 = sd * (hw + 1.45);
            const yA = p.y + .1, yB = q.y + .1;
            const lvA = need[i]?.y ?? H(off(p, o2).x, off(p, o2).z), lvB = need[i + 1]?.y ?? H(off(q, o2).x, off(q, o2).z);
            const bA = Math.min(lvA, H(off(p, o2).x, off(p, o2).z)) - .8, bB = Math.min(lvB, H(off(q, o2).x, off(q, o2).z)) - .8;
            setTrim(S, 'granite'); S.color(COPING); strip(S, p, q, Math.min(o1, o2), Math.max(o1, o2), yA, yB, UP);
            setTrim(S, 'ashlar', (lvA + lvB) / 2); S.color(i % 3 ? GRANITE : GRANITE2); wall(S, p, q, o2, bA, yA, bB, yB, sd);   // (the quay's face: the algae band and wet stone at the pound's own level)
            setTrim(S, 'granite'); if (yA - bA > 2.8 && yB - bB > 2.8) { S.color(GRANITE2); S.beam(P3(p, o2 - sd * .25, yA + .3), P3(q, o2 - sd * .25, yB + .3), .4, .6); }
          }
        }
      }
    }
  }

  return {
    models,
    finish() {
      count('lv_quays', quays);
      setTrim(S, null);
      if (W.count) { const m = new THREE.Mesh(host.own(W.geometry()), host.own(canalWaterMaterial(host.waterTime || { value: 0 }))); m.name = 'Long Valley canal water (valley)'; own.push(m); }
      for (const m of own) host.group.add(m);
      host.lvValleyStats = { tris, drawCalls: own.length };
    },
    tick(time) { for (const f of tickers) f(time); },
    setNight(v) { nightV = v; poolMat.color.setScalar(.55 + .45 * v); },
  };
}
