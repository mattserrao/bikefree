// The engine's plants. Grass, shrubs, agaves and flowers place themselves: each patch follows the camera, and the graphics
// card sets every plant on the ground, or leaves it out, from the same grids the land is drawn from. Palms are set by hand.
import * as THREE from '../../vendor/three.js';
import { G, lit, COMMON } from './lit.js';

export const rng = (s) => () => { s |= 0; s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
/** A growing mesh: v(position, normal, [t: height share, side, tone]) → index. */
export class Build { constructor() { this.p = []; this.n = []; this.a = []; this.i = []; } v(p, n, t, s = 0, c = 0) { this.p.push(p.x, p.y, p.z); this.n.push(n.x, n.y, n.z); this.a.push(t, s, c); return this.p.length / 3 - 1; } tri(a, b, c) { this.i.push(a, b, c); }
  geo(G0 = new THREE.BufferGeometry()) { G0.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); G0.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); G0.setAttribute('aT', new THREE.Float32BufferAttribute(this.a, 3)); G0.setIndex(this.i); return G0; } }
const v3 = (x, y, z) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0);
export function tuft(blades, segs, spread, wide, r) {
  const B = new Build(); for (let k = 0; k < blades; k++) { const a = r() * 6.283, d = Math.sqrt(r()) * spread, x = Math.cos(a) * d, z = Math.sin(a) * d, f = r() * 6.283, h = .55 + r() * .6, lean = .12 + r() * .42, w = wide * (.7 + r() * .6), c = r(), fx = Math.cos(f), fz = Math.sin(f), n = v3(fx * .5, .85, fz * .5).normalize(); let q = [];
    for (let s = 0; s <= segs; s++) { const t = s / segs, y = h * t * (1 - lean * .35 * t), o = lean * h * t * t, ww = w * (1 - t ** 1.7) * .5, P = (e) => v3(x + fx * o - fz * ww * e, y, z + fz * o + fx * ww * e); if (s === segs) { const e = B.v(P(0), n, 1, 0, c); B.tri(q[0], q[1], e); } else { const nq = [B.v(P(-1), n, t, -1, c), B.v(P(1), n, t, 1, c)]; if (s) { B.tri(q[0], q[1], nq[0]); B.tri(q[1], nq[1], nq[0]); } q = nq; } } }
  return B; }
