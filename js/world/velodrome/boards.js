// The velodrome's boards and what stands on them: the glossy planks with their lines and lettering, which mirror the lamps, the two great screens and the barriers' boards; the
// barriers and their adverts; the bridge's timber sides; the tunnel under it. [velodrome treatment, 26 Dec 2026]
import * as THREE from '../../../vendor/three.js';
import { indoor } from '../../engine/indoor.js';
import { trackAt, surfaceAt, bankAt, TRACK, LAP_M, FINISH_S, BRIDGE_S } from '../../velodrome/track.js';
import { barrierH, LOWER, UPPER, TUNNEL, underBridge } from '../../velodrome/ring.js';
import { Build, SPONSORS, AD_GLSL, canvas, words, picture, FONT } from './build.js';

const W = TRACK.width / 2;
/** The lamps' grid under the roof, which the boards mirror by reckoning (no second picture): every dx × dz metres, len × wide, at height y. */
export const LAMPS = { dx: 14, dz: 18, len: 6.4, wide: .62, y: 18.6 };

// ---------- the boards ----------
function trackGeometry() {
  const n = Math.round(LAP_M), across = 6, P = [], U = [], H = [], I = [], p = {};
  for (let i = 0; i <= n; i++) { const s = (i / n) * LAP_M, t = trackAt(s), hx = t.hx, hz = t.hz; for (let j = 0; j <= across; j++) { const d = (j / across) * 2 * W - W; surfaceAt(s, d, p); P.push(p.x, p.y, p.z); U.push(d, s); H.push(hx, hz, t.bank * t.turn); } }
  for (let i = 0; i < n; i++) for (let j = 0; j < across; j++) { const a = i * (across + 1) + j, b = a + across + 1; I.push(a, a + 1, b, a + 1, b + 1, b); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('aHead', new THREE.Float32BufferAttribute(H, 3)); g.setIndex(I); g.computeVertexNormals(); g.computeBoundingSphere(); return g;
}
/** The lettering on the boards: rows of one sheet (white on clear). */
function lettering() {
  const [c, x] = canvas(1024, 768); x.clearRect(0, 0, 1024, 768); words(x, 'FINISH', 512, 128, 960, 210, '#fff', 900); words(x, 'BIKEFREE', 512, 384, 960, 200, '#fff', 900); words(x, '200', 512, 640, 700, 220, '#fff', 900); return picture(c);
}
/** screens: [{ x, y, z (middle), nx, nz (faces), w, h, map }] — what the boards mirror of them; ads: the barriers' sheet */
export const LAMP_GLSL = /* glsl */`
      /** The light of the rows of lamps along a mirrored ray, softened by the varnish (soft: metres at the roof). */
      float lampRow(vec3 p, vec3 r, vec2 soft){ if (r.y < .012) return 0.; float t = (${LAMPS.y.toFixed(1)} - p.y) / r.y; vec2 q = p.xz + r.xz * t; vec2 g = vec2(${LAMPS.dx.toFixed(1)}, ${LAMPS.dz.toFixed(1)}), c = abs(fract(q / g) - .5) * g, h = vec2(${(LAMPS.len / 2).toFixed(2)}, ${(LAMPS.wide / 2).toFixed(2)}); vec2 k = soft * t + .06, a = smoothstep(h + k, max(h - k, vec2(-.2) * h), c) * min(vec2(1.), h * 1.6 / k); return a.x * a.y * step(abs(q.x), 206.) * step(abs(q.y), 78.) * smoothstep(260., 90., t); }`;
/** What the boards mirror of the last picture (the broadcast picture only): its colours at half size and at a quarter, how far each spot of it was, and where the camera stood. */
/** You in the varnish (the broadcast picture only): a picture of the riders taken from under the boards (velodrome-world.js _reflect), and the camera that took it. */
export const SELF = { uSelf: { value: null }, uSelfVP: { value: new THREE.Matrix4() }, uSelfOn: { value: 0 } };
export const MIRROR = { uPrev: { value: null }, uPrevSoft: { value: null }, uPrevZ: { value: null }, uPrevVP: { value: new THREE.Matrix4() }, uPrevOn: { value: 0 } };
const SELF_GLSL = /* glsl */`uniform sampler2D uSelf; uniform mat4 uSelfVP; uniform float uSelfOn;
      /** Sharp at the tyre, softer the higher the thing it mirrors. rgb is already times the share a. */
      vec4 self(vec3 p, vec3 r, float j){ if (uSelfOn < .5) return vec4(0.); vec4 c = uSelfVP * vec4(p, 1.); if (c.w < .2) return vec4(0.); vec2 u = c.xy / c.w * .5 + .5; if (any(lessThan(u, vec2(0.))) || any(greaterThan(u, vec2(1.)))) return vec4(0.); float h = distance(p, uHallRider) * max(r.y, 0.) / max(length(r.xz), .08); u.x += j * .0035 * min(h, 1.6); return textureLod(uSelf, u, clamp(h * 1.15, 0., 2.6)) * smoothstep(9., 5., distance(p, uHallRider)); }`;
export const MIRROR_GLSL = /* glsl */`uniform sampler2D uPrev, uPrevSoft, uPrevZ; uniform mat4 uPrevVP; uniform float uPrevOn;
      /** Along the mirrored ray through the last picture: rgb, and how sure (0: nothing of it in view). */
      vec4 mirror(vec3 p, vec3 n, vec3 r){ if (uPrevOn < .5) return vec4(0.); vec3 o = p + n * .03; float t = .14, last = 0., got = 0.; vec2 at = vec2(0.);
        for (int i = 0; i < 26; i++) { vec4 c = uPrevVP * vec4(o + r * t, 1.); if (c.w < .3) break; vec2 u = c.xy / c.w * .5 + .5; if (any(lessThan(u, vec2(.002))) || any(greaterThan(u, vec2(.998)))) break; float z = textureLod(uPrevZ, u, 0.).g, d = c.w - z;
          if (d > .012 * z * .2 + .01 && d < (t - last) * 1.5 + .22) { float a = last, b = t; for (int k = 0; k < 5; k++) { float m = (a + b) * .5; c = uPrevVP * vec4(o + r * m, 1.); u = c.xy / c.w * .5 + .5; if (c.w - textureLod(uPrevZ, u, 0.).g > .01) b = m; else a = m; } at = u; t = b; got = 1.; break; }
          last = t; t = t * 1.27 + .05; }
        if (got < .5) return vec4(0.); vec2 e = smoothstep(vec2(0.), vec2(.10, .06), at) * smoothstep(vec2(1.), vec2(.90, .97), at); vec3 c = mix(textureLod(uPrev, at, 0.).rgb, textureLod(uPrevSoft, at, 0.).rgb, smoothstep(1.5, 14., t)); return vec4(min(c, vec3(5.)), e.x * e.y * smoothstep(110., 60., t)); }`;
export function boards({ screens, ads, low, tv = false }) {
  const S = screens.map((q) => q), sheet = lettering(), u = { uWords: { value: sheet }, uScr: { value: S[0].map }, uScrA: { value: S.map((q) => new THREE.Vector4(q.x, q.y, q.z, q.w / 2)) }, uScrB: { value: S.map((q) => new THREE.Vector4(q.nx, q.nz, q.h / 2, 0)) }, uAds: ads.uniform, uLampOn: { value: 1 } };
  if (tv) Object.assign(u, MIRROR, SELF);
  const m = indoor(new THREE.MeshStandardMaterial({ roughness: .4 }), { key: `boards${low ? '-low' : tv ? '-tv' : ''}`, uniforms: u, vpars: 'attribute vec3 aHead; varying vec2 vT; varying vec3 vHead;', vertex: 'vT = uv; vHead = aHead;',
    pars: /* glsl */`varying vec2 vT; varying vec3 vHead; uniform sampler2D uWords, uScr, uAds; uniform vec4 uScrA[2], uScrB[2]; uniform float uLampOn;
      float bar(float d, float c, float w, float f){ return clamp((w * .5 - abs(d - c)) / f + .5, 0., 1.) * min(1., w / f + .25); }
${LAMP_GLSL}
${AD_GLSL}
${tv ? MIRROR_GLSL + SELF_GLSL : ''}`,
    surface: /* glsl */`
      float d = vT.x, s = vT.y, fd = fwidth(d) + 1e-4, fs = min(fwidth(s), 6.) + 1e-4, far = distance(vW, cameraPosition);
      // planks of nine centimetres, each of its own tone; the gaps between them fade out before they could shimmer
      float pk = floor((d + 3.5) / .0875), board = floor(s / 4.2 + hw21(vec2(pk, 7.)) * 9.), tone = (hw21(vec2(pk, board)) - .5) * smoothstep(.16, .03, fd) + (vn2(vec2(d * 2.2, s * .05)) - .5) * .35;
      float grain = (vn2(vec2(d * 160., s * 3.1)) - .5) * smoothstep(.02, .004, fd) + (vn2(vec2(d * 46., s * .8)) - .5) * .5 * smoothstep(.05, .01, fd);
      float gap = bar(mod(d + 3.5, .0875), 0., .005, fd) + bar(mod(d + 3.5, .0875), .0875, .005, fd), end = bar(fract(s / 4.2 + hw21(vec2(pk, 7.)) * 9.) * 4.2, .006, .008, fs) * smoothstep(.05, .02, fd);
      alb = vec3(.470, .270, .125) * (1. + .15 * tone + .13 * grain); alb *= 1. - .42 * clamp(gap * smoothstep(.06, .012, fd) + end, 0., 1.);
      // the paint: the blue bands at both edges, the measuring line, the red line, the blue stayers' line
      float e = ${W.toFixed(2)} - abs(d), wear = .93 + .07 * vn2(vec2(d * 9., s * 2.)); vec3 blue = vec3(.045, .27, .60);
      alb = mix(alb, blue * wear, bar(e, .25, .5, fd)); alb = mix(alb, vec3(.012), bar(e, .75, .06, fd)); alb = mix(alb, vec3(.62, .018, .022), bar(d, 0., .055, fd));
      // the finish: a white field with its black line, a chequered band before and after it
      float q = s - ${FINISH_S.toFixed(3)}, in1 = clamp((e - .5) / fd + .5, 0., 1.); alb = mix(alb, vec3(.80), bar(q, 0., .76, fs) * in1); alb = mix(alb, vec3(.012), bar(q, 0., .07, fs) * in1);
      { float r = abs(q) - 1.25, k = clamp((.55 - abs(r)) / fs + .5, 0., 1.) * in1, ck = mod(floor(d / .55) + floor(q / .55), 2.); alb = mix(alb, mix(vec3(.02), vec3(.78), mix(ck, .5, smoothstep(.12, .5, fs))), k); }
      // words lie for the rider to read, drawn out along the way
      { float a = 0.; vec2 o; o = vec2(d / 5.4 + .5, (s - ${(FINISH_S - 13).toFixed(2)}) / 7.5); if (all(greaterThan(o, vec2(0.))) && all(lessThan(o, vec2(1.)))) a = textureGrad(uWords, vec2(o.x, .667 + o.y * .333), dFdx(vT) * vec2(.185, .044), dFdy(vT) * vec2(.185, .044)).a;
        float w0 = mod(s - ${(FINISH_S + 58).toFixed(1)}, ${(LAP_M / 4).toFixed(3)}); o = vec2(d / 5.2 + .5, w0 / 8.); if (all(greaterThan(o, vec2(0.))) && all(lessThan(o, vec2(1.)))) a = max(a, .72 * textureGrad(uWords, vec2(o.x, .333 + o.y * .333), dFdx(vT) * vec2(.19, .042), dFdy(vT) * vec2(.19, .042)).a);
        alb = mix(alb, vec3(.80, .79, .76), a * .9 * wear); }
      // rubber laid down along the lines most ridden
      alb *= 1. - .10 * exp(-pow((d - .1) / .55, 2.)) * (.6 + .4 * vn2(vec2(d * 6., s * .2)));
      rough = .40 + .05 * grain; wash = .55;
      // the varnish: what lies along the mirrored ray, stronger the flatter you look
      { vec3 V = normalize(vW - cameraPosition); vec3 n = normalize(nW + vec3(0., 0., 0.) + (vec3(vHead.y, 0., -vHead.x) * (hw21(vec2(pk, 3.)) - .5) * .010 * smoothstep(.12, .02, fd))); vec3 R = reflect(V, n); float F = .07 + .68 * pow(1. - clamp(dot(-V, n), 0., 1.), 3.4), tun = inTunnel(vW); vec3 M = vec3(0.);
        vec2 soft = vec2(.10, .035); float hx = abs(vHead.x); soft = mix(soft.yx, soft.xy, hx * hx) * (1. + .25 * grain);
        M += vec3(1., .90, .76) * lampRow(vW, R, soft) * uHouse * (1. - tun) * 5.2 * uLampOn;
        for (int i = 0; i < 2; i++) { vec4 A = uScrA[i], B = uScrB[i]; float dn = dot(R.xz, B.xy); if (dn < -.01) { float t = dot(A.xz - vW.xz, B.xy) / dn; vec3 h = vW + R * t; vec2 k = vec2(dot(h.xz - A.xz, vec2(B.y, -B.x)) / A.w, (h.y - A.y) / B.z); float b = clamp(t * .006, .12, .5), m = smoothstep(1. + b, 1. - b, abs(k.x)) * smoothstep(1. + b * 1.6, 1. - b * 1.6, abs(k.y)); if (m > 0. && t > 0.) M += textureLod(uScr, clamp(k, -1., 1.) * .5 + .5, 6.0).rgb * m * 1.1 * (1. - tun); } }
        // the barriers' boards and the tunnel's lines of light, seen across the way
        vec3 spill = vec3(0.); vec2 hd = normalize(vHead.xy), rt = vec2(-hd.y, hd.x); float ra = dot(R.xz, rt), side = ra > 0. ? 1. : -1., t = (${(W + .06).toFixed(2)} * side - d) / (abs(ra) < 1e-3 ? 1e-3 * side : ra), hy = R.y * t; 
        ${low ? '' : `if (tun < .5) { float up = smoothstep(1.02, .86, hy) * smoothstep(.0, .06, hy); if (up > 0.) { float a = (s + dot(R.xz, hd) * t) / 6.4, id = floor(a), rs = side > 0. ? 1. : 0., u = rs > .5 ? 1. - fract(a) : fract(a); vec3 w = adNow(id, rs, uHallT); M += textureLod(uAds, vec2(u, 1. - ((u < w.z ? w.y : w.x) + .5) / 12.), 4.5).rgb * up * .8; } }
        // the light of the boards beside the track on the wood at their foot
        { float rs = d > 0. ? 1. : 0., a = s / 6.4, id = floor(a); vec3 w = adNow(id, rs, uHallT); vec3 c = textureLod(uAds, vec2(.5, 1. - (mix(w.x, w.y, step(.5, w.z)) + .5) / 12.), 9.).rgb, c2 = textureLod(uAds, vec2(.5, 1. - (adNow(id + (fract(a) > .5 ? 1. : -1.), rs, uHallT).x + .5) / 12.), 9.).rgb; spill = mix(c, c2, abs(fract(a) - .5)) * exp(-e * 1.35) * .62; }`}
        if (tun > 0.) { float r = R.y > .01 ? t : 0.; float y = R.y * t, on = smoothstep(.42, .10, abs(y - ${(TUNNEL.top - 1.0).toFixed(2)})); M += TUN_C() * on * tun * 5.; }
        ${tv ? 'vec4 mir = mirror(vW, n, R); M = mix(M, mir.rgb, mir.a * (1. - .88 * tun) * smoothstep(.7, 1.7, distance(vW, uHallRider))); { vec4 me = self(vW, R, hw21(vec2(pk, 5.)) - .5); M = M * (1. - me.a) + me.rgb * 2.4; F = mix(F, F * 1.2 + .14, me.a); alb *= 1. - .46 * me.a; }' : ''}
        glow = M * F + spill * alb; }` });
  const mesh = new THREE.Mesh(trackGeometry(), m); mesh.name = 'velodrome-track'; mesh.receiveShadow = true; mesh.matrixAutoUpdate = false; return { mesh, uniforms: u,
    /** After each picture: what the next one's boards mirror. pic: js/engine/post.js Picture. */
    seen(pic, cam) { if (!tv) return; const ok = !this.still && !pic.noAO && pic.d; MIRROR.uPrevOn.value = ok ? 1 : 0; if (!ok) return; MIRROR.uPrev.value = pic.d[0].texture; MIRROR.uPrevSoft.value = pic.u[1].texture; MIRROR.uPrevZ.value = pic.a[0].texture; MIRROR.uPrevVP.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); },
    dispose() { sheet.dispose(); MIRROR.uPrevOn.value = 0; SELF.uSelfOn.value = 0; SELF.uSelf.value = null; MIRROR.uPrev.value = MIRROR.uPrevSoft.value = MIRROR.uPrevZ.value = null; } };
}

