// Snow cut through by the blowers: one unbroken wall along each side of a mountain road, from rags in the grass to over a rider's head. [glockner treatment, 24 Dec 2026]
// Scene field: mountainRoad.snowWalls: { fromM, stepM (10), left: [height in dm at each step], right: […], latL / latR ([dm from the road's middle], or one number latM, 4.7), backM (12: how far the snow runs out behind), ragsToM (0: up to here low snow lies in rags, with gaps), seed, crisp ([stelvio treatment] its foot goes straight down into the ground: a clean line along uneven gravel) }.
// The cut face shows the winter's layers, the step each pass of the blower left, a lip that leans over the road, meltwater and grit at its foot; behind the lip the snow lies on the ground to a ragged edge.
// Off unless a scene asks. One mesh each 180 m, both sides; it casts a shadow.
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';
import { anchor } from '../core/shader-patch.js';

const ez = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const h1 = (n) => { let q = Math.imul(n | 0, 374761393) ^ 0x5bd1e995; q = Math.imul(q ^ (q >>> 13), 1274126177); return ((q ^ (q >>> 16)) >>> 0) / 4294967295; };
/** smooth noise along one line, 0–1        pure */
export const n1 = (x, k = 0) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return h1(i + k * 7919) * (1 - u) + h1(i + 1 + k * 7919) * u; };
/** a list of decimetres read between its steps, in metres        pure */
export const listAt = (list, from, step, s) => { const g = (s - from) / step; if (!list || g < 0 || g > list.length - 1) return 0; const i = Math.min(list.length - 2, Math.floor(g)), f = g - i, u = f * f * (3 - 2 * f); return ((list[i] || 0) * (1 - u) + (list[i + 1] || 0) * u) / 10; };
const FACE = 8, BACK = 6, FLOOR = 4, ROWS = FLOOR + 3 + FACE + 2 + BACK;      // the snow between the road and a wall that stands back, the foot, the cut, the lip, the back
const CUT = 180, PASS = 1.55;      // how much a blower takes in one pass

/**
 * One cross-section: [how far from the wall's foot, height over the road, how much of a cut face it is] for each row but the back's.   pure
 * h: the wall's height; k: 0 a heap, 1 a cut wall
 */
export function section(h, s, seed, crisp = false) {
  const k = ez(.7, 1.7, h), out = [crisp ? [-.29, -.75, 1] : [-.52, -.20, 1], [-.26, Math.min(.03, h * .1), 1], [-.03, Math.min(.22, h * .3), 1]], heap = (v) => (1 - k) * Math.sqrt(v) * h * 1.35;
  for (let j = 1; j <= FACE; j++) {
    const v = j / FACE, y = Math.min(.22, h * .3) + (h - Math.min(.22, h * .3)) * v, pass = Math.floor(y / PASS + .12), ledge = pass * .07, wave = (n1(s / 7 + y * .22, seed) - .5) * .42 + (n1(s / 2.3 - y * .5, seed + 3) - .5) * .13;
    const melt = .09 * Math.sin(y * 5.1 + n1(s / 11, seed + 5) * 5) + .05 * Math.sin(y * 11.7 + n1(s / 5, seed + 6) * 4); out.push([heap(v) + k * ((ledge + wave * Math.min(1, v * 2 + .25) + melt * .8) * Math.min(1, h / 2.5) - .10 * h * v * v * .35), y, 1]);
  }
  const top = out[out.length - 1][0], lip = k * Math.min(.34, h * .09) * (.35 + n1(s / 5.5, seed + 9)); out[out.length - 1][0] -= lip * .55;
  out.push([top - lip + .10, h + .13 * k + .03, .55], [top + .55, h + .24 * k + .04, .08]); return out;
}

