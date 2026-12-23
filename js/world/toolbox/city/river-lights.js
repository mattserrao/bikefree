// A lit city in its river: the towers on the banks stand mirrored in the water, their windows drawn out in streaks. [pittsburgh showcase, 22 Dec 2026]
// (the lake shader mirrors last frame's picture, which the new engine does not keep, so a river by a city showed only sky)
//
//   "cityBlocks": { "riverLights": { "box": [north, west, south, east], "cellM": 6, "sky": ["#top", "#horizon"], "k": 1 } }
//   riverLights(lakeMaterial, { plan, baked, level, toLocal, cfg })     one small picture of the city from above (how high, what colour its light); the water looks along each reflection
//                                                                       till it meets a building. Only river pixels pay (34 reads of one texture); a route without the field keeps its water as it was.
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
// (vn2: the lake's own shader has HASH_GLSL, toolbox/materials/glsl-noise.js, in it)

const h01 = (a, b = 0) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); }, HIGH = 280, STEPS = 34;
const SHEEN = [[1, .72, .42], [1, .78, .5], [1, .84, .62], [.86, .93, 1], [1, .68, .36]];      // what a building's windows add up to
const inside = (x, z, pts) => { let c = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [a, b] = pts[i], [d, e] = pts[j]; if ((b > z) !== (e > z) && x < (d - a) * (z - b) / (e - b) + a) c = !c; } return c; };

/** the picture: colour of the light, height over the water        pure */
export function skylinePicture(list, { x0, z0, w, h, cellM, level }) {
  const d = new Uint8Array(w * h * 4);
  for (const b of list) {
    const xs = b.pts.map((p) => p[0]), zs = b.pts.map((p) => p[1]), top = Math.max(0, Math.min(255, Math.round((b.top - level) / HIGH * 255))), c = b.color || SHEEN[Math.floor(h01(b.pts[0][0], b.pts[0][1]) * SHEEN.length)], k = (b.k ?? .55 + .45 * h01(b.pts[0][1], 3)) * 255;
    const i0 = Math.max(0, Math.floor((Math.min(...xs) - x0) / cellM)), i1 = Math.min(w - 1, Math.ceil((Math.max(...xs) - x0) / cellM)), j0 = Math.max(0, Math.floor((Math.min(...zs) - z0) / cellM)), j1 = Math.min(h - 1, Math.ceil((Math.max(...zs) - z0) / cellM));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const o = (j * w + i) * 4; if (top <= d[o + 3] || !inside(x0 + (i + .5) * cellM, z0 + (j + .5) * cellM, b.pts)) continue; d[o] = c[0] * k; d[o + 1] = c[1] * k; d[o + 2] = c[2] * k; d[o + 3] = top; }
  }
  return d;
}

export function riverLights(material, { plan, baked = null, level, toLocal, cfg }) {
  const [n, we, s, e] = cfg.box, a = toLocal(n, we), b = toLocal(s, e), cellM = cfg.cellM || 6, x0 = Math.min(a.x, b.x), z0 = Math.min(a.z, b.z), w = Math.ceil(Math.abs(a.x - b.x) / cellM), h = Math.ceil(Math.abs(a.z - b.z) / cellM);
  const list = plan.map((q) => ({ pts: q.pts, top: (q.y ?? level) + q.H })); for (const q of baked?.items || []) { if (q.y == null) continue; const top = q.y + Math.max(0, ...q.walls.map((t) => t[6] + t[7])); for (const r of q.rings) list.push({ pts: r, top, k: 1 }); }
  const t = new THREE.DataTexture(skylinePicture(list, { x0, z0, w, h, cellM, level }), w, h, THREE.RGBAFormat); t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true;
  Object.assign(material.uniforms, { uRlMap: { value: t }, uRlBox: { value: new THREE.Vector4(x0, z0, 1 / (w * cellM), 1 / (h * cellM)) }, uRlTop: { value: new THREE.Color(cfg.sky?.[0] || '#24457f') }, uRlHor: { value: new THREE.Color(cfg.sky?.[1] || '#8c7d9e') }, uRlK: { value: cfg.k ?? 1 } });
  material.fragmentShader = material.fragmentShader.replace(anchor('void main() {'), `uniform sampler2D uRlMap; uniform vec4 uRlBox; uniform vec3 uRlTop, uRlHor; uniform float uRlK;
      float rlH(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
      // rgb: the light met along a reflection; a: 1 where a building was met
      vec4 rlCity(vec3 p, vec3 r, float rough) {
        vec2 d = normalize(r.xz); float sl = max(.002, r.y / max(.05, length(r.xz))) * rough, t = 14.;
        for (int i = 0; i < ${STEPS}; i++) { vec2 q = p.xz + d * t, u = (q - uRlBox.xy) * uRlBox.zw; if (u.x < 0. || u.y < 0. || u.x > 1. || u.y > 1.) break; vec4 c = textureLod(uRlMap, u, 0.); float h = sl * t;
          if (c.a > 0. && c.a * ${HIGH}. > h) { vec2 cell = floor(q / 5.); float col = rlH(cell), fl = rlH(vec2(floor(h / 4.), dot(cell, vec2(1., 7.)))), low = smoothstep(24., 9., h);
            return vec4(c.rgb * (.10 + .9 * col * col * step(.38, fl) + vec3(1., .74, .42) * low * (.25 + .9 * col)) + vec3(.018, .022, .042), 1.); }
          t += max(6., t * .11); }
        return vec4(0.); }
      void main() {`)
    .replace(anchor('vec3 sky = mix(uSkyHorizon, uSkyTop, sqrt(max(R.y, 0.)));'), 'vec3 sky = mix(uRlHor, uRlTop, pow(max(R.y, 0.), .42));')
    .replace(anchor('refl = mix(refl, ssr.rgb, ssr.a);'), `refl = mix(refl, ssr.rgb, ssr.a);
        float rlR = 1. + .55 * (vn2(vec2(dot(p, vec2(V.z, -V.x)) * .10, dot(p, V.xz) * .55 + uTime * .35)) - .5) + .25 * (vn2(p * 1.1 + uTime * .3) - .5); vec4 rl = rlCity(vBfLake, R, rlR); refl = mix(sky, rl.rgb * uRlK, rl.a);`)
    .replace(anchor('float depth = smoothstep(0., 28., -vBfShore);'), 'k = mix(max(k, .25 + .5 * fresnel), .78, rl.a); float depth = smoothstep(0., 28., -vBfShore);')
    .replace(anchor('vec3 color = mix(body, refl, k);'), 'vec3 color = mix(body * .35, refl, k);');
  material.needsUpdate = true; return t;
}
