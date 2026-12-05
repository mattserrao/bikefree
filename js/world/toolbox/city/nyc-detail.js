// NYC's detail pass (user, 5 Dec 2026): the Blender-built models the park's landmark list adds to nyc-landmarks.js —
//   nyc_sk       a named skyline building (tools/blender/nyc/skyline.py, models/nyc/skyline.json): a silhouette with a baked
//                facade atlas, one draw call, three LODs (full to 900 m, the body blocks to 2.2 km, one prism beyond),
//                windows lit at night through the atlas' alpha
// Each is a landmark entry { model, sk, center, ring } in routes/cities/nyc-heroes.json (tools/nyc_detail.py); the ring hides
// the OSM shells under it (graph-city _landmarkCover). Quality: Light (low) draws the skyline's LOD 1 only.
import * as THREE from '../../../../vendor/three.js';

export function nycDetailModels({ local, L, host }) {
  const textures = new Map();
  const atlasOf = (path) => {
    if (textures.has(path)) return textures.get(path);
    const tex = new THREE.TextureLoader().load(new URL(`../../../../${path}`, import.meta.url).href);
    tex.flipY = false; tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const mat = new THREE.MeshStandardMaterial({ map: tex, roughness: .86, metalness: 0, vertexColors: true });
    // (the atlas' alpha is the lit-window mask: opaque by day — the output's alpha is forced to 1 — and warm at night)
    mat.onBeforeCompile = (sh) => {
      sh.uniforms.uWin = host.windowNight;
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uWin;')
        .replace('#include <map_fragment>', '#include <map_fragment>\nfloat winMask = diffuseColor.a; diffuseColor.a = 1.;')
        .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += uWin * 2.4 * winMask * vec3(1., .8, .5) * diffuseColor.rgb;');
    };
    mat.customProgramCacheKey = () => 'nyc-skyline-1';
    host.own(tex); host.own(mat);
    textures.set(path, mat); return mat;
  };
  const low = host.world?.qualityKey === 'low' || host.qualityKey === 'low';
  return {
    sk(l) {
      const kits = host.kits, g0 = kits?.get(`sk_${l.sk}`);
      if (!g0) return;
      const mat = atlasOf(g0.userData.atlas), c = local(l.center[0], l.center[1]), y = L.heightAt(c.x, c.z) - .4;
      const lod = new THREE.LOD(); lod.name = `Skyline ${l.label}`; lod.position.set(c.x, y, c.z);
      for (const [k, d] of [['', 0], ['-lod1', 900], ['-lod2', 2200]]) {
        const g = kits.get(`sk_${l.sk}${k}`) || g0;
        const m = new THREE.Mesh(g, mat); m.castShadow = false; m.receiveShadow = false; m.userData.bake = false;
        lod.addLevel(m, low && d === 0 ? 900 : d);
      }
      lod.autoUpdate = true; host.group.add(lod);
    },
  };
}
