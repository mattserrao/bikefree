// What a phone draws in place of the post pass (mobile quality, 21 Dec 2026; owner: "the visual fidelity is also way lower
// than laptop"). Phones draw straight to the screen, so the laptop's air, sun glow and live shadows never reached them:
//   haze   the post pass's air (its density, height falloff and warm forward glow) in the fog chunks every material already
//          runs (toolbox/atmosphere/haze.js PHONE_AIR): a few instructions, no pass
//   glow   the sky round a low sun, where the laptop has bloom and sun shafts: one additive dome on the far plane
//   cast   the rider's own shadow: the light model drawn from the sun into a 256 px map, laid on the road by one quad that
//          reads the bake too, so the shadow is faint in the shade of a building or a tree
// Called by pipeline.js drawFrame before its plain render. Each has a switch: graph/device.js phoneLook ('?phone=-haze').
import * as THREE from '../../vendor/three.js';
import { phoneLook } from './graph/device.js';
import { PHONE_AIR, PHONE_AIR_COLOR, PHONE_AIR_SUN, PHONE_AIR_DIR } from './toolbox/atmosphere/haze.js';

const _d = new THREE.Vector3(), _c = new THREE.Color(), _s = new THREE.Color();
const clamp01 = (x) => Math.min(1, Math.max(0, x));
const smooth = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
/** How much of the low sun's warmth there is at a sun height (sin of its elevation): all of it at the horizon, none by ~35°. */
export const lowSun = (y) => 1 - smooth(.12, .58, y);

/** o: { time, density, falloff, baseY, strength, shafts, overcast } — the numbers drawFrame gives the post pass. */
export function phoneLooks(world, o) {
  const L = world._phoneLooks ||= {}, night = o.time === 'night', sd = world.sunDir;
  const air = !night && sd && world.gfx?.atmosphere !== false;
  haze(world, o, air && phoneLook('haze') && o.strength > 0);
  glow(world, L, o, air && phoneLook('glow') ? (.65 + .35 * lowSun(sd.y)) * o.shafts / .75 * (1 - o.overcast) : 0);
  cast(world, L, !night && sd && sd.y > .03 && world.gfx?.shadows !== false && phoneLook('cast') ? 1 - o.overcast * .85 : 0);
}

export function disposePhoneLooks(world) {
  const L = world._phoneLooks; if (!L) return;
  PHONE_AIR.x = 0;
  for (const m of [L.glow, L.quad]) { m?.removeFromParent(); m?.geometry.dispose(); m?.material.dispose(); }
  L.body?.material.dispose(); L.rt?.dispose(); world._phoneLooks = null;
}

function haze(world, o, on) {
  PHONE_AIR.x = 0;
  const fog = world.scene.fog; if (!on || !fog?.color) return;
  Object.assign(PHONE_AIR, { x: o.density, y: o.strength, z: o.falloff, w: o.baseY });
  // (the fog chunk runs after the tone mapping, in the screen's own colours: these are set in them)
  const k = lowSun(world.sunDir.y);
  _c.copy(fog.color).multiplyScalar(.9);
  _s.copy(world.sun?.color || _c); const m = Math.max(_s.r, _s.g, _s.b, 1e-3); _s.multiplyScalar(1 / m).lerp(_c, .35);
  _c.convertLinearToSRGB(); _s.convertLinearToSRGB().lerp(_c, 1 - (.35 + .65 * k));
  Object.assign(PHONE_AIR_COLOR, { r: _c.r, g: _c.g, b: _c.b }); Object.assign(PHONE_AIR_SUN, { r: _s.r, g: _s.g, b: _s.b });
  _d.copy(world.sunDir).transformDirection(world.camera.matrixWorldInverse);
  Object.assign(PHONE_AIR_DIR, { x: _d.x, y: _d.y, z: _d.z });
}

