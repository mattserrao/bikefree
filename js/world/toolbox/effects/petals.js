// Toolbox effect: cherry petals on the wind. [japan, 16 Dec 2026] (owner: "all cherry blossom")
//
//   "petals": { zones: [{ fromM, toM, k }], colors: ['#f7d3dc', …], count, sizeK: how large lit flakes of snow are, 1 [philadelphia, 30 Dec 2026] }
//
// One instanced quad per petal in a 46 × 15 × 46 m box that travels with the camera: the box's edges wrap in the shader, so a
// petal keeps its place in the world as you ride through it. Each falls, swings and turns over on its own. k (0–1) is how many of them show,
// eased over 60 m at a zone's ends. One draw call; off on Light.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';

const BOX = [46, 15, 46];

/** [pittsburgh showcase, second polish] "snow": "lit": bright flakes of two sizes in a closer box, never smaller than the eye can see, warm where the street's lamps shine on them (lamps: the city's StreetLight); none against the lens. */
const FLAKE_V = `attribute vec4 aSeed; attribute vec3 aTint; uniform float uT, uK, uLight; uniform vec3 uCam; uniform sampler2D uSlMap; uniform vec4 uSlBox; uniform float uSlK; varying vec3 vC; varying float vA; varying vec2 vQ;
  void main() { vQ = position.xy * vec2(2., 2.8); vec3 B = vec3(34., 13., 34.); float a = aSeed.x * 6.283, w = .5 + aSeed.y * .7, big = step(.8, fract(aSeed.z * 7.13));
    vec3 p = aSeed.xyz * B + vec3(uT * .42, -uT * mix(.7 + aSeed.y * .45, 1.15, big), uT * .2) + vec3(sin(uT * w + a) * .55, 0., cos(uT * w * .8 + a * 2.) * .55), o = uCam + vec3(0., 2.6, 0.); p = mod(p - o + B * .5, B) - B * .5 + o;
    float d = distance(p, uCam), r = mix(.017, .034, big) * (.8 + .4 * aSeed.y) * FLAKE_K, least = d * .0019, g = max(r, least);
    vec4 mv = viewMatrix * vec4(p, 1.) + vec4(position.xy * vec2(1., 1.4) * g * 2., 0., 0.);
    vec2 u = (p.xz - uSlBox.xy) * uSlBox.zw; vec3 t = texture2D(uSlMap, u).rgb; vec3 lamp = t * t * 5. * uSlK;
    vA = step(aSeed.w, uK) * smoothstep(17., 12., length((p - o).xz)) * smoothstep(2.2, 4.2, d) * mix(.62, .9, big) * mix(1., r / g, .55);
    vC = aTint * uLight * 1.9 + lamp * .85; gl_Position = vA > .01 ? projectionMatrix * mv : vec4(2., 2., 2., 1.); }`;
