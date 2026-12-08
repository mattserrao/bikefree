// Long Valley — the LANDES DES BRUMES (7 Dec 2026; see index.js), placed by tools/longvalley/placements/moor.py:
//
//   lv_moor   the moor's dressing (Brittany's Monts d'Arrée in spirit): granite tors on the rises (stacked, weathered
//             blocks), a row of standing stones beside the moor road, a roofless chapel, boulders along the road.
//             The heather, gorse and bracken are the ground shader's (materials/graph-ground.js MOOR, profile.moor).
// Heights are read at run time (L.heightAt); everything goes into the landmarks' solid builder (ctx.S, one draw).
import * as THREE from '../../../../../vendor/three.js';
import { RockBuilder } from '../../landscape/redrock.js';
import { setTrim } from '../../materials/lv-trim.js';

const TAU = Math.PI * 2;
const hash = (k) => { const s = Math.sin(k * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); };
const C = (hex) => new THREE.Color(hex);
const GRANITE = [C('#7f7c75'), C('#8e8a82'), C('#6f6c66'), C('#99948b')], LICHEN = C('#9a9a6a');

export function moorModels(ctx) {
  const { S, local, L } = ctx;
  const tris = {};
  const H = (x, z) => L.heightAt(x, z);
  const offWay = (x, z, r) => (L.wayDist ? L.wayDist(x, z, r + 2) >= r : true);
  const count = (label, f) => { const s0 = S.i.length; f(); tris[label] = (tris[label] || 0) + (S.i.length - s0) / 3; };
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
  /** A rounded granite block (a tor's piece, a boulder): flat-bedded, lichen on its top. */
  const block = (x, y, z, rr, hh, seed, ground = null) => {
    const R = new RockBuilder(), ang = hash(seed * 1.7) * TAU;
    R.lathe(x, y, z, [[rr * .85, 0], [rr, hh * .2], [rr * .98, hh * .6], [rr * .8, hh * .9], [rr * .35, hh]], 9, {
      seed, rough: .3, freq: .3, sink: ground ? Math.min(1, rr * .3) : 0, ground,
      rOf: (a) => (1 - .25 * Math.abs(Math.sin(a - ang))) * (1 + .12 * Math.sin(a * 3 + seed)),
      colorAt: (t, yy, a) => GRANITE[Math.floor(hash(seed + a + Math.floor(yy)) * 4)].clone().lerp(LICHEN, .35 * Math.max(0, t - .6) * hash(seed * 2.3)),
    });
    putRock(R, x, y + hh * .4, z);
  };

  const models = {
    lv_moor(l) {
      setTrim(S, null);
      // the tors: a few stacks of blocks on a rise, the stacks' blocks smaller upward
      count('tors', () => {
        (l.tors || []).forEach(([la, lo, sz], t) => {
          const c = local(la, lo);
          for (let k = 0; k < 5; k++) {
            const a = hash(t * 7 + k) * TAU, r = k ? 6 + hash(t * 3 + k) * 14 * sz : 0, x = c.x + Math.cos(a) * r, z = c.z + Math.sin(a) * r;
            if (!offWay(x, z, 8)) continue;
            let y = H(x, z); if (y == null) continue;
            const n = 2 + Math.floor(hash(t * 11 + k) * 3 * sz);
            for (let j = 0; j < n; j++) {
              const rr = (3.4 - j * .7) * sz * (.8 + .4 * hash(t + k + j)), hh = rr * (.55 + .2 * hash(j + k * 3));
              block(x + (hash(j * 5 + k) - .5) * 1.2, y - (j ? .15 : 0), z + (hash(j * 9 + k) - .5) * 1.2, rr, hh, t * 100 + k * 10 + j, j ? null : H);
              y += hh * .88;
            }
          }
        });
      });
      // the standing stones: tall slabs, a little out of true
      count('stones', () => {
        (l.stones || []).forEach(([la, lo], k) => {
          const c = local(la, lo); if (!offWay(c.x, c.z, 2)) return;
          const g = H(c.x, c.z); if (g == null) return;
          const h = 1.6 + hash(k * 3.1) * 1.8, w = .8 + hash(k * 1.7) * .5, R = new RockBuilder();
          R.lathe(c.x, g - .4, c.z, [[w, 0], [w * 1.02, h * .4], [w * .85, h * .85], [w * .4, h]], 6, {
            seed: k * 17, rough: .25, freq: .5, rOf: (a) => (1 - .62 * Math.abs(Math.sin(a - .4))),
            colorAt: (t, yy, a) => GRANITE[Math.floor(hash(k + a) * 4)].clone().lerp(LICHEN, .3 * t),
          });
          putRock(R, c.x, g + h * .4, c.z);
        });
      });
      // the chapel: four rubble walls standing to different heights, a gable, no roof
      count('chapel', () => {
        if (!l.chapel) return;
        const c = local(l.chapel[0], l.chapel[1]), yaw = l.chapel[2] || 0, g = H(c.x, c.z); if (g == null) return;
        const W = 7, D = 13, T = .8, col = '#7b776f';
        const at = (u, v) => ({ x: c.x + Math.cos(yaw) * u - Math.sin(yaw) * v, z: c.z + Math.sin(yaw) * u + Math.cos(yaw) * v });
        S.color(col);
        const wall = (u0, v0, u1, v1, h) => {
          const n = Math.ceil(Math.hypot(u1 - u0, v1 - v0) / 1.5);
          for (let i = 0; i < n; i++) {
            const t0 = i / n, t1 = (i + 1) / n, p = at(u0 + (u1 - u0) * (t0 + t1) / 2, v0 + (v1 - v0) * (t0 + t1) / 2);
            const hh = h * (.55 + .45 * hash(i * 3.3 + u0 + v0)), gg = H(p.x, p.z) ?? g;
            S.color(hash(i + u0) < .5 ? col : '#8a857c');
            S.box(p.x, gg - .3, p.z, 1.5 * Math.hypot(u1 - u0, v1 - v0) / n / 1.5 + .05, hh + .3, T, Math.atan2(-(v1 - v0), u1 - u0) - yaw * 0 + 0);
          }
        };
        wall(-W / 2, -D / 2, W / 2, -D / 2, 5.5); wall(W / 2, -D / 2, W / 2, D / 2, 3.2); wall(W / 2, D / 2, -W / 2, D / 2, 4.2); wall(-W / 2, D / 2, -W / 2, -D / 2, 2.6);
        const a = at(-W / 2, -D / 2), b = at(W / 2, -D / 2), m = at(0, -D / 2);
        S.color(col); S.triangle(new THREE.Vector3(a.x, g + 5.4, a.z), new THREE.Vector3(m.x, g + 8.4, m.z), new THREE.Vector3(b.x, g + 5.4, b.z));
        S.triangle(new THREE.Vector3(b.x, g + 5.4, b.z), new THREE.Vector3(m.x, g + 8.4, m.z), new THREE.Vector3(a.x, g + 5.4, a.z));
      });
      // boulders along the moor road
      count('boulders', () => {
        const edges = (L.edges || []).filter((e) => (l.roads || []).includes(e.name));
        let k = 0;
        for (const e of edges) {
          const n = e.x.length, hw = (L.wOf ? L.wOf(e) : 7) / 2;
          for (let i = 3; i + 3 < n; i += 3) for (const sd of [-1, 1]) {
            k++; if (hash(k * 1.91) > .16) continue;
            const tx = e.x[i + 1] - e.x[i - 1], tz = e.z[i + 1] - e.z[i - 1], tl = Math.hypot(tx, tz) || 1, o = hw + 4 + hash(k * 3.3) * 30;
            const x = e.x[i] - tz / tl * sd * o, z = e.z[i] + tx / tl * sd * o; if (!offWay(x, z, 3)) continue;
            const g = H(x, z); if (g == null) continue;
            const rr = .5 + hash(k * 5.5) ** 2 * 2.2; block(x, g, z, rr, rr * .7, 3000 + k, H);
          }
        }
      });
    },
  };
  return { models, finish() { ctx.host.lvMoorStats = tris; } };
}
