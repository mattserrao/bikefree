// The sun's shadows come in two maps: one for the first 50–60 m, one for the rest. The far one is drawn every other frame (S.every: every so many): nothing out there
// moves far enough in a sixtieth of a second to show it, and it holds as many triangles as the near one.
import * as THREE from '../../vendor/three.js';

/** renderer; light: a SunLight. where(): the eye's place (a jump draws both at once); facing(): the way it looks (turned by more than a degree: drawn too); every: how often the far map is drawn (frames), S.every after. */
export function steadySunShadow(renderer, light, where, facing = null, every = 2) {
  const S = light.shadow, both = S._viewportCount, base = S.updateMatrices, held = new THREE.Matrix4(), last = new THREE.Vector3(1e9, 0, 0), sun = new THREE.Vector3(), way = new THREE.Vector3(0, 9, 0); S.every ||= every; let n = 0, map = null, far = 0, w = 0, skip = false;
  if (both !== 2 || !S._matrices?.[1]) return S;
  // (three asks how many maps to draw, then where they lie; the lights ask too, later, and always have both)
  // (S.only: a list of things, the only ones whose shadows can be seen where the eye is now — under a roof; null: the whole scene's)
  const SM = renderer.shadowMap, draw = SM.render, few = { visible: true, layers: { test: () => false }, children: [], traverse() {} }; let drawing = false; SM.render = function (lights, scene, camera) { drawing = true; try { if (S.only) few.children = S.only; return draw.call(SM, lights, S.only ? few : scene, camera); } finally { drawing = false; } };
  S.getViewportCount = () => {
    if (!drawing) return both;
    const p = where(), d = facing?.(), same = S.map && S.map === map && S.camera.far === far && S.map.width === w && sun.equals(light.position) && p.distanceToSquared(last) < 9 && !S.redraw && (S.every < 3 || !d || way.dot(d) > .99985); n = same ? n + 1 : 0; skip = same && n % S.every !== 0;
    if (!skip) { map = S.map; far = S.camera.far; w = S.map?.width || 0; sun.copy(light.position); last.copy(p); if (d) way.copy(d); S.redraw = false; } S.skipped = skip;
    if (S.map) { S.map.scissorTest = skip; S.map.scissor.set(0, 0, skip ? S.mapSize.x : S.map.width, S.map.height); }   // (the clearing keeps to the near map too)
    return skip ? 1 : both;
  };
  S.updateMatrices = function (l, c) { if (skip) held.copy(S._matrices[1]); base.call(S, l, c); if (skip) S._matrices[1].copy(held); };
  return S;
}
