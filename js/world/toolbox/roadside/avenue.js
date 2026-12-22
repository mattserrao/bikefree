// An avenue round the ridden road: the lanes beside it, kerbs, pavements, junctions with the streets that go on, crossings and lane paint.
// [tokyo marquee, 19 Dec 2026] The game's road is 7 m wide, a country lane's: between a city's buildings it left a gap of bare ground.
//
//   "avenue": { "stretches": [{ fromM, toM, "left": hw, "right": hw, "walkL": m, "walkR": m, "beyond": "street" | "stone" | "none" }],   hw: the carriageway's half width on that side
//                 "bank" (a strip of grass from the kerb down or up to the ground beside it: a park's drive, with groundMesh.riseM) [central park]
//                 beyond may also be "lawn" (clipped grass: the ministries' forecourts, the parks) or "gravel" (the palace's raked forecourt) [second pass]
//               "crossings": [m, …], "junctions": [{ atM, "ahead": m, "back": m }], "scramble": m }
//
//   const a = new Avenue(parent, landscape, route, index, cfg, { buildings, low })     a.topAt(s, lat) → y | null · a.profile(s) · a.sites (crossings, for signals) · a.dispose()
//
// Laid at the road's own height (the ground is 0.6 m lower). At a bend the strips meet along the line half way between the two legs: each piece of surface is
// kept only where the road nearest to it is its own, so nothing lies over anything else. Paint is thin quads over it all.
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

export const KIND = { asphalt: 0, walk: 1, kerb: 2, stone: 3, lawn: 4, gravel: 5, steel: 6 }, KERB = .15, ROAD_HALF = 3.5;
const inside = (x, z, pts) => { let c = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [a, b] = pts[i], [d, e] = pts[j]; if ((b > z) !== (e > z) && x < (d - a) * (z - b) / (e - b) + a) c = !c; } return c; };

/** The carriageway and pavements at s, eased over 16 m from one stretch to the next. */
export function avenueProfile(cfg, end) {
  const S = cfg.stretches || [], at = (s) => S.find((q) => s >= q.fromM && s < q.toM) || null, zero = { left: ROAD_HALF, right: ROAD_HALF, walkL: 0, walkR: 0, beyond: 'none' };
  const of = (q) => q ? { left: q.left ?? ROAD_HALF, right: q.right ?? ROAD_HALF, walkL: q.walkL ?? 3, walkR: q.walkR ?? 3, beyond: q.beyond || 'none', beyondL: q.beyondL || q.beyond || 'none', beyondR: q.beyondR || q.beyond || 'none' } : { ...zero, beyondL: 'none', beyondR: 'none' };
  return (s) => { const w = (q) => ((q % end) + end) % end, a = of(at(w(s - 8))), b = of(at(w(s + 8))), c = of(at(w(s))); let t = 0; if (a.left !== b.left || a.right !== b.right || a.walkL !== b.walkL || a.walkR !== b.walkR) { const q = S.flatMap((z) => [z.fromM, z.toM]).find((e) => Math.abs(e - w(s)) < 8) ?? w(s); t = (w(s) - q + 8) / 16; } else t = 1; const m = (k) => a[k] + (b[k] - a[k]) * t; return { ...c, left: m('left'), right: m('right'), walkL: m('walkL'), walkR: m('walkR') }; };
}

/** [central park, second pass] The road's points lie 10 m apart: on a bend its lines kinked at each. A curve through them (Catmull–Rom) for all the avenue lays. */
function smoothFrames(F0, end) {
  const n = Math.max(4, Math.round(end / 10)), st = end / n, K = Array.from({ length: n }, (_, i) => F0(i * st)), loop = Math.hypot(K[0].x - F0(end).x, K[0].z - F0(end).z) < 25, at = (i) => loop ? K[((i % n) + n) % n] : K[Math.max(0, Math.min(n - 1, i))];
  return (s) => { s = Math.max(0, Math.min(end - .01, s)); const i = Math.floor(s / st), t = s / st - i, [a, b, c, d] = [at(i - 1), at(i), at(i + 1), at(i + 2)], q = (k) => .5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t * t * t), v = (k) => (c[k] - a[k]) + 2 * (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t + 3 * (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t * t;
    const fx = v('x'), fz = v('z'), l = Math.hypot(fx, fz) || 1; return { ...F0(s), x: q('x'), z: q('z'), fx: fx / l, fz: fz / l }; };
}

export class Surface {
  constructor() { this.p = []; this.n = []; this.k = []; }
  quad(a, b, c, d, kind, la, lb, lc, ld, up = false) { if (up) { const P = [a, b, c, d], L = [la, lb, lc, ld]; for (const i of [0, 1, 2, 0, 2, 3]) { this.p.push(...P[i]); this.n.push(0, 1, 0); this.k.push(kind, L[i]); } return; } const P = [a, b, c, d], L = [la, lb, lc, ld], ux = c[0] - a[0], uy = c[1] - a[1], uz = c[2] - a[2], vx = d[0] - b[0], vy = d[1] - b[1], vz = d[2] - b[2]; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1, f = ny < 0 && Math.abs(ny) > .3 * l ? -1 : 1; nx *= f / l; ny *= f / l; nz *= f / l; for (const i of f < 0 ? [0, 2, 1, 0, 3, 2] : [0, 1, 2, 0, 2, 3]) { this.p.push(...P[i]); this.n.push(nx, ny, nz); this.k.push(kind, L[i]); } }
  mesh(mat, name) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('aK', new THREE.Float32BufferAttribute(this.k, 2)); g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat); m.name = name; m.receiveShadow = true; m.castShadow = false; m.userData.bake = false; return m; }
}

