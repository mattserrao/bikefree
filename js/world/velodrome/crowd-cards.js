// The fans beyond some 26 m as flat cards: two triangles each, photographed once at the start from the very figure that stands there nearer by (crowd.js), in the same shader and the
// same poses, so whoever comes near keeps his clothes, his hair and what he is doing. The photographs hold no colours: one sheet says how much of each spot is top, trousers, skin and
// hair, the other which way it faces, so the hall lights a card as it lights the figure. [velodrome broadcast, 28 Dec 2026]
//
//   ROWS                         the poses: [up 0–1 (sitting to standing), e 0–1 (arms in the air), clap, one arm, beat −1–1]
//   fanSheets(renderer, geo, pose, { px })   → { who, way, dispose() }     pose: crowd.js's GLSL of a figure's movement
//   CARD_V                       GLSL: which photograph a person needs now (after crowd.js's own functions)
import * as THREE from '../../../vendor/three.js';

export const ROWS = [[0, 0, 0, 0, 0], [0, 0, 1, 0, -1], [0, 0, 1, 0, 0], [0, 0, 1, 0, 1], [.2, 0, 0, 0, 0], [.4, 0, 0, 0, 0], [.6, 0, 0, 0, 0], [.8, 0, 0, 0, 0], [1, 0, 0, 0, 0], [1, 0, 1, 0, -1], [1, 0, 1, 0, 0], [1, 0, 1, 0, 1],
  [1, .25, 0, 0, 0], [1, .5, 0, 0, 0], [1, .75, 0, 0, 0], [1, 1, 0, 0, -1], [1, 1, 0, 0, 0], [1, 1, 0, 0, 1], [1, 1, 0, 1, -1], [1, 1, 0, 1, 0], [1, 1, 0, 1, 1]];
/** The middle of a photograph lies so far (m) before the seat: between who sits and who stands. */
export const MID = .16;
export const HEADS = 3, ANGLES = 8, CELL = { w: 1.44, h: 2.4 }, COLS = 24, CELLS = ROWS.length * HEADS * ANGLES, LINES = Math.ceil(CELLS / COLS);

export function fanSheets(renderer, geo, pose, { px = [72, 120] } = {}) {
  const [cw, ch] = px, W = COLS * cw, H = LINES * ch, o = { depthBuffer: true, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter };
  const targets = [0, 1].map(() => new THREE.WebGLRenderTarget(W, H, o)), u = { uA: { value: new THREE.Vector4() }, uB: { value: new THREE.Vector3() }, uSheet: { value: 0 } };
  const mat = new THREE.ShaderMaterial({ uniforms: u, side: THREE.DoubleSide, blending: THREE.NoBlending,
    vertexShader: `uniform vec4 uA; uniform vec3 uB; attribute vec2 aPart; varying float vPart; varying vec3 vN;\n${pose}
      void main(){ vec3 p = position, n = normal; fanPose(p, n, aPart.y, uA.z, uA.w, uA.x, uA.y, uB.x, uB.x, 0., .5, uB.y > 1.5, uB.y > .5 && uB.y < 1.5); p.z -= ${MID.toFixed(2)}; vPart = aPart.x; vN = n; gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.); }`,
    fragmentShader: `uniform float uSheet; varying float vPart; varying vec3 vN; void main(){ vec3 n = normalize(vN); if (uSheet > .5) { gl_FragColor = vec4(n * .5 + .5, 1.); return; }   // (a sleeve of its own colour: half top, half skin — which one, the card decides)
      gl_FragColor = vPart < .5 ? vec4(1., 0., 0., 1.) : vPart < 1.5 ? vec4(0., 1., 0., 1.) : vPart < 2.5 ? vec4(0., 0., 1., 1.) : vPart < 3.5 ? vec4(0., 0., 0., 1.) : vPart > 4.5 ? vec4(.5, 0., .5, 1.) : vec4(.12, .35, 0., 1.); }` });   // (what is neither top, trousers nor skin is hair)
  const S = new THREE.Scene(), cam = new THREE.OrthographicCamera(-CELL.w / 2, CELL.w / 2, CELL.h, 0, .1, 100), m = new THREE.Mesh(geo, mat); m.frustumCulled = false; S.add(m);
  const r = renderer, was = { t: r.getRenderTarget(), a: r.autoClear, c: r.getClearColor(new THREE.Color()), k: r.getClearAlpha(), s: r.getScissorTest() }; r.setClearColor(0, 0); r.autoClear = false;
  targets.forEach((t, k) => { u.uSheet.value = k; t.texture.generateMipmaps = false; r.setRenderTarget(t); r.setScissorTest(false); r.setViewport(0, 0, W, H); r.clear(); r.setScissorTest(true);
    let c = 0; for (let h = 0; h < HEADS; h++) for (const q of ROWS) for (let a = 0; a < ANGLES; a++, c++) { u.uA.value.set(q[0], q[1], q[2], q[3]); u.uB.value.set(q[4], h, 0); const th = a / ANGLES * Math.PI * 2; cam.position.set(Math.sin(th) * 20, 0, Math.cos(th) * 20); cam.lookAt(0, 0, 0);
      if (c === CELLS - 1) t.texture.generateMipmaps = true; const x = (c % COLS) * cw, y = Math.floor(c / COLS) * ch; r.setRenderTarget(t); r.setViewport(x, y, cw, ch); r.setScissor(x, y, cw, ch); r.render(S, cam); } });
  r.setScissorTest(was.s); r.autoClear = was.a; r.setClearColor(was.c, was.k); r.setRenderTarget(was.t); const z = r.getSize(new THREE.Vector2()); r.setViewport(0, 0, z.x, z.y); mat.dispose();
  return { who: targets[0].texture, way: targets[1].texture, bytes: W * H * 8 * 4 / 3, dispose() { targets.forEach((t) => t.dispose()); } };
}
/** One card: its two lower corners, its two upper ones (x −1..1, y 0..1). */
export function cardGeometry() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; }
export const CARD_V = /* glsl */`flat varying vec4 vCell; flat varying float vYaw, vMix; varying vec2 vOn;
  void card(inout vec3 p, inout vec3 n){ float s = aWho.x, far = distance(aAt.xyz, uCrAt) * (.90 + .20 * fract(s * 17.3)); if (far < uCrBand.x || far >= uCrBand.y) { p = aAt.xyz; return; }
    // two photographs, the one melting into the other: the pose before and the pose after; for who keeps still, the two sides he shows as you ride by
    Fan f = fanNow(); float quick = .5 + .5 * sin(f.t * 6.), full = f.one > .1 ? 18. : 15., A, B, k = 0.;
    if (f.e > .999) { float x = (f.beat * .5 + .5) * 2.; A = full + min(1., floor(x)); B = A + 1.; k = x - (A - full); } else if (f.e > .001) { float x = f.e * 4., i = floor(x); A = i < .5 ? 8. : 11. + i; B = i > 2.5 ? full + 1. : 12. + i; k = x - i; }
    else if (f.up > .001 && f.up < .999) { float x = f.up * 5., i = floor(x); A = i < .5 ? 0. : 3. + i; B = 4. + i; k = x - i; } else { A = B = f.up > .5 ? 8. : 0.; if (f.clap > .5) { float x = quick * 2., i = min(1., floor(x)); A += 1. + i; B = A + 1.; k = x - i; } }
    vec2 fw = vec2(sin(aAt.w), cos(aAt.w)), at = aAt.xz + fw * (${MID.toFixed(2)} - .30 * aWho.z) * aWho.y, to = normalize(cameraPosition.xz - at + 1e-5); float th = (atan(to.x, to.y) - aAt.w) / ${(Math.PI * 2 / ANGLES).toFixed(6)}, a = floor(th + .5), a2 = a, head = f.cap ? 2. : f.lng ? 1. : 0.;
    if (A == B) { a = floor(th); a2 = a + 1.; k = smoothstep(.36, .64, th - a); } a = mod(a, ${ANGLES}.); a2 = mod(a2, ${ANGLES}.);
    vec2 c = (head * ${ROWS.length}. + vec2(A, B)) * ${ANGLES}. + vec2(a, a2); vCell = vec4(mod(c.x, ${COLS}.), floor(c.x / ${COLS}.), mod(c.y, ${COLS}.), floor(c.y / ${COLS}.)); vMix = k; vYaw = aAt.w;
    float w = f.e > .001 ? .98 : .62, h = f.e > .001 ? .98 : f.up > .001 ? .80 : .64; vOn = vec2(p.x * w * .5 + .5, p.y * h); vLoc = vec3(0., vOn.y * ${CELL.h} + .43 * (1. - f.up), 0.);
    float y = vOn.y * ${CELL.h} * aWho.y, hop = max(0., f.beat) * .07 * f.e * f.hop, sway = .022 * sin(f.t * 1.1) * max(0., y - .8) * (1. + f.e); vec3 right = vec3(to.y, 0., -to.x);
    p = vec3(at.x, aAt.y, at.y) + right * (p.x * w * ${(CELL.w / 2).toFixed(2)} * aWho.y + sway) + vec3(0., y + hop, 0.); n = vec3(to.x, .3, to.y); }`;
