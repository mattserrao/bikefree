// Long Valley — the GORGES DE LA BRUMETTE (7 Dec 2026, pass 2; route B), placed by tools/longvalley/placements/gorge.py:
//
//   lv_gorge   the gorge floor's dressing: granite boulders along la Brumette and three small falls (white water over a
//              step of rock), reeds and rushes round the Étang des Gorges, the mill's wheel turning in the stream, cows
//              grazing the floor (the farm kit's Holsteins and Jerseys). The water is the creek ribbon (heroes.py) and
//              the tarn's pool; the mill and the hut are the map's buildings.
import * as THREE from '../../../../../vendor/three.js';
import { RockBuilder } from '../../landscape/redrock.js';
import { setTrim } from '../../materials/lv-trim.js';
import { Herds } from '../../life/figures/animals.js';

const TAU = Math.PI * 2;
const hash = (k) => { const s = Math.sin(k * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); };
const C = (hex) => new THREE.Color(hex);
const GRANITE = [C('#7f7c75'), C('#8e8a82'), C('#6f6c66'), C('#99948b')], MOSS = C('#5a6a3a');

export function gorgeModels(ctx) {
  const { S, local, L, host } = ctx;
  const tris = {}, herds = new Herds();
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
  const boulder = (x, z, rr, seed) => {
    const g = H(x, z); if (g == null) return;
    const R = new RockBuilder(), hh = rr * (.5 + .3 * hash(seed));
    R.lathe(x, g, z, [[rr, 0], [rr * 1.02, hh * .35], [rr * .85, hh * .75], [rr * .3, hh]], 8, {
      seed, rough: .35, freq: .35, sink: rr * .35, ground: H, rOf: (a) => 1 + .18 * Math.sin(a * 3 + seed),
      colorAt: (t, yy, a) => GRANITE[Math.floor(hash(seed + a) * 4)].clone().lerp(MOSS, .4 * (1 - t) * hash(seed * 2)),
    });
    putRock(R, x, g + hh * .35, z);
  };
  let wheel = null;

  const models = {
    lv_gorge(l) {
      setTrim(S, null);
      const st = (l.stream || []).map(([la, lo]) => local(la, lo));
      // the stream's boulders: either bank, now and then one in the water
      count('stream rocks', () => {
        for (let i = 1; i + 1 < st.length; i++) {
          const a = st[i - 1], b = st[i + 1], dx = b.x - a.x, dz = b.z - a.z, dl = Math.hypot(dx, dz) || 1, nx = -dz / dl, nz = dx / dl;
          for (let k = 0; k < 3; k++) {
            const s0 = i * 7 + k; if (hash(s0 * 1.3) < .45) continue;
            const off = (hash(s0 * 2.1) - .5) * 9, x = st[i].x + nx * off + dx / dl * (hash(s0) - .5) * 8, z = st[i].z + nz * off + dz / dl * (hash(s0 * 3) - .5) * 8;
            if (!offWay(x, z, 2)) continue;
            boulder(x, z, .35 + hash(s0 * 4.7) ** 2 * 1.3, 300 + s0);
          }
        }
      });
      // the falls: a step of rock across the stream, white water spilling over it
      count('falls', () => {
        (l.falls || []).forEach(([la, lo], k) => {
          const c = local(la, lo); let i = 0, best = 1e9; st.forEach((p, j) => { const d = Math.hypot(p.x - c.x, p.z - c.z); if (d < best) { best = d; i = j; } });
          const a = st[Math.max(0, i - 1)], b = st[Math.min(st.length - 1, i + 1)], dx = b.x - a.x, dz = b.z - a.z, dl = Math.hypot(dx, dz) || 1, nx = -dz / dl, nz = dx / dl;
          const g = H(c.x, c.z) ?? 0, yaw = Math.atan2(-dz, dx);
          for (let j = -3; j <= 3; j++) boulder(c.x + nx * j * 1.7, c.z + nz * j * 1.7, .9 + hash(k * 9 + j) * .5, 500 + k * 10 + j);
          // (the white water at the water's own level, just under the banks' tops: the bed's height put it under the stream, and 6 m wide it ran up the banks)
          const bank = Math.min(H(c.x + nx * 3.4, c.z + nz * 3.4) ?? g, H(c.x - nx * 3.4, c.z - nz * 3.4) ?? g), wl = Math.max(g + .3, bank - .5);
          S.color('#eef3f4'); S.box(c.x + dx / dl * 1.1, wl + .05, c.z + dz / dl * 1.1, 1.6, .3, 4.6, yaw);
          S.color('#dfe9ec'); S.box(c.x + dx / dl * 2.4, wl - .25, c.z + dz / dl * 2.4, 1.8, .22, 4.8, yaw);
        });
      });
      // reeds and rushes round the tarn: clumps of blades at its edge
      count('reeds', () => {
        if (!l.tarn) return;
        const [la, lo, ta, tb, ang] = l.tarn, c = local(la, lo), ca = Math.cos(ang), sa = -Math.sin(ang);
        for (let k = 0; k < 150; k++) {
          const t = k * TAU / 150 + hash(k) * .03, r = 1.0 + (hash(k * 3) - .35) * .18;
          const u = Math.cos(t) * ta * r, v = Math.sin(t) * tb * r, x = c.x + u * ca - v * sa, z = c.z + u * sa + v * ca;
          if (hash(k * 7) < .2 || !offWay(x, z, 2)) continue;
          const g = H(x, z); if (g == null) continue;
          for (let j = 0; j < 5; j++) {
            // ([10 Dec audit, QC floating] each blade rooted at its own foot, in the ground itself (L.terrainAt: the
            //  surface height is the tarn's water over its shallows) — a clump's middle stood 0.4 m over the bank)
            const ox = (hash(k * 11 + j) - .5) * 1.6, oz = (hash(k * 13 + j) - .5) * 1.6, h = 1.1 + hash(k + j) * .9, gb = (L.terrainAt || H)(x + ox, z + oz) ?? g;
            S.color(j % 3 ? '#6f8a3a' : '#8a8f45'); S.box(x + ox, gb - .1, z + oz, .06, h, .06, hash(j + k) * 3);
            if (j === 0 && hash(k * 5) < .4) { S.color('#5a3b22'); S.box(x + ox, gb + h - .1, z + oz, .09, .28, .09, 0); }   // (a bulrush head)
          }
        }
      });
      // cows on the floor
      for (const [la, lo, n] of l.cows || []) {
        const c = local(la, lo);
        for (let k = 0; k < n; k++) {
          const a = hash(c.x + k * 3) * TAU, r = 2 + hash(c.z + k) * 12, x = c.x + Math.cos(a) * r, z = c.z + Math.sin(a) * r;
          if (!offWay(x, z, 4)) continue;
          const g = H(x, z); if (g == null) continue;
          herds.add(hash(x + z) < .7 ? 'holstein' : 'jersey', x, g, z, hash(x * 3) * TAU, { walk: hash(k * 5) < .25, radius: 5 });
        }
      }
      // the mill itself: granite walls and a slate roof on the bank behind the wheel (drawn here — as an OSM barn it was
      // taken for a farm's and hidden by the gorge's own cover)
      // a granite house with a slate roof: (centre, yaw, length, depth, eaves height, windows along each long side)
      const stoneHouse = (c, yaw, Ln, D, eh, wins) => {
        const co = Math.cos(yaw), si = Math.sin(yaw), hl = Ln / 2, hd = D / 2;
        const g0 = Math.min(...[[-hl, -hd], [hl, -hd], [hl, hd], [-hl, hd], [0, 0]].map(([u, v]) => H(c.x + u * co + v * si, c.z - u * si + v * co) ?? 0));
        const P = (u, y, v) => new THREE.Vector3(c.x + u * co + v * si, y, c.z - u * si + v * co);
        S.color('#8a8274'); S.box(c.x, g0 - 1, c.z, Ln, eh + 1, D, yaw);
        const e = g0 + eh - .05, r = e + D * .46, o = .4;
        S.color('#4a4d52'); S.quad(P(-hl - o, e, -hd - o), P(hl + o, e, -hd - o), P(hl + o, r, 0), P(-hl - o, r, 0)); S.quad(P(hl + o, e, hd + o), P(-hl - o, e, hd + o), P(-hl - o, r, 0), P(hl + o, r, 0));
        S.color('#8a8274'); S.triangle(P(-hl, e, hd), P(-hl, e, -hd), P(-hl, r, 0)); S.triangle(P(hl, e, -hd), P(hl, e, hd), P(hl, r, 0));
        S.color('#2c2622');
        for (let k = 0; k < wins; k++) { const u = (k + .5) * Ln / wins - hl; for (const sd of [-1, 1]) S.box(c.x + u * co + sd * (hd + .02) * si, g0 + eh * .5, c.z - u * si + sd * (hd + .02) * co, 1.1, 1.3, .1, yaw); }
        S.box(c.x - (hd + .02) * si, g0, c.z - (hd + .02) * co, 1.6, 2.4, .1, yaw);
      };
      // the mill and the hut by the tarn: drawn here (as OSM barn and shed they're a farm's kinds, hidden by the gorge's cover)
      if (l.mill) count('mill', () => stoneHouse(local(l.mill[0], l.mill[1]), l.mill[2], 14, 7, 6.2, 3));
      if (l.hut) count('mill', () => stoneHouse(local(l.hut[0], l.hut[1]), l.hut[2], 7, 5, 2.8, 1));
      // the mill's wheel: an undershot wheel turning in the stream beside the mill
      if (l.wheel) {
        const c = local(l.wheel[0], l.wheel[1]), g = H(c.x, c.z) ?? 0, yaw = l.wheel[2];
        const gW = new THREE.Group(), wood = new THREE.MeshStandardMaterial({ color: '#5b4330', roughness: .9 });
        const R = 3.2, W = 1.4;
        const rim = new THREE.TorusGeometry(R, .14, 6, 28);
        for (const sd of [-1, 1]) { const m = new THREE.Mesh(rim, wood); m.position.z = sd * W / 2; gW.add(m); }
        for (let k = 0; k < 16; k++) { const a = k * TAU / 16, pad = new THREE.Mesh(new THREE.BoxGeometry(.9, .1, W), wood); pad.position.set(Math.cos(a) * R, Math.sin(a) * R, 0); pad.rotation.z = a; gW.add(pad); }
        for (let k = 0; k < 4; k++) { const sp = new THREE.Mesh(new THREE.BoxGeometry(2 * R, .12, .12), wood); sp.rotation.z = k * Math.PI / 4; gW.add(sp); }
        gW.add(new THREE.Mesh(new THREE.CylinderGeometry(.22, .22, W + .6, 8).rotateX(Math.PI / 2), wood));
        const o = new THREE.Group(); o.add(gW); o.position.set(c.x, g + R - 1.4, c.z); o.rotation.y = yaw; o.name = 'Moulin de la Brumette wheel';
        host.group.add(o); wheel = gW;
        for (const m of gW.children) host.own(m.geometry); host.own(wood);
      }
    },
  };
  const uTime = host.uniforms?.uTime || { value: 0 };
  return {
    models,
    tick(time) { if (wheel) wheel.rotation.z = -time * .45; },
    finish() {
      host.lvGorgeStats = tris;
      if (herds.count) { const mats = new Map(); for (const m of herds.meshes(mats, uTime, 'Gorge')) { host.own(m.geometry); host.group.add(m); } tris.animals = herds.count; }
    },
  };
}
