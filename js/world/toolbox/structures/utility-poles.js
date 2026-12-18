// Toolbox: utility poles by region, and where a line of them belongs. [route polish 1, 17 Dec 2026] (owner: "Powerlines with no
// poles"; "Regional poles and remove them where they add nothing") The poles used to be a model of two plant packs (northeast,
// andes): a route with any other pack drew its wires with nothing under them — 24 routes. Now every route has a pole.
//
//   "poles": { "side", "spacingM", "lateralM", "fromM", "toM", "style": "timber", "where": "lived" | "all" }
//     style: POLE_STYLES; without one, the country's own (STYLE_OF_PACK, by the scene's first pack)
//     where: "lived" (default) keeps the line by houses and farmland and leaves wild country without; "all" keeps all of it
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { Builder, M, cyl, box } from '../core/model-builder.js';

/** What a pole is built like. wireY: the wires' height over the pole's foot; wires: their places across the road (m). */
export const POLE_STYLES = {
  timber:    { wood: '#6a5846', arm: '#5c4a39', cap: '#bfc5c0', h: 10, r: [.11, .16], arms: [[9.1, 2.2]], wires: [-1, 0, 1], wireY: 9.35 },             // a brown pole with one crossarm
  nordic:    { wood: '#8a7a66', arm: '#77695a', cap: '#3f4a44', h: 9, r: [.1, .15], arms: [[8.35, 1.7]], wires: [-.75, 0, .75], wireY: 8.6 },            // greyed pine, a short arm
  weathered: { wood: '#9a8d7c', arm: '#857866', cap: '#c9c4b6', h: 10.5, r: [.11, .17], arms: [[9.6, 2.6]], wires: [-1.15, 0, 1.15], wireY: 9.85 },      // sun-bleached hardwood, a wide arm
  concrete:  { wood: '#b3aea2', arm: '#8d8f8e', cap: '#7c5a44', h: 10, r: [.13, .21], arms: [[9.15, 1.8]], wires: [-.8, 0, .8], wireY: 9.4 },            // a pale spun-concrete column, a steel arm
  japan:     { wood: '#a9aaa6', arm: '#8b8f90', cap: '#e4e2da', h: 11.5, r: [.12, .2], arms: [[10.7, 1.8], [9.6, 1.5]], wires: [-.8, 0, .8], wireY: 10.95, low: [7.2, 6.9], can: 2 },   // two arms, transformers, the telephone lines lower down
};
const STYLE_OF_PACK = { norge: 'nordic', aotearoa: 'weathered', southern: 'weathered', kaap: 'weathered', maghreb: 'concrete', pacific: 'weathered', formosa: 'concrete', manx: 'timber', japan: 'japan', italia: 'concrete', alps: 'timber', france: 'concrete' };
/** The style a scene's poles have. (Greece, Spain and France list "alps" first: their own pack decides.) */
export function poleStyle(config) {
  const packs = config.packs || [];
  if (POLE_STYLES[config.poles?.style]) return config.poles.style;
  const own = packs.find((p) => p !== 'alps' && STYLE_OF_PACK[p]);
  return own ? STYLE_OF_PACK[own] : 'timber';
}

export function poleGeometry(style) {
  const S = POLE_STYLES[style], b = new Builder();
  b.add(cyl(S.r[0], S.r[1], S.h + .6, 8), M(0, -.6, 0), S.wood);
  for (const [k, [y, w]] of S.arms.entries()) {
    b.add(box(w + .3, .12, .12), M(0, y, 0), S.arm);
    if (!k) for (const x of S.wires) b.add(cyl(.05, .06, .22, 6), M(x, S.wireY - .2, 0), S.cap);
  }
  if (S.can) for (let k = 0; k < S.can; k++) b.add(cyl(.24, .24, .75, 8), M(k ? -.42 : .42, 8.3, 0), '#9ea3a3');   // the transformers
  return b.build();
}

/**
 * Which poles of a planned line stand: [{ x, z } | null] → [bool]. By a house (within houseM) or a mapped field; a short break
 * in a line is bridged, a few poles on their own are left out.
 */
