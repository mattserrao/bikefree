// The showcase's stone: basalt that cooled into six-sided columns (the headland's wall, a causeway into the surf, an arch and
// stacks out at sea), loose lava boulders, the low sea wall, and the lighthouse on the point.
import * as THREE from '../../vendor/three.js';
import { lit, SURF } from '../engine/lit.js';
import { roadAt, LINE } from './course.js';

const rng = (s) => () => { s |= 0; s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const h2 = (a, b, s = 0) => { const v = Math.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453; return v - Math.floor(v); };
const vn = (x, y, s = 0) => { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g); return (h2(i, j, s) * (1 - u) + h2(i + 1, j, s) * u) * (1 - v) + (h2(i, j + 1, s) * (1 - u) + h2(i + 1, j + 1, s) * u) * v; };
const ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const V = (x, y, z) => new THREE.Vector3(x, y, z);

const rockMat = () => lit(new THREE.MeshStandardMaterial(), { key: 'stone', pars: SURF, surface: 'float far = distance(vW, uCam); Surf r = rockS(vW, nW, far); alb = r.a; nW = r.n; rough = r.r; ao = r.o; float tide = smoothstep(1.9, .5, vW.y + texture2D(uNoise, vW.xz / 9.).r); alb *= mix(1., .40, tide); rough = mix(rough, .28, tide); vec4 nz = texture2D(uNoise, vW.xz / 7.); alb = mix(alb, vec3(.105, .115, .035), smoothstep(.62, .9, nW.y) * smoothstep(.50, .66, nz.g) * smoothstep(2.6, 5., vW.y) * .8);' });
const columnMat = () => lit(new THREE.MeshStandardMaterial(), { key: 'column', vpars: 'varying vec4 vC; varying vec3 vL;', vertex: 'vL = vec3(position.x, position.y, position.z); vC = vec4(instanceMatrix[3].xyz, instanceMatrix[1].y);', pars: `varying vec4 vC; varying vec3 vL; ${SURF}`,
  surface: /* glsl */`{ float far = distance(vW, uCam), id = hash12(floor(vC.xz * 7.3)); Surf r = rockS(vW * .8 + id * 9., nW, far); float top = smoothstep(.6, .9, nW.y); vec3 face = nW;
    // the joints that cut a column into drums, and the worn arrises
    float y = vW.y * (.95 + .5 * id) + id * 5. + .12 * sin(vL.x * 5. + id * 20.), fy = fract(y), j = min(fy, 1. - fy) / (.95 + .5 * id), jw = max(.020, far * .0011); float joint = (1. - smoothstep(0., jw, j)) * (1. - top) * step(.3, hash12(vec2(floor(y + .5), id * 91.))) * smoothstep(140., 40., far);
    nW = normalize(mix(face, r.n, .72)); nW.y += joint * (fy < .5 ? -.55 : .55); nW = normalize(nW);
    alb = mix(r.a, vec3(dot(r.a, vec3(.33))), .4) * (.80 + .55 * hash12(vec2(floor(y), id * 37.))) * mix(vec3(1.), vec3(1.18, 1.02, .88), step(.6, id)); alb *= 1. - joint * .65; ao = r.o * (1. - joint * .5) * mix(.62, 1., smoothstep(-.2, 1.6, (vC.y + vC.w) - vW.y) * 0. + 1.); rough = r.r;
    vec4 nz = texture2D(uNoise, vW.xz / 11.); float tide = smoothstep(2.1, .6, vW.y + nz.r); alb *= mix(1., .36, tide); rough = mix(rough, .22, tide * .9); alb = mix(alb, vec3(.12, .13, .02), tide * smoothstep(.5, .7, nz.g) * .6);
    alb = mix(alb, vec3(.27, .26, .20), smoothstep(.56, .68, texture2D(uNoise, vW.zy / 6. + id).g) * .45 * (1. - tide)); alb = mix(alb, vec3(.42, .24, .035), smoothstep(.62, .70, texture2D(uNoise, (vW.xy + vW.z) / 4.).a) * .40 * (1. - tide) * smoothstep(3., 6., vW.y)); alb = mix(alb, vec3(.11, .14, .035), top * smoothstep(5., 8., vW.y) * smoothstep(.45, .6, nz.g) * .85); }` });

