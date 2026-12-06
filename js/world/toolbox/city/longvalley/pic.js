// Long Valley — the PIC DES BRUMES (5 Dec 2026; see index.js), placed by tools/longvalley/placements/pic.py:
//
//   lv_pic   the summit climb's dressing out of Kerbrume (user: "small villages, gradually more alpine … snowy, rugged
//            rocks, pine trees, snow banks and bluffs"):
//            · the villages' farm edge — the alps pack's crosses, fountain troughs, fences, dry-stone walls, hay bales
//              and logs, and the valley kit's fountain and wayside cross (models/longvalley/valley.json, as Pommeraye's)
//            · above the snow line: plough banks either side of the road, orange-and-black marker poles, snow-dusted
//              conifers (the alps pack's spruce, fir and arolle, dwarf mountain pine higher up), granite bluffs (the
//              red-rock RockBuilder, lathed in grey with snow on their tops), the alps pack's gneiss boulders and scree
//            · the summit: an old watchtower (Osnabrück's Bucksturm, from the Kerbrume kit), a ring of standing stones
//              round it, cairns on the loop's edges, the KOM banner (models/longvalley/high.json lv_kom) over the line
//   (the Tunnel des Neiges is valley.js's lv_tunnel, the rail tunnel's portals, lining and lid as they are)
//
// The ground's snow and bare rock are the ground shader's (materials/graph-ground.js SNOW: profile.snow); this adds
// what stands on it. Every height is read at run time (L.heightAt, the graph's deck samples); everything goes into the
// landmarks' solid builder (ctx.S, one draw), nothing of its own.
import * as THREE from '../../../../../vendor/three.js';
import { appendKit, placeAt } from '../kit-loader.js';
import { makeAlpsPack } from '../../packs/alps.js';
import { RockBuilder } from '../../landscape/redrock.js';
import { setTrim } from '../../materials/lv-trim.js';

const TAU = Math.PI * 2;
const hash = (k) => { const s = Math.sin(k * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); };
const sstep = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const C = (hex) => new THREE.Color(hex);
const SNOW = C('#eef2f7'), SNOW_SH = C('#cfd9e6'), SLUSH = C('#9a9890');
const GRANITE = [C('#7d7a74'), C('#8c8881'), C('#6e6b66'), C('#96918a')];
/** The climb's roads (the lines the dressing follows; placements/pic.py CLIMB). */
export const PIC_ROADS = /^(Route de la Brume|Combe de Fer|Route des Granges|Montée du Haut-Col|Corniche des Neiges|Montée du Pic|Boucle du Pic)/;

