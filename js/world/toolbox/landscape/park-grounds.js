// A city park's own grounds round a route: its trees one by one from the map, and its paths over the lawns. [central park, 19 Dec 2026]
//   "parkGrounds": { "file": "routes/scenes/<id>-park.json", "reachM": 420, "path": "#…", "bridle": "#…", "drive": "#…" }      the file: tools/centralpark_park.py
//   [second pass, 19 Dec] planGrounds → rocks, shrubs and flowers, canopies, the traffic outside (for the street kit's one draw); LeafCarpet: the fallen leaves under each tree; ParkEdge: the park's
//   wall, the pavement outside it, the avenue round the park and its cars
//   const G = await loadGrounds(cfg)      G.treeTiles({ toLocal, heightAt, index, low }) → { key: [tree records] }      new ParkPaths(parent, G, cfg, { toLocal, heightAt, index, low }).dispose()
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';
import { Surface, surfaceMaterial, KIND as AV } from '../roadside/avenue.js';

const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

export async function loadGrounds(cfg) {
  const d = await (await fetch(new URL(`../../../../${cfg.file}`, import.meta.url))).json();
  d.treeTiles = ({ toLocal, heightAt, index, low, tileM = cfg.tileM || 192 }) => {      // (tileM: larger tiles, fewer draws)
    const tiles = {}; d.trees.forEach(([la, lo, sp, s], i) => {
      const p = toLocal(la, lo); if (index.nearest(p.x, p.z, 7.5) || low && !index.nearest(p.x, p.z, 260) && i % 2) return;
      const k = s * (cfg.treeScale || 1); (tiles[`park:${Math.floor(p.x / tileM)},${Math.floor(p.z / tileM)}`] ||= []).push({ x: p.x, y: heightAt(p.x, p.z) - .08, z: p.z, sp, v: 0, s: k, sy: k * (.94 + .12 * hash(i)), rot: hash(i * 1.7) * 6.283 });
    }); return tiles;
  };
  return d;
}