/** One asphalt for the ridden road and the lanes beside it (the second review: "two different asphalts, with a hard seam"). */
const ASPHALT = `
  vec3 avAsphalt(vec2 w, vec3 base, float fine) { vec3 c = base * (.84 + .2 * vn2(w * .21) + .1 * vn2(w * 1.6)); float g = vn2(w * 26.), st = vn2(w * 61.); c *= 1. + ((g - .5) * .26 + smoothstep(.72, .9, st) * .24 - smoothstep(.28, .1, st) * .16) * fine;
    float patchE = smoothstep(.64, .66, vn2(w * .06 + 31.)); c *= 1. - .14 * patchE; c *= 1. - .1 * smoothstep(.6, .8, vn2(w * vec2(.5, .09) + 7.)); float seam = abs(fract(vn2(w * .035) * 9.) - .5); c *= 1. - .1 * (1. - smoothstep(.0, .012, seam)) * smoothstep(.55, .62, vn2(w * .04 + 11.)); return c; }`;
/** The ridden road takes the avenue's asphalt; its paint stays. */
export function matchRoad(material, cfg) {
  const prev = material.onBeforeCompile, pk = material.customProgramCacheKey.call(material);
  material.onBeforeCompile = (s, r) => { prev?.call(material, s, r); s.fragmentShader = s.fragmentShader.replace('(smoothstep(.2, .02, vMapUv.x) + smoothstep(.8, .98, vMapUv.x) + .35)', '0.');   // (the puddles are the whole street's: street-light.js)
    s.uniforms.uAvA = { value: new THREE.Color(cfg.asphalt || '#5b5f63') };
    s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nuniform vec3 uAvA;\n${HASH_GLSL}\n${ASPHALT}`)
      .replace(anchor('#include <roughnessmap_fragment>'), `{ vec2 w = (vec4(-vViewPosition - viewMatrix[3].xyz, 0.) * viewMatrix).xz; float fine = 1. - smoothstep(.02, .09, fwidth(w.x) + fwidth(w.y)), lm = dot(diffuseColor.rgb, vec3(.3, .6, .1)); vec3 avC = mix(avAsphalt(w, uAvA, fine), vec3(.62, .63, .6), smoothstep(.4, .56, lm)); diffuseColor.rgb = ${s.fragmentShader.includes('float rsSett') ? 'mix(avC, diffuseColor.rgb, rsSett)' : 'avC'}; }\n#include <roughnessmap_fragment>`); };
  material.customProgramCacheKey = () => `${pk}|av-match2`; material.needsUpdate = true;
}
export function surfaceMaterial(cfg) {
  const m = new THREE.MeshStandardMaterial({ roughness: .92, metalness: 0, side: THREE.DoubleSide }), C = (h) => new THREE.Color(h);
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uAv: { value: [C(cfg.asphalt || '#5b5f63'), C(cfg.walk || '#a8a399'), C(cfg.kerb || '#b4b1aa'), C(cfg.stone || '#b3aa9a'), C(cfg.lawn || '#5f7d3c'), C(cfg.gravel || '#b9b0a0')] } });
    s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec2 aK; flat varying float vK; varying float vL; varying vec3 vAw;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvK = aK.x; vL = aK.y; vAw = (modelMatrix * vec4(position, 1.)).xyz;');
    if (cfg.leaves || cfg.upright) s.fragmentShader = s.fragmentShader.replace(anchor('#include <normal_fragment_begin>'), '#include <normal_fragment_begin>\nnormal = normalize(vNormal);');   // (seen from either side a surface keeps its own normal: a kerb's face turned down took the ground's gold light)
    s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nuniform vec3 uAv[6]; flat varying float vK; varying float vL; varying vec3 vAw;\n${HASH_GLSL}\n${ASPHALT}\nfloat avJ(vec2 p, float w) { vec2 q = abs(fract(p) - .5); vec2 e = fwidth(p) + 1e-4; vec2 j = smoothstep(.5 - w - e, .5 - w + e * .2, q); return max(j.x, j.y) * (1. - smoothstep(.25, .7, max(e.x, e.y))); }`)
      .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
      { vec2 w = vAw.xz; float fine = 1. - smoothstep(.02, .09, fwidth(w.x) + fwidth(w.y)); vec3 c;
        if (vK < .5) c = avAsphalt(w, uAv[0], fine);
        else if (vK < 1.5) { vec2 g = mat2(.8, .6, -.6, .8) * w / .4; float id = hw21(floor(g)); c = uAv[1] * (.93 + .12 * id) * (1. - .2 * avJ(g, .02)); c *= .94 + .1 * vn2(w * .5);
          float t = ${cfg.snow ? '0.' : '1.'} * smoothstep(1.05, 1.08, vL) * (1. - smoothstep(1.35, 1.38, vL)); float bump = smoothstep(.36, .2, length(fract(w * 9.) - .5)) * fine; c = mix(c, vec3(.62, .47, .13) * (.82 + .3 * bump), t); }
        else if (vK < 2.5) c = uAv[2] * (.9 + .18 * vn2(w * 3.));
        else if (vK > 5.5) c = vec3(.1, .115, .13);
        else if (vK > 4.5) { float g = vn2(w * 31.), rake = sin((w.x * .8 + w.y * .6) * 21. + 2. * vn2(w * .3)); c = uAv[5] * (.86 + .26 * vn2(w * .5)) * (1. + ((g - .5) * .55 + rake * .06) * fine); }
        else if (vK > 3.5) { float b = vn2(w * 19.), cl = vn2(w * .33), mow = step(.5, fract(dot(w, vec2(.6, .8)) / 3.2)); c = uAv[4] * (.78 + .34 * cl) * (.94 + .12 * mow); c *= 1. + (b - .5) * .7 * fine; c = mix(c, vec3(.36, .3, .12), .22 * smoothstep(.62, .8, vn2(w * .9))); }
        else { vec2 g = w / vec2(1.2, .6); g.x += .5 * mod(floor(g.y), 2.); float id = hw21(floor(g)); c = uAv[3] * (.9 + .16 * id) * (1. - .22 * avJ(g, .012)); c *= .92 + .14 * vn2(w * .2); }
        ${cfg.snow ? `if (vK > .5 && vK < 5.5) { float sn = vn2(w * .21) * .62 + vn2(w * 1.3 + 4.) * .28 + vn2(w * 6.) * .1, tr = smoothstep(.36, .56, sn); c = mix(c * vec3(.6, .62, .68), vec3(.74, .78, .87) * (.93 + .1 * vn2(w * 9.) * fine), mix(tr, 1., max(step(1.5, vK) * step(vK, 2.5) * .7, step(3.5, vK) * step(vK, 4.5))) * ${(+cfg.snow).toFixed(2)}); }` : ''}      // [pittsburgh] trodden snow, the stone showing through it
        ${cfg.leaves ? `{ float lw = vK < .5 ? smoothstep(${(cfg.leafFrom ?? 4).toFixed(1)}, ${(cfg.leafTo ?? 7).toFixed(1)}, vL) * .5 : vK > 3.5 ? .34 : .16, pt = smoothstep(.34, .78, vn2(w * .13 + 3.)) * (.5 + vn2(w * .9)); lw *= pt * (vK > 1.5 && vK < 2.5 ? 0. : 1.) * ${Number(cfg.leaves).toFixed(2)}; vec2 q = w * 8.5, id = floor(q), o = fract(q) - .5; float h = hw21(id), a = h * 43.; o = mat2(cos(a), sin(a), -sin(a), cos(a)) * o; float px = fwidth(q.x) + fwidth(q.y), leaf = (1. - smoothstep(.34, .46, length(o * vec2(1., 1.7)))) * step(h, lw), b = hw21(id + 19.);
          vec3 lc = b < .34 ? vec3(.5, .22, .05) : b < .62 ? vec3(.56, .36, .08) : b < .84 ? vec3(.34, .1, .04) : vec3(.27, .16, .07); c = mix(c, mix(lc * (.8 + .4 * hw21(id + 7.)), vec3(.42, .22, .06), smoothstep(.8, 2.2, px)), mix(leaf, lw * .55, smoothstep(.8, 2.2, px))); }` : ''}
        diffuseColor.rgb = c; }`);
  };
  m.customProgramCacheKey = () => `bf-avenue-4${cfg.snow ? 's' : ''}${cfg.upright ? 'u' : ''}${cfg.leaves ? `l${cfg.leaves}|${cfg.leafFrom}|${cfg.leafTo}` : ''}`; return m;
}