function glow(world, L, o, amount) {
  if (!(amount > .01)) { if (L.glow) L.glow.visible = false; return; }
  if (!L.glow) {
    const mat = new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, toneMapped: false,
      uniforms: { uSun: { value: new THREE.Vector3() }, uCol: { value: new THREE.Color() }, uK: { value: 1 } },
      vertexShader: /* glsl */`varying vec3 vDir;
        void main() {
          vDir = position; vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.); gl_Position = p.xyww;
          #ifdef USE_REVERSED_DEPTH_BUFFER
          gl_Position.z = 0.;
          #endif
        }`,
      fragmentShader: /* glsl */`uniform vec3 uSun, uCol; uniform float uK; varying vec3 vDir;
        void main() {
          vec3 d = normalize(vDir); float mu = max(dot(d, uSun), 0.), low = exp(-max(d.y, 0.) * 3.2);
          gl_FragColor = vec4(uCol * uK * ((mu * mu * .42 + .03) * low + pow(mu, 24.) * .2), 1.);
        }` });
    L.glow = new THREE.Mesh(new THREE.SphereGeometry(900, 24, 12), mat);
    L.glow.name = 'Sky glow'; L.glow.frustumCulled = false; L.glow.renderOrder = -1; L.glow.userData.bake = false;
    L.glow.onBeforeRender = (r, sc, cam) => { L.glow.position.setFromMatrixPosition(cam.matrixWorld); L.glow.updateMatrixWorld(); L.glow.modelViewMatrix.multiplyMatrices(cam.matrixWorldInverse, L.glow.matrixWorld); };
    world.scene.add(L.glow);
  }
  const U = L.glow.material.uniforms;
  U.uSun.value.copy(world.sunDir).normalize(); U.uK.value = amount;
  _s.copy(world.sun?.color || _s.set('#ffd9a8')); const m = Math.max(_s.r, _s.g, _s.b, 1e-3);
  U.uCol.value.copy(_s.multiplyScalar(1 / m)).convertLinearToSRGB(); U.uCol.value.g *= .84; U.uCol.value.b *= .55;   // (warmer than the sun itself: it adds to a blue sky)
  L.glow.visible = true;
}