function hexGeometry() {                                                    // one column, its foot at 0 and its top at 1, edges a little broken
  const p = [], n = [], idx = [], ring = (r, y, k) => { for (let i = 0; i < 6; i++) { const a = (i / 6) * 6.28318 + .13 * Math.sin(i * 2.4); p.push(Math.cos(a) * r * (1 + .06 * Math.sin(i * 5.1)), y, Math.sin(a) * r * (1 + .06 * Math.sin(i * 5.1))); } void k; };
  ring(1, 0); ring(1, 1); const q = p.slice(), P = [], N = []; const pt = (i) => V(q[i * 3], q[i * 3 + 1], q[i * 3 + 2]);
  const quad = (a, b, c, d) => { const m = V().crossVectors(b.clone().sub(a), d.clone().sub(a)).normalize(), o = P.length / 3; for (const x of [a, b, c, d]) { P.push(x.x, x.y, x.z); N.push(m.x, m.y, m.z); } idx.push(o, o + 1, o + 2, o, o + 2, o + 3); };
  for (let i = 0; i < 6; i++) { const j = (i + 1) % 6; quad(pt(j), pt(i), pt(i + 6), pt(j + 6)); }
  const o = P.length / 3; for (let i = 0; i < 6; i++) { const x = pt(i + 6); P.push(x.x, 1, x.z); N.push(0, 1, 0); } for (let i = 1; i < 5; i++) idx.push(o, o + i + 1, o + i);
  const u = P.length / 3; for (let i = 0; i < 6; i++) { const x = pt(i); P.push(x.x, 0, x.z); N.push(0, -1, 0); } for (let i = 1; i < 5; i++) idx.push(u, u + i, u + i + 1);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setIndex(idx); void n; return g;
}
/** Hex columns of radius R over a box round (cx, cz) turned to `a`: span(u, v, x, z) → [foot, top] or null. */
function field(list, { cx, cz, a = 0, w, d, R }, span) {
  const c = Math.cos(a), s = Math.sin(a), dx = R * 1.5, dz = R * Math.sqrt(3);
  for (let i = -Math.ceil(w / dx); i <= w / dx; i++) for (let j = -Math.ceil(d / dz) - 1; j <= d / dz; j++) { const u = i * dx, v = (j + (i & 1) * .5) * dz, x = cx + u * c - v * s, z = cz + u * s + v * c, y = span(u, v, x, z); if (y && y[1] - y[0] > .1) list.push([x, y[0], z, R * 1.0, y[1] - y[0], a]); }
}
const place = (s, d) => { const r = roadAt(s, {}); return { x: r.x - r.hz * d, z: r.z + r.hx * d, y: r.y, a: Math.atan2(r.hz, r.hx) }; };

function boulder(seed, detail) {
  const g = new THREE.IcosahedronGeometry(1, detail), p = g.attributes.position, r = rng(seed), cut = []; for (let i = 0; i < 17; i++) { const y = r() * 2 - 1, a = r() * 6.283, q = Math.sqrt(1 - y * y); cut.push([V(Math.cos(a) * q, y, Math.sin(a) * q), .62 + r() * .34]); }
  const m = new Map(), v = V(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize(); let t = 1.05; for (const [n, d] of cut) { const k = v.dot(n); if (k > .05) t = Math.min(t, d / k); } t *= 1 + (vn(v.x * 3 + 9, v.y * 3 + v.z * 4, seed) - .5) * .16 + (vn(v.x * 8 + 9, v.y * 8 + v.z * 9, seed) - .5) * .07; v.multiplyScalar(t); p.setXYZ(i, v.x, v.y * .78, v.z); }
  // (welded, for smooth light over the facets' edges)
  const P = [], I = []; for (let i = 0; i < p.count; i++) { const k = `${p.getX(i).toFixed(4)},${p.getY(i).toFixed(4)},${p.getZ(i).toFixed(4)}`; if (!m.has(k)) { m.set(k, P.length / 3); P.push(p.getX(i), p.getY(i), p.getZ(i)); } I.push(m.get(k)); }
  const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); o.setIndex(I); o.computeVertexNormals(); g.dispose(); return o;
}
const instanced = (geo, mat, list, set, name) => { const m = new THREE.InstancedMesh(geo, mat, list.length), M = new THREE.Matrix4(); list.forEach((e, i) => m.setMatrixAt(i, set(M, e, i))); m.castShadow = m.receiveShadow = true; m.name = name; m.matrixAutoUpdate = false; m.computeBoundingSphere(); return m; };

