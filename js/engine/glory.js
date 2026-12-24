// The rider's own shadow, far below on a sea of cloud, in rings of colour: a Brocken spectre with its glory, seen with a low sun behind one. A scene asks: "glory": { zones: [[fromM, toM], …], ringDeg (how wide its red ring stands from the middle, degrees: 8; larger than life), downDeg (how far below the horizon: 8.5),
// amount (1), topM (the cloud's height, else the scene's cloudSea.topM), easeM (160) }. It stands opposite the sun and goes along with the rider; land nearer than the cloud hides it. One draw. The engine only. Silent. [haleakala treatment, 24 Dec 2026]
import * as THREE from '../../vendor/three.js';
import { G, COMMON, SUN } from './lit.js';

/** How strong it stands at s metres        pure */
export const gloryAt = (zones, s, ease = 160) => zones.reduce((v, [a, b]) => { const k = Math.max(0, Math.min(1, Math.min(s - a, b - s) / ease)); return Math.max(v, k * k * (3 - 2 * k)); }, 0);
export class Glory {
  constructor(q, topM) {
    this.q = q; this.top = q.topM ?? topM ?? 0; this.u = { uAt: { value: new THREE.Vector3(0, -.2, 1) }, uFar: { value: 1500 }, uRing: { value: Math.tan((q.ringDeg ?? 8) * Math.PI / 180) }, uAmt: { value: 0 } };
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { ...G, ...this.u },
      vertexShader: 'uniform vec3 uAt; uniform float uFar, uRing; varying vec2 vP; varying vec3 vD; void main(){ vec3 r = normalize(cross(uAt, vec3(0., 1., 0.))), u = cross(r, uAt); vP = position.xy * 2.1; vD = uAt + (r * vP.x + u * vP.y) * uRing; gl_Position = projectionMatrix * viewMatrix * vec4(cameraPosition + vD * uFar, 1.); }',
      fragmentShader: /* glsl */`${COMMON} uniform float uAmt; varying vec2 vP; varying vec3 vD;
        float seg(vec2 p, vec2 a, vec2 b, float w0, float w1){ vec2 q = p - a, d = b - a; float h = clamp(dot(q, d) / dot(d, d), 0., 1.); return length(q - d * h) - mix(w0, w1, h); }
        vec3 bow(float x){ return clamp(vec3(smoothstep(.45, .95, x) + .35 * smoothstep(.25, .0, x), smoothstep(.10, .50, x) * smoothstep(1.0, .58, x), smoothstep(.55, .12, x)), 0., 1.); }
        void main(){ float r = length(vP), sky = smoothstep(.004, -.020, normalize(vD).y); vec2 q = vP + (texture2D(uNoise, vP * .21 + uTime * .004).rg - .5) * .05; float w = .80 + .36 * texture2D(uNoise, vP * .33 + uTime * .006).r;
          float k1 = smoothstep(.56, .64, r) * smoothstep(1.12, 1.02, r), k2 = smoothstep(1.24, 1.32, r) * smoothstep(1.78, 1.64, r); vec3 c1 = bow((r - .58) / .50), c2 = bow((r - 1.28) / .42);
          // the bright heart, then the shadow of rider and bike in it, drawn out upwards by the slant of the light
          float heart = smoothstep(.62, .10, r); vec2 b = q * vec2(1., .80) * 3.1; float d = seg(b, vec2(0., -.95), vec2(0., -.30), .085, .10); d = min(d, seg(b, vec2(0., -.34), vec2(0., .32), .17, .27)); d = min(d, length(b - vec2(0., .72)) - .155); d = min(d, min(seg(b, vec2(-.24, .28), vec2(-.33, -.16), .075, .055), seg(b, vec2(.24, .28), vec2(.33, -.16), .075, .055))); d = min(d, seg(b, vec2(-.36, -.18), vec2(.36, -.18), .04, .04));
          float rays = .5 + .5 * sin(atan(vP.x, vP.y) * 23. + sin(atan(vP.x, vP.y) * 7.) * 2.), shade = smoothstep(.10, -.03, d);
          vec3 lit = uSunCol * .30 + uSkyAmb * .9; vec3 c = lit * (vec3(1.05) + .1 * rays); float a = heart * .34 * w; c = mix(c, lit * mix(vec3(1.), c1 * 1.75 + .12, .86), k1); a = max(a, k1 * .80 * w); c = mix(c, lit * mix(vec3(1.), c2 * 1.6 + .2, .70), k2); a = max(a, k2 * .36 * w); c = mix(c, uSkyAmb * vec3(.26, .30, .42), shade * .92); a = max(a, shade * .78);
          a *= uAmt * sky; if (a < .004) discard; gl_FragColor = vec4(c, a); }` });
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); this.mesh.name = 'Glory on the cloud'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 6.6; this.mesh.visible = false; this.mesh.raycast = () => {};
  }
  tick(s, camera, on = true) {
    const k = on ? gloryAt(this.q.zones, s, this.q.easeM) * (this.q.amount ?? 1) : 0; this.mesh.visible = k > .004; this.u.uAmt.value = k; if (k <= .004) return;
    const e = (this.q.downDeg ?? 8.5) * Math.PI / 180, l = Math.hypot(SUN.x, SUN.z) || 1; this.u.uAt.value.set(-SUN.x / l * Math.cos(e), -Math.sin(e), -SUN.z / l * Math.cos(e)); this.u.uFar.value = Math.max(300, (camera.position.y - this.top) / Math.tan(e) * .62);
  }
  dispose() { this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.mesh.removeFromParent(); }
}
