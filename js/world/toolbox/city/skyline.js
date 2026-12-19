// Named towers of a skyline, each at its real place: a textured model of three levels of detail (kits with an "atlas": tools/blender/nyc/skyline.py).
// [central park, 19 Dec 2026] (the route's version of the old NYC map's: landmarks/nyc-detail.js)
//
//   "cityBlocks": { "skyline": { "kit": "models/nyc/skyline.json", "items": [{ asset, lat, lon, scale?: [across, up], ring: [[lat, lon], …] }] } }
//   const S = await loadSkyline(cfg, { toLocal, heightAt, low })    S.add(parent) · S.covers(x, z): a mapped building that one of them replaces · S.dispose()
import * as THREE from '../../../../vendor/three.js';
import { loadKits } from './kit-loader.js';
import { anchor } from '../core/shader-patch.js';

const inside = (x, z, pts) => { let c = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [a, b] = pts[i], [d, e] = pts[j]; if ((b > z) !== (e > z) && x < (d - a) * (z - b) / (e - b) + a) c = !c; } return c; };

export async function loadSkyline(cfg, { toLocal, heightAt, low = false, lit = 0 }) {
  const kits = await loadKits([cfg.kit]), items = cfg.items.filter((q) => kits.get(q.asset)).map((q) => { const c = toLocal(q.lat, q.lon); return { ...q, x: c.x, z: c.z, pts: (q.ring || []).map(([la, lo]) => { const p = toLocal(la, lo); return [p.x, p.z]; }) }; });
  const atlas = kits.get(items[0]?.asset)?.userData.atlas, group = new THREE.Group(); group.name = 'Skyline';
  const mat = new THREE.MeshStandardMaterial({ roughness: .84, metalness: 0, vertexColors: true }); let tex = null;
  if (atlas) {
    tex = new THREE.TextureLoader().load(new URL(`../../../../${atlas}`, import.meta.url).href); tex.flipY = false; tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = low ? 1 : 4; mat.map = tex;
    // (the atlas's alpha says which windows can be lit: opaque all the same)
    mat.onBeforeCompile = (s) => { s.uniforms.uSkLit = { value: lit }; s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nuniform float uSkLit;').replace(anchor('#include <map_fragment>'), '#include <map_fragment>\nfloat skWin = diffuseColor.a; diffuseColor.a = 1.;').replace(anchor('#include <emissivemap_fragment>'), '#include <emissivemap_fragment>\ntotalEmissiveRadiance += uSkLit * skWin * vec3(1., .8, .5) * diffuseColor.rgb;'); };
    mat.customProgramCacheKey = () => 'bf-skyline-1';
  }
  for (const q of items) {
    const lod = new THREE.LOD(), [a, h] = q.scale || [1, 1]; lod.name = `Skyline ${q.name || q.asset}`; lod.position.set(q.x, heightAt(q.x, q.z) - .4, q.z); lod.scale.set(a, h, a);
    for (const [k, d] of low ? [['-lod1', 0], ['-lod2', 2600]] : [['', 0], ['-lod1', 3200], ['-lod2', 6000]]) { const m = new THREE.Mesh(kits.get(q.asset + k) || kits.get(q.asset), mat); m.castShadow = m.receiveShadow = false; m.userData.bake = false; lod.addLevel(m, d); }
    group.add(lod);
  }
  return { group, count: items.length, add: (p) => p.add(group), covers: (x, z) => items.some((q) => q.pts.length > 2 ? inside(x, z, q.pts) : Math.hypot(q.x - x, q.z - z) < 14), dispose() { group.parent?.remove(group); kits.dispose(); mat.dispose(); tex?.dispose(); } };
}