/** road: { F(s), L: { heightAt } }; clear(x, z, s): metres to any other leg of the road there */
export function snowWalls(road, cfg, end, clear = () => 99) {
  const o = { fromM: 0, stepM: 10, left: [], right: [], latM: 4.7, backM: 12, ragsToM: 0, seed: 5, ...cfg }, L = road.L, last = Math.min(end, o.fromM + o.stepM * (Math.max(o.left.length, o.right.length) - 1)), meshes = [], mat = snowCut(), D = 1;
  const wall = (s, sd) => listAt(sd < 0 ? o.left : o.right, o.fromM, o.stepM, s), foot = (s, sd) => { const q = sd < 0 ? o.latL : o.latR; return q ? listAt(q, o.fromM, o.stepM, s) || o.latM : o.latM; };
  // (the road's own frames turn in steps at its points: the wall goes by the way between two metres before and after)
  const way = (s) => { const p = road.F(s), a = road.F(s - 3.5), b = road.F(s + 3.5), x = b.x - a.x, z = b.z - a.z, d = Math.hypot(x, z) || 1; return { x: p.x, y: p.y, z: p.z, fx: x / d, fz: z / d }; };
  // how much room there is on each side, metre by metre: on the inside of a bend and between two legs of the road, no further than halfway to the next leg; smoothed, so the snow swells and sinks and never steps
  const room = {}; for (const sd of [-1, 1]) {
    const N = Math.ceil(last - o.fromM) + 1, raw = new Float32Array(N); for (let i = 0; i < N; i++) { const s = o.fromM + i, l0 = foot(s, sd); if (wall(s, sd) < .1) { raw[i] = o.backM; continue; } const p = way(s); let l = l0 + .5; for (; l < l0 + o.backM + .6; l += .5) if (clear(p.x - p.fz * l * sd, p.z + p.fx * l * sd, s) < Math.max(6.2, l - .4)) break; raw[i] = Math.max(0, l - l0 - 1.1); }
    const low = raw.map((_, i) => { let v = 1e9; for (let k = -5; k <= 5; k++) v = Math.min(v, raw[Math.max(0, Math.min(N - 1, i + k))]); return v; }); room[sd] = low.map((_, i) => { let v = 0, w = 0; for (let k = -7; k <= 7; k++) { const q = 8 - Math.abs(k); v += low[Math.max(0, Math.min(N - 1, i + k))] * q; w += q; } return v / w; });
  }
  const roomAt = (s, sd) => { const g = Math.max(0, Math.min(room[sd].length - 1.001, s - o.fromM)), i = Math.floor(g); return room[sd][i] * (1 - g + i) + room[sd][i + 1] * (g - i); };
  for (let c = o.fromM; c < last; c += CUT) {
    const P = [], S = [], I = [], IN = [], to = Math.min(last, c + CUT), n = Math.max(1, Math.round((to - c) / D));
    for (const sd of [-1, 1]) { let was = false; for (let i = -1; i <= n + 1; i++) {
      const s = c + (to - c) * i / n, seed = o.seed + (sd > 0 ? 40 : 0), p = way(s), rm = roomAt(s, sd), full = wall(s, sd), raw = Math.min(full * (s < o.ragsToM ? 1 - (1 - ez(.30, .70, n1(s / 19, seed + 31))) * (1 - ez(.6, 1.1, full)) : 1), rm * .72), on = raw > .12, out = (l) => [p.x - p.fz * l * sd, p.z + p.fx * l * sd], l0 = foot(s, sd) + .9 * (1 - ez(.1, .7, raw));
      let h = raw * (.90 + .22 * n1(s / 13, seed + 1) - .06 + .10 * (n1(s / 3.1, seed + 2) - .5)); const q = P.length / 3, g0 = L.heightAt(...out(l0 + 1.3)) - p.y; h = Math.max(h, h + (Math.min(h + 2.2, g0 + .5) - h) * ez(.3, 1.4, raw));
      const w0 = Math.min(o.backM, Math.max(2.2, 3.4 + h * 1.4, (h - g0) * 1.25)) * (.78 + .44 * n1(s / 4.2, seed + 12)) * (.30 + .70 * ez(.1, .8, raw)); const w = Math.min(w0, Math.max(.4, rm)); h = Math.min(h, w * .85 + .15); const X = section(h, s, seed, o.crisp);
      const put = (l, y, f) => { const [x, z] = out(l); P.push(x, y, z); S.push(y - p.y, s, f, h); };
      // a wall that stands back from the road has snow before it, on the ground
      const e0 = 4.45, e1 = l0 + X[0][0], deep = ez(.4, 1.6, e1 - e0); for (let j = 0; j < FLOOR; j++) { const l = e0 + (e1 - e0) * j / FLOOR, g = L.heightAt(...out(deep > 0 ? l : e1)) - p.y; if (deep > 0) put(l, p.y + g + (j ? .10 + .07 * n1(s / 2.7 + j * 5, seed + 23) : -.22) - (1 - deep) * .5 - (on ? 0 : .8), 0); else put(e1, p.y + X[0][1] - (on ? 0 : .8), 1); }
      for (const [d, y, f] of X) put(l0 + d, p.y + y - (on ? 0 : .8), f);
      const d0 = X[X.length - 1][0], crown = X[X.length - 1][1];
      for (let j = 1; j <= BACK; j++) { const u = j / BACK, d = d0 + (w - .2) * u ** 1.25, g = L.heightAt(...out(l0 + d)) - p.y, thick = (crown - g0) * (1 - ez(0, 1, u)) + .34 * (1 - u) + (n1(s / 3.7 + j * 9, seed + 20) - .5) * .30 * Math.sin(u * Math.PI); put(l0 + d, p.y + (j === BACK ? Math.min(g, crown + w * .5) - .55 : Math.min(Math.max(g + .04, g + thick), crown + .25 + (d - d0) * .5)) - (on ? 0 : .8), 0); }
      if (i > -1 && (on || was)) for (let j = 0; j < ROWS - 1; j++) { const e = q - ROWS + j, f = q + j; if (sd > 0) I.push(e, e + 1, f, e + 1, f + 1, f); else I.push(e, f, e + 1, e + 1, f, f + 1); IN.push(i > 0 && i <= n, i > 0 && i <= n); } was = on;
    } }
    if (!I.length) continue; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aSnow', new THREE.Float32BufferAttribute(S, 4)); g.setIndex(I); g.computeVertexNormals(); g.setIndex(I.filter((_, i) => IN[(i / 3) | 0])); g.computeBoundingSphere();
    const m = new THREE.Mesh(g, mat); m.name = 'Cut snow'; m.receiveShadow = m.castShadow = true; m.userData.engS = 1; m.userData.reachM = 900; m.boundingSphere = g.boundingSphere; meshes.push(m);
  }
  return { meshes, material: mat, geometries: meshes.map((m) => m.geometry) };
}