export function leaf(B, at, dir, side, L, w, t, c, nor) { const mid = at.clone().addScaledVector(dir, L * .5).addScaledVector(UP, L * .08), tip = at.clone().addScaledVector(dir, L), a = B.v(at, nor, t, 0, c), b = B.v(mid.clone().addScaledVector(side, w), nor, t, 1, c), d = B.v(mid.clone().addScaledVector(side, -w), nor, t, -1, c), e = B.v(tip, nor, t, 0, c); B.tri(a, b, e); B.tri(a, e, d); }
export function shrub(r, n = 190, wide = 1) { const B = new Build(); for (let k = 0; k < n; k++) { const a = r() * 6.283, y = r() ** .8, rad = Math.sqrt(Math.max(0, 1 - y * y * .9)) * (.62 + .38 * r()) * (.85 + .3 * Math.sin(a * 3 + y * 5)), p = v3(Math.cos(a) * rad * .62, y * .82 + .03, Math.sin(a) * rad * .62), o = p.clone().setY(p.y - .1).normalize(), d = o.clone().addScaledVector(v3(r() - .5, r() * .6, r() - .5), 1.1).normalize(), s = v3().crossVectors(d, UP).normalize(); leaf(B, p, d, s, .17 + r() * .10, (.042 + r() * .02) * wide, .25 + .75 * Math.min(1, rad * .6 + y * .6), r(), o.lerp(d, .25).normalize()); } return B; }
export function agave(r) { const B = new Build(); for (let k = 0; k < 30; k++) { const a = k * 2.39996, e = 1.35 - (k / 30) * 1.2, L = .62 + .3 * (k / 30), c = r(), f = v3(Math.cos(a), 0, Math.sin(a)), s = v3(-f.z, 0, f.x); let q = null; for (let i = 0; i <= 4; i++) { const t = i / 4, w = [.05, .085, .078, .045, 0][i], up = Math.sin(e), ou = Math.cos(e), p = f.clone().multiplyScalar(.05 + L * t * ou).setY(.04 + L * t * up - t * t * .16 * ou), n = f.clone().multiplyScalar(-up).setY(ou + .25).normalize(), nq = [B.v(p.clone().addScaledVector(s, -w).setY(p.y + w * .5), n.clone().addScaledVector(s, .6).normalize(), t, -1, c), B.v(p, n, t, 0, c), B.v(p.clone().addScaledVector(s, w).setY(p.y + w * .5), n.clone().addScaledVector(s, -.6).normalize(), t, 1, c)]; if (q) for (let j = 0; j < 2; j++) { B.tri(q[j], q[j + 1], nq[j]); B.tri(q[j + 1], nq[j + 1], nq[j]); } q = nq; } } return B; }
export function flowers(r) { const B = new Build(); for (let k = 0; k < 26; k++) { const a = r() * 6.283, d = Math.sqrt(r()) * .5, p = v3(Math.cos(a) * d, .10 + r() * .13, Math.sin(a) * d), c = r(); if (k < 15) { for (let j = 0; j < 5; j++) { const b = j * 1.2566 + a, dir = v3(Math.cos(b), .32, Math.sin(b)).normalize(); leaf(B, p, dir, v3(-Math.sin(b), 0, Math.cos(b)), .042, .014, 2, c, v3(0, 1, 0)); } } else for (let j = 0; j < 4; j++) { const b = r() * 6.283, dir = v3(Math.cos(b), .5, Math.sin(b)).normalize(); leaf(B, p.clone().setY(.02), dir, v3(-Math.sin(b), 0, Math.cos(b)), .16, .02, .6, c, v3(0, 1, 0)); } } return B; }

const WIND = /* glsl */`vec3 blow(vec2 p, float t, float k){ float g = texture2D(uNoise, p / 46. - uTime * vec2(.075, .05)).r, f = sin(uTime * 2.6 + p.x * .9 + p.y * .7); return vec3(-.78, -.18, -.62) * t * t * k * (.25 + smoothstep(.35, .75, g) * 1.1 + f * .14); }`;
/**
 * A patch of plants that follows the camera: `count` plants on a square `span` m wide that wraps round as you ride. Each is
 * set on the ground (or left out) once, when it comes into the square; only those in view go to the graphics card.
 * o: { build, count, span, where(c, w) → the share kept (0–1), setting c.s its size; wind, surface, seed, ahead, far: { build, from } (the same plant with fewer triangles, past `from` m) }
 */