export function livedPoles(poles, { buildings = [], fieldAt = () => false, houseM = 150, gap = 4, run = 4 } = {}) {
  const cell = houseM, grid = new Map();
  for (const b of buildings) { const k = `${Math.floor(b.x / cell)},${Math.floor(b.z / cell)}`; (grid.get(k) || grid.set(k, []).get(k)).push(b); }
  const house = (p) => { const i = Math.floor(p.x / cell), j = Math.floor(p.z / cell);
    for (let a = -1; a <= 1; a++) for (let c = -1; c <= 1; c++) for (const b of grid.get(`${i + a},${j + c}`) || []) if (Math.hypot(b.x - p.x, b.z - p.z) < houseM) return true;
    return false; };
  const keep = poles.map((p) => !!p && (house(p) || fieldAt(p.x, p.z)));
  const runs = (want, f) => { for (let i = 0; i < keep.length;) { if (keep[i] !== want) { i++; continue; } let j = i; while (j < keep.length && keep[j] === want) j++; f(i, j); i = j; } };
  runs(false, (i, j) => { if (i > 0 && j < keep.length && j - i <= gap) keep.fill(true, i, j); });
  runs(true, (i, j) => { if (j - i < run) keep.fill(false, i, j); });
  return keep.map((k, i) => k && !!poles[i]);
}

/**
 * Wires from segment ends [ax, ay, az, bx, by, bz, …]: ribbons turned to the camera, never under a pixel wide. GL's own lines
 * are one hard pixel, which the picture's later passes cut into dashes. A wire thinner than its ribbon is fainter instead, and
 * fades out with distance.
 */
export function makeWires(pts) {
  const n = pts.length / 6, pos = new Float32Array(n * 12), far = new Float32Array(n * 12), side = new Float32Array(n * 4), idx = [];
  for (let i = 0; i < n; i++) {
    const a = pts.slice(i * 6, i * 6 + 3), b = pts.slice(i * 6 + 3, i * 6 + 6), v = i * 4;
    for (let k = 0; k < 4; k++) { const at = k < 2 ? a : b; for (let c = 0; c < 3; c++) { pos[(v + k) * 3 + c] = at[c]; far[(v + k) * 3 + c] = b[c] - a[c]; } side[v + k] = k % 2 ? 1 : -1; }
    idx.push(v, v + 1, v + 2, v + 2, v + 1, v + 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('aDir', new THREE.BufferAttribute(far, 3)); g.setAttribute('aSide', new THREE.BufferAttribute(side, 1));
  g.setIndex(idx);
  const m = new THREE.MeshBasicMaterial({ color: '#45433f', transparent: true, alphaTest: .12, side: THREE.DoubleSide });   // (it writes its depth: without, the post passes blur and tint it as sky)
  const uH = { value: 720 }, size = new THREE.Vector2();
  m.onBeforeCompile = (s) => {
    s.uniforms.uWireH = uH;
    s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), `#include <common>
      attribute vec3 aDir; attribute float aSide; uniform float uWireH; varying float vWireE; varying float vWireA;`)
      .replace(anchor('#include <project_vertex>'), `#include <project_vertex>
      { vec3 wd = (modelViewMatrix * vec4(aDir, 0.)).xyz;
        vec3 wn = normalize(cross(normalize(wd), normalize(mvPosition.xyz)) + 1e-6);
        float d = length(mvPosition.xyz), px = 2. * d / (projectionMatrix[1][1] * uWireH);   // a pixel's size there, m
        float w = max(.022, px * 1.05);
        mvPosition.xyz += wn * aSide * w * .5; gl_Position = projectionMatrix * mvPosition;
        vWireE = aSide; vWireA = mix(.5, .8, clamp(.022 / w, 0., 1.)) * (1. - smoothstep(60., 190., d)); }`);
    s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nvarying float vWireE; varying float vWireA;')
      .replace(anchor('#include <color_fragment>'), '#include <color_fragment>\ndiffuseColor.a *= vWireA * (1. - smoothstep(.8, 1.3, abs(vWireE)));');
  };
  m.customProgramCacheKey = () => 'bf-wires-1';
  const mesh = new THREE.Mesh(g, m);
  mesh.onBeforeRender = (r) => { uH.value = r.getRenderTarget()?.height || r.getDrawingBufferSize(size).y; };
  return mesh;
}
