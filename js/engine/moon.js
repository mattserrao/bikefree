// The full moon rising at dusk, opposite the last of the sun: a disc in the sky with its seas and a soft glow, behind the clouds; what mirrors the scene mirrors it too. [uyuni treatment, 24 Dec 2026]
//
//   routes.js  moon: { fromM, toM: over which stretch of the ride it rises, az: compass bearing, el: [from, to] degrees, size: how wide, degrees, glow, bright: its disc this many times as bright, sun: true: it stands where the night's light comes from, and nowhere before that [sleepy hollow] }
//   const M = new Moon(world, cfg)      M.frame() before the picture · M.dispose()
import * as THREE from '../../vendor/three.js';
import { G, COMMON } from './lit.js';
import { SKY_GLSL } from './sky.js';

export class Moon {
  constructor(world, cfg) {
    this.w = world; this.cfg = cfg; this.u = { ...G, uAt: { value: new THREE.Vector3(1, 0, 0) }, uSize: { value: (cfg.size || 1.6) * Math.PI / 360 }, uOn: { value: 0 }, uGlow: { value: cfg.glow ?? 1 }, uBright: { value: cfg.bright ?? 1 } };
    const m = new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
      vertexShader: 'uniform vec3 uAt; uniform float uSize; varying vec3 vD; varying vec2 vP; void main(){ vec3 r = normalize(cross(vec3(0., 1., 0.), uAt)), u = cross(uAt, r); vP = position.xy * 9.; vD = uAt + (r * position.x + u * position.y) * tan(uSize) * 9.; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * vD, 1.); gl_Position = p.xyww;\n#ifdef USE_REVERSED_DEPTH_BUFFER\ngl_Position.z = 0.;\n#endif\n }',
      fragmentShader: `${COMMON}${SKY_GLSL} uniform float uOn, uSize, uGlow, uBright; varying vec3 vD; varying vec2 vP;
        void main(){ vec3 d = normalize(vD); if (d.y < 0.) discard; float r = length(vP), el = asin(clamp(d.y, 0., 1.)), cov = textureLod(uClouds, vec2(atan(d.z, d.x) / PI2x + uSkyTurn + uTime * .0000035, sqrt(el / 1.5707963)), 0.).b; cov = smoothstep(.08, .8, cov);
          float edge = 1. - smoothstep(.975, 1.01, r), z = sqrt(max(0., 1. - r * r)); vec2 q = vP * (1. + .16 * (1. - z)); float sea = smoothstep(.36, .64, texture2D(uNoise, q * .19 + vec2(.31, .62)).r * .62 + texture2D(uNoise, q * .47 + .17).g * .38), pits = texture2D(uNoise, q * 1.3 + .7).b;
          float low = smoothstep(.0, .16, d.y); vec3 tone = mix(vec3(1.0, .74, .50), vec3(1.0, .95, .86), low); vec3 c = tone * (.80 + .20 * z) * mix(1., .58, sea) * (.92 + .16 * pits) * uSkyAmb.g * mix(5.0, 6.2, low) * uBright;
          float halo = exp(-max(r - 1., 0.) * 1.15) * .085 + exp(-max(r - 1., 0.) * .42) * .030, k = uOn * (1. - .96 * cov), a = edge * k * mix(.88, 1., low); vec3 g = tone * halo * smoothstep(9., 6., r) * uSkyAmb.g * 4.5 * uGlow * uOn * (1. - .7 * cov);
          gl_FragColor = vec4(c * a + g * (1. - a), a); }` });
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); this.mesh.name = 'Engine moon'; this.mesh.frustumCulled = false; this.mesh.renderOrder = -4; this.mesh.visible = false;
  }
  frame() { const w = this.w, C = this.cfg, s = w.s || 0, k = Math.max(0, Math.min(1, (s - C.fromM) / (C.toM - C.fromM))), on = w.lookKey2 === 'own' && k > 0; this.mesh.visible = on; if (!on) return; if (C.sun) { const n = w.look2.night || 0; this.mesh.visible = n > .02; this.u.uAt.value.copy(w.sunDir); this.u.uOn.value = Math.min(1, n * 1.4); return; } const el = (C.el[0] + (C.el[1] - C.el[0]) * k) * Math.PI / 180, az = C.az * Math.PI / 180; this.u.uAt.value.set(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)); this.u.uOn.value = Math.min(1, k * 12); }
  dispose() { this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.mesh.removeFromParent(); }
}