export function makeRocks(land) {
  const out = new THREE.Group(); out.name = 'Stone'; const stone = rockMat(), col = columnMat(), hex = hexGeometry(), r = rng(3);
  const q = new THREE.Quaternion(), s = V(), e = new THREE.Euler(), columns = (list, name) => out.add(instanced(hex, col, list, (M, [x, y, z, R, H, a]) => { const t = h2(x, z); return M.compose(V(x, y, z), q.setFromEuler(e.set((t - .5) * .03, -a + (t - .5) * .10, (h2(z, x) - .5) * .03)), s.set(R * (.985 + t * .03), H, R * (.985 + t * .03))); }, name));
  // the headland: the road is cut through it, columns standing over the left side
  for (let c = 0; c < 6; c++) { const L = []; for (let i = 0; i < 100; i++) { const at = 930 + c * 100 + i, k = ss(930, 985, at) * (1 - ss(1440, 1528, at)); for (let j = 0; j < 9; j++) { const d = -5.6 - j * .82 - (i & 1) * .41 - 1.6 * vn(at / 14, 3), p = place(at, d), g = land.heightAt(p.x, p.z), wave = vn(at / 19, 1) * .6 + vn(at / 6, 2) * .4, step = Math.floor((h2(Math.floor(at / 2.3), j, 5) * .9 + vn(at / 3, j / 2, 9)) * 5) * .32; let H = p.y + k * ((.8 + j * 1.25) * (.30 + wave * 1.5) + step + 1.5 * ss(.5, .8, wave)); H = Math.min(H, p.y + 10.5); if (H > g + .15) L.push([p.x, Math.min(g, p.y) - .6, p.z, .52, H - Math.min(g, p.y) + .6, p.a + .2]); } } if (L.length) columns(L, 'Columns, headland'); }
  // the causeway: a stepped pavement running down the beach into the waves
  { const c = place(700, 42), L = []; field(L, { cx: c.x, cz: c.z, a: c.a + .25, w: 23, d: 40, R: .56 }, (u, v, x, z) => { const g = land.heightAt(x, z), edge = 1 - ss(.55, 1, Math.hypot(u / 23, v / 40) + (vn(x / 5, z / 5, 4) - .5) * .5); if (edge <= 0) return null; const t = -.6 + edge * (1.5 + 2.6 * vn(x / 9, z / 9, 6)) + Math.floor(h2(x * 1.3, z * 1.7) * 4) * .17 + Math.max(0, g) * .55; return t > g + .05 && t > -1.6 ? [g - .8, t] : null; }); columns(L, 'Columns, causeway'); }
  // the arch and the stacks
  const stack = (s0, d, w, dd, H, R, seed, arch) => { const c = place(s0, d), L = []; field(L, { cx: c.x, cz: c.z, a: c.a + seed, w, d: dd, R }, (u, v, x, z) => { const m = Math.hypot(u / w, v / dd) + (vn(x / 6, z / 6, seed) - .5) * .42; if (m > 1) return null; const t = H * (1 - .55 * ss(.35, 1.0, m)) * (.80 + .34 * vn(x / 7 + 9, z / 7, seed)) - Math.floor(h2(x, z, seed) * 4) * R * .30; let foot = -9; if (arch) { const y = 1 - ((u - w * .12) / (w * .46)) ** 2; if (y > 0) foot = H * .62 * Math.sqrt(y) + (h2(z, x) - .5) * 1.4; } return t > foot + .8 ? [foot, t] : null; }); columns(L, 'Columns, sea stack'); };
  stack(1130, 104, 30, 10, 27, .74, 1.1, true); stack(1205, 92, 7, 6.5, 19, .62, 2.3); stack(1010, 150, 9, 8, 24, .72, 3.7); stack(1330, 150, 12, 9, 31, 1.0, 4.2); stack(1420, 118, 6, 6, 14, .8, 5.5); stack(520, 225, 10, 8, 17, .95, 6.1); stack(1650, 190, 11, 10, 26, 1.0, 7.4);
  // boulders
  const big = [1, 2, 3].map((k) => boulder(k * 17, 5)), small = [4, 5].map((k) => boulder(k * 17, 2)), B = big.map(() => []), S = small.map(() => []);
  const drop = (x, z, k, sink = .3) => { const y = land.heightAt(x, z), t = [x, y - k * (sink - .5) * .78 - k * .2, z, k, r() * 6.283]; if (k > .45) B[Math.floor(r() * 3)].push(t); else S[Math.floor(r() * 2)].push(t); };
  for (let i = 0; i < 2600; i++) { const at = -500 + r() * 2700, side = r() < .72 ? 1 : -1, d = side * (6 + r() ** 1.3 * (side > 0 ? 66 : 26)), p = place(at, d), h = land.heightAt(p.x, p.z), clump = vn(p.x / 17, p.z / 17, 8); if (h < -1.4 || clump < (h < 2.5 ? .52 : .60)) continue; const cliff = land.slopeAt(p.x, p.z); drop(p.x, p.z, (.10 + .55 * r() ** 3 + (r() < .06 ? .9 * r() : 0)) * (h < 2.2 ? 1.5 : 1) * (cliff > .7 ? 1.6 : 1) * (Math.abs(d) < 9 ? .55 : 1)); }
  for (let i = 0; i < 170; i++) { const p = place(905 + r() * 640, 15 + r() * 26), h = land.heightAt(p.x, p.z); if (h < 5 && h > -3) drop(p.x, p.z, .7 + 1.9 * r() ** 2); }
  const set = (M, [x, y, z, k, a]) => M.compose(V(x, y, z), q.setFromEuler(e.set((h2(x, z) - .5) * .9, a, (h2(z, x) - .5) * .9)), s.set(k * (.85 + h2(x, a) * .4), k, k * (.85 + h2(z, a) * .4)));
  big.forEach((g, i) => B[i].length && out.add(instanced(g, stone, B[i], set, 'Boulders'))); small.forEach((g, i) => S[i].length && out.add(instanced(g, stone, S[i], set, 'Stones')));
  // the sea wall along the drop
  { const L = [], g = new THREE.BoxGeometry(1, 1, 1, 2, 2, 2), p = g.attributes.position, v = V(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const l = v.clone().multiplyScalar(2).toArray().map((x) => Math.abs(x) ** 7).reduce((a, b) => a + b) ** (1 / 7); v.multiplyScalar(1 / l); v.multiplyScalar(1 + (vn(v.x * 4 + 5, v.y * 4 + v.z * 5) - .5) * .09); p.setXYZ(i, v.x, v.y, v.z); } g.computeVertexNormals();
    for (const [a, b] of [[935, 1330], [1352, 1545]]) for (let row = 0; row < 3; row++) for (let at = a + row * .23; at < b;) { const w = .38 + h2(at, row) * .5, gone = vn(at / 9, 4) > .80 && row > 0; if (!gone) { const P = place(at + w / 2, 4.95 + (h2(at, 7) - .5) * .06), y = Math.max(P.y - .25, land.heightAt(P.x, P.z)); L.push([P.x, y + .10 + row * .235, P.z, w * 1.04, row === 2 ? .20 : .27, .44 - row * .04, -P.a + (h2(at, 3) - .5) * .09]); } at += w; }
    out.add(instanced(g, stone, L, (M, [x, y, z, w, h, d, a]) => M.compose(V(x, y, z), q.setFromEuler(e.set(0, a, (h2(x, z) - .5) * .05)), s.set(w, h, d)), 'Sea wall')); }
  out.add(lighthouse(land)); return out;
}

