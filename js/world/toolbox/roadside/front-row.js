// The front row (country routes): the regions' own houses (tools/blender/fronts → models/fronts/<set>.json, listed in ../city/front-models.js) in the
// place of the map's buildings nearest the road. [route polish 4, 17 Dec 2026 — the owner: "New Blender models by region" for the buildings nearest the road]
//
//   const plan = planFrontRow(footprintPlan.buildings, index, { sets, config, heightAt })   pure → { keep, place }
//   const row = new FrontRow(parent, kits, plan.place, { heightAt, trim, night, low })       row.tick(camera) · row.dispose()
//
// A footprint near the road takes the model that fits it with the least stretch , its front to the road; a long one is split
// into a row; wall-to-wall neighbours get the models made for that; heights follow the scene's own styles (minFloors) and the map's levels. What fits
// nothing stays with the building kit. Three levels of detail by distance, one draw call each a model; the walls take one of the model's colours.
import * as THREE from '../../../../vendor/three.js';
import { FRONT_MODELS } from '../city/front-models.js';
import { resolveStyle } from '../structures/buildings/presets.js';
import { withTrimSheet } from '../materials/trim-sheet.js';
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

const ROAD_HALF = 3.5, FAR = Infinity;
/** The sets a country's routes draw on (a route's own first). */
const SETS = { belgium: ['nord'], romania: ['al'], france: ['fr'], italy: ['it'], spain: ['es'], greece: ['gr'], norway: ['no'], switzerland: ['al'], austria: ['al'], japan: ['jp'], australia: ['au'], newzealand: ['nz'], southafrica: ['za'], chile: ['nz'], argentina: ['nz', 'au'], morocco: ['ma'], peru: ['an'], bolivia: ['an'], colombia: ['co', 'an'] };
const ROUTE_SETS = { roubaix: ['nord'], paris: ['paris'], madrid: ['madrid'], santorini: ['cyc'], sydney: ['au', 'sydney'], tokyo: ['jp', 'tokyo'], athens: ['gr', 'athens'], trecime: ['al'], stelvio: ['al'], queenstown: ['nz'], lavaux: ['al'], tourmalet: ['al'] };
/** …and what a route has none of: Lavaux's wine villages are stone and plaster, no chalets. */
// [route audit, 23 Dec 2026] Provence's farmhouses stood in Flanders, on Lake Geneva and under the Tourmalet, Sydney's terraces in Queenstown: each now draws on its own set.
const ROUTE_WITHOUT = { lavaux: /chalet|bauernhaus|stadel|mas$/, tourmalet: /chalet|bauernhaus|stadel|gasthof|vigneron/, sacalobra: /caserio|casona/ };
export const frontWithout = (id = '') => ROUTE_WITHOUT[Object.keys(ROUTE_WITHOUT).find((k) => String(id).startsWith(k))] || null;
export const frontSets = (country, id = '', scene = {}) => scene.frontRow === false ? [] : scene.frontRow?.sets || ROUTE_SETS[Object.keys(ROUTE_SETS).find((k) => String(id).startsWith(k))] || SETS[country] || [];

const h01 = (a, b) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
const area = (p) => { let a = 0; for (let i = 0; i < p.length; i++) { const [x, z] = p[i], [u, w] = p[(i + 1) % p.length]; a += x * w - u * z; } return Math.abs(a / 2); };
const inside = (x, z, pts) => { let c = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [a, b] = pts[i], [d, e] = pts[j]; if ((b > z) !== (e > z) && x < (d - a) * (z - b) / (e - b) + a) c = !c; } return c; };

/** The smallest rectangle round a footprint: centre, its long axis (u), sizes along and across it, and how much of it is filled. */
export function boxOf(pts) {
  let best = null;
  for (let i = 0; i < pts.length; i++) {
    const [a, b] = pts[i], [c, d] = pts[(i + 1) % pts.length], L = Math.hypot(c - a, d - b); if (L < .4) continue;
    const ux = (c - a) / L, uz = (d - b) / L; let u0 = FAR, u1 = -FAR, v0 = FAR, v1 = -FAR;
    for (const [x, z] of pts) { const u = x * ux + z * uz, v = -x * uz + z * ux; u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v); }
    const A = (u1 - u0) * (v1 - v0);
    if (!best || A < best.A - .01) { const cu = (u0 + u1) / 2, cv = (v0 + v1) / 2; best = { A, x: cu * ux - cv * uz, z: cu * uz + cv * ux, ux, uz, w: u1 - u0, d: v1 - v0 }; }
  }
  return best && { ...best, fill: area(pts) / best.A };
}

