// The sky: a dome in place of the flat background colour — the zenith's blue down to the horizon's haze (the fog's
// colour, so distant land melts into it), a glow round the sun (warm, wide at golden hour), and a few clouds drifting
// across it, lit warm on the sun's side and cool-grey under. One draw call, drawn first, never fogged.
// Options: { clouds: 0.42 (cover), glow: 1, speed: 1 }.
import * as THREE from '../../../../vendor/three.js';
import { NOISE_GLSL } from '../materials/glsl-noise.js';   // [blocks] shared GLSL
import { SKY_GLSL } from '../atmosphere/sky-dome.js';   // [fidelity2] the shared realistic sky

const VERT = /* glsl */`
  varying vec3 vDir;
  void main() {
    vDir = normalize(position);
    vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    gl_Position = p.xyww;   // (on the far plane: behind everything)
    // [legacy restore, 12 Dec] the far plane is depth 0 with a reversed depth buffer (the route scenes' renderer where
    //  EXT_clip_control exists: world.js): at w/w = 1 the dome sat on the NEAR plane and, drawn after the solid scene
    //  since perf pass 2 (renderOrder 1.5), passed the depth test over every pixel — Going-to-the-Sun "bright white"
    #ifdef USE_REVERSED_DEPTH_BUFFER
    gl_Position.z = 0.;
    #endif
  }`;
const FRAG = /* glsl */`
  uniform vec3 uZenith, uHorizon, uSunCol, uSunDir;
  uniform float uTime, uCover, uGlow;
  varying vec3 vDir;
  ${NOISE_GLSL}
  ${SKY_GLSL}
  void main() {
    vec3 d = normalize(vDir);
    // [fidelity2] the shared realistic sky (sky-dome.js SKY_GLSL), its glow scaled by the scene's option
    vec3 col = d.y < -.05 ? uHorizon : bfSky(d, normalize(uSunDir), uHorizon, uZenith, uSunCol * uGlow, uCover, uTime, 0.);
    gl_FragColor = vec4(col, 1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`;

export const sky = {
  install(world, opts = {}) {
    const U = {
      uZenith: { value: new THREE.Color() }, uHorizon: { value: new THREE.Color() }, uSunCol: { value: new THREE.Color() },
      uSunDir: { value: new THREE.Vector3(0, 1, 0) }, uTime: { value: 0 }, uCover: { value: opts.clouds ?? 0.42 }, uGlow: { value: opts.glow ?? 1 },
    };
    const mat = new THREE.ShaderMaterial({ uniforms: U, vertexShader: VERT, fragmentShader: FRAG, side: THREE.BackSide, depthWrite: false, depthTest: true, fog: false });
    const dome = new THREE.Mesh(new THREE.SphereGeometry(1000, 32, 16), mat);
    dome.name = 'Sky dome'; dome.frustumCulled = false; dome.renderOrder = 1.5; dome.userData.bake = false;   // ([perf pass 2] after the model's sky (1), over it as before; both after the solid scene, so only the sky's pixels are shaded)
    // (it follows whichever camera draws it, before it draws)
    dome.onBeforeRender = (r, sc, cam) => { dome.position.setFromMatrixPosition(cam.matrixWorld); dome.updateMatrixWorld(); };   // ([8 Dec] the camera's world position: a cube capture's cameras have a local one, (0, 0, 0))
    world.scene.add(dome);
    const speed = opts.speed ?? 1;
    return {
      tick(t) {
        U.uTime.value = t * speed;
        const bg = world.scene.background;
        if (bg?.isColor) U.uZenith.value.copy(bg);
        if (world.scene.fog) U.uHorizon.value.copy(world.scene.fog.color);
        if (world.sunDir) U.uSunDir.value.copy(world.sunDir);
        if (world.sun) U.uSunCol.value.copy(world.sun.color);
      },
      dispose() { world.scene.remove(dome); dome.geometry.dispose(); mat.dispose(); },
    };
  },
};