export const CARD_F = /* glsl */`{ vec2 g = vec2(${COLS}., ${LINES}.), sz = vec2(textureSize(uWho, 0)), dx = dFdx(vOn) / g * sz, dy = dFdy(vOn) / g * sz; float lod = clamp(.5 * log2(max(max(dot(dx, dx), dot(dy, dy)), 1e-8)) - .35, 0., 3.); vec2 hp = exp2(ceil(lod)) * .5 / sz; vec2 uv = clamp((vCell.xy + vOn) / g, vCell.xy / g + hp, (vCell.xy + 1.) / g - hp), uv2 = clamp((vCell.zw + vOn) / g, vCell.zw / g + hp, (vCell.zw + 1.) / g - hp);
    bool two = vMix > .02; vec4 q = textureLod(uWho, uv, lod); if (two) q = mix(q, textureLod(uWho, uv2, lod), vMix); diffuseColor.a = q.a; if (q.a < .08) discard; vec3 k = q.rgb / q.a; { float fore = 2. * min(k.r, k.b) * smoothstep(.7, 1., (k.r + k.b)); float bare = step(.55, fract(vWho * 61.3)); k.r += fore * .5 * (1. - 2. * bare); k.b -= fore * .5 * (1. - 2. * bare); } vec3 top = cloth(vTop, vWho, vLoc.y, (vOn.x - .5) * 7., smoothstep(-.1, .4, cos(vYaw) * normalize(cameraPosition - vW).z + sin(vYaw) * normalize(cameraPosition - vW).x), fwidth(vLoc.y)); alb = k.r * top + k.g * vLegs + k.b * vSkin + max(0., 1. - k.r - k.g - k.b) * vHair; alb *= mix(.40, 1., smoothstep(.35, 1.15, vLoc.y));
    vec3 w = textureLod(uWay, uv, lod).rgb; if (two) w = mix(w, textureLod(uWay, uv2, lod).rgb, vMix); w = w / q.a * 2. - 1.; float c = cos(vYaw), s = sin(vYaw); nW = normalize(vec3(w.x * c + w.z * s, w.y, -w.x * s + w.z * c) + 1e-4); rough = .85; wash = .60; house = .62; }`;
