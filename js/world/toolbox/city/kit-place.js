// Any catalogued model on any map (visual rework, 6 Dec 2026). A route scene or a graph map's heroes JSON lists the kit
// files it needs ("kits": ["models/longvalley/coast.json", …]) and places models by id ("place": [{ asset, lat, lon |
// x, z, y, rot, scale }]). Every model in ASSETS.md (tools/asset_catalog.mjs) is placeable this way, whichever map it was
// made for: the Blender kits load through one loader (kit-loader.js), and this draws them — one instanced mesh per model
// and LOD (vertex-coloured, the kits' own colours), each placement on the ground where it stands, its LOD by distance.
//
//   const placed = placeKitAssets(kits, list, { toLocal: (lat, lon) => ({ x, z }), heightAt: (x, z) => y })
//   group.add(placed.group); placed.tick(camera) each frame (cheap: re-sorts every 20th call); placed.dispose()
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';
import { withTrimSheet, TRIM_CELL } from '../materials/trim-sheet.js';

// [route polish 4, 17 Dec] What needs no foundation: what stands on feet, floats, flies, lies on the ground or spans it, and animals
export const NO_FOOTING = /^hh_|arc|arch|bridge|bab$|gate|porta|boat|waka|rorbu|brygge|pier|balloon|fah|glider|helic|banner|flag|vlag|haki|torii|dune|snok|snow|stack|falls|cable|lift|treiler|skip|walvis|ferry|sail|yacht|hurtig|krans|finger|vrachos|huevo|turbine|cime|tind|peak|heli|segel|dampf|steamer|cruise|wharf|kaiki|naust|aguja|needle|lykavittos|^mp_|^hk_(bloom|crag|rock|tube|cono|paniolo|rail|nene|quarry|heap|burner|station|hay|castra|fold)/i, LIVING = /goat|cow|sheep|camel|donkey|horse|llama|deer|volstruis|koedoe|eland|bobbejaan|kangaroo|emu|caravan/i;

/** The LOD distances (m): LOD 0 within the first, LOD 1 within the second, LOD 2 beyond (or the coarsest the kit has). */
export const PLACE_LOD_M = [180, 600];

/**
 * [route polish 4, 17 Dec] The surfaces of a building whose kit names none (40 routes' hand-placed buildings were flat colour): read from what each face is
 * — a pitched face high up is a roof (warm: clay tiles; grey: slate), a wide upright one a wall (light: plaster; mid grey: rough stone). Small parts,
 * glass, wood and strong paint stay plain. One byte a corner, as the kits write osTrim (cell | stain << 4); null where the model is no building.
 */
