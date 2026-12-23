// A lit city in its river: the towers on the banks stand mirrored in the water, their windows drawn out in streaks. [pittsburgh showcase, 22 Dec 2026]
// (the lake shader mirrors last frame's picture, which the new engine does not keep, so a river by a city showed only sky)
//
//   "cityBlocks": { "riverLights": { "box": [north, west, south, east], "cellM": 6, "sky": ["#top", "#horizon"], "k": 1, "soft": true, "ice": 0–1, "dim": { landmark: 0–1 }, "banks": [{ pts, H, color, k }] } }      (soft: long unbroken streaks, no chips; ice: plates of it, frozen banks, open water between)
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

const SOFT = `
        { vec2 d = normalize(r.xz); float sl = max(.002, r.y / max(.05, length(r.xz))), t = 14.; vec3 sum = vec3(0.); float hit = 0.;
          for (int i = 0; i < ${STEPS}; i++) { vec2 q = p.xz + d * t, u = (q - uRlBox.xy) * uRlBox.zw; if (u.x < 0. || u.y < 0. || u.x > 1. || u.y > 1.) break; vec4 c = textureLod(uRlMap, u, 0.); float H = c.a * ${HIGH}., h = sl * t, w = c.a > 0. ? smoothstep(H * (1. + rough) + 3., H * .55, h) * (1. - hit) : 0.;
            if (w > .003) { float a = dot(q, vec2(-d.y, d.x)), s1 = rlH(vec2(floor(a / 3.4), 3.)), s2 = rlH(vec2(floor(a / 3.4) + 1., 3.)), f = fract(a / 3.4), col = mix(s1, s2, f * f * (3. - 2. * f)), low = smoothstep(26., 5., h);
              sum += w * (c.rgb * (.05 + .62 * col * col * (.6 + .4 * sin(h * .9 + col * 19.))) + vec3(1., .70, .36) * low * (.16 + .75 * col) * smoothstep(0., .6, max(c.r, c.b)) + vec3(.012, .017, .036)); hit += w; if (hit > .97) break; }
            t += max(5., t * .115); }
          return vec4(sum / max(hit, 1e-3), hit); }`, ICE = `
        // floes: plates with straight broken edges, close along the banks, few in mid-stream
        float near9 = smoothstep(640., 80., dist), bank = smoothstep(34., 4., -vBfShore); vec2 wq = p + 3.2 * vec2(vn2(p * .11), vn2(p * .11 + 7.)), gq = wq / 17., gi = floor(gq); float f1 = 9., f2 = 9.; vec2 id9 = vec2(0.);
        for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 o = gi + vec2(float(i), float(j)), c = o + vec2(rlH(o), rlH(o + 31.7)) * .86 + .07; float d9 = length((gq - c) * vec2(1., 1.25)); if (d9 < f1) { f2 = f1; f1 = d9; id9 = o; } else if (d9 < f2) f2 = d9; }
        float cover = smoothstep(.40, .74, vn2(p * .0085 + 2.3)) * .92 + bank * .8, aa = .012 + dist * .00022, open9 = .05 + .10 * rlH(id9 + 5.), sheet = step(rlH(id9 + 11.), cover) * smoothstep(open9, open9 + aa * 2., f2 - f1), rim = sheet * smoothstep(open9 + .10, open9 + .02, f2 - f1), pack = vn2(p * .33) * .6 + vn2(p * 1.3) * .4 * near9;
        vec3 iceC = mix(vec3(.060, .080, .150), vec3(.125, .145, .235), pack) * (.8 + .4 * rlH(id9 + 3.)) + refl * .30 * fresnel + vec3(.035, .036, .05) * rim;
        color = mix(color, iceC, sheet * uRlIce);
        // the open water between: slow dark and light, as the wind takes it
        float paw = bfFbm(p * vec2(.020, .031) + uTime * .006), rip = vn2(p * vec2(.32, .55) + vec2(uTime * .22, 0.)) * near9; color *= mix(1., mix(.70, 1.24, smoothstep(.3, .7, paw)) * (.90 + .20 * rip), 1. - sheet);`;