export class Avenue {
  constructor(parent, landscape, route, index, cfg, { buildings = [], low = false } = {}) {
    this.heightAt = (x, z) => landscape.heightAt(x, z); this.group = new THREE.Group(); this.group.name = 'Avenue'; parent.add(this.group); const end = this.end = route.turnS || route.total, F0 = (s) => landscape.frameAt(Math.max(0, Math.min(end - .5, s))), F = cfg.smooth ? smoothFrames(F0, end) : F0;
    const prof = this.profile = avenueProfile(cfg, end), step = low ? 5 : 2.5, N = Math.floor(end / step), fr = []; for (let i = 0; i <= N; i++) { const f = F(i * step); fr.push({ s: i * step, x: f.x, y: f.y, z: f.z, fx: f.fx, fz: f.fz }); }
    // [central park] a lap that closes: the last piece runs on into the first, so kerbs and lanes have no gap at the line
    const loop = Math.hypot(fr[0].x - F(end).x, fr[0].z - F(end).z) < 25; if (loop) { fr.length = N; fr.push({ ...fr[0], s: end }); }
    // headings eased a little, so offsets 10 m out don't jump from one 10 m piece of road to the next
    const soft = fr.map((f, i) => { let x = 0, z = 0; for (let k = -3; k <= 3; k++) { const q = loop ? fr[(i + k + N) % N] : fr[i + k]; if (q) { x += q.fx; z += q.fz; } } const l = Math.hypot(x, z) || 1; return { ...f, fx: x / l, fz: z / l }; }); this.fr = soft; this.step = step;
    const grid = new Map(), G = 30; soft.forEach((f, i) => { const k = `${Math.floor(f.x / G)},${Math.floor(f.z / G)}`; (grid.get(k) || grid.set(k, []).get(k)).push(i); });
    const road = this.road = (x, z) => { let b = null; const a = Math.floor(x / G), c = Math.floor(z / G); for (let i = a - 1; i <= a + 1; i++) for (let j = c - 1; j <= c + 1; j++) for (const k of grid.get(`${i},${j}`) || []) { const f = soft[k], d = (f.x - x) ** 2 + (f.z - z) ** 2; if (!b || d < b.d) b = { d, k }; } if (!b) return null; const f = soft[b.k], dx = x - f.x, dz = z - f.z, al = dx * f.fx + dz * f.fz; return { k: b.k, s: f.s + al, lat: dx * -f.fz + dz * f.fx, d: Math.sqrt(Math.max(0, b.d - Math.min(al * al, step * step))), y: f.y }; };
    const bg = new Map(); for (const b of buildings) for (let i = Math.floor((b.x - b.r) / G); i <= Math.floor((b.x + b.r) / G); i++) for (let j = Math.floor((b.z - b.r) / G); j <= Math.floor((b.z + b.r) / G); j++) { const k = `${i},${j}`; (bg.get(k) || bg.set(k, []).get(k)).push(b); } const built = (x, z) => (bg.get(`${Math.floor(x / G)},${Math.floor(z / G)}`) || []).some((b) => inside(x, z, b.pts));
    const P = (f, lat, y = 0) => [f.x - f.fz * lat, f.y + y, f.z + f.fx * lat], wet = (x, z, y) => !!landscape.isWater?.(x, z, landscape.heightAt(x, z)) || landscape.heightAt(x, z) < y - 1.5;
    // the streets that go straight on at a corner: a rectangle each, from the junction out
    this.stubs = []; for (const j of cfg.junctions || []) for (const [len, from, dir] of [[j.ahead, -(j.r || 16), 1], [j.back, j.r || 16, -1]]) {
      if (!len) continue; const f = F(j.atM + from), p = prof(j.atM + from), x0 = f.x, z0 = f.z, y = f.y, fx = f.fx * dir, fz = f.fz * dir, hl = dir > 0 ? p.left : p.right, hr = dir > 0 ? p.right : p.left; let L = len; for (let a = 26; a < len; a += 4) if ([-hl * .7, 0, hr * .7].some((l) => { const x = x0 + fx * a - fz * l, z = z0 + fz * a + fx * l; return built(x, z) || wet(x, z, y); })) { L = a; break; }
      this.stubs.push({ x: x0, z: z0, y, fx, fz, hl, hr, L, j, dir });
    }
    const inStub = (x, z, pad = 0) => this.stubs.find((q) => { const dx = x - q.x, dz = z - q.z, a = dx * q.fx + dz * q.fz, l = dx * -q.fz + dz * q.fx; return a > 0 && a < q.L && l > -q.hl - pad && l < q.hr + pad; });
    const CH = cfg.chunkM || 200, chunks = new Map(), surf = (s) => { const k = Math.floor(s / CH); return chunks.get(k) || chunks.set(k, new Surface()).get(k); };
    const out = low ? 14 : 22;
    for (let i = 0; i < N; i++) for (const sd of [-1, 1]) {
      const f = soft[i], g = soft[i + 1], a = prof(f.s), b = prof(g.s), ha = sd < 0 ? a.left : a.right, hb = sd < 0 ? b.left : b.right, wa = sd < 0 ? a.walkL : a.walkR, wb = sd < 0 ? b.walkL : b.walkR, by = sd < 0 ? a.beyondL : a.beyondR; if (ha < ROAD_HALF + .3 && hb < ROAD_HALF + .3 && !wa && !wb) continue; const S = surf(f.s);
      const strip = (l0, m0, l1, m1, kind, y0, y1, n = 1, e0 = 0, e1 = 0, Y = null) => { for (let k = 0; k < n; k++) { const t = k / n, u = (k + 1) / n, A = l0 + (l1 - l0) * t, B = m0 + (m1 - m0) * t, C = m0 + (m1 - m0) * u, D = l0 + (l1 - l0) * u, ya = y0 + (y1 - y0) * t, yb = y0 + (y1 - y0) * u;
        const mx = (A + B + C + D) / 4, cx = (f.x + g.x) / 2 - (f.fz + g.fz) / 2 * sd * mx, cz = (f.z + g.z) / 2 + (f.fx + g.fx) / 2 * sd * mx, r = road(cx, cz); if (!r || Math.abs(r.lat) < mx - .9 && Math.abs(r.k - i) > 4) continue; const st = kind !== KIND.asphalt && inStub(cx, cz); if (st) continue;
        S.quad(P(f, sd * A, Y ? Y[0] : ya), P(g, sd * B, Y ? Y[1] : ya), P(g, sd * C, Y ? Y[2] : yb), P(f, sd * D, Y ? Y[3] : yb), kind, A - e0, B - e0, C - e0, D - e0, cfg.leaves && kind === KIND.kerb); } };
      // [pittsburgh, 21 Dec 2026] "rails": a road bridge's side, one running piece: a kerb with snow on it, posts, three steel rails
      if (cfg.rails?.some((q) => f.s >= q.fromM - .1 && f.s < q.toM && (!q.side || (q.side === 'left') === (sd < 0)))) { const V = (l, a, b, kd) => strip(ha + l, hb + l, ha + l, hb + l, kd, 0, 0, 1, 0, 0, [a, a, b, b]);
        V(-.08, -.05, .42, KIND.kerb); strip(ha - .08, hb - .08, ha + .3, hb + .3, KIND.lawn, 0, 0, 1, 0, 0, [.47, .47, .45, .45]); V(-.08, .42, .47, KIND.lawn); V(.3, -1.4, .45, KIND.kerb); for (const y of [.68, .9, 1.14]) V(.1, y, y + .07, KIND.steel);
        const x = P(f, sd * (ha + .1)), t = .055; S.quad([x[0] - f.fx * t, x[1] + .44, x[2] - f.fz * t], [x[0] + f.fx * t, x[1] + .44, x[2] + f.fz * t], [x[0] + f.fx * t, x[1] + 1.24, x[2] + f.fz * t], [x[0] - f.fx * t, x[1] + 1.24, x[2] - f.fz * t], KIND.steel, 0, 0, 0, 0); }
      const top = .1; if (ha > ROAD_HALF + .3) strip(ROAD_HALF - .12, ROAD_HALF - .12, ha, hb, KIND.asphalt, top - .015, top - .03, Math.ceil((ha - ROAD_HALF) / 3));
      if (wa) {
        strip(ha, hb, ha + .02, hb + .02, KIND.kerb, top - .06, top + KERB); strip(ha, hb, ha + .22, hb + .22, KIND.kerb, top + KERB, top + KERB); strip(ha + .22, hb + .22, ha + wa, hb + wb, by !== 'street' ? KIND.stone : KIND.walk, top + KERB, top + KERB + .03, Math.max(1, Math.ceil(wa / 2.5)), ha, hb);
        // [pittsburgh, 21 Dec 2026] "snowbank": what the plough left along the kerb, one running ridge, higher here and lower there
        if (cfg.snowbank && by !== 'stone') { const hh = (s) => cfg.snowbank * (.2 + .16 * Math.sin(s * .21 + sd) + .1 * Math.sin(s * .083 + 2 * sd) + .06 * Math.sin(s * .9)), ww = (s) => .8 + .22 * Math.sin(s * .13 + sd * 2), h0 = Math.max(.03, hh(f.s)), h1 = Math.max(.03, hh(g.s)), w0 = ww(f.s), w1 = ww(g.s), B = [[0, 0], [.3, .8], [.55, 1], [.8, .7], [1, 0]], e = top + KERB + .015;
          for (let k = 0; k < 4; k++) { const [u, y] = B[k], [v, z] = B[k + 1]; strip(ha - .12 + u * w0, hb - .12 + u * w1, ha - .12 + v * w0, hb - .12 + v * w1, KIND.lawn, 0, 0, 1, 0, 0, [e + y * h0 - (k ? 0 : .16), e + y * h1 - (k ? 0 : .16), e + z * h1, e + z * h0]); } }
        if (by === 'bank') { const gy = (q, l) => { const x = q.x - q.fz * sd * l, z = q.z + q.fx * sd * l, r = road(x, z); return r && Math.abs(r.k - i) > 4 && Math.abs(r.lat) < l - .9 ? null : Math.max(-1.6, Math.min(1.6, this.heightAt(x, z) - q.y)); }, bn = low ? 2 : 4, bw = cfg.bankM || 4.4; let y0 = top + KERB + .03, y1 = y0;
          for (let k = 0; k < bn; k++) { const A = ha + wa + bw * k / bn, B = ha + wa + bw * (k + 1) / bn, A1 = hb + wb + bw * k / bn, B1 = hb + wb + bw * (k + 1) / bn, u = (k + 1) / bn, e = u * u * (3 - 2 * u), g0 = gy(f, B), g1 = gy(g, B1); if (g0 == null || g1 == null || inStub(...((v) => [v[0], v[2]])(P(f, sd * B)))) break; const z0 = (top + KERB + .03) * (1 - e) + (g0 + (k === bn - 1 ? -.12 : .05)) * e, z1 = (top + KERB + .03) * (1 - e) + (g1 + (k === bn - 1 ? -.12 : .05)) * e; S.quad(P(f, sd * A, y0), P(g, sd * A1, y1), P(g, sd * B1, z1), P(f, sd * B, z0), KIND.lawn, A - ha, A1 - hb, B1 - hb, B - ha, true); y0 = z0; y1 = z1; } }
        else if (by !== 'none') strip(ha + wa, hb + wb, ha + wa + out, hb + wb + out, by === 'stone' ? KIND.stone : by === 'lawn' ? KIND.lawn : by === 'gravel' ? KIND.gravel : cfg.snow ? KIND.lawn : KIND.asphalt, top + KERB + .03, top + KERB + .02, Math.ceil(out / 4), ha, hb); else strip(ha + wa, hb + wb, ha + wa + .25, hb + wb + .25, KIND.kerb, top + KERB + .03, -1.1);
      }
    }
    for (const q of this.stubs) { const S = surf(q.j.atM), f = { x: q.x, y: q.y, z: q.z, fx: q.fx, fz: q.fz }, A = (a, l, y) => [q.x + q.fx * a - q.fz * l, q.y + y, q.z + q.fz * a + q.fx * l]; for (let a = 0; a < q.L; a += 4) for (let l = -q.hl; l < q.hr; l += 4) { const a1 = Math.min(q.L, a + 4), l1 = Math.min(q.hr, l + 4), [cx, , cz] = A((a + a1) / 2, (l + l1) / 2, 0), r = road(cx, cz); if (r) { const p = prof(r.s), lim = r.lat < 0 ? p.left : p.right; if (Math.abs(r.lat) < lim - 2.2 && Math.abs(r.lat) > 1.2 || Math.abs(r.lat) <= 1.2) continue; } const Y = (a2, l2) => { const c = A(a2, l2, 0), r2 = road(c[0], c[2]); return [c[0], (r2 && r2.d < 60 ? r2.y + (q.y - r2.y) * Math.min(1, Math.max(0, (Math.abs(r2.lat) - 12) / 30)) : q.y) + .07, c[2]]; }; S.quad(Y(a, l), Y(a1, l), Y(a1, l1), Y(a, l1), KIND.asphalt, 0, 0, 0, 0); }
      for (const [h, sg] of [[q.hl, -1], [q.hr, 1]]) for (let a = 0; a < q.L; a += 4) { const a1 = Math.min(q.L, a + 4), [cx, , cz] = A((a + a1) / 2, sg * (h + 1.5), 0), r = road(cx, cz); if (r) { const p = prof(r.s); if (Math.abs(r.lat) < (r.lat < 0 ? p.left + p.walkL : p.right + p.walkR) + .5) continue; } const y = .25; S.quad(A(a, sg * h, .04), A(a1, sg * h, .04), A(a1, sg * h, y), A(a, sg * h, y), KIND.kerb, 0, 0, 0, 0); S.quad(A(a, sg * h, y), A(a1, sg * h, y), A(a1, sg * (h + 5), y), A(a, sg * (h + 5), y), KIND.walk, 0, 0, 5, 5); } }
    // under each corner, a bed of asphalt out to the kerbs: where the strips of the two legs meet, nothing of the old road's edge shows through
    for (const j of cfg.junctions || []) { const c = F(j.atM), S = surf(j.atM), n = 15, w = 2.4, H = new Map(), h = (a, b) => { const k = `${a},${b}`; let v = H.get(k); if (v === undefined) { const x = c.x + a * w, z = c.z + b * w; H.set(k, v = { x, z, r: road(x, z) }); } return v; };
      for (let a = -n; a < n; a++) for (let b = -n; b < n; b++) { const Q = [h(a, b), h(a + 1, b), h(a + 1, b + 1), h(a, b + 1)]; if (Q.some((q) => !q.r) || Q.every((q) => Math.abs(q.r.lat) < 2.4)) continue; if (Q.every((q) => { const p = prof(q.r.s), l = Math.abs(q.r.lat); return l > (q.r.lat < 0 ? p.left : p.right) + .5 && l < 46 && !inStub(q.x, q.z, .4); })) { S.quad(...Q.map((q) => [q.x, q.r.y + .235, q.z]), KIND.walk, 9, 9, 9, 9); continue; } if (Q.some((q) => { const p = prof(q.r.s); return Math.abs(q.r.lat) > (q.r.lat < 0 ? p.left : p.right) + .15 && !inStub(q.x, q.z); })) continue; const P4 = Q.map((q) => [q.x, q.r.y + .055, q.z]); S.quad(...P4, KIND.asphalt, 0, 0, 0, 0); } }
    // lawns laid in a square, a granite edge round each: "lawns": [{ fromM, toM, side, "lat": [from, to] }]
    for (const q of cfg.lawns || []) { const sd = q.side === 'left' ? -1 : 1, S = surf(q.fromM), y = .34, n = Math.max(2, Math.round((q.toM - q.fromM) / 4)), G = (s, l, u = y) => P(soft[Math.min(soft.length - 1, Math.round(s / step))], sd * l, u), [a, b] = q.lat; for (let i = 0; i < n; i++) { const s0 = q.fromM + (q.toM - q.fromM) * i / n, s1 = q.fromM + (q.toM - q.fromM) * (i + 1) / n; S.quad(G(s0, a), G(s1, a), G(s1, b), G(s0, b), KIND.lawn, 0, 0, 0, 0); for (const l of [a, b]) { S.quad(G(s0, l - .2, y + .03), G(s1, l - .2, y + .03), G(s1, l + .2, y + .03), G(s0, l + .2, y + .03), KIND.kerb, 0, 0, 0, 0); for (const o of [-.2, .2]) S.quad(G(s0, l + o, 0), G(s1, l + o, 0), G(s1, l + o, y + .03), G(s0, l + o, y + .03), KIND.kerb, 0, 0, 0, 0); } } for (const s of [q.fromM, q.toM]) S.quad(G(s, a, 0), G(s, b, 0), G(s, b, y + .03), G(s, a, y + .03), KIND.kerb, 0, 0, 0, 0); }
    // the far shore of a water beside the road, where the mapped land behind lies lower than the water: a grass bank with a path's flat top ("banks": [{ fromM, toM, side, from (m out, over the water), y (the water's) }])
    this.shores = []; for (const q of cfg.banks || []) { const sd = q.side === 'left' ? -1 : 1, st = 10, E = []; for (let m = q.fromM; m <= q.toM; m += st) { const f = soft[Math.min(soft.length - 1, Math.round(m / step))]; let e = q.from; for (; e < (q.most || 210); e += 4) { const [a, b] = [0, 4].map((d) => { const [x, , z] = P(f, sd * (e + d)); return !landscape.isWater?.(x, z, landscape.heightAt(x, z)); }); if (a && b) break; } E.push({ m, f, e }); }
      const lat = E.map((_, i) => { let t = 0, n = 0; for (let k = -3; k <= 3; k++) if (E[i + k]) { t += E[i + k].e; n++; } return t / n; }), L = [[-5, -.9], [0, .35], [2.5, 1.1], [12, 1.3], [17, -.4], [24, -7]], at = (i, d, y) => { const p = P(E[i].f, sd * (lat[i] + d)); return [p[0], q.y + y, p[2]]; }; this.shores.push({ ...q, sd, pts: E.map((v, i) => ({ m: v.m, p: at(i, 5, 1.15), w: at(i, -2, 0) })) });
      for (let i = 0; i + 1 < E.length; i++) { if (Math.abs(lat[i + 1] - lat[i]) > 22) continue; const S = surf(E[i].m); for (let k = 0; k + 1 < L.length; k++) S.quad(at(i, ...L[k]), at(i + 1, ...L[k]), at(i + 1, ...L[k + 1]), at(i, ...L[k + 1]), KIND.lawn, 0, 0, 0, 0); } }
    this.surface = surfaceMaterial(cfg); for (const [k, S] of chunks) if (S.p.length) this.group.add(S.mesh(this.surface, `Avenue ${k * CH} m`));
    this._paint(cfg, F, P, soft, road, inStub, low);
  }