const WIDTH = { path: 3.2, bridle: 4, plaza: 7, drive: 8 }, KIND = { path: 0, bridle: 1, plaza: 2, drive: 3 };
export class ParkPaths {
  constructor(parent, data, cfg, { toLocal, heightAt, index, low = false, avenue = null }) {
    this.group = new THREE.Group(); this.group.name = 'Park paths'; parent.add(this.group); const C = 600, chunks = new Map(), reach = (cfg.reachM || 420) * (low ? .5 : 1), step = low ? 5 : 2.6;
    for (const [kind, line] of data.paths) {
      const raw = line.map(([la, lo]) => toLocal(la, lo)), P = []; if (raw.length < 2) continue;
      for (let i = 0; i + 1 < raw.length; i++) { const a = raw[i], b = raw[i + 1], L = Math.hypot(b.x - a.x, b.z - a.z), n = Math.max(1, Math.round(L / step)); for (let k = 0; k < n; k++) P.push({ x: a.x + (b.x - a.x) * k / n, z: a.z + (b.z - a.z) * k / n }); } P.push(raw[raw.length - 1]);
      const half = WIDTH[kind] / 2, across = low ? 1 : 2; let run = 0, last = null;
      for (let i = 0; i < P.length; i++) {
        const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)], L = Math.hypot(b.x - a.x, b.z - a.z) || 1, nx = -(b.z - a.z) / L, nz = (b.x - a.x) / L, q = P[i], hit = index.nearest(q.x, q.z, reach); if (i) run += Math.hypot(q.x - P[i - 1].x, q.z - P[i - 1].z);
        const rd = avenue && hit && hit.d < 16 ? avenue.road(q.x, q.z) : null, pr = rd && avenue.profile(rd.s), kerb = pr ? (rd.lat < 0 ? pr.left + pr.walkL : pr.right + pr.walkR) : 0;   // (a path runs to the drive's kerb, over its grass bank; [second round] neither of its edges over the kerb)
        if (!hit || (rd ? Math.abs(rd.lat) < kerb - .1 : hit.d < 9.6)) { last = null; continue; }
        const key = `${Math.floor(q.x / C)},${Math.floor(q.z / C)}`, c = chunks.get(key) || chunks.set(key, { p: [], n: [], k: [], i: [] }).get(key), row = [], lift = .07 + Math.min(.16, hit.d * .0006);
        const put = (o) => { for (let j = 0; j <= across; j++) { const t = -1 + 2 * j / across; let x = q.x + nx * half * t, z = q.z + nz * half * t; if (rd) { const v = avenue.road(x, z), e = v && (v.lat < 0 ? pr.left + pr.walkL : pr.right + pr.walkR) - .05 - Math.abs(v.lat); if (e > 0) { const f = avenue.fr[v.k], g = v.lat < 0 ? -e : e; x -= f.fz * g; z += f.fx * g; } } o.p.push(x, (rd ? avenue.bankAt(x, z) ?? heightAt(x, z) : heightAt(x, z)) + lift, z); o.n.push(0, 1, 0); o.k.push(t, KIND[kind], run, half); } return o.p.length / 3 - across - 1; };
        row.c = c; row.at = put(c); if (last) { const from = last.c === c ? last.at : (() => { const s = last.vals, at = c.p.length / 3; c.p.push(...s.p); c.n.push(...s.n); c.k.push(...s.k); return at; })(); for (let j = 0; j < across; j++) { const A = from + j, B = from + j + 1, D = row.at + j, E = row.at + j + 1; c.i.push(A, B, E, A, E, D); } }
        const n3 = (across + 1) * 3, n4 = (across + 1) * 4; row.vals = { p: c.p.slice(row.at * 3, row.at * 3 + n3), n: c.n.slice(row.at * 3, row.at * 3 + n3), k: c.k.slice(row.at * 4, row.at * 4 + n4) }; last = row;
      }
    }
    const col = (h) => new THREE.Color(h), m = this.material = new THREE.MeshStandardMaterial({ roughness: .95, metalness: 0, side: THREE.DoubleSide, transparent: true, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -10 });      // (drawn after the carpets of fallen leaves: they end at a path)
    m.onBeforeCompile = (s) => {
      s.uniforms.uPk = { value: [col(cfg.path || '#8f8b83'), col(cfg.bridle || '#9a8468'), col(cfg.plaza || '#a39b8c'), col(cfg.drive || '#83827e')] };
      s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec4 aP; varying vec4 vP; varying vec3 vPw;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvP = aP; vPw = (modelMatrix * vec4(position, 1.)).xyz;');
      s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nuniform vec3 uPk[4]; varying vec4 vP; varying vec3 vPw;\n${HASH_GLSL}`).replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        { vec2 w = vPw.xz; float fine = 1. - smoothstep(.03, .14, fwidth(w.x) + fwidth(w.y)), e = (1. - abs(vP.x)) * vP.w; vec3 c = vP.y < .5 ? uPk[0] : vP.y < 1.5 ? uPk[1] : vP.y < 2.5 ? uPk[2] : uPk[3]; c *= .9 + .16 * vn2(w * .35) + ((vn2(w * 24.) - .5) * .26) * fine;
          if (vP.y < .5 || vP.y > 1.5) { vec2 g = w * mat2(.8, .6, -.6, .8) / .42, f = abs(fract(g) - .5); c *= 1. - .22 * smoothstep(.45, .49, max(f.x, f.y)) * fine; c = mix(c, vec3(.42, .4, .36), smoothstep(.24, .16, e) * .7); }
          else if (e + (vn2(w * 1.7) - .5) * .7 < .28) discard;
          float leaf = step(.965, hw21(floor(w * 5.))) * fine; c = mix(c, mix(vec3(.45, .16, .03), vec3(.55, .33, .05), hw21(floor(w * 5.) + 7.)), leaf); diffuseColor.rgb = c; }`);
    };
    m.customProgramCacheKey = () => 'bf-park-paths-1';
    for (const [k, c] of chunks) if (c.i.length) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(c.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(c.n, 3)); g.setAttribute('aP', new THREE.Float32BufferAttribute(c.k, 4)); g.setIndex(c.i); g.computeBoundingSphere(); const q = new THREE.Mesh(g, m); q.name = `Park paths ${k}`; q.receiveShadow = true; q.renderOrder = 4; q.userData.bake = false; this.group.add(q); }
  }
  dispose() { this.group.traverse((o) => o.isMesh && o.geometry.dispose()); this.group.parent?.remove(this.group); this.material.dispose(); }
}