export class Patch {
  constructor(o, land, noise) {
    if (o.grid) o.count = Math.floor(o.span / o.grid) ** 2; const g = this.g = o.build.geo(new THREE.InstancedBufferGeometry()), r = rng(o.seed), n = o.count; Object.assign(this, { o, land, noise, n, share: 1 });
    this.rnd = new Float32Array(n * 4); for (let i = 0; i < n * 4; i++) this.rnd[i] = r(); if (o.grid) { const m = Math.round(Math.sqrt(n)); for (let i = 0; i < n; i++) { this.rnd[i * 4] = (i % m + .5 + (this.rnd[i * 4] - .5) * .7) / m; this.rnd[i * 4 + 2] *= .04; this.rnd[i * 4 + 1] = (Math.floor(i / m) + .5 + (this.rnd[i * 4 + 1] - .5) * .7) / m; } }   // (grid: evenly spread, `grid` m apart, and none left out by chance)
    this.cell = new Int32Array(n * 2).fill(-99999); this.d = new Float32Array(n * 10); this.k = new Float32Array(n);
    this.A = [4, 4, 2].map((w, i) => { const b = new THREE.InstancedBufferAttribute(new Float32Array(n * w), w); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(['aP', 'aQ', 'aG'][i], b); return b; });
    const S = o.span.toFixed(1), mat = lit(new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: .6 }), { key: `plant-${o.name}`, vcommon: true, vlight: true,
      vpars: `attribute vec4 aP, aQ; attribute vec2 aG; attribute vec3 aT; varying vec3 vT; varying vec3 vI; ${WIND}`,
      vnormal: '{ float c = cos(aQ.x), s = sin(aQ.x); objectNormal.xz = mat2(c, s, -s, c) * objectNormal.xz; }',
      vertex: /* glsl */`{ vT = aT; vI = aQ.yzw; float e = smoothstep(${S} * .5, ${S} * .41, max(abs(aP.x - uCentre.x), abs(aP.z - uCentre.y))), s = aP.w * e, c = cos(aQ.x), n = sin(aQ.x); vec3 t = transformed * s; t.xz = mat2(c, n, -n, c) * t.xz; t += blow(aP.xz + t.xz, min(aT.x, 1.), ${o.wind.toFixed(2)} * s); t.y += dot(t.xz, aG); transformed = aP.xyz + t; }`,
      uniforms: o.uniforms, pars: `varying vec3 vT, vI; ${o.pars || ''}`, surface: `${o.surface}\n${o.stone ? '' : 'if (vT.x < 1.5) { alb *= uVeg; thru *= uVeg; }'} rough = mix(rough, .3, uLook.y * .6);`, twoSided: 'plant' });      // (a petal's normal is set straight up, whichever side is seen: turned down and then mixed half with up, nothing was left of it, and flowers flickered)
    if (o.shadow) { const d = this.depth = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide }); d.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, G); sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>\n${COMMON}\nattribute vec4 aP, aQ; attribute vec2 aG; attribute vec3 aT;`).replace('#include <begin_vertex>', `#include <begin_vertex>\n{ float e = smoothstep(${S} * .5, ${S} * .41, max(abs(aP.x - uCentre.x), abs(aP.z - uCentre.y))), c = cos(aQ.x), n = sin(aQ.x); vec3 t = transformed * aP.w * e; t.xz = mat2(c, n, -n, c) * t.xz; t.y += dot(t.xz, aG); transformed = aP.xyz + t; }`); }; d.customProgramCacheKey = () => `pd-${o.name}`; }
    // the same plants further off, on a lighter shape
    if (o.far) { const h = this.g2 = o.far.build.geo(new THREE.InstancedBufferGeometry()); this.B = [4, 4, 2].map((w, i) => { const b = new THREE.InstancedBufferAttribute(new Float32Array(n * w), w); b.setUsage(THREE.DynamicDrawUsage); h.setAttribute(['aP', 'aQ', 'aG'][i], b); return b; }); }
    const m = this.mesh = new THREE.Mesh(g, mat); m.name = o.title; m.frustumCulled = false; m.receiveShadow = true; if (this.depth) { m.castShadow = true; m.customDepthMaterial = this.depth; }
    if (this.g2) { const f = this.mesh2 = new THREE.Mesh(this.g2, mat); f.name = o.title; f.frustumCulled = false; f.receiveShadow = true; f.castShadow = m.castShadow; if (this.depth) f.customDepthMaterial = this.depth; m.add(f); }
    // a loose ball of leaves throws the same shade with half of them
    if (this.depth && o.thinShade) for (const q of [m, this.mesh2]) if (q) { q.onBeforeShadow = () => { q.geometry.drawRange.count = Math.floor(q.geometry.index.count * o.thinShade / 3) * 3; }; q.onAfterShadow = () => { q.geometry.drawRange.count = Infinity; }; }
  }
  update(cx, cz, cam, fwd, tan) {
    const { rnd, cell, d, k, n, o, land, noise } = this, S = o.span, P = this.A[0].array, Q = this.A[1].array, Gr = this.A[2].array, half = S / 2, c = this.c ||= {}, B = this.B, P2 = B?.[0].array, Q2 = B?.[1].array, G2 = B?.[2].array, from = B ? o.far.from ** 2 : 1e12; let v = 0, v2 = 0;
    const L = Math.hypot(fwd.x, fwd.z) || 1, fx = fwd.x / L, fz = fwd.z / L, keep = this.share;
    // who has left the square on one side and comes in on the other: looked for a share at a time, all of them within the way ridden while a newcomer is still too small to see
    const moved = this.px === undefined ? 1e9 : Math.max(Math.abs(cx - this.px), Math.abs(cz - this.pz)), parts = moved < .06 * S && !this.left ? Math.max(1, Math.min(8, Math.floor(.06 * S / Math.max(moved, .01)))) : 1, i1 = parts > 1 ? this.from % n : 0, len = Math.ceil(n / parts); this.px = cx; this.pz = cz; this.from = parts > 1 ? (i1 + len) % n : 0; let left = 0;
    for (let m = 0; m < len; m++) {
      const i = i1 + m < n ? i1 + m : i1 + m - n, q = i * 4, bx = rnd[q] * S, bz = rnd[q + 1] * S, i0 = Math.floor((cx - bx) / S + .5), j0 = Math.floor((cz - bz) / S + .5), D = i * 10;
      if (i0 !== cell[i * 2] || j0 !== cell[i * 2 + 1]) {
        const x = bx + i0 * S, z = bz + j0 * S; k[i] = 0; if (land.later?.(x, z)) { left++; continue; } cell[i * 2] = i0; cell[i * 2 + 1] = j0;
        if (land.has(x, z)) {
          c.road = land.roadDist(x, z); c.h = land.linAt(x, z);
          if (c.road > (o.road ?? 3.9) && c.h > (land.lo ?? 2.4) && c.h < (land.hi ?? 310)) {
            const gx = (land.linAt(x + 1.5, z) - land.linAt(x - 1.5, z)) / 3, gz = (land.linAt(x, z + 1.5) - land.linAt(x, z - 1.5)) / 3; c.sl = Math.hypot(gx, gz); c.wet = land.wetAt(x, z); c.r = rnd[q + 3]; noise(x / 61, z / 61, c.nz ||= [0, 0, 0, 0]); noise(x / 730, z / 730, c.nb ||= [0, 0, 0, 0]);
            c.open = ss(4.1, 5.4, c.road) * ss(1.35, .95, c.sl) * ss(3.6, 5.2, c.h + c.nz[0] * 1.6 - .8) * ss(300, 190, c.h); c.s = 1; c.x = x; c.z = z; c.turn = c.gx = c.gz = null; k[i] = o.where(c);   // (where may move the plant: c.x, c.z, c.h; turn it; and give the slope it leans to: c.gx, c.gz)
            d[D] = c.x; d[D + 1] = c.h - .03 + (land.verge && c.road < 5.6 ? land.verge(c.road, x, z) : 0); d[D + 2] = c.z; d[D + 3] = c.s * (.45 + .55 * ss(0, .3, k[i] - rnd[q + 2])); d[D + 4] = c.turn ?? c.r * 6.2832; d[D + 5] = rnd[q + 2]; d[D + 6] = (c.r * 7.31) % 1; d[D + 7] = c.dry ?? Math.max(0, Math.min(1, c.nb[0] * 1.5 - .35 + c.h / 700 - c.wet * .5)); d[D + 8] = c.gx ?? gx; d[D + 9] = c.gz ?? gz;
          }
        }
      }
    }
    this.left = left;   // (land still to come under some: all are looked at again next time)
    for (let i = 0; i < n; i++) {
      const q = i * 4, D = i * 10; if (rnd[q + 2] >= k[i] * keep) continue;
      const x = d[D] - cam.x, z = d[D + 2] - cam.z, f = x * fx + z * fz; if (f < -2 || Math.abs(x * -fz + z * fx) > (f + 2) * tan + 2.5 || Math.abs(d[D] - cx) > half || Math.abs(d[D + 2] - cz) > half) continue;
      if (x * x + z * z > from) { const w = v2 * 4; P2[w] = d[D]; P2[w + 1] = d[D + 1]; P2[w + 2] = d[D + 2]; P2[w + 3] = d[D + 3]; Q2[w] = d[D + 4]; Q2[w + 1] = d[D + 5]; Q2[w + 2] = d[D + 6]; Q2[w + 3] = d[D + 7]; G2[v2 * 2] = d[D + 8]; G2[v2 * 2 + 1] = d[D + 9]; v2++; continue; }
      const w = v * 4; P[w] = d[D]; P[w + 1] = d[D + 1]; P[w + 2] = d[D + 2]; P[w + 3] = d[D + 3]; Q[w] = d[D + 4]; Q[w + 1] = d[D + 5]; Q[w + 2] = d[D + 6]; Q[w + 3] = d[D + 7]; Gr[v * 2] = d[D + 8]; Gr[v * 2 + 1] = d[D + 9]; v++;
    }
    this.g.instanceCount = v; for (const a of this.A) { a.clearUpdateRanges(); a.addUpdateRange(0, v * a.itemSize); a.needsUpdate = v > 0; }
    if (B) { this.g2.instanceCount = v2; for (const a of B) { a.clearUpdateRanges(); a.addUpdateRange(0, v2 * a.itemSize); a.needsUpdate = v2 > 0; } }
  }
}
export const ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export function makePlants(land, noise) {
  const group = new THREE.Group(), r = rng(11), list = [], add = (o) => { const p = new Patch(o, land, noise); list.push(p); group.add(p.mesh); }; group.name = 'Plants';
  const blade = (near) => `vec3 lo = mix(vec3(.020, .042, .008), vec3(.070, .068, .022), vI.z), hi = mix(vec3(.080, .150, .020), vec3(.27, .235, .080), clamp(vI.z * 1.0 + (vT.z - .5) * .6, 0., 1.)); alb = mix(lo, hi, smoothstep(0., .9, vT.x)) * (.70 + .6 * vI.y); nW = normalize(mix(nW, vec3(0., 1., 0.), .45)); rough = .55; ao = mix(${near ? '.22' : '.40'}, 1., smoothstep(0., .7, vT.x)); thru = alb * vec3(1.2, 1.3, .45) * ao * 1.25;`;
  add({ name: 'grass', title: 'Grass near', build: tuft(13, 3, .17, .016, r), count: 34000, span: 48, seed: 1, wind: .42, where: (c) => { c.s = (.42 + .74 * ss(.35, .7, c.nz[0]) * ss(5, 11, c.road)) * (.7 + .6 * c.r); return c.open * (.8 + .4 * ss(.3, .6, c.nz[1])); }, surface: blade(true) });
  add({ name: 'grass2', title: 'Grass', build: tuft(9, 2, .45, .036, r), count: 44000, span: 200, seed: 2, wind: .36, where: (c) => { c.s = (.42 + .62 * ss(.35, .7, c.nz[0]) * ss(5, 12, c.road)) * (.75 + .5 * c.r) * 1.15; return c.open * (.7 + .5 * ss(.3, .6, c.nz[1])); }, surface: blade(false) });
  const leafy = (a, b, c) => `float t = vI.y; alb = mix(${a}, ${b}, clamp(t * .8 + vT.z * .4, 0., 1.)); alb = mix(alb, ${c}, step(.94, vT.z) * .7); alb *= .40 + .70 * vT.x; rough = .42; ao = .22 + .78 * vT.x; thru = alb * vec3(1.1, 1.3, .5) * vT.x;`;
  add({ name: 'shrub', title: 'Shrubs', build: shrub(r, 150), count: 5200, span: 280, seed: 3, wind: .07, where: (c) => { c.s = (.6 + 1.9 * c.r * c.r) * (.6 + .4 * ss(7, 18, c.road)); return c.open * ss(6, 10, c.road) * ss(.40, .55, c.nb[1] * .4 + c.nz[1] * .6 + c.wet * .25); }, surface: leafy('vec3(.028, .062, .012)', 'vec3(.085, .135, .026)', 'vec3(.24, .17, .05)') });
  add({ name: 'agave', title: 'Agaves', build: agave(r), count: 900, span: 170, seed: 4, wind: 0, where: (c) => { c.s = .4 + .8 * c.r; return ss(5.2, 8, c.road) * ss(1.3, .8, c.sl) * ss(4, 6, c.h) * ss(260, 160, c.h) * ss(.55, .2, c.wet) * ss(.46, .62, c.nz[3]) * .5; }, surface: 'alb = mix(vec3(.055, .110, .060), vec3(.12, .185, .105), vT.z * .6 + vT.x * .4); alb = mix(alb, vec3(.34, .12, .06), smoothstep(.82, 1., vT.x) * .8); alb *= .55 + .45 * smoothstep(0., .4, vT.x); alb = mix(alb, vec3(.33, .36, .20), smoothstep(.8, 1., abs(vT.y)) * .35); rough = .45; ao = .35 + .65 * smoothstep(0., .6, vT.x); thru = alb * .35;' });
  add({ name: 'flower', title: 'Flowers', build: flowers(r), count: 5200, span: 96, seed: 5, wind: .10, where: (c) => { c.s = 1 + .9 * c.r; return c.open * ss(.47, .58, c.nz[3]) * ss(.42, .56, c.nz[1]) * ss(18, 7, c.road); }, surface: 'vec3 f = vI.y > .55 ? vec3(.72, .42, .02) : vI.y > .25 ? vec3(.50, .07, .36) : vec3(.72, .70, .64); alb = vT.x > 1.5 ? f * (.8 + .4 * vT.z) : vec3(.05, .09, .025); nW = normalize(mix(nW, vec3(0., 1., 0.), .5)); rough = .6; thru = alb * .7;' });
  return { group, list, update(cx, cz, cam, fwd, tan) { for (const p of list) p.update(cx, cz, cam, fwd, tan); }, density(k) { for (const p of list) p.share = k; } };
}

