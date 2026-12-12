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
import { sprayAtlas, paintCellUV, PAINT_LOGOS } from '../../effects/road-paint.js';   // [7 Dec] the sprayed road paint
import * as THREE from '../../../../../vendor/three.js';
import { appendKit, placeAt } from '../../city/kit-loader.js';
import { makeAlpsPack } from '../../packs/alps.js';
import { RockBuilder } from '../../landscape/redrock.js';
import { setTrim } from '../../materials/lv-trim.js';
import { MeshBuilder } from '../../core/mesh-builder.js';
import { randomSequence } from '../../core/random.js';
import { V, QC_HOOK } from '../../city/hero-geom.js';
import { litMaterial } from '../../materials/lit.js';
const PIECE_M = 200, CROWD_LO_M = 260, CROWD_FAR_M = 1600;   // ([open items, 6 Dec] the summit crowd's pieces and LOD bands)

// ---- race day (user, 6 Dec 2026: "Add the cycling event decorations along the route. Do not add spectators until the
// final switchbacks and then at the summit"; km-to-go banners, flags and bunting, road paint, barriers; the crowd on the
// Montée du Pic's hairpins, even and moderate, and on the summit; cheering as Kerbrume's). Fictional names only.
// the sign atlas: 2 columns × 8 rows of 512 × 128 cells
const SIGNS = [
  ['10 KM', '#ffffff', '#1b2a4a'], ['5 KM', '#ffffff', '#1b2a4a'], ['3 KM', '#ffffff', '#1b2a4a'], ['2 KM', '#ffffff', '#1b2a4a'],
  ['1 KM', '#c8102e', '#ffffff'], ['GRAND PRIX DU PIC DES BRUMES', '#1b2a4a', '#f2c12e'], ['REFUGE DU HAUT-COL', '#7a2e1d', '#ffffff'], ['FROMAGERIE DES GRANGES', '#f2c12e', '#2b2b2b'],
  ['VÉLO-CLUB KERBRUME', '#c8102e', '#ffffff'], ['CIDRE DE LA BRUME', '#ffffff', '#1b2a4a'], ['EAU DES NEIGES', '#2a6fb0', '#ffffff'], ['ASCENSION DU PIC', '#ffffff', '#c8102e'],
];
const SKIRT_CELLS = [6, 7, 8, 9, 10, 11];
// the road paint: white letters on clear, 4 columns × 8 rows of 256 × 128 cells (fans' names and cheers; fictional)
const PAINT = ['ALLEZ !', 'VAS-Y', 'ALLEZ ÉLO', 'GO TOM', 'FORZA LUCA', 'VAS-Y PAPA', 'ALLEZ ALLEZ', 'COURAGE', 'PIC !', 'ANNA ♥', 'ALLEZ JULES', 'HOP HOP', 'BRAVO', 'KERBRUME', 'ALLEZ LÉA', 'PLUS QUE 5'];
const canvasOf = (w, h) => (typeof document !== 'undefined' ? Object.assign(document.createElement('canvas'), { width: w, height: h }) : typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h) : null);
function signTex() {
  const cv = canvasOf(1024, 1024), g = cv?.getContext?.('2d'); if (!g) return null;
  SIGNS.forEach(([text, bg, fg], k) => {
    const x = (k % 2) * 512, y = Math.floor(k / 2) * 128;
    g.fillStyle = bg; g.fillRect(x, y, 512, 128); g.strokeStyle = fg; g.lineWidth = 6; g.strokeRect(x + 6, y + 6, 500, 116);
    g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
    let size = 76; g.font = `bold ${size}px sans-serif`;
    while (g.measureText(text).width > 470 && size > 20) { size -= 4; g.font = `bold ${size}px sans-serif`; }
    g.fillText(text, x + 256, y + 66);
  });
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
// ([7 Dec] user: "add item to cycling decor: logos or slogans spray painted on the ground") the fans' words and symbols
// sprayed: the toolbox's road paint (effects/road-paint.js), this climb's own words in its slogan cells
const paintTex = () => sprayAtlas(PAINT, PAINT_LOGOS, 11);
const signUV = (k) => { const c = k % 2, r = Math.floor(k / 2); return [c * .5, 1 - (r + 1) / 8, c * .5 + .5, 1 - r / 8]; };
const paintUV = paintCellUV;
const FLAG_COLS = [['#c8102e', '#ffffff'], ['#1b2a4a', '#f2c12e'], ['#007a3d', '#ffffff'], ['#f2c12e', '#c8102e'], ['#ffffff', '#2a6fb0'], ['#e8752a', '#1d1d1f']];
const BUNT = ['#c8102e', '#ffffff', '#1b2a4a', '#f2c12e', '#ffffff', '#007a3d'];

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
  /** A RockBuilder's triangles into S, flat-shaded, each face turned out from (ax, ay, az); `soft` (0–1) bends each
   *  corner's normal toward the way out from (ax, ay, az) — a rounded, weathered stone rather than cut facets. */
  const putRock = (R, ax, ay, az, soft = 0) => {
    const p = R.pos, c = R.col, I = R.idx, A = new THREE.Vector3(), B = new THREE.Vector3(), D = new THREE.Vector3(), n = new THREE.Vector3(), e1 = new THREE.Vector3(), e2 = new THREE.Vector3();
    for (let t = 0; t + 2 < I.length; t += 3) {
      let [a, b, d] = [I[t], I[t + 1], I[t + 2]];
      A.fromArray(p, a * 3); B.fromArray(p, b * 3); D.fromArray(p, d * 3);
      n.crossVectors(e1.subVectors(B, A), e2.subVectors(D, A)); if (n.lengthSq() < 1e-10) continue; n.normalize();
      const cx = (A.x + B.x + D.x) / 3 - ax, cy = (A.y + B.y + D.y) / 3 - ay, cz = (A.z + B.z + D.z) / 3 - az;
      if (n.x * cx + n.y * cy + n.z * cz < 0) { [b, d] = [d, b]; n.negate(); }
      const base = S.count;
      for (const k of [a, b, d]) {
        S.cur.color = [c[k * 3], c[k * 3 + 1], c[k * 3 + 2]];
        if (soft) { e1.set(p[k * 3] - ax, (p[k * 3 + 1] - ay) * 1.3, p[k * 3 + 2] - az).normalize().multiplyScalar(soft).addScaledVector(n, 1 - soft).normalize(); S.vertex(p[k * 3], p[k * 3 + 1], p[k * 3 + 2], e1.x, e1.y, e1.z); }
        else S.vertex(p[k * 3], p[k * 3 + 1], p[k * 3 + 2], n.x, n.y, n.z);
      }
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
      // (race day: each climb sample's metres to the summit's line, walking the chain back from the line — the edges
      //  oriented as they meet, whichever way the graph stored them)
      {
        const F = l.summit?.finish ? local(l.summit.finish[0], l.summit.finish[1]) : null;
        const len = (e) => { let a = 0; for (let i = 1; i < e.x.length; i++) a += Math.hypot(e.x[i] - e.x[i - 1], e.z[i] - e.z[i - 1]); return a; };
        let cur = F, acc = 0; const used = new Set();
        while (cur) {
          let hit = null, bd = acc ? 20 : 30;   // (the nearest unused end: the world's edges stop short of their junctions)
          for (const e of edges) {
            if (used.has(e) || /ouest|nord/.test(e.name)) continue;
            const n = e.x.length - 1, d0 = Math.hypot(e.x[0] - cur.x, e.z[0] - cur.z), d1 = Math.hypot(e.x[n] - cur.x, e.z[n] - cur.z);
            if (Math.min(d0, d1) < bd) { bd = Math.min(d0, d1); hit = { e, endAt0: d0 < d1, gap: bd }; }
          }
          if (hit) acc += hit.gap;
          if (!hit) break;
          const { e, endAt0 } = hit, n = e.x.length, L0 = len(e); used.add(e);
          const tg = new Float32Array(n); let s0 = 0;
          for (let i = 0; i < n; i++) { if (i) s0 += Math.hypot(e.x[i] - e.x[i - 1], e.z[i] - e.z[i - 1]); tg[i] = acc + (endAt0 ? s0 : L0 - s0); }
          e._toGo = tg; e._toGoUp = endAt0 ? -1 : 1;   // (+1: the samples run toward the line)
          acc += L0; cur = endAt0 ? { x: e.x[n - 1], z: e.z[n - 1] } : { x: e.x[0], z: e.z[0] };
        }
      }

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
              const ok = sn > .15 && !(e._toGo && e._toGo[i] < 1060) && !inDeck(e, i) && (L.wayDist ? L.wayDist(e.x[i] + nx * (hw + 1.6), e.z[i] + nz * (hw + 1.6), 3) > .9 : true);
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
                // ([10 Dec audit, QC floating] planted in the bank: its foot a quarter metre under the bank's face there — the
                //  row's edge between its 0.7 m and 1.5 m points, y + .8125 h — and marked held (QC_HOOK.mount): the bank is one
                //  sheet, so the map QC's rays from a foot inside it see nothing under it)
                const px = e.x[i] + nx * (hw + .9), pz = e.z[i] + nz * (hw + .9), py = y + h * .8125 - .25;
                setTrim(S, null);
                for (let k = 0; k < 5; k++) { S.color(k % 2 ? '#1d1d1f' : '#e8752a'); S.box(px, py + k * .5, pz, .07, .5, .07); }
                S.color('#f2f2ee'); S.box(px - nx * .04, py + 2.05, pz - nz * .04, .09, .12, .09);
                QC_HOOK.mount?.(6);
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
              // (the carve keeps the first metres off the road gentle, rising ~.3 at most: the bank's steep part is farther
              //  up, 8–28 m out — measured there, the band set in it)
              const ux = -tz * up, uz = tx * up, g1 = H(e.x[i] + ux * (hw + 8), e.z[i] + uz * (hw + 8)), g2 = H(e.x[i] + ux * (hw + 28), e.z[i] + uz * (hw + 28));
              const rise = (g2 - g1) / 20;
              if (rise > .3) {
                const o = hw + 10 + r2 * 9, x = e.x[i] + ux * o, z = e.z[i] + uz * o, g = H(x, z);
                // ([10 Dec audit] "blocky beige boulders": eight-sided columns as tall as 11 m, flat-faced, read as cut sandstone
                //  blocks in the warm light — now weathered granite boulders: a lumpy dome lower than it is wide, twelve sides,
                //  lumpier, the facets' light rounded (putRock soft), cool grey with lichen and a darker, earthy foot)
                const rr = 2.6 + r1 * 2.6, hh = Math.min(rr * .9, Math.max(2, (g2 - g1) * (.35 + .3 * r4)));
                if (offWay(x, z, rr + 2.5)) {
                  const seed = k * 5.1 + 3, sn = snowAt(g + hh), ang = Math.atan2(tz, tx), R = new RockBuilder();
                  const moss = y < 700 ? .35 : .12, lich = hash(seed * 2.3);
                  R.lathe(x, g, z, [[rr, 0], [rr * 1.04, hh * .2], [rr * .96, hh * .42], [rr * .83, hh * .62], [rr * .62, hh * .8], [rr * .34, hh * .94], [rr * .08, hh]], 12, {
                    seed, rough: .42, freq: .7, sink: 1.5, ground: H,
                    rOf: (a, t) => (1 - .3 * Math.abs(Math.cos(a - ang))) * (1 + .2 * Math.sin(a * 2 + seed) + .12 * Math.sin(a * 5 + seed * 1.7)) * (1 - .1 * Math.sin(t * 6 + seed + a)),
                    colorAt: (t, yy, a) => GRANITE[Math.floor(hash(seed + Math.floor(yy / 1.4)) * 4)].clone().lerp(C('#7a8088'), .3).offsetHSL(0, 0, (hash(a * 7 + seed + yy) - .5) * .1 - .05)
                      .lerp(C(lich < .5 ? '#7d8270' : '#8a8a7c'), .25 * hash(a * 3.1 + yy * .7 + seed))   // (grey-green and pale lichen in patches)
                      .lerp(C('#4f5a3a'), moss * (1 - t) * (1 - t)).lerp(SNOW, sn * sstep(.55, .85, t)),
                  });
                  putRock(R, x, g + hh * .3, z, .45);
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
      raceDay(l, edges, wOf, inDeck);
      setTrim(S, null);
    },
  };

  // ---- race day
  const T = new MeshBuilder(), Pn = new MeshBuilder(), crowd = [];
  const print = (a, b, c, d, k) => { const [u0, v0, u1, v1] = signUV(k), uv = [u0, v0, u1, v0, u1, v1, u0, v1]; T.quad(a, b, c, d, uv); T.quad(b, a, d, c, uv); };
  function raceDay(l, edges, wOf, inDeck) {
    const rand = randomSequence(1540);
    const at = (e, i) => {   // the road's point, heading (toward the line) and normal at sample i
      const n = e.x.length, a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1), up = e._toGoUp || 1;
      const dx = (e.x[b] - e.x[a]) * up, dz = (e.z[b] - e.z[a]) * up, dl = Math.hypot(dx, dz) || 1;
      return { x: e.x[i], y: e.ele[i], z: e.z[i], dx: dx / dl, dz: dz / dl, nx: -dz / dl, nz: dx / dl };
    };
    const findToGo = (m) => { for (const e of edges) { const t = e._toGo; if (!t) continue; for (let i = 0; i + 1 < t.length; i++) if ((t[i] - m) * (t[i + 1] - m) <= 0) return [e, i]; } return null; };

    // km-to-go banners (10, 5, 3, 2) and the flamme rouge at 1 km: an arch over the road, the banner on both faces
    count('race: arches', () => {
      [[10000, 0], [5000, 1], [3000, 2], [2000, 3], [1000, 4]].forEach(([m, k]) => {
        const hit = findToGo(m); if (!hit) return;
        const [e, i] = hit; if (inDeck(e, i)) return;
        const p = at(e, i), hh = wOf(e) / 2 + 1.6, red = k === 4;
        S.color(red ? '#c8102e' : '#e8e8e6');
        for (const sd of [-1, 1]) { const x = p.x + p.nx * sd * hh, z = p.z + p.nz * sd * hh, g0 = H(x, z); S.box(x, Math.min(g0, p.y) - .3, z, .5, p.y + 6.6 - Math.min(g0, p.y) + .3, .5, Math.atan2(p.dx, p.dz)); }
        S.beam(V(p.x - p.nx * hh, p.y + 6.6, p.z - p.nz * hh), V(p.x + p.nx * hh, p.y + 6.6, p.z + p.nz * hh), .5, .5);
        const w = Math.min(hh - .5, 3.4);
        print(V(p.x - p.nx * w, p.y + 5.3, p.z - p.nz * w), V(p.x + p.nx * w, p.y + 5.3, p.z + p.nz * w), V(p.x + p.nx * w, p.y + 6.35, p.z + p.nz * w), V(p.x - p.nx * w, p.y + 6.35, p.z - p.nz * w), k);
        if (red) { const a = V(p.x - p.nx * 2.2, p.y + 5.2, p.z - p.nz * 2.2), b = V(p.x + p.nx * 2.2, p.y + 5.2, p.z + p.nz * 2.2), m3 = V(p.x, p.y + 3.9, p.z); S.color('#c8102e'); S.triangle(a, b, m3); S.triangle(b, a, m3); }
      });
      // the event's banner over the road at the foot of the climb (out of Valbrume) and at the Haut-Col
      for (const [m, k] of [[22000, 5], [12600, 11]]) {
        const hit = findToGo(m); if (!hit) continue;
        const [e, i] = hit; if (inDeck(e, i)) continue;
        const p = at(e, i), hh = wOf(e) / 2 + 1.6;
        S.color('#d9d9d6');
        for (const sd of [-1, 1]) { const x = p.x + p.nx * sd * hh, z = p.z + p.nz * sd * hh, g0 = H(x, z); S.box(x, Math.min(g0, p.y) - .3, z, .4, p.y + 6.4 - Math.min(g0, p.y) + .3, .4, Math.atan2(p.dx, p.dz)); }
        S.beam(V(p.x - p.nx * hh, p.y + 6.4, p.z - p.nz * hh), V(p.x + p.nx * hh, p.y + 6.4, p.z + p.nz * hh), .3, .3);
        print(V(p.x - p.nx * (hh - .3), p.y + 5.0, p.z - p.nz * (hh - .3)), V(p.x + p.nx * (hh - .3), p.y + 5.0, p.z + p.nz * (hh - .3)), V(p.x + p.nx * (hh - .3), p.y + 6.2, p.z + p.nz * (hh - .3)), V(p.x - p.nx * (hh - .3), p.y + 6.2, p.z - p.nz * (hh - .3)), k);
      }
    });

    // flags at the hairpins: two poles on the outside of each bend, the flag in two colours
    count('race: flags', () => {
      let f = 0;
      for (const e of edges) {
        if (!/Combe|Montée/.test(e.name)) continue;
        const n = e.x.length, hw = wOf(e) / 2;
        for (let i = 3; i + 3 < n; i++) {
          if (i < 5 || i + 5 >= n) continue;   // (the samples are ~10 m: the heading 50 m either side)
          const h0 = Math.atan2(e.z[i] - e.z[i - 5], e.x[i] - e.x[i - 5]), h1 = Math.atan2(e.z[i + 5] - e.z[i], e.x[i + 5] - e.x[i]);
          let t = h1 - h0; t = Math.atan2(Math.sin(t), Math.cos(t));
          if (Math.abs(t) < 1.3 || inDeck(e, i)) continue;
          const p = at(e, i), out = (t > 0) === ((e._toGoUp || 1) > 0) ? -1 : 1;   // (outside of the bend)
          for (const k of [-1, 1]) {
            const x = p.x + p.nx * out * (hw + 2.2) + p.dx * k * 3, z = p.z + p.nz * out * (hw + 2.2) + p.dz * k * 3;
            if (!offWay(x, z, 1.2)) continue;
            const g = H(x, z), [c0, c1] = FLAG_COLS[(f++) % FLAG_COLS.length];
            S.color('#d8d8d4'); S.cylinder(x, g - .2, z, .05, 5.4, 6, .04);
            const top = g + 5, a = V(x, top, z), b = V(x + p.dx * 1.3, top, z + p.dz * 1.3), c = V(x + p.dx * 1.3, top - .45, z + p.dz * 1.3), d = V(x, top - .45, z);
            const b2 = V(x + p.dx * 1.3, top - .9, z + p.dz * 1.3), d2 = V(x, top - .9, z);
            S.color(c0); S.triangle(a, b, c); S.triangle(a, c, d); S.triangle(b, a, c); S.triangle(c, a, d);
            S.color(c1); S.triangle(d, c, b2); S.triangle(d, b2, d2); S.triangle(c, d, b2); S.triangle(b2, d, d2);
          }
          i += 12;
        }
      }
    });

    // bunting across the road in the villages
    count('race: bunting', () => {
      let k = 0;
      for (const p of l.props || []) {
        if (p.k !== 'bunting') continue;
        const c = local(p.at[0], p.at[1]), dir = { x: Math.cos(p.dir), z: -Math.sin(p.dir) }, nn = { x: -dir.z, z: dir.x }, y0 = H(c.x, c.z);
        const ends = [];
        for (const sd of [-1, 1]) {
          let o = 5, q = null;
          for (; o < 9; o += .5) { q = { x: c.x + nn.x * sd * o, z: c.z + nn.z * sd * o }; if (host.buildingNear?.(q.x, q.z, 0) || offWay(q.x, q.z, 1.4)) break; }
          if (!host.buildingNear?.(q.x, q.z, 0)) { const g0 = Math.min(H(q.x, q.z), H(q.x + 1, q.z), H(q.x - 1, q.z), H(q.x, q.z + 1), H(q.x, q.z - 1), L.terrainAt?.(q.x, q.z) ?? 1e9) - .3; S.color('#5d4a36'); S.cylinder(q.x, g0 - .1, q.z, .07, y0 + 6.6 - g0 + .1, 6, .05); }   // ([cdb polish, 11 Dec] review item 6: into the lowest ground round its foot — on a bank's slope it stood 2.5 m up)
          ends.push(V(q.x, y0 + 6.4 + (k % 2) * .3, q.z));
        }
        const [A, B] = ends, nF = 16, len = A.distanceTo(B), sag = .7;
        const pt = (t) => A.clone().lerp(B, t).setY(A.y + (B.y - A.y) * t - sag * 4 * t * (1 - t));
        S.color('#e8e1d2'); for (let i = 0; i < 8; i++) S.beam(pt(i / 8), pt((i + 1) / 8), .02, .02);
        for (let i = 1; i < nF; i++) { const a = pt(i / nF - .3 / len), b = pt(i / nF + .3 / len), m3 = pt(i / nF).setY(pt(i / nF).y - .5); S.color(BUNT[(i + k) % BUNT.length]); S.triangle(a, b, m3); S.triangle(b, a, m3); }
        k++;
      }
    });

    // road paint on the climbs: fans' words across the lane, every ~120 m now and then, reading toward the riders
    count('race: paint', () => {
      let k = 0;
      for (const e of edges) {
        if (!/Combe|Montée|Corniche/.test(e.name) || !e._toGo) continue;
        const n = e.x.length;
        for (let i = 4; i + 4 < n; i += 9) {
          if (rand() > .6 || inDeck(e, i)) continue;
          const p = at(e, i), side = rand() < .5 ? -1 : 1, off = side * (wOf(e) / 4) * (.3 + rand() * .7);
          // (long letters, as painted on a climb: 6 m along the road, so they read at a rider's low angle)
          const w = 3.2, h = 6.5, cx = p.x + p.nx * off, cz = p.z + p.nz * off, y = p.y + .15;   // (over the road mesh: it stands a little above the graph's heights)
          // (the letters' bottom toward the riders coming up: the quad's v runs along the heading)
          const [u0, v0, u1, v1] = paintUV((k++ * 7 + i) % (PAINT.length + PAINT_LOGOS.length));   // (words and symbols)
          const q = (a, b) => V(cx + p.nx * a + p.dx * b, y, cz + p.nz * a + p.dz * b);
          Pn.quad(q(-w / 2, -h / 2), q(w / 2, -h / 2), q(w / 2, h / 2), q(-w / 2, h / 2), [u0, v0, u1, v0, u1, v1, u0, v1]);   // (the letters' foot toward the riders coming up)
        }
      }
    });

    // barriers along the last kilometre, both sides (their printed skirts toward the road), the crowd behind them;
    // the crowd on the Montée du Pic's hairpins (behind the plough banks) and round the summit
    count('race: barriers', () => {
      let sk = 0;
      for (const e of edges) {
        if (!e._toGo || /ouest|nord/.test(e.name)) continue;
        const n = e.x.length, hw = wOf(e) / 2;
        for (const sd of [-1, 1]) {
          let prev = null;
          for (let i = 0; i < n; i++) {
            const tg = e._toGo[i];
            if (tg > 1000 || inDeck(e, i)) { prev = null; continue; }
            const p = at(e, i), x = p.x + p.nx * sd * (hw + 1.0), z = p.z + p.nz * sd * (hw + 1.0);
            if (!offWay(x, z, .6)) { prev = null; continue; }
            const y = Math.max(H(x, z), p.y - .2);
            if (prev) {
              // (2.4 m sections between the samples)
              const segs = Math.max(1, Math.round(Math.hypot(x - prev.x, z - prev.z) / 2.4));
              for (let s = 0; s < segs; s++) {
                const t0 = s / segs, t1 = (s + 1) / segs, e0 = { x: prev.x + (x - prev.x) * t0, y: prev.y + (y - prev.y) * t0, z: prev.z + (z - prev.z) * t0 }, e1 = { x: prev.x + (x - prev.x) * t1, y: prev.y + (y - prev.y) * t1, z: prev.z + (z - prev.z) * t1 };
                S.color('#c9ccce');
                S.beam(V(e0.x, e0.y + 1.1, e0.z), V(e1.x, e1.y + 1.1, e1.z), .05, .05); S.beam(V(e0.x, e0.y + .12, e0.z), V(e1.x, e1.y + .12, e1.z), .05, .05);
                S.beam(V(e0.x, e0.y - .1, e0.z), V(e0.x, e0.y + 1.12, e0.z), .05, .05);
                print(V(e0.x, e0.y + .2, e0.z), V(e1.x, e1.y + .2, e1.z), V(e1.x, e1.y + 1.0, e1.z), V(e0.x, e0.y + 1.0, e0.z), SKIRT_CELLS[sk++ % SKIRT_CELLS.length]);
              }
            }
            prev = { x, y, z };
          }
        }
      }
    });

    // the crowd: even along the Montée du Pic (behind the banks: past the bank's foot), behind the barriers in the last
    // kilometre, a bigger crowd round the summit's line
    const person = (x, z, nx, nz) => {
      if (!offWay(x, z, .8) || host.buildingNear?.(x, z, .4)) return;
      const g = H(x, z);
      if (Math.abs(H(x + .5, z) - g) > .45 || Math.abs(H(x, z + .5) - g) > .45) return;   // (not on a steep bank)
      crowd.push({ x, y: g, z, yaw: Math.atan2(-nx, -nz) + (rand() - .5) * .7 });   // (facing the road)
    };
    for (const e of edges) {
      const pic = /Montée du Pic/.test(e.name), est = /\(est\)/.test(e.name), top = /Boucle/.test(e.name);
      if (!pic && !top) continue;
      const n = e.x.length, hw = wOf(e) / 2;
      for (let i = 0; i + 1 < n; i++) {
        const tg = e._toGo ? e._toGo[i] : 9e9, last = tg <= 1000;
        if (top && !est && i > 10) continue;   // (the summit: the far side of the line, the loop's first 100 m)
        const dens = top ? .75 : last ? .55 : .2;
        const seg = Math.hypot(e.x[i + 1] - e.x[i], e.z[i + 1] - e.z[i]);
        for (const sd of [-1, 1]) for (let j = 0; j < seg * 1.4; j++) {
          if (rand() > dens) continue;
          const f = rand(), p = at(e, i), back = last || top ? hw + 1.6 + rand() * 1.8 : hw + 3.9 + rand() * 2.2;
          const x = e.x[i] + (e.x[i + 1] - e.x[i]) * f + p.nx * sd * back, z = e.z[i] + (e.z[i + 1] - e.z[i]) * f + p.nz * sd * back;
          person(x, z, p.nx * sd, p.nz * sd);
        }
      }
    }
  }


  return {
    models,
    finish() {
      host.lvPicStats = tris;
      // the race's printed faces (signs, skirts), the road paint (clear round its letters), the crowd (Kerbrume's static
      // cheering crowd, in 600 m pieces so the far ones are culled)
      const tex = T.count ? signTex() : null;
      if (tex) { const m = new THREE.Mesh(host.own(T.geometry()), host.own(litMaterial({ map: host.own(tex) }))); m.name = 'Pic race signs'; host.group.add(m); tris['race: signs'] = T.i.length / 3; }
      const pt = Pn.count ? paintTex() : null;
      if (pt) {
        const m = new THREE.Mesh(host.own(Pn.geometry()), host.own(litMaterial({ map: host.own(pt), alphaTest: .35, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }, 'paint')));
        m.name = 'Pic road paint'; host.group.add(m); tris['race: paint'] = Pn.i.length / 3;
      }
      if (crowd.length) {
        import('../../life/figures/people.js').then(({ staticCrowdMesh, figureMaterial, randomLook, CLIP, clipRate }) => {
          const rand = randomSequence(1541), mat = host.own(figureMaterial(host.uniforms?.uTime || { value: 0 }));
          const pieces = new Map();
          for (const p of crowd) { const k = `${Math.floor(p.x / PIECE_M)},${Math.floor(p.z / PIECE_M)}`; (pieces.get(k) || pieces.set(k, []).get(k)).push(p); }
          for (const list of pieces.values()) {
            const people = list.map((p) => { const clip = [CLIP.cheer, CLIP.clap, CLIP.wave, CLIP.idle, CLIP.cheer][Math.floor(rand() * 5)]; return { look: randomLook(rand, { kids: .15, jackets: .2 }), ...p, clip, phase: rand(), rate: clipRate(clip) }; });
            // ([open items, 6 Dec] by distance: the 'lo' figures near, the 'far' ones (~64 triangles) further, none past
            //  CROWD_FAR_M — the whole crowd at 'lo' had been ~2.2 M of Long Valley's 3.9 M triangles from the lock)
            const near = staticCrowdMesh(people, mat, 'Pic crowd'), far = staticCrowdMesh(people, mat, 'Pic crowd (far)', 'far');
            for (const m of [near, far]) { host.own(m.geometry); host.group.add(m); }
            const c = near.boundingSphere.center;
            (host.distanceLods ||= []).push({ x: c.x, z: c.z, r: near.boundingSphere.radius, bands: [[near, 0, CROWD_LO_M], [far, CROWD_LO_M, CROWD_FAR_M]] });
          }
          tris['race: people'] = crowd.length;
        }).catch((err) => console.warn(`Pic crowd: ${err.message}`));
      }
    },
  };
}