  /** Lane lines, edge lines, stop lines, zebra crossings, the diamonds before them. */
  _paint(cfg, F, P, soft, road, inStub, low) {
    const v = [], sites = this.sites = [], Y = .135, prof = this.profile, put = (a, b, c, d) => ((c[2] - a[2]) * (b[0] - a[0]) - (c[0] - a[0]) * (b[2] - a[2]) < 0 ? v.push(...a, ...b, ...c, ...a, ...c, ...d) : v.push(...a, ...c, ...b, ...a, ...d, ...c)), near = (s) => (cfg.junctions || []).some((j) => Math.abs(s - j.atM) < (j.r || 16) + 12), cross = [...(cfg.crossings || []), ...(cfg.junctions || []).flatMap((j) => [j.atM - (j.r || 16) - 8, j.atM + (j.r || 16) + 8])].sort((a, b) => a - b), atCross = (s) => cross.some((c) => Math.abs(c - s) < 7.5);
    const bar = (s0, s1, l0, l1, y = Math.min(Math.abs(l0), Math.abs(l1)) > ROAD_HALF - .2 ? .091 : Y) => {   // (beside the ridden road the paint lies a few millimetres up: higher, the contact shading put a row of dark specks along it)
      const f = F(s0), g = F(s1), p = this.fr[Math.min(this.fr.length - 1, Math.round(s0 / this.step))], q = this.fr[Math.min(this.fr.length - 1, Math.round(s1 / this.step))], a = { ...f, fx: p.fx, fz: p.fz }, b = { ...g, fx: q.fx, fz: q.fz }; put(P(a, l0, y), P(b, l0, y), P(b, l1, y), P(a, l1, y)); };
    if (cfg.paint === 'park') this._parkPaint(cfg, bar, put, F, P, prof, atCross, Y, low);
    else for (let s = 2; s < this.end - 6; s += 10) { if (near(s + 2) || atCross(s + 2)) continue; const p = prof(s + 2); for (const [h, sg] of [[p.left, -1], [p.right, 1]]) { if (h < 6.2) continue; bar(s, s + 5, sg * ROAD_HALF - .075, sg * ROAD_HALF + .075); if (h > 10) bar(s, s + 5, sg * 6.9 - .075, sg * 6.9 + .075); } }
    for (let s = 0; s < this.end - 5; s += 5) { if (near(s + 2) || atCross(s + 2)) continue; const p = prof(s), q = prof(s + 5); for (const [h, g, sg] of [[p.left, q.left, -1], [p.right, q.right, 1]]) if (h > 6.2) bar(s, s + 5, sg * (h - .5) - .07, sg * (h - .5) + .07); }
    for (const c of cross) { if (c < 4 || c > this.end - 4) continue; const p = prof(c); sites.push({ s: c, left: p.left, right: p.right }); for (let l = -p.left + .5; l < p.right - .4; l += .95) bar(c - 2, c + 2, l, l + .48); for (const d of [-4.2, 3.9]) bar(c + d, c + d + .4, -p.left + .4, p.right - .4); if (!low && p.right > 6 && !near(c - 22) && !near(c + 18)) for (const l of [-5.2, 5.2]) for (const d of l < 0 ? [18] : [-22]) { const f = F(c + d), D = (a, b) => [f.x + f.fx * a - f.fz * (l + b), f.y + Y, f.z + f.fz * a + f.fx * (l + b)]; for (const [A, B, C2, E] of [[[-2, 0], [0, .75], [0, .5], [-1.4, 0]], [[0, .75], [2, 0], [1.4, 0], [0, .5]], [[2, 0], [0, -.75], [0, -.5], [1.4, 0]], [[0, -.75], [-2, 0], [-1.4, 0], [0, -.5]]]) put(D(...A), D(...B), D(...C2), D(...E)); } }
    // across the streets that go on, and the scramble's two diagonals
    for (const q of this.stubs) { const A = (a, l) => { const x = q.x + q.fx * a - q.fz * l, z = q.z + q.fz * a + q.fx * l, r = road(x, z); return [x, (r && r.d < 60 ? r.y + (q.y - r.y) * Math.min(1, Math.max(0, (Math.abs(r.lat) - 12) / 30)) : q.y) + Y, z]; }, at = (q.j.r || 16) + Math.max(q.hl, q.hr) + 8; if (at + 3 < q.L) for (let l = -q.hl + .5; l < q.hr - .4; l += .95) put(A(at, l), A(at + 4, l), A(at + 4, l + .48), A(at, l + .48)); if (at + 12 < q.L) for (let a = at + 9; a < q.L - 5; a += 10) put(A(a, -.08), A(a + 5, -.08), A(a + 5, .08), A(a, .08)); }
    if (cfg.scramble) { const a = this.stubs.filter((q) => q.j.atM === cfg.scramble); if (a.length === 2) { const [p, q] = a, o = p.j.r || 16, f = { x: p.x + p.fx * (o + 1), z: p.z + p.fz * (o + 1) }, y = 0; for (const sg of [-1, 1]) { const dx = p.fx - p.fz * sg, dz = p.fz + p.fx * sg, l = Math.hypot(dx, dz), ux = dx / l, uz = dz / l; for (let t = -13; t < 13; t += .95) { const X = (a1, b) => { const x = f.x + ux * a1 - uz * b, z = f.z + uz * a1 + ux * b; return [x, (road(x, z)?.y ?? p.y) + Y, z]; }; put(X(t, -2.2), X(t + .48, -2.2), X(t + .48, 2.2), X(t, 2.2)); } } } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); const n = new Float32Array(v.length); for (let i = 1; i < n.length; i += 3) n[i] = 1; g.setAttribute('normal', new THREE.BufferAttribute(n, 3)); g.computeBoundingSphere();
    this.paint = new THREE.MeshStandardMaterial({ color: '#cfd0cc', roughness: .8, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -8 }); const m = new THREE.Mesh(g, this.paint); m.name = 'Avenue paint'; m.receiveShadow = true; m.userData.bake = false; m.renderOrder = 4; this.group.add(m);
  }

