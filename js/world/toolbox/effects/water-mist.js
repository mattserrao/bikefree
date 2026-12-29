// Mist that lies low on still water in the first hour of the day: long flat veils, a man's height or two, that drift and part; gold where the sun stands behind them. [ninhbinh treatment, 25 Dec 2026]
//
//   scene "waterMist": { "spots": [[lat, lon, width m, height m, thickness 0–1, its own height over the sea], …] (the last if it lies on land [sleepy hollow treatment]), "y": the water, m over the sea, "color", "gold": its colour towards the sun, "sunDeg": the compass bearing of the sun, "reachM": seen from so far, 900, "nearM": gone so near the eye, 22 }
//   const M = new WaterMist(parent, cfg, { toLocal, uTime, low })      M.tick(dt, camera) · M.dispose()
// One draw. Both renderers. Off unless a scene asks.
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

export class WaterMist {
  constructor(parent, cfg, { toLocal, uTime = { value: 0 }, low = false }) {
    const list = (cfg.spots || []).filter((_, i) => !low || i % 2 === 0), n = list.length, at = new Float32Array(n * 4), k = new Float32Array(n * 3); list.forEach(([la, lo, w, h, t, y], i) => { const p = toLocal(la, lo); at.set([p.x, y ?? cfg.y ?? 0, p.z, (i * .61803) % 1], i * 4); k.set([w, h, t ?? .6], i * 3); });
    const g = this.g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('aAt', new THREE.InstancedBufferAttribute(at, 4)); g.setAttribute('aK', new THREE.InstancedBufferAttribute(k, 3)); g.instanceCount = n; const a = (cfg.sunDeg ?? 90) * Math.PI / 180;
    this.U = { uT: uTime, uC: { value: new THREE.Color(cfg.color || '#dfe4e2') }, uG: { value: new THREE.Color(cfg.gold || '#ffd79a') }, uSun: { value: new THREE.Vector2(Math.sin(a), -Math.cos(a)) }, uR: { value: new THREE.Vector2(cfg.nearM ?? 22, cfg.reachM ?? 900) } };
    this.mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: this.U, vertexShader: `#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute vec4 aAt; attribute vec3 aK; uniform float uT; uniform vec2 uSun, uR; varying vec2 vU; varying vec3 vK; varying float vS;
      void main(){ vec3 p = aAt.xyz; float t = uT * .35 + aAt.w * 90.; p.xz += vec2(sin(t * .11), cos(t * .083)) * 9.; vec2 d = p.xz - cameraPosition.xz; float l = max(length(d), 1.); d /= l; vec2 r = vec2(-d.y, d.x); p.xz += r * position.x * aK.x; p.y += position.y * aK.y; vU = vec2(position.x * aK.x / 26. + aAt.w * 37. + t * .045, position.y); vK = vec3(position.x * 2., aK.z * smoothstep(uR.x, uR.x * 2.6, l) * smoothstep(uR.y, uR.y * .6, l), aAt.w); vS = pow(max(dot(d, uSun), 0.), 3.); gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.);\n#include <logdepthbuf_vertex>\n}`,
      fragmentShader: `#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform vec3 uC, uG; uniform float uT; varying vec2 vU; varying vec3 vK; varying float vS; ${HASH_GLSL}
      void main(){\n#include <logdepthbuf_fragment>\nfloat n = vn2(vec2(vU.x, vU.y * 1.3)) * .55 + vn2(vec2(vU.x * 2.7 - uT * .02, vU.y * 2.9 + 7.)) * .30 + vn2(vec2(vU.x * 6.1, vU.y * 5. + 3.)) * .15, top = smoothstep(.10 + .85 * n, 0., vU.y - .05), a = vK.y * top * smoothstep(0., .10, vU.y) * smoothstep(1., .45, abs(vK.x)) * smoothstep(.12, .62, n + .16); if (a < .004) discard; gl_FragColor = vec4(mix(uC, uG, clamp(vS * 1.2 + .15, 0., 1.)) * (.85 + .55 * vS), a * .9);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.name = 'Water mist'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 5; this.mesh.userData.bake = false; this.mesh.userData.noShadow = true; this.mesh.visible = n > 0; parent.add(this.mesh);
  }
  tick() {}
  dispose() { this.g.dispose(); this.mat.dispose(); this.mesh.removeFromParent(); }
}
