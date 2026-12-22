// The frame pipeline for every world (visual rework, 6 Dec 2026): route scenes (world.js), free-ride graph maps
// (graph-world.js) and Endless (endless-world.js) all draw a frame through drawFrame(). One place decides the post tier,
// the air, the grade, the reflections and the live shadow's size — the three worlds had each made these choices their
// own way (_mode(), _sharpen(), _wave4(), three shadow tables). A later move to WebGPU happens here and in post.js.
import * as THREE from '../../vendor/three.js';
import { PostFX, gradeFor, SHARPEN } from './toolbox/atmosphere/post.js';
import { ReflectProbe, reflectOff } from './toolbox/atmosphere/reflect-probe.js';
import { BLUE_T } from './toolbox/vegetation/blue-noise.js';
import { snapShadowBox } from './render-core.js';
import { MOBILE } from './graph/device.js';
import { phoneLooks, disposePhoneLooks } from './phone-looks.js';

const UA = globalThis.navigator?.userAgent || '';
export const MOBILE_DEVICE = /iPhone|iPad|iPod|Android|Mobile/.test(UA) || (/Macintosh/.test(UA) && (globalThis.navigator?.maxTouchPoints || 0) > 1);

/** The names of the things that move on their own (traffic, riders, people, animals): the TAA masks them. */
export const MOVING = /^(rider|pacer|Road rider|Highway traffic|Traffic|City traffic|Cars? ·|Park cyclists|Park people|Runners|Pedicab|Ghost|Other riders|Desert birds)/i;
/** At most this many meshes in the TAA's mask a frame (the rider and the pacer first): far, small movers smear too
 *  little to see, and each mesh is a draw call. */
export const MOVING_MAX_MESHES = 24;
/** The render layer the movers are put on for the TAA's velocity pass (post.js). */
export const MOVER_LAYER = 30;
/** What the reflection capture leaves out: small near detail a ripple-broken reflection never shows, and the life. */
export const CAPTURE_SKIP = /^(House close detail|Car parks|Animals|Walkers|Cyclists|Locals|Dust motes|Ground cover|Grass blades|Street furniture|Home detail|Driveways|Car contact|Ditches|Wires|Storefronts|Verge|Lamps|Lamp glows|Parked|Road riders?|Sun beams|Ground mist|Chimney smoke|Birds|Drifting leaves|Spill|Mailbox|Fence|Figures|People|Pedestrians|Weeds|Flowers|Leaf litter|Roadside businesses|Benches|Signs|Grass|Crowd|Visitors|Park life|Forest life|Coast life|Highway traffic|Traffic|Placed|Old growth|Tufts|rider|pacer|.*crowd|Road stones|Tree shadow proxies)/i;   // ([perf pass] the crowds, by any name)

/** The post tier a world draws with: 'high', 'balanced', or null (phones and Light: straight to the canvas). */
export function postTierFor(world) {
  const k = world.qualityKey;
  if (k === 'low' || MOBILE_DEVICE || world.gfx?.post === false) return null;
  return k === 'high' ? 'high' : 'balanced';
}

/**
 * The live shadow near the rider (the bake covers the rest): map size, the box's half-width (m) and the filter radius.
 * One cascade, snapped to texels (render-core snapShadowBox).
 */
export function shadowFor(key) {
  // (texels: High 4096 over ±60 m ≈ 2.9 cm, Balanced 2048 over ±40 m ≈ 3.9 cm — finer than the old 1024 over ±42 m,
  //  whose 8 cm texels showed as a hatch in the rider's shadow once the TAA, not MSAA, smoothed the frame)
  // ([perf pass, 8 Dec] 2048 over ±42 m was tried: the verge's plants and flowers came out visibly darker — the coarser
  //  texels shadowing the grass cards themselves — for a saving the Mac's timings couldn't tell from noise. Kept.)
  if (key === 'high') return { size: 4096, span: 60, radius: 2.2 };
  if (key === 'balanced') return { size: 2048, span: 40, radius: 1.5 };
  return { size: 1024, span: 35, radius: 0 };
}

/**
 * [fidelity 2, item 7] A second, far cascade on High: the moving things' shadows (traffic, riders, people) out to
 * ±span m, where the near box (shadowFor / the bake's dynamicSpan) gives way. A shadow-only light (black, so it adds
 * no light of its own) whose map the baked-light patch reads for the sun past the near box's edge (baked-light.js,
 * FAR_CASCADE_GLSL); the static world's far shadows are the bake's. Placed next to the sun, so it is shadow light 1.
 */
