// Long Valley's horizon ring [4 Dec 2026, "distance/skyline"]: three far ranges of hills round the whole horizon, a cylinder that
// follows the camera (radius 7400 m, inside the camera's 9000 and the sky dome's 8500), one read of lv-ridge (R, G, B = the far,
// middle and near range's coverage, periodic round the ring). Tinted from the scene's fog colour (so it follows the sun and the
// night with the sky's own horizon), the far range most into the haze. Nothing is built on Light (phones) or before the sheet's
// textures have arrived (the ring is invisible until then).
import * as THREE from '../../../../../vendor/three.js';
import { TRIM } from '../../materials/lv-trim.js';

export function horizonModels(ctx) {
  const { host } = ctx;
  let mesh = null;
  return {
    models: {},
    finish() {
      if (host.qualityKey === 'low' || !host.profile?.trims) return;
      const R = 7400, Hm = 460, g = new THREE.CylinderGeometry(R, R, Hm, 96, 1, true);
      g.translate(0, Hm / 2, 0);
      const m = new THREE.ShaderMaterial({
        transparent: true, depthWrite: false, side: THREE.BackSide, fog: false,
        uniforms: { uRidge: TRIM.ridge, uOn: TRIM.dist, uFog: { value: new THREE.Color('#9fb4c4') }, uLum: { value: 1 } },
        vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
        fragmentShader: `uniform sampler2D uRidge; uniform float uOn, uLum; uniform vec3 uFog; varying vec2 vUv;
          void main(){
            if (uOn < .5) discard;
            vec3 c = texture2D(uRidge, vec2(vUv.x * 2., 1. - vUv.y)).rgb;   // (twice round: a finer skyline)
            // far range lightest (nearest the fog), near range darkest; each layer drawn over the one behind it
            float lum = dot(uFog, vec3(.3, .55, .15));
            vec3 blue = vec3(.34, .46, .64) * max(lum, .08);
            vec3 col = uFog; float a = 0.;
            col = mix(col, mix(uFog, blue, .28), c.r); a = max(a, c.r * .8);
            col = mix(col, mix(uFog, blue, .5), c.g);  a = max(a, c.g * .88);
            col = mix(col, mix(uFog, blue, .75), c.b); a = max(a, c.b * .92);
            if (a < .01) discard;
            gl_FragColor = vec4(col * uLum, a);
          }`,
      });
      mesh = new THREE.Mesh(g, m);
      mesh.renderOrder = -2; mesh.frustumCulled = false;
      mesh.onBeforeRender = (renderer, scene, camera) => {
        mesh.position.set(camera.position.x, camera.position.y - 140, camera.position.z);
        if (scene.fog) m.uniforms.uFog.value.copy(scene.fog.color);
      };
      host.group.add(mesh); host.own?.(g); host.own?.(m);
    },
    setNight(v) { if (mesh) mesh.material.uniforms.uLum.value = 1 - .45 * v; },
  };
}
