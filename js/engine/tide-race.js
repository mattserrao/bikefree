// A strait's tide race, seen from a bridge: whirlpools that turn on the sea, white threads winding into a dark eye, smaller ones and slicks round them. [shimanami treatment, 24 Dec 2026]
// "tideRace": { whirls: [{ lat, lon, r (m), spin (1: as the clock runs seen from above, −1), speed (1), k (how white, 0–1) }], seeM (2600) }      up to twelve; the engine only (phones keep the scene's own rings). The water itself is laid calm there with "stillWater".
// One draw: flat discs a little over the waves. The threads are carried round by two copies of a noise that take turns, so that they never wind up. Silent.
import * as THREE from '../../vendor/three.js';
import { G, COMMON } from './lit.js';

/** The discs' numbers: [x, z, r, spin × speed] and [k, own phase]        pure */
export const whirlData = (list, toLocal) => (list || []).slice(0, 12).map((q, i) => { const p = toLocal(q.lat, q.lon); return [p.x, p.z, q.r || 40, (q.spin || 1) * (q.speed || 1), q.k ?? 1, (i * .37) % 1]; });
export class TideRace {
  constructor(cfg, toLocal) {
    const D = whirlData(cfg.whirls, toLocal), g = new THREE.InstancedBufferGeometry(), disc = new THREE.CircleGeometry(1, 56).rotateX(-Math.PI / 2); g.setIndex(disc.index); g.setAttribute('position', disc.attributes.position);
    g.setAttribute('aW', new THREE.InstancedBufferAttribute(new Float32Array(D.flatMap((q) => q.slice(0, 4))), 4)); g.setAttribute('aK', new THREE.InstancedBufferAttribute(new Float32Array(D.flatMap((q) => q.slice(4))), 2)); g.instanceCount = D.length;
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...G, uSee: { value: cfg.seeM || 2600 } }, vertexShader: /* glsl */`${COMMON}
      attribute vec4 aW; attribute vec2 aK; varying vec2 vQ; varying vec4 vW4; varying vec2 vK; varying vec3 vP;
      void main(){ vQ = position.xz; vW4 = aW; vK = aK; vP = vec3(aW.x + position.x * aW.z, uSea + .55, aW.y + position.z * aW.z); gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.); }`,
      fragmentShader: /* glsl */`${COMMON}
      uniform float uSee; varying vec2 vQ; varying vec4 vW4; varying vec2 vK; varying vec3 vP;
      vec2 turn(vec2 p, float a){ float c = cos(a), s = sin(a); return vec2(c * p.x - s * p.y, s * p.x + c * p.y); }
      void main(){ float d = length(vQ); if (d > 1.) discard; float R = vW4.z, w = vW4.w, th = atan(vQ.y, vQ.x), T = uTime * w * .16 / max(.35, R / 90.);
        // how fast it runs here: fastest near the eye, still at the rim
        float om = .55 / (d + .16) * smoothstep(1.02, .55, d); float a = fract(T * .30 + vK.y), b = fract(a + .5), mixk = abs(a * 2. - 1.); float lg = log(d + .05);
        vec2 pa = turn(vQ, (a - .5) * om * 3.3) * R, pb = turn(vQ, (b - .5) * om * 3.3) * R; float na = texture2D(uNoise, pa / 46. + vK.y).g * .6 + texture2D(uNoise, pa / 15.).r * .4, nb = texture2D(uNoise, pb / 46. + vK.y + .4).g * .6 + texture2D(uNoise, pb / 15. + .3).r * .4, n = mix(na, nb, mixk);
        // arms: threads that wind inward
        float arm = .5 + .5 * sin(th * 3. * sign(w) + lg * 7.5 + T * 6.2831 * .55 + (n - .5) * 2.6), fine = .5 + .5 * sin(th * 8. * sign(w) + lg * 17. + T * 6.2831 * .9 + (n - .5) * 5.);
        float env = smoothstep(.98, .60, d) * smoothstep(.035, .13, d), foam = smoothstep(.60, .93, arm * .72 + n * .46) * .95 + smoothstep(.72, .98, fine * .6 + n * .52) * .55; foam *= env * mix(1., .55, smoothstep(.35, .95, d)); foam += smoothstep(.23, .15, d) * smoothstep(.06, .13, d) * .45 * (.5 + n);
        float px = fwidth(vQ.x) * R; foam = clamp(foam * vK.x, 0., 1.); float lace = texture2D(uNoise, turn(vP.xz - vW4.xy, T * .4) / 5.1).b; foam *= mix(.55 + .75 * smoothstep(.32, .62, lace), 1., smoothstep(.25, 1.2, px));
        float eye = smoothstep(.17, .02, d), milk = env * (.32 + .3 * arm) * vK.x; vec3 L = uSunCol * uSunDir.y * .318 + uSkyAmb; vec3 water = mix(vec3(.055, .21, .22), vec3(.16, .40, .39), arm * env) * L * 1.15; water = mix(water, vec3(.004, .018, .026) * L, eye);
        float A = max(max(foam, milk), eye * .92); vec3 c = mix(water, vec3(.82, .85, .85) * L, foam * (1. - eye)); float far = distance(vP, uCam); A *= smoothstep(1., .86, d) * smoothstep(uSee, uSee * .7, far); if (A < .004) discard; gl_FragColor = vec4(air(c, vP), A); }` });
    this.mesh = new THREE.Mesh(g, m); this.mesh.name = 'Tide race'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 6; this.mesh.castShadow = this.mesh.receiveShadow = false; this.mesh.raycast = () => {}; this.D = D; this.see = cfg.seeM || 2600;
  }
  tick(eye) { this.mesh.visible = this.D.some((q) => Math.hypot(q[0] - eye.x, q[1] - eye.z) < this.see); }
  dispose() { this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.mesh.removeFromParent(); }
}
