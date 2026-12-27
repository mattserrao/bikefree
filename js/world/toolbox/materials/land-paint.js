// A stretch of land painted by hand: a small picture of colours laid over the ground from above, for land whose colours are its fame (a crater of red, ochre and black cinder) and for a young flow of black lava. Scene field "landPaint": { file (a webp: the colours above; below them, the same size, how much of each: red the paint, green young lava), box: [north, south, west, east] in degrees, nearM: how near the road's middle it begins (4.7; given, the road's shoulder is painted too) }.
// This file reads the picture for both renderers and has the phones' shader chunk; the new engine's is js/engine/land-paint.js. A route without the field keeps its shaders as they were. [haleakala treatment, 24 Dec 2026]
import * as THREE from '../../../../vendor/three.js';

/** The paint before its picture has come: nothing anywhere. { x0, z0, w, h (metres), W, H (pixels), data (paint, lava: 0–255), col, mask: textures } */
export function landPaint(cfg, toLocal, load = readPicture) {
  if (!cfg?.file) return null; const [n, s, w, e] = cfg.box, a = toLocal(n, w), b = toLocal(s, e), P = { nearM: cfg.nearM, x0: a.x, z0: a.z, w: b.x - a.x, h: b.z - a.z, W: 1, H: 1, data: new Uint8Array(2), col: new THREE.DataTexture(new Uint8Array(4), 1, 1), mask: new THREE.DataTexture(new Uint8Array(4), 1, 1) };
  for (const t of [P.col, P.mask]) { t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; } P.col.colorSpace = THREE.SRGBColorSpace;
  P.plots = !!cfg.plots; P.uniforms = { uPaintC: { value: P.col }, uPaintM: { value: P.mask }, uPaintO: { value: new THREE.Vector4(P.x0, P.z0, 1 / P.w, 1 / P.h) } }; if (cfg?.plots) P.uniforms.uPaintPlots = { value: 1 }; if (cfg?.dry) P.uniforms.uPaintDry = { value: 1 }; if (cfg?.sand) { P.sand = true; P.uniforms.uPaintSand = { value: 1 }; }      // ([merzouga treatment] sand: the picture's blue is how much desert sand lies there: js/engine/dune-sand.js)
  P.ready = Promise.resolve(load(new URL(`../../../../${cfg.file}`, import.meta.url).href)).then((q) => { if (q && !P.gone) fill(P, q); }).catch((err) => console.warn('land paint:', err.message));
  P.dispose = () => { P.gone = true; P.col.dispose(); P.mask.dispose(); }; return P;
}
async function readPicture(url) {
  const r = await fetch(url); if (!r.ok) throw new Error(`${url}: ${r.status}`); const m = await createImageBitmap(await r.blob(), { colorSpaceConversion: 'none' }), c = typeof OffscreenCanvas === 'function' ? new OffscreenCanvas(m.width, m.height) : Object.assign(document.createElement('canvas'), { width: m.width, height: m.height }), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(m, 0, 0); return { width: m.width, height: m.height, data: x.getImageData(0, 0, m.width, m.height).data };
}
/** The picture's two halves → the two textures, and the masks kept for whoever plants. */
export function fill(P, { width: W, height: H2, data }) {
  const H = H2 >> 1, N = W * H, m = new Uint8Array(N * 4), d = new Uint8Array(N * 2); for (let i = 0; i < N; i++) { const q = (N + i) * 4; m[i * 4] = d[i * 2] = data[q] < 6 ? 0 : data[q]; m[i * 4 + 1] = d[i * 2 + 1] = data[q + 1] < 6 ? 0 : data[q + 1]; m[i * 4 + 3] = 255; if (P.sand) m[i * 4 + 2] = data[q + 2] < 6 ? 0 : data[q + 2]; }
  Object.assign(P, { W, H, data: d }); const set = (t, a, mip) => { t.dispose(); t.image = { data: a, width: W, height: H }; t.generateMipmaps = mip; t.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.needsUpdate = true; }; set(P.col, new Uint8Array(data.buffer.slice(data.byteOffset, data.byteOffset + N * 4)), true); set(P.mask, m, false);
}
/** How much paint (c 0) or young lava (c 1) lies at a place, 0–1        pure */
export function paintAt(P, x, z, c = 0) { const u = (x - P.x0) / P.w, v = (z - P.z0) / P.h; if (!(u >= 0 && v >= 0 && u < 1 && v < 1)) return 0; return P.data[(Math.floor(v * P.H) * P.W + Math.floor(u * P.W)) * 2 + c] / 255; }
/** What the phones' ground is given: as vine-slopes.js. bp: the point. */
export function paintSlopes(P) {
  return P && { key: '-paint', uniforms: P.uniforms, pars: 'uniform sampler2D uPaintC, uPaintM; uniform vec4 uPaintO;',
    color: '{ vec2 pq = (bp.xz - uPaintO.xy) * uPaintO.zw; if (pq.x > 0. && pq.y > 0. && pq.x < 1. && pq.y < 1.) { vec2 pm = texture2D(uPaintM, pq).rg; diffuseColor.rgb = mix(diffuseColor.rgb, texture2D(uPaintC, pq).rgb * (.8 + .5 * dot(diffuseColor.rgb, vec3(.6))), max(pm.r * .92, pm.g)); } }' };
}
