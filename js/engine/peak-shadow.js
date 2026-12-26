// The shadow of the mountain one rides on, standing in the morning haze over the far horizon, opposite a low sun: a broad blue triangle with the peak's own flared sides. The part that lies on the cloud below is
// cloud-sea.js "shadow"; this is where it rises off it. A scene asks: "peakShadow": { azDeg (the compass way it lies), upDeg (how high its point stands), wideDeg (half its width at the horizon), amount (0–1), color, zones: [[fromM, toM], …],
// easeM (how long it takes to come and go, 500) }. It hangs on the sky's own mesh, so it costs one draw while it is there. The engine only; silent. [fuji treatment, 26 Dec 2026]
import * as THREE from '../../vendor/three.js';
import { G, COMMON } from './lit.js';

/** how much of it is there at s metres        pure */
export const shadowAt = (s, { zones = [], easeM = 500 } = {}) => { let k = 0; for (const [a, b] of zones) { const q = Math.max(0, Math.min(1, Math.min(s - a, b - s) / easeM)); k = Math.max(k, q * q * (3 - 2 * q)); } return k; };

export class PeakShadow {
  constructor(sky, q) {
    this.q = q; const a = (q.azDeg ?? 265) * Math.PI / 180, r = Math.PI / 180;
    this.u = { uPkDir: { value: new THREE.Vector2(Math.sin(a), -Math.cos(a)) }, uPkS: { value: new THREE.Vector3((q.upDeg ?? 4) * r, (q.wideDeg ?? 12) * r, 0) }, uPkC: { value: new THREE.Color(q.color || '#5f7fb8') } };
    const m = new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthWrite: false, uniforms: { ...G, ...this.u },
      vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.); gl_Position = p.xyww;\n#ifdef USE_REVERSED_DEPTH_BUFFER\ngl_Position.z = 0.;\n#endif\n }',
      fragmentShader: `${COMMON} varying vec3 vD; uniform vec2 uPkDir; uniform vec3 uPkS, uPkC; void main(){ vec3 d = normalize(vD); vec2 h = normalize(d.xz); if (dot(h, uPkDir) < .3) discard; float az = abs(asin(clamp(h.x * uPkDir.y - h.y * uPkDir.x, -1., 1.))), up = asin(d.y), t = clamp(up / uPkS.x, 0., 1.);
        float w = uPkS.y * mix(-log(mix(.045, 1., t)) / 3.1, 1. - t, .8), soft = uPkS.y * (.05 + .10 * t), a = smoothstep(soft, -soft, az - w) * smoothstep(1.02, .80, t) * uPkS.z; if (a < .004) discard; gl_FragColor = vec4(uSkyAmb * uPkC * .9, a * mix(1., .62, t)); }` });
    this.mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 24), m); this.mesh.name = 'Sky: the peak\'s shadow'; this.mesh.frustumCulled = false; this.mesh.renderOrder = -4.6; this.mesh.visible = false; sky.mesh.add(this.mesh);
  }
  tick(s) { const k = shadowAt(s, this.q) * (this.q.amount ?? .6); this.u.uPkS.value.z = k; this.mesh.visible = k > .004; }
  dispose() { this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.mesh.removeFromParent(); }
}
