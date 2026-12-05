// Osnabrück · autumn street dressing (pass 2, item 8; scene field "streetDressing", hero os_dressing): what a clean old town has on
// its pavements in the middle of October — leaf drifts along the kerbs and at the feet of the Dom's and the Rathaus' steps,
// a few lime trees (clipped crowns, as on a German square) on the Domhof and the Marktplatz, benches, bollards and cycle racks.
// All of it is kit geometry (city.kitBuilder, one mesh, one draw call), placed by a hash along the Altstadt's own streets, clear
// of walls (city.buildingNear), of the rider's tube (keepOutOf) and of the carriageway.
import * as THREE from '../../../../../vendor/three.js';
import { hash, ribbon } from '../../core/mesh-builder.js';
import { ALTSTADT } from './altstadt-plans.js';
import { RELIEF_PANELS } from './relief-plans.js';

const ALTSTADT_GATE = { lat: 52.27667, lon: 8.1188644 };   // (schoeller-plans.js os_schoeller_gate's anchor)
const DOMHOF = [52.27712, 8.04422], MARKT = [52.27752, 8.04215];   // (the square east of the Dom's west front; the Marktplatz)
const WOOD = '#6a5740', IRON = '#2e3236', LEAVES = ['#a8742f', '#b88a35', '#94632c', '#c19a3d'], LIME = ['#b9a63d', '#c8aa3c', '#a3a53e', '#c7b04a'], BARK = '#4e4439';

