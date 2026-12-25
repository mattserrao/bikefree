// Soft puffs in one draw: steam over hot ground (effects/ground-steam.js), dust under hooves (life/stampede.js). Each puff is a round of broken cloud that swells, drifts and thins out, lit from the sun's side and glowing when the sun stands behind it. [hellsgate treatment, 25 Dec 2026]
//   const P = new SoftPuffs({ max, color, life: seconds a puff lives, wind: [x, z] m it is carried in its life, alpha, farM: seen from so far, periodic: true (a puff is born again and again: vents) })
//   P.set(i, x, y, z, birth, high, wide, thick): birth in seconds of P.time (periodic: 0–1 of a life)      P.commit(n)      P.mesh · P.time · P.span(from, to): only puffs born between these are seen · P.light(sun, sky) · P.dispose()
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

const VERT = /* glsl */`#include <common>
#include <logdepthbuf_pars_vertex>
attribute vec3 aAt; attribute vec4 aK; attribute float aS; uniform float uT, uLife, uFar, uLoop; uniform vec2 uWind, uSpan; uniform vec3 uSun; varying vec2 vQ; varying float vA, vS, vB; varying vec2 vL;
void main(){ float born = aK.x, t; if (uLoop > .5) { float k = uT / uLife + aK.x; t = fract(k); born = uT - t * uLife; } else t = (uT - born) / uLife;
  float on = step(0., t) * step(t, 1.) * step(uSpan.x, born) * step(born, uSpan.y), up = 1. - pow(1. - clamp(t, 0., 1.), 1.7), a = aS * 6.283; vec3 p = aAt + vec3(uWind.x * t * t + sin(a * 3. + t * 2.) * aK.z * .80 * t, aK.y * up, uWind.y * t * t + cos(a * 5. + t * 2.) * aK.z * .80 * t);
  float r = aK.z * mix(.20, 1., pow(clamp(t, 0., 1.), .7)) * (.55 + .8 * fract(aS * 7.3)); vec4 v = viewMatrix * vec4(p, 1.); float q = a + (aS - .5) * t * 1.4; vQ = mat2(cos(q), sin(q), -sin(q), cos(q)) * position.xy; vec3 sv = normalize((viewMatrix * vec4(uSun, 0.)).xyz); vL = vec2(dot(position.xy, normalize(sv.xy + 1e-4)), pow(max(dot(normalize(v.xyz), sv), 0.), 5.));
  v.xyz += vec3(position.xy * r, r * .35); vS = aS * 19.; vB = clamp((position.y * r + aK.y * up + aK.z * .10) / (aK.z * .55), 0., 1.); vA = on * aK.w * smoothstep(0., .05, t) * (1. - smoothstep(.12, .95, t)) * smoothstep(uFar, uFar * .72, -v.z) * smoothstep(2., 9. + aK.z * .8, -v.z); if (vA <= 0.) { gl_Position = vec4(2., 2., 2., 1.); } else gl_Position = projectionMatrix * v; vec4 mvPosition = v;
#include <logdepthbuf_vertex>
}`;
const FRAG = /* glsl */`#include <common>
#include <logdepthbuf_pars_fragment>
uniform vec3 uColor, uLit, uSky; uniform float uAlpha; varying vec2 vQ, vL; varying float vA, vS, vB; ${HASH_GLSL}
void main(){
#include <logdepthbuf_fragment>
  float d = length(vQ), n = vn2(vQ * 1.7 + vS) * .55 + vn2(vQ * 3.9 - vS * 1.7) * .30 + vn2(vQ * 8.3 + vS * 2.3) * .15, body = (1. - smoothstep(.02, .92, d + (n - .5) * 1.35)) * (1. - smoothstep(.55, 1., d)); float a = body * vA * uAlpha * smoothstep(0., 1., vB); if (a < .004) discard;
  float lit = clamp(.42 + vL.x * .42 + (n - .5) * .7, 0., 1.) + vL.y * (1.1 - body * .7); gl_FragColor = vec4(uColor * (uSky * (.75 + .25 * n) + uLit * lit), a);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`;

export class SoftPuffs {
  constructor({ max, color = '#ffffff', life = 7, wind = [3, -2], alpha = .5, farM = 1200, periodic = false, name = 'Soft puffs' }) {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const at = (n, k) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(max * k), k); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; }; this.at = at('aAt', 3); this.k = at('aK', 4); this.s = at('aS', 1); g.instanceCount = 0;
    for (let i = 0; i < max; i++) this.s.array[i] = (Math.imul(i + 1, 2654435761) >>> 0) / 4294967296;
    this.U = { uT: { value: 0 }, uLife: { value: life }, uFar: { value: farM }, uLoop: { value: periodic ? 1 : 0 }, uWind: { value: new THREE.Vector2(...wind) }, uSpan: { value: new THREE.Vector2(-1e9, 1e9) }, uSun: { value: new THREE.Vector3(.95, .24, 0) }, uColor: { value: new THREE.Color(color) }, uLit: { value: new THREE.Color(.55, .52, .46) }, uSky: { value: new THREE.Color(.46, .50, .56) }, uAlpha: { value: alpha } };
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: this.U, vertexShader: VERT, fragmentShader: FRAG })); this.mesh.frustumCulled = false; this.mesh.name = name; this.mesh.renderOrder = 4; this.mesh.userData.engS = 1;
  }
  get time() { return this.U.uT.value; } set time(v) { this.U.uT.value = v; }
  set(i, x, y, z, birth, high, wide, thick) { this.at.array.set([x, y, z], i * 3); this.k.array.set([birth, high, wide, thick], i * 4); }
  commit(n) { this.mesh.geometry.instanceCount = n; this.at.needsUpdate = this.k.needsUpdate = true; }
  span(a, b) { this.U.uSpan.value.set(a, b); }
  sun(x, y, z) { this.U.uSun.value.set(x, y, z).normalize(); }
  light(sun, sky) { this.U.uLit.value.copy(sun).multiplyScalar(.30); this.U.uSky.value.copy(sky).multiplyScalar(.95); }
  dispose() { this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.mesh.removeFromParent(); }
}