export function riverLights(material, { plan, baked = null, level, toLocal, cfg }) {
  const [n, we, s, e] = cfg.box, a = toLocal(n, we), b = toLocal(s, e), cellM = cfg.cellM || 6, x0 = Math.min(a.x, b.x), z0 = Math.min(a.z, b.z), w = Math.ceil(Math.abs(a.x - b.x) / cellM), h = Math.ceil(Math.abs(a.z - b.z) / cellM);
  const soft = !!cfg.soft, ice = cfg.ice || 0; const list = plan.map((q) => ({ pts: q.pts, top: (q.y ?? level) + q.H })); for (const q of baked?.items || []) { if (q.y == null) continue; const top = q.y + Math.max(0, ...q.walls.map((t) => t[6] + t[7])); for (const r of q.rings) list.push({ pts: r, top, k: cfg.dim?.[q.id] ?? 1 }); }
  for (const q of cfg.banks || []) list.push({ pts: q.pts.map(([la, lo]) => { const p = toLocal(la, lo); return [p.x, p.z]; }), top: (q.y ?? level) + q.H, color: q.color, k: q.k ?? 1 });      // ([paris treatment] what a street kit built on the banks: { pts, H (m over the water), color, k })
  for (const q of cfg.add || []) list.push(q);      // ("add": [{ pts: [[x, z], …], top, color: [r, g, b], k }] in the ride's metres: what is lit and is neither a mapped house nor a baked landmark)
  const t = new THREE.DataTexture(skylinePicture(list, { x0, z0, w, h, cellM, level }), w, h, THREE.RGBAFormat); t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true;
  Object.assign(material.uniforms, { uRlMap: { value: t }, uRlBox: { value: new THREE.Vector4(x0, z0, 1 / (w * cellM), 1 / (h * cellM)) }, uRlTop: { value: new THREE.Color(cfg.sky?.[0] || '#24457f') }, uRlHor: { value: new THREE.Color(cfg.sky?.[1] || '#8c7d9e') }, uRlK: { value: cfg.k ?? 1 }, uRlIce: { value: ice } });
  material.fragmentShader = material.fragmentShader.replace(anchor('void main() {'), `uniform sampler2D uRlMap; uniform vec4 uRlBox; uniform vec3 uRlTop, uRlHor; uniform float uRlK, uRlIce;
      float rlH(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
      // rgb: the light met along a reflection; a: 1 where a building was met
      vec4 rlCity(vec3 p, vec3 r, float rough) {${soft ? SOFT : ''}
        vec2 d = normalize(r.xz); float sl = max(.002, r.y / max(.05, length(r.xz))) * rough, t = 14.;
        for (int i = 0; i < ${STEPS}; i++) { vec2 q = p.xz + d * t, u = (q - uRlBox.xy) * uRlBox.zw; if (u.x < 0. || u.y < 0. || u.x > 1. || u.y > 1.) break; vec4 c = textureLod(uRlMap, u, 0.); float h = sl * t;
          if (c.a > 0. && c.a * ${HIGH}. > h) { vec2 cell = floor(q / 5.); float col = rlH(cell), fl = rlH(vec2(floor(h / 4.), dot(cell, vec2(1., 7.)))), low = smoothstep(24., 9., h);
            return vec4(c.rgb * (.10 + .9 * col * col * step(.38, fl) + vec3(1., .74, .42) * low * (.25 + .9 * col)) + vec3(.018, .022, .042), 1.); }
          t += max(6., t * .11); }
        return vec4(0.); }
      void main() {`)
    .replace(anchor('vec3 sky = mix(uSkyHorizon, uSkyTop, sqrt(max(R.y, 0.)));'), 'vec3 sky = mix(uRlHor, uRlTop, pow(max(R.y, 0.), .42));')
    .replace(anchor('refl = mix(refl, ssr.rgb, ssr.a);'), `refl = mix(refl, ssr.rgb, ssr.a);
        float rlR = ${soft ? '.35 + .5 * vn2(vec2(dot(p, vec2(V.z, -V.x)) * .05, dot(p, V.xz) * .5 + uTime * .3))' : '1. + .55 * (vn2(vec2(dot(p, vec2(V.z, -V.x)) * .10, dot(p, V.xz) * .55 + uTime * .35)) - .5) + .25 * (vn2(p * 1.1 + uTime * .3) - .5)'}; vec4 rl = rlCity(vBfLake, R, rlR); refl = mix(sky, rl.rgb * uRlK, rl.a);`)
    .replace(anchor('float depth = smoothstep(0., 28., -vBfShore);'), 'k = mix(max(k, .25 + .5 * fresnel), .78, rl.a); float depth = smoothstep(0., 28., -vBfShore);')
    .replace(anchor('vec3 color = mix(body, refl, k);'), `vec3 color = mix(body * .35, refl, k);${ice ? ICE : ''}`);
  material.needsUpdate = true; return t;
}
/** [london treatment, 23 Dec 2026] "day": ["#top", "#horizon"]: a ride that sets out in the sun: the river holds that sky first and goes over to "sky", its lit windows with it, as the evening comes (dusk() → 0–1). */
export function followEvening(material, cfg, dusk) {
  const U = material.uniforms, C = (h) => new THREE.Color(h), k = cfg.k ?? 1, at = () => { const d = Math.max(0, Math.min(1, ((dusk() ?? 1) - .25) / .6)); return d * d * (3 - 2 * d); };
  for (const [n, a, b] of [['uRlTop', C(cfg.day[0]), U.uRlTop.value], ['uRlHor', C(cfg.day[1]), U.uRlHor.value]]) { const c = new THREE.Color(); U[n] = { get value() { return c.lerpColors(a, b, at()); } }; } U.uRlK = { get value() { return k * (.06 + .94 * at()); } }; const box = U.uRlBox.value, none = new THREE.Vector4(1e7, 1e7, box.z, box.w); U.uRlBox = { get value() { return at() < .12 ? none : box; } };      // (by day nothing on the banks is lit: the picture of them would lie black in the water)
  material.uniformsNeedUpdate = true;
}
