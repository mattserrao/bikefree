// Central Park's drive detail (NYC detail pass, user 5 Dec 2026, item 4), two effects:
//   parkCurb    a granite curb and gutter strip (~15 cm) along both edges of the drives, replacing the soft grass blend:
//               a flat gutter stone just inside the edge, the curb block on it (its face toward the road, its top, its
//               back down to the ground); broken at junction mouths and on decks. One mesh a tile.
//   parkDecals  one road-decal atlas (textures/nyc-decals.png, tools/nyc_decals.py): the bike stencil and arrows in the
//               bike lane (2.2 m in from the left edge: the shader's double line), "PEDESTRIANS" along the lane on the
//               right, zebra crossings where paths cross the drives (tools: nyc-crossings.js) with the pedestrian signals'
//               poles and heads. One mesh a tile; Light (qualityKey 'low') reads no atlas and draws none.
// (and parkStone, below)
// Options — parkCurb: { kinds: ['drive'], width: .17, height: .12, gutter: .32 }; parkDecals: { kinds: ['drive'], bikeEvery: 120, textEvery: 260 }.
import * as THREE from '../../../../vendor/three.js';
import { litMaterial } from '../materials/lit.js';
import { hash } from '../core/mesh-builder.js';
import { due } from '../core/jobs.js';
import { ROAD_LIFT } from '../core/road-frame.js';
import { curve, curvePoint, deckSpans } from '../../graph/curves.js';
import { findCrossings } from '../city/nyc-crossings.js';

const GRANITE = new THREE.Color('#9a9892'), GUTTER = new THREE.Color('#7f7d78'), FACE = new THREE.Color('#6f6d69');

class Soup {
  constructor() { this.pos = []; this.nor = []; this.col = []; this.uv = []; this.idx = []; }
  get n() { return this.pos.length / 3; }
  quad(a, b, c, d, n, col, uv = null) {
    const k = this.n;
    for (const p of [a, b, c, d]) { this.pos.push(p[0], p[1], p[2]); this.nor.push(n[0], n[1], n[2]); this.col.push(col.r, col.g, col.b); }
    if (uv) for (const q of uv) this.uv.push(q[0], q[1]); else for (let i = 0; i < 4; i++) this.uv.push(0, 0);
    // (wound to face its normal, whichever way round the corners were given)
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    if ((uy * vz - uz * vy) * n[0] + (uz * vx - ux * vz) * n[1] + (ux * vy - uy * vx) * n[2] >= 0) this.idx.push(k, k + 1, k + 2, k, k + 2, k + 3); else this.idx.push(k, k + 2, k + 1, k, k + 3, k + 2);
  }
  geometry(withUv) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.nor, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.col, 3)); if (withUv) g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.setIndex(this.idx); g.computeBoundingSphere(); return g;
  }
}

/** The tile's pieces of the kinds, as { e, a, b, deck, tr } with the junction trims: the ribbon's own start and end. */
function pieceRuns(world, t, kinds) {
  const out = [];
  for (const p of t.pieces || []) {
    if (!kinds.has(p.e.kind) || p.e._cf) continue;
    const tr = world.trim?.get(p.e.id) || [0, 0], f0 = tr[0] / 10, f1 = p.e.n - tr[1] / 10;
    const a = Math.max(p.a, f0), b = Math.min(p.b, f1);
    if (b - a < .3) continue;
    out.push({ e: p.e, a, b, tr });
  }
  return out;
}