/** A ragged plan (an L, a court): the part of its box along the front that is mostly house. → its depth, or 0 */
function frontDepth(pts, o, fx, fz, W, D) {
  const rx = -fz, rz = fx;
  for (const k of [.72, .5, .34]) {
    let n = 0; for (let i = 0; i < 8; i++) for (let j = 0; j < 4; j++) { const u = ((i + .5) / 8 - .5) * W, v = D / 2 - (j + .5) / 4 * D * k; if (inside(o.x + rx * u + fx * v, o.z + rz * u + fz * v, pts)) n++; }
    if (n >= 27) return D * k;
  }
  return 0;
}

const SKIP = ['church', 'chapel', 'ruin', 'industrial', 'public', 'greenhouse'], CITY = ['house', 'commercial', 'hotel', 'apartments'];

export function planFrontRow(buildings, index, { sets = [], config = {}, without = null, reachM = 27, heightAt = () => 0, why = null, from = FRONT_MODELS } = {}) {   // (from: another list of models, as city/homes.js has)
  const models = Object.entries(from).filter(([n, m]) => sets.includes(m.set) && !without?.test(n)).map(([name, m]) => ({ name, ...m }));
  if (!models.length || !buildings?.length) return { keep: buildings || [], place: [] };
  const styles = (config.buildingKit?.styles || []).map(resolveStyle), opt = typeof config.frontRow === 'object' ? config.frontRow : {}, tallest = Math.max(...models.map((m) => m.floors));
  const grid = new Map(), G = 25, cell = (x, z) => `${Math.floor(x / G)},${Math.floor(z / G)}`;
  for (const b of buildings) { const k = cell(b.x, b.z); (grid.get(k) || grid.set(k, []).get(k)).push(b); }
  const around = (x, z, n = 1) => { const out = [], i = Math.floor(x / G), j = Math.floor(z / G); for (let a = -n; a <= n; a++) for (let b = -n; b <= n; b++) out.push(...(grid.get(`${i + a},${j + b}`) || [])); return out; };
  const keep = [], place = [], last = [], leave = (b, reason) => { keep.push(b); why?.(b, reason); };
  for (const b of buildings) {
    if (opt.skip?.some(([f, t]) => b.s >= f && b.s <= t) || SKIP.includes(b.kind) || b.name && !CITY.includes(b.kind) && b.r > 16) { leave(b, 'kind'); continue; }
    let near = FAR; for (const [x, z] of b.pts) { const n = index.nearest(x, z, reachM); if (n && n.d < near) near = n.d; }
    const mid = near < FAR ? index.nearest(b.x, b.z, 90) : null; if (!mid) { leave(b, 'far'); continue; }
    const o = boxOf(b.pts); if (!o || Math.max(o.w, o.d) < 5.4 || Math.min(o.w, o.d) < 3.3 || Math.max(o.w, o.d) > 190) { leave(b, 'size'); continue; }
    // its front: the side that looks most toward the road
    const tx = index.xs[mid.i] - o.x, tz = index.zs[mid.i] - o.z, axes = [[o.ux, o.uz, o.d, o.w], [-o.ux, -o.uz, o.d, o.w], [-o.uz, o.ux, o.w, o.d], [o.uz, -o.ux, o.w, o.d]];
    const [fx, fz, W, D0] = axes.reduce((p, q) => (q[0] * tx + q[1] * tz > p[0] * tx + p[1] * tz ? q : p)), rx = -fz, rz = fx;   // r: along the front
    const D = o.fill >= .66 ? D0 : frontDepth(b.pts, o, fx, fz, W, D0); if (D < 3.3) { leave(b, 'ragged'); continue; }
    const ox = o.x + fx * (D0 - D) / 2, oz = o.z + fz * (D0 - D) / 2;   // (the middle of what is used)
    const hood = around(b.x, b.z, W > 40 ? 2 : 1), taken = (x, z) => hood.some((n) => n !== b && inside(x, z, n.pts)), side = (s, off) => [.2, .5, .8].some((q) => taken(ox + rx * s * (W / 2 + off) + fx * D * (q - .5), oz + rz * s * (W / 2 + off) + fz * D * (q - .5)));
    const L = side(-1, .7), R = side(1, .7), row = L || R, dense = hood.length > 14 || row && hood.length > 7;
    const style = styles.find((s) => b.s >= s.fromM && b.s < s.toM), said = b.levels > 0 ? b.levels : b.height > 4 ? Math.round(b.height / 3.1) : 0, min = !said && style?.minFloors && near < style.minFloors.withinM && o.w * o.d > 45 ? style.minFloors.n : 0;
    // (nothing said in a street of towers: the street's least, and some above it)
    const floors = (said > tallest && said <= tallest * 1.65 ? tallest : said) || (min >= 6 && W > 13 ? Math.min(style.maxFloors || 99, Math.round(min * (1 + .9 * h01(b.x * .31, b.z) ** 2))) : min) || (['apartments', 'hotel'].includes(b.kind) ? 3 : 0);
    if (floors > tallest * 1.3) { leave(b, 'too tall'); continue; }
    // an open end in a close street is a corner: a house with its corner cut, on that side
    const open = (s) => dense && !(s < 0 ? L : R) && ![3, 6, 9].some((d) => side(s, d)), ends = { L: open(-1), R: open(1) };
    const fits = (w, d, seg, splitRow, loose = 0, at = 'one') => {
      let best = null;
      for (const m of models) {
        const sx = w / m.size[0], sz = Math.max(.58, Math.min(1.4, d / m.size[1])), deep = m.size[1] * sz - d, tall = m.floors >= 8; if (sx < .72 - .12 * loose || sx > 1.32 + .16 * loose || deep > 6.5) continue;   // (a shallow plan: the house reaches back over what stands behind it, unseen from the road)
        if ((row || splitRow) && !m.row) continue;
        if (m.corner && !(ends[m.corner] && (at === 'one' || at === m.corner))) continue;
        let sy = 0;
        if (tall) { if (!floors) continue; const k = (floors * 3.4 + 1.5) / m.h; if (k < .76 || k > 1.32 || m.floors < min * .8) continue; sy = k; }
        else if (floors ? Math.abs(m.floors - floors) > (floors >= 4 ? 1.5 : 1) + .5 * loose || m.floors < min - 1 : m.cls === 'town' && !(splitRow && m.floors < 4) && !(dense && h01(b.x, b.z) < .8)) continue;
        if (m.cls === 'shop' && (near > 11 || !dense || h01(b.z, b.x + seg) > .45)) continue;
        if (!floors && (m.floors > 4 || m.floors > 3 && (!dense || h01(b.z * .7, b.x) > .3))) continue;   // (nothing known of it: no tower in a village)
        const twin = last.reduce((v, q) => v + (q.name === m.name && Math.hypot(q.x - o.x, q.z - o.z) < 70 ? .35 : 0), 0);
        const score = 1.2 * Math.abs(Math.log(sx)) + .6 * Math.abs(Math.log(sz)) + (sy ? .7 * Math.abs(Math.log(sy)) : 0) + .05 * Math.max(0, deep) + Math.min(1, twin) + h01(b.x + m.name.length * 7.3 + seg * 3.1, b.z + m.h) * .5 / m.w + (!row && !splitRow && m.row && !m.corner ? .12 : 0) - (m.corner ? .55 : 0);
        if (!best || score < best.score) best = { m, sx, sz, sy, score };
      }
      return best;
    };
    const put = [];
    const one = fits(W, D, 0, false) || (W < 19 ? fits(W, D, 0, false, 1) : null);   // (next to none fits: a little more stretch)
    if (one) put.push({ ...one, off: 0 });
    else if (W > 19) {   // a long one: a row of houses, or of towers
      const widths = floors >= 8 ? [24, 20, 28] : floors >= 5 ? [20, 16, 12] : [10, 14, 17, 24];
      for (const n of widths.map((w) => Math.round(W / w))) {
        if (n < 2 || n > 9) continue; const seg = []; for (let i = 0; i < n; i++) { const f = fits(W / n, D, i + 1, true, 0, i === 0 ? 'L' : i === n - 1 ? 'R' : 'mid'); if (f) { seg.push({ ...f, off: (i - (n - 1) / 2) * W / n }); last.push({ name: f.m.name, x: o.x, z: o.z }); } }
        if (seg.length === n) { put.push(...seg); break; }
      }
    }
    if (!put.length) { leave(b, 'no model'); continue; }
    const lay = (back) => put.map(({ m, sx, sz, sy, off }) => {
      const dd = m.size[1] * sz, fo = (D - dd) / 2 - back, x = ox + rx * off + fx * fo, z = oz + rz * off + fz * fo, front = heightAt(x + fx * dd / 2, z + fz * dd / 2), y = Math.max(front, heightAt(x, z) - 3.2), t = m.tints;
      return { asset: m.name, x, z, y, rot: Math.atan2(-fx, -fz), sx, sz, sy: sy || Math.max(.93, Math.min(1.07, Math.sqrt(sx * sz))), tint: t.length ? t[Math.floor(h01(x * .7, z * 1.3) * t.length) % t.length] : '#ffffff', w: W / put.length, d: dd, fx, fz, s: b.s, r: b.r };
    });
    // clear of the road: its corners stay off the carriageway and its edge (stepped back up to 3 m where the map's plan stands too near)
    const out = [0, 1, 2, 3].map(lay).find((ps) => !ps.some((p) => [-.5, 0, .5].some((q) => [.5, 0, -.5].some((e) => index.nearest(p.x + fx * (p.d * e + .6 * e) + rx * q * p.w, p.z + fz * (p.d * e + .6 * e) + rz * q * p.w, ROAD_HALF + 1.3)))));
    if (!out) { leave(b, 'road'); continue; }
    for (const p of out) { place.push(p); last.push({ name: p.asset, x: p.x, z: p.z }); } if (last.length > 24) last.splice(0, last.length - 24);
  }
  return { keep, place, opt };
}

