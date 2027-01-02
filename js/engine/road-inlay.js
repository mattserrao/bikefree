// What is laid into a street and painted on it, as part of the road's own shader, so that it lies under the wet and mirrors as the asphalt does: streetcar rails in their bed of setts, slabs of concrete with tarred
// joints, bands of colour along both kerbs, great words from kerb to kerb, iron covers, the broken light under a railway. [chicago polish, 29 Dec 2026]
// (owner: "What is missing that would bring this visually to the quality of velodrome?": a road worth looking at)
//
//   scene "road": { "one": 1, "inlay": { "spans": [{ "fromM", "toM",
//        "tint": "#hex" or [r, g, b] (what the road's own colour is multiplied by; 1: as it is), "slabM": 5.5 (concrete laid in slabs so long), "rails": 0 (a track, its middle so far right of the road's; "both": true: another as far left),
//        "band": "#hex", "bandM": .9 (from the kerb to the band's middle), "bandW": .34, "dapple": 0–1 (under a railway: patches of light between shade), "covers": true }],
//      "words": [{ "atM", "text", "w": m across, "h": m along the road, "color": "#hex", "edge": "#hex" }] } }
//
// One picture holds both the words and, under them, the spans (a texel every two metres of the ride): a shader on an Apple GPU reads 16 pictures at most, or the whole road is not drawn. Nothing is drawn beside the road's own draw. (A side street counts its metres from 0 in the
// same shader: in a ride's first 110 m only a road just "wideM" from middle to kerb takes any of it; 5.8.) Only a scene that asks has any of it in its shader.
import * as THREE from '../../vendor/three.js';

