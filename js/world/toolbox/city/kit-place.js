// Any catalogued model on any map (visual rework, 6 Dec 2026). A route scene or a graph map's heroes JSON lists the kit
// files it needs ("kits": ["models/longvalley/coast.json", …]) and places models by id ("place": [{ asset, lat, lon |
// x, z, y, rot, scale }]). Every model in ASSETS.md (tools/asset_catalog.mjs) is placeable this way, whichever map it was
// made for: the Blender kits load through one loader (kit-loader.js), and this draws them — one instanced mesh per model
// and LOD (vertex-coloured, the kits' own colours), each placement on the ground where it stands, its LOD by distance.
//
//   const placed = placeKitAssets(kits, list, { toLocal: (lat, lon) => ({ x, z }), heightAt: (x, z) => y })
//   group.add(placed.group); placed.tick(camera) each frame (cheap: re-sorts every 20th call); placed.dispose()
import * as THREE from '../../../../vendor/three.js';

/** The LOD distances (m): LOD 0 within the first, LOD 1 within the second, LOD 2 beyond (or the coarsest the kit has). */
export const PLACE_LOD_M = [180, 600];

export function placeKitAssets(kits, list = [], { toLocal = null, heightAt = () => 0, material = null, lodM = PLACE_LOD_M, glow = 1, trim = null } = {}) {   // ([km18 perf] lodM: a scene's own LOD distances)
  const group = new THREE.Group(); group.name = 'Placed models';
  // [japan, 16 Dec] a model's lit parts — `<asset>-glow` in its kit (tools/blender/nippon: paper lanterns, shop windows, signs) — drawn with it as their own
  //  light, whatever the hour; `glow` (scene placeGlow) is how bright
  let glowMat = null;
  const mat = material || new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .86, metalness: 0 });
  // [colombia 2, 17 Dec] trim (scene placeTrim): the kit's own surface cells — clay tile, render, stone, brick, old timber — drawn from the trim-sheet atlas by a
  //  second material; a kit that carries none keeps the plain one. `trim` is trim-sheet.js's withTrimSheet, handed in so that other scenes never load it
  const trimMat = trim ? trim(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .86, metalness: 0 }), 'place') : null;
  const matFor = (g) => {
    const t = trimMat && g.userData.osTrim; if (!t) return mat;
    if (!g.attributes.aTS) { const P = g.attributes.position, a = new Float32Array(P.count * 2); for (let i = 0; i < P.count; i++) { a[i * 2] = (t[i] & 15) + (t[i] >> 4) * 17 / 256; a[i * 2 + 1] = P.getY(i); } g.setAttribute('aTS', new THREE.BufferAttribute(a, 2)); }
    return trimMat;
  };
  const byAsset = new Map(), missing = [];
  for (const p of list) {
    if (!kits?.get(p.asset)) { missing.push(p.asset); continue; }
    const at = p.lat != null && toLocal ? toLocal(p.lat, p.lon) : { x: p.x ?? 0, z: p.z ?? 0 };
    const y = p.yAbs != null ? p.yAbs : heightAt(at.x, at.z) + (p.y ?? 0);   // ([km18 open items] yAbs: a height of its own — a deck at the road's height over a slope)
    const m = new THREE.Matrix4().compose(new THREE.Vector3(at.x, y, at.z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), THREE.MathUtils.degToRad(p.rot || 0)), new THREE.Vector3().setScalar(p.scale || 1));
    if (p.shear) m.multiply(new THREE.Matrix4().set(1, 0, 0, 0, p.shear, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1));   // ([norway] "lean": along the road's grade)
    (byAsset.get(p.asset) || byAsset.set(p.asset, []).get(p.asset)).push({ m, x: at.x, z: at.z });
  }
  if (missing.length) console.warn(`place: ${missing.length} model(s) not in the listed kits: ${[...new Set(missing)].slice(0, 5).join(', ')}`);
  const sets = [], glows = [];
  for (const [asset, items] of byAsset) {
    const lods = [kits.get(asset), kits.get(`${asset}-lod1`) || kits.get(`${asset}-lod`), kits.get(`${asset}-lod2`)];
    const meshes = lods.map((g, k) => {
      if (!g) return null;
      const im = new THREE.InstancedMesh(g, matFor(g), items.length); im.name = `Placed ${asset} LOD ${k}`; im.count = 0;
      im.castShadow = k === 0; im.receiveShadow = true; group.add(im); return im;
    });
    sets.push({ asset, items, meshes });
    const gg = kits.get(`${asset}-glow`);
    if (gg) { glowMat ||= new THREE.MeshBasicMaterial({ vertexColors: true, color: new THREE.Color(glow, glow, glow) }); const im = new THREE.InstancedMesh(gg, glowMat, items.length); items.forEach((it, i) => im.setMatrixAt(i, it.m)); im.name = `Placed ${asset} glow`; im.computeBoundingSphere(); group.add(im); glows.push(im); }
  }
  let t = 0;
  const cam = new THREE.Vector3();
  function tick(camera, force = false) {
    if (!force && (t++ % 20)) return;
    if (camera) cam.copy(camera.position);
    for (const s of sets) {
      const n = [0, 0, 0];
      for (const it of s.items) {
        const d = Math.hypot(it.x - cam.x, it.z - cam.z);
        let k = d < lodM[0] ? 0 : d < lodM[1] ? 1 : 2;
        while (k > 0 && !s.meshes[k]) k--;
        const im = s.meshes[k] || s.meshes.find(Boolean);
        im.setMatrixAt(n[k]++, it.m);
      }
      s.meshes.forEach((im, k) => { if (!im) return; im.count = n[k]; im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); });
    }
  }
  tick(null, true);
  return { group, tick, count: sets.reduce((a, s) => a + s.items.length, 0), missing, dispose() { for (const s of sets) for (const im of s.meshes) im?.dispose(); for (const im of glows) im.dispose(); glowMat?.dispose(); trimMat?.dispose(); if (!material) mat.dispose(); } };
}
