// Osnabrück · the old town's skyline impostor (pass 2, item 9; scene field "skyline", hero os_skyline). The Dom, St. Marien, the Rathaus
// and the Theater are drawn only to FAR_M (gates.js); from the Westerberg and the stick's far end the old town's spires would be gone.
// One camera-facing card (textures/os-skyline.png: a Blender render of those real kits, tools/blender/osnabrueck/skyline_bake.py, seen
// from the west) stands at the Altstadt: it fades in from `fromM` (just inside FAR_M, where the kits fade out) to full over 200 m and out
// again towards `toM`; it turns about its own vertical axis to face the rider. One draw call, one 2048 px texture; unlit (the render
// has its own light) and fogged, so distance greys it as it greys everything. St. Katharinen's tower is the kit itself (SKYLINE).
import * as THREE from '../../../../../vendor/three.js';
import { SKYLINE_CARD as C } from './skyline-plans.js';

const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

export function skylineModels(ctx) {
  const { city, local } = ctx;
  return {
    os_skyline() {
      const cfg = city.route.scene?.skyline || {};
      if (city.qualityKey === 'low' || !C) return;
      const fromM = cfg.fromM ?? 1250, toM = cfg.toM ?? 7000;
      const p = local(C.lat, C.lon), y = ctx.ground([p]);
      const g = city.own(new THREE.PlaneGeometry(C.W, C.H)); g.translate(0, C.H / 2, 0);
      const tex = new THREE.TextureLoader().load(new URL('../../../../../textures/os-skyline.png', import.meta.url).href, (t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.needsUpdate = true; city.group.updateMatrixWorld?.(); });
      tex.colorSpace = THREE.SRGBColorSpace; tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter;
      const m = city.own(new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, alphaTest: .02, fog: true, opacity: 0, toneMapped: true }));
      const mesh = new THREE.Mesh(g, m); mesh.name = 'Skyline impostor (old town)'; mesh.position.set(p.x, y - 1, p.z);
      mesh.frustumCulled = false; mesh.renderOrder = -1;   // (behind the near world; the sky is drawn first)
      mesh.onBeforeRender = (_r, _s, cam) => {
        const dx = cam.position.x - mesh.position.x, dz = cam.position.z - mesh.position.z, d = Math.hypot(dx, dz);
        const o = smooth(fromM, fromM + 200, d) * (1 - smooth(toM * .85, toM, d));
        m.opacity = o; mesh.visible = true;
        mesh.rotation.y = Math.atan2(dx, dz); mesh.updateMatrixWorld(true);
      };
      city.group.add(mesh);
      (ctx.out.altstadt ||= {}).skyline = { W: C.W, H: C.H, fromM, toM };
    },
  };
}
