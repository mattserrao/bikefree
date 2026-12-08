// Long Valley — the LANDES DES BRUMES (7 Dec 2026; see index.js), placed by tools/longvalley/placements/moor.py:
//
//   lv_moor   the moor's dressing (Brittany's Monts d'Arrée in spirit): granite tors on the rises (stacked, weathered
//             blocks), a row of standing stones beside the moor road, a roofless chapel, boulders along the road.
//             The heather, gorse and bracken are the ground shader's (materials/graph-ground.js MOOR, profile.moor).
// Heights are read at run time (L.heightAt); everything goes into the landmarks' solid builder (ctx.S, one draw).
import * as THREE from '../../../../../vendor/three.js';
import { HASH_GLSL } from '../../materials/glsl-noise.js';
import { RockBuilder } from '../../landscape/redrock.js';
import { dressRoute } from './race-dress.js';   // ([8 Dec, pass 3]) race-day pennants and gantries
import { setTrim } from '../../materials/lv-trim.js';
import { Herds } from '../../life/figures/animals.js';   // ([7 Dec, pass 2] the moor's sheep and ponies)

const TAU = Math.PI * 2;
const hash = (k) => { const s = Math.sin(k * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); };
const C = (hex) => new THREE.Color(hex);
const GRANITE = [C('#7f7c75'), C('#8e8a82'), C('#6f6c66'), C('#99948b')], LICHEN = C('#9a9a6a');

