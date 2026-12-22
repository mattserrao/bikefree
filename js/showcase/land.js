// The showcase's land: the packed grids, the ground drawn as nested rings round the camera (finest near, one draw each, no
// tiles and no popping: each ring melts into the next), and the road laid on it.
import * as THREE from '../../vendor/three.js';
import { G, lit, SURF, HALF } from './lit.js';
import { LINE, roadAt, ROAD_W } from './course.js';

const N = 2048, at = (f) => new URL(`./data/${f}`, import.meta.url);
async function grid(name, n, lo, hi) {
  const res = await fetch(at(`${name}.bin`)); if (!res.ok) throw new Error(`${name}: ${res.status}`);
  const b = new Uint8Array(await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), out = new Float32Array(n * n), k = (hi - lo) / 65535, m = n * n;
  let first = 0;
  for (let j = 0; j < n; j++) { let v = 0; for (let i = 0; i < n; i++) { const q = j * n + i, d = (b[q] << 8) | b[q + m]; if (i === 0) { first = (first + d) & 65535; v = first; } else v = (v + d) & 65535; out[q] = lo + v * k; } }
  return out;
}
export async function grey(name, w, h) {                                           // a grey picture's bytes
  const bmp = await createImageBitmap(await (await fetch(at(name))).blob(), { colorSpaceConversion: 'none' }), c = new OffscreenCanvas(w, h), x = c.getContext('2d', { willReadFrequently: true });
  x.drawImage(bmp, 0, 0); bmp.close(); return x.getImageData(0, 0, w, h).data;
}
const tex = (data, n, m, format, type, o = {}) => { const t = new THREE.DataTexture(data, n, m, format, type); Object.assign(t, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, ...o }); t.needsUpdate = true; return t; };

export async function loadLand() {
  const [h, shore, L, C] = await Promise.all([grid('height', N, -50, 610), grid('shore', 512, -300, 300), grey('light.webp', N, N * 4), grey('clouds.webp', 4096, 3072)]);
  const light = new Uint8Array(N * N * 4); for (let c = 0; c < 4; c++) for (let i = 0, o = c * N * N * 4; i < N * N; i++) light[i * 4 + c] = L[o + i * 4];
  const cl = new Uint8Array(4096 * 1024 * 4); for (let c = 0; c < 3; c++) for (let i = 0, o = c * 4096 * 1024 * 4; i < 4096 * 1024; i++) cl[i * 4 + c] = C[o + i * 4];
  const F = THREE.DataUtils.toHalfFloat, slope = new Uint16Array(N * N * 2), sh = new Uint16Array(512 * 512);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const q = j * N + i; slope[q * 2] = F((h[q + (i < N - 1 ? 1 : 0)] - h[q - (i ? 1 : 0)]) / 4); slope[q * 2 + 1] = F((h[q + (j < N - 1 ? N : 0)] - h[q - (j ? N : 0)]) / 4); }
  for (let i = 0; i < sh.length; i++) sh[i] = F(shore[i]);
  const mip = { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, anisotropy: 8 };
  G.uHeight.value = tex(h, N, N, THREE.RedFormat, THREE.FloatType, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  G.uSlope.value = tex(slope, N, N, THREE.RGFormat, THREE.HalfFloatType, mip);
  G.uLight.value = tex(light, N, N, THREE.RGBAFormat, THREE.UnsignedByteType, mip);
  G.uShore.value = tex(sh, 512, 512, THREE.RedFormat, THREE.HalfFloatType);
  G.uClouds.value = tex(cl, 4096, 1024, THREE.RGBAFormat, THREE.UnsignedByteType, { ...mip, wrapS: THREE.RepeatWrapping });
  const cub = (t) => [.5 * (-t + 2 * t * t - t ** 3), .5 * (2 - 5 * t * t + 3 * t ** 3), .5 * (t + 4 * t * t - 3 * t ** 3), .5 * (-t * t + t ** 3)];
  const heightAt = (x, z) => { const gx = (x + HALF) / 2, gz = (z + HALF) / 2, i = Math.floor(gx), j = Math.floor(gz), a = cub(gx - i), b = cub(gz - j); let r = 0;
    for (let m = 0; m < 4; m++) for (let k = 0; k < 4; k++) r += a[k] * b[m] * h[Math.max(0, Math.min(N - 1, j + m - 1)) * N + Math.max(0, Math.min(N - 1, i + k - 1))]; return r; };
  const cellOf = (x, z, n, s) => Math.max(0, Math.min(n - 1, Math.floor((z + HALF) / s))) * n + Math.max(0, Math.min(n - 1, Math.floor((x + HALF) / s)));
  const linAt = (x, z) => { const gx = (x + HALF) / 2, gz = (z + HALF) / 2, i = Math.max(0, Math.min(N - 2, Math.floor(gx))), j = Math.max(0, Math.min(N - 2, Math.floor(gz))), u = gx - i, v = gz - j, q = j * N + i; return (h[q] * (1 - u) + h[q + 1] * u) * (1 - v) + (h[q + N] * (1 - u) + h[q + N + 1] * u) * v; };
  /** Another look's sun and clouds (looks.js): their bytes swapped in. */
  const relight = async (key) => { const [a, b] = key === 'morning' ? [L, C] : await Promise.all([grey(`sun-${key}.webp`, N, N), grey(`clouds-${key}.webp`, 4096, 3072)]); for (let i = 0; i < N * N; i++) light[i * 4] = a[i * 4]; for (let c = 0; c < 3; c++) for (let i = 0, o = c * 4096 * 1024 * 4; i < 4096 * 1024; i++) cl[i * 4 + c] = b[o + i * 4]; G.uLight.value.needsUpdate = true; G.uClouds.value.needsUpdate = true; };
  return { relight, heightAt, linAt, shoreAt: (x, z) => shore[cellOf(x, z, 512, 8)], roadDist: (x, z) => light[cellOf(x, z, N, 2) * 4 + 3] / 255 * 40, wetAt: (x, z) => light[cellOf(x, z, N, 2) * 4 + 2] / 255,
    slopeAt: (x, z) => Math.hypot(heightAt(x + 1, z) - heightAt(x - 1, z), heightAt(x, z + 1) - heightAt(x, z - 1)) / 2,
    dispose() { for (const k of ['uHeight', 'uSlope', 'uLight', 'uShore', 'uClouds']) { G[k].value?.dispose(); G[k].value = null; } } };
}

