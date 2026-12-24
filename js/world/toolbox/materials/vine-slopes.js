// Vineyard terraces painted on the slopes in the version phones draw; and the map of where they lie, which the new engine reads too (js/engine/vine-terraces.js).
// Scene field "vineTerraces": { spots: [[lat, lon, radius m], …], stepM, leaf, leaf2, wall }. One picture read a pixel, no noise: walls along the contour, taken two, four, eight at a time with the distance. A route without the field keeps its shader as it was.
// [lavaux treatment, 24 Dec 2026]
import * as THREE from '../../../../vendor/three.js';

const CELL = 24, EDGE = 46, col = (h) => new THREE.Color(h);
/** Where they lie: { x0, z0, w, h (cells), cell, data (0–255) } from circles { x, z, r }, soft at the rim        pure */
export function vineMask(C) {
  const x0 = Math.min(...C.map((c) => c.x - c.r)) - CELL, z0 = Math.min(...C.map((c) => c.z - c.r)) - CELL, w = Math.ceil((Math.max(...C.map((c) => c.x + c.r)) + CELL - x0) / CELL) + 1, h = Math.ceil((Math.max(...C.map((c) => c.z + c.r)) + CELL - z0) / CELL) + 1, data = new Uint8Array(w * h);
  for (const c of C) for (let j = Math.max(0, Math.floor((c.z - c.r - z0) / CELL)); j <= Math.min(h - 1, Math.ceil((c.z + c.r - z0) / CELL)); j++) for (let i = Math.max(0, Math.floor((c.x - c.r - x0) / CELL)); i <= Math.min(w - 1, Math.ceil((c.x + c.r - x0) / CELL)); i++) {
    const v = Math.round(255 * Math.max(0, Math.min(1, (c.r - Math.hypot(x0 + i * CELL - c.x, z0 + j * CELL - c.z)) / EDGE))); if (v > data[j * w + i]) data[j * w + i] = v; }
  return { x0, z0, w, h, cell: CELL, data };
}
/** The mask at a place (0–1)        pure */
export function vineAt(K, x, z) { const i = Math.round((x - K.x0) / K.cell), j = Math.round((z - K.z0) / K.cell); return i < 0 || j < 0 || i >= K.w || j >= K.h ? 0 : K.data[j * K.w + i] / 255; }
/** What the older ground's shader is given: { key, uniforms, pars, color }, or null. bp the point, bfSlope 1 − the normal's height, as in surfaces.js */
export function vineSlopes(cfg, toLocal) {
  if (!cfg?.spots?.length) return null; const K = vineMask(cfg.spots.map(([la, lo, r]) => ({ ...toLocal(la, lo), r }))), t = new THREE.DataTexture(K.data, K.w, K.h, THREE.RedFormat); t.unpackAlignment = 1; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
  return { key: '-vines', texture: t, uniforms: { uVsM: { value: t }, uVsO: { value: new THREE.Vector4(K.x0 - K.cell / 2, K.z0 - K.cell / 2, 1 / (K.w * K.cell), 1 / (K.h * K.cell)) }, uVsS: { value: cfg.stepM ?? 2.6 }, cVsA: { value: col(cfg.leaf || '#6f8f2c') }, cVsB: { value: col(cfg.leaf2 || '#a3a83a') }, cVsW: { value: col(cfg.wall || '#cfc3a6') } },
    pars: 'uniform sampler2D uVsM; uniform vec4 uVsO; uniform float uVsS; uniform vec3 cVsA, cVsB, cVsW;',
    color: `{ vec2 vq = (bp.xz - uVsO.xy) * uVsO.zw; float vm = vq.x > 0. && vq.y > 0. && vq.x < 1. && vq.y < 1. ? smoothstep(.25, .6, texture2D(uVsM, vq).r) * smoothstep(.012, .03, bfSlope) : 0.; if (vm > .01) {
      float w = max(fwidth(bp.y) / uVsS, 1e-4), lod = max(0., log2(w * 6.)), k = exp2(floor(lod)), f = smoothstep(.2, .9, fract(lod)), a = max(w / k * 1.2, .02), ta = fract(bp.y / (uVsS * k)), tb = fract(bp.y / (uVsS * k * 2.));
      float wall = mix(smoothstep(0., a, ta) * (1. - smoothstep(.2, .2 + a, ta)), smoothstep(0., a * .5, tb) * (1. - smoothstep(.2, .2 + a * .5, tb)), f), plot = fract(floor(dot(bp.xz, vec2(.83, .56)) / 47.) * .618034), row = abs(fract((ta - .2) / .8 * 4.) - .5) * 2.;
      vec3 vc = mix(cVsA, cVsB, .15 + .6 * plot) * mix(.92, .74 + .36 * smoothstep(.1, .8, row), smoothstep(.09, .02, w)); diffuseColor.rgb = mix(diffuseColor.rgb, mix(vc, cVsW, wall * .8), vm); } }` };
}
