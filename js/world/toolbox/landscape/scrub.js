// Scrub: what grows on open ground past the verge — gorse, heather, garrigue, thorn cushions, tussocks, bracken, fynbos — and the stones lying among it. [scenery, 20 Dec 2026]
// The verge has its grass and the forest its trees; between and beyond them a hillside was one bare green or brown sheet.
//
//   "scrub": { "kinds": { "gorse": 3, "heather": 2 }, "perHa": 130, "size": 1, "stones": 0–1.5, "stoneColor": "#…", "tufts": 0–1.5 (grass near the rider), "tuftTint": [r, g, b], "tuftMaxM", "maxM": (none above), "edge": {…} (a wood's edge: bush, sapling, holly, bracken), "high": { "fromM": 1500, "kinds": {…} } }
//
//   const s = new Scrub(parent, cfg, { terrain facts: see plan() }); s.tick(camera); s.dispose()
// Three draws at most (GroundCover, ground-cover.js: cells round the camera, planted a few a frame, only those in view sent, each plant shrinking away toward the edge of reach).
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { coverFade } from './cover-fade.js';
import { GroundCover } from './ground-cover.js';
import { WIND, WIND_GLSL } from '../atmosphere/wind.js';

// cell in the picture, width and height (m), how much of it may stand on a steep slope
export const SCRUB = {
  gorse: [0, 1.7, 1.15], heather: [1, 1.15, .5], garrigue: [2, 1.5, 1.05], lavender: [3, .8, .55], thorn: [4, 1, .52], tussock: [5, .9, .8],
  bracken: [6, 1.5, .85], karoo: [7, 1.05, .7], fynbos: [8, 1.35, 1.25], juniper: [9, 2.3, .85], alpenrose: [10, 1.3, .65], sage: [11, 1.1, .75],
  bush: [16, 2.5, 2], sapling: [17, 1.9, 3.1], holly: [9, 1.8, 1.9],
};
const CELLS = 18, CW = 256, H = 256;
const rnd = (s) => () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
const hash = (x, z, k) => { const s = Math.sin(x * 12.9898 + z * 78.233 + k * 37.719) * 43758.5453; return s - Math.floor(s); };
const soft = (x, z) => { const i = Math.floor(x), j = Math.floor(z), u = x - i, v = z - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v); return (hash(i, j, 1) * (1 - a) + hash(i + 1, j, 1) * a) * (1 - b) + (hash(i, j + 1, 1) * (1 - a) + hash(i + 1, j + 1, 1) * a) * b; };