export class Petals {
  constructor(parent, cfg, quality = 'balanced', lamps = null) {
    this.zones = cfg.zones || []; const n = Math.round((cfg.count || 520) * (quality === 'high' || quality === 'ultra' ? 1.4 : 1)), rand = randomSequence(1703);
    const SN = !!cfg.snow, g = new THREE.InstancedBufferGeometry();      // [pittsburgh, 21 Dec 2026] "snow": round flakes, slower and straighter, facing the eye
    g.instanceCount = n; g.setIndex([0, 1, 2, 0, 2, 3]);
    g.setAttribute('position', new THREE.Float32BufferAttribute([-.5, -.36, 0, .5, -.22, 0, .5, .22, 0, -.5, .36, 0], 3));
    const seed = new Float32Array(n * 4), tint = new Float32Array(n * 3), cols = (cfg.colors || ['#f7d3dc', '#fbe4ea', '#f1bccb']).map((c) => new THREE.Color(c));
    for (let i = 0; i < n; i++) { seed.set([rand(), rand(), rand(), (i + .5) / n], i * 4); const c = cols[i % cols.length]; tint.set([c.r, c.g, c.b], i * 3); }
    g.setAttribute('aSeed', new THREE.InstancedBufferAttribute(seed, 4)); g.setAttribute('aTint', new THREE.InstancedBufferAttribute(tint, 3));
    this.uniforms = { uT: { value: 0 }, uCam: { value: new THREE.Vector3() }, uK: { value: 0 }, uLight: { value: 1 } };
    this.material = new THREE.ShaderMaterial({
      uniforms: this.uniforms, side: THREE.DoubleSide, transparent: true, depthWrite: false,
      vertexShader: `attribute vec4 aSeed; attribute vec3 aTint; uniform float uT, uK; uniform vec3 uCam; varying vec3 vC; varying float vA; varying vec2 vQ;
        void main() { vQ = position.xy * vec2(2., 2.8);
          vec3 B = vec3(${BOX.map((v) => v.toFixed(1)).join(',')});
          float a = aSeed.x * 6.283, w = .7 + aSeed.y * .9;
          vec3 p = aSeed.xyz * B + ${SN ? 'vec3(uT * .5, -uT * (.8 + aSeed.y * .7), uT * .2)' : 'vec3(uT * 1.15, -uT * (.55 + aSeed.y * .5), uT * .5)'} + vec3(sin(uT * w + a) * .7, sin(uT * w * 2. + a) * .12, cos(uT * w * .8 + a * 2.) * .7);
          vec3 o = uCam + vec3(0., 3.2, 0.);
          p = mod(p - o + B * .5, B) - B * .5 + o;
          float u = uT * (1.6 + aSeed.z * 2.2) + a, v = a * 3. + uT * .9;
          vec3 q = position * (.034 + aSeed.z * .02);
          q = vec3(q.x, q.y * cos(u) - q.z * sin(u), q.y * sin(u) + q.z * cos(u)); q = vec3(q.x * cos(v) + q.z * sin(v), q.y, -q.x * sin(v) + q.z * cos(v));
          vec4 mv = ${SN ? 'viewMatrix * vec4(p, 1.) + vec4(position.xy * vec2(1., 1.4) * (.03 + aSeed.z * .03), 0., 0.)' : 'viewMatrix * vec4(p + q, 1.)'};
          vA = step(aSeed.w, uK) * (1. - smoothstep(17., 23., length(p - o))) * smoothstep(1.1, 2.6, -mv.z);
          vC = aTint * (.82 + .22 * abs(cos(u)));
          gl_Position = vA > .01 ? projectionMatrix * mv : vec4(2., 2., 2., 1.);
        }`,
      fragmentShader: `varying vec3 vC; varying float vA; varying vec2 vQ; uniform float uLight; void main() { ${SN ? 'float rr = length(vQ); if (rr > 1.) discard;' : ''} gl_FragColor = vec4(vC * uLight, vA * ${SN ? '.85 * smoothstep(1., .3, rr)' : '.95'});
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
    });
    if (cfg.snow === 'lit') { this.material.vertexShader = FLAKE_V.replace('FLAKE_K', (cfg.sizeK || 1).toFixed(2)); this.material.fragmentShader = this.material.fragmentShader.replace('.85 * smoothstep(1., .3, rr)', 'smoothstep(1., .25, rr)').replace('vC * uLight', 'vC'); Object.assign(this.uniforms, lamps?.u || { uSlMap: { value: null }, uSlBox: { value: new THREE.Vector4(0, 0, 0, 0) }, uSlK: { value: 0 } }); }
    this.mesh = new THREE.Mesh(g, this.material); this.mesh.name = 'Petals on the wind'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 6; this.mesh.castShadow = false; this.mesh.visible = false;
    if (cfg.light) this.uniforms.uLight.value = cfg.light;
    parent.add(this.mesh);
  }

  /** How thick the petals fly at `s` metres along the route (0–1). */
  strength(s) { let k = 0; for (const z of this.zones) k = Math.max(k, (z.k ?? 1) * Math.max(0, Math.min(1, (s - z.fromM) / 60 + .5, (z.toM - s) / 60 + .5))); return k; }

  tick(dt, camera, s) {
    const p = camera?.position || camera; if (!p) return;
    this.uniforms.uT.value += Math.min(.1, dt || 0); this.uniforms.uCam.value.copy(p);
    const k = Number.isFinite(s) ? this.strength(s) : 0; this.uniforms.uK.value = k; this.mesh.visible = k > .005;
  }

  dispose() { this.mesh.removeFromParent(); this.mesh.geometry.dispose(); this.material.dispose(); }
}
