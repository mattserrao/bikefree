// Central Park's furniture and verge along the drives (NYC alive pass, user 5 Dec 2026: items 4, 5, 9, 12), one effect:
//   parkProps   from the alive kit (models/nyc/alive.json, tools/blender/nyc/alive.py), one vertex-colour mesh a tile:
//     benches   the 1939 World's Fair settees in rows along the drive's verges (a slow noise picks where a row runs),
//               facing the drive, each with its small brass name plaque; a litter basket or a recycling bin at a row's end
//     signs     a Conservancy wayfinding post beside each path crossing (on the far side, by the zebra)
//     leaves    raked leaf piles on the verges now and then (early fall)
//     erratics  glacial erratics — rounded, lichen-grey boulders — out on the lawns beside the drive
//     sites     fixed pieces at their places (opts.sites [{ kit, lat, lon, face: [lat, lon] }]): the food carts and their
//               umbrellas at the entrances, the Citi Bike stations at the park's edges
// It also leaves the places people use for the park's life (world.parkSpots: benches to sit on, the carts' vendors,
// js/world/toolbox/life/park-life.js). Light (qualityKey 'low') draws no erratics, piles or signs: benches, bins and sites only.
// Options: { kinds: ['drive'], benchRows: .35, benchEvery: 6.5, leafEvery: 45, rockEvery: 110, sites: [] }.
import * as THREE from '../../../../vendor/three.js';
import { litMaterial } from '../materials/lit.js';
import { hash } from '../core/mesh-builder.js';
import { due } from '../core/jobs.js';
import { curvePoint, deckSpans } from '../../graph/curves.js';
import { findCrossings } from '../city/nyc-crossings.js';

const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _v = new THREE.Vector3(), _n = new THREE.Vector3(), _n3 = new THREE.Matrix3(), UP = new THREE.Vector3(0, 1, 0);
const vnoise = (x, seed) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f), a = hash(i * 127.1 + seed * 311.7), b = hash((i + 1) * 127.1 + seed * 311.7); return a + (b - a) * u; };

