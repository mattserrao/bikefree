// Toolbox roadside: the street under a roadside town (KM 18, user, 12 Dec 2026: "Building detail is poor"; review: the
// barrio houses stood on grass). [ascenso polish, 12 Dec]
//
// Where the map's buildings line the road (a footprint within `frontM` of the road edge), the road gets what a Latin
// American barrio street has along it:
//   andén        a raised concrete sidewalk beside the road (kerb face to the road, 15 cm up), on the built side only
//   muro         a concrete retaining wall where the ground falls or rises from the sidewalk's outer edge
//   antejardín   a paved or packed-earth apron from the sidewalk up to each house's front (no house on grass)
//   calles       the side streets and stair alleys (places.streets, tools/fetch_open_landdata.py from OSM): their first
//                stretch off the main road, as concrete ribbons (steps: a flight of risers)
// One mesh per 400 m, vertex-coloured, shown within `reachM`.
//
//   "andenes": { "fromM": 600, "toM": 16800, "widthM": 1.8, "frontM": 30, "reachM": 1400, "streetsM": 45,
//                "zones": [[0, 3500]], "forecourts": [[3500, 6600]] }   (zones: where the walk is; forecourts: no walk, gravel fronts)
import { pavedGround } from '../materials/paved-ground.js';
import * as THREE from '../../../../vendor/three.js';
import { roadFrame } from './details.js';
import { randomSequence } from '../core/random.js';

const ROAD_HALF = 3.5, BIN = 4, CHUNK = 400;
const CONC = new THREE.Color('#b1aca2'), CONC2 = new THREE.Color('#a29d93'), KERB = new THREE.Color('#c2beb4'),
  WALL = new THREE.Color('#9d988e'), EARTH = new THREE.Color('#8f7b62'),
  GRAVEL = new THREE.Color('#968c7c'), GRAVEL2 = new THREE.Color('#a39a8a'),   // ([km18 feel] forecourts)
  STREET = new THREE.Color('#7f7b74');

export class Quads {
  constructor() { this.p = []; this.c = []; this.n = []; }
  quad(a, b, c, d, col) {
    const ux = b.x - a.x, uy = b.y - a.y, uz = b.z - a.z, vx = d.x - a.x, vy = d.y - a.y, vz = d.z - a.z;
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const L = Math.hypot(nx, ny, nz) || 1; nx /= L; ny /= L; nz /= L;
    for (const v of [a, b, c, a, c, d]) { this.p.push(v.x, v.y, v.z); this.n.push(nx, ny, nz); this.c.push(col.r, col.g, col.b); }
  }
  // (both windings: walls seen from either side)
  wall(a, b, c, d, col) { this.quad(a, b, c, d, col); this.quad(b, a, d, c, col); }
  geometry() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
    g.computeBoundingSphere();
    return g;
  }
}

