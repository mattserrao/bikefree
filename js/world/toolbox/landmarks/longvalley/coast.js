// Long Valley — the coast area's landmarks (see index.js), placed by tools/longvalley/placements/coast.py:
//
//   lv_lighthouse    the Phare des Brumes: the Blender tower and keeper's house (models/longvalley/coast.json) seated on
//                    a granite terrace on the flattest ground near its spot, the headland wall round the road's end,
//                    the lantern's glass (lit at night), the beam (two soft cones turning once in 10 s, at dusk/night)
//   lv_harbour       Port-Lanterne: the granite quay wall and its setts along the bay, the Môle (breakwater) with its
//                    green light, the slipway, bollards, the quay's lamps, the fishing boats (their own meshes: they bob)
//   lv_coastcliffs   a granite skin over the terrain's cliff faces (wet foot, barnacles, lichen), boulders at their feet,
//                    the sea stacks, the surf's foam line (animated), la Vive's waterfall into its cove (water + spray)
//   lv_market        the night market on the quay: stalls, string lights, tables
//   lv_crowd         spectators along the finish ramp's last stretch (the figures kit's static crowd, cheering)
//
// Static parts merge into the landmarks' solid builder (S, one draw); lamps into one lit mesh (its brightness follows
// the night); the beam, the foam, the waterfall, the spray, each boat and the crowd are their own (≈ 18 draws).
// Heights are taken at run time (L.heightAt): the terrain may still move.
import * as THREE from '../../../../../vendor/three.js';
import { MeshBuilder } from '../../core/mesh-builder.js';
import { randomSequence } from '../../core/random.js';
import { appendKit, placeAt } from '../../city/kit-loader.js';
import { HASH_GLSL } from '../../materials/glsl-noise.js';
import { setTrim, trimUniforms, TRIM_GLSL } from '../../materials/lv-trim.js';   // [4 Dec] the trim sheet: each piece's cell (granite, ashlar, sett…) and waterline

const TAU = Math.PI * 2;
const SEA = 0.35;   // the sea's surface (the map's water level 0 + WATER_ABOVE)

