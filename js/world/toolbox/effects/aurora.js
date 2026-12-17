// Toolbox effect: the northern lights. [norway, 17 Dec 2026] (owner, Lofoten: "moonlit and easy to read … bright green lights")
//
//   "aurora": { curtains: [{ bearingDeg, spanDeg, lowDeg, highDeg, k }], colors: [low, high], strength }
//
// Each curtain is one tall ribbon on a circle round the camera (so it has no parallax, like the real ones 100 km up), its foot waving slowly, lit
// in the shader: a sharp bright lower hem, rays running up it, green fading to violet at the top, the whole sheet swaying and brightening in
// waves. Additive, behind everything: the mountains stand in front of it. Drawn only at night. One draw call a curtain, no textures.
import * as THREE from '../../../../vendor/three.js';

const R = 5200, RAD = Math.PI / 180;
const CURTAINS = [{ bearingDeg: 210, spanDeg: 190, lowDeg: 9, highDeg: 40, k: 1 }, { bearingDeg: 350, spanDeg: 170, lowDeg: 15, highDeg: 46, k: .9 }, { bearingDeg: 170, spanDeg: 120, lowDeg: 25, highDeg: 60, k: .45 }, { bearingDeg: 290, spanDeg: 110, lowDeg: 26, highDeg: 62, k: .6 }];

export class Aurora {
  constructor(parent, cfg = {}) {
    this.group = new THREE.Group(); this.group.name = 'Northern lights'; this.group.frustumCulled = false; parent.add(this.group);
    const [low, high] = (cfg.colors || ['#4dff9a', '#8a5cff']).map((c) => new THREE.Color(c)); this.time = { value: 0 }; this.materials = []; this.night = 0;
    (cfg.curtains || CURTAINS).forEach((C, i) => {
      const n = Math.round(C.spanDeg * .9), pos = [], uv = [], idx = [];
      for (let k = 0; k <= n; k++) {
        const t = k / n, b = (C.bearingDeg + (t - .5) * C.spanDeg) * RAD, e0 = C.lowDeg * RAD + .05 * Math.sin(t * 9 + i * 2) + .03 * Math.sin(t * 23 + i), e1 = C.highDeg * RAD + .07 * Math.sin(t * 6 + i * 3), r = R + 260 * Math.sin(t * 14 + i);
        for (const e of [e0, e1]) pos.push(Math.sin(b) * Math.cos(e) * r, Math.sin(e) * r, -Math.cos(b) * Math.cos(e) * r);
        uv.push(t, 0, t, 1); if (k) { const a = k * 2; idx.push(a - 2, a, a - 1, a - 1, a, a + 1); }
      }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
      const m = new THREE.ShaderMaterial({
        uniforms: { uT: this.time, uLow: { value: low }, uHigh: { value: high }, uK: { value: (C.k ?? 1) * (cfg.strength ?? 1) }, uSeed: { value: i * 17.3 }, uSpan: { value: C.spanDeg } },
        vertexShader: `uniform float uT, uSeed; varying vec2 vUv;
          void main() { vUv = uv; vec3 p = position; float s = sin(uv.x * 11. + uT * .11 + uSeed) + .5 * sin(uv.x * 29. - uT * .17 + uSeed * 2.); p.y += s * 150. * (1. - uv.y * .5); p.xz *= 1. + .012 * s;
            gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.); }`,
        fragmentShader: `uniform float uT, uK, uSeed, uSpan; uniform vec3 uLow, uHigh; varying vec2 vUv;
          float h(float n) { return fract(sin(n * 91.7 + uSeed) * 43758.5); }
          float n1(float x) { float i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(h(i), h(i + 1.), f); }
          void main() {
            float x = vUv.x * uSpan, y = vUv.y, fold = x + 2.4 * sin(x * .16 + uT * .09) ;
            float ray = .45 + .55 * n1(fold * 1.9 + uT * .22) * (.55 + .45 * n1(fold * 5.3 - uT * .35));
            float swell = .35 + .65 * smoothstep(.25, .8, n1(x * .07 - uT * .05) * .7 + n1(x * .021 + uT * .03) * .5);
            float hem = smoothstep(0., .07, y) * (exp(-y * 3.4) + .55 * exp(-pow((y - .06) / .05, 2.)));
            float reach = mix(.5, 1., n1(fold * .8 + 9.)), body = hem * (1. - smoothstep(reach * .55, reach, y));
            float ends = smoothstep(0., .16, vUv.x) * smoothstep(1., .84, vUv.x);
            vec3 c = mix(uLow, uHigh, smoothstep(.18, .72, y)); c = mix(c, vec3(.75, 1., .8), .35 * exp(-y * 14.));
            gl_FragColor = vec4(c * body * ray * swell * ends * uK, 1.);
            #include <colorspace_fragment>
          }`,
        transparent: true, depthWrite: false, depthTest: true, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false, toneMapped: false,
      });
      const mesh = new THREE.Mesh(g, m); mesh.name = 'Northern lights curtain'; mesh.frustumCulled = false; mesh.renderOrder = -1; mesh.castShadow = mesh.receiveShadow = false; mesh.userData.bake = false;
      this.group.add(mesh); this.materials.push(m);
    });
    this.group.visible = false;
  }

  setNight(on) { this.night = on ? 1 : 0; this.group.visible = !!on; }

  tick(dt, camera) { if (!this.night) return; const p = camera?.position || camera; this.time.value += Math.min(.1, dt || 0); if (p) this.group.position.set(p.x, p.y, p.z); }

  dispose() { this.group.removeFromParent(); this.group.children.forEach((m) => { m.geometry.dispose(); m.material.dispose(); }); }
}
