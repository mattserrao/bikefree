// A heavy swell bursting: white water thrown up where a sea stack, a reef or a blowhole stops it, hanging, falling back as mist. Also a whale's breath, which is the same thing small. [apostles treatment, 23 Dec 2026]
//
//   scene "swellBursts": [{ "atM": metres along, "right": metres to the right of the road (− left), "y": its foot (0: the sea; left out: the ground there), "highM": how high it is thrown, "wideM": how far it spreads, "everyS": seconds from one to the next, "phase": 0–1, "puffs": 34, "sizeM": 5, "gust": [m east, m south] it drifts }]
//   "form": "shatter" on any of them makes the whole list water torn by a gale: threads and lace with holes in it and flung beads, not soft puffs; give it twice the puffs at half the size [atlantic treatment]
//   const B = new SwellBursts(parent, list, { frameAt, heightAt, low })      B.tick(dt) · B.dispose()
// One draw for all of them; the way of every puff is worked out on the graphics card. A plain lit material, so either renderer gives it its own sun, sky and haze.
import * as THREE from '../../../../vendor/three.js';
import { NOISE_GLSL } from '../materials/glsl-noise.js';
import { anchor } from '../core/shader-patch.js';
import { randomSequence } from '../core/random.js';

/** Where a puff is t seconds after its burst: [height, spread 0–1]; high: the burst's height, a: its own strength 0–1        pure (the shader's twin, for the tests) */
export const puffAt = (t, high, a) => { const v = Math.sqrt(2 * G * high * (.25 + .75 * a)); return [v * t - .5 * G * t * t, 1 - Math.exp(-t * 1.1)]; };
const G = 7.5;      // (slower than a real fall: a tall thing seems to fall slowly)