export function coastModels(ctx) {
  const { S, glows, local, L, host } = ctx;
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const H = (x, z) => L.heightAt(x, z);
  const P = (ll) => local(ll[0], ll[1]);
  const kit = (n) => host.kits?.get(n) || null;
  const hash = (k) => { const s = Math.sin(k * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); };
  const h2 = (a, b) => hash(a * 157.31 + b * 31.7);
  const wayD = (x, z, r) => (L.wayDist ? L.wayDist(x, z, r + 2) : 99);
  const offWay = (x, z, r) => wayD(x, z, r) >= r;
  const keep = (x, z, r) => host.addKeepOut?.(x, z, r);
  const tris = {};   // triangles per landmark (S's index count before/after)
  const counted = (name, f) => { const t0 = S.i.length; f(); tris[name] = (tris[name] || 0) + (S.i.length - t0) / 3; };
  const col = (hex, k = 1) => { const c = new THREE.Color(hex); return c.multiplyScalar(k); };
  const mix = (a, b, t) => new THREE.Color(a).lerp(new THREE.Color(b), Math.max(0, Math.min(1, t)));
  const tr = (name, waterY) => setTrim(S, name, waterY);   // ([4 Dec] the trim cell of the pieces that follow; null: plain)

  // the lamps: one lit builder, its material's brightness set by setNight
  const E = new MeshBuilder();
  const lampMat = host.own(new THREE.MeshBasicMaterial({ vertexColors: true }));
  // animated pieces
  const own = [];            // meshes for the group (finish)
  const boats = [];          // { o, y0, ph, yaw }
  const beams = [];          // { g, mat }
  const uTime = { value: 0 }, uDay = { value: 1 }, uNight = { value: 0 };

  // (a polyline of placement points with each point's seaward normal: the right of travel, as the placements run)
  const line = (lls) => {
    const pts = lls.map(P);
    return pts.map((p, i) => {
      const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)];
      const dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz) || 1;
      return { x: p.x, z: p.z, tx: dx / l, tz: dz / l, nx: -dz / l, nz: dx / l };   // n: right of travel (north-up map: z south)
    });
  };

  // a quad strip's quad, flat shaded, coloured
  const quadC = (a, b, c, d, color) => { S.color(color); S.quad(a, b, c, d); };

  const models = {
    // ---------------------------------------------------------------- the Phare des Brumes
    lv_lighthouse(l) {
      counted('lighthouse', () => {
        const c0 = P(l.center), pz = P(l.plaza);
        // the seat: the flattest ground within 40 m of the spot, clear of the road, the house toward the plaza
        let best = null;
        for (let i = -5; i <= 5; i++) for (let j = -5; j <= 5; j++) {
          const x = c0.x + i * 8, z = c0.z + j * 8;
          if (Math.hypot(i, j) > 5.2) continue;
          const dx = pz.x - x, dz = pz.z - z, dl = Math.hypot(dx, dz) || 1, ux = dx / dl, uz = dz / dl;
          let lo = Infinity, hi = -Infinity, ok = true;
          for (const [a, b] of [[0, 0], [5, 0], [-5, 0], [0, 5], [0, -5], [3.5, 3.5], [-3.5, 3.5], [3.5, -3.5], [-3.5, -3.5], [9, 0], [13, 3.4], [13, -3.4], [18, 3.4], [18, -3.4]]) {
            const px = x + ux * a - uz * b, pz2 = z + uz * a + ux * b, g = H(px, pz2);
            lo = Math.min(lo, g); hi = Math.max(hi, g);
          }
          // (the terrace's rim clear of the ring road)
          for (const [a, b] of [[-8, 0], [20.5, 0], [6, 8.5], [6, -8.5], [-4, 6], [-4, -6], [16, 6], [16, -6]]) if (!offWay(x + ux * a - uz * b, z + uz * a + ux * b, 2.5)) ok = false;
          if (!ok || dl < 25) continue;
          const score = (hi - lo) + .04 * Math.hypot(i * 8, j * 8);
          if (!best || score < best.score) best = { x, z, ux, uz, lo, hi, score };
        }
        if (!best) { const dx = pz.x - c0.x, dz = pz.z - c0.z, dl = Math.hypot(dx, dz) || 1; best = { x: c0.x, z: c0.z, ux: dx / dl, uz: dz / dl, lo: H(c0.x, c0.z), hi: H(c0.x, c0.z) }; }
        const { x, z, ux, uz } = best, B = best.hi + .1;
        const yaw = Math.atan2(-uz, ux);   // (the kit's +X, its house, toward the plaza)
        const at = (a, b) => ({ x: x + ux * a - uz * b, z: z + uz * a + ux * b });
        // the terrace: a rounded granite platform round tower and house, its wall down to the ground, a parapet
        const ring = [];
        const n = 36;
        for (let k = 0; k < n; k++) {
          const t = k / n * TAU, ca = Math.cos(t), sa = Math.sin(t);
          // (a rounded rectangle: from 8 m behind the tower to 20 m toward the plaza, 8 m each side)
          const a = 14 * Math.sign(ca) * Math.pow(Math.abs(ca), .5), b = 8 * Math.sign(sa) * Math.pow(Math.abs(sa), .5);
          ring.push(at(a + 6, b));
        }
        const gate = at(20, 0);
        for (let k = 0; k < n; k++) {
          const p = ring[k], q = ring[(k + 1) % n], gp = H(p.x, p.z), gq = H(q.x, q.z);
          const m = { x: (p.x + q.x) / 2, z: (p.z + q.z) / 2 };
          const isGate = Math.hypot(m.x - gate.x, m.z - gate.z) < 3.5;
          const shade = .9 + .2 * hash(k + 3);
          // the outer face, from below the ground to the parapet's top (or the terrace's, at the gate)
          const top = isGate ? B : B + 1.0;
          tr('ashlar');
          quadC(V(q.x, Math.min(gq, B) - .6, q.z), V(p.x, Math.min(gp, B) - .6, p.z), V(p.x, top, p.z), V(q.x, top, q.z), col('#9a958c', shade));
          if (!isGate) {
            // the parapet's coping and inner face
            tr('granite');
            const ip = { x: p.x + (x - p.x) * .05, z: p.z + (z - p.z) * .05 }, iq = { x: q.x + (x - q.x) * .05, z: q.z + (z - q.z) * .05 };
            quadC(V(ip.x, top, ip.z), V(iq.x, top, iq.z), V(q.x, top, q.z), V(p.x, top, p.z), col('#aaa59b'));
            quadC(V(ip.x, B, ip.z), V(iq.x, B, iq.z), V(iq.x, top, iq.z), V(ip.x, top, ip.z), col('#8f8a81'));
          }
          // the paving (a fan from the middle)
          tr('sett');
          const mid = at(6, 0);
          S.color(col('#b0aa9e', .95 + .1 * hash(k))); S.triangle(V(mid.x, B + .02, mid.z), V(q.x, B + .02, q.z), V(p.x, B + .02, p.z));
        }
        // a granite courtyard bench and two granite bollards at the gate
        tr('granite');
        for (const s of [-1, 1]) { const q = at(19.4, s * 2.2); S.color('#8f8a81'); S.cylinder(q.x, B, q.z, .3, .8, 8, .26); }
        const bench = at(-1, 7.6); S.color('#9a958c'); S.box(bench.x, B, bench.z, 3, .45, .6, yaw);
        // the tower and the house
        tr(null);
        const g = kit('lv_lighthouse');
        if (g) appendKit(S, g, placeAt(x, B, z, yaw));
        else { S.color('#e8e1d2'); S.cylinder(x, B, z, 3.3, 24, 16, 2.4); S.color('#a8322a'); S.cylinder(x, B + 24, z, 2.2, 4, 12, .3); }
        // the path from the gate to the road's end: setts on the ground
        tr('sett');
        const steps = Math.max(2, Math.round(Math.hypot(pz.x - gate.x, pz.z - gate.z) / 3));
        let prev = null;
        for (let k = 0; k <= steps; k++) {
          const t = k / steps, px = gate.x + (pz.x - gate.x) * t, pzz = gate.z + (pz.z - gate.z) * t;
          if (k && wayD(px, pzz, 4) < .5) break;   // (stops at the road)
          const gy = k === 0 ? B : H(px, pzz) + .06, cur = { l: V(px - uz * 1.6, gy, pzz + ux * 1.6), r: V(px + uz * 1.6, gy, pzz - ux * 1.6) };
          if (prev) quadC(prev.r, prev.l, cur.l, cur.r, col('#a39d92', .92 + .1 * hash(k + 40)));
          prev = cur;
        }
        // the headland wall: a low dry-stone wall outside the ring road, on the sea side (open where a way crosses)
        tr('lichen');
        let w0 = null;
        (l.wall || []).map(P).forEach((p, k) => {
          const cur = wayD(p.x, p.z, 4) < 1.5 ? null : { x: p.x, z: p.z, g: H(p.x, p.z) };
          if (cur && w0 && Math.hypot(cur.x - w0.x, cur.z - w0.z) < 12) { S.color(col('#8f8a7e', .88 + .2 * hash(k + 70))); const dg = Math.abs(w0.g - cur.g), y = Math.min(w0.g, cur.g) + .5 + dg / 2; S.beam(V(w0.x, y, w0.z), V(cur.x, y, cur.z), .7, 1.6 + dg); }
          w0 = cur;
        });
        // the lantern's glass (lit) and its glow; the beam
        tr(null);
        const ly = B + 24.3;
        E.color('#ffe9b0'); E.cylinder(x, ly, z, 1.88, 2.7, 10);
        glows.push({ x, y: ly + 1.4, z, size: 9, color: '#fff0c8' });
        glows.push({ x: at(12.5, -3.25).x, y: B + 1.6, z: at(12.5, -3.25).z, size: 2, color: '#ffd9a0' });   // (the keeper's window)
        addBeam(x, ly + 1.35, z);
        keep(at(6, 0).x, at(6, 0).z, 17);
      });
    },

    // ---------------------------------------------------------------- Port-Lanterne's harbour
    lv_harbour(l) {
      counted('harbour', () => {
        // the shore as the terrain draws it (the placements' coastline is the authored one: the ground's waterline can sit
        // 15–20 m off it): each point moved along its normal to 1 m short of the first dry ground, the shifts smoothed
        const sh0 = line(l.shore);
        const shift = sh0.map((p) => { for (let s = -30; s <= 45; s += 1) if (H(p.x - p.nx * s, p.z - p.nz * s) > SEA + .45) return s - 1; return null; });
        const sh = sh0.map((p, i) => {
          let sum = 0, n = 0; for (let j = i - 3; j <= i + 3; j++) if (shift[j] != null) { sum += shift[j]; n++; }
          const s = n ? sum / n : 0; return { ...p, x: p.x - p.nx * s, z: p.z - p.nz * s };
        });
        const slip = l.slip.map(P), mole = l.mole.map(P);
        const nearSeg = (p, a, b, r) => { const dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz || 1, t = Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.z - a.z) * dz) / l2)); return Math.hypot(p.x - a.x - dx * t, p.z - a.z - dz * t) < r; };
        // each shore point: the quay's top (the ground 3 m in, at least 2.4 m: a metre over a spring tide), or a gap
        // where the ground in is water (the river's mouth) or the slipway is
        // ([junctions pass, 9 Dec] the setts' depth: up to 10 m in, or to 0.3 m short of the road where it runs closer — it
        //  was a gap wherever the road came within 9 m, which left the quay in broken patches on the grass)
        // ([waterfront, 9 Dec] user: "the waterfront through that town … the cobblestone and grass": the setts run all the
        //  way in to the quay road — one promenade, no strip of grass between — up to 60 m; only where no road is near
        //  they keep to the 10 m they had)
        const depthIn = (p) => { for (let d = 1; d <= 60; d += .5) if (!offWay(p.x - p.nx * d, p.z - p.nz * d, .3)) return d - .5; return 10; };
        const Q0 = sh.map((p) => {
          const gin = H(p.x - p.nx * 3, p.z - p.nz * 3);
          const gap = gin < .8 || nearSeg(p, slip[0], slip[1], 4.2);
          return { ...p, top: Math.min(6, Math.max(2.4, gin + .12)), gap, din: depthIn(p) };
        });
        // (the depth eased along the quay: the least within two points either side, so the inner edge runs straight)
        const Q = Q0.map((q, i) => { let m = q.din; for (let j = i - 2; j <= i + 2; j++) if (Q0[j]) m = Math.min(m, Q0[j].din); return { ...q, din: m }; });
        // (no lone pieces: a run of quay shorter than 4 points between gaps is left out)
        for (let i = 0; i < Q.length;) { if (Q[i].gap) { i++; continue; } let j = i; while (j < Q.length && !Q[j].gap) j++; if (j - i < 4) for (let k = i; k < j; k++) Q[k].gap = true; i = j; }
        for (let i = 0; i + 1 < Q.length; i++) {
          const a = Q[i], b = Q[i + 1];
          if (a.gap || b.gap) continue;
          const shade = .86 + .22 * hash(i * 3.1);
          const A = (q, d, y) => V(q.x + q.nx * d, y, q.z + q.nz * d);
          // the wall's face: weeded and wet below the tide line, granite courses above (the trim's waterline at the sea's level)
          tr('ashlar', SEA);
          quadC(A(a, .35, -4), A(b, .35, -4), A(b, .35, 1.1), A(a, .35, 1.1), col('#4e4c45', shade));
          quadC(A(a, .35, 1.1), A(b, .35, 1.1), A(b, .35, b.top - .35), A(a, .35, a.top - .35), col('#9a958c', shade));
          // the coping (a lighter stone, a little proud)
          tr('granite', SEA);
          quadC(A(a, .5, a.top - .35), A(b, .5, b.top - .35), A(b, .5, b.top), A(a, .5, a.top), col('#b3ada2', shade));
          // the quay's setts: 10 m in from the edge, on the ground or level with the coping
          tr('sett');
          const ia = -Math.max(1, a.din), ib = -Math.max(1, b.din);   // (each end's inner edge)
          const rows = [.5, -3]; for (let d = -6.5; d > Math.min(ia, ib) - 3.4; d -= 3.5) rows.push(d);
          // (the promenade's height: the coping's at the water, rising evenly to the road's edge where it meets it — the
          //  ground between is not followed, so no bumps; never under the ground)
          const yIn = (q, din) => H(q.x - q.nx * din, q.z - q.nz * din) + .05;
          const ya = (q, d) => { if (d > 0) return q.top; const di = Math.max(1, q.din), f = Math.min(1, -d / di), road = q.din < 59 ? yIn(q, di) : q.top - .02 * di; return Math.max(q.top + (road - q.top) * f * f * (3 - 2 * f), H(q.x + q.nx * d, q.z + q.nz * d) + .07); };
          for (let r = 0; r + 1 < rows.length; r++) {
            const a0 = Math.max(rows[r], ia), a1 = Math.max(rows[r + 1], ia), b0 = Math.max(rows[r], ib), b1 = Math.max(rows[r + 1], ib);
            if (a0 - a1 < .05 && b0 - b1 < .05) continue;
            quadC(A(a, a0, ya(a, a0)), A(b, b0, ya(b, b0)), A(b, b1, ya(b, b1)), A(a, a1, ya(a, a1)), col(r ? '#9b968d' : '#b3ada2', .93 + .08 * h2(i, r)));
          }
          // the inner edge's kerb down to the ground
          tr('granite');
          const ga = H(a.x + a.nx * ia, a.z + a.nz * ia), gb = H(b.x + b.nx * ib, b.z + b.nz * ib);
          quadC(A(b, ib, gb - .4), A(a, ia, ga - .4), A(a, ia, ya(a, ia)), A(b, ib, ya(b, ib)), col('#8f8a81'));
          // bollards every third point, a ladder now and then
          tr('iron');
          // ([10 Dec audit, QC floating] on the setts at its own foot — their first row's face as drawn, a straight slope from
          //  the coping's edge to the row's inner edge: where the promenade falls away inland from a high coping to a low road
          //  that face is up to 2 m under the coping 0.6 m in, and a bollard at the coping's height hung over it)
          //  (half way along the segment, off the seam between two segments' quads)
          if (i % 3 === 1) {
            const slope = (p, r0) => { const r1 = Math.max(rows[1], r0), y0 = ya(p, .5); return y0 + (ya(p, r1) - y0) * (.5 + .6) / (.5 - r1); };
            const qa = A(a, -.6, 0), qb = A(b, -.6, 0), yb = (slope(a, ia) + slope(b, ib)) / 2, q = { x: (qa.x + qb.x) / 2, z: (qa.z + qb.z) / 2 };
            S.color('#2c2f33'); S.cylinder(q.x, yb - .03, q.z, .2, .5, 8, .17); S.cylinder(q.x, yb + .47, q.z, .26, .1, 8, .26);
          }
          if (i % 11 === 6) { S.color('#3b3f42'); for (const s of [-.25, .25]) { const q = A(a, .45, 0); S.beam(V(q.x + a.tx * s, -1, q.z + a.tz * s), V(q.x + a.tx * s, a.top + .6, q.z + a.tz * s), .05, .05); } }
          // (and no grass growing up through it: the land under is the town's yards)
          for (let d = 0; d <= Math.max(1, a.din) + .5; d += 2) { const m = (a.x + b.x) / 2, n = (a.z + b.z) / 2; host.addBare?.(a.x - a.nx * d, a.z - a.nz * d, 3.2); host.addBare?.(m - a.nx * d, n - a.nz * d, 3.2); }
          if (i % 2 === 0) for (let d = 5; d < Math.max(6, a.din - 3); d += 9) keep(a.x - a.nx * d, a.z - a.nz * d, 6.5);   // (no tree or car on the promenade)
        }
        // the Môle: a granite breakwater out into the bay, a parapet on its seaward side, a green light at its end
        {
          // ([junctions pass, 9 Dec] user: "the road to the lighthouse … is disconnected": the root ran on to the shore — the
          //  quay wall stands where the terrain's waterline is, metres in from the placement's line — and a little into it)
          const [m0p, m1] = mole, ex = m0p.x - m1.x, ez = m0p.z - m1.z, el = Math.hypot(ex, ez);
          let ext = 0; while (ext < 60 && H(m0p.x + ex / el * ext, m0p.z + ez / el * ext) < SEA + .45) ext += 1;
          const m0 = { x: m0p.x + ex / el * (ext + 3), z: m0p.z + ez / el * (ext + 3) };
          const dx = m1.x - m0.x, dz = m1.z - m0.z, len = Math.hypot(dx, dz), ux = dx / len, uz = dz / len;
          const nx = -uz, nz = ux;   // (its left: the open bay to the south-west — the parapet side)
          const top = 3.0, n = Math.ceil(len / 4);
          let pv = null;
          for (let k = 0; k <= n; k++) {
            const t = k / n, cx = m0.x + dx * t, cz = m0.z + dz * t;
            const floor = Math.min(-1, H(cx, cz)) - .5;
            const sec = { c: V(cx, top, cz), L: V(cx + nx * 3.6, top, cz + nz * 3.6), R: V(cx - nx * 3.6, top, cz - nz * 3.6), Lf: V(cx + nx * 8, floor, cz + nz * 8), Rf: V(cx - nx * 8, floor, cz - nz * 8) };
            if (pv) {
              const sh_ = .88 + .2 * hash(k + 200);
              tr('sett'); quadC(pv.L, sec.L, sec.R, pv.R, col('#a8a296', sh_));                 // the deck
              tr('ashlar', SEA);
              quadC(pv.Lf, sec.Lf, sec.L, pv.L, col('#8a857c', sh_));               // the slopes
              quadC(sec.Rf, pv.Rf, pv.R, sec.R, col('#8a857c', sh_));
              tr('ashlar'); S.color('#9a958c'); S.beam(V(pv.L.x - nx * .45, top, pv.L.z - nz * .45), V(sec.L.x - nx * .45, top, sec.L.z - nz * .45), .8, 2.4);   // the parapet
              // riprap at the waterline, both sides
              tr('cliff');
              for (const s of [-1, 1]) for (let j = 0; j < 2; j++) {
                const hh = h2(k * 2 + j, s + 5), w = 1.6 + 1.4 * hh, bx = cx + nx * s * (5.6 + 1.2 * hh) - ux * j * 2, bz = cz + nz * s * (5.6 + 1.2 * hh) - uz * j * 2;
                S.color(col('#7f7a72', .8 + .3 * hh)); S.box(bx, -1.2 + hh * .6, bz, w, 1.6 + hh, w * (.8 + .4 * h2(j, k)), hh * 3);
              }
            }
            pv = sec;
          }
          // the end: a round head, the light tower (white, a green band, a lit lantern)
          tr('ashlar', SEA); S.color('#9a958c'); S.cylinder(m1.x, Math.min(-1, H(m1.x, m1.z)) - .5, m1.z, 6, top + .5 - Math.min(-1, H(m1.x, m1.z)), 14, 4.2);
          S.color('#a8a296'); S.cylinder(m1.x, top, m1.z, 4.2, .05, 14, 4.2);
          tr('limewash'); S.color('#efe9dc'); S.cylinder(m1.x, top, m1.z, 1.3, 5.5, 12, 1.05);
          tr(null);
          S.color('#2f7a4a'); S.cylinder(m1.x, top + 4.2, m1.z, 1.12, 1.3, 12, 1.05);
          S.color('#2c2f33'); S.cylinder(m1.x, top + 5.5, m1.z, 1.3, .12, 12, 1.3);
          E.color('#7dffb0'); E.cylinder(m1.x, top + 5.62, m1.z, .55, .9, 8);
          S.color('#2f7a4a'); S.cylinder(m1.x, top + 6.52, m1.z, .7, .6, 8, .1);
          glows.push({ x: m1.x, y: top + 6.1, z: m1.z, size: 5, color: '#58ff9a' });
          // bollards along the lee side
          tr('iron');
          for (let k = 2; k < n - 1; k += 3) { const t = k / n, q = { x: m0.x + dx * t - nx * 3, z: m0.z + dz * t - nz * 3 }; S.color('#2c2f33'); S.cylinder(q.x, top, q.z, .2, .5, 8, .17); }
        }
        // the slipway: setts down into the water, a dinghy on it
        {
          const [s0, s1] = slip, dx = s1.x - s0.x, dz = s1.z - s0.z, len = Math.hypot(dx, dz), ux = dx / len, uz = dz / len, nx = -uz, nz = ux;
          const y0 = Math.max(2.4, H(s0.x, s0.z) + .1), y1 = -1.6, ext = 6;
          const e1 = { x: s1.x + ux * ext, z: s1.z + uz * ext }, ye = y1 - (y0 - y1) / len * ext;
          const c = (p, s, y) => V(p.x + nx * s, y, p.z + nz * s);
          tr('sett'); quadC(c(s0, 2.6, y0), c(e1, 2.6, ye), c(e1, -2.6, ye), c(s0, -2.6, y0), col('#b3ada0'));
          tr('ashlar', SEA);
          for (const s of [-2.6, 2.6]) {   // its sides down to the bed
            const a = c(s0, s, y0), b = c(e1, s, ye), ga = Math.min(y0, H(a.x, a.z)) - .5, gb = Math.min(ye, H(b.x, b.z)) - .5;
            if (s > 0) quadC(V(a.x, ga, a.z), V(b.x, gb, b.z), b, a, col('#8f8a81')); else quadC(V(b.x, gb, b.z), V(a.x, ga, a.z), a, b, col('#8f8a81'));
          }
          tr(null);
          const dg = kit('lv_boat5');   // ([2 Dec, QC floating] its keel on the setts: the hull 0.6 m under its origin at this scale)
          if (dg) { const q = { x: s0.x + ux * 2.5, z: s0.z + uz * 2.5 }; appendKit(S, dg, new THREE.Matrix4().compose(V(q.x, y0 - (y0 - y1) / len * 2.5 + .63, q.z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.atan2(ux, uz), 0, 'YXZ')), V(.75, .75, .75))); }
          // lobster pots stacked by the slip
          tr('timber');
          for (let k = 0; k < 6; k++) { const q = c(s0, 4.2 + (k % 3) * .9, 0), y = y0 + Math.floor(k / 3) * .55; S.color(k % 2 ? '#3b4a52' : '#5a4632'); S.box(q.x - ux * 1.5, y, q.z - uz * 1.5, .8, .55, .6, Math.atan2(ux, uz)); }
          keep(s0.x, s0.z, 8);
          tr(null);
        }
        // the quay's lamps: cast-iron posts, a lantern each
        tr('iron');
        for (const ll of l.lamps) {
          const q = P(ll);
          if (!offWay(q.x, q.z, 1.5)) continue;
          const g = H(q.x, q.z);
          S.color('#23272b'); S.cylinder(q.x, g, q.z, .22, .5, 8, .12); S.cylinder(q.x, g + .5, q.z, .08, 3.4, 6, .06);
          S.cylinder(q.x, g + 3.9, q.z, .3, .08, 6, .3); S.pyramid(q.x, g + 4.55, q.z, .5, .35, .5);
          E.color('#ffd58a'); E.box(q.x, g + 3.98, q.z, .4, .57, .4);
          glows.push({ x: q.x, y: g + 4.25, z: q.z, size: 3.4, color: '#ffd9a0' });
        }
        // the boats
        tr(null);
        for (const b of l.boats) {
          let q = P(b.p), bx = b.bow[0], bz = -b.bow[1];   // (the map's north is −z)
          // a moored boat: alongside the quay wall where the terrain's waterline really is (its point on the moved shore,
          // `moor` m out from the wall's face, its bow along the wall) — not at its authored spot, which sat ~25 m off
          if (b.moor) {
            let k = -1, best = Infinity; Q.forEach((p, i) => { if (p.gap) return; const d = Math.hypot(p.x - q.x, p.z - q.z); if (d < best) { best = d; k = i; } });
            if (k >= 0 && best < 60) {
              const p = Q[k], sgn = Math.sign(bx * p.tx + bz * p.tz) || 1;
              q = { x: p.x + p.nx * (.35 + b.moor), z: p.z + p.nz * (.35 + b.moor) }; bx = p.tx * sgn; bz = p.tz * sgn;
            }
          }
          if (H(q.x, q.z) > SEA - .4) continue;   // (not on the shore)
          const g0 = kit(`lv_boat${b.v}`), g1 = kit(`lv_boat${b.v}-lod1`);
          if (!g0) continue;
          const o = new THREE.LOD();
          const bm = host.lvTrimMaterial || host.solidMaterial;   // ([4 Dec] the painted boats' clinker, on the trim sheet)
          o.addLevel(new THREE.Mesh(g0, bm), 0);
          if (g1) o.addLevel(new THREE.Mesh(g1, bm), 140);
          o.position.set(q.x, SEA, q.z); o.rotation.order = 'YXZ'; o.rotation.y = Math.atan2(-bx, -bz);
          o.name = 'Port-Lanterne boat';
          own.push(o);
          boats.push({ o, ph: hash(q.x * .13 + q.z * .07) * TAU, s: .7 + .5 * hash(q.x) });
          glows.push({ x: q.x + bx * 2, y: SEA + 6.5, z: q.z + bz * 2, size: 1.2, color: '#ffe6b8' });   // (a masthead light)
        }
      });
    },

    // ---------------------------------------------------------------- the cliffs, the stacks, la Vive's fall
    lv_coastcliffs(l) {
      counted('cliffs', () => {
        const cl = line(l.coast);
        const D = [-7, -3, 0, 3, 6, 9, 12, 15, 18, 22, 26, 30, 35, 40, 46, 53, 61, 70];
        // each column: the ground across the coast; a cliff where it climbs 20 m within 46 m
        const cols = cl.map((p, i) => {
          const g = D.map((d) => H(p.x - p.nx * d, p.z - p.nz * d));
          const rise = g[g.length - 1] - Math.max(SEA, Math.min(...g));
          let wl = 0; for (let k = 0; k + 1 < D.length; k++) if (g[k] <= SEA + .3 && g[k + 1] > SEA + .3) { wl = D[k] + (D[k + 1] - D[k]) * (SEA + .3 - g[k]) / (g[k + 1] - g[k]); break; }
          return { p, g, cliff: rise > 20, wl };
        });
        const foam = new MeshBuilder();
        const last = D.length - 1;
        // a granite face: joint blocks (a bulge that changes every 2–4 columns and 2 rows), ledges (alternate rows in and
        // out), a little scatter along the coast; the top row on the meadow's edge
        const rockAt = (c, i, k) => {
          const p = c.p, d = D[k];
          const steep = k > 0 && k < last ? Math.min(1, Math.max(0, (c.g[Math.min(last, k + 1)] - c.g[k - 1]) / (D[Math.min(last, k + 1)] - D[k - 1]) - .3)) : 0;
          const block = h2(Math.floor((i + 3 * h2(k >> 1, 7)) / 3), k >> 1);
          const bul = k === last ? 0 : k <= 1 ? 2.4 : (.6 + 3.2 * block + 1.4 * h2(i, k) + (k % 2) * 1.2) * steep + .3;
          const y = k === last ? c.g[k] + .05 : Math.max(-3.5, c.g[k]) + (k > 1 ? (h2(i, k + 9) - .5) * 1.4 * steep : 0);
          const along = k > 1 && k < last ? (h2(i + 11, k) - .5) * 2.2 : 0;
          return { v: V(p.x - p.nx * (d - bul) + p.tx * along, y, p.z - p.nz * (d - bul) + p.tz * along), y, steep, block };
        };
        const rockCol = (r, i, k) => {
          const y = r.y;
          if (y < SEA + 2.5) return col('#3b3a35', .9 + .2 * h2(i, k));
          if (y < SEA + 6) return mix('#3b3a35', '#85817a', (y - SEA - 2.5) / 3.5);
          if (k === last) return col('#6f8a46', .95 + .1 * h2(i, k));
          // granite greys by block, darker joints and rain streaks; lichen (ochre, grey-green) in small patches, more
          // toward the top; the odd white streak of guano under a ledge
          const c = mix('#86837d', '#9c988f', r.block).multiplyScalar(.84 + .2 * h2(i, k + 1));
          if (h2(i, 99) > .78) c.multiplyScalar(.75);
          const lic = h2(i, Math.floor(y / 3) + 50), hi = Math.min(1, y / 80);
          if (lic > .93 - .12 * hi) c.lerp(new THREE.Color('#b8923a'), .4);
          else if (lic < .08 + .06 * hi) c.lerp(new THREE.Color('#8e9878'), .35);
          else if (lic > .5 && lic < .52) c.lerp(new THREE.Color('#e4e0d4'), .45);
          return c;
        };
        // [pass 3] The face is shaded smooth (user review: "still faceted"): each grid vertex takes its normal from its neighbours' positions (the
        // columns either side along the coast, the rows above and below), a fifth of the quad's own flat normal kept so the joint blocks still
        // read as blocks; every quad is split into four at its centre (the average of its corners, the bulge's midpoint) so a ledge is a rolled
        // edge, not a step.
        const RC = new Map(), R = (i, k) => { const key = i * 64 + k; if (!RC.has(key)) RC.set(key, rockAt(cols[i], i, k)); return RC.get(key); };
        const nrm = (i, k) => {
          const i0 = Math.max(0, i - 1), i1 = Math.min(cols.length - 1, i + 1), k0 = Math.max(0, k - 1), k1 = Math.min(last, k + 1);
          const T = new THREE.Vector3().subVectors(R(i1, k).v, R(i0, k).v), U = new THREE.Vector3().subVectors(R(i, k1).v, R(i, k0).v);
          return T.cross(U).normalize();
        };
        const flatN = (A, B, Dd) => new THREE.Vector3().subVectors(B, A).cross(new THREE.Vector3().subVectors(Dd, A)).normalize();
        const mixN = (sm, fl) => sm.clone().multiplyScalar(.8).addScaledVector(fl, .2).normalize();
        const emit = (V4, C4, N4) => {
          const b0 = S.count;
          for (let j = 0; j < 4; j++) { S.cur.color = [C4[j].r, C4[j].g, C4[j].b]; S.vertex(V4[j].x, V4[j].y, V4[j].z, N4[j].x, N4[j].y, N4[j].z); }
          S.tri(b0, b0 + 1, b0 + 2); S.tri(b0, b0 + 2, b0 + 3);
        };
        // a quad A B C D (A→B along the coast, A→D up the rows) with a corner colour and normal each, as four smaller ones about its middle
        const quad4 = (A, B, C, Dd, ca, cb, cc, cd, na, nb, nc, nd) => {
          const fl = flatN(A, B, Dd), n0 = mixN(na, fl), n1 = mixN(nb, fl), n2 = mixN(nc, fl), n3 = mixN(nd, fl);
          const mid = (p, q) => p.clone().add(q).multiplyScalar(.5), M = A.clone().add(B).add(C).add(Dd).multiplyScalar(.25);
          M.addScaledVector(fl, .35 * (A.distanceTo(C) > 4 ? 1 : .5));   // (the middle pushed out a little: a rolled, pillowed face)
          const AB = mid(A, B), BC = mid(B, C), CD = mid(C, Dd), DA = mid(Dd, A);
          const cm = (p, q) => p.clone().lerp(q, .5), cM = ca.clone().add(cb).add(cc).add(cd).multiplyScalar(.25);
          const nM = mixN(n0.clone().add(n1).add(n2).add(n3).normalize(), fl), nAB = mixN(n0.clone().add(n1).normalize(), fl), nBC = n1.clone().add(n2).normalize(), nCD = n2.clone().add(n3).normalize(), nDA = n3.clone().add(n0).normalize();
          emit([A, AB, M, DA], [ca, cm(ca, cb), cM, cm(cd, ca)], [n0, nAB, nM, nDA]);
          emit([AB, B, BC, M], [cm(ca, cb), cb, cm(cb, cc), cM], [nAB, n1, nBC, nM]);
          emit([M, BC, C, CD], [cM, cm(cb, cc), cc, cm(cc, cd)], [nM, nBC, n2, nCD]);
          emit([DA, M, CD, Dd], [cm(cd, ca), cM, cm(cc, cd), cd], [nDA, nM, nCD, n3]);
        };
        let ra = null;
        for (let i = 0; i + 1 < cols.length; i++) {
          tr('cliff', SEA);   // (the granite's big slabs, the wet foot at the sea's level: surf-dark and weeded below, damp above)
          const a = cols[i], b = cols[i + 1];
          if (!a.cliff || !b.cliff) { ra = null; continue; }
          ra ||= D.map((_, k) => R(i, k));
          const rb = D.map((_, k) => R(i + 1, k));
          const ca = ra.map((r, k) => rockCol(r, i, k)), cb = rb.map((r, k) => rockCol(r, i + 1, k));
          for (let k = 0; k + 1 < D.length; k++) {
            // (only the steep part: the meadow above and the sea floor below are the terrain's)
            if (k > 1 && ra[k].steep < .05 && rb[k].steep < .05 && ra[k + 1].steep < .05 && rb[k + 1].steep < .05) continue;
            quad4(ra[k].v, rb[k].v, rb[k + 1].v, ra[k + 1].v, ca[k], cb[k], cb[k + 1], ca[k + 1], nrm(i, k), nrm(i + 1, k), nrm(i + 1, k + 1), nrm(i, k + 1));   // (facing the sea)
          }
          ra = rb;
          // boulders at the foot
          if (i % 2 === 0) for (let j = 0; j < 2; j++) {
            const hh = h2(i, j + 30), d = a.wl - 1 - 5 * hh, x = a.p.x - a.p.nx * d + a.p.tx * j * 3, z = a.p.z - a.p.nz * d + a.p.tz * j * 3, w = 1.4 + 3 * hh * hh;
            // ([2 Dec, QC floating] its foot at the lowest of the ground under it — the cliff's foot is steep — down to 12 m)
            const r = w * .9, gF = Math.min(SEA - .6, Math.max(-12, Math.min(H(x, z), H(x + r, z), H(x - r, z), H(x, z + r), H(x, z - r))) - .5);   // (and its foot always in the surf: on the cliff's foot the drawn ground can sit metres under the sampled)
            tr('granite', SEA); S.color(col('#5f5c55', .85 + .3 * h2(j, i))); S.box(x, gF, z, w, Math.max(1.2, SEA - gF + w * .5), w * (.7 + .5 * h2(i, j)), hh * 4);
          }
          // the foam: [pass 3] from inside the rock's foot (its bulge hides the start) out 17 m, the strip's v 0 at the start; the surf's own
          // bands (foamMaterial) run in on it and break at the rock
          // (where the DRAWN rock meets the sea: the first grid row up to the sea's level, bulge and ledges included — the terrain's waterline `wl`
          //  sits metres off it, so pass 2's strip lay out in open water or under the stone and the foot showed no surf)
          const wp = (c, i2) => {
            for (let k = 0; k + 1 < D.length; k++) { const r0 = R(i2, k), r1 = R(i2, k + 1); if (r0.y < SEA + .3 && r1.y >= SEA + .3) { const t = (SEA + .3 - r0.y) / Math.max(1e-3, r1.y - r0.y); return { x: r0.v.x + (r1.v.x - r0.v.x) * t - c.p.nx * 0, z: r0.v.z + (r1.v.z - r0.v.z) * t }; } }
            return { x: c.p.x - c.p.nx * c.wl, z: c.p.z - c.p.nz * c.wl };
          };
          const wa = wp(a, i), wb = wp(b, i + 1);
          const fa = { x: wa.x - a.p.nx * .6, z: wa.z - a.p.nz * .6 }, fb = { x: wb.x - b.p.nx * .6, z: wb.z - b.p.nz * .6 };
          const oa = { x: fa.x + a.p.nx * 17, z: fa.z + a.p.nz * 17 }, ob = { x: fb.x + b.p.nx * 17, z: fb.z + b.p.nz * 17 };
          const base = foam.count, ua = i * 6, ub = ua + 6;
          foam.vertex(fa.x, SEA + .08, fa.z, 0, 1, 0, ua, 0); foam.vertex(fb.x, SEA + .08, fb.z, 0, 1, 0, ub, 0);
          foam.vertex(ob.x, SEA + .08, ob.z, 0, 1, 0, ub, 1); foam.vertex(oa.x, SEA + .08, oa.z, 0, 1, 0, ua, 1);
          foam.tri(base, base + 2, base + 1); foam.tri(base, base + 3, base + 2);
          // [pass 3] and a skirt up the rock itself (v 10 at the sea's level, 11 at 2.8 m): the surge's white water climbing the face — seen at a grazing
          // angle the flat strip is a pixel or two, this is what shows from the road and the water
          const sk = foam.count, kx = a.p.nx * .25, kz = a.p.nz * .25, lx = b.p.nx * .25, lz = b.p.nz * .25;
          foam.vertex(wa.x + kx, SEA - .1, wa.z + kz, 0, 1, 0, ua, 10); foam.vertex(wb.x + lx, SEA - .1, wb.z + lz, 0, 1, 0, ub, 10);
          foam.vertex(wb.x + lx, SEA + 2.8, wb.z + lz, 0, 1, 0, ub, 11); foam.vertex(wa.x + kx, SEA + 2.8, wa.z + kz, 0, 1, 0, ua, 11);
          foam.tri(sk, sk + 2, sk + 1); foam.tri(sk, sk + 3, sk + 2);
        }
        // the sea stacks, each with a ring of foam
        for (const s of l.stacks) {
          const q = P(s.p), g = kit(`lv_stack${s.v}`);
          if (!g) continue;
          // ([pass 2] the stacks are granite on the sheet's cliff cell, wet and weeded at the sea's level like the cliffs they stood in)
          tr('cliff', SEA); const sb0 = S.count; appendKit(S, g, placeAt(q.x, SEA - .35, q.z, s.yaw * Math.PI / 180, s.s));
          if (S.extra?.aTrim) for (let i = sb0; i < S.count; i++) S.extra.aTrim.data[(i - (S.base || 0)) * 2 + 1] = SEA;   // ([mobile load] (number − base): mesh-builder.js compact)
          // [pass 3] the ring starts inside the rock's flare (r0 .72) and runs 20 m out; v 1 - the surf bands break on the stone and spread outward
          const r0 = [9, 7, 5.5][s.v - 1] * s.s * .72, n = 28, base = foam.count;
          for (let k = 0; k <= n; k++) {
            const t = k / n * TAU;
            foam.vertex(q.x + Math.cos(t) * r0, SEA + .08, q.z + Math.sin(t) * r0, 0, 1, 0, k * 4, 0);
            foam.vertex(q.x + Math.cos(t) * (r0 + 11 + 2 * s.v), SEA + .08, q.z + Math.sin(t) * (r0 + 11 + 2 * s.v), 0, 1, 0, k * 4, 1);   // ([pass 4] 11–17 m, was 20–32: the swash and the lace's body were a band of a 20 m ring, much of it inside the flare — now twice as wide on the water outside it)
            if (k) { const a = base + 2 * (k - 1); foam.tri(a, a + 1, a + 3); foam.tri(a, a + 3, a + 2); }
          }
        }
        waterfall(l.fall.map(P), foam);
        if (foam.count) {
          const m = new THREE.Mesh(host.own(foam.geometry()), host.own(foamMaterial(uTime, uDay)));
          m.name = 'Coast foam'; m.renderOrder = 2; own.push(m);
        }
      });
    },

    // ---------------------------------------------------------------- the night market
    lv_market(l) {
      counted('market', () => {
        let prev = null, k = 0;
        for (let i = 0; i < l.stalls.length; i++) {
          const q = P(l.stalls[i]), f = P(l.face[i]);
          if (!offWay(q.x, q.z, 3.5) || H(q.x, q.z) < 1) { prev = null; continue; }
          const g = H(q.x, q.z), yaw = Math.atan2(f.x - q.x, f.z - q.z);
          const st = kit(`lv_stall${1 + (k++ % 3)}`);
          if (st) appendKit(S, st, placeAt(q.x, g, q.z, yaw));
          else { S.color('#8a6a48'); S.box(q.x, g, q.z, 3.2, 1, 2, yaw); }
          // a lantern under the awning
          const fx = Math.sin(yaw), fz = Math.cos(yaw);
          E.color('#ffcf7a'); E.box(q.x + fx * .6, g + 2.05, q.z + fz * .6, .25, .35, .25);
          glows.push({ x: q.x + fx * .6, y: g + 2.2, z: q.z + fz * .6, size: 2.6, color: '#ffcf8a' });
          // a table and two benches in front, toward the road
          const tq = { x: q.x + fx * 4.5 + fz * 1.2, z: q.z + fz * 4.5 - fx * 1.2 }, tg = H(tq.x, tq.z);
          if (offWay(tq.x, tq.z, 2)) {
            tr('timber'); S.color('#7a5c3c'); S.box(tq.x, tg + .72, tq.z, 2.2, .06, .8, yaw + Math.PI / 2);
            for (const s of [-.75, .75]) { S.box(tq.x + fz * s * 1.2, tg, tq.z - fx * s * 1.2, .08, .72, .7, yaw); }
            for (const s of [-.75, .75]) S.box(tq.x + fx * s, tg + .42, tq.z + fz * s, 2.2, .05, .3, yaw + Math.PI / 2);
          }
          tr(null);
          // string lights from the last stall's post to this one's: a sagging wire, bulbs
          const top = { x: q.x - fz * 1.6, y: g + 3.4, z: q.z + fx * 1.6 };
          S.color('#3a2e22'); S.beam(V(top.x, g, top.z), V(top.x, top.y + .2, top.z), .1, .1);
          if (prev && Math.hypot(prev.x - top.x, prev.z - top.z) < 22) {
            const n = 10;
            for (let j = 0; j < n; j++) {
              const t0 = j / n, t1 = (j + 1) / n, sag = (t) => -1.1 * 4 * t * (1 - t);
              const a = V(prev.x + (top.x - prev.x) * t0, prev.y + (top.y - prev.y) * t0 + sag(t0), prev.z + (top.z - prev.z) * t0);
              const b = V(prev.x + (top.x - prev.x) * t1, prev.y + (top.y - prev.y) * t1 + sag(t1), prev.z + (top.z - prev.z) * t1);
              S.color('#222222'); S.beam(a, b, .03, .03);
              const bc = ['#ffd27a', '#ff9a6a', '#fff0c0', '#9fd8ff'][j % 4];
              E.color(bc); E.box(b.x, b.y - .2, b.z, .14, .2, .14);
              if (j % 2) glows.push({ x: b.x, y: b.y - .12, z: b.z, size: 1.1, color: bc });
            }
          }
          prev = top;
          keep(q.x, q.z, 6);
        }
      });
    },

    // ---------------------------------------------------------------- spectators on the finish ramp
    lv_crowd(l) {
      counted('crowd', () => {
        crowdSpec = l;
      });
    },
  };

  let crowdSpec = null;

  function addBeam(x, y, z) {
    // two soft cones, back to back, from the lantern out ~320 m; additive, no depth write, their own group (turned)
    const len = 320, r1 = 22, seg = 18, pos = [], uv = [], idx = [];
    for (const s of [1, -1]) {
      const base = pos.length / 3;
      for (let k = 0; k <= seg; k++) {
        const a = k / seg * TAU, ca = Math.cos(a), sa = Math.sin(a);
        pos.push(s * .4, ca * .8, sa * .8); uv.push(k / seg, 0);
        pos.push(s * len, ca * r1 - len * .02, sa * r1); uv.push(k / seg, 1);
      }
      for (let k = 0; k < seg; k++) { const a = base + 2 * k; idx.push(a, a + 1, a + 3, a, a + 3, a + 2); }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere();
    const mat = host.own(new THREE.ShaderMaterial({
      uniforms: { uI: { value: 0 }, uCol: { value: new THREE.Color('#fff2cc') } },
      vertexShader: `varying float vT; varying vec3 vN; varying vec3 vV; varying vec3 vL;
        void main() { vT = uv.y; vec4 w = modelMatrix * vec4(position, 1.0); vN = normalize(mat3(modelMatrix) * normal); vV = normalize(cameraPosition - w.xyz);
          vL = normalize(mat3(modelMatrix) * vec3(sign(position.x), 0.0, 0.0)); gl_Position = projectionMatrix * viewMatrix * w; }`,
      fragmentShader: `uniform float uI; uniform vec3 uCol; varying float vT; varying vec3 vN; varying vec3 vV; varying vec3 vL;
        void main() { float edge = pow(abs(dot(normalize(vN), normalize(vV))), 1.6);
          float fall = pow(1.0 - vT, 2.2) * (0.25 + 0.75 * smoothstep(0.0, 0.04, vT));
          float toward = 1.0 + 3.0 * pow(max(0.0, dot(-normalize(vV), vL)), 24.0);
          float a = uI * edge * fall * 0.9 * toward; gl_FragColor = vec4(uCol * a, a); }`,
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false,
    }));
    const m = new THREE.Mesh(host.own(g), mat);
    m.position.set(x, y, z); m.name = 'Phare des Brumes beam'; m.renderOrder = 6; m.visible = (host.night?.value || 0) > .12; mat.uniforms.uI.value = Math.max(0, ((host.night?.value || 0) - .12) / .88); m.frustumCulled = false;
    own.push(m); beams.push({ m, mat });
  }

  function waterfall(pts, foam) {
    // la Vive: from its last point on, along its run to the sea: the lip where the ground first drops 6 m in 3; the water
    // a strip from 20 m above the lip over it, falling (a parabola) and hugging the face, into the cove
    if (pts.length < 3) return;
    const [p0, p1, p2] = pts, dx = p2.x - p1.x, dz = p2.z - p1.z, dl = Math.hypot(dx, dz), ux = dx / dl, uz = dz / dl, nx = -uz, nz = ux;
    let lip = null;
    for (let s = 0; s < dl; s += 1) if (H(p1.x + ux * (s + 3), p1.z + uz * (s + 3)) < H(p1.x + ux * s, p1.z + uz * s) - 6) { lip = s; break; }
    if (lip === null) return;
    const yLip = H(p1.x + ux * lip, p1.z + uz * lip) + .35;
    const rows = [];
    for (let s = Math.max(0, lip - 20); s <= lip; s += 4) rows.push({ s, y: H(p1.x + ux * s, p1.z + uz * s) + .35, w: 8 });
    let foot = null;
    for (let u = 1; u < 80; u += 1.5) {
      const t = u / 3.2, y = Math.max(yLip - 4.9 * t * t, H(p1.x + ux * (lip + u), p1.z + uz * (lip + u)) + 1.2);
      rows.push({ s: lip + u, y: Math.max(SEA, y), w: 8 + Math.min(8, (yLip - y) * .07) });
      if (y <= SEA + .2) { foot = lip + u; break; }
    }
    if (foot === null) foot = rows[rows.length - 1].s;
    // the strip (its own mesh: the falling water's shader), v along it in metres of drop + run
    const W = new MeshBuilder();
    let acc = 0, prev = null;
    for (const r of rows) {
      const cx = p1.x + ux * r.s, cz = p1.z + uz * r.s;
      if (prev) acc += Math.hypot(r.s - prev.s, r.y - prev.y);
      const i = W.count;
      W.vertex(cx + nx * r.w / 2, r.y, cz + nz * r.w / 2, -ux, .3, -uz, 0, acc);
      W.vertex(cx - nx * r.w / 2, r.y, cz - nz * r.w / 2, -ux, .3, -uz, 1, acc);
      // (the fall's front and its fringe a touch proud of it: two layers read as a thick sheet)
      if (prev) W.tri(i - 2, i, i - 1), W.tri(i - 1, i, i + 1);
      prev = r;
    }
    const wm = new THREE.Mesh(host.own(W.geometry()), host.own(fallMaterial(uTime, uDay)));
    wm.name = 'la Vive waterfall'; wm.renderOrder = 3; own.push(wm);
    // the plunge: foam rings in the cove; spray: crossed soft cards that billow
    const fx = p1.x + ux * foot, fz = p1.z + uz * foot;
    const base = foam.count;
    for (let k = 0; k <= 24; k++) {
      const t = k / 24 * TAU;
      foam.vertex(fx + Math.cos(t) * 2, SEA + .1, fz + Math.sin(t) * 2, 0, 1, 0, k * 3, 0);
      foam.vertex(fx + Math.cos(t) * 26, SEA + .1, fz + Math.sin(t) * 26, 0, 1, 0, k * 3, 1);
      if (k) { const a = base + 2 * (k - 1); foam.tri(a, a + 1, a + 3); foam.tri(a, a + 3, a + 2); }
    }
    const SP = new MeshBuilder();
    for (let k = 0; k < 7; k++) {
      const a = k / 7 * Math.PI + .3, r = 3 + 4 * hash(k + 9), cx = fx + Math.cos(a * 2) * r, cz = fz + Math.sin(a * 2) * r, sz = 14 + 10 * hash(k + 1), y0 = SEA - 1;
      const ex = Math.cos(a) * sz / 2, ez = Math.sin(a) * sz / 2, i = SP.count;
      SP.vertex(cx - ex, y0, cz - ez, 0, 1, 0, 0, k); SP.vertex(cx + ex, y0, cz + ez, 0, 1, 0, 1, k);
      SP.vertex(cx + ex, y0 + sz * 1.1, cz + ez, 0, 1, 0, 1, k + .999); SP.vertex(cx - ex, y0 + sz * 1.1, cz - ez, 0, 1, 0, 0, k + .999);
      SP.tri(i, i + 1, i + 2); SP.tri(i, i + 2, i + 3);
    }
    const sm = new THREE.Mesh(host.own(SP.geometry()), host.own(sprayMaterial(uTime, uDay)));
    sm.name = 'la Vive spray'; sm.renderOrder = 4; own.push(sm);
    for (let s = 0; s <= foot; s += 10) keep(p1.x + ux * s, p1.z + uz * s, 10);
  }

  function buildCrowd(l) {
    // spectators both sides of the ramp's last stretch, thinning away from the top; off the road (≥ 1.5 m from its
    // edge), on the verge's ground; the figures kit's instanced static crowd (one draw), cheering and clapping
    return import('../../life/figures/people.js').then(({ staticCrowdMesh, figureMaterial, randomLook, CLIP, clipRate }) => {
      const rand = randomSequence(4517), list = [];
      for (const side of ['left', 'right']) {
        const pts = l[side].map(P), n = pts.length;
        for (let i = 0; i + 1 < n; i++) {
          const t = i / n, dens = .25 + .75 * t * t;   // (more toward the lighthouse)
          const a = pts[i], b = pts[i + 1], dx = b.x - a.x, dz = b.z - a.z, sl = Math.hypot(dx, dz) || 1;
          for (let j = 0; j < 4; j++) {
            if (rand() > dens * .55) continue;
            const f = rand(), back = rand() * 2.5;
            // (back from the road: the samples are 8 m off the centre; a little scatter outward)
            const ox = (side === 'left' ? 1 : -1) * (-dz / sl), oz = (side === 'left' ? 1 : -1) * (dx / sl);
            const x = a.x + dx * f - ox * back * -1, z = a.z + dz * f - oz * back * -1;
            if (wayD(x, z, 3) < 1.6) continue;
            const g = H(x, z);
            if (Math.abs(H(x + .5, z) - g) > .6 || Math.abs(H(x, z + .5) - g) > .6) continue;   // (not on a steep bank)
            // facing the road
            const yaw = Math.atan2(ox * -1, oz * -1) + (rand() - .5) * .8;
            const clip = [CLIP.cheer, CLIP.clap, CLIP.wave, CLIP.idle, CLIP.cheer][Math.floor(rand() * 5)];
            list.push({ look: randomLook(rand, { kids: .15, jackets: .2 }), x, y: g, z, yaw: yaw + Math.PI, clip, phase: rand(), rate: clipRate(clip) });
          }
        }
      }
      if (!list.length) return;
      // ([perf pass, 8 Dec] near and far figures by distance, as the Pic's, Braise's and Kerbrume's crowds)
      const mat = host.own(figureMaterial(host.uniforms?.uTime || uTime)), pieces = new Map();
      for (const p of list) { const k = `${Math.floor(p.x / 200)},${Math.floor(p.z / 200)}`; (pieces.get(k) || pieces.set(k, []).get(k)).push(p); }
      for (const people of pieces.values()) {
        const near = staticCrowdMesh(people, mat, 'Montée du Phare crowd'), far = staticCrowdMesh(people, mat, 'Montée du Phare crowd (far)', 'far');
        for (const m of [near, far]) { host.own(m.geometry); host.group.add(m); }
        const c = near.boundingSphere.center;
        (host.distanceLods ||= []).push({ x: c.x, z: c.z, r: near.boundingSphere.radius, bands: [[near, 0, 260], [far, 260, 1600]] });
      }
      tris.crowd = list.length;
    }).catch((err) => console.warn(`Long Valley crowd: ${err.message}`));
  }

  let lastNight = -1;
  function applyNight(v) {
    lastNight = v; uNight.value = v; uDay.value = 1 - .75 * v;
    lampMat.color.setScalar(.45 + 1.6 * v);
    for (const b of beams) { b.mat.uniforms.uI.value = Math.max(0, (v - .12) / .88); b.m.visible = v > .12; }
  }

  return {
    models,
    tris,
    finish() {
      if (E.count) { const m = new THREE.Mesh(host.own(E.geometry()), lampMat); m.name = 'Coast lamps'; own.push(m); tris.lamps = E.i.length / 3; }
      for (const o of own) host.group.add(o);
      if (crowdSpec) buildCrowd(crowdSpec);
    },
    tick(time) {
      uTime.value = time;
      // (the night as the scene has it: setNight may not be called on every path — follow host.night)
      const nv = host.night?.value;
      if (nv !== undefined && nv !== lastNight) applyNight(nv);
      for (const b of beams) b.m.rotation.y = -time * TAU / 10;
      for (const b of boats) {
        const t = time * b.s + b.ph;
        b.o.position.y = SEA - .05 + .12 * Math.sin(t * 1.1);
        b.o.rotation.z = .045 * Math.sin(t * .9 + 1.3);
        b.o.rotation.x = .02 * Math.sin(t * .7);
      }
    },
    setNight(v) { applyNight(v); },
  };
}