function lighthouse(land) {
  const p = place(1341, 13), g = new THREE.Group(), y = land.heightAt(p.x, p.z); g.name = 'Lighthouse'; g.position.set(p.x, y - .4, p.z); g.rotation.y = -p.a + 1.2;
  const add = (geo, mat, x = 0, h = 0, z = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, h, z); m.castShadow = m.receiveShadow = true; g.add(m); return m; }, lathe = (pts, n = 40) => new THREE.LatheGeometry(pts.map(([x, h]) => new THREE.Vector2(x, h)), n);
  const wash = lit(new THREE.MeshStandardMaterial(), { key: 'wash', pars: SURF, surface: '{ vec3 f = nW; Surf r = rockS(vW, nW, distance(vW, uCam)); vec4 n = texture2D(uNoise, vec2(atan(f.z, f.x) * .8, vW.y / 9.)), s = texture2D(uNoise, vec2(atan(f.z, f.x) * 3., vW.y / 40.)); float peel = smoothstep(.60, .66, n.g + smoothstep(18., 13., vW.y) * .06); alb = mix(vec3(.74, .71, .65) * (.88 + .2 * n.r), r.a * 1.6, peel); alb *= mix(vec3(1.), vec3(.72, .60, .48), smoothstep(.55, .8, s.r) * .55); nW = normalize(mix(f, r.n, peel * .8 + .10)); rough = .78; ao = mix(1., r.o, peel); }' });
  const plain = (c, r = .6, m = 0) => lit(new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m }), { key: 'plain' }), stone = rockMat(), iron = plain('#23272b', .5, .6), red = plain('#8e2416', .45), glass = new THREE.MeshStandardMaterial({ color: '#dfeff2', roughness: .05, metalness: 0, transparent: true, opacity: .35 }), dark = plain('#1c2a30', .3);
  add(lathe([[0, 0], [4.1, 0], [4.1, .9], [3.9, 1.05], [0, 1.05]], 28), stone);
  add(lathe([[2.75, 1.0], [2.62, 1.6], [2.38, 4], [2.12, 7.4], [1.92, 11], [1.80, 14.2], [1.84, 14.5], [2.15, 14.8], [2.5, 15.05], [2.5, 15.28], [0, 15.28]]), wash);
  add(lathe([[2.50, 1.62], [2.58, 1.62], [2.50, 2.35], [2.44, 2.35]]), red); add(lathe([[1.93, 11.2], [1.97, 11.2], [1.90, 12.7], [1.86, 12.7]]), red);
  add(new THREE.CylinderGeometry(1.28, 1.34, .75, 24), wash, 0, 15.6); add(new THREE.CylinderGeometry(1.18, 1.18, 1.75, 16, 1, true), glass, 0, 16.85).castShadow = false;
  for (let i = 0; i < 8; i++) { const a = (i / 8) * 6.283; add(new THREE.CylinderGeometry(.035, .035, 1.8, 6), iron, Math.cos(a) * 1.2, 16.85, Math.sin(a) * 1.2); }
  add(lathe([[1.36, 17.72], [1.42, 17.84], [1.2, 18.2], [.75, 18.6], [.25, 18.8], [.16, 19.05], [0, 19.15]], 24), red); add(new THREE.SphereGeometry(.2, 14, 10), iron, 0, 19.3); add(new THREE.CylinderGeometry(.02, .02, 1.3, 5), iron, 0, 20);
  add(new THREE.SphereGeometry(.42, 18, 12), new THREE.MeshBasicMaterial({ color: new THREE.Color(9, 7.4, 4.6) }), 0, 16.85).castShadow = false;
  for (let i = 0; i < 20; i++) { const a = (i / 20) * 6.283; add(new THREE.CylinderGeometry(.022, .022, 1.0, 5), iron, Math.cos(a) * 2.38, 15.78, Math.sin(a) * 2.38); } for (const h of [15.75, 16.25]) add(new THREE.TorusGeometry(2.38, .025, 6, 48).rotateX(Math.PI / 2), iron, 0, h);
  const at = (a, h, w, t, rad) => { const q = new THREE.Group(); q.position.set(Math.cos(a) * rad, h, Math.sin(a) * rad); q.rotation.y = -a + Math.PI / 2; g.add(q); const f = new THREE.Mesh(new THREE.BoxGeometry(w + .24, t + .24, .3), stone), d = new THREE.Mesh(new THREE.BoxGeometry(w, t, .34), dark); f.castShadow = f.receiveShadow = d.receiveShadow = true; q.add(f, d); };
  at(2.6, 2.15, .95, 2.0, 2.58); at(2.6, 6, .5, .85, 2.2); at(4.0, 9.2, .5, .85, 2.0); at(1.0, 9.2, .5, .85, 2.0);
  return g;
}

