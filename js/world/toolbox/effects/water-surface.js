// The lake surface: wind ripples (a few travelling wave trains, fading with distance so they never shimmer), the sky
// in the water at grazing angles (Fresnel) and the sun's glitter path — on the world's own water material, so every
// water plane (the main level and each pool) gets it. Options: { ripple: 1 (strength), glint: 1, sky: 0.4 (the most of the sky it shows, at grazing angles) }.
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { PREV, SSR_GLSL } from '../atmosphere/post.js';   // [render wave 4] screen-space reflections (from the last frame)   // [review 27 Nov] T8: a missing shader anchor throws

export const waterSurface = {
  install(world, opts = {}) {
    const m = world.mats.water;
    const U = {
      uTime: { value: 0 },
      uSunDir: { value: new THREE.Vector3(0, 1, 0) },
      uSunCol: { value: new THREE.Color(1, 1, 1) },
      uSky: { value: new THREE.Color('#cfdde8') },
      uRipple: { value: opts.ripple ?? 1 },
      uGlint: { value: opts.glint ?? 1 },
      uSkyMix: { value: opts.sky ?? 0.4 },
      // [reflections] the scene mirrored in the water (High and Ultra on laptops and desktops): tReflect, its projective
      // matrix, on (0/1)
      tReflect: { value: null }, uReflectMat: { value: new THREE.Matrix4() }, uReflectOn: { value: 0 },
      uWaterOn: { value: 1 },   // [review 27 Nov] dispose() switches the surface off here (see below)
    };
    const R = planarReflection(world, m, U, opts);
    // [review 27 Nov] The wrapper stays on the material for good: dispose() used to put back the onBeforeCompile and
    // cache key from before install, dropping the baked-light and look patches chained on after it (their WeakSets
    // never patch a material twice, so they were lost for good). Off is a uniform now; a second install on the same
    // material swaps in its uniforms (H.U) and recompiles, rather than wrapping again.
    const H = m.userData.bfWater;
    if (H) { H.U = U; m.needsUpdate = true; } else install(m, (m.userData.bfWater = { U }));
    return {
      tick(t) {
        U.uTime.value = t;
        R?.tick();
        if (world.sunDir) U.uSunDir.value.copy(world.sunDir);
        if (world.sun) U.uSunCol.value.copy(world.sun.color).multiplyScalar(Math.min(1.4, world.sun.intensity * 0.5));
        // the sky it mirrors: the sky's own colour, a little toward the horizon's haze
        const bg = world.scene?.background;
        if (bg?.isColor) { U.uSky.value.copy(bg); if (world.scene.fog) U.uSky.value.lerp(world.scene.fog.color, 0.3); }
      },
      /** [perf wave A, #10] the reflection drawn now, whatever the frame (the frame audit counts it) */
      prepass() { R?.tick(true); },
      dispose() { R?.dispose(); U.uWaterOn.value = 0; },
      /** [render wave 4] the planar reflection drawn (High and Ultra on laptops and desktops): the world then needs no SSR */
      planar: !!R,
    };
  },
};