/** the same burst as water that tears: half its puffs small beads flung wider, the rest drawn out along their flight, with holes */
function shatter(sh) {
  sh.vertexShader = sh.vertexShader.replace(anchor('a = aPuff.x, v0'), 'a = aPuff.x * (1.10 - .80 * aPuff.w * aPuff.w) * (.62 + .38 * sin(aPuff.z * 12.566 + aSw.y * 9.)), v0').replace(anchor('aPuff.y * .55'), 'aPuff.y * 1.05').replace(anchor('vec3 right = vec3(viewMatrix[0][0]'), 'float bead = step(.50, fract(aPuff.z * 7.31 + a * 3.7)); size *= mix(.86, .020 + .022 * aPuff.w, bead); reach *= mix(.80, 1.45, bead);\n            vec3 right = vec3(viewMatrix[0][0]')
    .replace(anchor('mix(1.35, 1., smoothstep(0., 1.5, t))'), 'mix(mix(1.75, 1.05, smoothstep(0., 1.5, t)), 1., bead)').replace(anchor('vPuff = vec4(aCor, aPuff.w * 40. + a * 17.,'), 'vThin *= mix(.92, 1., bead); vPuff = vec4(aCor, aPuff.w * 40. + a * 17. + bead * 100.,');
  sh.fragmentShader = sh.fragmentShader.replace(anchor('float n = vn(vPuff.xy * 2.3 + vPuff.z) * .55 + vn(vPuff.xy * vec2(7., 4.6) - vPuff.z) * .45'), 'float n = vPuff.z > 99. ? .8 : vn(vPuff.xy * vec2(6.5, 1.9) + vPuff.z) * .46 + vn(vPuff.xy * vec2(15., 5.2) - vPuff.z) * .34 + vn(vPuff.xy * 23. + vPuff.z) * .20').replace(anchor('smoothstep(.10, 1.0, k * (.55 + 1.5 * n)'), '.86 * smoothstep(.40, 1.02, k * (.16 + 2.15 * n)');
}
export class SwellBursts {
  constructor(parent, list, { frameAt, heightAt = () => 0, low = false }) {
    const P = [], N = [], S = [], K = [], A = [], C = [], D = [], I = []; let n = 0; this.list = list;
    list.forEach((q, j) => {
      const f = frameAt(q.atM), r = q.right || 0, x = f.x - f.fz * r, z = f.z + f.fx * r, y = q.y ?? heightAt(x, z), R = randomSequence(911 + j * 37), many = Math.round((q.puffs || 34) * (low ? .5 : 1));
      for (let i = 0; i < many; i++) { const a = R(), b = R(), c = R(), d = R(); for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { P.push(x, y, z); N.push(0, 1, 0); S.push(q.everyS || 10, q.phase ?? (j * .381) % 1, q.highM || 20, q.wideM || 12); K.push(a, b, c, d); A.push(q.sizeM || 5); C.push(u, v); D.push(...(q.gust || [1.5, -1])); } I.push(n, n + 1, n + 2, n, n + 2, n + 3); n += 4; }
    });
    const g = new THREE.BufferGeometry(), at = (k, v, s) => g.setAttribute(k, new THREE.Float32BufferAttribute(v, s)); at('position', P, 3); at('normal', N, 3); at('aSw', S, 4); at('aPuff', K, 4); at('aSize', A, 1); at('aCor', C, 2); at('aGust', D, 2); g.setIndex(I);
    this.t = { value: 0 }; const m = new THREE.MeshStandardMaterial({ color: '#f4f8fa', roughness: 1, transparent: true, depthWrite: false, side: THREE.DoubleSide });
    const torn = list.some((q) => q.form === 'shatter'); if (torn) m.color.set('#dfe8eb');
    m.onBeforeCompile = (sh) => {
      sh.uniforms.uSwT = this.t;
      sh.vertexShader = sh.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec4 aSw, aPuff; attribute float aSize; attribute vec2 aCor, aGust; uniform float uSwT; varying vec4 vPuff; varying float vThin;')
        .replace(anchor('#include <beginnormal_vertex>'), '#include <beginnormal_vertex>\nobjectNormal = normalize(vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]) * aCor.x * .8 + vec3(0., .55 + aCor.y * .5, 0.) + vec3(viewMatrix[0][2], viewMatrix[1][2], viewMatrix[2][2]) * .45);')
        .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
          { float t = mod(uSwT + aSw.y * aSw.x, aSw.x) - aPuff.y * .55, a = aPuff.x, v0 = sqrt(${(2 * G).toFixed(1)} * aSw.z * (.25 + .75 * a)), up = v0 * t - ${(G / 2).toFixed(2)} * t * t, out1 = 1. - exp(-max(t, 0.) * 1.1), an = aPuff.z * 6.2832, reach = aSw.w * (.25 + .75 * aPuff.w) * out1 * (1. - .45 * a);
            float size = aSize * (.45 + .75 * aPuff.w) * (.5 + min(max(t, 0.) * .34, 1.5)), live = step(0., t) * smoothstep(-size, size * .4, up);
            vec3 right = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), top = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]);
            transformed += vec3(cos(an) * reach + aGust.x * max(t, 0.), max(up, 0.), sin(an) * reach + aGust.y * max(t, 0.)) + (right * aCor.x + top * aCor.y * mix(1.35, 1., smoothstep(0., 1.5, t))) * size * live;
            vThin = mix(.95, .62, smoothstep(.1, .9, up / max(aSw.z, 1.))) * mix(1., .5, smoothstep(2.4, 6.5, t));      // (dense at its foot, a veil at its top and as it falls)
            vPuff = vec4(aCor, aPuff.w * 40. + a * 17., live * smoothstep(0., .12, t) * exp(-max(t, 0.) * .30)); }`);
      sh.fragmentShader = sh.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying vec4 vPuff; varying float vThin;\n${NOISE_GLSL}`)
        .replace(anchor('#include <color_fragment>'), '#include <color_fragment>\n{ float q = dot(vPuff.xy, vPuff.xy); if (q > 1. || vPuff.w < .01) discard; float n = vn(vPuff.xy * 2.3 + vPuff.z) * .55 + vn(vPuff.xy * vec2(7., 4.6) - vPuff.z) * .45, k = 1. - sqrt(q); diffuseColor.a = smoothstep(.10, 1.0, k * (.55 + 1.5 * n) - (1. - vPuff.w) * .30) * min(1., vPuff.w * 1.3) * vThin; if (diffuseColor.a < .01) discard; }');
    };
    if (torn) { const soft = m.onBeforeCompile; m.onBeforeCompile = (sh) => { soft(sh); shatter(sh); }; }
    m.customProgramCacheKey = () => (torn ? 'swell-bursts-torn' : 'swell-bursts-1'); this.mesh = new THREE.Mesh(g, m); this.mesh.name = 'Swell bursts'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 6; this.mesh.castShadow = false; this.mesh.userData.bake = false; parent.add(this.mesh);
  }
  tick(dt) { this.t.value = (this.t.value + Math.min(.1, dt || 0)) % 36000; }
  dispose() { this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.mesh.removeFromParent(); }
}