  /** [central park, 19 Dec 2026] The car-free Park Drive: an unbroken line between the runners' lane (the inside of the loop: left) and the two bike lanes, edge lines, and in the lanes by
   *  turns a bicycle and a runner with an arrow the way the loop goes. Plain strokes, invented for the game. */
  _parkPaint(cfg, bar, put, F, P, prof, atCross, Y, low) {
    const run = cfg.runLine ?? -ROAD_HALF;
    for (let s = 0; s < this.end - 5; s += 5) { if (atCross(s + 2)) continue; const p = prof(s), y = .091; bar(s, s + 5, run - .09, run + .09); if (s % 10 === 0) bar(s, s + 3.6, -.06, .06); bar(s, s + 5, -(p.left - .35) - .05, -(p.left - .35) + .05, y); bar(s, s + 5, p.right - .35 - .05, p.right - .35 + .05, y); }
    const mark = (s, l, polys) => { const f = F(s), D = ([a, b]) => [f.x + f.fx * a - f.fz * (l + b), f.y + Y, f.z + f.fz * a + f.fx * (l + b)]; for (const q of polys) put(...q.map(D)); };
    const seg = (a, b, w) => { const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l * w / 2, ny = dx / l * w / 2; return [[a[0] + nx, a[1] + ny], [b[0] + nx, b[1] + ny], [b[0] - nx, b[1] - ny], [a[0] - nx, a[1] - ny]]; };
    const ring = (c, r, w, n = 12) => Array.from({ length: n }, (_, i) => { const A = i / n * 6.2832, B = (i + 1) / n * 6.2832, q = (t, k) => [c[0] + Math.sin(t) * k * 1.9, c[1] + Math.cos(t) * k]; return [q(A, r), q(B, r), q(B, r - w), q(A, r - w)]; });
    const arrow = [[[2.1, -.06], [3.6, -.06], [3.6, .06], [2.1, .06]], [[3.5, -.34], [4.4, 0], [4.4, 0], [3.5, .34]]];
    // (u along the road, stretched 1.9 times, as road paint is)
    const bike = [...ring([0, -.42], .3, .07), ...ring([0, .42], .3, .07), seg([0, -.42], [.75, -.16], .07), seg([.75, -.16], [.75, .26], .07), seg([0, .02], [.75, .26], .07), seg([0, .02], [.75, -.16], .07), seg([0, .42], [1.05, .24], .07), seg([1.05, .12], [1.05, .34], .07), seg([0, -.42], [0, .02], .07), seg([.92, -.26], [.92, -.06], .08), ...arrow];
    const man = [...ring([1.75, .04], .15, .15, 8), seg([1.4, .02], [.55, -.06], .2), seg([.55, -.06], [.1, .2], .12), seg([.1, .2], [-.5, .14], .1), seg([.55, -.06], [.05, -.22], .12), seg([.05, -.22], [-.1, -.52], .1), seg([1.3, .04], [.95, .28], .08), seg([.95, .28], [1.25, .44], .08), seg([1.3, 0], [.95, -.26], .08), seg([.95, -.26], [.65, -.4], .08), ...arrow];
    for (let s = 40, n = 0; s < this.end - 20; s += low ? 120 : 60, n++) if (!atCross(s)) { if (n % 2) mark(s, 1.75, bike); else { const p = prof(s); mark(s, (run - p.left) / 2, man); } }
  }