/** The surface's shader patch, chained on the water material's own onBeforeCompile (once per material). */
function install(m, H) {
  const prev = m.onBeforeCompile, prevKey = m.customProgramCacheKey();
  m.onBeforeCompile = (shader, renderer) => {
    prev?.call(m, shader, renderer);
    Object.assign(shader.uniforms, H.U, PREV);
    shader.vertexShader = shader.vertexShader
      .replace(anchor('#include <common>'), '#include <common>\nvarying vec3 bfWaterP;')
      .replace(anchor('#include <project_vertex>'), '#include <project_vertex>\nbfWaterP = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    shader.fragmentShader = shader.fragmentShader
      .replace(anchor('#include <common>'), `#include <common>
varying vec3 bfWaterP;
uniform float uTime, uRipple, uGlint, uSkyMix;
uniform vec3 uSunDir, uSunCol, uSky;
uniform sampler2D tReflect; uniform mat4 uReflectMat; uniform float uReflectOn, uWaterOn;
${SSR_GLSL}
// a wave train's slope: amplitude a, wave number k (rad/m), along d, at speed c (m/s)
vec2 bfWave(vec2 p, vec2 d, float k, float a, float c) { return d * (a * k * cos(dot(p, d) * k - uTime * c * k)); }`)
      .replace(anchor('#include <opaque_fragment>'), `if (uWaterOn > .5) {

  vec3 V = cameraPosition - bfWaterP; float dist = length(V); V /= dist;
  vec2 p = bfWaterP.xz;
  // the ripples: a long swell and three wind trains, their slopes summed; small ones fade first with distance
  float near = 1.0 / (1.0 + dist / 220.0), fine = 1.0 / (1.0 + dist / 70.0);
  vec2 g = bfWave(p, vec2(0.81, 0.59), 0.19, 0.045, 1.7) * near
         + bfWave(p, vec2(0.28, 0.96), 0.47, 0.026, 1.2) * near
         + bfWave(p, vec2(0.99, -0.12), 0.83, 0.016, 0.9) * near
         + bfWave(p, vec2(-0.56, 0.83), 1.37, 0.010, 0.7) * fine
         + bfWave(p, vec2(0.70, -0.71), 2.31, 0.006, 0.55) * fine
         + bfWave(p, vec2(-0.12, 0.99), 3.73, 0.004, 0.45) * fine;
  // cat's-paws: gusts that roughen patches of the lake and leave others glassy (breaks the trains' regular stripes)
  float gust = 0.55 + 0.45 * sin(p.x * 0.013 + uTime * 0.11 + sin(p.y * 0.017 - uTime * 0.07) * 2.3) * sin(p.y * 0.011 + p.x * 0.004 + uTime * 0.05);
  g *= gust;
  vec3 N = normalize(vec3(-g.x * uRipple, 1.0, -g.y * uRipple));
  float ndv = max(dot(N, V), 0.0), fres = 0.03 + 0.97 * pow(1.0 - ndv, 5.0);
  vec3 mirrored = uSky;
  if (uReflectOn > .5) {
    // the mirrored scene, nudged by the ripples' slope (more up close), the sky where it shows nothing
    vec4 rc = uReflectMat * vec4(bfWaterP, 1.0);
    vec2 ruv = rc.xy / rc.w + N.xz * (0.018 * near + 0.004);
    vec4 rs = texture2D(tReflect, clamp(ruv, 0.002, 0.998));
    mirrored = rs.rgb;   // (the target is cleared to the sky's background: alpha-to-coverage leaves read as specks if blended by alpha)
  }
  // the sun's glitter: a sharp highlight broken up by the ripples (wider and softer for a low sun)
  vec3 R = reflect(-V, N);
  float mirrorK = uReflectOn;
  if (uReflectOn < .5) {
    // [render wave 4] no planar reflection (Balanced and lower, phones): the last frame's picture along the reflected
    // ray, the banks and trees where it finds them, the sky where it doesn't
    vec4 ssr = bfSSR(bfWaterP + vec3(0., .05, 0.), normalize(vec3(R.x, max(R.y, .02), R.z)));
    mirrored = mix(mirrored, ssr.rgb, ssr.a); mirrorK = ssr.a;
  }
  outgoingLight = mix(outgoingLight, mirrored, fres * mix(uSkyMix, max(uSkyMix, 0.75), mirrorK));
  float s = max(dot(R, uSunDir), 0.0);
  float sparkle = smoothstep(0.35, 1.0, sin(p.x * 3.1 + uTime * 2.3) * sin(p.y * 2.7 - uTime * 1.9) + 0.4 * sin(p.x * 7.3 - p.y * 5.9 + uTime * 3.1));
  float glint = pow(s, 600.0) * 9.0 * (0.25 + 1.5 * sparkle * fine + 0.3 * near) + pow(s, 60.0) * 0.07;
  outgoingLight += uSunCol * glint * uGlint;
  diffuseColor.a = mix(diffuseColor.a, 1.0, fres * 0.5);
}
#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => `${prevKey}|bf-water-4`;
  m.needsUpdate = true;
}

/**
 * [reflections] (user, 26 Nov — Zwift Ultra reflects the world in water): a mirrored camera renders the scene, water
 * hidden and clipped at the surface, into a reduced target; the water samples it projectively. High and Ultra on
 * laptops and desktops: Ultra every frame at half size, High every other frame at a third. Off on phones and lower.
 * [review 27 Nov] Clipped by the mirrored camera's own projection (an oblique near plane: obliqueNear), not by
 * renderer.clippingPlanes: in r187 numClippingPlanes is a program parameter, so the old pass made every lit material
 * switch program twice a frame (parameters and cache key rebuilt each time) and compiled a clipped twin of each on the
 * first reflected frame (not shader-warmed).
 */
function planarReflection(world, waterMat, U, opts) {
  const nav = globalThis.navigator, ua = nav?.userAgent || '';
  const mobile = /iPhone|iPad|iPod|Android|Mobile/.test(ua) || (/Macintosh/.test(ua) && nav?.maxTouchPoints > 1);
  const q = world.qualityKey;
  if (opts.reflect === false || mobile || !(q === 'high' || q === 'ultra') || !world.renderer) return null;
  // [perf wave A, #1] High every third frame (was every other), Ultra every other (was every frame): the reflection is
  // ripple-broken and moves slowly — the frames between reuse the last one
  const scale = q === 'ultra' ? .5 : .34, every = q === 'ultra' ? 2 : 3;
  const rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: q === 'ultra' ? 4 : 2 });   // (MSAA: the trees' alpha-to-coverage edges resolve smooth)
  rt.texture.generateMipmaps = false;
  const cam = new THREE.PerspectiveCamera(), plane = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), clip = new THREE.Vector4();
  const P = new THREE.Vector3(), N = new THREE.Vector3(0, 1, 0), view = new THREE.Vector3(), target = new THREE.Vector3(),
    look = new THREE.Vector3(), rot = new THREE.Matrix4(), size = new THREE.Vector2();
  const bias = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1);
  let frame = 0, waters = [], found = -Infinity, clearCol = new THREE.Color(), small = [];
  // [perf wave A, #1] what the mirror leaves out: the small near detail a ripple-broken reflection never shows (the
  // ground cover, the verges' plants, yard props, driveways, wires, lamps, parked cars, the life on the roads, the air's
  // particles). The reflection had drawn ~90 % of the frame again (CNY canal: 191 calls vs 207 for the view itself).
  const SMALL = /^(Ground cover|Street furniture|Home detail|Driveways|Car contact|Ditches|Wires|Storefronts|Verge|Lamps|Lamp glows|Parked cars|Road riders|Sun beams|Ground mist|Chimney smoke|Birds|Drifting leaves|Spill|Mailbox|Fence|Figures|People|Pedestrians|Weeds|Flowers|Leaf litter|Roadside businesses|Benches|Signs)/i;
  // [perf wave A, #1] water on screen: a few rays from the camera through the lower part of the view to the water's
  // level — any landing within 1.5 km on water (the world's own test) turns the mirror on; none: no reflection drawn
  // (it had been drawn whenever water was within 900 m, seen or not). Worlds without the test: always on.
  const ray = new THREE.Vector3(), ndc = new THREE.Vector3();
  const fr = new THREE.Frustum(), pm = new THREE.Matrix4(), wb = new THREE.Box3();
  const waterSeen = (y) => {
    const W = world, cam = world.camera, c = cam.position;
    // a pool, a canal, a park lake (its own mesh): its box in the view, within 1.5 km
    pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); fr.setFromProjectionMatrix(pm);
    let big = false;
    for (const w of waters) {
      if (!w.visible) continue;
      w.geometry.boundingBox || w.geometry.computeBoundingBox();
      const b = w.geometry.boundingBox;
      if (b.max.x - b.min.x > 3000) { big = true; continue; }
      wb.copy(b).applyMatrix4(w.matrixWorld);
      if (wb.distanceToPoint(c) < 1500 && fr.intersectsBox(wb)) return true;
    }
    if (!big) return false;
    // the map-wide river plane (under the ground everywhere but the river): rays to it, the world's own water test
    const test = W.city?.inWater ? (x, z) => W.city.inWater(x, z) : null;
    if (!test) return true;
    for (let i = 0; i < 9; i++) for (let j = 0; j < 6; j++) {
      ndc.set(-1 + (i + .5) / 9 * 2, -1 + (j + .5) / 6 * 1.4, .5).unproject(cam);
      ray.copy(ndc).sub(c).normalize();
      if (ray.y > -1e-3) continue;
      const t = (y - c.y) / ray.y; if (t <= 0 || t > 1500) continue;
      if (test(c.x + ray.x * t, c.z + ray.z * t)) return true;
    }
    return false;
  };   // [review 27 Nov] (-1 left the first 60 frames without a water list: no reflection on a ride's first ~2 s, nor in a still)
  U.tReflect.value = rt.texture;
  const surfaceY = () => {
    // the water plane the camera is over or nearest (the river level, or a pool's)
    if (frame - found > 60) { found = frame; waters = []; small = []; world.scene.traverse((o) => { if (o.isMesh && o.material === waterMat) waters.push(o); if (o.name && SMALL.test(o.name)) small.push(o); }); }
    const c = world.camera.position; let best = null, bd = Infinity;
    for (const w of waters) {
      if (!w.visible) continue;
      w.geometry.boundingBox || w.geometry.computeBoundingBox();
      const b = w.geometry.boundingBox, wp = w.getWorldPosition(P);
      const dx = Math.max(0, wp.x + b.min.x - c.x, c.x - wp.x - b.max.x), dz = Math.max(0, wp.z + b.min.z - c.z, c.z - wp.z - b.max.z);
      // (a pool — a park lake — before the map-wide river plane under it: the big plane only where no pool is near)
      const big = (b.max.x - b.min.x) > 3000, y = wp.y + b.max.y, d = Math.hypot(dx, dz) + (y > c.y ? 1e6 : 0) + (big ? 400 : 0);
      if (d < bd) { bd = d; best = y; }
    }
    return bd < 900 ? best : null;
  };
  return {
    tick(force = false) {
      frame++;
      const r = world.renderer, camera = world.camera;
      if (!camera || (frame % every && !force)) return;
      const y = surfaceY();
      if (y == null) { U.uReflectOn.value = 0; return; }
      camera.updateMatrixWorld();
      if (!waterSeen(y)) return;   // (nothing on screen to mirror: the last picture kept for when it shows again)
      r.getDrawingBufferSize(size);
      const w = Math.max(16, Math.round(size.x * scale)), h = Math.max(16, Math.round(size.y * scale));
      if (rt.width !== w || rt.height !== h) rt.setSize(w, h);
      // the mirrored camera (three's Reflector: the eye and its look-at point reflected in the plane)
      camera.updateMatrixWorld();
      const reflY = y;
      P.set(camera.position.x, reflY, camera.position.z);
      view.copy(P).sub(camera.position);
      if (view.dot(N) > 0) { U.uReflectOn.value = 0; return; }
      view.reflect(N).negate().add(P);
      rot.extractRotation(camera.matrixWorld);
      look.set(0, 0, -1).applyMatrix4(rot).add(camera.position);
      target.copy(P).sub(look).reflect(N).negate().add(P);
      cam.position.copy(view);
      cam.up.set(0, 1, 0).applyMatrix4(rot).reflect(N);
      cam.lookAt(target);
      cam.near = camera.near; cam.far = camera.far; cam.projectionMatrix.copy(camera.projectionMatrix);
      // (the renderer recomputes a camera's projection from fov and aspect the first time it meets a reversed depth
      //  buffer: flag it as the world camera is, so it keeps the oblique matrix)
      cam._reversedDepth = camera.reversedDepth === true;
      cam.updateMatrixWorld(); cam.matrixWorldInverse.copy(cam.matrixWorld).invert();
      U.uReflectMat.value.copy(bias).multiply(cam.projectionMatrix).multiply(cam.matrixWorldInverse);
      // everything below the surface clipped by the projection's near plane (2 cm under it)
      plane.constant = -reflY + .02;
      obliqueNear(cam.projectionMatrix, plane, cam.matrixWorldInverse, cam.reversedDepth, clip);
      cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
      // draw: the water hidden, no shadow-map refresh
      const prevT = r.getRenderTarget(), prevAuto = r.shadowMap.autoUpdate, prevVis = waterMat.visible;
      r.getClearColor(clearCol); const prevA = r.getClearAlpha();
      waterMat.visible = false; r.shadowMap.autoUpdate = false;
      const hid = []; for (const o of small) if (o.visible) { o.visible = false; hid.push(o); }
      r.setRenderTarget(rt); r.setClearColor(0x000000, 0); r.clear();
      r.render(world.scene, cam);
      for (const o of hid) o.visible = true;
      r.setRenderTarget(prevT); r.shadowMap.autoUpdate = prevAuto; waterMat.visible = prevVis;
      r.setClearColor(clearCol, prevA);
      U.uReflectOn.value = 1;
    },
    dispose() { rt.dispose(); U.tReflect.value = null; U.uReflectOn.value = 0; },
  };
}

/**
 * [review 27 Nov] Makes the perspective projection P's near plane the world plane `plane` (what is on its normal's side
 * is kept), for a camera with view matrix `view` (Lengyel's oblique near-plane clipping, as three's Reflector does it).
 * The far plane tilts to pass through the frustum's far corner, so the original view volume above the plane stays in.
 * reversed: P is a reversed-depth matrix (near at z = w, far at z = 0) rather than OpenGL's (-w … w). out: a Vector4
 * scratch. Returns P.
 */
export function obliqueNear(P, plane, view, reversed, out = new THREE.Vector4()) {
  const n = _plane.copy(plane).applyMatrix4(view), e = P.elements;
  const C = out.set(n.normal.x, n.normal.y, n.normal.z, n.constant);   // the plane in view space (the camera on its back side)
  // the far corner on the side away from the plane, in view space (w scaled so that clip w = 1)
  const q = _q.set((Math.sign(C.x) + e[8]) / e[0], (Math.sign(C.y) + e[9]) / e[5], -1, reversed ? e[10] / e[14] : (1 + e[10]) / e[14]);
  if (reversed) {
    // near: row4 - row3 = aC; far (row3 = 0) through q: a = 1 / (C·q)
    C.multiplyScalar(1 / C.dot(q));
    e[2] = -C.x; e[6] = -C.y; e[10] = -1 - C.z; e[14] = -C.w;
  } else {
    // near: row4 + row3 = aC; far (row4 - row3 = 0) through q: a = 2 / (C·q)
    C.multiplyScalar(2 / C.dot(q));
    e[2] = C.x; e[6] = C.y; e[10] = C.z + 1; e[14] = C.w;
  }
  return P;
}
const _plane = new THREE.Plane(), _q = new THREE.Vector4();