/** [km18 treatment, 24 Dec 2026] Whether an apron would lie in folds: the ground under it bends more than flat m out of its own plane, climbs from the road steeper than 1 in 7, or starts over 45 cm off the road's height.        pure */
export function crumpled(y, N, deepM, roadY, flat) {
  const a = y(0, 0), b = y(N, 0), c = y(0, N), d = y(N, N); if (Math.abs((c + d - a - b) / 2) > deepM / 7 || Math.abs((a + b) / 2 - roadY) > .45) return true;
  for (let i = 0; i <= N; i++) for (let j = 0; j <= N; j++) { const u = i / N, v = j / N; if (Math.abs(y(i, j) - ((a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v)) > flat) return true; } return Math.abs(a + d - b - c) > flat * 4;
}

export class Andenes {
  constructor(parent, route, index, landscape, buildings, cfg = {}, places = null, proj = null) {
    this.group = new THREE.Group(); this.group.name = 'Sidewalks, aprons and side streets'; parent.add(this.group);
    const o = { fromM: 0, toM: Infinity, widthM: 1.8, frontM: 30, reachM: 1400, streetsM: 45, ...cfg };
    this.reach = o.reachM;
    const end = Math.min(o.toM, (route.turnS || route.total) - 2), L = landscape, rand = randomSequence(5151);
    const nb = Math.ceil((end + 20) / BIN);
    const built = [new Uint8Array(nb), new Uint8Array(nb)];   // [left, right]
    const fronts = [];
    // which bins are built-up on which side: a house within frontM of the road edge
    for (const b of buildings || []) {
      if (b.s < o.fromM || b.s > end) continue;
      // ([km18 realism, 13 Dec] zones: [[fromM, toM], …] — only where the real road has its walks: the barrios, the villages,
      //  the summit; a finca in open country has a verge, not a concrete walk)
      // ([km18 feel, 13 Dec] forecourts: [[fromM, toM], …] — no walk there: the fronts get gravel or packed earth from the road's
      //  edge to the door, at ground level (Street View: Vista Hermosa's dirt verge, El Saladito's and the forest restaurants'
      //  gravel pull-offs))
      const walk = !o.zones || o.zones.some(([a, z]) => b.s >= a && b.s <= z);
      const court = !walk && o.forecourts?.some(([a, z]) => b.s >= a && b.s <= z);
      if (!walk && !court) continue;
      const { position: p, right } = roadFrame(route, index, b.s);
      const lat = (b.x - p.x) * right.x + (b.z - p.z) * right.z;
      const off = Math.abs(lat) - ROAD_HALF - Math.min(b.r, 8) * .6;
      if (off > o.frontM) continue;
      const side = lat > 0 ? 1 : 0;
      if (court) { fronts.push({ b, s: b.s, lat, side, court: true }); continue; }
      for (let k = Math.floor((b.s - 10) / BIN); k <= Math.ceil((b.s + 10) / BIN); k++) if (k >= 0 && k < nb) built[side][k] = 1;
      fronts.push({ b, s: b.s, lat, side });
    }
    // gaps under 24 m between built bins are built too (a vacant lot still has its sidewalk)
    for (const B of built) { let last = -99; for (let k = 0; k < nb; k++) if (B[k]) { if (k - last > 1 && k - last <= 6) for (let q = last + 1; q < k; q++) B[q] = 1; last = k; } }
    const chunks = new Map(), Q = (s) => { const k = Math.floor(s / CHUNK); return chunks.get(k) || chunks.set(k, new Quads()).get(k); };
    const W = o.widthM, top = .14;
    Object.assign(this, { built, W, BIN, fromM: o.fromM, end, route, index });   // (topAt)
    const at = (s, lat) => roadFrame(route, index, s, lat).position;
    this.sidewalkM = 0;
    // [route polish, 18 Dec] a walk does not end in mid air: bins at a run's ends where the ground lies over 45 cm below its outer edge are left out (up to 40 m)…
    const drop = (k, sg) => { const e = at(Math.min(end, k * BIN), sg * (ROAD_HALF + W)); return e.y + top - L.heightAt(e.x, e.z); };
    for (const [side, B] of built.entries()) {
      const sg = side ? 1 : -1, trim = (k, d) => { for (let n = 0; n < 40 / BIN && B[k]; n++, k += d) { if (Math.max(drop(k, sg), drop(k + 1, sg)) < .45) break; B[k] = 0; } };
      const ends = []; for (let k = 0; k < nb; k++) if (B[k]) { if (!B[k - 1]) ends.push([k, 1]); if (!B[k + 1]) ends.push([k, -1]); }
      for (const [k, d] of ends) trim(k, d);
    }
    // the andén, its kerb and its retaining wall, bin by bin
    for (const [side, B] of built.entries()) {
      const sg = side ? 1 : -1;
      for (let k = Math.ceil(o.fromM / BIN); k < nb - 1; k++) {
        if (!B[k]) continue;
        const s0 = k * BIN, s1 = Math.min(end, s0 + BIN); if (s1 <= s0) continue;
        if (L.bridgeAt?.(at(s0, 0).x, at(s0, 0).z, 6)) continue;
        const i0 = at(s0, sg * ROAD_HALF), i1 = at(s1, sg * ROAD_HALF), e0 = at(s0, sg * (ROAD_HALF + W)), e1 = at(s1, sg * (ROAD_HALF + W));
        const up = (v, dy) => ({ x: v.x, y: v.y + dy, z: v.z });
        const q = Q(s0), col = (k % 2) ? CONC : CONC2;
        // the walk (wound up from either side)
        // ([13 Dec] on the inside of a bend neighbouring bins' walks overlap: a folded quad is left out, and odd bins sit 1.5 cm
        //  higher, so the overlaps never lie coplanar — qc:clipping's z-fight)
        if ((e1.x - e0.x) * (i1.x - i0.x) + (e1.z - e0.z) * (i1.z - i0.z) <= 0) continue;
        const tw = top + (k % 2) * .015;
        if (side) q.quad(up(i0, tw), up(e0, tw), up(e1, tw), up(i1, tw), col); else q.quad(up(e0, tw), up(i0, tw), up(i1, tw), up(e1, tw), col);
        // the kerb face toward the road
        q.wall(up(i0, -.06), up(i1, -.06), up(i1, tw), up(i0, tw), KERB);
        // the outer edge: a wall down to the ground or up to it, where they part by more than 15 cm (≤ 4 m)
        const g0 = L.heightAt(e0.x, e0.z), g1 = L.heightAt(e1.x, e1.z), t0 = e0.y + top, t1 = e1.y + top;
        if (Math.abs(g0 - t0) > .15 || Math.abs(g1 - t1) > .15) {
          const lo0 = Math.max(Math.min(g0 - .3, t0), t0 - 4), lo1 = Math.max(Math.min(g1 - .3, t1), t1 - 4);
          const hi0 = Math.min(Math.max(g0 + .25, t0), t0 + 4), hi1 = Math.min(Math.max(g1 + .25, t1), t1 + 4);
          q.wall({ x: e0.x, y: lo0, z: e0.z }, { x: e1.x, y: lo1, z: e1.z }, { x: e1.x, y: hi1, z: e1.z }, { x: e0.x, y: hi0, z: e0.z }, WALL);
          // a cap on a wall that rises above the walk
          if (hi0 > t0 + .3 || hi1 > t1 + .3) {
            const c0 = at(s0, sg * (ROAD_HALF + W + .22)), c1 = at(s1, sg * (ROAD_HALF + W + .22));
            q.quad({ x: e0.x, y: hi0, z: e0.z }, { x: c0.x, y: hi0, z: c0.z }, { x: c1.x, y: hi1, z: c1.z }, { x: e1.x, y: hi1, z: e1.z }, KERB);
          }
        }
        // …and each end has its face, down into the ground
        for (const [open, i, e] of [[!B[k - 1], i0, e0], [!B[k + 1], i1, e1]]) if (open) {
          const lo = (v) => ({ x: v.x, y: Math.max(v.y - 1.2, Math.min(v.y, L.heightAt(v.x, v.z)) - .1), z: v.z });
          q.wall(lo(i), lo(e), up(e, tw), up(i, tw), KERB); q.wall(lo(e), lo(i), up(i, tw), up(e, tw), KERB);
        }
        this.sidewalkM += s1 - s0;
      }
    }
    // the aprons: from the walk's outer edge to each house's front, paved or packed earth
    this.aprons = 0;
    for (const f of fronts) {
      const { b, s, side } = f, sg = side ? 1 : -1, half = Math.max(1.6, Math.min(b.r * .8, 6)) * (f.court ? 1.25 : 1);
      const l0 = f.court ? ROAD_HALF + .35 : ROAD_HALF + W, l1 = Math.max(l0 + .5, Math.abs(f.lat) - Math.min(b.r, 8) * .55);
      if (l1 - l0 > o.frontM) continue;
      const col = f.court ? (rand() < .6 ? GRAVEL : GRAVEL2) : rand() < .65 ? (rand() < .5 ? CONC : CONC2) : EARTH, q = Q(s), N = 3;
      const P = (a, l) => { const v = at(s + a, sg * l); v.y = L.heightAt(v.x, v.z) + .05; return v; };
      if (o.apronFlat && crumpled((i, j) => P(-half + 2 * half * i / N, l0 + (l1 - l0) * j / N).y, N, l1 - l0, at(s, sg * l0).y, o.apronFlat)) continue;   // ([km18 treatment] a bank gets no apron)
      for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
        const a0 = -half + 2 * half * i / N, a1 = -half + 2 * half * (i + 1) / N, m0 = l0 + (l1 - l0) * j / N, m1 = l0 + (l1 - l0) * (j + 1) / N;
        if (side) q.quad(P(a0, m0), P(a0, m1), P(a1, m1), P(a1, m0), col); else q.quad(P(a0, m1), P(a0, m0), P(a1, m0), P(a1, m1), col);
      }
      this.aprons++;
    }
    // the side streets and stair alleys off the road (their first streetsM metres)
    this.streets = 0;
    const lane = o.lane ? new THREE.Color(o.lane) : null;   // ([route polish, 18 Dec] a side road out in the country is the local earth, not a grey slab;
    const street = lane && !o.paved ? STREET.clone().lerp(lane, .8) : STREET;   //  in a village it is most of that: dusty asphalt)
    for (const st of (places?.streets || [])) {
      if (!proj || st.pts.length < 2) continue;
      const pts = st.pts.map(([la, lo]) => proj.toLocal(la, lo));
      // walk the street from the end nearer the road
      const d0 = index.nearest(pts[0].x, pts[0].z, 40), d1 = index.nearest(pts.at(-1).x, pts.at(-1).z, 40);
      if (!d0 && !d1) continue;
      const seq = (!d0 || (d1 && d1.d < d0.d)) ? pts.reverse() : pts;
      const startHit = index.nearest(seq[0].x, seq[0].z, 40); if (!startHit) continue;
      const sAt = route.dist[startHit.i]; if (sAt < o.fromM || sAt > end) continue;
      const w = st.kind === 'steps' ? 1.6 : st.kind === 'footway' ? 1.8 : 4.6, q = Q(sAt);
      let run = 0;
      for (let i = 0; i + 1 < seq.length && run < o.streetsM; i++) {
        const a = seq[i], b2 = seq[i + 1], len = Math.hypot(b2.x - a.x, b2.z - a.z); if (len < .3) continue;
        const nx = -(b2.z - a.z) / len * w / 2, nz = (b2.x - a.x) / len * w / 2;
        const steps = Math.max(1, Math.ceil(len / 2));
        for (let k = 0; k < steps && run < o.streetsM; k++) {
          const t0 = k / steps, t1 = (k + 1) / steps;
          const A = { x: a.x + (b2.x - a.x) * t0, z: a.z + (b2.z - a.z) * t0 }, B = { x: a.x + (b2.x - a.x) * t1, z: a.z + (b2.z - a.z) * t1 };
          // (not on the main road itself)
          const ra = index.nearest(A.x, A.z, ROAD_HALF + (lane && !o.paved ? .9 : 2.2)); if (ra) { run += len / steps; continue; }
          const ya = L.heightAt(A.x, A.z) + .06, yb = L.heightAt(B.x, B.z) + .06;
          if (o.maxGrade && st.kind !== 'steps' && Math.abs(yb - ya) > o.maxGrade * len / steps) { run += len / steps; continue; }   // ([italy] not straight up a road cut's bank)
          const v = (p, dx, dz, y) => ({ x: p.x + dx, y, z: p.z + dz });
          if (st.kind === 'steps') {
            // a flight: the tread level, then the riser up to the next one
            const y0 = Math.min(ya, yb), y1 = Math.max(ya, yb);
            q.quad(v(A, -nx, -nz, ya), v(A, nx, nz, ya), v(B, nx, nz, ya), v(B, -nx, -nz, ya), CONC);
            q.wall(v(B, -nx, -nz, y0), v(B, nx, nz, y0), v(B, nx, nz, y1), v(B, -nx, -nz, y1), KERB);
          } else q.quad(v(A, -nx, -nz, ya), v(A, nx, nz, ya), v(B, nx, nz, yb), v(B, -nx, -nz, yb), st.kind === 'footway' ? CONC2 : lane && !(o.zones?.some(([a, z]) => sAt >= a - 30 && sAt <= z + 30)) ? lane : street);
          run += len / steps;
        }
      }
      this.streets++;
    }
    const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, metalness: 0, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
    if (lane) mat.userData.shadeLift = .85;   // (as the ground beside it: baked-light.js)
    pavedGround(mat);
    this.material = mat; this.meshes = [];
    for (const [k, q] of chunks) {
      if (!q.p.length) continue;
      const m = new THREE.Mesh(q.geometry(), mat); m.name = `Sidewalks ${(k * CHUNK / 1000).toFixed(1)} km`;
      m.receiveShadow = true; m.castShadow = false;
      this.group.add(m); this.meshes.push(m);
    }
  }

  /** [ascenso polish, 12 Dec] The walk's top at (s, lat) (lat + to the road's right), or null off it (race-day's crowd). */
  topAt(s, lat) {
    const a = Math.abs(lat);
    if (a < ROAD_HALF - .05 || a > ROAD_HALF + this.W + .1) return null;
    const k = Math.floor(s / BIN), B = this.built[lat > 0 ? 1 : 0];
    if (!B[k] || s < this.fromM || s > this.end) return null;
    return roadFrame(this.route, this.index, s, lat).position.y + .14;
  }

  cull(cx, cz) {
    for (const m of this.meshes) { const b = m.geometry.boundingSphere; m.visible = Math.hypot(b.center.x - cx, b.center.z - cz) - b.radius < this.reach; }
  }

  dispose() { for (const m of this.meshes) m.geometry.dispose(); this.material.dispose(); this.group.removeFromParent(); }
}