// ---------- palms ----------
function palm(r, H, lean) {
  const B = new Build(), P = (t) => v3(lean * (t * t * .8 + t * .2), H * t, lean * .18 * Math.sin(t * 3)), S = 9, K = 22; let q = null;
  for (let i = 0; i <= K; i++) { const t = i / K, c = P(t), rad = (.17 - .07 * t + .16 * Math.exp(-t * 22)) * (1 + (i % 2) * .07), nq = []; for (let j = 0; j <= S; j++) { const a = (j / S) * 6.283, n = v3(Math.cos(a), .12, Math.sin(a)).normalize(); nq.push(B.v(c.clone().addScaledVector(v3(n.x, 0, n.z), rad), n, t, -5, j / S)); } if (q) for (let j = 0; j < S; j++) { B.tri(q[j], nq[j], q[j + 1]); B.tri(q[j + 1], nq[j], nq[j + 1]); } q = nq; }
  const top = P(1);
  for (let k = 0; k < 27; k++) { const a = k * 2.39996 + r() * .3, age = k / 27, el = 1.25 - age * 1.95, L = 3.1 + r() * .8, f = v3(Math.cos(a), 0, Math.sin(a)), sd = v3(-f.z, 0, f.x), tw = (r() - .5) * .5, n = 30; const R = (t) => f.clone().multiplyScalar(L * t * Math.cos(el - t * .55) + .1).setY(L * (Math.sin(el) * t - (.62 + age * .35) * t * t)).add(top); let last = null;
    for (let i = 0; i <= n; i++) { const t = i / n, c = R(t), d = R(Math.min(1, t + .02)).sub(R(t - .02)).normalize(), nn = v3().crossVectors(sd, d).normalize(); if (nn.y < 0) nn.negate(); const w = .022 * (1 - t) + .004, e = [B.v(c.clone().addScaledVector(sd, -w), nn, 1 + t, -2, age), B.v(c.clone().addScaledVector(sd, w), nn, 1 + t, -2, age)]; if (last) { B.tri(last[0], last[1], e[0]); B.tri(last[1], e[1], e[0]); } last = e;
      if (i > 2) for (const s of [-1, 1]) { const ll = .78 * Math.sin(Math.min(1, t * 1.25 + .16) * 2.6) * (.85 + r() * .3), droop = .30 + age * .55 + r() * .15, dir = sd.clone().multiplyScalar(s * .80).addScaledVector(d, .55).addScaledVector(UP, .16 - droop + tw * s).normalize(), ns = nn.clone().addScaledVector(sd, s * .35).normalize(), base = c, mid = c.clone().addScaledVector(dir, ll * .5).addScaledVector(UP, .035), tip = c.clone().addScaledVector(dir, ll).addScaledVector(UP, -.10 * ll), W = d.clone().multiplyScalar(.036);
        const A = B.v(base, ns, 1 + t, 0, age), b1 = B.v(mid.clone().add(W), ns, 1 + t, 1, age), b2 = B.v(mid.clone().sub(W), ns, 1 + t, 1, age), T = B.v(tip, ns, 1 + t, 2, age); B.tri(A, b1, b2); B.tri(b2, b1, T); } } }
  for (let k = 0; k < 7; k++) { const a = k * .9, c = top.clone().add(v3(Math.cos(a) * .19, -.20 - (k % 2) * .1, Math.sin(a) * .19)); const ico = new THREE.IcosahedronGeometry(.12, 1), p = ico.attributes.position; for (let i = 0; i < p.count; i += 3) { const id = [0, 1, 2].map((j) => { const x = v3(p.getX(i + j), p.getY(i + j), p.getZ(i + j)); return B.v(x.clone().add(c), x.normalize(), 1, -7, k / 7); }); B.tri(...id); } }
  return B.geo();
}
/** spots: [[x, y, z, turn, size, group 0–6]] */
export function makePalms(spots) {
  const out = new THREE.Group(); out.name = 'Palms';
  const mat = lit(new THREE.MeshStandardMaterial({ side: THREE.DoubleSide }), { key: 'palm', vcommon: true, vpars: `attribute vec3 aT; varying vec3 vT; ${WIND}`,
    vertex: '{ vT = aT; vec2 p = (instanceMatrix * vec4(0., 0., 0., 1.)).xz; float t = min(aT.x, 1.); vec3 w = blow(p, t, .30); if (aT.x > 1.) { float f = aT.x - 1.; w += blow(p + position.xz, f, .75) + vec3(0., 1., 0.) * sin(uTime * 3.1 + position.x * 3. + position.z * 2.) * .045 * f; } transformed += transpose(mat3(instanceMatrix)) * w; }',
    pars: 'varying vec3 vT;', twoSided: true, surface: `if (vT.y < -6.) { alb = mix(vec3(.16, .11, .03), vec3(.07, .10, .02), step(.5, vT.z)); rough = .5; } else if (vT.y < -4.) { float n = texture2D(uNoise, vec2(vT.z * 2., vW.y * .7)).a; alb = vec3(.19, .165, .135) * (.55 + .6 * n) * (.72 + .28 * smoothstep(.0, .3, fract(vW.y * 5.5))); rough = .9; ao = .6 + .4 * smoothstep(1., .9, vT.x); }
      else { float old = smoothstep(.80, .98, vT.z); alb = mix(vec3(.055, .105, .020), vec3(.125, .185, .040), vT.z * .6 + .4 * max(vT.y, 0.) * .5); alb = mix(alb, vec3(.27, .19, .09), old); if (vT.y < -1.) alb = vec3(.16, .19, .06); rough = .38; ao = mix(.45, 1., smoothstep(1., 1.35, vT.x)); thru = alb * vec3(1.3, 1.45, .45) * 1.25; }` });
  const depth = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide });
  const shape = [0, 1, 2].map((v) => palm(rng(90 + v), [6.2, 7.8, 9.4][v], [1.7, 1.0, 2.5][v]));
  for (let c = 0; c < 21; c++) { const v = c % 3, mine = spots.filter(([, , , , , g], i) => i % 3 === v && g === Math.floor(c / 3)); if (!mine.length) continue; const m = new THREE.InstancedMesh(shape[v], mat, mine.length), M = new THREE.Matrix4(); mine.forEach(([x, y, z, a, s], i) => m.setMatrixAt(i, M.makeRotationY(a).scale(v3(s, s, s)).setPosition(x, y, z))); m.castShadow = m.receiveShadow = true; m.customDepthMaterial = depth; m.computeBoundingSphere(); m.name = 'Palms'; out.add(m); }
  return out;
}