/** Old snow, cut: layers a hand to a yard thick, thin lines of dust between them, blue where the cut is deep, grit and water at the foot. */
export function snowCut() {
  const m = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: .86, shadowSide: THREE.DoubleSide });      // (one skin: from its back alone the light came through along the foot)
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec4 aSnow; varying vec4 vSnow;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvSnow = aSnow;');
    sh.fragmentShader = sh.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying vec4 vSnow; float snB = 0.;\n${HASH_GLSL}`)
      .replace(anchor('#include <color_fragment>'), /* glsl */`#include <color_fragment>
      { float y = vSnow.x, s = vSnow.y, f = smoothstep(.25, .8, vSnow.z), far = length(vViewPosition), near = 1. - smoothstep(18., 70., far); vec2 q = vec2(s, y);
        float lay = y + .34 * (vn2(vec2(s / 14., 2.)) - .5) + .10 * (vn2(vec2(s / 2.7, 9.)) - .5) * near, big = vn2(q / vec2(9., 2.2)), fine = vn2(q * vec2(3.1, 5.3)), dust = 0., band = 0.;
        for (int i = 0; i < 2; i++) { float T = i == 0 ? .83 : .47, id = floor(lay / T), r = hw21(vec2(id, 3. + float(i))), d = lay - (id + .25 + .5 * r) * T; float wd = i == 0 ? .034 : .018; wd = max(wd, far * .0011); dust += exp(-d * d / (wd * wd)) * smoothstep(.30, .95, hw21(vec2(id, 11. + float(i)))) * (i == 0 ? 1. : .55) * (.45 + .8 * vn2(vec2(s * .55, id))) * (wd < .05 ? 1. : .05 / wd); if (i == 0) band = r - .5; }
        float pass = fract(y / 1.55 + .12), step_ = smoothstep(0., .10, pass) * exp(-pass * 7.) * 1.7 * smoothstep(1.4, 1.9, y), run = smoothstep(.55, .95, vn2(vec2(s * 2.3, y * .16 + 4.))) * smoothstep(3.2, .3, y), grit = smoothstep(1.0, .0, y + (vn2(vec2(s * .9, 1.)) - .5) * .9) * (.45 + .8 * vn2(q * vec2(5.3, 9.1)));
        vec3 cut = mix(vec3(.490, .555, .635), vec3(.365, .465, .600), smoothstep(.3, 4.2, vSnow.w - y) * .80) * (1. + band * .26 + (big - .5) * .20); cut = mix(cut, vec3(.235, .205, .175), min(.8, dust * .72)); cut *= 1. - step_ * .26; cut = mix(cut, vec3(.225, .205, .185), min(.74, run * .20 + grit * .74)); cut *= .94 + .12 * mix(.5, fine, near);
        vec3 top = vec3(.640, .690, .760) * (.95 + .10 * vn2(vec2(s, y * 3.) / 3.7)); diffuseColor.rgb = mix(top, cut, f);
        snB = f * ((vn2(q * vec2(1.3, 3.1)) - .5) * .10 + (fine - .5) * .035 + (vn2(q * vec2(9., 14.)) - .5) * .012 * near - dust * .022 - step_ * .05); }`)
      .replace(anchor('#include <normal_fragment_maps>'), /* glsl */`#include <normal_fragment_maps>
      { vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition); vec3 r1 = cross(py, normal), r2 = cross(normal, px); float det = dot(px, r1); vec3 gr = sign(det) * (dFdx(snB) * r1 + dFdy(snB) * r2); float fade = 1. - smoothstep(30., 110., length(vViewPosition)); if (abs(det) > 1e-9) normal = normalize(abs(det) * normal - gr * fade); }`);
  };
  m.customProgramCacheKey = () => 'snow-cut'; return m;
}

/** how far (x, z) is from any part of the road more than `skip` metres on or back: cells of 16 m        pure once built */
export function otherLegs(road, from, to, skip = 13) {
  const C = 22, map = new Map(), key = (i, j) => i * 100003 + j; for (let s = Math.max(0, from - 200); s <= to + 200; s += 4) { const p = road.F(s), k = key(Math.floor(p.x / C), Math.floor(p.z / C)); (map.get(k) || map.set(k, []).get(k)).push(p.x, p.z, s); }
  return (x, z, s) => { let d = 99; const i = Math.floor(x / C), j = Math.floor(z / C); for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const q = map.get(key(i + a, j + b)); if (q) for (let n = 0; n < q.length; n += 3) if (Math.abs(q[n + 2] - s) > skip) d = Math.min(d, Math.hypot(q[n] - x, q[n + 1] - z)); } return d; };
}
