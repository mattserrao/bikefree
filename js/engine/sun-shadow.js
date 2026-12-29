// The sun's shadows come in two maps: one for the first 50–60 m, one for the rest. The far one is drawn every eighth frame, or after 3 m (S.every: every so many): nothing out there
// moves far enough in a sixtieth of a second to show it, and it holds as many triangles as the near one.
import * as THREE from '../../vendor/three.js';

/** [performance test, 28 Dec 2026] The map a light's shadow is drawn into, as three would make it but with a one-byte colour layer: nothing reads that layer, and at High's size
 *  it was 75 MB written and thrown away every frame (3 % of one on an M4 Air). Call before the first frame, and again when the map was let go. */
export function leanShadowMap(renderer, S) {
  const w = S.mapSize.x * S._frameExtents.x, h = S.mapSize.y * S._frameExtents.y, rev = !!renderer.state.buffers.depth.getReversed(), m = new THREE.WebGLRenderTarget(w, h, { format: THREE.RedFormat }), d = m.depthTexture = new THREE.DepthTexture(w, h, THREE.FloatType);
  d.format = THREE.DepthFormat; d.compareFunction = rev ? THREE.GreaterEqualCompare : THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter; d.name = 'sun.shadowMap'; S.camera._reversedDepth = rev; S.camera.updateProjectionMatrix(); S.map = m;
}
const SHADE_M = 19;   // (how far from him a rider's shadow reaches under a low sun)
/** renderer; light: a SunLight. where(): the eye's place (a jump draws both at once); facing(): the way it looks (turned by more than a degree: drawn too); every: how often the far map is drawn (frames), S.every after. */
export function steadySunShadow(renderer, light, where, facing = null, every = 2) {
  const S = light.shadow, both = S._viewportCount, base = S.updateMatrices, held = new THREE.Matrix4(), last = new THREE.Vector3(1e9, 0, 0), sun = new THREE.Vector3(), way = new THREE.Vector3(0, 9, 0); S.every ||= every; let n = 0, map = null, far = 0, w = 0, skip = false, idle = 0;      // (S.rest: both maps drawn only every so many frames, where the light is too weak to show it: routes.js shade.rest)
 
  if (both !== 2 || !S._matrices?.[1]) return S;
  // (three asks how many maps to draw, then where they lie; the lights ask too, later, and always have both)
  // (S.only: a list of things, the only ones whose shadows can be seen where the eye is now — under a roof; null: the whole scene's)
  const SM = renderer.shadowMap, draw = SM.render, few = { visible: true, layers: { test: () => false }, children: [], traverse() {} }; 
  // (S.near: groups whose shadow, when they are close, falls wholly in the near map: they are left out of the far one. Its lit part begins where the near one starts to fade.)
  // (S.small: things too small for their shadow to be seen out there: left out of the far map; lessShade below)
  const view = S.getViewport, hid = []; S.getViewport = function (i) { if (drawing && S.small) { for (const o of hid) o.castShadow = true; hid.length = 0; for (const o of i ? S.small : S.farOnly) if (o.castShadow) { o.castShadow = false; hid.push(o); } const eye = where(), out = (i ? S.camera.far : S._cascadeData[0].z) + 70; for (const [o, c, r] of S.wide || []) if (o.castShadow && eye.distanceTo(c) - r > out) { o.castShadow = false; hid.push(o); } } if (drawing && i === 1 && S.near) { const reach = S._cascadeData[0].z - SHADE_M, p = where(); for (const g of S.near) if (g.visible && g.position.distanceTo(p) < reach) g.traverse((o) => { if (o.castShadow) { o.castShadow = false; hid.push(o); } }); } return view.call(S, i); };
  let drawing = false; SM.render = function (lights, scene, camera) { if (S.rest > 1 && S.map && S.map === map && w === S.map.width && !S.redraw && ++idle % S.rest && where().distanceToSquared(last) < 9) return; if (!S.map && SM.enabled && SM.type === THREE.PCFShadowMap) leanShadowMap(renderer, S); drawing = true; try { if (S.only) few.children = S.only; return draw.call(SM, lights, S.only ? few : scene, camera); } finally { drawing = false; for (const o of hid) o.castShadow = true; hid.length = 0; } };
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

/** [km18 treatment] Fewer draws in the sun's maps, a route's own (routes.js `shade`: { smallM, near, far, none }). none: names (a pattern) that throw no shadow at all: the plainest models of houses stand farther off than the maps reach, but
 * one mesh holds those of the whole route, so it was drawn into them all the same. near: names in the near map only; far: in the far one only (what begins beyond the near one's reach); smallM: so too what is no larger than this (its own radius, m). Large still things (houses by the piece) are left out of a map that ends more than 70 m before them: the sun's own box reached 300 m back for their shadows. Called now and then: models come as the ride goes on. */
export function lessShade(S, scene, { smallM = 0, near = null, far = null, none = null }) {
  const no = none && new RegExp(none), by = near && new RegExp(near), off = far && new RegExp(far), list = [], away = [], wide = []; scene.traverse((o) => { if (!o.isMesh || !o.castShadow) return; if (no?.test(o.name)) { o.castShadow = false; return; } if (by?.test(o.name)) { list.push(o); return; } if (off?.test(o.name)) { away.push(o); return; } if (/^(rider|ghost|pacer|Engine|Spectators)/.test(o.name)) return; const g = o.geometry; if (!g.boundingSphere) g.computeBoundingSphere(); if ((g.boundingSphere?.radius ?? 1e9) < smallM) { list.push(o); return; } if (!o.isInstancedMesh && !o.isSkinnedMesh && o.frustumCulled && g.boundingSphere?.radius > 15) { const s = g.boundingSphere; wide.push([o, s.center.clone().applyMatrix4(o.matrixWorld), s.radius * o.matrixWorld.getMaxScaleOnAxis()]); } }); S.wide = wide; S.small = list; S.farOnly = away; return list;
}