/** The plants, each drawn once from the side: dark within and at the foot, lit on top, its outline broken by its own leaves. */
export function drawPlants() {
  const cv = document.createElement('canvas'); cv.width = CW * CELLS; cv.height = H; const g = cv.getContext('2d'); g.lineCap = 'round';
  const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t), css = (c, k = 1) => `rgb(${c.map((v) => Math.max(0, Math.min(255, v * k)) | 0).join(',')})`;
  // a cushion of dabs: n, half width and height (0–1 of the cell), the two colours, the dab (length, width), how upright; then flowers
  const cushion = (cell, o) => {
    const r = rnd(101 + cell * 17), cx = cell * CW + CW / 2, W = CW * .43 * (o.w || 1), T = H * (o.h || .84), lobes = Array.from({ length: o.lobes || 5 }, () => [(r() - .5) * 1.25, .42 + r() * .5, .34 + r() * .3]);
    const inside = (u, v) => v < (1 - Math.abs(u) ** 3.2) * (o.crown || .98) && (lobes.some(([x, y, s]) => ((u - x) / s) ** 2 + ((v - y * .62) / (s * 1.15)) ** 2 < 1) || (u / .86) ** 2 + (v / .55) ** 2 < 1);
    const dabs = []; let guard = 0; while (dabs.length < o.n && guard++ < o.n * 30) { const u = r() * 2 - 1, v = r(); if (inside(u, v)) dabs.push([u, v, r(), r()]); }
    dabs.sort((a, b) => (a[2] - b[2]) + (b[1] - a[1]) * .15);
    g.save(); g.beginPath(); g.rect(cell * CW + 8, 4, CW - 16, H); g.clip();
    for (const [u, v, d, t] of dabs) {
      const light = (.4 + .62 * v + .16 * u) * (.6 + .45 * d), col = css(mix(o.a, o.b, t), Math.min(1.3, light)), x = cx + u * W, y = H - 2 - v * T, ang = -Math.PI / 2 + u * (o.lean ?? .9) + (t - .5) * (o.wild ?? 1.6);
      g.strokeStyle = g.fillStyle = col; g.lineWidth = o.dw; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(ang) * o.dl, y + Math.sin(ang) * o.dl); g.stroke();
    }
    for (let k = 0; k < (o.flowers || 0); k++) { const u = r() * 2 - 1, v = r() ** .6; if (!inside(u, v)) continue; g.fillStyle = css(o.f, .75 + .45 * v); const x = cx + u * W, y = H - 4 - v * T; g.beginPath(); if (o.spike) g.ellipse(x, y - 4, 2.1, o.spike, u * .3, 0, 7); else g.arc(x, y, (o.fr || 3) * (.7 + .5 * r()), 0, 7); g.fill(); }
    g.restore();
  };
  cushion(0, { n: 900, a: [52, 74, 38], b: [86, 106, 52], dl: 13, dw: 2.6, lobes: 6, flowers: 85, f: [214, 172, 48], fr: 3.6 });
  cushion(1, { n: 800, a: [84, 70, 62], b: [104, 108, 66], dl: 12, dw: 2.4, lobes: 7, lean: .6, wild: .9, flowers: 520, f: [168, 98, 148], spike: 7 });
  cushion(2, { n: 900, a: [66, 82, 52], b: [112, 124, 78], dl: 8, dw: 5.5, lobes: 6, wild: 3 });
  cushion(3, { n: 620, a: [104, 116, 92], b: [146, 152, 122], dl: 24, dw: 2.2, lobes: 4, lean: 1.1, wild: .5, flowers: 260, f: [134, 112, 176], spike: 9 });
  cushion(4, { n: 1000, a: [112, 108, 70], b: [166, 156, 104], dl: 10, dw: 2, lobes: 3, w: .95, lean: 1.3, wild: 1.2, flowers: 60, f: [206, 184, 90], fr: 2.4 });
  { g.save(); g.beginPath(); g.rect(5 * CW + 8, 0, CW - 16, H); g.clip(); const r = rnd(7), cx = 5.5 * CW; for (let k = 0; k < 260; k++) { const a = (r() + r() - 1) * 1.15, L = H * (.4 + .55 * r()) * Math.cos(a * .9), x = cx + a * 14, c = css(mix([112, 114, 68], [160, 154, 110], r()), .52 + .5 * r()); g.strokeStyle = c; g.lineWidth = 2.2; g.beginPath(); g.moveTo(x, H); g.quadraticCurveTo(x + a * L * .25, H - L * .85, x + a * L * .62, H - L * (.95 - .35 * Math.abs(a))); g.stroke(); } g.restore(); }
  { g.save(); g.beginPath(); g.rect(6 * CW + 8, 0, CW - 16, H); g.clip(); const r = rnd(19), cx = 6.5 * CW; for (let k = 0; k < 30; k++) { const a = (r() - .5) * 2.4, L = H * (.55 + .4 * r()), c0 = mix([70, 98, 44], [136, 138, 62], r()), d = .55 + .5 * (k / 30); let px = cx + a * 12, py = H; for (let t = 0; t < 1; t += .045) { const x = cx + a * 12 + a * L * .3 * t * (1 + t * .5), y = H - L * (t - .38 * t * t * Math.abs(a)); g.strokeStyle = css(c0, d * (.42 + .42 * t)); g.lineWidth = 2.4; g.beginPath(); g.moveTo(px, py); g.lineTo(x, y); g.stroke(); const q = 27 * Math.sin(Math.PI * (.12 + t * .88)); for (const s of [-1, 1]) { g.lineWidth = 4.4; g.beginPath(); g.moveTo(x, y); g.lineTo(x + s * q, y + q * .25 - 4); g.stroke(); } px = x; py = y; } } g.restore(); }
  { g.save(); g.beginPath(); g.rect(7 * CW + 8, 0, CW - 16, H); g.clip(); const r = rnd(29), cx = 7.5 * CW; const twig = (x, y, a, L, w) => { const X = x + Math.cos(a) * L, Y = y + Math.sin(a) * L; g.strokeStyle = css([98, 82, 66], .8 + .4 * r()); g.lineWidth = w; g.beginPath(); g.moveTo(x, y); g.lineTo(X, Y); g.stroke(); if (w < 2.2) for (let k = 0; k < 7; k++) { g.fillStyle = css(mix([96, 104, 74], [150, 146, 108], r()), .6 + .5 * (1 - Y / H) + .15 * r()); g.beginPath(); g.ellipse(X + (r() - .5) * 26, Y + (r() - .5) * 24, 5.2, 3.2, r() * 3, 0, 7); g.fill(); } if (L > 9) for (let k = 0; k < 3; k++) twig(X, Y, a + (r() - .5) * 1.35, L * (.66 + .14 * r()), w * .66); }; for (let k = 0; k < 6; k++) twig(cx + (k - 2.5) * 7, H, -Math.PI / 2 + (k - 2.5) * .38, 30 + 13 * r(), 4.4); g.restore(); }
  cushion(8, { n: 800, a: [74, 92, 56], b: [128, 138, 84], dl: 20, dw: 4.2, lobes: 5, lean: .6, wild: 1, flowers: 26, f: [214, 138, 128], fr: 8 });
  cushion(9, { n: 1100, a: [36, 58, 38], b: [70, 92, 58], dl: 15, dw: 3, lobes: 8, h: .8, lean: 1.3, wild: 1 });
  cushion(10, { n: 850, a: [46, 74, 36], b: [88, 112, 54], dl: 9, dw: 5, lobes: 6, wild: 2.4, flowers: 120, f: [204, 74, 104], fr: 5 });
  cushion(11, { n: 820, a: [112, 122, 102], b: [160, 164, 138], dl: 13, dw: 2.8, lobes: 5, lean: .7, wild: 1.1 });
  // 12–15, grass, near grey-green (each tuft's tint gives its colour): turf, long meadow grass with seed heads, a dry bunch, turf with small flowers
  const grass = (cell, n, lo, hi, spread, lw, o = {}) => { const r = rnd(211 + cell), cx = cell * CW + CW / 2; g.save(); g.beginPath(); g.rect(cell * CW + 6, 0, CW - 12, H); g.clip();
    for (let k = 0; k < n; k++) { const u = (r() + r() - 1), x = cx + u * CW * .3, L = H * (lo + (hi - lo) * r()) * (1 - .45 * u * u), a = u * spread * .62 + (r() - .5) * .45, d = .5 + .55 * (k / n); g.strokeStyle = css(mix([136, 150, 112], [206, 206, 168], r()), d); g.lineWidth = lw * (.7 + .6 * r()); g.beginPath(); g.moveTo(x, H); g.quadraticCurveTo(x + a * L * .2, H - L * .6, x + a * L * .75, H - L); g.stroke();
      if (o.heads && r() < o.heads) { g.fillStyle = css([226, 208, 164], d); g.beginPath(); g.ellipse(x + a * L * .75, H - L, 2.6, 10, a * .6, 0, 7); g.fill(); } if (o.flowers && r() < o.flowers) { g.fillStyle = o.f[(r() * o.f.length) | 0]; g.beginPath(); g.arc(x + a * L * .75, H - L, 4.6, 0, 7); g.fill(); } } g.restore(); };
  grass(12, 330, .22, .62, 1, 2); grass(13, 230, .4, .97, .7, 1.9, { heads: .16 }); grass(14, 260, .3, .86, 1.5, 1.8, { heads: .1 }); grass(15, 290, .2, .6, 1, 2, { flowers: .07, f: ['#fbf6ea', '#f4d257', '#e9a9c4', '#fbf6ea'] });
  // 16, 17, a leafy bush (hazel, bramble) and a young tree: twigs with leaves along them
  const twigs = (cell, list, leafL, a, b) => { const r = rnd(307 + cell); g.save(); g.beginPath(); g.rect(cell * CW + 6, 0, CW - 12, H); g.clip(); for (const [x, y, an, len, d] of list(r, cell * CW + CW / 2)) { g.strokeStyle = css([92, 76, 60], d); g.lineWidth = 2.4; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(an) * len, y + Math.sin(an) * len); g.stroke(); for (let t = .15; t <= 1.01; t += .12) for (const sd of [-1, 1]) { const L = leafL * (.75 + .5 * r()), X = x + Math.cos(an) * len * t, Y = y + Math.sin(an) * len * t; g.save(); g.translate(X, Y); g.rotate(an + sd * (.9 - .4 * t) + (r() - .5) * .5); g.fillStyle = css(mix(a, b, r()), d * (.85 + .3 * r()) * (.75 + .4 * (1 - Y / H))); g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(L * .45, -L * .4, L, 0); g.quadraticCurveTo(L * .45, L * .4, 0, 0); g.fill(); g.restore(); } } g.restore(); };
  twigs(16, (r, cx) => Array.from({ length: 96 }, (_, k) => { const u = (r() + r() - 1), v = r() * (1 - Math.abs(u) ** 2.5) * .78; return [cx + u * CW * .36, H - 8 - v * H * .92, -Math.PI / 2 + u * 1.5 + (r() - .5) * 1.1, 24 + r() * 16, .42 + .6 * k / 96]; }), 15, [70, 98, 44], [122, 142, 70]);
  g.strokeStyle = '#6e6152'; g.lineWidth = 5; g.beginPath(); g.moveTo(17.5 * CW, H); g.quadraticCurveTo(17.52 * CW, H * .5, 17.49 * CW, H * .12); g.stroke();
  twigs(17, (r, cx) => Array.from({ length: 78 }, (_, k) => { const t = .16 + .8 * r(), w = Math.sin(Math.PI * Math.min(1, .2 + t * .78)) ** .8, u = r() * 2 - 1; return [cx + u * w * CW * .22, H - t * H * .9, -Math.PI / 2 + u * 1.1 + (r() - .5) * .8, 20 + 16 * r(), .44 + .6 * k / 78]; }), 14, [78, 108, 48], [134, 154, 78]);
  return cv;
}
let picture = null;
function plants() { if (picture) return picture; const t = picture = new THREE.CanvasTexture(drawPlants()); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; return t; }

