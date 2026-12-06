// NYC's detail pass (user, 5 Dec 2026): the Blender-built models the park's landmark list adds to nyc-landmarks.js —
//   nyc_sk       a named skyline building (tools/blender/nyc/skyline.py, models/nyc/skyline.json): a silhouette with a baked
//                facade atlas, one draw call, three LODs (full to 900 m, the body blocks to 2.2 km, one prism beyond),
//                windows lit at night through the atlas' alpha
// Each is a landmark entry { model, sk, center, ring } in routes/cities/nyc-heroes.json (tools/nyc_detail.py); the ring hides
// the OSM shells under it (graph-city _landmarkCover). Quality: Light (low) draws the skyline's LOD 1 only.
import * as THREE from '../../../../vendor/three.js';
import { appendKit, placeAt } from '../city/kit-loader.js';
import { anchor } from '../core/shader-patch.js';

export function nycDetailModels({ S, local, L, host }) {
  const textures = new Map(), low = host.world?.qualityKey === 'low' || host.qualityKey === 'low';
  const atlasOf = (path) => {
    if (textures.has(path)) return textures.get(path);
    // ([review fix 6] Light reads nothing new: the silhouettes in their vertex colours, no atlas loaded)
    if (low) { const m = new THREE.MeshStandardMaterial({ roughness: .86, metalness: 0, vertexColors: true }); host.own(m); textures.set(path, m); return m; }
    const tex = new THREE.TextureLoader().load(new URL(`../../../../${path}`, import.meta.url).href);
    tex.flipY = false; tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const mat = new THREE.MeshStandardMaterial({ map: tex, roughness: .86, metalness: 0, vertexColors: true });
    // (the atlas' alpha is the lit-window mask: opaque by day — the output's alpha is forced to 1 — and warm at night)
    mat.onBeforeCompile = (sh) => {
      sh.uniforms.uWin = host.windowNight;
      sh.fragmentShader = sh.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nuniform float uWin;')
        .replace(anchor('#include <map_fragment>'), '#include <map_fragment>\nfloat winMask = diffuseColor.a; diffuseColor.a = 1.;')
        .replace(anchor('#include <emissivemap_fragment>'), '#include <emissivemap_fragment>\ntotalEmissiveRadiance += uWin * 2.4 * winMask * vec3(1., .8, .5) * diffuseColor.rgb;');
    };
    mat.customProgramCacheKey = () => 'nyc-skyline-1';
    host.own(tex); host.own(mat);
    textures.set(path, mat); return mat;
  };
  return {
    // a museum: the Blender model's vertex-colour mesh merged into the landmarks' one solid draw, on its outline's middle
    museum(l) {
      const g = host.kits?.get(l.asset); if (!g) return;
      const c = local(l.center[0], l.center[1]); let lo = Infinity;
      for (const [a, o] of l.ring || []) { const q = local(a, o); lo = Math.min(lo, L.heightAt(q.x, q.z)); }
      appendKit(S, g, placeAt(c.x, (Number.isFinite(lo) ? lo : L.heightAt(c.x, c.z)) - .3, c.z, 0, 1));
    },
    cover() {},   // (a ring only: graph-city hides the OSM shell under it)
    sk(l) {
      const kits = host.kits, g0 = kits?.get(`sk_${l.sk}`);
      if (!g0) return;
      const mat = atlasOf(g0.userData.atlas), c = local(l.center[0], l.center[1]), y = L.heightAt(c.x, c.z) - .4;
      const lod = new THREE.LOD(); lod.name = `Skyline ${l.label}`; lod.position.set(c.x, y, c.z);
      for (const [k, d] of [['', 0], ['-lod1', 3600], ['-lod2', 6500]]) {
        const g = kits.get(`sk_${l.sk}${k}`) || g0;
        const m = new THREE.Mesh(g, mat); m.castShadow = false; m.receiveShadow = false; m.userData.bake = false;
        lod.addLevel(m, low && d === 0 ? 3600 : d);   // (the whole skyline is ~3k tris: the full facades to 3.6 km — the supertalls are read from the south end's drives at 1–3 km)
      }
      lod.autoUpdate = true; host.group.add(lod);
    },
  };
}