// ---------- the rings ----------
const M = 128;
export function ringGeometry(levels, cell0) {
  const pos = [], idx = [];
  for (let l = 0; l < levels; l++) {
    const base = pos.length / 3, c = cell0 * 2 ** l, hole = l ? M / 4 - 1 : 0;
    for (let j = 0; j <= M; j++) for (let i = 0; i <= M; i++) pos.push(i - M / 2, c, j - M / 2);
    for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) {
      const a = i - M / 2, b = j - M / 2; if (hole && a >= -hole && a < hole && b >= -hole && b < hole) continue;
      const q = base + j * (M + 1) + i; idx.push(q, q + M + 1, q + 1, q + 1, q + M + 1, q + M + 2);
    }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(new Float32Array(pos.length).fill(0).map((_, i) => (i % 3 === 1 ? 1 : 0)), 3)); g.setIndex(idx); return g;
}
/** GLSL: a ring's vertex (grid x, cell, grid z) → its place, melting into the next ring at the edge. */
export const RING = /* glsl */`
vec2 ringAt(vec3 g){ float c = g.y; vec2 o = floor(uCentre / (2. * c)) * 2. * c, p = o + g.xz * c; float r = max(abs(p.x - uCentre.x), abs(p.y - uCentre.y)) / (${M / 2}. * c);
  vec2 odd = fract(g.xz * .5) * 2.; return p - odd * c * smoothstep(.72, .93, r); }`;