// ------------------------------------------------------------------------------------------------------------ what lies and grows on the ground
/** The rocks, shrubs and flowers of the file, the canopies and the cars outside, as things for the street kit (city/tokyo-street.js). */
export function planGrounds(data, { toLocal, heightAt, avenue, low }) {
  const out = [], Y = (x, z) => avenue?.bankAt(x, z) ?? heightAt(x, z);
  for (const [a, la, lo, rot, k] of data.rocks || []) { const p = toLocal(la, lo); out.push({ asset: a, x: p.x, y: Math.min(Y(p.x, p.z), Y(p.x + k, p.z), Y(p.x, p.z + k), Y(p.x - k, p.z), Y(p.x, p.z - k)) + .12 * k, z: p.z, rot, scale: k }); }
  (data.shrubs || []).forEach(([a, la, lo, k], i) => { if (low && i % 2) return; const p = toLocal(la, lo); out.push({ asset: a, x: p.x, y: Y(p.x, p.z) - .05, z: p.z, rot: hash(i * 3.1) * 360, scale: k }); });
  for (const [la, lo, rot, y] of data.boats || []) { const p = toLocal(la, lo); out.push({ asset: 'kobune', x: p.x, y: y + .1, z: p.z, rot, foot: false }); }
  return out;
}

const FALLEN = { elm: ['#b8913a', '#a67c34', '#8a6a34'], plane: ['#9a7b3e', '#86683a', '#735a34'], pinoak: ['#8a4726', '#9a5a2c', '#6f3c24'], redoak: ['#86432a', '#96522c', '#6b3d28'], sugar: ['#bd6a28', '#c4862f', '#9c4a24'], scarlet: ['#a33a26', '#b4522c', '#86301f'], tupelo: ['#9c3022', '#ab4526', '#7e2a1f'], ginkgo: ['#d3b23e', '#dcbf4e', '#c09c34'], late: ['#8f7c3c', '#7f7038', '#6b6234'] };
/** Fallen leaves under every tree near the drive: thick at the foot, thinning to the crown's edge and past it; single leaves near by, a tint far off. One material, a draw a chunk.  trees: [{ x, z, sp, s }] */
export class LeafCarpet {
  constructor(parent, trees, cfg, { heightAt, avenue, index, low = false }) {
    this.group = new THREE.Group(); this.group.name = 'Fallen leaves'; parent.add(this.group); const chunks = new Map(), C = 500, reach = (cfg.leafReachM || 85) * (low ? .6 : 1), seg = low ? 7 : 10, rings = [0, .55, 1], c3 = {}; this.count = 0;
    for (const t of trees) {
      const hit = index.nearest(t.x, t.z, reach); if (!hit) continue; const kind = t.sp.replace(/^p(?=elm|plane|pinoak|redoak|sugar|scarlet|tupelo|ginkgo|late)/, '').replace(/\d+$/, ''), cols = c3[kind] ||= (FALLEN[kind] || FALLEN.redoak).map((h) => new THREE.Color(h)), seed = hash(t.x * .37 + t.z * .73), R = 8.2 * (t.s || 1) * (.85 + .4 * seed);
      const key = `${Math.floor(t.x / C)},${Math.floor(t.z / C)}`, c = chunks.get(key) || chunks.set(key, { p: [], a: [], c: [], d: [], i: [] }).get(key), o = c.p.length / 3, lift = .05 + Math.min(.12, hit.d * .0007); this.count++;
      const put = (r, a) => { const x = t.x + Math.cos(a) * R * r + R * .12, z = t.z + Math.sin(a) * R * r - R * .1; let y = heightAt(x, z), on = 1; const rd = avenue && hit.d < 26 ? avenue.road(x, z) : null; if (rd) { const p = avenue.profile(rd.s), l = Math.abs(rd.lat) - (rd.lat < 0 ? p.left + p.walkL : p.right + p.walkR); y = avenue.bankAt(x, z) ?? y; on = Math.max(0, Math.min(1, l / .5)); }
        c.p.push(x, y + lift, z); c.a.push(r, on, seed); c.c.push(cols[0].r, cols[0].g, cols[0].b); c.d.push(cols[1].r, cols[1].g, cols[1].b); };
      put(0, 0); for (let k = 1; k < rings.length; k++) for (let j = 0; j < seg; j++) put(rings[k], j / seg * 6.2832 + seed);
      for (let j = 0; j < seg; j++) { const n = (j + 1) % seg; c.i.push(o, o + 1 + n, o + 1 + j, o + 1 + j, o + 1 + n, o + 1 + seg + j, o + 1 + n, o + 1 + seg + n, o + 1 + seg + j); }
    }
    const m = this.material = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -5, polygonOffsetUnits: -8 });
    m.onBeforeCompile = (s) => {
      s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec3 aL; attribute vec3 aC1; attribute vec3 aC2; varying vec3 vL3; varying vec3 vC1; varying vec3 vC2; varying vec2 vLw;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvL3 = aL; vC1 = aC1; vC2 = aC2; vLw = (modelMatrix * vec4(position, 1.)).xz;');
      s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying vec3 vL3; varying vec3 vC1; varying vec3 vC2; varying vec2 vLw;\n${HASH_GLSL}
        float lfLayer(vec2 q, float d, out float tone) { vec2 id = floor(q), o = fract(q) - .5; float h = hw21(id), a = hw21(id + 3.7) * 6.283; o += (vec2(hw21(id + 11.), hw21(id + 23.)) - .5) * .3; o = mat2(cos(a), sin(a), -sin(a), cos(a)) * o; tone = hw21(id + 41.); float r = length(o * vec2(1., 1.5 + tone)); return (1. - smoothstep(.36, .44, r)) * step(h, d); }`)
        .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        { float r = vL3.x, d = ${Number(cfg.leafDensity ?? .8).toFixed(2)} * (1. - smoothstep(.25, 1., r)) * (.35 + 1.1 * smoothstep(.25, .75, vn2(vLw * .42 + vL3.z * 9.))) * vL3.y; d = clamp(d, 0., .92); if (d < .01) discard; float px = fwidth(vLw.x) + fwidth(vLw.y), far = smoothstep(.05, .16, px), t1, t2, l1 = lfLayer(vLw * 7.5, d, t1), l2 = lfLayer(vLw.yx * 9.5 + 5., d * .8, t2);
          vec3 a = mix(vC1, vC2, step(.45, t1)) * (.62 + .6 * fract(t1 * 7.)), b = mix(vC2, vC1, step(.6, t2)) * (.5 + .55 * fract(t2 * 5.)); vec3 c = mix(b, a, l1); float al = max(l1, l2); c = mix(c, mix(vC1, vC2, .45) * .82, far); al = mix(al, d * .72, far); diffuseColor = vec4(c, al); if (al < .02) discard; }`);
    };
    m.customProgramCacheKey = () => `bf-leaf-carpet-${cfg.leafDensity ?? .8}`;
    for (const [k, c] of chunks) { const g = new THREE.BufferGeometry(), N = new Float32Array(c.p.length); for (let i = 1; i < N.length; i += 3) N[i] = 1; g.setAttribute('position', new THREE.Float32BufferAttribute(c.p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('aL', new THREE.Float32BufferAttribute(c.a, 3)); g.setAttribute('aC1', new THREE.Float32BufferAttribute(c.c, 3)); g.setAttribute('aC2', new THREE.Float32BufferAttribute(c.d, 3)); g.setIndex(c.i); g.computeBoundingSphere(); const q = new THREE.Mesh(g, m); q.name = `Fallen leaves ${k}`; q.receiveShadow = true; q.userData.bake = false; q.renderOrder = 3; this.group.add(q); }
  }
  dispose() { this.group.traverse((o) => o.isMesh && o.geometry.dispose()); this.group.removeFromParent(); this.material.dispose(); }
}