export const parkCurb = {
  install(world, opts = {}) {
    const kinds = new Set(opts.kinds || ['drive']), W = opts.width ?? .17, Hc = opts.height ?? .12, G = opts.gutter ?? .32;
    const mat = litMaterial({ vertexColors: true }, 'stone');
    return {
      *tileJob(t) {
        if (!world.ground) return;
        const runs = pieceRuns(world, t, kinds); if (!runs.length) return;
        const S = new Soup();
        for (const { e, a, b } of runs) {
          if (due()) yield;
          const { deck } = deckSpans(e), half = world.wOf(e) / 2, lift = ROAD_LIFT + .005;
          let C = curve(e, Math.floor(a), Math.ceil(b)).filter((c) => c.i >= a - 1e-6 && c.i <= b + 1e-6);
          if (C.length < 2) continue;
          for (const side of [1, -1]) {
            // (side 1: left of travel, the ribbon's L: x − dz·… in the map's x east / z south frame (dz, −dx))
            for (let k = 0; k + 1 < C.length; k++) {
              const c0 = C[k], c1 = C[k + 1];
              if (deck[Math.floor(c0.i)] || deck[Math.min(e.n, Math.ceil(c1.i))]) continue;
              const m = (c0.i + c1.i) / 2;
              if (world.poolAt && world.poolAt((c0.x + c1.x) / 2, (c0.z + c1.z) / 2) > world.surfaceH((c0.x + c1.x) / 2, (c0.z + c1.z) / 2) - .3) continue;
              const o0 = [c0.dz * side, -c0.dx * side], o1 = [c1.dz * side, -c1.dx * side];
              const P = (c, o, d, y) => [c.x + o[0] * d, c.y + lift + y, c.z + o[1] * d];
              const tone = .94 + hash(Math.floor(m * 2) + e.n * 7 + side) * .12;
              const gc = GUTTER.clone().multiplyScalar(tone), cc = GRANITE.clone().multiplyScalar(tone), fc = FACE.clone().multiplyScalar(tone);
              // the gutter stone: a flat strip just inside the edge
              S.quad(P(c0, o0, half - G, .004), P(c0, o0, half, .004), P(c1, o1, half, .004), P(c1, o1, half - G, .004), [0, 1, 0], gc);
              // the curb: its road face, its top, its back
              S.quad(P(c0, o0, half, 0), P(c0, o0, half, Hc), P(c1, o1, half, Hc), P(c1, o1, half, 0), [-o0[0], 0, -o0[1]], fc);
              S.quad(P(c0, o0, half, Hc), P(c0, o0, half + W, Hc), P(c1, o1, half + W, Hc), P(c1, o1, half, Hc), [0, 1, 0], cc);
              S.quad(P(c0, o0, half + W, Hc), P(c0, o0, half + W, -.08), P(c1, o1, half + W, -.08), P(c1, o1, half + W, Hc), [o0[0], 0, o0[1]], fc);
            }
          }
        }
        if (!S.idx.length) return;
        const m = new THREE.Mesh(S.geometry(false), mat); m.name = `Granite curb ${t.key}`; m.receiveShadow = true; m.userData.bake = false; m.userData.mergeKey = 'vc-stone';
        // (flat quads wound either way: lit both sides' faces right through the normals; no back-face culling trouble)
        m.material = mat; world.group.add(m); (t.extra ||= []).push(m);
      },
      dispose() { mat.dispose(); },
    };
  },
};

// the atlas cells (px) — the same as tools/nyc_decals.py CELLS
const CELLS = { bike: [0, 0, 512, 512], arrow: [512, 0, 256, 512], chevron: [768, 0, 512, 256], ped: [0, 512, 1536, 256], zebra: [1280, 0, 512, 512], walk: [1792, 0, 256, 256], hand: [1792, 256, 256, 256], dark: [1792, 768, 8, 8], runner: [1536, 512, 256, 256], grate: [1792, 512, 128, 256], crack: [0, 768, 1024, 128], patch: [1024, 768, 512, 256], leaves: [0, 896, 1024, 128] };
const AW = 2048, AH = 1024;
/** UVs of a cell's four corners — [x, y, w, h] inset a texel: TL, TR, BR, BL; rot turns the picture (quarter turns). */
function cellUV(name, rot = 0) {
  const [x, y, w, h] = CELLS[name], u0 = (x + 1) / AW, u1 = (x + w - 1) / AW, v0 = (y + 1) / AH, v1 = (y + h - 1) / AH;
  const c = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]];
  return c.map((_, i) => c[(i + rot) & 3]);
}