// ---------- the barriers ----------
/** The adverts' sheet: eleven invented sponsors and your team, one row each (redrawn when the team is known). */
export function adSheet() {
  const [c, x] = canvas(1024, 1920), tex = picture(c), H = 160;
  const row = (i, [name, bg, ink, dash]) => { const y = i * H; x.fillStyle = bg; x.fillRect(0, y, 1024, H); x.fillStyle = dash; x.fillRect(0, y + H - 16, 1024, 16); x.beginPath(); x.arc(74, y + 72, 34, 0, 7); x.fill(); x.fillStyle = bg; x.beginPath(); x.arc(74, y + 72, 17, 0, 7); x.fill(); words(x, name, 560, y + 76, 850, 112, ink, 900); };
  const draw = (team) => { SPONSORS.forEach((s, i) => row(i, s)); row(11, [String(team?.name || 'BIKEFREE').toUpperCase().slice(0, 22), team?.a || '#ff7a1a', '#ffffff', team?.b || '#1f2a44']); tex.needsUpdate = true; };
  draw(null); return { tex, uniform: { value: tex }, draw, dispose() { tex.dispose(); } };
}
const TH = .09;   // (a barrier's thickness)
export function barriers(ads) {
  const P = [], N = [], U = [], I = [], n = Math.round(LAP_M), p = {}, q = {};
  // each side: the face to the riders (kind 0: adverts), the top rail (1) and the outside (2)
  for (const side of [-1, 1]) for (const kind of [0, 1, 2]) for (let i = 0; i <= n; i++) {
    const s = (i / n) * LAP_M, t = trackAt(s), h = barrierH(side, s), rx = -t.hz * side, rz = t.hx * side; surfaceAt(s, side * (W + .04), p); surfaceAt(s, side * (W + .04), q); const o = P.length / 3, d0 = kind === 2 ? TH : 0, ox = rx * d0, oz = rz * d0;
    if (kind === 1) { P.push(p.x - rx * .02, p.y + h, p.z - rz * .02, p.x + rx * (TH + .02), p.y + h, p.z + rz * (TH + .02)); N.push(0, 1, 0, 0, 1, 0); }
    else { P.push(p.x + ox, p.y - (kind === 2 ? .5 : .02), p.z + oz, p.x + ox, p.y + h, p.z + oz); const k = kind === 2 ? 1 : -1; N.push(rx * k, 0, rz * k, rx * k, 0, rz * k); }
    U.push(s, 0, h, kind * 2 + (side > 0 ? 1 : 0), s, 1, h, kind * 2 + (side > 0 ? 1 : 0));
    if (i < n) { const flip = (side > 0) !== (kind === 0); if (kind === 1 ? side > 0 : flip) I.push(o, o + 2, o + 1, o + 1, o + 2, o + 3); else I.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('aU', new THREE.Float32BufferAttribute(U, 4)); g.setIndex(I); g.computeBoundingSphere();
  const m = indoor(new THREE.MeshStandardMaterial({ roughness: .42, side: THREE.DoubleSide }), { key: 'barriers', uniforms: { uAds: ads.uniform }, vpars: 'attribute vec4 aU; varying vec4 vU;', vertex: 'vU = aU;', twoSided: true, pars: `varying vec4 vU; uniform sampler2D uAds;\n${AD_GLSL}`,
    surface: /* glsl */`float kind = floor(vU.w * .5 + .01), right = vU.w - kind * 2.; rough = .38; wash = .5;
      if (kind < .5) { float L = 6.4 * 1.0, x = vU.x / L, id = floor(x), u = right > .5 ? 1. - fract(x) : fract(x), lo = .07; vec3 now = adNow(id, right, uHallT); float r = u < now.z * 1.02 - .01 ? now.y : now.x, edge = smoothstep(.03, .0, abs(u - now.z)) * step(.01, now.z) * step(now.z, .99);
        vec2 gx = vec2(dFdx(vU.x), dFdy(vU.x)) / L, gy = vec2(dFdx(vU.y), dFdy(vU.y)) / 12.; vec3 a = textureGrad(uAds, vec2(u, 1. - (r + 1. - clamp((vU.y - lo) / (1. - lo - .08), .004, .996)) / 12.), vec2(gx.x, gy.x), vec2(gx.y, gy.y)).rgb;
        float fy = fwidth(vU.y) + 1e-4; a = mix(a, vec3(.03), clamp((lo - vU.y) / fy + .5, 0., 1.)); a = mix(a, vec3(.03), clamp((vU.y - .925) / fy + .5, 0., 1.)); a *= 1. - .5 * clamp((.03 - min(fract(x), 1. - fract(x)) * L) / (fwidth(vU.x) + 1e-4) + .5, 0., 1.) * smoothstep(.6, .1, fwidth(vU.x)); { vec2 q = vec2(vU.x, vU.y * vU.z) / .022, f = fract(q) - .5; float w = max(fwidth(q.x), fwidth(q.y)); a *= mix(1., 1.45 * smoothstep(.60, .22, length(f)), smoothstep(.6, .2, w)); } alb = a * .30; glow = a * (.62 + .10 * uGala) * mix(.72, 1., uHouse) + vec3(1., .9, .7) * edge * .5; rough = .30; }
      else if (kind < 1.5) { alb = vec3(.10, .11, .13); rough = .3; } else { alb = mix(vec3(.30, .17, .085), vec3(.24, .135, .066), step(.5, fract(vU.x / 1.2))); rough = .7; }` });
  const mesh = new THREE.Mesh(g, m); mesh.name = 'velodrome-barriers'; mesh.receiveShadow = true; mesh.castShadow = true; mesh.matrixAutoUpdate = false; return mesh;
}

// ---------- the bridge and the tunnel ----------
const at = (A, a, d, y) => [A.x * a + A.rx * d, y, A.z * a + A.rz * d];
/** The bridge's and the banking's timber sides, the slab under the bridge, the tunnel and the fans' floor over it. B: solid; G: what gives light. */
export function bridge(B, team = null) {
  const wood = '#6d4a2c', dark = '#46311f', pale = '#ab8152', T = TUNNEL, p = {}, q = {};
  // the sides from the boards' edge to the floor: posts and slats, open where the lower straight goes through
  for (const side of [-1, 1]) for (let s = 0; s < LAP_M; s += 1.5) {
    const e = Math.min(LAP_M, s + 1.5); surfaceAt(s, side * (W + .13), p); surfaceAt(e, side * (W + .13), q); if (Math.max(p.y, q.y) < .12 || underBridge((p.x + q.x) / 2, (p.z + q.z) / 2, .1)) continue;
    const k = Math.round(s / 1.5), a = [p.x, -.05, p.z], b = [q.x, -.05, q.z], c = [q.x, q.y - .02, q.z], d = [p.x, p.y - .02, p.z]; if (side < 0) B.quad(a, b, c, d, k % 2 ? '#8a6238' : '#7d5832'); else B.quad(b, a, d, c, k % 2 ? '#8a6238' : '#7d5832');
    if (k % 3 === 0 && p.y > .7) { const t = trackAt(s), rx = -t.hz * side * .1, rz = t.hx * side * .1; B.beam([p.x + rx, 0, p.z + rz], [p.x + rx, p.y - .05, p.z + rz], .22, .22, dark); }
    if (Math.min(p.y, q.y) > .5) { const t = trackAt(s), rx = -t.hz * side * .06, rz = t.hx * side * .06; B.beam([p.x + rx, p.y - .22, p.z + rz], [q.x + rx, q.y - .22, q.z + rz], .05, .07, '#ffb35c', 1.8); }
  }
  // the slab: from the tunnel's ceiling up to the fans' floor, a little wider than the way under it
  const w = T.halfW + .38, L = T.halfM; B.quad(at(LOWER, -L, w, T.top), at(LOWER, L, w, T.top), at(LOWER, L, -w, T.top), at(LOWER, -L, -w, T.top), '#5a5148'); B.quad(at(LOWER, -L, -T.halfW, T.ceiling), at(LOWER, L, -T.halfW, T.ceiling), at(LOWER, L, T.halfW, T.ceiling), at(LOWER, -L, T.halfW, T.ceiling), '#b39c7e');
  for (const d of [-1, 1]) {
    const f = T.halfW * d, o = w * d, face = (a, b, c, e, col, g) => (d < 0 ? B.quad(a, b, c, e, col, g) : B.quad(b, a, e, c, col, g));
    face(at(LOWER, -L, f, 0), at(LOWER, L, f, 0), at(LOWER, L, f, T.ceiling), at(LOWER, -L, f, T.ceiling), '#c2ab8c'); face(at(LOWER, L, o, 0), at(LOWER, -L, o, 0), at(LOWER, -L, o, T.top), at(LOWER, L, o, T.top), wood);
    for (const e of [-1, 1]) B.beam(at(LOWER, e * (L + .02), (f + o) / 2, 0), at(LOWER, e * (L + .02), (f + o) / 2, T.top), .5, .5, pale);
    // the lines of light: one long tube each side, so nothing pulses as you ride by
    B.beam(at(LOWER, -L + .4, f - d * .16, T.ceiling - .28), at(LOWER, L - .4, f - d * .16, T.ceiling - .28), .12, .12, '#ffc27a', 5); B.beam(at(LOWER, -L + .4, f - d * .05, 1.32), at(LOWER, L - .4, f - d * .05, 1.32), .05, .05, '#ff9a4a', 2.6);
  }
  for (const e of [-1, 1]) B.beam(at(LOWER, e * (L + .16), -w, T.top - .56), at(LOWER, e * (L + .16), w, T.top - .56), .2, 1.24, '#23262d');
  // over the crest of the bridge: three hoops of bent timber, each with a thread of light, the lap's high point
  for (const [a, h] of [[-4.2, 5.1], [0, 5.9], [4.2, 5.1]]) { const w2 = W + .62, y0 = TRACK.bridgeH - .4, N = 18, q = (k, r = 1) => { const t = Math.PI * k / N; return at(UPPER, a, Math.cos(t) * w2 * r, y0 + .4 + Math.sin(t) ** .72 * h * r); }; for (let k = 0; k < N; k++) { B.beam(q(k), q(k + 1), .34, .42, '#c49a66', .02); B.beam(q(k, .955), q(k + 1, .955), .09, .07, '#ffc27a', 3.2); } }
  // the gate at each mouth: two pylons with a line of light, a lintel under the lit board
  for (const e of [-1, 1]) for (const d of [-1, 1]) { const m = (k, y) => at(LOWER, e * (L + .35), d * (w + k), y); B.beam(m(.38, 0), m(.38, 7.7), .72, .72, '#8d6439'); for (const k of [.02, .74]) for (const f of [-1, 1]) B.beam([m(k, .3)[0] + LOWER.x * f * .38, .3, m(k, .3)[2] + LOWER.z * f * .38], [m(k, .3)[0] + LOWER.x * f * .38, 7.5, m(k, .3)[2] + LOWER.z * f * .38], .07, .07, '#ffb35c', 3.4); B.beam(m(.38, 7.7), m(.38, 7.95), .95, .95, '#ffcf90', 1.6); }
  // frames of glued timber, close and even
  for (let a = -L + .9; a < L; a += 3.3) { for (const d of [-1, 1]) { B.beam(at(LOWER, a, d * (T.halfW - .1), 0), at(LOWER, a, d * (T.halfW - .1), T.ceiling - .6), .24, .2, pale); B.beam(at(LOWER, a, d * (T.halfW - .1), T.ceiling - .75), at(LOWER, a, d * (T.halfW - 1.1), T.ceiling - .1), .24, .24, pale); } B.beam(at(LOWER, a, -T.halfW + .9, T.ceiling - .12), at(LOWER, a, T.halfW - .9, T.ceiling - .12), .24, .24, pale); }
  // rails round the fans' floor
  for (const d of [-1, 1]) for (let a = -L; a < L; a += 1.5) { const u = at(LOWER, a, d * w, 0), v = at(LOWER, a + 1.5, d * w, 0), near = (x, z) => Math.abs(x * UPPER.rx + z * UPPER.rz) < W + .5; if (near(u[0], u[2]) || near(v[0], v[2])) continue; u[1] = v[1] = T.top + 1.05; B.beam(u, v, .07, .07, '#c9ccd2'); u[1] = v[1] = T.top + .55; B.beam(u, v, .03, .9, d < 0 ? '#c8452c' : '#2a4fa0', .08); }
}
/** The bridge's two lit boards over the tunnel's mouths: the lap's clock towards who comes, the arena's name behind. → { mesh, draw(text) } */
export function portal() {
  const [c, x] = canvas(1024, 160), tex = picture(c), T = TUNNEL, w = T.halfW + .5, g = new THREE.BufferGeometry(), P = [], U = [], I = [];
  for (const e of [-1, 1]) { const o = P.length / 3, y0 = T.top - 1.18, y1 = T.top + .06, a = e * (T.halfM + .3), l = at(LOWER, a, e * w, y0), r = at(LOWER, a, -e * w, y0); P.push(...(e < 0 ? l : l), ...(e < 0 ? r : r)); P.push(r[0], y1, r[2], l[0], y1, l[2]); U.push(0, 0, 1, 0, 1, 1, 0, 1); I.push(o, o + 1, o + 2, o, o + 2, o + 3); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: tex })); m.name = 'velodrome-portal'; m.matrixAutoUpdate = false; let last = null;
  const draw = (left, right, hot) => { const k = `${left}|${right}|${hot}`; if (k === last) return; last = k; x.fillStyle = hot ? '#3a1a04' : '#070b14'; x.fillRect(0, 0, 1024, 160); x.fillStyle = hot ? '#ffcf3a' : '#ff7a1a'; x.fillRect(0, 0, 1024, 8); x.fillRect(0, 152, 1024, 8); words(x, left, 300, 84, 540, 116, '#fff'); words(x, right, 800, 84, 400, 92, hot ? '#ffcf3a' : '#9fd8ff'); tex.needsUpdate = true; };
  draw('BIKEFREE', 'VELODROME', false); return { mesh: m, draw, dispose() { tex.dispose(); } };
}
export { FONT, bankAt, BRIDGE_S, Build };
