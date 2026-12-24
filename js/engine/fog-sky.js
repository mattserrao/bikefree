// Fog that closes over the sky as well as the land: where a route rides inside its fog bank (scene weather.mist), blue sky no longer stands above grey hills. (23 Dec 2026, Falls Creek)
// A route's ENGINE_ROUTES entry: fogSky: { heightM: how deep the bank lies above the rider (420), reachM: how far one looks through it toward the horizon (2600), bank: the bank this many times as thick as the scene says, which the Classic world draws at 0–1 (1), gaps: [[fromM, toM], …] stretches where the bank opens for a view, easing over 160 m, (a last number in either: its own easing) thick: [[fromM, toM, times], …] stretches where it lies that many times as thick (linncove, 24 Dec 2026) }. Off unless given.
// It thickens and thins with the bank itself (lit.js uMist.x) and takes the same colour as the fog on the ground, so no edge shows where hill meets sky.
import * as THREE from '../../vendor/three.js';
import { G, COMMON } from './lit.js';

/** how much of the sky the bank hides, looking up at slope y (0 level, 1 straight up)        pure (the shader's own sum, for the test) */
export const hidden = (bank, y, { heightM = 420, reachM = 2600 } = {}) => 1 - Math.exp(-bank * Math.min(reachM, heightM / Math.max(y, .01)));

/** how much of the bank is there at metre s: the route's own thickness, and next to none in a gap        pure */
export const bankAt = (s, { bank = 1, gaps = [], thick = [], leaveK = .14, easeM = 160 } = {}) => { let k = 1; for (const [a, b, t, e = easeM] of thick) k *= 1 + (t - 1) * Math.max(0, Math.min(1, Math.min(s - a, b - s) / e + 1)); for (const [a, b, e = easeM] of gaps) { const q = Math.max(0, Math.min(1, Math.min(s - a, b - s) / e + 1)); k = Math.min(k, 1 - (1 - leaveK) * q * q * (3 - 2 * q)); } return bank * k; };

/** sky: what sky.js makeSky gives back; the veil hangs on its mesh, and so is in the light the sky casts too */
export function fogSky(sky, { heightM = 420, reachM = 2600 } = {}) {
  const mat = new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthWrite: false, uniforms: { ...G, uDeep: { value: new THREE.Vector2(heightM, reachM) } },
    vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.); gl_Position = p.xyww;\n#ifdef USE_REVERSED_DEPTH_BUFFER\ngl_Position.z = 0.;\n#endif\n }',
    fragmentShader: `${COMMON} varying vec3 vD; uniform vec2 uDeep; void main(){ vec3 d = normalize(vD); float a = 1. - exp(-uMist.x * min(uDeep.y, uDeep.x / max(d.y, .01))); if (a < .003) discard;
      vec3 fog = uSkyAmb * 1.05 + uSunCol * (.030 + .10 * pow(max(dot(d, uSunDir), 0.), 6.)); gl_FragColor = vec4(mix(vec3(dot(fog, vec3(.3, .59, .11))), fog, .6), a); }` });
  const m = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), mat), was = sky.dispose; m.name = 'Sky fog'; m.frustumCulled = false; m.renderOrder = -4.5; sky.mesh.add(m); sky.dispose = () => { m.geometry.dispose(); mat.dispose(); was.call(sky); }; return m;
}