export const parkDecals = {
  install(world, opts = {}) {
    if (world.qualityKey === 'low') return {};   // (Light reads nothing new)
    const kinds = new Set(opts.kinds || ['drive']), bikeEvery = opts.bikeEvery ?? 120, textEvery = opts.textEvery ?? 260;
    const tex = new THREE.TextureLoader().load(new URL('../../../../textures/nyc-decals.png', import.meta.url).href);
    tex.flipY = false; tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4; tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter;
    const mat = litMaterial({ map: tex, transparent: true, depthWrite: false, color: '#d2d0c8', polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, vertexColors: false, side: THREE.DoubleSide }, 'paint');
    mat.alphaTest = .02;
    let crossings = null;
    return {
      *tileJob(t) {
        if (!world.ground) return;
        const runs = pieceRuns(world, t, kinds); if (!runs.length && !t.pieces?.length) return;
        crossings ||= findCrossings(world.G.edges, (e) => world.wOf(e));
        const S = new Soup(), WHITE = new THREE.Color('#ffffff');
        // a flat decal on the road: centre (x, z) at the way's level, `along` the travel direction (dx, dz), `side` to the
        // left of it; length l along, width w across; image turned rot quarter turns
        // ([review fix 6] draped: a long decal's ends take the way's height there — flat, the 6 m word and the 8 m crack seals
        //  sank in or floated on the drives' slopes; q.e / q.s: the way and the metre it was taken at)
        const flat = (name, q, lat, l, w, rot) => {
          const cx = q.x + q.dz * lat, cz = q.z - q.dx * lat, y = q.y + ROAD_LIFT + .014, hl = l / 2, hw = w / 2;
          const yAt = (a) => { if (!q.e || l < 2) return y; const f = Math.max(0, Math.min(q.e.n, (q.s + a) / 10)); return curvePoint(q.e, f).y + ROAD_LIFT + .014; };
          const yF = yAt(hl), yB = yAt(-hl);
          // (a: along the travel direction, s: to its left; corners front-left, front-right, back-right, back-left = the picture's TL, TR, BR, BL)
          const pt = (a, s) => [cx + q.dx * a + q.dz * s, a > 0 ? yF : yB, cz + q.dz * a - q.dx * s];
          S.quad(pt(hl, hw), pt(hl, -hw), pt(-hl, -hw), pt(-hl, hw), [0, 1, 0], WHITE, cellUV(name, rot));
        };
        for (const { e, a, b } of runs) {
          if (due()) yield;
          const { deck } = deckSpans(e), half = world.wOf(e) / 2, len = e.n * 10, ph = (e.n * 37 + Math.round(e.x[0] * 3 + e.z[0] * 5)) % 97;
          const s0 = Math.ceil((a * 10 - ph) / 40) * 40 + ph, s1 = b * 10;
          for (let s = s0; s < s1; s += 40) {
            if (s < 24 || s > len - 24 || deck[Math.floor(s / 10)]) continue;
            const q = { ...curvePoint(e, s / 10), e, s }, idx = Math.round((s - ph) / 40), near = (r) => crossings.some((c) => Math.hypot(c.x - q.x, c.z - q.z) < r);
            if (near(16) || (world.poolAt && world.poolAt(q.x, q.z) > world.surfaceH(q.x, q.z) - .3)) continue;
            // the real drive (car-free since 2018, one way): the runners'/walkers' lane on the LEFT (park side), 2.2 m wide, then the slow bike
            // lane (3 m), then the fast lane to the right edge; PEDESTRIANS and the runner stencil in the first, bike stencils with arrows
            // in the second, the bike and a double chevron ("faster") in the third
            const pedLat = half - 1.1, slowLat = half - 3.7, fastLat = -2.6, kk = Math.round(bikeEvery / 40);
            if (idx % kk === 0) flat('bike', q, slowLat, 1.9, 1.9, 3);   // (the bike's front is the picture's left: turned to the travel direction)
            else if (idx % kk === Math.round(kk * .67)) flat('arrow', q, slowLat, 2.2, 1.0, 0);
            if (idx % kk === 1) flat('runner', q, pedLat, 1.5, 1.5, 3);
            if (idx % Math.round(textEvery / 40) === 3 && half > 3) flat('ped', q, pedLat, 6.4, 1.2, 1);   // (the word runs along the lane)
            if (half > 4.6 && idx % (kk * 2) === kk + 1) { flat('bike', q, fastLat, 1.9, 1.9, 3); const q2 = curvePoint(e, Math.min(e.n, s / 10 + .26)); flat('chevron', { ...q2, y: q2.y }, fastLat, .8, 1.7, 2); }
            // the surface's wear and its gutters: crack sealing, patches, a drain grate, fall leaves (decals of the same atlas)
            const hs = hash(s * .131 + e.n * 3.7);
            if (hs < .42) { const lat = (hash(hs * 71.3) - .5) * (half * 2 - 3); if (hash(hs * 9.1) < .5) flat('crack', q, lat, 8, 1.0, 1); else flat('crack', q, lat, 1.1, Math.min(half * 2 - 1.6, 7.5), 0); }
            if (hs > .86) flat('patch', q, (hash(hs * 33.7) - .5) * (half * 2 - 5), 3.4, 2.8, hash(hs * 5.3) < .5 ? 0 : 2);
            if (idx % 2 === 0) flat('grate', q, ((idx >> 1) & 1 ? 1 : -1) * (half - .24), .7, .34, 0);
            // (the gutters' fall leaves: the road shader's own litter, roadLook.leaves)
          }
        }
        // the zebra crossings and signals of the crossings that fall in this tile
        const x0 = t.i * world.TILE, z0 = t.j * world.TILE;
        for (const c of crossings) {
          if (c.x < x0 || c.x >= x0 + world.TILE || c.z < z0 || c.z >= z0 + world.TILE) continue;
          const q = { x: c.x, z: c.z, y: c.y, dx: c.dx, dz: c.dz };
          // two zebra panels, each half the drive across (bars run along the travel direction)
          const w = c.half * 2 + .4;
          for (const s of [-1, 1]) flat('zebra', q, s * w / 4, 2.6, w / 2, 0);
          // the pedestrian signals: a pole and a head each side, the heads turned across the drive (walk on one, the hand on the other)
          const dk = cellUV('dark')[0];
          for (const sd of [-1, 1]) {
            const lat = sd * (c.half + .9), px = c.x + c.dz * lat, pz = c.z - c.dx * lat, y = c.y + ROAD_LIFT, r = .06;
            for (const [nx, nz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
              const tx = -nz, tz = nx;   // (the face's width direction)
              S.quad([px + nx * r - tx * r, y, pz + nz * r - tz * r], [px + nx * r + tx * r, y, pz + nz * r + tz * r], [px + nx * r + tx * r, y + 2.6, pz + nz * r + tz * r], [px + nx * r - tx * r, y + 2.6, pz + nz * r - tz * r], [nx, 0, nz], WHITE, [dk, dk, dk, dk]);
            }
            const fx = -sd * c.dz, fz = sd * c.dx, hx = px + fx * .09, hz = pz + fz * .09, hy = y + 2.3, uv = cellUV(sd > 0 ? 'walk' : 'hand');
            const P = (da, dy) => [hx + c.dx * da, hy + dy, hz + c.dz * da];
            S.quad(P(-.17, -.23), P(.17, -.23), P(.17, .23), P(-.17, .23), [fx, 0, fz], WHITE, [uv[3], uv[2], uv[1], uv[0]]);
            S.quad(P(-.17, -.23), P(.17, -.23), P(.17, .23), P(-.17, .23), [-fx, 0, -fz], WHITE, [dk, dk, dk, dk]);   // (the housing's back)
          }
        }
        if (!S.idx.length) return;
        const m = new THREE.Mesh(S.geometry(true), mat); m.name = `Road decals ${t.key}`; m.renderOrder = 6; m.userData.bake = false; m.receiveShadow = true;
        // (the decals sit .014 over the road; the decal quads are drawn double-sided so a pole's faces and a head show whichever way they wind)
        m.frustumCulled = true; world.group.add(m); (t.extra ||= []).push(m);
      },
      dispose() { mat.dispose(); tex.dispose(); },
    };
  },
};

// ---- parkStone (NYC detail pass, item 5): the Blender stone kit along the drives — models/nyc/stone.json (tools/blender/nyc/stone.py)
//   Manhattan-schist parapets with brownstone coping and piers along the drives' bridge decks (the flat slab and its stretched rock
//   texture are not drawn there: profile.kitParapets), and schist outcrops — bedded ledges, a leaning slab, a boulder cluster, a long
//   stepped outcrop, a glacially smoothed whaleback — beside the drives. One vertex-colour mesh a tile.
// Options: { kinds: ['drive'], rockEvery: 150 (m a rock, about), offset: [3.5, 12] (m past the edge) }.
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _v = new THREE.Vector3(), _nv = new THREE.Vector3(), _n3 = new THREE.Matrix3(), UPV = new THREE.Vector3(0, 1, 0);
function addKit(S, g, matrix, tone = 1, schist = 0) {
  const P = g.attributes.position, N = g.attributes.normal, C = g.attributes.color, base = S.n;
  _n3.getNormalMatrix(matrix);
  for (let i = 0; i < P.count; i++) {
    _v.fromBufferAttribute(P, i).applyMatrix4(matrix); S.pos.push(_v.x, _v.y, _v.z);
    _nv.fromBufferAttribute(N, i).applyMatrix3(_n3).normalize(); S.nor.push(_nv.x, _nv.y, _nv.z);
    let r = C.getX(i) * tone, gg = C.getY(i) * tone, b = C.getZ(i) * tone;
    // ([review] schist: the outcrops toward Manhattan schist's grey — mica-silvery, a cool cast, a little lighter — they
    //  read as brown and black loaves)
    if (schist) { const l = (r * .3 + gg * .55 + b * .15) * 1.35 + .03; r += (l * .97 - r) * schist; gg += (l - gg) * schist; b += (l * 1.04 - b) * schist; }
    S.col.push(r, gg, b); S.idx.push(base + i);
  }
}

export const parkStone = {
  install(world, opts = {}) {
    const kinds = new Set(opts.kinds || ['drive']), every = opts.rockEvery ?? 150, [o0, o1] = opts.offset || [3.5, 12];
    const mat = litMaterial({ vertexColors: true }, 'stone');
    return {
      *tileJob(t) {
        const kits = world.heroes?.host?.kits; if (!world.ground || !kits?.get('nyc_parapet')) return;
        const S = new Soup(), runs = pieceRuns(world, t, kinds);
        // ([review fix 1] every way's bridge in the tile, not only the drives': the tile builder draws no railing on a
        //  deck under kitParapets, so the paths', the bridle path's and the plazas' bridges had lost theirs — a path or
        //  bridle bridge gets the park's black cast-iron railing (posts and rails), a plaza's the schist parapet)
        const extra = pieceRuns(world, t, new Set(['path', 'bridle', 'plaza'])).filter((r) => r.e.bridges?.length);
        for (const { e, a, b } of [...runs, ...extra]) {
          if (due()) yield;
          const iron = e.kind === 'path' || e.kind === 'bridle', parKit = iron ? kits.get('nyc_fence_rail') || kits.get('nyc_parapet') : kits.get('nyc_parapet'), runL = iron ? 2.4 : 3;
          const half = world.wOf(e) / 2, bm = world.bridgeMask?.get(e.id) || world.modelDecks?.get(e.id);
          // --- the bridge decks' parapets and piers
          for (const [p0, p1] of e.bridges || []) {
            const mid = (p0 + p1) / 2; if (mid < a || mid >= b || p1 - p0 < 1) continue;
            if (bm) { let model = false; for (let i = p0; i <= p1; i++) if (bm[i] & 6) model = true; if (model) continue; }
            const C = curve(e, p0, p1); if (C.length < 2) continue;
            for (const side of [1, -1]) {
              const off = half + (iron ? .55 : .3), pt = (c) => ({ x: c.x + c.dz * side * off, z: c.z - c.dx * side * off, y: c.y + ROAD_LIFT - .02 });
              const Ltot = C[C.length - 1].s, n = Math.max(1, Math.round(Ltot / runL)), at = (s) => { let k = 1; while (k < C.length - 1 && C[k].s < s) k++; const u = (s - C[k - 1].s) / ((C[k].s - C[k - 1].s) || 1), A = pt(C[k - 1]), B = pt(C[k]); return { x: A.x + (B.x - A.x) * u, z: A.z + (B.z - A.z) * u, y: A.y + (B.y - A.y) * u }; };
              // ([nyc-alive 2] a railing piece only where it stands clear of every way at its own level, this one's other
              //  stretches too: on a hairpin deck by Gapstow (OSM's bridge runs round the turn) the inner side's offset
              //  line crossed the way coming back — the rider rode through it and qc:map read it as an edge lip)
              const onWay = (q) => { const r = world.city?.roadNear?.(q.x, q.z, 1); return !!r && r.d < r.half + .4 && Math.abs(r.y - q.y) < 2.2; };
              for (let k = 0; k < n; k++) {
                const A = at(Ltot * k / n), B = at(Ltot * (k + 1) / n), dx = B.x - A.x, dz = B.z - A.z, dy = B.y - A.y, L = Math.hypot(dx, dz) || 1;
                if (onWay(A) || onWay(B) || onWay({ x: (A.x + B.x) / 2, z: (A.z + B.z) / 2, y: (A.y + B.y) / 2 })) continue;
                _q.setFromAxisAngle(UPV, Math.atan2(-dz, dx)); const pitch = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), Math.atan2(dy, L));
                _m.compose(_p.set(A.x, A.y, A.z), _q.multiply(pitch), _s.set(Math.hypot(L, dy) / runL, 1, 1));
                addKit(S, parKit, _m, .94 + hash(k * 7.1 + side + e.n) * .12);
                if (!iron && k % 4 === 0) { _m.compose(_p.set(A.x, A.y, A.z), _q.identity().setFromAxisAngle(UPV, Math.atan2(-dz, dx)), _s.set(1, 1, 1)); addKit(S, kits.get('nyc_pier'), _m); }
              }
              const E = at(Ltot), Dd = C[C.length - 1]; if (!onWay(E)) { _m.compose(_p.set(E.x, E.y, E.z), _q.setFromAxisAngle(UPV, Math.atan2(-Dd.dz, Dd.dx)), _s.set(1, 1, 1)); addKit(S, iron ? kits.get('nyc_fence_post') || kits.get('nyc_pier') : kits.get('nyc_pier'), _m); }
            }
          }
          // --- schist outcrops beside the way (about one every `every` m, a side by chance, set back and clear of the road)
          if (!kinds.has(e.kind)) continue;
          const ph = (e.n * 53 + Math.round(e.x[0] * 7 + e.z[0] * 3)) % 997, len = e.n * 10;
          for (let s = Math.ceil((a * 10 - ph) / every) * every + ph; s < b * 10; s += every) {
            if (s < 30 || s > len - 30) continue;
            const hs = hash(Math.round(s) * .37 + ph), q = curvePoint(e, s / 10), side = hs < .5 ? 1 : -1, d = half + o0 + (o1 - o0) * hash(hs * 91.7);
            const x = q.x + q.dz * side * d, z = q.z - q.dx * side * d;
            if (world.poolAt && world.poolAt(x, z) > world.surfaceH(x, z) - .5) continue;
            // ([review fix 6] clear of every way — a path, the bridle path, another drive — not only the water: one had
            //  landed on the path at Gapstow)
            { const r = world.city?.roadNear?.(x, z, 4); if (r && r.d - r.half < 3.2) continue; }
            const kind = 'acde'[Math.floor(hash(hs * 13.3) * 4)], sc = .75 + hash(hs * 5.5) * .9 + (hash(hs * 2.2) > .85 ? .8 : 0), geo = kits.get(`nyc_rock_${kind}-lod1`) || kits.get(`nyc_rock_${kind}`);
            if (!geo) continue;
            _m.compose(_p.set(x, world.surfaceH(x, z) - .08 * sc, z), _q.setFromAxisAngle(UPV, hash(hs * 8.8) * 6.28), _s.set(sc, sc * (.85 + hash(hs * 3.3) * .3), sc));
            addKit(S, geo, _m, .92 + hash(hs * 4.4) * .16, .75);
          }
        }
        if (!S.idx.length) return;
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(S.pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(S.nor, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(S.col, 3)); g.computeBoundingSphere();
        const m = new THREE.Mesh(g, mat); m.name = `Park stone ${t.key}`; m.castShadow = false; m.receiveShadow = true; m.userData.bake = false; m.userData.mergeKey = 'vc-stone';
        world.group.add(m); (t.extra ||= []).push(m);
      },
      dispose() { mat.dispose(); },
    };
  },
};