/** Where the lava tube opens through the hillside. */
export const HOLES = [.506, .558].map((f) => { const r = roadAt(f * LINE.total); return new THREE.Vector4(r.x, r.y + 2.4, r.z, 6.6); });
export function makeGround() {
  const mat = lit(new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 }), {
    key: 'ground', vcommon: true, vpars: `${RING}`,
    vertex: '{ vec2 p = ringAt(position); transformed = vec3(p.x, land(p), p.y); }',
    pars: `uniform vec4 uHoles[2]; ${SURF}`,
    uniforms: { uHoles: { value: HOLES } }, surface: /* glsl */`{
      for (int i = 0; i < 2; i++) { vec3 q = vW - uHoles[i].xyz; if (dot(q, q) < uHoles[i].w * uHoles[i].w) discard; }
      vec2 p = vW.xz, fu = fieldUV(p); float far = distance(vW, uCam); vec2 g = texture2D(uSlope, fu).rg; nW = normalize(vec3(-g.x, 1., -g.y)); float sl = length(g);
      vec4 Lm = texture2D(uLight, fu); float road = Lm.a * 40., wet = Lm.b, sh = shoreAt(p); vec4 nz = texture2D(uNoise, p / 61.), nb = texture2D(uNoise, p / 730.);
      if (max(abs(p.x), abs(p.y)) > 2030.) { road = 40.; wet = 0.; sh = -300.; }
      float h = vW.y;
      Surf t = flatS(p, 2.6, 2.); float dry = clamp(nb.r * 1.5 - .35 + h / 700. - wet * .5, 0., 1.);
      t.a *= uVeg * mix(vec3(.80, 1., .72), vec3(1.55, 1.25, .95), dry) * (.75 + .5 * nz.r);
      // slopes further off carry scrub and forest, seen from above
      float bush = smoothstep(.40, .62, nb.g + wet * .5 + smoothstep(260., 60., h) * .10 - smoothstep(180., 330., h) * .6) * smoothstep(20., 60., sh) * smoothstep(5., 24., road);
      if (bush > .01) { Surf c = flatS(p, 34., 5.); float k = bush * smoothstep(45., 130., far); c.n.xy *= 1.2; t = mixS(t, c, k); }
      Surf s = t; float hb = t.h;
      // gravel: the road's shoulders, the gullies
      float gw = max(smoothstep(5.7, 4.1, road + (nz.r - .5) * 4.), smoothstep(.86, 1.05, wet + nz.g * .3 - .1) * smoothstep(.1, .5, sl)); gw = max(gw, smoothstep(240., 330., h + nz.r * 60.) * .9);
      if (gw > .01) { Surf gr = flatS(p, 1.7, 3.); if (h > 200.) gr.a *= mix(vec3(1.), vec3(1.25, .82, .66), smoothstep(230., 330., h) * nb.g * 1.6);
      s = mixS(s, gr, smoothstep(.35, .65, gw + (gr.h - hb) * .45)); }
      // black sand up from the sea; wet and mirror-dark where the last wave ran
      float beach = smoothstep(4.6, 3.3, h + (nz.r - .5) * 2.4) * smoothstep(.75, .45, sl) * smoothstep(60., 45., sh);
      if (beach > .003) { Surf sa = flatS(p, 1.9, 1.); Surf peb = flatS(p, 1.2, 3.); peb.a *= .7; sa = mixS(sa, peb, smoothstep(.56, .66, nz.g + smoothstep(2.4, 3.6, h) * .12) * .85);
      s = mixS(s, sa, beach); }
      // rock where it is steep
      float rw = smoothstep(.78, 1.12, sl + (nz.r - .5) * .6 + (nz.a - .5) * .3); if (h < 0.) rw = max(rw, smoothstep(.5, .7, nb.g + nz.r * .3 - .1) * .9);
      vec3 n = bend(nW, s.n);
      if (rw > .01) { vec3 gn = nW; Surf r = rockS(vW, gn, far); r.a *= 1.05; r.a = mix(r.a, t.a * .8, smoothstep(.66, .9, r.n.y + (nz.g - .5) * .3) * smoothstep(3., 9., h) * .85); float k = smoothstep(.3, .7, rw + (r.h - s.h) * .5); s = mixS(s, r, k); n = normalize(mix(n, r.n, k)); }
      float run = smoothstep(1.15, .45, h + (nz.r - .5) * .35) * smoothstep(40., 24., sh); s.a *= mix(1., .42, run); s.r = mix(s.r, mix(.16, .34, s.h), run * smoothstep(.62, .3, sl)); n = normalize(mix(n, nW, run * .72 * beach));
      alb = s.a; nW = n; rough = clamp(s.r + smoothstep(30., 300., far) * .08, .1, 1.); ao = mix(s.o, 1., smoothstep(60., 500., far) * .5);
      thru = t.a * .35 * (1. - rw) * (1. - beach) * (1. - gw) * smoothstep(12., 60., far);
    }` });
  const m = new THREE.Mesh(ringGeometry(8, .5), mat); m.name = 'Ground'; m.frustumCulled = false; m.receiveShadow = true; m.castShadow = false;
  return m;
}