/** Gulls, riding the wind off the headland (they fly in the shader: nothing to do a frame). */
export function makeGulls() {
  const P = [], I = [], q = (a) => { const o = P.length / 4; P.push(...a.flat()); for (let i = 2; i < a.length; i++) I.push(o, o + i - 1, o + i); }; // (w: how far out along the wing)
  q([[0, 0, .34, 0], [.055, .02, .05, 0], [0, .045, .02, 0], [-.055, .02, .05, 0]]); q([[.055, .02, .05, 0], [.03, .01, -.30, 0], [-.03, .01, -.30, 0], [-.055, .02, .05, 0]]);
  for (const s of [-1, 1]) { q([[.03 * s, .02, .14, 0], [.36 * s, .02, .17, .5], [.36 * s, .02, .0, .5], [.03 * s, .02, -.06, 0]]); q([[.36 * s, .02, .17, .5], [.78 * s, .02, -.04, 1], [.36 * s, .02, .0, .5]]); }
  const g = new THREE.InstancedBufferGeometry(), r = rng(21), n = 26, a = new Float32Array(n * 4), b = new Float32Array(n * 4); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P.length / 4 * 3).map((_, i) => P[Math.floor(i / 3) * 4 + (i % 3)]), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(P.length / 4 * 3).map((_, i) => (i % 3 === 1 ? 1 : 0)), 3)); g.setAttribute('aW', new THREE.BufferAttribute(new Float32Array(P.length / 4).map((_, i) => P[i * 4 + 3]), 1)); g.setIndex(I);
  for (let i = 0; i < n; i++) { const c = place([330, 720, 1130, 1210, 1340][i % 5] + r() * 60, 40 + r() * 70); a.set([c.x, 12 + r() * 26, c.z, 14 + r() * 34], i * 4); b.set([r() * 6.283, (r() < .5 ? -1 : 1) * (7 + r() * 3), r(), .9 + r() * .5], i * 4); }
  g.setAttribute('aC', new THREE.InstancedBufferAttribute(a, 4)); g.setAttribute('aF', new THREE.InstancedBufferAttribute(b, 4)); g.instanceCount = n;
  const m = new THREE.Mesh(g, lit(new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: .8 }), { key: 'gull', vcommon: true, twoSided: true, vpars: 'attribute float aW; attribute vec4 aC, aF; varying float vWg;',
    vertex: '{ vWg = aW; float t = uTime * aF.y / aC.w + aF.x, sg = sign(aF.y), glide = smoothstep(.2, .7, sin(uTime * .5 + aF.x * 3.)); vec3 p = position * aF.w * 1.15; p.y += aW * aW * (sin(uTime * 7. + aF.x * 9.) * .30 * (1. - glide) + .10); float roll = .42 * sg; p.xy = mat2(cos(roll), -sin(roll), sin(roll), cos(roll)) * p.xy; vec3 f = vec3(-sin(t) * sg, 0., cos(t) * sg), s = vec3(f.z, 0., -f.x); transformed = aC.xyz + vec3(cos(t), 0., sin(t)) * aC.w + vec3(0., 3. * sin(uTime * .23 + aF.x * 5.), 0.) + s * p.x + vec3(0., p.y, 0.) + f * p.z; }',
    pars: 'varying float vWg;', surface: 'alb = mix(vec3(.72), vec3(.32, .34, .37), step(0., nW.y) * smoothstep(0., .3, vWg)); alb = mix(alb, vec3(.03), smoothstep(.82, .95, vWg)); thru = alb * .5;' })); m.frustumCulled = false; m.name = 'Gulls'; return m;
}