  /** The surface's height at s, lat (m right of the centre), or null where the avenue has none. */
  topAt(s, lat) { const p = this.profile(s), h = lat < 0 ? p.left : p.right, w = lat < 0 ? p.walkL : p.walkR, l = Math.abs(lat), by = lat < 0 ? p.beyondL : p.beyondR, f = this.fr[Math.max(0, Math.min(this.fr.length - 1, Math.round(s / this.step)))]; if (l < h) return f.y + .08; if (by === 'bank' && w && l > h + w) return this.bankAt(f.x - f.fz * lat, f.z + f.fx * lat); return l < h + w + (by !== 'none' ? 18 : 0) && w ? f.y + .1 + KERB + .02 : null; }
  /** [central park] the height of the kerb's grass bank at (x, z) ("bank"), the kerb's inside it; null past it. `lat`: how far from the kerb. */
  bankAt(x, z, w = 4.6) { const r = this.road(x, z); if (!r || r.d > 45) return null; const p = this.profile(r.s), h = r.lat < 0 ? p.left + p.walkL : p.right + p.walkR, l = Math.abs(r.lat) - h; if (l > w) return null; const top = r.y + .1 + KERB + .03; if (l <= 0) return top; const u = l / w, e = u * u * (3 - 2 * u); return top * (1 - e) + (Math.max(r.y - 1.6, Math.min(r.y + 1.6, this.heightAt(x, z))) + .05) * e; }
  /** Is (x, z) on the avenue? → its height, or null (for what stands on the ground there) */
  groundAt(x, z) { const r = this.road(x, z), p = r && this.profile(r.s); if (p && (r.lat < 0 ? p.beyondL : p.beyondR) === 'bank' && Math.abs(r.lat) > (r.lat < 0 ? p.left + p.walkL : p.right + p.walkR)) return this.bankAt(x, z); return r && r.d < 45 ? this.topAt(r.s, r.lat) : null; }
  dispose() { this.group.traverse((o) => o.isMesh && o.geometry.dispose()); this.group.parent?.remove(this.group); this.surface.dispose(); this.paint.dispose(); }
}