/** A left corner: the right one's geometry mirrored. */
function mirrored(g) {
  const out = new THREE.BufferGeometry(), N = g.attributes.position.count, idx = (i) => (i % 3 === 1 ? i + 1 : i % 3 === 2 ? i - 1 : i);   // (the winding turned round)
  for (const [n, a] of Object.entries(g.attributes)) {
    const k = a.itemSize, b = new a.array.constructor(N * k); for (let i = 0; i < N; i++) for (let j = 0; j < k; j++) b[i * k + j] = a.array[idx(i) * k + j];
    if (n === 'position' || n === 'normal') for (let i = 0; i < N; i++) b[i * k] = -b[i * k];
    out.setAttribute(n, new THREE.BufferAttribute(b, k, a.normalized));
  }
  for (const n of ['osTrim', 'fx']) { const a = g.userData[n]; if (a) { const b = new a.constructor(N); for (let i = 0; i < N; i++) b[i] = a[idx(i)]; out.userData[n] = b; } }
  return out;
}

const FX_V = /* glsl */`
  attribute float aFx; flat varying float vFx; flat varying float vFxR; varying vec3 vFxP; varying vec3 vFxN;
`;
const FX_F = /* glsl */`
  ${HASH_GLSL}
  flat varying float vFx; flat varying float vFxR; varying vec3 vFxP; varying vec3 vFxN; uniform float uFxNight;
`;
// boards, upright boards, corrugated iron: lines a centimetre or two wide, gone when a pixel covers half a board
const FX_COLOR = /* glsl */`
  vec3 fxDx = dFdx(vFxP), fxDy = dFdy(vFxP);
  if (vFx > 1.5 && vFx < 7.5) {
    vec3 n = normalize(vFxN); bool up = vFx < 2.5 || vFx > 4.5; bool iron = vFx > 3.5 && vFx < 4.5;
    vec3 t = abs(n.y) > .97 ? vec3(1., 0., 0.) : normalize(cross(vec3(0., 1., 0.), n));
    vec3 ax = up && abs(n.y) < .6 ? vec3(0., 1., 0.) : t;
    float p = iron ? .19 : .165, c = dot(vFxP, ax) / p, w = (abs(dot(fxDx, ax)) + abs(dot(fxDy, ax))) / p, k = 1. - smoothstep(.22, .6, w);
    if (iron) diffuseColor.rgb *= 1. + .16 * sin(c * 6.2832) * k;
    else {
      float f = fract(c), line = 1. - smoothstep(.0, .13 + w, f) * 1.; float b = hw21(vec2(floor(c), vFxR * 91.7));
      diffuseColor.rgb *= 1. - (.34 * line + .1 * (b - .5)) * k;
    }
  }
`;
const FX_GLOW = /* glsl */`
  if (vFx > 7.5 && uFxNight > 0.) {
    float q = hw21(vec2(vFx * 3.1, vFxR * 157.3)); bool shop = vFx < 11.5; float on = shop ? 1. : step(q, .46), b = fract(q * 23.7);
    totalEmissiveRadiance += mix(vec3(.95, .6, .26), vec3(.95, .74, .42), fract(q * 7.)) * on * uFxNight * (shop ? .5 : .16 + .6 * b * b);
  }
`;