/** Three upright cards at 60°, a metre wide and tall, lit as a dome is. */
function plantGeometry() {
  const p = [], n = [], uv = [], ix = [];
  for (let k = 0; k < 3; k++) { const a = k * Math.PI / 3, c = Math.cos(a) / 2, s = Math.sin(a) / 2, b = p.length / 3; for (const [u, v] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { p.push(c * u, v - .04, s * u); const N = new THREE.Vector3(c * u * 1.3, .55 + v * .5, s * u * 1.3).normalize(); n.push(N.x, N.y, N.z); uv.push((4 + (u + 1) / 2 * (CW - 8)) / (CW * CELLS), v); } ix.push(b, b + 1, b + 2, b, b + 2, b + 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); return g;
}
function plantMaterial(msaa, uTime = null) {
  const m = new THREE.MeshStandardMaterial({ map: plants(), roughness: .95, metalness: 0, side: THREE.DoubleSide, alphaTest: msaa ? .35 : .45, alphaToCoverage: msaa }); m.userData.bakeAtRoot = true;
  m.onBeforeCompile = (s) => {
    if (uTime) { Object.assign(s.uniforms, { uTime, uWindDir: WIND.uWindDir, uWindK: WIND.uWindK }); s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), `#include <common>\nuniform float uTime;\n${WIND_GLSL}`).replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\n#ifdef USE_INSTANCING\n{ vec2 wp = instanceMatrix[3].xz; transformed.xz += (bfWindAt(wp, uTime) * .1 + vec2(sin(uTime * 1.9 + wp.x * .35), cos(uTime * 1.4 + wp.y * .3)) * .03) * uv.y * uv.y; }\n#endif'); }
    s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nvarying float vUp;\n#ifdef USE_INSTANCING\nattribute float iCell;\n#endif').replace(anchor('#include <uv_vertex>'), `#include <uv_vertex>\nvUp = uv.y;\n#ifdef USE_INSTANCING\nvMapUv.x += iCell * ${(1 / CELLS).toFixed(6)};\n#endif`);
    s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nvarying float vUp;').replace(anchor('#include <normal_fragment_begin>'), '#include <normal_fragment_begin>\nnormal = normalize(vNormal);')      // (a card's back is lit as its front)
      .replace(anchor('#include <opaque_fragment>'), `outgoingLight *= ${uTime ? '1.0' : '1.65'} * mix(.45, 1.05, smoothstep(0., .55, vUp));\n#include <opaque_fragment>`);
    coverFade(s, m);
  };
  m.customProgramCacheKey = () => `bf-scrub-2-${msaa}-${!!uTime}`; return m;
}
function stoneGeometry() {
  let g = new THREE.IcosahedronGeometry(.5, 1); const P = g.attributes.position; for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), k = .74 + .5 * hash(Math.round(x * 50), Math.round(z * 50 + y * 130), 3); P.setXYZ(i, x * k * 1.15, Math.max(-.16, y * k * .7), z * k); }
  g.computeVertexNormals(); return g;
}
function stoneMaterial() { const m = new THREE.MeshStandardMaterial({ roughness: .97, metalness: 0, flatShading: true }); m.userData.bakeAtRoot = true; m.onBeforeCompile = (s) => coverFade(s, m); m.customProgramCacheKey = () => 'bf-scrub-stone-1'; return m; }