/** Low mist in a hollow: a soft sheet a couple of metres up, its edges and holes by drifting noise, densest at dawn. */
function mistMaterial(uTime) {
  return new THREE.ShaderMaterial({
    uniforms: { uTime },
    vertexShader: 'varying vec2 vUv; varying vec3 vW; void main() { vUv = uv; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `uniform float uTime; varying vec2 vUv; varying vec3 vW;
      ${HASH_GLSL}
      void main() {
        float r = length(vUv - .5) * 2.;
        vec2 p = vW.xz * .012 + vec2(uTime * .006, uTime * .002);
        float d = (vn2(p) * .6 + vn2(p * 2.7 + 5.) * .4) * (1. - smoothstep(.3, 1., r));
        gl_FragColor = vec4(vec3(.92, .93, .95), smoothstep(.25, .7, d) * .22);
      }`,
    transparent: true, depthWrite: false,
  });
}

export function moorModels(ctx) {
  const { S, local, L } = ctx;
  const host = ctx.host, herds = new Herds(), mists = [], bogs = [];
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
      // ([8 Dec, pass 3]) by the chapel: its holy well (a granite ring, dark water, a lintel stone) and a wayside cross
      count('chapel', () => {
        if (!l.well && !l.cross) return;
        setTrim(S, 'granite');   // (the trim sheet's granite: plain S boxes read as sandstone)
        if (l.well) {
          const c = local(l.well[0], l.well[1]), g = H(c.x, c.z);
          if (g != null) {
            S.color('#5d5c58'); S.cylinder(c.x, g - .4, c.z, 1.6, 1.15, 10);
            S.color('#1b2226'); S.cylinder(c.x, g + .72, c.z, 1.15, .04, 10);
            S.color('#6a6863'); S.box(c.x - 1.4, g - .2, c.z, .5, 1.9, .5); S.box(c.x + 1.4, g - .2, c.z, .5, 1.9, .5); S.box(c.x, g + 1.7, c.z, 3.6, .45, .7);
          }
        }
        if (l.cross) {
          const c = local(l.cross[0], l.cross[1]), g = H(c.x, c.z), yaw = l.cross[2] || 0;
          if (g != null) {
            S.color('#5f5e59'); S.box(c.x, g - .5, c.z, 1.5, .9, 1.5, yaw);
            S.color('#6c6a65'); S.box(c.x, g + .4, c.z, .42, 3.2, .3, yaw); S.box(c.x, g + 2.55, c.z, 1.6, .38, .3, yaw);
            for (let k = 0; k < 8; k++) { const a = k * TAU / 8, x = Math.cos(a) * .62, y = Math.sin(a) * .62; S.box(c.x + Math.cos(yaw) * x, g + 2.74 + y - .09, c.z - Math.sin(yaw) * x, .26, .18, .3, yaw); }   /* (the ring) */
          }
        }
        setTrim(S, null);
      });
      // ([8 Dec, pass 3]) boulder fields: low granite blocks strewn down a slope below the tors
      count('boulders', () => {
        (l.fields || []).forEach(([la, lo, r, n], f) => {
          const c = local(la, lo);
          for (let k = 0; k < n; k++) {
            const a = hash(f * 31 + k) * TAU, d = Math.sqrt(hash(f * 17 + k * 3)) * r, x = c.x + Math.cos(a) * d, z = c.z + Math.sin(a) * d;
            if (!offWay(x, z, 5)) continue;
            const y = H(x, z); if (y == null) continue;
            const rr = .5 + hash(k * 7 + f) * 1.4; block(x, y - .1, z, rr, rr * (.45 + .3 * hash(k + f * 5)), 9000 + f * 100 + k, H);
          }
        });
      });
      // ([8 Dec, pass 3]) hawthorns bent by the west wind: a leaning trunk and a crown swept east, flat on its windward side
      count('hawthorns', () => {
        (l.thorns || []).forEach(([la, lo, sz], k) => {
          const c = local(la, lo); if (!offWay(c.x, c.z, 4)) return;
          const g = H(c.x, c.z); if (g == null) return;
          const h = (2.6 + 1.4 * hash(k * 3.7)) * sz, lean = (1.6 + hash(k * 5.1)) * sz, wx = Math.cos(l.windYaw ?? 0), wz = -Math.sin(l.windYaw ?? 0);
          S.color('#4a3a2c'); S.beam(new THREE.Vector3(c.x, g - .2, c.z), new THREE.Vector3(c.x + wx * lean, g + h * .72, c.z + wz * lean), .28 * sz, .28 * sz);
          const R = new RockBuilder(), cr = 1.5 * sz, ch = 1.6 * sz, cx = c.x + wx * (lean + cr * .55), cz = c.z + wz * (lean + cr * .55);
          R.lathe(cx, g + h * .55, cz, [[cr * .6, 0], [cr, ch * .35], [cr * .8, ch * .75], [cr * .25, ch]], 7, {
            seed: 700 + k, rough: .3, freq: .9, sink: 0,
            rOf: (a) => (1 + .7 * Math.max(0, Math.cos(a - Math.atan2(wz, wx)))) * (.85 + .15 * Math.sin(a * 3 + k)),
            colorAt: (t) => C(hash(k) < .5 ? '#3f4f2b' : '#4b5a30').lerp(C('#6b5a3a'), .15 * t),
          });
          putRock(R, cx, g + h * .55 + ch * .4, cz);
        });
      });
      // ([8 Dec, pass 3]) a ruined farmstead: the longhouse and its byre in rubble walls to different heights, a fallen
      // gable, and the line of its field's dry-stone wall, broken
      count('farmstead', () => {
        if (!l.farm) return;
        const [la, lo, yaw] = l.farm, c = local(la, lo), g = H(c.x, c.z); if (g == null) return;
        setTrim(S, 'granite');
        const at = (u, v) => ({ x: c.x + Math.cos(yaw) * u - Math.sin(yaw) * v, z: c.z - Math.sin(yaw) * u - Math.cos(yaw) * v });
        const wall = (u0, v0, u1, v1, h, T, seed) => {
          const L0 = Math.hypot(u1 - u0, v1 - v0), n = Math.max(1, Math.ceil(L0 / 1.4)), yw = yaw + Math.atan2(v1 - v0, u1 - u0);
          for (let i = 0; i < n; i++) {
            if (hash(seed + i * 1.3) < .12) continue;   // (gaps)
            const t = (i + .5) / n, p = at(u0 + (u1 - u0) * t, v0 + (v1 - v0) * t), gg = H(p.x, p.z) ?? g;
            const hh = h * (.35 + .65 * hash(seed * 3 + i)); S.color(hash(seed + i) < .5 ? '#5d5c58' : '#6a6863');
            S.box(p.x, gg - .3, p.z, L0 / n + .05, hh + .3, T, yw);
          }
        };
        wall(-9, -3.5, 9, -3.5, 2.4, .8, 1); wall(9, -3.5, 9, 3.5, 3.6, .8, 2); wall(9, 3.5, -9, 3.5, 1.8, .8, 3); wall(-9, 3.5, -9, -3.5, 1.2, .8, 4);
        wall(-9, -3.5, -17, -3.5, 1.5, .7, 5); wall(-17, -3.5, -17, 3.5, 1.1, .7, 6); wall(-17, 3.5, -9, 3.5, .9, .7, 7);
        const F = [[12, -10], [60, -14], [66, 40], [14, 46], [12, 8]];
        for (let i = 0; i + 1 < F.length; i++) wall(F[i][0], F[i][1], F[i + 1][0], F[i + 1][1], 1.25, .6, 20 + i * 7);
        setTrim(S, null);
      });
      // ([7 Dec, pass 2]) the stone circle: thirteen stones round a rise, one fallen, a taller one at its east
      count('circle', () => {
        if (!l.circle) return;
        const c = local(l.circle[0], l.circle[1]), rr = l.circle[2];
        for (let k = 0; k < 13; k++) {
          const a = k * TAU / 13 + .1, x = c.x + Math.cos(a) * rr, z = c.z + Math.sin(a) * rr, g = H(x, z); if (g == null) continue;
          const tall = k === 0 ? 3.6 : 1.4 + hash(k * 2.7) * 1.3, w = .7 + hash(k * 1.3) * .4, R = new RockBuilder();
          if (k === 7) { block(x, g - .2, z, 1.6, .9, 700 + k, H); continue; }   // (the fallen one)
          R.lathe(x, g - .4, z, [[w, 0], [w * 1.03, tall * .45], [w * .82, tall * .85], [w * .35, tall]], 6, {
            seed: 600 + k, rough: .25, freq: .5, rOf: (a2) => 1 - .6 * Math.abs(Math.sin(a2 - a)),
            colorAt: (t, yy, a2) => GRANITE[Math.floor(hash(k + a2) * 4)].clone().lerp(LICHEN, .35 * t),
          });
          putRock(R, x, g + tall * .4, z);
        }
      });
      // the boardwalk over the bog: oak planks on posts, a hand's breadth over the peat
      count('boardwalk', () => {
        const pts = (l.boardwalk || []).map(([la, lo]) => local(la, lo));
        for (let i = 0; i + 1 < pts.length; i++) {
          const a = pts[i], b = pts[i + 1], len = Math.hypot(b.x - a.x, b.z - a.z), n = Math.ceil(len / 1.2), yaw = Math.atan2(-(b.z - a.z), b.x - a.x);
          for (let k = 0; k < n; k++) {
            const t = (k + .5) / n, x = a.x + (b.x - a.x) * t, z = a.z + (b.z - a.z) * t, g = H(x, z); if (g == null) continue;
            S.color(k % 3 ? '#7a6248' : '#6c5640'); S.box(x, Math.max(g, 0) + .35, z, .28 * 1.2 / .28 * .25, .08, 1.5, yaw);
            if (k % 3 === 0) for (const sd of [-1, 1]) { S.color('#4f3e2d'); S.box(x - Math.sin(yaw) * sd * .7 * 0, g - .3, z + sd * .7 * Math.cos(yaw) * 0, .14, .7, .14, yaw); }
          }
        }
      });
      // the flocks and the ponies (the farm kit's sheep; ponies as small horses), grazing
      for (const [la, lo, kind, n] of l.flocks || []) {
        const c = local(la, lo);
        for (let k = 0; k < n; k++) {
          const a = hash(c.x + k) * TAU, r = 3 + hash(c.z + k * 3) * (kind === 'pony' ? 22 : 16), x = c.x + Math.cos(a) * r, z = c.z + Math.sin(a) * r;
          if (!offWay(x, z, 4)) continue;
          const g = H(x, z); if (g == null) continue;
          const kd = kind === 'pony' ? ['horseGrey', 'horseBay', 'horseChestnut'][k % 3] : kind;
          herds.add(kd, x, g, z, hash(x * 3 + z) * TAU, { walk: hash(k * 7) < .3, radius: kind === 'pony' ? 8 : 5 });
        }
      }
      // the bog's pools: dark peat water on the ground's own heights, rimmed with bog grass
      for (const [la, lo, a0, b0, ang] of l.bog || []) {
        const c = local(la, lo), g = H(c.x, c.z); if (g == null) continue;
        const ca = Math.cos(ang), sa = -Math.sin(ang), P = [c.x, g + .1, c.z], I = [], NR = 4, NA = 22;
        for (let r = 1; r <= NR; r++) for (let k = 0; k < NA; k++) { const t = k * TAU / NA, u = Math.cos(t) * a0 * r / NR * (1 + .12 * Math.sin(t * 3 + a0)), v = Math.sin(t) * b0 * r / NR, x = c.x + u * ca - v * sa, z = c.z + u * sa + v * ca; P.push(x, Math.min((H(x, z) ?? g) + .1, g + .2), z); }
        for (let k = 0; k < NA; k++) I.push(0, 1 + (k + 1) % NA, 1 + k);
        for (let r = 1; r < NR; r++) for (let k = 0; k < NA; k++) { const a = 1 + (r - 1) * NA + k, b = 1 + (r - 1) * NA + (k + 1) % NA; I.push(a, b, a + NA, b, b + NA, a + NA); }
        const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); gg.setIndex(I); gg.computeVertexNormals();
        bogs.push(gg);
        for (let k = 0; k < 30; k++) { const t = k * TAU / 30, u = Math.cos(t) * a0 * 1.08, v = Math.sin(t) * b0 * 1.08, x = c.x + u * ca - v * sa, z = c.z + u * sa + v * ca, gz = H(x, z) ?? g; S.color(k % 2 ? '#7d7a3e' : '#6a6b36'); S.box(x, gz - .05, z, .5, .45 + .3 * hash(k + a0), .5, k); }
      }
      for (const [la, lo, r] of l.mist || []) { const c = local(la, lo), g = H(c.x, c.z); if (g != null) mists.push({ x: c.x, y: g + 2.2, z: c.z, r }); }

      // ([8 Dec, pass 3]) race day on the Tour de la Lande: pennants along the moor road, gantries at the stem and round the loop
      count('race', () => {
        const edges = (L.edges || []).filter((e) => (l.roads || []).includes(e.name));
        const wOf = (e) => (L.wOf ? L.wOf(e) : 7), inDeck = (e, i) => (e.bridges || []).some(([a, b]) => i >= a - 6 && i <= b + 6);
        dressRoute({ S, H, offWay, V: (x, y, z) => new THREE.Vector3(x, y, z) }, edges, { wOf, inDeck, every: 260, gantries: [400, 5200, 10400] });
      });
      // the cuttings: where the moor road is cut into a rise, a dry-stone wall holds the bank back along its foot
      count('cutting walls', () => {
        const edges = (L.edges || []).filter((e) => (l.roads || []).includes(e.name));
        for (const e of edges) {
          const n = e.x.length, hw = (L.wOf ? L.wOf(e) : 7) / 2;
          for (const sd of [-1, 1]) {
            for (let i = 1; i + 1 < n; i++) {
              const tx = e.x[i + 1] - e.x[i - 1], tz = e.z[i + 1] - e.z[i - 1], tl = Math.hypot(tx, tz) || 1, nx = -tz / tl * sd, nz = tx / tl * sd;
              const o = hw + 1.4, x = e.x[i] + nx * o, z = e.z[i] + nz * o, g6 = H(e.x[i] + nx * (hw + 7), e.z[i] + nz * (hw + 7));
              if (g6 == null || g6 - e.ele[i] < 2.2 || !offWay(x, z, .4)) continue;
              const hgt = Math.min(2.4, (g6 - e.ele[i]) * .55), seg = Math.hypot(e.x[i + 1] - e.x[i], e.z[i + 1] - e.z[i]);
              const yaw = Math.atan2(-tz, tx);
              for (let c = 0; c < 3; c++) { S.color(GRANITE[(i + c) % 4]); S.box(x + tx / tl * (c - 1) * seg / 3, e.ele[i] - .2 + (c % 2) * .05, z + tz / tl * (c - 1) * seg / 3, seg / 3 + .1, hgt, .7, yaw); }
              S.color('#5e5a52'); S.box(x, e.ele[i] - .2 + hgt, z, seg + .2, .18, .8, yaw);   // (the coping)
            }
          }
        }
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
  const uTime = host.uniforms?.uTime || { value: 0 };
  return {
    models,
    finish() {
      host.lvMoorStats = tris;
      if (herds.count) { const mats = new Map(); for (const m of herds.meshes(mats, uTime, 'Moor')) { host.own(m.geometry); host.group.add(m); } tris.animals = herds.count; }
      if (bogs.length) { const wm = host.own(new THREE.MeshStandardMaterial({ color: '#2b2a22', roughness: .08, metalness: 0 })); for (const g of bogs) { const m = new THREE.Mesh(host.own(g), wm); m.name = 'Moor bog pool'; host.group.add(m); } }
      if (mists.length) {
        const mat = host.own(mistMaterial(uTime));
        for (const m0 of mists) { const g = new THREE.PlaneGeometry(m0.r * 2, m0.r * 2, 20, 20); g.rotateX(-Math.PI / 2); { const pa = g.attributes.position; for (let i = 0; i < pa.count; i++) { const h = H(m0.x + pa.getX(i), m0.z + pa.getZ(i)); pa.setY(i, (h ?? m0.y - 2.2) + 2.2 - m0.y); } }  /* (draped on the ground: a flat sheet cut the hollow's sides in hard lines) */ const m = new THREE.Mesh(host.own(g), mat); m.position.set(m0.x, m0.y, m0.z); m.name = 'Moor mist'; m.renderOrder = 2; host.group.add(m); }
      }
    },
  };
}