export function frontMaterial(trim, night) {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .86, metalness: 0 });
  if (trim) withTrimSheet(m, 'place');
  const prev = m.onBeforeCompile, key = trim ? m.customProgramCacheKey() : '';
  m.onBeforeCompile = (sh, r) => {
    if (trim) prev.call(m, sh, r);
    sh.uniforms.uFxNight = { value: night };
    sh.vertexShader = sh.vertexShader.replace(anchor('#include <common>'), `#include <common>\n${FX_V}`)
      .replace(anchor('#include <color_vertex>'), `#include <color_vertex>
        #if defined(USE_COLOR) && defined(USE_INSTANCING_COLOR)
        vColor.rgb = color.rgb * (aFx > .5 && aFx < 3.5 ? instanceColor.rgb : vec3(1.));   // (the colour is the walls' alone: frames, roofs and glass keep theirs)
        #endif
        vFx = aFx; vFxR = 0.; vFxN = normal; vFxP = position;
        #ifdef USE_INSTANCING
        vFxR = fract(instanceMatrix[3].x * .137 + instanceMatrix[3].z * .311); vFxP = position * vec3(length(instanceMatrix[0].xyz), length(instanceMatrix[1].xyz), length(instanceMatrix[2].xyz));
        #endif`);
    sh.fragmentShader = sh.fragmentShader.replace(anchor('#include <common>'), `#include <common>\n${FX_F}`)
      .replace(anchor('#include <color_fragment>'), `#include <color_fragment>\n${FX_COLOR}`)
      .replace(anchor('#include <emissivemap_fragment>'), `#include <emissivemap_fragment>\n${FX_GLOW}`);
  };
  m.customProgramCacheKey = () => `${key}|front-row-1`;
  return m;
}