export function autoTrim(g, asset = '') {
  g.boundingBox || g.computeBoundingBox(); const { min, max } = g.boundingBox, H = max.y;
  if (H < 2.6 || Math.max(max.x - min.x, max.z - min.z) < 3.2 || LIVING.test(asset) || /boat|waka|balloon|fah|glider|heli|flag|vlag|banner|ferry|sail|yacht|bus|truck|train|treiler|cable|lift|turbine|dune|snow|rock|stack|tree|palm/i.test(asset)) return null;
  const P = g.attributes.position.array, C = g.attributes.color?.array, n = P.length / 9, out = new Uint8Array(n * 3); if (!C || g.index) return null;
  const srgb = (v) => (v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055);
  for (let t = 0; t < n; t++) {
    const o = t * 9, ux = P[o + 3] - P[o], uy = P[o + 4] - P[o + 1], uz = P[o + 5] - P[o + 2], vx = P[o + 6] - P[o], vy = P[o + 7] - P[o + 1], vz = P[o + 8] - P[o + 2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, A = Math.hypot(nx, ny, nz) / 2; if (A < .35) continue;
    const up = ny / (2 * A), r = srgb(C[o]), gr = srgb(C[o + 1]), b = srgb(C[o + 2]), hi = Math.max(r, gr, b), lo = Math.min(r, gr, b), s = hi ? (hi - lo) / hi : 0, warm = r >= gr && gr >= b * .9, y = (P[o + 1] + P[o + 4] + P[o + 7]) / 3;
    let c = 0;
    if (up > .2 && up < .97) { if (y > H * .35 && A > .8) c = warm && s > .32 && hi > .3 ? TRIM_CELL.pantile : s < .3 && hi > .16 && hi < .75 ? TRIM_CELL.slate : 0; }
    else if (Math.abs(up) < .2 && hi > .34) c = hi > .6 || (warm && s > .3 && hi > .5) ? TRIM_CELL.plaster : s < .26 ? TRIM_CELL.riverWall : 0;
    if (c) out.fill(c | (y < 1.2 ? 4 : 2) << 4, t * 3, t * 3 + 3);
  }
  return out;
}

/** [route polish 4] A crop standing in its field (24 m blocks of maize, quinoa, rape, wheat, ploughed earth: they were smooth slabs): stalks and leaves on
 *  its sides under a ragged top, rows and clumps over it. */
const CROP = /maiz|quinua|champ(colza|ble|labour)|barbecho/;
function cropMaterial() {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, metalness: 0 });
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec3 vCp; varying vec3 vCn; varying vec3 vCw;')
      .replace(anchor('#include <worldpos_vertex>'), `#include <worldpos_vertex>
        vCp = position; vCn = normal;
        #ifdef USE_INSTANCING
        vCw = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz;
        #else
        vCw = (modelMatrix * vec4(transformed, 1.)).xyz;
        #endif`);
    sh.fragmentShader = sh.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying vec3 vCp; varying vec3 vCn; varying vec3 vCw;\n${HASH_GLSL}`)
      .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        { vec3 n = normalize(vCn); float u = abs(n.x) > abs(n.z) ? vCp.z : vCp.x, dist = length(cameraPosition - vCw), k = 1. - smoothstep(60., 160., dist);
          if (abs(n.y) < .62) {
            float px = fwidth(u), a = 1. - smoothstep(.05, .2, px);
            float top = vn2(vec2(u * 7., 3.)) * .55 + vn2(vec2(u * 2.1, 9.)) * .25;               // a ragged head of leaves and tassels
            if (dist < 90. && vCp.y > 1.05 && vCp.y > 1.95 - top * .62) discard;
            float lean = sin(vCp.y * 3. + floor(u * 5.) * 2.) * .03, st = vn2(vec2((u + lean) * 13., floor(vCp.y * 1.2) * .7)), leaf = vn2(vec2(u * 5. + vCp.y * 3.2, vCp.y * 4. - u * 2.));
            diffuseColor.rgb *= mix(1., (.42 + .95 * st) * (.62 + .75 * leaf), k * a) * mix(1., .4 + .65 * smoothstep(-.1, 1.5, vCp.y), .9);
            diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(.7, 1.02, .6), smoothstep(.4, .7, vn2(vec2(u * 3., vCp.y * 2. + 5.))) * .7 * k);
          } else {
            float c = vn2(vCw.xz * 1.3) * .5 + vn2(vCw.xz * 4.6) * .5, f = vn2(vCw.xz * 13.);
            diffuseColor.rgb *= mix(1., (.55 + .8 * c) * (.72 + .5 * f), k); float gl = dot(diffuseColor.rgb, vec3(.3, .59, .11)); diffuseColor.rgb = mix(vec3(gl), diffuseColor.rgb, .78);
          } }`);
  };
  m.customProgramCacheKey = () => 'placed-crop-1'; return m;
}