// across the edge, metres out from the wall: the park's own pavement, the avenue, the far pavement at the houses' feet
const EDGE = { walk: 5.6, road: 20.6, far: 27.4 };
const TRAFFIC = [['sedan', '#f0b41c', 5], ['suv', '#f0b41c', 3], ['sedan', '#1b1d21', 2], ['suv', '#24272c', 2], ['hatch', '#b9bec2', 1], ['sedan', '#e8e8e4', 1], ['suv', '#8a2b28', .6], ['bus', null, .5]];
/**
 * The park's edge: "edge": { "ring": [[lat, lon], …], "gates": [[lat, lon], …] } in the grounds file. The schist wall with its coping, open at the gates; the hexagon pavement, the avenue and its lanes, the
 * pavement before the houses; cars parked along both kerbs and traffic that moves (edge.cars, for the street kit; edge.tick(dt, kit, camera)).
 */
export class ParkEdge {
  constructor(parent, data, cfg, { toLocal, heightAt, index, low = false, buildings = [] }) {
    this.group = new THREE.Group(); this.group.name = 'Park edge'; parent.add(this.group); this.cars = []; this.moving = []; const E = data.edge, R = E.ring.map(([la, lo]) => toLocal(la, lo)), n = R.length, st = low ? 12 : 6; let A = 0; for (let i = 0; i < n; i++) { const a = R[i], b = R[(i + 1) % n]; A += a.x * b.z - b.x * a.z; } const sg = A > 0 ? 1 : -1;
    const dir = R.map((a, i) => { const b = R[(i + 1) % n], l = Math.hypot(b.x - a.x, b.z - a.z) || 1; return { x: (b.x - a.x) / l, z: (b.z - a.z) / l, l }; }), nor = dir.map((d) => ({ x: d.z * sg, z: -d.x * sg })), mit = R.map((_, i) => { const p = nor[(i + n - 1) % n], q = nor[i], k = 1 + p.x * q.x + p.z * q.z; return k < .35 ? { x: (p.x + q.x) / 1.2, z: (p.z + q.z) / 1.2 } : { x: (p.x + q.x) / k, z: (p.z + q.z) / k }; });
    const gates = (E.gates || []).map(([la, lo]) => toLocal(la, lo)), P = this.P = []; let run = 0;
    for (let i = 0; i < n; i++) { const a = R[i], d = dir[i], m0 = mit[i], m1 = mit[(i + 1) % n], N = Math.max(1, Math.round(d.l / st)); for (let k = 0; k < N; k++) { const t = k / N, x = a.x + d.x * d.l * t, z = a.z + d.z * d.l * t; P.push({ x, z, mx: m0.x + (m1.x - m0.x) * t, mz: m0.z + (m1.z - m0.z) * t, nx: nor[i].x, nz: nor[i].z, fx: d.x, fz: d.z, s: run + d.l * t, side: i, open: gates.some((g) => Math.hypot(g.x - x, g.z - z) < 4.5) }); } run += d.l; }
    const N = P.length; this.len = run; const raw = P.map((p) => { let h = -1e9; for (const o of [1, 6, 13, 20, 26]) h = Math.max(h, heightAt(p.x + p.mx * o, p.z + p.mz * o)); return h; });
    P.forEach((p, i) => { let t = 0, w = 0; for (let k = -4; k <= 4; k++) { t += raw[(i + k + N) % N]; w++; } p.y = Math.max(t / w, raw[i] - .5) + .12; p.g = heightAt(p.x, p.z); });
    const CH = 1300, surf = new Map(), wall = new Map(), key = (p) => `${Math.floor(p.x / CH)},${Math.floor(p.z / CH)}`, S = (m, p) => m.get(key(p)) || m.set(key(p), new Surface()).get(key(p)), at = (p, o, y) => [p.x + p.mx * o, p.y + y, p.z + p.mz * o], seen = (p) => index.nearest(p.x, p.z, cfg.edgeReachM || 620), paint = [];
    for (let i = 0; i < N; i++) { const a = P[i], b = P[(i + 1) % N]; if (!seen(a)) continue; const s = S(surf, a), q = (o0, o1, y0, y1, kind, l = 9) => s.quad(at(a, o0, y0), at(b, o0, y0), at(b, o1, y1), at(a, o1, y1), kind, l, l, l, l, true);
      q(.2, EDGE.walk, .16, .15, AV.walk); q(EDGE.walk, EDGE.walk + .25, .15, .15, AV.kerb); q(EDGE.walk + .25, EDGE.walk + .27, .15, 0, AV.kerb); const L = low ? 1 : 3; for (let k = 0; k < L; k++) { const w = EDGE.road - EDGE.walk - .5; q(EDGE.walk + .26 + w * k / L, EDGE.walk + .26 + w * (k + 1) / L, 0, 0, AV.asphalt, 0); } q(EDGE.road - .25, EDGE.road - .23, 0, .15, AV.kerb); q(EDGE.road - .24, EDGE.road, .15, .15, AV.kerb); q(EDGE.road, EDGE.far, .15, .15, AV.walk); q(EDGE.far, EDGE.far + .4, .15, -2.4, AV.stone);
      for (const o of [EDGE.walk + 2.7, EDGE.walk + 6, EDGE.walk + 9.2, EDGE.walk + 12.4]) { const solid = o === EDGE.walk + 2.7 || o === EDGE.walk + 12.4; if (solid || i % 2) { const c = [at(a, o, .03), at(b, o, .03), at(b, o + .13, .03), at(a, o + .13, .03)]; for (const k of [0, 1, 2, 0, 2, 3]) paint.push(...c[k]); } }
      // the wall: rough schist, a bluestone coping
      if (!a.open && !b.open) { const w = S(wall, a), g0 = Math.min(a.g, a.y) - .7, g1 = Math.min(b.g, b.y) - .7, t0 = Math.max(a.g, a.y) + 1.05, t1 = Math.max(b.g, b.y) + 1.05, p = (c, o, y) => [c.x + c.mx * o, y, c.z + c.mz * o], Q = (A1, B1, C1, D1, k) => w.quad(A1, B1, C1, D1, k, a.s, a.s + 1, a.s + 1, a.s); for (const o of [-.26, .26]) Q(p(a, o, g0), p(b, o, g1), p(b, o, t1), p(a, o, t0), 0); for (const o of [-.34, .34]) Q(p(a, o, t0), p(b, o, t1), p(b, o, t1 + .16), p(a, o, t0 + .16), 1); Q(p(a, -.34, t0 + .16), p(b, -.34, t1 + .16), p(b, .34, t1 + .16), p(a, .34, t0 + .16), 1); }
    }
    this.surface = surfaceMaterial({ upright: true, asphalt: '#77736c', walk: '#a39e94', kerb: '#a7a297', stone: '#8f897e' }); for (const [k, s] of surf) this.group.add(s.mesh(this.surface, `Avenue round the park ${k}`));
    const W = this.wallMat = new THREE.MeshStandardMaterial({ roughness: .96, metalness: 0, side: THREE.DoubleSide }); W.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec2 aK; varying float vWk; varying vec3 vWw; varying vec3 vWn;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvWk = aK.x; vWw = position; vWn = normal;');
      s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying float vWk; varying vec3 vWw; varying vec3 vWn;\n${HASH_GLSL}`).replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        { vec2 t = normalize(vec2(-vWn.z, vWn.x) + 1e-4); vec2 q = vec2(dot(vWw.xz, t), vWw.y); float row = floor(q.y / .3), o = hw21(vec2(row, 3.)) * 2.; vec2 c = vec2(q.x / .62 + o, q.y / .3), id = floor(c), f = fract(c), e = fwidth(c) + 1e-4; float j = max(smoothstep(.44 - e.x, .5, abs(f.x - .5)), smoothstep(.4 - e.y, .5, abs(f.y - .5))) * (1. - smoothstep(.3, .9, max(e.x, e.y))); float h = hw21(id);
          vec3 s = mix(vec3(.2, .185, .165), vec3(.33, .3, .255), h); s = mix(s, vec3(.3, .22, .15), step(.86, hw21(id + 9.)) * .6); s *= .85 + .3 * vn2(q * 7.); s = mix(s, vec3(.12, .11, .1), j * .75); if (vWk > .5) s = vec3(.4, .385, .35) * (.88 + .2 * vn2(vWw.xz * 2.)); diffuseColor.rgb = s; }`); }; W.customProgramCacheKey = () => 'bf-park-wall-1';
    for (const [k, s] of wall) if (s.p.length) this.group.add(s.mesh(W, `Park wall ${k}`));
    { const g = new THREE.BufferGeometry(), v = new Float32Array(paint), nn = new Float32Array(v.length); for (let i = 1; i < nn.length; i += 3) nn[i] = 1; g.setAttribute('position', new THREE.BufferAttribute(v, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nn, 3)); g.computeBoundingSphere(); this.paint = new THREE.MeshStandardMaterial({ color: '#c9c9c2', roughness: .85, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -6 }); const q = new THREE.Mesh(g, this.paint); q.name = 'Avenue round the park, its lines'; q.userData.bake = false; q.renderOrder = 4; this.group.add(q); }
    // cars: parked at both kerbs, and moving in the two middle lanes; and a canopy at a house's door now and then
    const T = TRAFFIC.reduce((a, q) => a + q[2], 0), car = (r) => { let t = r * T; for (const q of TRAFFIC) if ((t -= q[2]) <= 0) return q; return TRAFFIC[0]; }, place = (s, o, rot) => { const p = this.frame(s); return { x: p.x + p.mx * o, y: p.y + .02, z: p.z + p.mz * o, rot: Math.atan2(-p.fx, -p.fz) * 180 / Math.PI + rot }; };
    for (const [o, gap] of [[EDGE.walk + 1.4, 1.5], [EDGE.road - 1.6, 1.3]]) for (let s = 3; s < run; s += 5.4 + gap + (hash(s + o) < .2 ? 9 : 0)) { const p = this.frame(s), hit = index.nearest(p.x, p.z, low ? 190 : 300); if (!hit || hash(s * 1.3 + o) < .22 || p.open) continue; let [a, c] = car(hash(s * .71 + o)); if (a === 'bus') { a = 'suv'; c = '#4a5a68'; } if (c === '#f0b41c' && hash(s) < .75) c = ['#2c3a4c', '#d9d9d4', '#5a2a28', '#3b3f42'][Math.floor(hash(s * 2.2) * 4)]; this.cars.push({ asset: a, paint: c, ...place(s, o, hash(s) < .5 ? 0 : 180), foot: false }); }
    const M = Math.round(run / (low ? 110 : 55)); for (let i = 0; i < M; i++) { const [a, c] = car(hash(i * 1.9 + .3)), lane = i % 2, q = { asset: a, paint: c, x: 0, y: -60, z: 0, rot: 0, foot: false, moves: true, s: (i + hash(i) * .6) / M * run, o: EDGE.walk + (lane ? 10.8 : 4.4), dir: lane ? 1 : -1, v: (a === 'bus' ? 8 : 9.5 + 2.5 * hash(i * 3.3)) }; q.v = q.dir > 0 ? 9.6 : 10.4; this.moving.push(q); this.cars.push(q); }
    const doors = new Set(); for (const b of buildings) { if (b.height < 18) continue; let best = null; for (let i = 0; i < b.pts.length; i++) { const [x, z] = b.pts[i], [u, w] = b.pts[(i + 1) % b.pts.length], L = Math.hypot(u - x, w - z); if (L < 9) continue; const mx = (x + u) / 2, mz = (z + w) / 2, f = this.nearest(mx, mz); if (!f || f.o < EDGE.road || f.o > EDGE.far + 9) continue; const par = Math.abs((u - x) / L * f.p.fx + (w - z) / L * f.p.fz); if (par > .95 && (!best || L > best.L)) best = { L, mx, mz, f }; }
      if (!best) continue; const k = Math.round(best.f.p.s / 14); if (doors.has(k) || !index.nearest(best.mx, best.mz, 330)) continue; doors.add(k); this.cars.push({ asset: 'canopy', x: best.mx - best.f.p.nx * .1, y: best.f.p.y + .15, z: best.mz - best.f.p.nz * .1, rot: Math.atan2(best.f.p.nx, best.f.p.nz) * 180 / Math.PI, paint: ['#1f4a38', '#27334f', '#5a1f2a', '#1c1d20', '#1f4a38'][Math.floor(hash(k) * 5)], foot: false }); }
  }
  frame(s) { const P = this.P, L = this.len; s = ((s % L) + L) % L; let a = 0, b = P.length - 1; while (a < b) { const m = (a + b + 1) >> 1; if (P[m].s <= s) a = m; else b = m - 1; } const p = P[a], q = P[(a + 1) % P.length], d = ((q.s - p.s) + L) % L || 1, t = (s - p.s) / d, m = (k) => p[k] + (q[k] - p[k]) * t; return { x: m('x'), y: m('y'), z: m('z'), mx: m('mx'), mz: m('mz'), nx: p.nx, nz: p.nz, fx: p.fx, fz: p.fz, s, open: p.open }; }
  nearest(x, z) { let b = null; for (const p of this.P) { const dx = x - p.x, dz = z - p.z, d = dx * dx + dz * dz; if (!b || d < b.d) b = { d, p, o: dx * p.nx + dz * p.nz }; } return b; }
  tick(dt, kit, camera) { if (!kit?.mesh) return; const c = camera.position || camera; for (const q of this.moving) { q.s += q.dir * q.v * Math.min(dt, .1); const p = this.frame(q.s), x = p.x + p.mx * q.o, z = p.z + p.mz * q.o; if (Math.hypot(x - c.x, z - c.z) > 330) { q.x = x; q.z = z; continue; } const want = Math.atan2(-p.fx * q.dir, -p.fz * q.dir) * 180 / Math.PI; q.hd ??= want; q.hd += ((want - q.hd + 540) % 360 - 180) * Math.min(1, dt * 2.5); kit.move(q, x, p.y + .02, z, q.hd); } }
  dispose() { this.group.traverse((o) => o.isMesh && o.geometry.dispose()); this.group.removeFromParent(); this.surface.dispose(); this.wallMat.dispose(); this.paint.dispose(); }
}