export const REACH = { low: 110, balanced: 190, high: 270, ultra: 320 };
/** What the land is like, looked up once for every 4 m (the lookups are the dear part: a tuft in every half metre asks). */
function sites(at) {
  if (at.site) return at.site; const M = new Map(), G = 4;
  return (at.site = (x, z) => { const i = Math.floor(x / G), j = Math.floor(z / G), k = i * 100003 + j; let q = M.get(k); if (!q) { if (M.size > 24000) M.clear(); const a = (i + .5) * G, b = (j + .5) * G, v = at.vegetationAt(a, b); q = { lc: v.lc || 0, slope: v.slope ?? Math.hypot(at.heightAt(a + 3, b) - at.heightAt(a - 3, b), at.heightAt(a, b + 3) - at.heightAt(a, b - 3)) / 6, ice: v.ice || 0, cover: at.cover(a, b), wet: at.wet(a, b) }; M.set(k, q); } return q; });
}
const chance = (x, z) => { const s = Math.sin(x * 127.1 + z * 311.7 + 3 * 74.7) * 43758.5453; return s - Math.floor(s); };      // (ground-cover.js tests a plant against this: asked first here, most are turned away before any lookup)

/** What stands at (x, z). `at`: { road(x, z) metres to the road's line (99: far), vegetationAt, heightAt, cover(x, z) 0–1 forest, wet(x, z) water or paving, blocked(x, z) a house or a town street } — pure. */
export function planner(cfg, at) {
  const set = (K) => { const L = Object.entries(K || {}).filter(([k]) => SCRUB[k]), sum = L.reduce((a, [, w]) => a + w, 0) || 1; return L.map(([k, w]) => [k, w / sum]); }, low = set(cfg.kinds), high = cfg.high ? set(cfg.high.kinds) : null, edge = cfg.edge ? set(cfg.edge) : null, o = { d: 0, cell: 0, h: 1, w: 1, tint: [1, 1, 1] }, size = cfg.size ?? 1, site = sites(at);
  return (x, z) => {
    // it comes in drifts of one kind, thick in some places, nothing in others
    const drift = soft(x / 46, z / 46) * .62 + soft(x / 15 + 40, z / 15) * .38; let p = Math.max(0, Math.min(1, (drift - .32) * 2.8)); if (chance(x, z) > (edge ? 1 : p * 1.7)) return 0;
    // (a wood's edge: where its cover thins from closed to open, and along the road under the trees: bushes and young trees, thick)
    const v = site(x, z), lc = v.lc, rr = edge && v.cover > .15 ? at.road(x, z) : 99, rim = !edge || v.cover < .12 ? 0 : Math.max(Math.max(0, 1 - Math.abs(v.cover - .4) / .34), rr > 7 && rr < 20 ? Math.min(.85, v.cover * 1.2) * (1 - Math.abs(rr - 12) / 14) : 0); if (edge) p = Math.max(p * .65, rim * (.45 + drift)); if (v.wet || lc === 5 && hash(x, z, 21) > .2 || lc === 10 || lc === 11 || lc === 9 || lc === 12 || v.slope > 1.15 || v.ice) return 0;
    const d = at.road(x, z); if (d < 6.8 || at.blocked(x, z)) return 0; const y = at.heightAt(x, z); if (cfg.maxM && y > cfg.maxM) return 0;
    p *= (1 - v.cover * .45) * (lc === 4 || lc === 13 ? .75 : 1) * (lc === 6 ? 1.35 : 1) * (.75 + .5 * Math.min(1, v.slope * 1.6)); if (d < 11) p *= .5;
    if (p < .04) return 0; const L = rim > .25 && hash(x, z, 31) < rim ? edge : high && y + (drift - .5) * 160 > cfg.high.fromM ? high : low; let t = soft(x / 34 + 91, z / 34 - 17) * .72 + hash(x, z, 6) * .28, k = 0; while (k < L.length - 1 && (t -= L[k][1]) > 0) k++; if (!L.length) return 0;
    const [cell, w, h] = SCRUB[L[k][0]], s = size * (.85 + .8 * hash(x, z, 8) ** 2), tone = .82 + .34 * hash(x, z, 12), dry = (soft(x / 70 - 9, z / 70) - .5) * .3; o.d = Math.min(1, p); o.cell = cell; o.w = w * s; o.h = h * s; o.tint[0] = tone * (1 + dry); o.tint[1] = tone; o.tint[2] = tone * (1 - dry); return o;
  };
}
/** The stones: on steeper and higher ground more, in spills. */
export function stonePlanner(cfg, at, color) {
  const o = { d: 0, cell: 0, h: 1, w: 1, tint: [0, 0, 0] }, c = new THREE.Color(color), k = cfg.stones ?? .5, site = sites(at);
  return (x, z) => { const spill = soft(x / 21 + 7, z / 21) * .6 + soft(x / 7, z / 7 + 3) * .4; if (spill < .42 || chance(x, z) > (spill - .42) * 2.6 * 2 * k) return 0; const v = site(x, z), lc = v.lc; if (v.wet || lc === 5 || lc === 10 || lc === 11 || v.slope > 1.3) return 0; const d = at.road(x, z); if (d < 5.4 || at.blocked(x, z)) return 0;
    const p = Math.max(0, spill - .42) * 2.6 * (.35 + Math.min(1, v.slope * 1.8) + (lc === 7 || lc === 8 ? .6 : 0)) * k * (1 - v.cover * .6); if (p < .03) return 0;
    const s = .22 + 1.05 * hash(x, z, 8) ** 4 * (d < 9 ? .5 : 1), q = .78 + .4 * hash(x, z, 12); o.d = Math.min(1, p); o.w = s * 1.1; o.h = s * (.7 + .5 * hash(x, z, 15)); o.tint[0] = c.r * q; o.tint[1] = c.g * q; o.tint[2] = c.b * q; return o; };
}
const TUFT = { balanced: [44, 3.4], high: [58, 4.4], ultra: [64, 5] };
export function tuftPlanner(cfg, at) {
  const o = { d: 0, cell: 0, h: 1, w: 1, tint: [0, 0, 0] }, T = cfg.tuftTint || [.6, .68, .42], m = Math.max(...T), k = cfg.tufts ?? .8, arid = T[0] > T[1], site = sites(at);
  return (x, z) => {
    const n = soft(x / 5.5, z / 5.5) * .6 + soft(x / 19, z / 19 + 8) * .4, p0 = Math.min(1, Math.max(0, n - .24) * 2.6) * k; if (chance(x, z) > p0) return 0; const v = site(x, z), lc = v.lc; if (v.wet || lc === 5 || lc === 10 && hash(x, z, 23) > .55 || lc === 11 || lc === 7 || v.slope > .95) return 0;      // (in a village the gardens and edges: thinner)
    const p = p0 * (1 - .4 * v.cover) * (1 - Math.min(1, Math.max(0, v.slope - .4) / .4) * .9); if (p < .05 || chance(x, z) > p || cfg.tuftMaxM && at.heightAt(x, z) > cfg.tuftMaxM + (n - .5) * 160 || at.road(x, z) < 5 || at.blocked(x, z)) return 0;
    // short turf, long grass where it is damp or left, a patch of clover; on dry ground bunches and cheat grass
    const dry = soft(x / 31 + 5, z / 31) - .5, q = (.72 + .34 * n) / m, kind = soft(x / 9 + 60, z / 9) * .7 + hash(x, z, 17) * .3, long = arid ? kind > .4 : kind > .62; o.cell = long ? (arid ? 14 : 13) : !arid && kind < .3 ? 15 : arid ? 14 : 12;
    const s = .8 + .6 * hash(x, z, 8); o.d = p; o.w = (long ? .85 : .72) * s; o.h = (long ? arid ? .55 : .7 : .42) * s * (.7 + n * .6); o.tint[0] = T[0] * q * (1 + dry * .4); o.tint[1] = T[1] * q; o.tint[2] = T[2] * q * (1 - dry * .4); return o;
  };
}