const ROW = /_(alambrado|fence|muretto|taiapa|zaun|heining|cerca|steingard|skigard|staccionata|toichos|tsuiji|takegaki|muroinca|klipmuur|pretil)\d*$/;
export function placeKitAssets(kits, list = [], { toLocal = null, heightAt = () => 0, material = null, lodM = PLACE_LOD_M, reachM = null, glow = 1, trim = false, sAt = null } = {}) {   // ([route polish 4] trim: draw the surfaces the models name — osTrim: brick, plaster, tiles, glass — from the trim sheet)   // ([km18 perf] lodM: a scene's own LOD distances)
  const group = new THREE.Group(); group.name = 'Placed models';
  // [japan, 16 Dec] a model's lit parts — `<asset>-glow` in its kit (tools/blender/nippon: paper lanterns, shop windows, signs) — drawn with it as their own
  //  light, whatever the hour; `glow` (scene placeGlow) is how bright
  let glowMat = null;
  const mat = material || new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .86, metalness: 0 });
  if (trim && !material) withTrimSheet(mat, 'place');
  const trimmed = (g, asset) => {   // a corner's trim cell and stain, and its height over the model's foot (trim-sheet.js aTS)
    if (!trim || !g || g.attributes.aTS) return g;
    const t = g.userData.osTrim || (g.userData.osTrim = autoTrim(g, asset)), P = g.attributes.position, a = new Float32Array(P.count * 2);
    if (t) for (let i = 0; i < P.count; i++) { a[i * 2] = (t[i] & 15) + (t[i] >> 4) * 17 / 256; a[i * 2 + 1] = P.getY(i); }
    g.setAttribute('aTS', new THREE.BufferAttribute(a, 2)); return g;
  };
  const byAsset = new Map(), missing = [];
  for (const p of list) {
    if (!kits?.get(p.asset)) { missing.push(p.asset); continue; }
    const at = p.lat != null && toLocal ? toLocal(p.lat, p.lon) : { x: p.x ?? 0, z: p.z ?? 0 };
    // [route audit, 23 Dec 2026] walls and fences in rows climb with the land under them, length by length (set level, each stood a step above the last)
    let shear = p.shear, mid = null;
    if (!shear && p.yAbs == null && ROW.test(p.asset)) { const g = kits.get(p.asset).geometry || kits.get(p.asset), b = g.boundingBox || (g.computeBoundingBox?.(), g.boundingBox), k = p.scale || 1, L = b ? (b.max.x - b.min.x) * k : 0; if (L > 1.5 && L < 16 && b.max.x - b.min.x > 2 * (b.max.z - b.min.z)) { const r = THREE.MathUtils.degToRad(p.rot || 0), cx = Math.cos(r) * L / 2, cz = -Math.sin(r) * L / 2, a = heightAt(at.x - cx, at.z - cz), c = heightAt(at.x + cx, at.z + cz); shear = Math.max(-.7, Math.min(.7, (c - a) / L)); mid = (a + c) / 2 + (p.y ?? 0); } }
    const y = mid != null ? mid : p.yAbs != null ? p.yAbs : heightAt(at.x, at.z) + (p.y ?? 0);   // ([km18 open items] yAbs: a height of its own — a deck at the road's height over a slope)
    const m = new THREE.Matrix4().compose(new THREE.Vector3(at.x, y, at.z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), THREE.MathUtils.degToRad(p.rot || 0)), new THREE.Vector3().setScalar(p.scale || 1));
    if (shear) m.multiply(new THREE.Matrix4().set(1, 0, 0, 0, shear, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1));   // ([norway] "lean": along the road's grade)
    (byAsset.get(p.asset) || byAsset.set(p.asset, []).get(p.asset)).push({ m, x: at.x, z: at.z, y, ground: p.yAbs == null && !(p.y > .5), ...(p.rideM ? { ride: p.rideM } : {}) });
  }
  if (missing.length) console.warn(`place: ${missing.length} model(s) not in the listed kits: ${[...new Set(missing)].slice(0, 5).join(', ')}`);
  const sets = [], glows = [], footings = [], founded = new Set();
  let crop = null;
  for (const [asset, items] of byAsset) {
    const mt = trim && CROP.test(asset) ? (crop ||= cropMaterial()) : mat;
    const lods = [kits.get(asset), kits.get(`${asset}-lod1`) || kits.get(`${asset}-lod`), kits.get(`${asset}-lod2`)];
    const meshes = lods.map((g, k) => {
      if (!g) return null;
      const im = new THREE.InstancedMesh(trimmed(g, asset), mt, items.length); im.name = `Placed ${asset} LOD ${k}`; im.count = 0;
      im.castShadow = k === 0; im.receiveShadow = true; group.add(im); return im;
    });
    // [route polish, 18 Dec] how far off it is still drawn: a house 4 km, a great bridge or a mountain hut's rock more (it was any distance: a model 28 km ahead cost its draw call all the way)
    const g0 = lods.find(Boolean); g0.boundingSphere || g0.computeBoundingSphere(); const reach = reachM?.[asset] ?? lodM[2] ?? Math.max(4000, g0.boundingSphere.radius * 130);   // ([central park] placeLodM's third number: past it nothing is drawn, where woods stand between)
    sets.push({ asset, items, meshes, reach });
    // [route polish 4] a building on a slope stands on a stone base, not on air (28 routes had a corner hanging)
    if (trim) { const g = lods[0]; g.boundingBox || g.computeBoundingBox(); const { min, max } = g.boundingBox, w = max.x - min.x, d = max.z - min.z;
      if (max.y >= 2.6 && max.y < 60 && Math.max(w, d) >= 3.2 && Math.max(w, d) < 70 && !NO_FOOTING.test(asset) && !LIVING.test(asset) && !CROP.test(asset)) for (const it of items) {
        if (!it.ground) continue;
        const v = new THREE.Vector3(), base = it.y + min.y; let low = Infinity;
        for (const [fx, fz] of [[.05, .05], [.95, .05], [.05, .95], [.95, .95], [.5, .05], [.5, .95], [.05, .5], [.95, .5]]) { v.set(min.x + w * fx, 0, min.z + d * fz).applyMatrix4(it.m); low = Math.min(low, heightAt(v.x, v.z)); }
        const drop = base - low; if (drop < .25 || drop > 14) continue;
        const sc = new THREE.Vector3().setFromMatrixScale(it.m).x, h = (drop + .5) / sc;
        footings.push(it.m.clone().multiply(new THREE.Matrix4().compose(new THREE.Vector3((min.x + max.x) / 2, min.y + .04 - h / 2, (min.z + max.z) / 2), new THREE.Quaternion(), new THREE.Vector3(w * .97, h, d * .97))));
        founded.add(`${asset}|${Math.round(it.x)}|${Math.round(it.z)}`);
      } }
    const gg = kits.get(`${asset}-glow`);
    if (gg) { glowMat ||= new THREE.MeshBasicMaterial({ vertexColors: true, color: new THREE.Color(glow, glow, glow) }); const im = new THREE.InstancedMesh(gg, glowMat, items.length); items.forEach((it, i) => im.setMatrixAt(i, it.m)); im.name = `Placed ${asset} glow`; im.computeBoundingSphere(); group.add(im); glows.push(im); if (sAt && items.every((q) => q.ride)) sets.at(-1).lamp = im; }
  }
  if (footings.length) {
    const g = new THREE.BoxGeometry(1, 1, 1), n = g.attributes.position.count, c = new Float32Array(n * 3), a = new Float32Array(n * 2);
    for (let i = 0; i < n; i++) { c.set([.25, .232, .2], i * 3); a[i * 2] = 2 + 3 * 17 / 256; a[i * 2 + 1] = -1000; }   // (the sheet's rough stone, its courses by the world's height)
    g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.setAttribute('aTS', new THREE.BufferAttribute(a, 2));
    const im = new THREE.InstancedMesh(g, mat, footings.length); footings.forEach((m, i) => im.setMatrixAt(i, m)); im.name = 'Placed models\u2019 footings'; im.castShadow = im.receiveShadow = true; im.computeBoundingSphere(); group.add(im); glows.push(im);
  }
  let t = 0;
  const cam = new THREE.Vector3(), some = sAt && sets.some((s) => s.items.some((q) => q.ride)); let at = 0;   // ([siena treatment] rideM: [from, to] — drawn only while the ride is between these metres: a city's skyline larger than life from its fields)
  function tick(camera, force = false) {
    if (!force && (t++ % 20)) return;
    if (camera) cam.copy(camera.position);
    if (some) { const m = sAt(cam.x, cam.z); if (m === m) at = m; }
    for (const s of sets) {
      if (s.lamp) s.lamp.visible = s.items.some((q) => at >= q.ride[0] && at < q.ride[1] && Math.hypot(q.x - cam.x, q.z - cam.z) < s.reach);      // ([big sur treatment] the lit parts of a model that stands only at some hours go with it)
      const n = [0, 0, 0];
      for (const it of s.items) {
        const d = Math.hypot(it.x - cam.x, it.z - cam.z);
        if (d > s.reach || it.ride && sAt && (at < it.ride[0] || at >= it.ride[1])) continue;
        let k = d < lodM[0] ? 0 : d < lodM[1] ? 1 : 2;
        while (k > 0 && !s.meshes[k]) k--;
        const im = s.meshes[k] || s.meshes.find(Boolean);
        im.setMatrixAt(n[k]++, it.m);
      }
      s.meshes.forEach((im, k) => { if (!im) return; im.count = n[k]; im.visible = n[k] > 0; if (!n[k]) return; im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); });   // (an empty level costs nothing: it isn't drawn)
    }
  }
  tick(null, true);
  return { group, tick, founded, sets, count: sets.reduce((a, s) => a + s.items.length, 0), missing, dispose() { for (const s of sets) for (const im of s.meshes) im?.dispose(); for (const im of glows) im.dispose(); glowMat?.dispose(); if (!material) mat.dispose(); } };
}
