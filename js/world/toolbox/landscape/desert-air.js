// Toolbox: the desert's air — sand blowing off the dunes' crests and dust devils (11 Dec 2026: lifted out of Long Valley's
// north shore desert, landmarks/longvalley/desert.js, for any desert map — Out West's Coral Pink dunes and its flats:
// landmarks/outwest-landforms.js).
//
//   sandMaterial(uTime, wind)   points: aSeed (x phase, y life s, z run m, w size m), drifting downwind (wind: {x, z})
//   devilMaterial(uTime)        the devils' cones (aC: the spot x, y, z and a phase), wandering about their spots
//   dustDevilGeometry(devils)   the cones for [[x, y, z, phase], …] (one draw)
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

/** Sand streaming off the dunes' crests: each point drifts downwind from its crest over its life, sinking a little,
 *  growing and fading. aSeed: x phase, y life (s), z run (m), w size (m); aWind: the wind's unit vector (x, z). */
export function sandMaterial(uTime, wind) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, fog: true,
    uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uTime, uWind: { value: new THREE.Vector2(wind.x, wind.z) }, uCol: { value: new THREE.Color('#e3c79a') } },
    vertexShader: /* glsl */`
      attribute vec4 aSeed; uniform float uTime; uniform vec2 uWind; varying float vA; varying float vS;
      #include <fog_pars_vertex>
      #include <logdepthbuf_pars_vertex>
      void main() {
        float t = fract(uTime / aSeed.y + aSeed.x);
        float gust = .75 + .25 * sin(uTime * .31 + aSeed.x * 20.);
        vec3 p = position + vec3(uWind.x, 0., uWind.y) * t * aSeed.z * gust + vec3(0., -t * 1.4 + sin(t * 3.1416) * 1.1, 0.);
        p.xz += vec2(-uWind.y, uWind.x) * sin(aSeed.x * 50. + t * 4.) * 1.4;
        vec4 mvPosition = modelViewMatrix * vec4(p, 1.);
        gl_Position = projectionMatrix * mvPosition;
        #include <logdepthbuf_vertex>
        float d = -mvPosition.z;
        gl_PointSize = aSeed.w * (.6 + 1.8 * t) * 600. / max(d, 1.);
        vA = smoothstep(0., .15, t) * (1. - smoothstep(.4, 1., t)) * .42 * (1. - smoothstep(380., 650., d)); vS = aSeed.x;
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      uniform vec3 uCol; varying float vA; varying float vS;
      #include <fog_pars_fragment>
      #include <logdepthbuf_pars_fragment>
      void main() {
        #include <logdepthbuf_fragment>
        vec2 q = gl_PointCoord * 2. - 1.; float r = dot(q, q); if (r > 1.) discard;
        float a = vA * (1. - r) * (1. - r) * (.7 + .3 * sin(q.x * 6. + vS * 30.));
        gl_FragColor = vec4(uCol * (.92 + .08 * q.y), a);
        #include <fog_fragment>
      }`,
  });
}

/** ([10 Dec, desert pass 3] the dust devils) A tall open cone of swirling dust, wandering slowly about its spot (aC), a
 *  few hundred metres high, fading in and out over its life. */
export function devilMaterial(uTime) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: true,
    uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uTime },
    vertexShader: /* glsl */`
      attribute vec4 aC; uniform float uTime; varying vec2 vUv; varying float vLife;
      #include <fog_pars_vertex>
      #include <logdepthbuf_pars_vertex>
      void main() {
        vUv = uv;
        float t = uTime * .02 + aC.w;
        vec3 c = aC.xyz + vec3(sin(t * 1.3) * 160. + sin(t * 3.1) * 40., 0., cos(t * .9) * 160. + sin(t * 2.3) * 40.);
        float sway = uv.y * uv.y * 18.;
        vec3 p = position + vec3(sin(uTime * .4 + aC.w * 5.) * sway, 0., cos(uTime * .33 + aC.w * 3.) * sway);
        vLife = smoothstep(0., .15, fract(t * .35)) * (1. - smoothstep(.6, .9, fract(t * .35)));
        vec4 mvPosition = viewMatrix * vec4(c + p, 1.);
        gl_Position = projectionMatrix * mvPosition;
        #include <logdepthbuf_vertex>
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      uniform float uTime; varying vec2 vUv; varying float vLife;
      #include <fog_pars_fragment>
      #include <logdepthbuf_pars_fragment>
      ${HASH_GLSL}
      void main() {
        #include <logdepthbuf_fragment>
        vec2 q = vec2(vUv.x * 6. + vUv.y * 3. - uTime * .9, vUv.y * 9. - uTime * .6);
        float n = vn2(q) * .6 + vn2(q * 2.3 + 4.) * .4;
        float a = smoothstep(.3, .8, n) * smoothstep(0., .1, vUv.y) * (1. - smoothstep(.3, 1., vUv.y)) * .32 * vLife;
        gl_FragColor = vec4(vec3(.74, .62, .46), a);
        #include <fog_fragment>
      }`,
  });
}

/** The dust devils' cones (200 m tall, 48 m across at the top), one per [x, y, z, phase], merged into one geometry. */
export function dustDevilGeometry(devils) {
  const cone = new THREE.CylinderGeometry(48, 7, 200, 18, 6, true); cone.translate(0, 100, 0);
  const parts = devils.map((d) => { const c = cone.clone(); const a = new Float32Array(c.attributes.position.count * 4); for (let i = 0; i < a.length; i += 4) a.set(d, i); c.setAttribute('aC', new THREE.BufferAttribute(a, 4)); return c; });
  let P = [], U = [], A = [], I = [], base = 0;
  for (const c of parts) { P.push(...c.attributes.position.array); U.push(...c.attributes.uv.array); A.push(...c.attributes.aC.array); I.push(...Array.from(c.index.array, (x) => x + base)); base += c.attributes.position.count; c.dispose(); }
  cone.dispose();
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('aC', new THREE.Float32BufferAttribute(A, 4)); g.setIndex(I);
  return g;
}
