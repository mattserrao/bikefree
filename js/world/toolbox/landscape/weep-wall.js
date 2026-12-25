// A rock wall beside a road in snowmelt: water comes over its top for hundreds of metres, clings to the beds, leaps from ledge to ledge, and where it runs fullest it jumps clear and comes down on the road's edge; spray, a rainbow in it. [goingtothesun treatment, 24 Dec 2026]
//
//   scene "weepWall": [{ "fromM", "toM", "side": "left" | "right", "footM": how far from the road's middle the rock's foot stands, 8.4 (as in rockCuts, which draws the rock), "highM": the wall's height, 24, "leanM": how far it leans back over 9 m of height, 1.7,
//     "everyM": metres between two threads of water, 4.5, "full": [{ "atM", "wideM", "outM": how far out it leaps }] the great ones, "spray": 0–2, 1, "seed",
//     "bow": { "sun": [height, compass way], "atM", "lat", "upM", "size", "fromM", "toM": seen while the camera is between, "strength" } }]
//   const W = new WeepWall(parent, list, { frameAt, uTime, low, gain, walls: the RockCuts' own walls: with them the water follows the drawn rock, ledge by ledge, and starts at its rim })      W.group · W.tick(dt, camera) · W.dispose()
// Two draws for all walls, one more for a bow. The falls stand still in a picture and run in the ride: their threads move in the shader.
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';
import { chance, wave } from './bedrock.js';

const ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** Every fall of a wall, from the great ones to the threads: [{ s, w: half its width, top: where it starts (0–1 of the wall's height), out: how far it leaps (m), k: how much water }]        pure */
export function falls(q) {
  const out = (q.full || []).flatMap((f, i) => [0, 1, 2].map((n) => ({ s: f.atM + (n - 1) * f.wideM * .16, w: f.wideM / 2 * [1, .8, .62][n], top: 1, out: f.outM * [.35, .72, 1][n], k: 1, id: 900 + i * 7 + n }))), seed = q.seed ?? 1, L = q.toM - q.fromM;
  for (let i = 0, s = q.fromM + 6; s < q.toM - 6; i++, s += (q.everyM ?? 4.5) * (.55 + .9 * chance(i, 1, seed))) {
    const e = Math.min(1, Math.min(s - q.fromM, q.toM - s) / (L * .18)), big = chance(i, 2, seed); if ((q.full || []).some((f) => Math.abs(f.atM - s) < f.wideM * .45)) continue;
    out.push({ s, w: (.28 + 1.25 * big * big) * (.6 + .4 * e), top: .45 + .55 * chance(i, 3, seed), out: chance(i, 4, seed) < .6 ? .25 : .8 + 2.6 * chance(i, 5, seed), k: .55 + .45 * big, id: i });
  }
  return out;
}
/** The wall's height at a metre: brought down at both ends, uneven along its rim        pure */
export const highAt = (q, s) => (q.highM ?? 24) * ss(0, 26, Math.min(s - q.fromM, q.toM - s)) * (1 + .10 * wave(s / 17, q.seed ?? 1));

export class WeepWall {
  constructor(parent, list, { frameAt, uTime = { value: 0 }, low = false, gain = 1, walls = [] }) {
    this.group = new THREE.Group(); this.group.name = 'Weeping wall'; parent.add(this.group); this.bows = []; this.mats = []; this.at = [];
    const P = [], N = [], W = [], I = [], puffs = { p: [], n: [], a: [], b: [], i: [] };
    for (const q of list) {
      const sd = q.side === 'left' ? -1 : 1, foot = q.footM ?? 8.4, lean = (q.leanM ?? 1.7) / 9, put = (s, l, y) => { const f = frameAt(s); return [f.x - f.fz * sd * l, f.y + y, f.z + f.fx * sd * l, f]; };
      const mid = put((q.fromM + q.toM) / 2, foot, 10); this.at.push({ x: mid[0], z: mid[2], r: (q.toM - q.fromM) / 2 });
      for (const w of falls(q)) {
        const own = walls.find((k) => k.q.side === q.side && k.q.fromM <= w.s && k.q.toM >= w.s), rim = own?.line(w.s)?.[0]?.[0], H = (own ? Math.max(0, (rim ?? 0) + .1) : highAt(q, w.s)) * w.top; if (H < 3) continue;
        const M = low ? 2 : w.w > 2 ? 10 : w.w > .8 ? 5 : 3, R = low ? (own ? 16 : 8) : own ? 64 : 18, v = w.out / Math.sqrt(H), b0 = P.length / 3, ledge = w.out > .7 ? 1 : 0;
        // the rock under each strand of it: water never lies behind a block it has run over
        const over = !own ? null : Array.from({ length: M + 1 }, (_, i) => { const u = i / M * 2 - 1, L = [-.35, 0, .35].map((d) => own.line(w.s + u * w.w * 1.15 + d)).filter(Boolean); let near = 99, k = L.map(() => 0); return (y) => { L.forEach((l, n) => { while (k[n] < l.length && l[k[n]][0] >= y - .9) { if (l[k[n]][0] <= H + .6) near = Math.min(near, l[k[n]][1]); k[n]++; } }); return near; }; });
        const lie = over?.map((f) => Array.from({ length: R + 1 }, (_, j) => f(H * (1 - j / R)))); if (lie) for (let j = R; j >= 0; j--) for (let i = 0; i <= M; i++) lie[i][j] = Math.min(lie[i][j], (lie[i][j + 1] ?? 99) + 7.5 / R, (lie[i - 1]?.[j] ?? 99) + .3, (lie[i + 1]?.[j] ?? 99) + .3);      // (it bends over an edge, it does not step)
        if (lie) for (let n = 0; n < 3; n++) for (const c of lie) { const o = c.slice(); for (let j = 1; j < R; j++) c[j] = Math.min(o[j], (o[j - 1] + 2 * o[j] + o[j + 1]) / 4); }
        for (let j = 0; j <= R; j++) {
          const t = j / R, y = H * (1 - t), drop = H * t, clear = ledge ? .5 + v * Math.sqrt(drop) : .55 + .5 * Math.abs(wave(y / 3.1, w.id)), hold = ledge ? foot + H * lean : foot + y * lean, wide = w.w * (1 + .30 * t) * (1 + (own ? .10 * wave(y / 9, w.id + 3) : .12 * wave(y / 4, w.id + 3)));
          for (let i = 0; i <= M; i++) { const u = i / M * 2 - 1, bow = clear * (1 - .30 * u * u * ledge), s = w.s + u * wide + (own ? .22 * wave(y / 9, w.id + 1) : .35 * wave(y / 5, w.id + 1)), rock = lie ? lie[i][j] : 99, [x, yy, z, f] = put(s, lie ? Math.min(rock - .2, ledge ? hold + .8 - bow : 99) : hold - bow, y - (j === R ? .5 : 0)); P.push(x, yy, z); const nx = f.fz * sd, nz = -f.fx * sd; N.push(nx * .8, .6, nz * .8); W.push(u * wide + w.id * 3.7, drop * (1 + .1 * chance(w.id, 6)), w.k, (1 - Math.abs(u)) * .96 + .015 + (ledge ? 1 : 0)); }
        }
        for (let j = 0; j < R; j++) for (let i = 0; i < M; i++) { const a = b0 + j * (M + 1) + i; I.push(a, a + M + 1, a + 1, a + 1, a + M + 1, a + M + 2); }
        // where it lands: drops thrown up, and a mist that drifts over the road
        const land = (ledge ? foot + H * lean - .5 - w.out : foot - .8), n = Math.round((w.w > 2 ? 9 : w.w > .7 ? 3 : 1) * (q.spray ?? 1) * (low ? .4 : 1));
        for (let i = 0; i < n; i++) {
          const mist = i % 3 === 2, b = puffs.p.length / 3, [x, y, z, f] = put(w.s + (chance(i, 1, w.id) - .5) * w.w * 2, land - chance(i, 2, w.id) * 1.2, .2), dr = mist ? 7 : 1.4, dx = f.fz * sd * dr + f.fx * 2, dz = -f.fx * sd * dr + f.fz * 2, size = (mist ? 5.5 : 1.7) * (.7 + .7 * chance(i, 4, w.id)) * (w.w > 2 ? 1.25 : 1), ph = chance(i, 3, w.id);
          for (const [a, c] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { puffs.p.push(x, y, z); puffs.n.push(dx, mist ? 6 : 2.6, dz); puffs.a.push(a, c, ph, size); puffs.b.push(mist ? .13 : .42, mist ? .13 : .42); } puffs.i.push(b, b + 1, b + 2, b, b + 2, b + 3);
        }
      }
      if (q.bow && !low) { const [x, y, z] = put(q.bow.atM, q.bow.lat ?? foot, q.bow.upM ?? 6); this._bow({ fromM: q.fromM, toM: q.toM, ...q.bow }, x, y, z, frameAt, gain); }
    }
    const geo = (o, idx) => { const g = new THREE.BufferGeometry(); for (const [k, [v, n]] of Object.entries(o)) g.setAttribute(k, new THREE.Float32BufferAttribute(v, n)); g.setIndex(idx); g.computeBoundingSphere(); return g; };
    const water = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: .5, metalness: 0, transparent: true, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true, emissive: '#aebfc6', emissiveIntensity: .10 * gain }); water.customProgramCacheKey = () => 'weep-wall-water';
    water.onBeforeCompile = (s) => {
      s.uniforms.uWeepT = uTime; s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec4 aWeep; varying vec4 vWeep;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvWeep = aWeep;');
      s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying vec4 vWeep; uniform float uWeepT;\n${HASH_GLSL}`).replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        { float free = floor(vWeep.w), edge = fract(vWeep.w), u = vWeep.x, far = smoothstep(90., 500., length(vViewPosition)), v = vWeep.y - uWeepT * mix(7., 11., free), sway = (vn2(vec2(vWeep.y / 7., free * 5.)) - .5) * .9;
          float a = vn2(vec2((u + sway) * .8, v / 7.)), b = vn2(vec2((u + sway) * 2.6, v / 3.1)), c = vn2(vec2(u * 7., v / 1.2)), fine = vn2(vec2((u + sway * .4) * 4.6, v / 11.)), thread = smoothstep(.36, .62, a * .30 + b * .26 + c * .12 + fine * .32);
          float age = smoothstep(2., 20., vWeep.y), torn = smoothstep(0., mix(.40, .62, age), edge + (a - .5) * .55 + (b - .5) * .30), start = smoothstep(0., 1.2, vWeep.y), gap = smoothstep(mix(.24, .40, age), mix(.46, .64, age), a * .5 + b * .32 + c * .18), cover = torn * start * mix(.16 + .74 * thread, mix(.92, .25 + .75 * gap, .35 + .5 * age), free);
          diffuseColor.rgb = mix(vec3(.56, .66, .70), vec3(.97, .99, 1.), max(thread, far * .6)); diffuseColor.a = mix(cover, torn * start * .62, far * .55) * mix(.55, 1., vWeep.z); if (diffuseColor.a < .02) discard; }`);
    };
    const m = new THREE.Mesh(geo({ position: [P, 3], normal: [N, 3], aWeep: [W, 4] }, I), water); m.name = 'Weeping wall water'; m.renderOrder = 8; m.receiveShadow = true; m.userData.engS = 1; m.userData.bake = false; this.group.add(m); this.mats.push(water);
    if (puffs.i.length) {
      const spray = new THREE.MeshStandardMaterial({ color: '#f3f8fa', roughness: 1, metalness: 0, transparent: true, depthWrite: false }); spray.customProgramCacheKey = () => 'weep-wall-spray';
      spray.onBeforeCompile = (s) => {
        s.uniforms.uWeepT = uTime; s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec3 aWay; attribute vec4 aPuff; attribute vec2 aPace; uniform float uWeepT; varying vec4 vPuff; varying float vThick;')
          .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
            { float t = fract(aPuff.z + uWeepT * aPace.x), g = aPuff.w * mix(.4, 1.5, t); transformed += vec3(aWay.x * t, aWay.y * t * (1.6 - t), aWay.z * t); vec3 rt = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), up = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]); transformed += (rt * aPuff.x + up * aPuff.y) * g; vPuff = vec4(aPuff.xy, t, aPuff.z);
              float near = length((viewMatrix * vec4(transformed, 1.)).xyz); vThick = aPace.y * smoothstep(0., .12, t) * smoothstep(1., .3, t) * smoothstep(3., 13., near); }`);
        s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying vec4 vPuff; varying float vThick; uniform float uWeepT;\n${HASH_GLSL}`).replace(anchor('#include <color_fragment>'), `#include <color_fragment>
          { float n = vn2(vPuff.xy * 1.8 + vPuff.w * 31. + uWeepT * .2) * .6 + vn2(vPuff.xy * 4.4 + vPuff.w * 17.) * .4; diffuseColor.a = smoothstep(1., .1, length(vPuff.xy)) * vThick * smoothstep(.16, .8, n) * 1.6; if (diffuseColor.a < .004) discard; }`);
      };
      const p = new THREE.Mesh(geo({ position: [puffs.p, 3], normal: [puffs.p.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3], aWay: [puffs.n, 3], aPuff: [puffs.a, 4], aPace: [puffs.b, 2] }, puffs.i), spray); p.geometry.boundingSphere.radius += 20; p.name = 'Weeping wall spray'; p.renderOrder = 9; p.userData.engS = 1; p.userData.bake = false; this.group.add(p); this.mats.push(spray);
    }
    this.tick();
  }
  /** A rainbow at its true angle, 42° round the point away from the sun it is given; only over the spray. */
  _bow(q, x, y, z, frameAt, gain) {
    const e = q.sun[0] * Math.PI / 180, a = q.sun[1] * Math.PI / 180, U = { uAnti: { value: new THREE.Vector3(-Math.sin(a) * Math.cos(e), -Math.sin(e), Math.cos(a) * Math.cos(e)) }, uBow: { value: 0 } };
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: U, toneMapped: false,
      vertexShader: `#include <common>\n#include <logdepthbuf_pars_vertex>\nvarying vec3 vP; varying vec2 vQ; void main() { vQ = uv * 2. - 1.; vec3 rt = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), up = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]); vP = modelMatrix[3].xyz + (rt * vQ.x + up * vQ.y) * ${((q.size || 60) / 2).toFixed(1)}; gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.);\n#include <logdepthbuf_vertex>\n}`,
      fragmentShader: `#include <common>\n#include <logdepthbuf_pars_fragment>\nvarying vec3 vP; varying vec2 vQ; uniform vec3 uAnti; uniform float uBow;
        vec3 hues(float t) { return t < 0. || t > 1. ? vec3(0.) : clamp(vec3(smoothstep(.38, .62, t) + .45 * smoothstep(.16, .0, t), smoothstep(.12, .42, t) * smoothstep(.98, .62, t), smoothstep(.0, .12, t) * smoothstep(.52, .25, t)), 0., 1.) * smoothstep(0., .12, t) * smoothstep(1., .88, t); }
        void main() {
        #include <logdepthbuf_fragment>
        float d = degrees(acos(clamp(dot(normalize(vP - cameraPosition), uAnti), -1., 1.))); vec3 c = hues((d - 39.4) / 3.6) + vec3(.03) * smoothstep(41., 34., d); float k = smoothstep(1., .5, length(vQ)) * uBow; gl_FragColor = vec4(c * k, 1.); if (k < .002) discard;
        #include <colorspace_fragment>
        }` });
    const g = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m), A = frameAt(q.fromM), B = frameAt(q.toM); g.position.set(x, y, z); g.frustumCulled = false; g.name = 'Weeping wall bow'; g.renderOrder = 10; g.userData.engS = 1; g.userData.bake = false; this.group.add(g); this.mats.push(m); this.bows.push({ q, U, g, mid: { x: (A.x + B.x) / 2, z: (A.z + B.z) / 2 }, r: Math.hypot(A.x - B.x, A.z - B.z) / 2, k: gain > 1 ? .4 : 1 });
  }
  tick(dt, camera) { const c = camera?.position; for (const b of this.bows) { const k = (c ? 1 - ss(.75, 1.1, Math.hypot(c.x - b.mid.x, c.z - b.mid.z) / b.r) : 0) * (b.q.strength ?? .5) * b.k; b.U.uBow.value = k; b.g.visible = k > .003; } if (c) this.group.visible = this.at.some((q) => Math.hypot(c.x - q.x, c.z - q.z) < q.r + 1500); }
  dispose() { for (const m of this.group.children) m.geometry.dispose(); this.mats.forEach((m) => m.dispose()); this.group.removeFromParent(); }
}