export class Scrub {
  constructor(parent, cfg, at, { quality = 'balanced', rock = '#9a9184', uTime = { value: 0 }, msaa = false } = {}) {
    this.layers = []; const low = quality === 'low', R = (cfg.reachM || 1) * REACH[quality], has = Object.keys(cfg.kinds || {}).length || cfg.high, f = (o) => this.layers.push(new GroundCover({ parent, sliceMs: low ? .5 : .8, ...o }));
    if (has && cfg.perHa !== 0) f({ material: plantMaterial(msaa), geometry: plantGeometry(), isGrass: planner(cfg, at), heightAt: at.heightAt, density: (cfg.perHa ?? 130) / 1e4 * 5.5 * (low ? .6 : 1), radius: R, depthSort: false, fade: { from: R * .72 }, name: 'Scrub' });
    if ((cfg.stones ?? .5) > 0) f({ material: stoneMaterial(), geometry: stoneGeometry(), isGrass: stonePlanner(cfg, at, cfg.stoneColor || rock), heightAt: at.heightAt, density: low ? .025 : .055, radius: R * .5, depthSort: false, fade: { from: R * .32 }, name: 'Scrub stones' });
    if ((cfg.tufts ?? .8) > 0 && TUFT[quality]) f({ material: plantMaterial(msaa, uTime), geometry: plantGeometry(), isGrass: tuftPlanner(cfg, at), heightAt: at.heightAt, density: TUFT[quality][1], radius: TUFT[quality][0], fade: { thin: [TUFT[quality][0] * .35, TUFT[quality][0] * .95] }, name: 'Meadow tufts' });
  }
  /** One layer a frame, so no two are planted or rewritten in the same one (all at once the first time, behind the loading screen). */
  tick(camera) { const p = camera.position || camera, n = this._n = (this._n || 0) + 1, L = this.layers; L.forEach((l, i) => { if (!l._at || n % L.length === i) l.tick(p, undefined, camera.matrixWorld ? camera : null); }); }
  dispose() { for (const l of this.layers) l.dispose(); this.layers = []; }
}