export const FAR_CASCADE = { high: { size: 2048, span: 160 } };

/**
 * [7 Dec] The rider's own shadow (user: "the bike riders shadow is pixelated and jittering"): a shadow-only light whose
 * small map (RIDER_SHADOW.size px over ±span m, seen from the sun: ~4 mm texels) only the rider and the bike draw into —
 * their own render layer (RIDER_LAYER, which the main camera sees and the other maps don't: the sun's and the far
 * cascade's shadow cameras keep to layer 0 and the spare SHADOW_LAYER, three's WebGLShadowMap then reading their layers,
 * not the camera's). The baked-light patch multiplies the sun by it (baked-light.js FAR_CASCADE_GLSL: map 1).
 * Placed right after the sun, before the far cascade: shadow light 1.
 */
export const RIDER_SHADOW = { size: 1024, span: 2.2, radius: 3 };
export const RIDER_LAYER = 29, SHADOW_LAYER = 28;
const _riderAt = new THREE.Vector3();
export function riderShadow(world) {
  const sun = world.sun, rider = world.rider?.group;
  let L = world._riderSun;
  const on = !!(sun?.parent && rider && world.baked && world.renderer?.shadowMap?.enabled && sun.castShadow);
  if (!on) {
    if (L) {
      L.parent?.remove(L); L.target.parent?.remove(L.target); L.shadow.dispose(); world._riderSun = null;
      sun?.shadow.camera.layers.set(0); world._farSun?.shadow.camera.layers.set(0);   // (the rider back in the sun's map: the camera's layers again)
    }
    return null;
  }
  if (!L) {
    L = world._riderSun = new THREE.DirectionalLight(0x000000, 0);
    L.name = 'Sun rider shadow'; L.castShadow = true;
    L.shadow.mapSize.set(RIDER_SHADOW.size, RIDER_SHADOW.size);
    const S = RIDER_SHADOW.span, c = L.shadow.camera;
    Object.assign(c, { left: -S, right: S, top: S, bottom: -S, near: 20, far: 40 }); c.updateProjectionMatrix();
    c.layers.set(RIDER_LAYER);
    L.shadow.bias = -0.0004; L.shadow.normalBias = .01; L.shadow.radius = RIDER_SHADOW.radius;
    const P = sun.parent;
    P.add(L); P.children.splice(P.children.indexOf(L), 1); P.children.splice(P.children.indexOf(sun) + 1, 0, L);   // (right after the sun)
    P.add(L.target);
    world.camera.layers.enable(RIDER_LAYER);
  }
  // the rider and the bike on their own layer (kept on the movers' layer too); the other maps without it
  rider.traverse((o) => { if ((o.isMesh || o.isSkinnedMesh) && !o.userData._riderLayer) { o.userData._riderLayer = 1; o.layers.disable(0); o.layers.enable(RIDER_LAYER); } });
  sun.shadow.camera.layers.set(0); sun.shadow.camera.layers.enable(SHADOW_LAYER);
  if (world._farSun) { world._farSun.shadow.camera.layers.set(0); world._farSun.shadow.camera.layers.enable(SHADOW_LAYER); }
  const d = world.sunDir || _farDir.copy(sun.position).sub(sun.target.position).normalize();
  _riderAt.copy(rider.position); _riderAt.y += .9;   // (the box round the rider's middle)
  const at = snapShadowBox(_riderAt, d, RIDER_SHADOW.span, RIDER_SHADOW.size, _riderAt);
  L.position.copy(at).addScaledVector(d, 30); L.target.position.copy(at); L.target.updateMatrixWorld();
  return L;
}
const _farAt = new THREE.Vector3(), _farDir = new THREE.Vector3();
export function farCascade(world, centre) {
  const F = FAR_CASCADE[world.qualityKey], sun = world.sun;
  let L = world._farSun;
  if (!F || !sun?.parent || !world.baked || !world.renderer?.shadowMap?.enabled) {
    if (L) { L.parent?.remove(L); L.target.parent?.remove(L.target); L.shadow.dispose(); world._farSun = null; }
    return null;
  }
  if (!L) {
    L = world._farSun = new THREE.DirectionalLight(0x000000, 0);
    L.name = 'Sun far cascade'; L.castShadow = true;
    L.shadow.mapSize.set(F.size, F.size);
    const c = L.shadow.camera, sc = sun.shadow.camera;
    Object.assign(c, { left: -F.span, right: F.span, top: F.span, bottom: -F.span, near: sc.near, far: sc.far }); c.updateProjectionMatrix();
    const k = (F.span / F.size) / ((sc.right || 40) / (sun.shadow.mapSize.x || 2048));   // (its texels against the near box's)
    L.shadow.bias = sun.shadow.bias * Math.min(k, 4); L.shadow.normalBias = sun.shadow.normalBias * Math.min(k, 4); L.shadow.radius = 1;
    const P = sun.parent, after = world._riderSun?.parent === P ? world._riderSun : sun;   // ([7 Dec] after the rider's own map: shadow light 2)
    P.add(L); P.children.splice(P.children.indexOf(L), 1); P.children.splice(P.children.indexOf(after) + 1, 0, L);   // (the order three gives the shadow maps)
    P.add(L.target);
  }
  const d = world.sunDir || _farDir.copy(sun.position).sub(sun.target.position).normalize();
  const at = snapShadowBox(centre, d, F.span, F.size, _farAt);   // (scratch: no allocation a frame)
  const dist = sun.position.distanceTo(sun.target.position) || 2000;
  L.position.copy(at).addScaledVector(d, dist); L.target.position.copy(at); L.target.updateMatrixWorld();
  L.shadow.needsUpdate = true;
  return L;
}

