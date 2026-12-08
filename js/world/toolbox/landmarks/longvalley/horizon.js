// Long Valley's horizon ring [4 Dec 2026, "distance/skyline"]: three far ranges of hills round the whole horizon, a cylinder that
// follows the camera (radius 7400 m, inside the camera's 9000 and the sky dome's 8500), one read of lv-ridge (R, G, B = the far,
// middle and near range's coverage, periodic round the ring). Tinted from the scene's fog colour (so it follows the sun and the
// night with the sky's own horizon), the far range most into the haze. Nothing is built on Light (phones) or before the sheet's
// textures have arrived (the ring is invisible until then).
// [pass 3] (1) The ring's colours are authored as display values and now go out through the colour-space chunk (as linear, encoded
// on the canvas): before, Balanced drew them raw and the post pass (High, Ultra) encoded them again, brightening the ranges into
// the haze, so on Ultra the far ranges nearly vanished. Every tier now gives the same picture (uBoost 1 on all). (2) The open sea:
// a mask per bearing (128 bins) of where the terrain is sea out to the ring's radius, resampled as the camera moves, not an endless
// line through the coast: ranges stay out of real sea sectors only, and the sea's far edge is one thin, cool horizon line at the true
// sea horizon for the camera's height (the ring drops with a high camera so the line is always inside it).
import * as THREE from '../../../../../vendor/three.js';
import { TRIM } from '../../materials/lv-trim.js';

export function horizonModels(ctx) {
  const { host, local, L } = ctx;
  let mesh = null;
  const R = 7400, HM = 800, NB = 128, SEA_TOP = 1.2;
  const mask = new Uint8Array(NB), maskTex = new THREE.DataTexture(mask, NB, 1, THREE.RedFormat);
  maskTex.minFilter = maskTex.magFilter = THREE.LinearFilter; maskTex.wrapS = THREE.RepeatWrapping; maskTex.needsUpdate = true;
  let at = { x: 1e9, z: 1e9 };
  // the sea along each bearing: the share of the samples out to the ring's radius (at 1.2, 2.4, 3.6, 4.8, 6, 7.4 km) that are open sea
  // (terrain under the sea's top; beyond the grid the edge's height holds, and the western edge is water)
  const sampleMask = (cx, cz) => {
    for (let i = 0; i < NB; i++) {
      const th = (i + .5) / NB * Math.PI * 2, sx = Math.sin(th), sz = Math.cos(th);
      let n = 0; for (let k = 1; k <= 6; k++) { const d = k < 6 ? k * 1200 : R; if ((L.heightAt(cx + sx * d, cz + sz * d) ?? 99) < SEA_TOP) n++; }
      mask[i] = n >= 5 ? 255 : n >= 3 ? Math.round((n - 2) / 3 * 255) : 0;
    }
    maskTex.needsUpdate = true;
  };
  void local;
  // [pass 4] the sea line's strength: High and Ultra's post pass (exposure, tone map, bloom over the bright haze) took it from a grey
  // line to a faint one (Ultra: 216 against 255 round it, Balanced 155), so there it is cooler and more opaque
  const lineFor = (m, key) => { const post = key === 'high'; m.uniforms.uLine.value.set(post ? .85 : .55, post ? .95 : .6); };
  return {
    models: {},
    finish() {
      if (host.qualityKey === 'low' || !host.profile?.trims) return;
      const g = new THREE.CylinderGeometry(R, R, HM, 96, 1, true);
      g.translate(0, HM / 2, 0);
      const m = new THREE.ShaderMaterial({
        transparent: true, depthWrite: false, side: THREE.BackSide, fog: false,
        uniforms: { uRidge: TRIM.ridge, uOn: TRIM.dist, uFog: { value: new THREE.Color('#9fb4c4') }, uLum: { value: 1 }, uSea: { value: maskTex }, uD: { value: 140 }, uCamH: { value: 80 }, uLine: { value: new THREE.Vector2(.55, .6) } },
        vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
        fragmentShader: `uniform sampler2D uRidge, uSea; uniform float uOn, uLum, uD, uCamH; uniform vec2 uLine; uniform vec3 uFog; varying vec2 vUv;
          void main(){
            if (uOn < .5) discard;
            float lum0 = dot(uFog, vec3(.3, .55, .15));
            float hrel = ${HM.toFixed(1)} * vUv.y - uD;                       // metres above the camera's own horizontal, at the ring
            float rv = (hrel + 140.) / 460.;                                  // the ranges' own frame (the ring as it was: 140 m under the camera, 460 m tall)
            float sea = texture2D(uSea, vec2(vUv.x, .5)).r;
            vec3 c = rv > 0. && rv < 1. ? texture2D(uRidge, vec2(vUv.x * 2., 1. - rv)).rgb : vec3(0.);   // (twice round: a finer skyline)
            c *= 1. - sea;
            // the open sea's far edge: ONE thin, cool line where the water meets the sky (at the sea level's own dip for this camera height), nothing else
            float dh = hrel + uCamH;
            float line = sea * exp(-dh * dh / (2. * 14. * 14.));
            vec3 col = uFog; float a = 0.;
            // far range lightest (nearest the fog), near range darkest; each layer drawn over the one behind it
            vec3 blue = vec3(.34, .46, .64) * max(lum0, .08);
            col = mix(col, mix(uFog, blue, .28), c.r); a = max(a, min(c.r * .8, 1.));
            col = mix(col, mix(uFog, blue, .5), c.g);  a = max(a, min(c.g * .88, 1.));
            col = mix(col, mix(uFog, blue, .75), c.b); a = max(a, min(c.b * .92, 1.));
            vec3 sc = mix(uFog, vec3(.5, .68, .88) * max(lum0, .12), uLine.x);
            col = mix(col, sc, line); a = max(a, line * uLine.y);
            if (a < .01) discard;
            // (authored as display values: out as linear, so the canvas and the post pass's linear target both give the same colours)
            gl_FragColor = vec4(pow(col * uLum, vec3(2.2)), a);
            #include <colorspace_fragment>
          }`,
      });
      lineFor(m, host.qualityKey);
      mesh = new THREE.Mesh(g, m);
      mesh.renderOrder = -2; mesh.frustumCulled = false;
      // ([8 Dec] the far mountain blinking on High, every 6th frame: the reflection capture draws the scene with the cube
      //  camera's six cameras, whose .position is local — (0, 0, 0) — so the ring moved to the world's origin; and with its
      //  matrix only brought up to date at the next render's start, the frame after each capture face drew the ranges
      //  kilometres off. Now the camera's world position, and the matrix updated here.)
      const cw = new THREE.Vector3();
      mesh.onBeforeRender = (renderer, scene, camera) => {
        const cp = cw.setFromMatrixPosition(camera.matrixWorld);
        const camH = Math.max(1, cp.y - .35), D = Math.max(140, camH + 70);   // (a high camera: the ring lower, its ranges at the same angles)
        mesh.position.set(cp.x, cp.y - D, cp.z); mesh.updateMatrixWorld();
        m.uniforms.uD.value = D; m.uniforms.uCamH.value = camH;
        if (scene.fog) m.uniforms.uFog.value.copy(scene.fog.color);
        if (Math.hypot(cp.x - at.x, cp.z - at.z) > 150) { at = { x: cp.x, z: cp.z }; sampleMask(at.x, at.z); }
      };
      host.group.add(mesh); host.own?.(g); host.own?.(m); host.own?.(maskTex);
    },
    setTier(key) { if (mesh) lineFor(mesh.material, key); },
    setNight(v) { if (mesh) mesh.material.uniforms.uLum.value = 1 - .45 * v; },
  };
}