export const parkProps = {
  install(world, opts = {}) {
    const kinds = new Set(opts.kinds || ['drive']), rows = opts.benchRows ?? .35, every = opts.benchEvery ?? 6.5, leafEvery = opts.leafEvery ?? 45, rockEvery = opts.rockEvery ?? 110;
    const light = world.qualityKey === 'low', lod = light ? '-lod1' : '';
    const mat = litMaterial({ vertexColors: true }, 'stone');
    const spots = (world.parkSpots ||= []), stats = (world.parkPropsStats ||= { benches: 0, bins: 0, piles: 0, erratics: 0, signs: 0, sites: 0, skipped: 0 });
    let crossings = null, sites = null;
    const pending = new Set();   // (tiles built before the landmarks' kits were in: built again once they are)
    const job = {
      tick() {
        if (!pending.size || !world.heroes?.host?.kits?.get('nyc_bench') || !world.ground) return;
        for (const t of pending) { pending.delete(t); if (world.tiles?.get?.(t.key) !== t) continue; for (const _ of job.tileJob(t)) { /* (run through: a few tiles, once) */ } }
      },
      *tileJob(t) {
        const kits = world.heroes?.host?.kits; if (!world.ground || !kits?.get('nyc_bench')) { stats.skipped++; pending.add(t); return; }
        const kit = (n) => kits.get(n + lod) || kits.get(n);
        let P = [], N = [], C = [], I = [];
        const add = (name, x, y, z, yaw, s = 1, sy = s, tone = 1) => {
          const g = kit(name); if (!g) return;
          _m.compose(_p.set(x, y, z), _q.setFromAxisAngle(UP, yaw), _s.set(s, sy, s)); _n3.getNormalMatrix(_m);
          const pa = g.attributes.position, na = g.attributes.normal, ca = g.attributes.color, b = P.length / 3;
          for (let i = 0; i < pa.count; i++) {
            _v.fromBufferAttribute(pa, i).applyMatrix4(_m); P.push(_v.x, _v.y, _v.z);
            _n.fromBufferAttribute(na, i).applyMatrix3(_n3).normalize(); N.push(_n.x, _n.y, _n.z);
            C.push(ca.getX(i) * tone, ca.getY(i) * tone, ca.getZ(i) * tone); I.push(b + i);
          }
        };
        const wet = (x, z) => world.poolAt && world.poolAt(x, z) > world.surfaceH(x, z) - .4;
        const clearOfWays = (x, z, r) => { const q = world.city?.roadNear?.(x, z, r); return !q || q.d - q.half > r; };
        crossings ||= findCrossings(world.G.edges, (e) => world.wOf(e)); stats.crossings = crossings.length;
        for (const p of t.pieces || []) {
          if (!kinds.has(p.e.kind) || p.e._cf) continue;
          if (due()) yield;
          const e = p.e, { deck } = deckSpans(e), half = world.wOf(e) / 2, len = e.n * 10, a = p.a * 10, b = p.b * 10;
          const nearX = (q, r) => crossings.some((c) => Math.hypot(c.x - q.x, c.z - q.z) < r);
          for (const side of [1, -1]) {
            const seed = e.n * 31 + Math.round(e.x[0] * 7 + e.z[0] * 3) + side * 17;
            // --- the bench rows: stations every `every` m where the slow noise says a row runs
            let first = true;
            for (let s = Math.ceil(a / every) * every; s < b; s += every) {
              if (s < 26 || s > len - 26 || deck[Math.floor(s / 10)]) { first = true; continue; }
              if (vnoise(s / 70, seed) > rows + .5 - .5) { first = true; continue; }
              const q = curvePoint(e, s / 10), o = half + 1.75, x = q.x + q.dz * side * o, z = q.z - q.dx * side * o;   // (the seat's front 1.4 m off the curb: clear of the verge's edge-lip probe)
              if (nearX(q, 14) || wet(x, z) || !clearOfWays(x, z, .9)) { first = true; continue; }
              const y = world.surfaceH(x, z), yaw = Math.atan2(-q.dz * side, q.dx * side);   // (its seat's front toward the drive)
              add('nyc_bench', x, y - .02, z, yaw, 1, 1, .92 + hash(s * .7 + seed) * .14); stats.benches++;
              if (hash(s * 1.37 + seed) < .3) spots.push({ x: x - q.dz * side * .25, y: y + .45, z: z + q.dx * side * .25, yaw, kind: 'sit', tile: t.key });
              if (first) { const bx = x - q.dx * 1.6, bz = z - q.dz * 1.6; add(hash(s + seed) < .4 ? 'nyc_bin_rec' : 'nyc_bin', bx, world.surfaceH(bx, bz) - .02, bz, yaw); stats.bins++; }
              first = false;
            }
            if (light) continue;
            // --- leaf piles on the verge (early fall), now and then
            for (let s = Math.ceil(a / leafEvery) * leafEvery + (side > 0 ? 17 : 0); s < b; s += leafEvery) {
              const h = hash(s * .91 + seed * 1.3); if (h > .3 || s < 20 || s > len - 20 || deck[Math.floor(s / 10)]) continue;
              const q = curvePoint(e, s / 10), o = half + 1.3 + hash(h * 77) * 1.1, x = q.x + q.dz * side * o, z = q.z - q.dx * side * o;
              if (wet(x, z) || nearX(q, 10) || !clearOfWays(x, z, .6)) continue;
              const sc = .7 + hash(h * 13) * .7; add('nyc_leafpile', x, world.surfaceH(x, z) - .05, z, hash(h * 5) * 6.28, sc, sc * (.7 + hash(h * 3) * .4), .72); stats.piles++;
            }
            // --- glacial erratics out on the lawns
            for (let s = Math.ceil((a - seed % 37) / rockEvery) * rockEvery + seed % 37; s < b; s += rockEvery) {
              const h = hash(s * .53 + seed * .7); if (h > .7 || s < 20 || s > len - 20) continue;
              const q = curvePoint(e, s / 10), o = half + 9 + hash(h * 31) * 12, x = q.x + q.dz * side * o, z = q.z - q.dx * side * o;
              // ([review] a group where the ice left them — a big one and two or three smaller nestled by it — well off the
              //  paths: a lone grey rock mid-lawn by a path looked dropped there)
              if (wet(x, z) || !clearOfWays(x, z, 8)) continue;
              const n = 2 + Math.floor(hash(h * 23) * 3);
              for (let j = 0; j < n; j++) {
                const a = hash(h * 41 + j) * 6.28, r = j ? 1.6 + hash(h * 5 + j) * 2.2 : 0, xx = x + Math.cos(a) * r, zz = z + Math.sin(a) * r;
                if (j && (wet(xx, zz) || !clearOfWays(xx, zz, 6))) continue;
                const k = 'abc'[Math.floor(hash(h * 9 + j) * 3)], sc = (j ? .35 + hash(h * 7 + j) * .35 : .8 + hash(h * 17) * .6);
                add(`nyc_erratic_${k}`, xx, world.surfaceH(xx, zz) - .25 * sc, zz, hash(h * 4 + j) * 6.28, sc, sc * (.9 + hash(h * 2 + j) * .25)); stats.erratics++;
              }
            }
          }
        }
        // --- the wayfinding signs by the crossings in this tile (the far side of the crossing, by the drive's edge)
        const x0 = t.i * world.TILE, z0 = t.j * world.TILE, inTile = (x, z) => x >= x0 && x < x0 + world.TILE && z >= z0 && z < z0 + world.TILE;
        if (!light) for (const c of crossings) {
          if (!inTile(c.x, c.z)) continue;
          const sd = hash(c.x * .3 + c.z) < .5 ? 1 : -1, x = c.x + c.dz * sd * (c.half + 1.1) + c.dx * 3.2, z = c.z - c.dx * sd * (c.half + 1.1) + c.dz * 3.2;
          if (wet(x, z)) continue;
          add('nyc_sign', x, world.surfaceH(x, z) - .03, z, Math.atan2(-c.dx, -c.dz)); stats.signs++;
        }
        // --- the fixed sites: carts at the entrances, Citi Bike docks
        sites ||= (opts.sites || []).map((q) => { const c = world.proj.toLocal(q.lat, q.lon), f = q.face ? world.proj.toLocal(q.face[0], q.face[1]) : null; return { ...q, x: c.x, z: c.z, yaw: f ? Math.atan2(f.x - c.x, f.z - c.z) : (q.yawDeg || 0) * Math.PI / 180 }; });
        for (const q of sites) {
          if (!inTile(q.x, q.z)) continue;
          const y = world.surfaceH(q.x, q.z);
          add(q.kit, q.x, y - .02, q.z, q.yaw); stats.sites++;
          if (/cart/.test(q.kit)) spots.push({ x: q.x - Math.sin(q.yaw) * 1.6 + Math.cos(q.yaw) * .3, y, z: q.z - Math.cos(q.yaw) * 1.6 - Math.sin(q.yaw) * .3, yaw: q.yaw, kind: 'vend', tile: t.key });
        }
        if (!I.length) return;
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3));
        g.setIndex(I); g.computeBoundingSphere();
        P = N = C = I = null;   // ([fidelity 2, item 8] the onRelease closure below keeps this scope alive: ~60 MB of arrays on NYC)
        const m = new THREE.Mesh(g, mat); m.name = `Park props ${t.key}`; m.castShadow = !light; m.receiveShadow = true; m.userData.bake = false; m.userData.mergeKey = 'vc-stone';
        world.group.add(m); (t.extra ||= []).push(m);
        // (the tile's spots go when it does)
        const k = t.key; m.userData.onRelease = () => { for (let i = spots.length - 1; i >= 0; i--) if (spots[i].tile === k) spots.splice(i, 1); };
      },
      dispose() { mat.dispose(); },
    };
    return job;
  },
};