export function picModels(ctx) {
  const { S, local, L, host } = ctx;
  const tris = {};
  const H = (x, z) => L.heightAt(x, z);
  const offWay = (x, z, r) => (L.wayDist ? L.wayDist(x, z, r + 2) >= r : true);
  const kitG = (name) => host.kits?.get(name) || null;
  const count = (label, f) => { const s0 = S.i.length; f(); tris[label] = (tris[label] || 0) + (S.i.length - s0) / 3; };
  let pack = null;
  const alps = () => (pack ||= makeAlpsPack({}));
  const _m = new THREE.Matrix4(), _n3 = new THREE.Matrix3(), _v = new THREE.Vector3(), _nv = new THREE.Vector3();

  /** An alps-pack piece into S, its upward faces dusted with `snow` (0–1) — the snow on the boughs. */
  const _st = new THREE.Matrix4();
  const put = (name, x, y, z, yaw = 0, scale = 1, snow = 0, tint = 1, slim = 1) => {
    const g = alps()[name]; if (!g) return 0;
    _m.copy(placeAt(x, y, z, yaw, scale)); if (slim !== 1) _m.multiply(_st.makeScale(slim, 1, slim)); _n3.getNormalMatrix(_m);
    const P = g.attributes.position, N = g.attributes.normal, Cc = g.attributes.color, base = S.count;
    for (let i = 0; i < P.count; i++) {
      _v.fromBufferAttribute(P, i).applyMatrix4(_m); _nv.fromBufferAttribute(N, i).applyMatrix3(_n3).normalize();
      const w = snow * .6 * sstep(.35, .85, _nv.y) * (.7 + .3 * hash(i * .37 + x));   // (a dusting: the boughs stay green under it)
      S.cur.color = [(Cc.getX(i) * tint) * (1 - w) + SNOW.r * w, (Cc.getY(i) * tint) * (1 - w) + SNOW.g * w, (Cc.getZ(i) * tint) * (1 - w) + SNOW.b * w];
      S.vertex(_v.x, _v.y, _v.z, _nv.x, _nv.y, _nv.z);
    }
    for (let i = 0; i + 2 < P.count; i += 3) S.tri(base + i, base + i + 1, base + i + 2);
    return P.count / 3;
  };
  /** A RockBuilder's triangles into S, flat-shaded, each face turned out from (ax, ay, az). */
  const putRock = (R, ax, ay, az) => {
    const p = R.pos, c = R.col, I = R.idx, A = new THREE.Vector3(), B = new THREE.Vector3(), D = new THREE.Vector3(), n = new THREE.Vector3(), e1 = new THREE.Vector3(), e2 = new THREE.Vector3();
    for (let t = 0; t + 2 < I.length; t += 3) {
      let [a, b, d] = [I[t], I[t + 1], I[t + 2]];
      A.fromArray(p, a * 3); B.fromArray(p, b * 3); D.fromArray(p, d * 3);
      n.crossVectors(e1.subVectors(B, A), e2.subVectors(D, A)); if (n.lengthSq() < 1e-10) continue; n.normalize();
      const cx = (A.x + B.x + D.x) / 3 - ax, cy = (A.y + B.y + D.y) / 3 - ay, cz = (A.z + B.z + D.z) / 3 - az;
      if (n.x * cx + n.y * cy + n.z * cz < 0) { [b, d] = [d, b]; n.negate(); }
      const base = S.count;
      for (const k of [a, b, d]) { S.cur.color = [c[k * 3], c[k * 3 + 1], c[k * 3 + 2]]; S.vertex(p[k * 3], p[k * 3 + 1], p[k * 3 + 2], n.x, n.y, n.z); }
      S.tri(base, base + 1, base + 2);
    }
  };

  const models = {
    lv_pic(l) {
      setTrim(S, null);
      const line = l.snowLineM ?? 1000, full = l.snowFullM ?? 1140;
      const snowAt = (y) => sstep(line - 60, full, y);
      const edges = (L.edges || []).filter((e) => PIC_ROADS.test(e.name || ''));
      const wOf = (e) => (L.wOf ? L.wOf(e) : 7);
      const inDeck = (e, i) => (e.bridges || []).some(([a, b]) => i >= a - 6 && i <= b + 6);

      // ---- the plough banks and the marker poles, above the snow line
      count('lv_pic banks', () => {
        let seed = 1;
        for (const e of edges) {
          const hw = wOf(e) / 2, n = e.x.length;
          for (const sd of [-1, 1]) {
            let prev = null, poleAt = 0, s = 0;
            for (let i = 0; i < n; i += 1) {
              if (i > 0) s += Math.hypot(e.x[i] - e.x[i - 1], e.z[i] - e.z[i - 1]);
              const a = e.x[Math.max(0, i - 1)], b = e.z[Math.max(0, i - 1)], c = e.x[Math.min(n - 1, i + 1)], d = e.z[Math.min(n - 1, i + 1)];
              const tl = Math.hypot(c - a, d - b) || 1, tx = (c - a) / tl, tz = (d - b) / tl, nx = -tz * sd, nz = tx * sd;
              const y = e.ele[i], sn = sstep(line + 20, full + 60, y);   // (banks only where the ground's snow lies whole: at its ragged line they read as a white kerb)
              const ok = sn > .15 && !inDeck(e, i) && (L.wayDist ? L.wayDist(e.x[i] + nx * (hw + 1.6), e.z[i] + nz * (hw + 1.6), 3) > .9 : true);
              if (!ok) { prev = null; continue; }
              if (prev && s - prev.s < 4.5) continue;
              // the bank's section: on the road's edge, up to its crest, down onto the verge
              const h = sn * (.45 + .85 * hash(i * .13 + seed) * (.6 + .4 * Math.sin(s * .021 + seed)));
              const prof = [[hw - .05, y + .03, SLUSH], [hw + .7, y + h * .75, SNOW_SH], [hw + 1.5, y + h, SNOW], [hw + 2.6, null, SNOW], [hw + 3.6, null, SNOW_SH]];
              const row = prof.map(([o, py, col], k) => {
                const px = e.x[i] + nx * o, pz = e.z[i] + nz * o, g = H(px, pz);
                let yy = py ?? Math.max(g + h * (k === 3 ? .55 : -.25), g - .25);
                if (k === 3) yy = Math.max(yy, (y + h) * .5 + (g + .1) * .5);
                return { x: px, y: yy, z: pz, col };
              });
              if (prev) {
                const base = S.count;
                for (const r of [prev.row, row]) for (let k = 0; k < r.length; k++) {
                  const q = r[k], up = k < 2 ? .75 : .92, out = k < 2 ? -.65 : .35;
                  S.cur.color = [q.col.r, q.col.g, q.col.b]; S.vertex(q.x, q.y, q.z, nx * out, up, nz * out);
                }
                const m = row.length;
                for (let k = 0; k + 1 < m; k++) {
                  const a0 = base + k, a1 = base + k + 1, b0 = base + m + k, b1 = base + m + k + 1;
                  // (both windings' order by the side: the faces up)
                  if (sd > 0) { S.tri(a0, b0, a1); S.tri(a1, b0, b1); } else { S.tri(a0, a1, b0); S.tri(a1, b1, b0); }
                }
              }
              prev = { s, row };
              // a marker pole in the bank every ~32 m (staggered by side): orange and black bands, a reflector
              if (s >= poleAt && sn > .25) {
                poleAt = s + 30 + 6 * hash(i + seed);
                const px = e.x[i] + nx * (hw + .9), pz = e.z[i] + nz * (hw + .9), py = y + h * .8 - .3;
                setTrim(S, null);
                for (let k = 0; k < 5; k++) { S.color(k % 2 ? '#1d1d1f' : '#e8752a'); S.box(px, py + .25 + k * .5, pz, .07, .5, .07); }
                S.color('#f2f2ee'); S.box(px - nx * .04, py + 2.3, pz - nz * .04, .09, .12, .09);
              }
            }
            seed += 7;
          }
        }
      });

      // ---- the high country by the road: conifers dusted with snow, dwarf pine, bluffs, boulders, scree
      count('lv_pic mountain', () => {
        let k = 0, bluffs = 0, bands = 0;
        for (const e of edges) {
          const hw = wOf(e) / 2, n = e.x.length;
          for (let i = 2; i + 2 < n; i += 3) {
            const y = e.ele[i]; if (y < 300 || inDeck(e, i)) continue;
            const tl = Math.hypot(e.x[i + 1] - e.x[i - 1], e.z[i + 1] - e.z[i - 1]) || 1, tx = (e.x[i + 1] - e.x[i - 1]) / tl, tz = (e.z[i + 1] - e.z[i - 1]) / tl;
            const r1 = hash(k * 1.7 + 3), r2 = hash(k * 2.3 + 5), r3 = hash(k * 3.1 + 7), r4 = hash(k * 4.9 + 11); k++;
            // (the uphill side for the bluffs; trees either side)
            const up = H(e.x[i] - tz * 30, e.z[i] + tx * 30) > H(e.x[i] + tz * 30, e.z[i] - tx * 30) ? 1 : -1;
            const sd = r1 < .5 ? -1 : 1, nx = -tz * sd, nz = tx * sd;
            // conifers, one per ~20 m of road a side: spruce and fir to ~1100 m, arolle above, dwarf pine past the trees
            if (r2 < .55 && y > 900) {
              const o = hw + 7 + r3 * 38, x = e.x[i] + nx * o, z = e.z[i] + nz * o, g = H(x, z), sn = snowAt(g);
              if (offWay(x, z, 5) && !host.buildingNear?.(x, z, 4)) {
                const yaw = r4 * TAU, near = o < 40, slim = .68 + r1 * .22, tn = .88 + r2 * .24;   // ([6 Dec] slimmer, each its own shade, full models to 40 m)
                if (g > 1380 || (g > 1240 && r4 < .6)) { put(r4 < .5 ? 'pinmugo0' : 'pinmugo1', x, g - .1, z, yaw, .9 + r3 * .5, sn * .9); put(r4 < .5 ? 'pinmugo1' : 'pinmugo0', x + 2.2, H(x + 2.2, z + 1) - .1, z + 1, yaw + 2, .7 + r1 * .4, sn * .9); }
                else if (g > 1100) put(near ? `arolle${r4 < .5 ? 0 : 1}` : `arolle${r4 < .5 ? 0 : 1}-lod`, x, g - .2, z, yaw, .9 + r3 * .5, sn * .7, tn, slim + .1);
                else if (r3 < .3) put(near ? 'afir0' : 'afir0-lod', x, g - .3, z, yaw, .45 + r1 * .25, sn * .7, tn, slim);
                else put(near ? `aspruce${Math.floor(r4 * 3)}` : `aspruce${Math.floor(r4 * 3)}-lod`, x, g - .3, z, yaw, .42 + r3 * .28, sn * .7, tn, slim);
              }
            }
            // granite crags on the uphill side above ~850 m, every ~110 m: a cluster of one to three, jointed and
            // weathered (a lathe roughed hard), snow on their heads past the line; scree at their feet
            if (y > 850 && r3 < .1 && bluffs < 160) {
              const o = hw + 14 + r1 * 34, x0 = e.x[i] - tz * up * o, z0 = e.z[i] + tx * up * o;
              const nC = 1 + Math.floor(r4 * 3);
              for (let c = 0; c < nC; c++) {
                const ca = r2 * TAU + c * 2.1, cd = c ? 6 + hash(k + c) * 6 : 0, x = x0 + Math.cos(ca) * cd, z = z0 + Math.sin(ca) * cd;
                const rr = (2.6 + hash(k * 1.3 + c) * 4.4) * (c ? .7 : 1), hh = rr * (.9 + hash(k * 2.9 + c) * 1.1);
                if (!offWay(x, z, rr + 5)) continue;
                const g = H(x, z), seed = k * 3.3 + c * 17, sn = snowAt(g + hh), flat = .2 + .35 * hash(seed), ang = hash(seed * 1.7) * TAU, R = new RockBuilder();
                const beds = hash(seed * 4.1) * 2;
                R.lathe(x, g, z, [[rr, 0], [rr * 1.02, hh * .18], [rr * .9, hh * .38], [rr * .94, hh * .55], [rr * .72, hh * .74], [rr * .55, hh * .88], [rr * .22, hh]], 11, {
                  seed, rough: .55, freq: .34, sink: 2, ground: H,
                  rOf: (a, t) => (1 - flat * Math.abs(Math.sin(a - ang))) * (1 + .22 * Math.sin(a * 2 + seed) + .12 * Math.sin(a * 5 + seed * 2)) * (1 - .1 * Math.sin(t * 9 + beds)),
                  colorAt: (t, yy, a) => {
                    const base = GRANITE[Math.floor(hash(seed + Math.floor(yy / 1.7)) * 4)].clone().offsetHSL(0, 0, (hash(a * 9 + seed + yy) - .5) * .08);
                    if (t < .15) base.lerp(C('#5d5a52'), .4);   // (the foot in its own shade and soil)
                    return base.lerp(SNOW, sn * sstep(.62, .9, t));
                  },
                });
                putRock(R, x, g + hh * .35, z);
                bluffs++;
                for (let j = 0; j < 3; j++) { const a = ang + j * 2.1 + r4, q = rr + 1.5 + j * 1.2; const bx = x + Math.cos(a) * q, bz = z + Math.sin(a) * q; if (offWay(bx, bz, 2.5)) put(j % 2 ? 'ascree0' : 'ascree1', bx, H(bx, bz) - .1, bz, a, 1.4 + hash(j + seed) * 1.4, sn * .7); }
              }
            }
            // ([6 Dec] user: keep the hairpins, dress their steep slopes as cliffs) where the ground above the road
            // climbs hard — the bank between two legs of a hairpin stack — a band of rock along it, every ~10 m: low
            // crags long along the road, as tall as the bank allows, snow on their heads past the line, scree below
            if (/Combe|Montée/.test(e.name) && bands < 900) {
              const ux = -tz * up, uz = tx * up, g1 = H(e.x[i] + ux * (hw + 3), e.z[i] + uz * (hw + 3)), g2 = H(e.x[i] + ux * (hw + 15), e.z[i] + uz * (hw + 15));
              const rise = (g2 - g1) / 12;
              if (rise > .42) {
                const o = hw + 5 + r2 * 4, x = e.x[i] + ux * o, z = e.z[i] + uz * o, g = H(x, z);
                const rr = 3 + r1 * 2.5, hh = Math.min(11, Math.max(3, (g2 - g1) * (.45 + .35 * r4)));
                if (offWay(x, z, rr + 2.5)) {
                  const seed = k * 5.1 + 3, sn = snowAt(g + hh), ang = Math.atan2(tz, tx), R = new RockBuilder();
                  const moss = y < 700 ? .35 : 0;
                  R.lathe(x, g, z, [[rr, 0], [rr * .96, hh * .3], [rr * .82, hh * .6], [rr * .6, hh * .85], [rr * .2, hh]], 8, {
                    seed, rough: .5, freq: .4, sink: 1.5, ground: H,
                    rOf: (a, t) => (1 - .45 * Math.abs(Math.cos(a - ang))) * (1 + .2 * Math.sin(a * 3 + seed)) * (1 - .12 * Math.sin(t * 8 + seed)),
                    colorAt: (t, yy, a) => GRANITE[Math.floor(hash(seed + Math.floor(yy / 1.4)) * 4)].clone().offsetHSL(0, 0, (hash(a * 7 + seed + yy) - .5) * .08)
                      .lerp(C('#4f5a3a'), moss * (1 - t)).lerp(SNOW, sn * sstep(.55, .85, t)),
                  });
                  putRock(R, x, g + hh * .35, z);
                  bands++;
                  if (r3 < .5) { const bx = x - ux * (rr + 1), bz = z - uz * (rr + 1); if (offWay(bx, bz, 1.5)) put(r4 < .5 ? 'ascree0' : 'ascree1', bx, H(bx, bz) - .1, bz, ang, 1 + r1, sn * .7); }
                }
              }
            }
            // gneiss boulders near the road, above ~750 m
            if (y > 750 && r4 < .18) {
              const o = hw + 4 + r2 * 16, x = e.x[i] + nx * o, z = e.z[i] + nz * o;
              if (offWay(x, z, 2.5)) { const g = H(x, z); put(r1 < .5 ? 'gneiss0' : 'gneiss1', x, g - .25, z, r3 * TAU, .8 + r2 * 1.6, snowAt(g) * .8); }
            }
          }
        }
        tris['bluffs (crags)'] = bluffs; tris['rock bands'] = bands;
      });

      // ---- the villages: the alps pack's farm edge, the valley kit's fountain and cross
      count('lv_pic villages', () => {
        let j = 0;
        for (const p of l.props || []) {
          const q = local(p.at[0], p.at[1]); let { x, z } = q;
          // (the props stand off the road: pushed on out from the nearest way if pic.py's offset falls on it)
          if (!offWay(x, z, 1.2)) continue;
          if (host.buildingNear?.(x, z, 1.5)) continue;
          const yaw = p.dir, g = H(x, z); j++;
          if (p.k === 'fountain') { if (!appendKit(S, kitG('lv_fountain'), placeAt(x, g - .1, z, yaw, 1))) put('trough0', x, g - .05, z, yaw); }
          else if (p.k === 'vcross') { if (!appendKit(S, kitG('lv_cross'), placeAt(x, g - .1, z, yaw, 1))) put('cross0', x, g - .05, z, yaw); }
          else if (p.k === 'cross') put('cross0', x, g - .05, z, yaw + Math.PI / 2, 1.1, snowAt(g) * .6);
          else if (p.k === 'trough') put('trough0', x, g - .05, z, yaw);
          else if (p.k === 'haybale') put(j % 2 ? 'haybale0' : 'haybale1', x, g - .05, z, yaw, 1);
          else if (p.k === 'fence') put('fence0', x, g - .05, z, yaw, 1);
          else if (p.k === 'stonewall') put('stonewall0', x, g - .1, z, yaw, 1);
          else if (p.k === 'log') put(j % 2 ? 'alog0' : 'alog1', x, g + .3, z, yaw, .5);
          host.addKeepOut?.(x, z, 2.5);
        }
      });

      // ---- the summit: the tower, the stones, the cairns, the banner over the line
      count('lv_pic summit', () => {
        const S_ = l.summit; if (!S_) return;
        const c = local(S_.center[0], S_.center[1]), gc = H(c.x, c.z);
        // the watchtower: Osnabrück's Bucksturm (the Kerbrume kit); else a squat stone tower
        if (!appendKit(S, kitG('kb_os_gates_bucksturm'), placeAt(c.x, gc - .6, c.z, .4, 1))) {
          setTrim(S, 'ashlar'); S.color('#857f75'); S.cylinder(c.x, gc - 1, c.z, 4.2, 15, 12, 3.9); S.color('#5d5750'); S.pyramid(c.x, gc + 14, c.z, 9, 5, 9); setTrim(S, null);
        }
        host.addKeepOut?.(c.x, c.z, 9);
        // the standing stones: tall flat slabs in a ring, leaning a little, snow on their heads
        for (const [la, lo, a] of S_.stones || []) {
          const q = local(la, lo), g = H(q.x, q.z), seed = a * 17, hh = (3 + hash(seed) * 2.4) * 1.5, face = a + Math.PI / 2, R = new RockBuilder();
          R.lathe(q.x, g, q.z, [[1.05, 0], [1, hh * .35], [.9, hh * .7], [.62, hh * .93], [.2, hh]], 7, {
            seed, rough: .1, freq: .6, sink: .8, ground: H,
            rOf: (b) => 1 - .62 * Math.abs(Math.sin(b - face)),
            colorAt: (t, yy, b) => GRANITE[Math.floor(hash(seed + t * 3) * 4)].clone().offsetHSL(0, 0, -.03).lerp(SNOW, sstep(.82, .98, t) * .9),
          });
          putRock(R, q.x, g + hh * .4, q.z);
          host.addKeepOut?.(q.x, q.z, 1.8);
        }
        // the cairns: stacked flat stones, the top one snowy
        for (const [la, lo] of S_.cairns || []) {
          const q = local(la, lo); if (!offWay(q.x, q.z, 1.5)) continue;
          const g = H(q.x, q.z);
          let y = g - .2;
          for (let k = 0; k < 6; k++) {
            const r = 1.1 - k * .15, h = .38 - k * .03, seed = q.x + k * 3.7, R = new RockBuilder();
            R.lathe(q.x + (hash(seed) - .5) * .2, y, q.z + (hash(seed + 1) - .5) * .2, [[r * .8, 0], [r, h * .45], [r * .8, h], [r * .2, h * 1.05]], 7, {
              seed, rough: .05, freq: 1.2, colorAt: (t) => (k === 5 && t > .5 ? SNOW.clone() : GRANITE[(k + 1) % 4].clone()),
            });
            putRock(R, q.x, y + h * .4, q.z);
            y += h * .92;
          }
          host.addKeepOut?.(q.x, q.z, 1.5);
        }
        // the KOM banner over the line (the high kit's, as at the top of the Wall)
        const f = local(S_.finish[0], S_.finish[1]), f0 = local(S_.finishFrom[0], S_.finishFrom[1]);
        const dx = f.x - f0.x, dz = f.z - f0.z, dl = Math.hypot(dx, dz) || 1;
        let fy = H(f.x, f.z), best = 1e9;
        for (const e of edges) for (let i = 0; i < e.x.length; i++) { const d = Math.hypot(e.x[i] - f.x, e.z[i] - f.z); if (d < best) { best = d; fy = e.ele[i]; } }
        const yaw = Math.atan2(-dx / dl, -dz / dl);
        if (!appendKit(S, kitG('lv_kom'), placeAt(f.x, fy, f.z, yaw, 1))) { S.color('#f4f2ee'); S.box(f.x, fy + 5.4, f.z, 13, 1.6, .1, Math.atan2(-dz, dx) + Math.PI / 2); }
        // ([6 Dec] by the line, so it's in the finish's picture: a tall summit cross on one side, a big cairn on the other)
        {
          const hw = 4.2, cx = f.x - dz / dl * (hw + 4), cz = f.z + dx / dl * (hw + 4), kx = f.x + dz / dl * (hw + 3.5), kz = f.z - dx / dl * (hw + 3.5);
          if (offWay(cx, cz, 1.5)) { put('cross0', cx, H(cx, cz) - .1, cz, yaw + Math.PI / 2, 2.4, .5); host.addKeepOut?.(cx, cz, 2); }
          if (offWay(kx, kz, 1.5)) {
            let y = H(kx, kz) - .2;
            for (let k = 0; k < 8; k++) {
              const r = 1.7 - k * .19, h = .5 - k * .035, seed = kx + k * 5.3, R = new RockBuilder();
              R.lathe(kx + (hash(seed) - .5) * .25, y, kz + (hash(seed + 1) - .5) * .25, [[r * .8, 0], [r, h * .45], [r * .8, h], [r * .2, h * 1.05]], 7, {
                seed, rough: .05, freq: 1.2, colorAt: (t) => (k >= 6 && t > .4 ? SNOW.clone() : GRANITE[(k + 2) % 4].clone()),
              });
              putRock(R, kx, y + h * .4, kz); y += h * .92;
            }
            host.addKeepOut?.(kx, kz, 2.2);
          }
        }
        // the line on the road: a chequered strip across it
        setTrim(S, null);
        const nx = -dz / dl, nz = dx / dl;
        for (let k = -6; k < 6; k++) for (let r = 0; r < 2; r++) {
          S.color((k + r) % 2 ? '#111111' : '#f4f4f4');
          S.box(f.x + nx * (k + .5) * .6 + dx / dl * (r - .5) * .6, fy + .04, f.z + nz * (k + .5) * .6 + dz / dl * (r - .5) * .6, .6, .02, .6, Math.atan2(-dz, dx));
        }
      });
      setTrim(S, null);
    },
  };


  return { models, finish() { host.lvPicStats = tris; } };
}