// ---------- the rider's shadow
const R = 1.25;                       // the caster's box, half its size (m)
const MIN_EL = .36;                   // the sun taken no lower than ~21° (sin): a shadow ~5 m long at most
const _up = new THREE.Vector3(), _h = new THREE.Vector3(), _x = new THREE.Vector3(), _at = new THREE.Vector3(), _col = new THREE.Color();
function cast(world, L, amount) {
  const rider = world.rider, geo = rider?.castGeometry?.();
  if (!(amount > .02) || !geo || !rider.group.visible || !rider.group.parent) { if (L.quad) L.quad.visible = false; return; }
  if (!L.quad) makeCast(world, L);
  // the sun, no lower than MIN_EL
  _d.copy(world.sunDir).normalize();
  if (_d.y < MIN_EL) { const f = Math.sqrt((1 - MIN_EL * MIN_EL) / Math.max(1e-4, _d.x * _d.x + _d.z * _d.z)); _d.set(_d.x * f, MIN_EL, _d.z * f); }
  // the rider alone, seen from the sun
  const B = L.body, src = rider.mesh, r = world.renderer, cam = L.cam;
  rider.group.updateWorldMatrix(true, true);
  if (B.geometry !== geo) B.geometry = geo;
  if (B.skeleton !== src.skeleton) B.bind(src.skeleton, src.bindMatrix);
  B.matrix.copy(src.matrixWorld);
  _at.copy(rider.group.position); _at.y += .85;
  cam.position.copy(_at).addScaledVector(_d, 6); cam.up.set(0, 1, 0); cam.lookAt(_at); cam.updateMatrixWorld();
  const was = r.getRenderTarget(), a = r.getClearAlpha(), auto = r.autoClear; r.getClearColor(_col);
  r.setRenderTarget(L.rt); r.setClearColor(0x000000, 0); r.autoClear = true;
  r.render(L.scene, cam);
  r.setRenderTarget(was); r.setClearColor(_col, a); r.autoClear = auto;
  // the quad: on the road's own slope (the bike's), from just up-sun of the wheels to the shadow's end
  const Q = L.quad, U = Q.material.uniforms;
  _up.set(0, 1, 0).applyQuaternion(rider.group.quaternion);
  const su = Math.max(.2, _d.dot(_up)); _h.copy(_up).multiplyScalar(su).sub(_d).normalize(); _x.crossVectors(_up, _h);
  const len = R + 1.9 * Math.sqrt(Math.max(0, 1 - su * su)) / su, half = (len + R) / 2;
  _at.copy(rider.group.position).addScaledVector(_up, .022).addScaledVector(_h, half - R);
  Q.matrix.makeBasis(_x.multiplyScalar(R), _up, _h.multiplyScalar(half)).setPosition(_at); Q.matrixWorldNeedsUpdate = true;
  U.uCast.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
  U.uAt.value.copy(rider.group.position); U.uLen.value = len; U.uK.value = amount;
  const b = world.baked?.uniforms;
  if (b) for (const k of ['bfBakeSun', 'bfBakeBox', 'bfBakeK', 'bfBakeOn']) U[k].value = b[k].value;
  Q.visible = true;
}
function makeCast(world, L) {
  L.rt = new THREE.WebGLRenderTarget(256, 256, { depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false });
  L.cam = new THREE.OrthographicCamera(-R, R, R, -R, .5, 12);
  L.scene = new THREE.Scene();
  L.body = new THREE.SkinnedMesh(world.rider.castGeometry(), new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide, toneMapped: false, depthTest: false, depthWrite: false }));
  L.body.matrixAutoUpdate = false; L.body.frustumCulled = false; L.scene.add(L.body);
  const plane = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), empty = new THREE.DataTexture(new Uint8Array(4), 1, 1); empty.needsUpdate = true;
  L.quad = new THREE.Mesh(plane, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, fog: false, toneMapped: false,
    uniforms: { tCast: { value: L.rt.texture }, uCast: { value: new THREE.Matrix4() }, uAt: { value: new THREE.Vector3() }, uLen: { value: 2 }, uK: { value: 1 },
      bfBakeSun: { value: empty }, bfBakeBox: { value: new THREE.Vector4() }, bfBakeK: { value: new THREE.Vector4() }, bfBakeOn: { value: new THREE.Vector4() } },
    vertexShader: /* glsl */`varying vec3 vW; void main() { vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: /* glsl */`uniform sampler2D tCast, bfBakeSun; uniform mat4 uCast; uniform vec3 uAt; uniform float uLen, uK; uniform vec4 bfBakeBox, bfBakeK, bfBakeOn; varying vec3 vW;
      void main() {
        vec2 uv = (uCast * vec4(vW, 1.)).xy * .5 + .5;
        float far = clamp(length(vW - uAt) / uLen, 0., 1.);
        vec2 e = vec2(mix(.8, 3.4, far) / 256.);   // (softer the farther it falls)
        float s = .25 * (texture2D(tCast, uv + e * vec2(-.4, -1.)).a + texture2D(tCast, uv + e * vec2(1., -.4)).a + texture2D(tCast, uv + e * vec2(.4, 1.)).a + texture2D(tCast, uv + e * vec2(-1., .4)).a);
        float lit = 1.;
        vec2 b = vec2((vW.x - bfBakeBox.x) * bfBakeBox.z, (bfBakeBox.y - vW.z) * bfBakeBox.w);
        if (bfBakeOn.x > .001 && b.x > 0. && b.y > 0. && b.x < 1. && b.y < 1.) lit = smoothstep(-bfBakeK.y, bfBakeK.y, vW.y - bfBakeK.x + bfBakeK.z - texture2D(bfBakeSun, b).r);
        float a = s * mix(.45, 1., lit) * uK * mix(.52, .3, far); if (a < .004) discard;
        gl_FragColor = vec4(.035, .04, .06, a);
      }` }));
  L.quad.name = 'Rider shadow'; L.quad.matrixAutoUpdate = false; L.quad.frustumCulled = false; L.quad.renderOrder = 3; L.quad.userData.bake = false;
  world.scene.add(L.quad);
}