export function dressingModels(ctx) {
  const { city, L, local } = ctx;
  return {
    /** The Felix Schoeller gate's forecourt (15.10–15.16 km): granite kerb along the road's edge and clean slabs between it and the gate. */
    os_forecourt() {
      if (!city.trimSheet) return;
      const route = city.route, ix = city.index, S = city.kitBuilder();
      const at = (s) => {
        const i = Math.min(route.dist.length - 2, Math.max(0, Math.floor(s / 10))), f = (s - route.dist[i]) / 10;
        return { x: ix.xs[i] + (ix.xs[i + 1] - ix.xs[i]) * f, y: route.ele[i] + (route.ele[i + 1] - route.ele[i]) * f, z: ix.zs[i] + (ix.zs[i + 1] - ix.zs[i]) * f };
      };
      const g = local(ALTSTADT_GATE.lat, ALTSTADT_GATE.lon), mid = at(15130), m2 = at(15134);
      const tx = m2.x - mid.x, tz = m2.z - mid.z, tl = Math.hypot(tx, tz) || 1, nx = -tz / tl, nz = tx / tl;
      const side = (g.x - mid.x) * nx + (g.z - mid.z) * nz < 0 ? -1 : 1, hw = 3.5;
      const edge = [], apron = [];
      for (let s = 15096; s <= 15164; s += 4) {
        const a = at(s), b = at(s + 1), dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz) || 1, rx = -dz / l * side, rz = dx / l * side;
        edge.push({ x: a.x + rx * (hw + .1), y: a.y, z: a.z + rz * (hw + .1), yaw: Math.atan2(dx, dz) });
        apron.push({ x: a.x + rx * (hw + .2 + 3.0), y: a.y + .035, z: a.z + rz * (hw + .2 + 3.0) });
      }
      S.cur.aTS = [11, 0]; S.color(new THREE.Color('#b9b2a4'));
      ribbon(S, apron, 6.0, 0, 3);
      S.cur.aTS = [13, 0]; S.color(new THREE.Color('#aeb0ad'));
      for (let i = 0; i + 1 < edge.length; i++) {
        const a = edge[i], b = edge[i + 1], len = Math.hypot(b.x - a.x, b.z - a.z);
        S.box((a.x + b.x) / 2, a.y - .02, (a.z + b.z) / 2, .24, .17, len + .04, a.yaw);
      }
      S.keepOutOf(L.inRouteTube, { whole: true });
      if (S.count) { const mesh = new THREE.Mesh(city.own(S.geometry()), city.kitMaterial); mesh.receiveShadow = true; mesh.name = 'Schoeller gate forecourt'; city.group.add(mesh); }
    },
    os_dressing() {
      if (!city.trimSheet) return;
      const S = city.kitBuilder(), V = (x, y, z) => new THREE.Vector3(x, y, z);
      const cell = (id, h = 0) => { S.cur.aTS = [id, h]; };
      const dom = local(...DOMHOF), mkt = local(...MARKT);
      const near = (p, c, r) => Math.hypot(p.x - c.x, p.z - c.z) < r;
      const free = (x, z, r) => !city.buildingNear(x, z, r) && !L.inRouteTube(x, L.heightAt(x, z) + 1, z);
      let leaves = 0, benches = 0, bollards = 0, racks = 0, limes = 0;

      const drift = (x, z, len, wid, yaw, seed) => {
        cell(12, 0);
        for (let k = 0; k < 3; k++) {   // a drift: two or three overlapping flat leaf slabs
          const u = hash(seed * 7.13 + k), v = hash(seed * 3.7 + k * 5);
          const ox = (u - .5) * len * .4, oz = (v - .5) * wid * .6, c = Math.cos(yaw), s = Math.sin(yaw);
          const px = x + ox * c - oz * s, pz = z + ox * s + oz * c, h = L.heightAt(px, pz);
          S.color(new THREE.Color(LEAVES[Math.floor(hash(seed + k * 11) * LEAVES.length)]));
          S.box(px, h + .015, pz, len * (.55 + u * .45), .03 + v * .03, wid * (.6 + v * .4), yaw);
        }
        leaves++;
      };
      const bollard = (x, z) => {
        const h = L.heightAt(x, z); cell(0); S.color(new THREE.Color(IRON)); S.cylinder(x, h, z, .085, .86, 8);
        S.color(new THREE.Color('#d8d4c8')); S.cylinder(x, h + .78, z, .088, .06, 8); bollards++;
      };
      const bench = (x, z, yaw) => {   // yaw: the way the sitter looks (local z); local x runs across
        const h = L.heightAt(x, z), fx = Math.sin(yaw), fz = Math.cos(yaw), ax = Math.cos(yaw), az = -Math.sin(yaw); cell(0);
        S.color(new THREE.Color(IRON));
        for (const e of [-.75, .75]) S.box(x + ax * e, h, z + az * e, .06, .42, .42, yaw);          // the cast-iron ends
        S.color(new THREE.Color(WOOD));
        S.box(x, h + .42, z, 1.8, .05, .46, yaw);                                                   // the seat
        S.box(x - fx * .22, h + .58, z - fz * .22, 1.8, .26, .05, yaw);                             // the back
        benches++;
      };
      const rack = (x, z, yaw) => {   // yaw: along the row; five inverted-U hoops
        const h = L.heightAt(x, z), tx = Math.sin(yaw), tz = Math.cos(yaw), ax = Math.cos(yaw), az = -Math.sin(yaw); cell(0); S.color(new THREE.Color('#8a8e92'));
        for (let k = 0; k < 5; k++) {
          const e = (k - 2) * .62, px = x + tx * e, pz = z + tz * e;
          for (const o of [-.25, .25]) S.box(px + ax * o, h, pz + az * o, .04, .8, .04, yaw);
          S.box(px, h + .78, pz, .54, .04, .04, yaw);
        }
        racks++;
      };
      const lime = (x, z, seed) => {   // a clipped lime: bole, then three stacked drum-shaped crowns
        const h = L.heightAt(x, z), k = .85 + hash(seed) * .35; cell(0);
        S.color(new THREE.Color(BARK)); S.cylinder(x, h, z, .2 * k, 3.4 * k, 7, .16 * k);
        const col = new THREE.Color(LIME[Math.floor(hash(seed * 1.7) * LIME.length)]);
        S.color(col.clone().multiplyScalar(.9)); S.cylinder(x, h + 3.2 * k, z, 2.9 * k, 1.5 * k, 10, 2.5 * k);
        S.color(col); S.cylinder(x, h + 4.5 * k, z, 3.1 * k, 1.5 * k, 10, 2.2 * k);
        S.color(col.clone().multiplyScalar(1.07)); S.cylinder(x, h + 5.8 * k, z, 2.4 * k, 1.1 * k, 9, 1.2 * k);
        limes++;
      };

      // 1. along the Altstadt's streets: kerb drifts everywhere, the furniture only on the two squares
      let n = 0;
      for (const st of city.streets) {
        if (st.bridge || st.cls > 7 || !st.pts || st.pts.length < 2 || !city._inAltstadt(st.pts)) continue;
        let d = 0, nextAt = 3 + hash(n * 3.3) * 6, ci = 0;
        for (let i = 1; i < st.pts.length; i++) {
          const a = st.pts[i - 1], b = st.pts[i], seg = Math.hypot(b.x - a.x, b.z - a.z); if (seg < .01) continue;
          const tx = (b.x - a.x) / seg, tz = (b.z - a.z) / seg, nx = -tz, nz = tx, yaw = Math.atan2(tx, tz);
          while (d + seg >= nextAt) {
            const f = (nextAt - d) / seg, px = a.x + (b.x - a.x) * f, pz = a.z + (b.z - a.z) * f; nextAt += 6 + hash(n * 1.9 + ci * 4.1) * 8; ci++;
            const side = hash(n * 5.1 + ci) < .5 ? -1 : 1, off = st.width / 2 + .42, q = hash(n * 2.3 + ci * 7.7);
            const kx = px + nx * side * off, kz = pz + nz * side * off;
            if (!free(kx, kz, 1.2)) continue;
            if (q < .55) drift(kx, kz, 2.2 + hash(ci * 3.1 + n) * 3.2, .5 + hash(ci + n * 2) * .45, yaw, n * 31 + ci);
            const onSquare = near({ x: px, z: pz }, dom, 70) || near({ x: px, z: pz }, mkt, 55);
            if (!onSquare) continue;
            const wx = px + nx * side * (st.width / 2 + 1.6), wz = pz + nz * side * (st.width / 2 + 1.6);
            if (!free(wx, wz, 1.4)) continue;
            if (q > .93) bench(wx, wz, Math.atan2(-nx * side, -nz * side));
            else if (q > .86) rack(wx, wz, yaw);
            else if (q > .6 && q < .66) { bollard(px + nx * side * (st.width / 2 + .7), pz + nz * side * (st.width / 2 + .7)); bollard(px + nx * side * (st.width / 2 + .7) + tx * 2.2, pz + nz * side * (st.width / 2 + .7) + tz * 2.2); }
            else if (q > .66 && q < .72 && near({ x: px, z: pz }, dom, 70) && free(px + nx * side * (st.width / 2 + 3.6), pz + nz * side * (st.width / 2 + 3.6), 4.5)) lime(px + nx * side * (st.width / 2 + 3.6), pz + nz * side * (st.width / 2 + 3.6), n * 13 + ci);
          }
          d += seg;
        }
        n++;
      }
      // 2. at the feet of the Dom's and the Rathaus' fronts (the steps and the portal): drifts against the wall
      for (const q of RELIEF_PANELS) {
        if (q.id !== 'dom_west' && q.id !== 'rathaus_front') continue;
        const a = ALTSTADT[q.asset], p = local(a.lat, a.lon), yaw = Math.atan2(q.t[0], -q.t[1]);
        const nW = q.id === 'dom_west' ? [.6, q.W - .6, q.W / 2 - 3.3, q.W / 2 + 3.3] : [1.5, q.W - 1.5, q.W / 2 - 6.5, q.W / 2 + 6.5];
        nW.forEach((s, i) => {
          const dd = 1.1 + i * .35, x = p.x + q.o[0] + q.t[0] * s + q.n[0] * dd, z = p.z - (q.o[1] + q.t[1] * s + q.n[1] * dd);
          if (free(x, z, .6)) drift(x, z, 2.6, .8, yaw, 900 + i + (q.id === 'dom_west' ? 0 : 20));
        });
      }
      S.keepOutOf(L.inRouteTube, { whole: true });
      if (!S.count) return;
      const mesh = new THREE.Mesh(city.own(S.geometry()), city.kitMaterial);
      mesh.castShadow = mesh.receiveShadow = true; mesh.name = 'Altstadt street dressing';
      city.group.add(mesh);
      (ctx.out.altstadt ||= {}).dressing = { leaves, benches, bollards, racks, limes };
    },
  };
}