/** The post pass for a world's tier (made, or remade when the tier changes), sized to the canvas. */
export function postFor(world) {
  const tier = postTierFor(world);
  if (!tier) { if (world.post) { world.post.dispose(); world.post = null; } return null; }
  if (world.post && world.post.tier === tier) return world.post;
  world.post?.dispose();
  world.post = new PostFX(world.renderer, { tier });
  const el = world.container || world.renderer.domElement, pr = world.renderer.getPixelRatio();
  world.post.setSize((el?.clientWidth || 1) * pr, (el?.clientHeight || 1) * pr);
  return world.post;
}

/**
 * One frame. opts:
 *   time       the map's time of day (grade preset: midday | morning | afternoon | golden | night)
 *   sky        the map's sky block: airDensity, airFalloff, airBaseM, airFarM, air (strength), shafts, flare, grade
 *   baseY      the air's base height when the sky block has none (a map's water or valley floor)
 *   overcast   0–1 (weather): less bloom and shafts
 *   water      the world has water, a lake or a wet road on screen to reflect (High: the cube capture)
 *   skipReflect  objects left out of the reflection capture (the rider)
 */
export function drawFrame(world, { time = 'midday', sky = {}, baseY = 0, overcast = 0, water = false, skipReflect = [] } = {}) {
  const r = world.renderer, scene = world.scene, camera = world.camera;
  const post = postFor(world);
  // [user 7 Dec] the rider's and pacer's oval ground decal only where the sun casts no shadow (Phone / Low, or shadows
  // off): elsewhere the bike's own shadow is drawn
  const sunCasts = !!(r.shadowMap.enabled && world.sun?.castShadow);
  for (const who of [world.rider, world.pacer]) { const b = who?.group?.getObjectByName?.('rider-ground-shadow'); if (b) b.visible = !sunCasts || sky.grade?.contact === 0; }   // ([central park, 19 Dec 2026] nor where a scene has no contact shadows: the oval alone holds the bike to the road there)
  // ([mobile quality, 21 Dec] a phone: the air, the glow round a low sun and the rider's shadow without a post pass)
  if (!post && MOBILE) phoneLooks(world, { time, overcast, density: sky.airDensity ?? 4.5e-4, falloff: sky.airFalloff ?? 1 / 220, baseY: sky.airBaseM ?? baseY - 5, strength: sky.air ?? 1, shafts: sky.shafts ?? .75 });
  if (!post) { BLUE_T.value = 0; reflectOff(); world._probe?.dispose(); world._probe = null; r.setRenderTarget(null); r.render(scene, camera); return; }
  // the stipples (blue-noise dissolves, cut-out edges) step each frame: the TAA blends them smooth
  BLUE_T.value = (BLUE_T.value + .6180339887) % 1;
  // the look: the time's grade with the map's overrides
  const gkey = `${time}|${JSON.stringify(sky.grade || null)}`;
  if (world._gradeKey !== gkey) { post.setGrade(gradeFor(time, sky.grade)); world._gradeKey = gkey; }
  // the air and the sun
  const A = world._air ||= { sunDir: new THREE.Vector3(0, 1, 0), sunColor: new THREE.Color(), haze: new THREE.Color() };
  if (world.sunDir) A.sunDir.copy(world.sunDir);
  if (world.sun) A.sunColor.copy(world.sun.color).multiplyScalar(world.sun.intensity * .35 * (1 - overcast * .7));
  const fog = scene.fog;
  if (fog?.color) A.haze.copy(fog.color).multiplyScalar(.9); else A.haze.setRGB(.7, .76, .84);
  A.density = sky.airDensity ?? 4.5e-4; A.falloff = sky.airFalloff ?? 1 / 220; A.baseY = sky.airBaseM ?? baseY - 5;
  A.farM = sky.airFarM ?? 0; A.strength = sky.air ?? 1;   // ([user 7 Dec, from the tuner] 1 on every map; was 0.65)
  A.shafts = time === 'night' ? 0 : (sky.shafts ?? .75) * (1 - overcast); A.flare = sky.flare ?? 1;
  // ([sky and atmosphere, 8 Dec] a world with an atmosphere model — Long Valley's ?look=photo — hands its aerial
  //  perspective and valley mist to the post pass: world.airModel { texture, k, reach, mist })
  A.ap = world.airModel || null;
  post.setAtmosphere(A);
  post.skyMesh = world.sky?.mesh || null;   // ([perf pass 2] drawn at half size, behind the scene: post.js step 1)
  // the things that move on their own, for the TAA's mask (looked for once a second: life pools come and go)
  if (!world._movingAt || ++world._movingAt > 60) {
    world._movingAt = 1;
    const found = [], inMov = new Set(), others = [];
    scene.traverse((o) => { if (o !== scene && MOVING.test(o.name || '') && !MOVING.test(o.parent?.name || '')) found.push(o); });
    // (the rider and the pacer first, then the others while the mesh budget lasts)
    found.sort((a, b) => (/^(rider|pacer)$/i.test(b.name) ? 1 : 0) - (/^(rider|pacer)$/i.test(a.name) ? 1 : 0));
    const list = []; let meshes = 0;
    for (const g of found) { let n = 0; g.traverse((o) => { if (o.isMesh) n++; }); if (meshes + n > MOVING_MAX_MESHES && list.length) continue; list.push(g); meshes += n; }
    // ([open items, 6 Dec] the movers on their own layer: the velocity pass draws that layer alone, so a tile streamed in
    //  since this list was made isn't drawn into it — it had hidden a list of every other mesh, a second old)
    for (const o of world._moverMeshes || []) o.layers.disable(MOVER_LAYER);
    const mm = []; for (const g of list) g.traverse((o) => { inMov.add(o); if (o.isMesh || o.isLine || o.isPoints || o.isSprite) { o.layers.enable(MOVER_LAYER); mm.push(o); } });
    world._moving = list; world._others = others; world._moverMeshes = mm;
  }
  post.setMoving(world._moving, null);
  // reflections: the cube capture on High where there's water to show it
  if (post.tier === 'high' && water) {
    const P = (world._probe ||= new ReflectProbe());
    // ([open items, 6 Dec] what the capture leaves out, looked for at the start of each cube (every 36 frames): a list
    //  made once a second had let tiles streamed in since then into the capture — ~85 more draws on a capture frame)
    if (!world._captureSkip || (P.face === 0 && P.t % P.every === 0)) {
      const skip = []; scene.traverse((o) => { if (o !== scene && CAPTURE_SKIP.test(o.name || '') && !CAPTURE_SKIP.test(o.parent?.name || '')) skip.push(o); });
      world._captureSkip = skip;
    }
    P.update(r, scene, camera, [...skipReflect, ...world._captureSkip]);
  }
  else if (world._probe) { world._probe.dispose(); world._probe = null; reflectOff(); }
  // sharpening: matched to the TAA, more as the governor lowers the resolution
  const k = world.governor?.scale ?? 1;
  const sharpen = SHARPEN + (1 - k) * 1.1;
  // the scene's linear fog stands back: the post pass's air is the haze now (as the graph maps did on High)
  let near, far;
  if (fog && 'near' in fog && A.strength > 0) { near = fog.near; far = fog.far; fog.near = A.ap ? 1e6 : near * 2.2; fog.far = A.ap ? 2e6 : far * 1.6; }   // ([sky and atmosphere] the model's haze: no linear fog under it)
  post.render(scene, camera, { sharpen, bloom: post.grade.bloom * (1 - overcast * .5) });
  if (near != null) { fog.near = near; fog.far = far; }
}

/** The world's teardown: the post pass and the reflection capture. */
export function disposeFrame(world) { disposePhoneLooks(world); world._farSun?.shadow.dispose(); world._farSun = null; world.post?.dispose(); world.post = null; world._probe?.dispose(); world._probe = null; reflectOff(); }