// ---------------------------------------------------------------- materials
const NOISE = HASH_GLSL + 'float vn(vec2 p) { return vn2(p); }';   // (the shared sin-free value noise)

/**
 * The surf at the cliffs' feet and round the stacks: v 0 at the rock, 1 out at sea. [pass 2] The foam's lace is the sheet's foam cell
 * (cell 19, scrolled with the swell: one read — the noise stands in on Light), in bands that run in on the swell and break on the rock
 * in a bright swash line; wider and brighter than pass 1's (it was a faint grey rim, not a surf line).
 */
function foamMaterial(uTime, uDay) {
  return new THREE.ShaderMaterial({
    uniforms: { uTime, uDay, ...trimUniforms() },
    vertexShader: `varying vec2 vUv; varying vec2 vW; void main() { vUv = uv; vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `uniform float uTime; uniform float uDay; varying vec2 vUv; varying vec2 vW; ${NOISE}
      ${TRIM_GLSL}
      void main() {
        float n = vn(vW * 0.35 + vec2(uTime * 0.05, 0.0)) * 0.6 + vn(vW * 1.3) * 0.4;
        if (vUv.y > 5.) {
          // the skirt up the rock: the surge climbs and falls (a different phase along the coast), ragged at the top, streaming down
          float h = vUv.y - 10.;
          float reach = .3 + .6 * (.5 + .5 * sin(uTime * 1.25 + vUv.x * .55 + n * 4.));
          float rag = n * .35 + .65 * vn(vec2(vUv.x * 2.3, h * 4. - uTime * .8));
          float ak = smoothstep(reach + .15, reach - .25, h + (rag - .5) * .35) * (.65 + .35 * vn(vec2(vUv.x * 5., uTime * .5)));
          vec3 sc = mix(vec3(.82, .9, .93), vec3(.99, .995, 1.), rag) * uDay;
          gl_FragColor = vec4(pow(sc, vec3(2.2)), clamp(ak, 0., 1.) * .92);
          #include <colorspace_fragment>
          return;
        }
        vec2 uv = vW * .3 + vec2(uTime * .035, uTime * .02) + vec2(n * .15);
        float lace = n;
        if (uTrimLevel > .5) { BfTrim t = bfTrimReadCap(19, uv, dFdx(uv), dFdy(uv), 3.); lace = clamp(t.mul.r * .5 + .06, 0., 1.); }
        // [pass 3] the surf: three wave fronts a strip run in from the sea and break on the rock, each its own phase along the coast (vUv.x) and
        // brightest as it meets the stone; the swash left behind is a bright wet line at the foot; the undertow a dark teal band outside it
        float run = 0.;
        for (int k = 0; k < 3; k++) {
          float ph = fract(uTime * .085 + float(k) / 3. + vUv.x * .004 + n * .08);
          float pos = 1. - ph;                                   // from the sea (1) in to the rock (0)
          float w = .045 + .05 * pos;
          float fr = exp(-(vUv.y - (.03 + .8 * pos * pos)) * (vUv.y - (.03 + .8 * pos * pos)) / (w * w));
          run = max(run, fr * (.55 + .45 * (1. - pos)) * (.6 + .5 * lace) * smoothstep(0., .06, ph) * (1. - smoothstep(.82, 1., ph)));
        }
        float swash = (1.0 - smoothstep(0.0, 0.2 + .09 * sin(uTime * .9 + n * 5.), vUv.y)) * (.8 + .2 * lace);   // the wave's break on the rock
        float body = (1.0 - smoothstep(0.0, .6, vUv.y)) * smoothstep(0.34, 0.66, lace * .9 + .1 * sin(vUv.y * 9. - uTime * 1.1 + n * 3.) + .3) * .8;
        float a = clamp(max(max(swash, run), body), 0., 1.) * smoothstep(0.0, 0.015, vUv.y + 0.01) * (1. - smoothstep(.9, 1., vUv.y));
        // (against the pale low-sun sea the white lace alone vanishes: a darker, teal undertow band just outside it gives it something to stand on)
        float under = smoothstep(.04, .24, vUv.y) * (1. - smoothstep(.5, 1., vUv.y)) * (.4 + .6 * n) * .38;
        vec3 fc = mix(vec3(.08, .22, .28) * uDay, vec3(.99, .995, 1.) * uDay, clamp(a * 1.5, 0., 1.));
        gl_FragColor = vec4(pow(fc, vec3(2.2)), max(a * .97, under));   // (display values out as linear: the canvas and the post pass's target agree)
        #include <colorspace_fragment>
      }`,
    transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, side: THREE.DoubleSide,   // (the stacks' rings wind the other way: pass 1's were back-face culled, and the surf never showed round them)
  });
}

/** Falling water: streaks running down (v: metres along the fall), whiter in the middle, a soft edge. */
function fallMaterial(uTime, uDay) {
  return new THREE.ShaderMaterial({
    uniforms: { uTime, uDay },
    vertexShader: `varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `uniform float uTime; uniform float uDay; varying vec2 vUv; ${NOISE}
      void main() {
        float s = vn(vec2(vUv.x * 14.0, vUv.y * 0.12 - uTime * 1.6)) * 0.6 + vn(vec2(vUv.x * 40.0, vUv.y * 0.4 - uTime * 3.0)) * 0.4;
        float side = smoothstep(0.0, 0.18, vUv.x) * smoothstep(1.0, 0.82, vUv.x);
        vec3 c = mix(vec3(0.62, 0.78, 0.80), vec3(0.97, 0.99, 1.0), smoothstep(0.3, 0.75, s));
        gl_FragColor = vec4(c * uDay, side * (0.55 + 0.4 * s));
      }`,
    transparent: true, depthWrite: false, side: THREE.DoubleSide,
  });
}

/** The spray over the plunge: soft billowing cards. */
function sprayMaterial(uTime, uDay) {
  return new THREE.ShaderMaterial({
    uniforms: { uTime, uDay },
    vertexShader: `varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `uniform float uTime; uniform float uDay; varying vec2 vUv; ${NOISE}
      void main() {
        float k = floor(vUv.y); vec2 p = vec2(vUv.x, fract(vUv.y));
        float r = length((p - vec2(0.5, 0.35)) * vec2(1.0, 0.8));
        float n = vn(p * 5.0 + vec2(k * 3.1, -uTime * 0.6)) * 0.7 + vn(p * 11.0 - vec2(0.0, uTime)) * 0.3;
        float a = smoothstep(0.5, 0.05, r) * (0.3 + 0.7 * n) * (0.6 + 0.4 * sin(uTime * 1.7 + k * 2.3));
        gl_FragColor = vec4(vec3(0.95, 0.97, 0.98) * uDay, a * 0.5);
      }`,
    transparent: true, depthWrite: false, side: THREE.DoubleSide,
  });
}