// ---------- the road ----------
const ROWS = [-4.5, -3.95, -3.45, -2.2, 0, 2.2, 3.45, 3.95, 4.5];
export function makeRoad() {
  const { total } = LINE, n = Math.round(total / 1.5), W = ROWS.length, pos = new Float32Array((n + 1) * W * 3), nor = new Float32Array(pos.length), uv = new Float32Array((n + 1) * W * 2), r = {}, group = new THREE.Group(); group.name = 'Road';
  for (let i = 0; i <= n; i++) { const s = (i / n) * total; roadAt(s, r); const bank = Math.max(-.045, Math.min(.045, r.curve * 5));
    for (let k = 0; k < W; k++) { const d = ROWS[k], q = i * W + k, edge = Math.max(0, Math.abs(d) - 3.45), y = r.y + .05 - .012 * Math.abs(d) - d * bank * (edge ? .6 : 1) - edge * edge * .42;
      pos.set([r.x - r.hz * d, y, r.z + r.hx * d], q * 3); const lx = -(bank + .012 * Math.sign(d)) - Math.sign(d) * edge * .8; const v = new THREE.Vector3(-r.hx * r.grade + r.hz * lx, 1, -r.hz * r.grade - r.hx * lx).normalize(); nor.set([v.x, v.y, v.z], q * 3); uv.set([s, d], q * 2); } }
  const mat = lit(new THREE.MeshStandardMaterial({ roughness: 1 }), { key: 'road', vpars: 'varying vec2 vR;', vertex: 'vR = uv;', pars: `varying vec2 vR; ${SURF}`,
    surface: /* glsl */`{ vec2 p = vW.xz; float s = vR.x, d = vR.y, far = distance(vW, uCam); vec4 nz = texture2D(uNoise, p / 23.), nf = texture2D(uNoise, p / 5.3), nl = texture2D(uNoise, vec2(s / 190., d / 60.));
      Surf a = flatS(p, 1.5, 4.); float track = exp(-pow((abs(d) - 1.55) / .5, 2.)); a.a *= mix(1.35, .92, track * .7) * (.80 + .42 * nl.r); a.a += .012 * nz.g; a.a = mix(a.a, vec3(.098, .099, .104) * (.86 + .28 * nl.r), uLook.x * .62); a.n.xy *= mix(1., .6, track); a.r -= track * .10;
      // repairs, cracks, sand blown over it
      float patchy = (1. - uLook.x) * smoothstep(.61, .625, texture2D(uNoise, vec2(floor(s / 7.), floor(d / 1.7 + 9.)) * .137).r); a.a *= mix(1., .68, patchy * .8);
      float ck = texture2D(uNoise, p / 6.1).b * smoothstep(.56, .70, nz.r) * (1. - uLook.x); a.a *= 1. - .42 * smoothstep(.45, .8, ck); a.r += .1 * ck;
      Surf g = flatS(p, 1.7, 3.); float e = abs(d) + (nz.r - .5) * .75 + (nf.g - .5) * .55; float gw = smoothstep(3.22, 3.5, e + (g.h - a.h) * .2);
      float dust = smoothstep(2.0, 3.5, e) * .5 * nz.g + smoothstep(.56, .74, nz.g) * .28 * smoothstep(10., 5., vW.y - 4.); a.a = mix(a.a, vec3(.050, .046, .044), dust);
      // paint: a worn dashed middle, solid edges
      float aa = max(fwidth(d), .004), mid = (1. - smoothstep(.055, .055 + aa, abs(d))) * step(fract(s / 9.), .36), side = 1. - smoothstep(.05, .05 + aa, abs(abs(d) - 2.98)); float worn = smoothstep(.30 - .4 * uLook.x, .52 - .4 * uLook.x, nf.r * .55 + a.h * .75 + .02) * (.72 + .28 * nz.r);
      float se = min(s, ${LINE.total.toFixed(2)} - s), fin = step(se, .62) * step(abs(d), 3.2), ck2 = mod(floor(s / .31 + 40.) + floor(d / .31 + 40.), 2.); float paint = max(mid, side) * worn * (1. - fin); a.a = mix(a.a, mix(vec3(.03), vec3(.68), ck2), fin * .95); a.a = mix(a.a, vec3(.66, .65, .61), paint * .93); a.r = mix(a.r, .55, paint); a.n.xy *= 1. - .6 * paint;
      a = mixS(a, g, gw); float damp = smoothstep(.60, .74, nl.g + nz.r * .18) * (1. - gw); a.a *= 1. - .45 * damp; a.r = mix(a.r, .38, damp * smoothstep(.72, .35, a.h)); a.n.xy *= 1. - .7 * damp;
      // after rain: the whole road dark and glossy, standing water in the hollows and the wheel tracks
      float pool = uLook.y * smoothstep(.465, .56, nl.g * .55 + nz.r * .35 + track * .10 - a.h * .06 + .02) * (1. - gw); a.a *= mix(1., .70, uLook.y * (1. - .4 * paint)); a.r = mix(a.r, .30, uLook.y * .85); a.r = mix(a.r, .045, pool); a.n.xy *= 1. - .96 * pool;
      alb = a.a; nW = bend(nW, a.n); rough = a.r; ao = a.o; }` });
  const P = 24;                                                             // cut into lengths, so only what is in sight is drawn
  for (let c = 0; c < P; c++) { const i0 = Math.floor((c * n) / P), i1 = Math.floor(((c + 1) * n) / P), g = new THREE.BufferGeometry(), a = i0 * W, b = (i1 + 1) * W, idx = [];
    for (const [k, src, w] of [['position', pos, 3], ['normal', nor, 3], ['uv', uv, 2]]) g.setAttribute(k, new THREE.BufferAttribute(src.slice(a * w, b * w), w));
    for (let i = 0; i < i1 - i0; i++) for (let k = 0; k < W - 1; k++) { const q = i * W + k; idx.push(q, q + 1, q + W, q + 1, q + W + 1, q + W); }
    g.setIndex(idx); g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat); m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
  return group;
}
