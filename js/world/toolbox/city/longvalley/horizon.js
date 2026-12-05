// Long Valley's horizon ring [4 Dec 2026, "distance/skyline"]: three far ranges of hills round the whole horizon, a cylinder that
// follows the camera (radius 7400 m, inside the camera's 9000 and the sky dome's 8500), one read of lv-ridge (R, G, B = the far,
// middle and near range's coverage, periodic round the ring). Tinted from the scene's fog colour (so it follows the sun and the
// night with the sky's own horizon), the far range most into the haze. Nothing is built on Light (phones) or before the sheet's
// textures have arrived (the ring is invisible until then).
import * as THREE from '../../../../../vendor/three.js';
import { TRIM } from '../../materials/lv-trim.js';

export function horizonModels(ctx) {
  const { host, local } = ctx;
  let mesh = null;
  // [pass 2] The open sea: the coast runs NW to SE from the lighthouse to the cliffs and the sea lies on its SW side — a ring point over
  // the sea (the half-plane beyond that line, taken at the ring's own radius from the camera) gets no ranges, a sea band instead.
  // So near the coast the west and south-west horizon is open water; from inland (the high country) the ring's points stay over land.
  const A = local(44.298643, -3.5136813), B = local(44.2791931, -3.4874484), land = local(44.31, -3.45);
  let nx = -(B.z - A.z), nz = B.x - A.x; const nl = Math.hypot(nx, nz) || 1; nx /= nl; nz /= nl;
  if ((land.x - A.x) * nx + (land.z - A.z) * nz > 0) { nx = -nx; nz = -nz; }   // (pointing away from the land)
  const coast = { x: A.x, z: A.z, nx, nz };
  return {
    models: {},
    finish() {
      if (host.qualityKey === 'low' || !host.profile?.trims) return;
      const R = 7400, Hm = 460, g = new THREE.CylinderGeometry(R, R, Hm, 96, 1, true);
      g.translate(0, Hm / 2, 0);
      const m = new THREE.ShaderMaterial({
        transparent: true, depthWrite: false, side: THREE.BackSide, fog: false,
        uniforms: { uRidge: TRIM.ridge, uOn: TRIM.dist, uFog: { value: new THREE.Color('#9fb4c4') }, uLum: { value: 1 }, uCam: { value: new THREE.Vector2() }, uCoast: { value: new THREE.Vector4(coast.x, coast.z, coast.nx, coast.nz) }, uBoost: { value: host.qualityKey === 'ultra' ? 1.25 : 1 } },
        vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
        fragmentShader: `uniform sampler2D uRidge; uniform float uOn, uLum, uBoost; uniform vec3 uFog; uniform vec2 uCam; uniform vec4 uCoast; varying vec2 vUv;
          void main(){
            if (uOn < .5) discard;
            vec3 c = texture2D(uRidge, vec2(vUv.x * 2., 1. - vUv.y)).rgb;   // (twice round: a finer skyline)
            // [pass 2] over the sea: the ring point's side of the coast line (u 0 = +z south, .25 = +x east: x = sin, z = cos)
            float th = vUv.x * 6.2831853;
            vec2 P = uCam + 7400. * vec2(sin(th), cos(th));
            float sea = smoothstep(-300., 1200., dot(P - uCoast.xy, uCoast.zw));
            c *= 1. - sea;
            if (sea > .01 && vUv.y < .33) {
              // the open sea's far band: the haze a touch bluer, soft at both edges (no hard stripe: the water's own far colour is the haze), up into the sky
              float lum0 = dot(uFog, vec3(.3, .55, .15));
              vec3 sc = mix(uFog, vec3(.2, .36, .5) * max(lum0, .09), .16);
              float edge = smoothstep(.0, .035, vUv.y) * (1. - smoothstep(.12, .3, vUv.y));
              gl_FragColor = vec4(sc * uLum, sea * edge * .42);
              return;
            }
            // far range lightest (nearest the fog), near range darkest; each layer drawn over the one behind it
            float lum = dot(uFog, vec3(.3, .55, .15));
            vec3 blue = vec3(.34, .46, .64) * max(lum, .08);
            vec3 col = uFog; float a = 0.;
            col = mix(col, mix(uFog, blue, min(.28 * uBoost, .9)), c.r); a = max(a, min(c.r * .8 * uBoost, 1.));
            col = mix(col, mix(uFog, blue, min(.5 * uBoost, .95)), c.g);  a = max(a, min(c.g * .88 * uBoost, 1.));
            col = mix(col, mix(uFog, blue, min(.75 * uBoost, 1.)), c.b); a = max(a, min(c.b * .92 * uBoost, 1.));
            if (a < .01) discard;
            gl_FragColor = vec4(col * uLum, a);
          }`,
      });
      mesh = new THREE.Mesh(g, m);
      mesh.renderOrder = -2; mesh.frustumCulled = false;
      mesh.onBeforeRender = (renderer, scene, camera) => {
        mesh.position.set(camera.position.x, camera.position.y - 140, camera.position.z);
        if (scene.fog) m.uniforms.uFog.value.copy(scene.fog.color);
        m.uniforms.uCam.value.set(camera.position.x, camera.position.z);
      };
      host.group.add(mesh); host.own?.(g); host.own?.(m);
    },
    setNight(v) { if (mesh) mesh.material.uniforms.uLum.value = 1 - .45 * v; },
  };
}