// ---------- the two tunnels (their own chapters come later; these make the whole loop rideable) ----------
export function makeTunnels() {
  const g = new THREE.Group(); g.name = 'Tunnels';
  const sweep = (f0, f1, rad, step, sides, arc, wob) => { const p = [], n = [], idx = [], r = {}; let k = 0; for (let s = f0 * LINE.total; s <= f1 * LINE.total; s += step, k++) { roadAt(s, r); for (let j = 0; j <= sides; j++) { const a = -arc / 2 + (arc * j) / sides, R = rad + (wob ? (vn(s / 5, j * .9, 2) - .5) * wob : 0), x = Math.sin(a) * R, y = Math.cos(a) * R + 1.4; p.push(r.x - r.hz * x, r.y + y, r.z + r.hx * x); n.push(r.hz * Math.sin(a), -Math.cos(a), -r.hx * Math.sin(a)); } }
    for (let i = 0; i < k - 1; i++) for (let j = 0; j < sides; j++) { const q = i * (sides + 1) + j; idx.push(q, q + 1, q + sides + 1, q + 1, q + sides + 2, q + sides + 1); } const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); o.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); o.setIndex(idx); if (wob) { o.computeVertexNormals(); } return o; };
  const add = (geo, mat, name) => { const m = new THREE.Mesh(geo, mat); m.name = name; m.receiveShadow = true; g.add(m); return m; };
  add(sweep(.231, .314, 4.9, 3, 28, 4.1, 0), new THREE.MeshStandardMaterial({ color: '#cfeef0', roughness: .06, transparent: true, opacity: .10, envMapIntensity: .25, side: THREE.DoubleSide, depthWrite: false }), 'Reef glass').renderOrder = 8;
  { const L = [], r = {}; for (let s = .231 * LINE.total; s < .314 * LINE.total; s += 9) { roadAt(s, r); L.push([r.x, r.y + 1.4, r.z, Math.atan2(r.hx, r.hz)]); } g.add(instanced(new THREE.TorusGeometry(4.95, .13, 6, 30, 4.1).rotateZ(Math.PI / 2 - 2.05), lit(new THREE.MeshStandardMaterial({ color: '#b9c2c4', roughness: .35, metalness: .7 }), { key: 'plain' }), L, (M, [x, y, z, a]) => M.makeRotationY(a).setPosition(x, y, z), 'Reef ribs')); }
  add(sweep(.505, .559, 5.6, 1.6, 26, 4.6, 1.9), lit(new THREE.MeshStandardMaterial({ side: THREE.DoubleSide }), { key: 'tube', twoSided: true, pars: SURF, surface: '{ Surf r = rockS(vW, nW, distance(vW, uCam)); alb = r.a * 1.2; nW = r.n; rough = r.r; ao = r.o; float gl = smoothstep(.62, .8, texture2D(uNoise, (vW.xz + vW.y) / 6.).b); alb += vec3(1.6, .28, .03) * gl * .6; }' }), 'Lava tube');
  return g;
}