export class FrontRow {
  constructor(parent, kits, place, { heightAt = () => 0, trim = false, night = 0, low = false, reachM = 2600 } = {}) {
    this.group = new THREE.Group(); this.group.name = 'Front row (regional houses)'; parent.add(this.group);
    this.material = frontMaterial(trim, night); this.lodM = low ? [22, 110] : [60, 190]; this.reachM = low ? Math.min(reachM, 1200) : reachM; this.sets = []; this.t = 0; this.cam = new THREE.Vector3();
    const by = new Map(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), feet = [], c = new THREE.Color();
    const made = new Map(), geo = (n, lod = '') => { const of = FRONT_MODELS[n]?.mirror; if (!of) return kits.get(n + lod); const k = n + lod; if (!made.has(k)) { const g = kits.get(of + lod); made.set(k, g && mirrored(g)); } return made.get(k); };
    for (const p of place) {
      if (!geo(p.asset)) continue;
      const m = new THREE.Matrix4().compose(new THREE.Vector3(p.x, p.y, p.z), q.setFromAxisAngle(up, p.rot), new THREE.Vector3(p.sx, p.sy, p.sz));
      (by.get(p.asset) || by.set(p.asset, []).get(p.asset)).push({ m, x: p.x, z: p.z, c: new THREE.Color(p.tint) });
      let low_ = FAR; for (const a of [-.48, 0, .48]) for (const b of [-.48, 0, .48]) low_ = Math.min(low_, heightAt(p.x + p.fx * p.d * a - p.fz * p.w * b, p.z + p.fz * p.d * a + p.fx * p.w * b));
      const drop = p.y - low_; if (drop > .8) feet.push(new THREE.Matrix4().compose(new THREE.Vector3(p.x, p.y + .1 - (drop + .6) / 2, p.z), q, new THREE.Vector3(p.w * .97, drop + .6, p.d * .97)));
    }
    for (const [asset, items] of by) {
      const meshes = ['', '-lod1', '-lod2'].map((lod, k) => {
        const g = geo(asset, lod); if (!g) return null;
        if (!g.attributes.aFx) {
          const N = g.attributes.position.count, P = g.attributes.position, t = g.userData.osTrim, f = g.userData.fx, a = new Float32Array(N * 2), b = new Float32Array(N);
          for (let i = 0; i < N; i++) { if (t) { a[i * 2] = (t[i] & 15) + (t[i] >> 4) * 17 / 256; a[i * 2 + 1] = P.getY(i); } if (f) b[i] = f[i]; }
          if (trim) g.setAttribute('aTS', new THREE.BufferAttribute(a, 2)); g.setAttribute('aFx', new THREE.BufferAttribute(b, 1));
        }
        const im = new THREE.InstancedMesh(g, this.material, items.length); im.setColorAt(0, c); im.name = `Front ${asset} LOD ${k}`; im.count = 0; im.frustumCulled = true;
        im.castShadow = k < 2; im.receiveShadow = true; this.group.add(im); return im;
      });
      this.sets.push({ asset, items, meshes });
    }
    if (feet.length) {
      const g = new THREE.BoxGeometry(1, 1, 1), n = g.attributes.position.count, col = new Float32Array(n * 3), a = new Float32Array(n * 2);
      for (let i = 0; i < n; i++) { col.set([.25, .232, .2], i * 3); a[i * 2] = 15 + 3 * 17 / 256; a[i * 2 + 1] = -1000; }   // (the sheet's rough stone, its courses by the world's height)
      g.setAttribute('color', new THREE.BufferAttribute(col, 3)); if (trim) g.setAttribute('aTS', new THREE.BufferAttribute(a, 2)); g.setAttribute('aFx', new THREE.BufferAttribute(new Float32Array(n), 1));
      const im = new THREE.InstancedMesh(g, this.material, feet.length); feet.forEach((m, i) => im.setMatrixAt(i, m)); im.name = 'Front row footings'; im.castShadow = im.receiveShadow = true; im.computeBoundingSphere(); this.group.add(im); this.feet = im;
    }
    this.count = place.length;
  }

  tick(camera, force = false) {
    if (!force && (this.t++ % 20)) return;
    if (camera) this.cam.copy(camera.position);
    for (const s of this.sets) {
      const n = [0, 0, 0];
      for (const it of s.items) {
        const d = Math.hypot(it.x - this.cam.x, it.z - this.cam.z); if (d > this.reachM) continue;
        const k = d < this.lodM[0] ? 0 : d < this.lodM[1] ? 1 : 2, im = s.meshes[k]; if (!im) continue;
        im.setMatrixAt(n[k], it.m); im.setColorAt(n[k]++, it.c);
      }
      s.meshes.forEach((im, k) => { if (!im) return; im.count = n[k]; im.visible = n[k] > 0; if (n[k]) { im.instanceMatrix.needsUpdate = im.instanceColor.needsUpdate = true; im.computeBoundingSphere(); } });
    }
  }

  dispose() { for (const s of this.sets) for (const im of s.meshes) im && (im.geometry.dispose(), im.dispose()); if (this.feet) { this.feet.geometry.dispose(); this.feet.dispose(); } this.material.dispose(); this.group.removeFromParent(); }
}