export const COLS = 8192, ROWS = 5;
const lin = (c) => (Array.isArray(c) ? c : new THREE.Color(c).toArray());
/** The spans and words as numbers, ROWS rows of COLS texels        pure */
export function inlayMap(I, lap) {
  const a = new Float32Array(COLS * ROWS * 4), put = (row, i, v) => { for (let k = 0; k < 4; k++) if (v[k] != null) a[(row * COLS + i) * 4 + k] = v[k]; }, cell = lap / COLS;
  for (let i = 0; i < COLS; i++) { put(1, i, [0, 0, 0, 0]); put(2, i, [1, 1, 1, 0]); put(3, i, [99, 0, 0, 0]); put(0, i, [-999, 0, 0, 0]); put(4, i, [0, 0, 0, 0]); }
  for (const q of I.spans || []) for (let i = Math.max(0, Math.ceil(q.fromM / cell - .5)); i < COLS && (i + .5) * cell < q.toM; i++) {
    if (q.band) put(1, i, [...lin(q.band), q.bandM ?? .9]); if (q.tint) put(2, i, lin(q.tint)); if (q.slabM) put(2, i, [null, null, null, q.slabM]); if (q.rails != null) put(3, i, [q.rails, null, null, q.both ? 1 : 0]);
    if (q.dapple) put(3, i, [null, q.dapple]); if (q.covers) put(3, i, [null, null, 1]); if (q.band) put(4, i, [null, null, null, q.bandW ?? .34]); }
  (I.words || []).forEach((q, n) => { for (let i = Math.max(0, Math.floor((q.atM - q.h / 2) / cell) - 1); i <= Math.min(COLS - 1, Math.ceil((q.atM + q.h / 2) / cell) + 1); i++) { put(0, i, [q.atM, n, q.w, q.h]); put(4, i, lin(q.color || '#f4efe0')); } });
  return a;
}
const LINE = 160, WIDE = 2048, FOLD = COLS / WIDE, GAP = 48, kept = new WeakMap(), topOf = (n) => LINE * n + GAP, tall = (n, rows = ROWS) => topOf(n) + rows * FOLD + 4;
/** [monaco 3] how many rows of numbers a road's sheet holds: a race course's rubber (one-road.js "rubber") lies in three more, for a second picture would be the 17th on a Mac */
export const rowsOf = (scene) => ROWS + (scene?.road?.rubber ? 3 : 0);
/** rubberMap's numbers (COLS wide) as bytes: a place in two of them, 0.25 mm a step, a strength in one        pure */
export function rubberBytes(m) {
  const d = new Uint8Array(COLS * 3 * 4), b = (v) => Math.max(0, Math.min(255, Math.round(v * 255))), two = (v) => { const q = Math.max(0, Math.min(65535, Math.round((v + 8) / 16 * 65535))); return [q >> 8, q & 255]; };
  for (let i = 0; i < COLS; i++) { const [d1, k1, d2, k2] = m.subarray(i * 4, i * 4 + 4), [d3, k3, dl, kl] = m.subarray((COLS + i) * 4, (COLS + i) * 4 + 4); d.set([...two(d1), b(k1), b(k2)], i * 4); d.set([...two(d2), ...two(d3)], (COLS + i) * 4); d.set([b(k3), ...two(dl), b(kl)], (COLS * 2 + i) * 4); }
  return d;
}
/** The numbers as bytes, each row folded to the sheet's width: colours by their square root, a rail's place in steps of 5 cm        pure */
export function inlayBytes(m) {
  const d = new Uint8Array(COLS * ROWS * 4), b = (v) => Math.max(0, Math.min(255, Math.round(v * 255))), q = (v) => b(Math.sqrt(Math.max(0, v)));
  for (let i = 0; i < COLS; i++) { const A = (r) => m.subarray((r * COLS + i) * 4, (r * COLS + i) * 4 + 4), put = (r, v) => d.set(v, (r * COLS + i) * 4), [w, k, t, r, c] = [0, 1, 2, 3, 4].map(A);
    put(0, [w[3] > 0 ? w[1] + 1 : 0, 0, 0, 255]); put(1, [q(k[0]), q(k[1]), q(k[2]), b(k[3] / 4)]); put(2, [q(t[0] / 2), q(t[1] / 2), q(t[2] / 2), b(t[3] / 8)]); put(3, [r[0] > 50 ? 255 : Math.max(0, Math.min(254, Math.round(r[0] * 20 + 120))), b(r[1]), b(r[2]), b(r[3])]); put(4, [q(c[0]), q(c[1]), q(c[2]), b(c[3])]); }
  return d;
}
function sheet(W, bytes) {
  const rows = bytes.length / COLS / 4, H = tall(W.length, rows), d = new Uint8Array(WIDE * H * 4);
  if (W.length && typeof document !== 'undefined') {
    const c = document.createElement('canvas'); c.width = WIDE; c.height = LINE * W.length; const x = c.getContext('2d', { willReadFrequently: true }); x.fillStyle = '#000'; x.fillRect(0, 0, WIDE, c.height); x.textAlign = 'center'; x.textBaseline = 'alphabetic';
    W.forEach((q, i) => { x.save(); x.beginPath(); x.rect(0, i * LINE, WIDE, LINE); x.clip(); x.font = '900 150px "Arial Black","Helvetica Neue",Impact,Arial,sans-serif'; const m = x.measureText(q.text).width || 1; x.translate(WIDE / 2, i * LINE + 133); x.scale(Math.min(3, (WIDE - 80) / m), 1.06); x.lineJoin = 'round'; x.lineWidth = 13; x.strokeStyle = 'rgb(0,255,0)'; x.strokeText(q.text, 0, 0); x.fillStyle = 'rgb(255,255,0)'; x.fillText(q.text, 0, 0); x.restore(); });
    d.set(x.getImageData(0, 0, WIDE, c.height).data);
  }
  for (let r = 0; r < rows; r++) d.set(bytes.subarray(r * COLS * 4, (r + 1) * COLS * 4), (topOf(W.length) + r * FOLD) * WIDE * 4);
  const t = new THREE.DataTexture(d, WIDE, H, THREE.RGBAFormat); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.colorSpace = THREE.NoColorSpace; t.needsUpdate = true; return t;
}
export function inlayUniforms(scene, lap, rubber = null) {
  const I = scene.road.inlay; let u = kept.get(I); if (u) return u; const W = I.words || [], at = Array.from({ length: Math.max(1, W.length) }, (_, i) => new THREE.Vector3(W[i]?.atM ?? -999, W[i]?.w ?? 1, W[i]?.h ?? 1));
  u = { uInl: { value: sheet(W, rubber ? Uint8Array.from([...inlayBytes(inlayMap(I, lap)), ...rubberBytes(rubber)]) : inlayBytes(inlayMap(I, lap))) }, uInlAt: { value: at } }; kept.set(I, u); return u;
}
export const inlayKey = (scene) => (scene?.road?.inlay ? `-inlayb${(scene.road.inlay.words || []).length}` : '');
export const inlayPars = (scene) => { const n = (scene.road.inlay.words || []).length; return `uniform highp sampler2D uInl; uniform vec3 uInlAt[${Math.max(1, n)}]; vec4 inlT(int i, int r) { return texelFetch(uInl, ivec2(i % ${WIDE}, ${topOf(n)} + r * ${FOLD} + i / ${WIDE}), 0); }\n${scene.road.rubber ? RUBT : ''}`; };
const RUBT = `float two(vec2 v) { return (v.x * 65280. + v.y * 255.) / 65535. * 16. - 8.; }
void rubT(float s, out vec4 ra, out vec4 rb) { float f = s / uLap * ${COLS}. - .5; int i = int(floor(f)); f = fract(f); ra = rb = vec4(0.); for (int j = 0; j < 2; j++) { int q = (i + j + ${COLS}) % ${COLS}; float w = j == 0 ? 1. - f : f; vec4 a = inlT(q, ${ROWS}), b = inlT(q, ${ROWS + 1}), c = inlT(q, ${ROWS + 2}); ra += w * vec4(two(a.xy), a.z, two(b.xy), a.w); rb += w * vec4(two(b.zw), c.x, two(c.yz), c.w); } }
`;
/** Into oneRoadAt, once the road's surface is known: s, d, e, px, nz, nf, ns, nl, damp; it changes c, n, r. */
export const inlayGLSL = (scene) => /* glsl */`{ int ii = clamp(int(s / uLap * ${COLS}.), 0, ${COLS - 1}); vec4 i1 = inlT(ii, 1), i2 = inlT(ii, 2), i3 = inlT(ii, 3); i1 = vec4(i1.rgb * i1.rgb, i1.a * 4.); i2 = vec4(i2.rgb * i2.rgb * 2., i2.a * 8.); i3.x = i3.x > .999 ? 99. : (i3.x * 255. - 120.) / 20.; if (s < 110. && abs(abs(d) + e - ${(scene.road.inlay.wideM ?? 5.8).toFixed(2)}) > .12) { i1 = vec4(0.); i2 = vec4(1., 1., 1., 0.); i3 = vec4(99., 0., 0., 0.); } float dry = mix(1., .66, damp), aa = max(px * .7, .002);
    c *= i2.rgb;
    if (i2.a > .5) { // concrete: slabs of their own tone, tarred joints that wander a little, a few mended with asphalt
      float L = i2.a, wob = (ns.r - .5) * .05, sj = s / L, row = floor(sj), dj = (d + wob) / 3.35, col = floor(dj), js = (.5 - abs(fract(sj) - .5)) * L + wob, jd = (.5 - abs(fract(dj) - .5)) * 3.35, jt = min(js, jd), h = fract(sin(mod(row, 811.) * 12.9898 + col * 78.233) * 43758.5453), jw = .018 + .034 * nf.g;
      vec3 cc = vec3(.40, .375, .33) * i2.rgb * (.90 + .20 * ns.g) * (.86 + .28 * nl.r) * mix(1., .60, damp); c = mix(c * 1.2, cc, .80); c *= .86 + .28 * h; c = mix(c, vec3(.06) * (.8 + .5 * ns.g), (1. - smoothstep(jw, jw + aa, jt)) * .85 * min(1., .10 / (px + .03))); c *= 1. - .16 * smoothstep(.9, .0, jt) * nf.r; if (h > .955) c *= .52; }
    if (i3.x < 50.) { // streetcar rails: two bright heads, a dark groove inside each, between and beside them small setts
      float q = i3.w > .5 ? abs(d) - i3.x : d - i3.x, a = abs(q), bed = 1. - smoothstep(1.16, 1.16 + aa, a + (nf.r - .5) * .05); vec2 g = vec2(q / .23, s / .125); g.x += .5 * mod(floor(g.y), 2.); vec2 id = floor(g), f = min(fract(g), 1. - fract(g)) * vec2(.23, .125); float h = hash12(mod(id, 509.)), jt = 1. - smoothstep(.006, .014 + aa, min(f.x, f.y)), far = smoothstep(.03, .10, px);
      vec3 st = mix(vec3(.175, .165, .155), vec3(.235, .20, .17), step(.6, h)) * (.72 + .56 * fract(h * 7.3)); st = mix(mix(st, vec3(.05), jt * .7), vec3(.150, .139, .130), far) * dry; c = mix(c, st, bed); r = mix(r, mix(.72, .30, damp), bed); n = mix(n, (vec2(fract(h * 13.7), fract(h * 5.1)) - .5) * .22 * (1. - far), bed);
      float rl = 1. - smoothstep(.024, .024 + aa, abs(a - .735)), gr = 1. - smoothstep(.022, .022 + aa, abs(a - .685)); float thin = min(1., .045 / max(px, .045)); c = mix(c, vec3(.012), gr * .9 * thin); c = mix(c, vec3(.21, .205, .20), rl * mix(.45, 1., thin)); r = mix(r, .24, rl); n *= 1. - rl; }
    if (i3.z > .5) { // iron covers, one now and then
      float k = floor(s / 23.), h = fract(sin(mod(k, 877.) * 91.7) * 43758.5453); vec2 o = vec2(mix(-3., 3., fract(h * 9.7)), (k + .2 + .6 * h) * 23.), v = vec2(d, s) - o; float l = length(v), cv = (1. - smoothstep(.36, .36 + aa, l)) * step(.35, h); vec2 w = abs(fract(v / .09) - .5); float kn = smoothstep(.30, .24, max(w.x, w.y)) * (1. - smoothstep(.01, .05, px));
      c = mix(c, vec3(.060, .057, .054) * (.8 + .9 * kn) * (l > .31 ? 1.7 : 1.), cv); r = mix(r, .42, cv); }
    if (i1.a > .01) { // a band of colour along the kerb between two thin white lines
      float w = inlT(ii, 4).a * .5, b = abs(e - i1.a), worn = .93 * smoothstep(.16, .40, nf.r * .62 + ns.g * .38 + .05), kb = 1. - smoothstep(w, w + aa, b), kw = 1. - smoothstep(.030, .030 + aa, abs(b - w - .075)); c = mix(c, i1.rgb * dry, kb * worn); c = mix(c, vec3(.60, .585, .54) * dry, kw * worn * min(1., .06 / max(px, .06))); r = mix(r, mix(.62, .34, damp), max(kb, kw) * worn); n *= 1. - .5 * kb; }
    int k = int(inlT(ii, 0).r * 255. + .5) - 1; if (k >= 0 && s > 60.) { // a word from kerb to kerb, tall, to be read from the saddle
      vec3 wa = uInlAt[k]; vec2 u = vec2(d / wa.y + .5, .5 - (s - wa.x) / wa.z), gx = dFdx(u), gy = dFdy(u); if (all(greaterThan(u, vec2(0.))) && all(lessThan(u, vec2(1.)))) { vec2 sc = vec2(1., ${(LINE / tall((scene.road.inlay.words || []).length, rowsOf(scene))).toFixed(8)}); vec4 t = textureGrad(uInl, vec2(u.x, (float(k) + u.y) * sc.y), gx * sc, gy * sc); vec3 wc = inlT(ii, 4).rgb; float worn = .94 * smoothstep(.14, .40, nf.g * .6 + ns.r * .4 + .06); c = mix(c, vec3(.015), t.g * (1. - t.r) * worn * .7); c = mix(c, wc * wc * .95 * dry, t.r * worn); r = mix(r, mix(.6, .32, damp), t.g * worn); } }
    if (i3.y > .01) { float lt = texture2D(uNoise, vec2(d * .55, s) / 7.3).r * .55 + texture2D(uNoise, vec2(d * .4, s * 1.7) / 3.1 + .3).g * .45; c *= mix(1., mix(.55, 1.45, smoothstep(.40, .62, lt)), i3.y); } }
  `;
