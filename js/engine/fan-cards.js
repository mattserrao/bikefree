// The fans far off: a card of two triangles each, all of them one drawing. [fans cost, 1 Jan 2027] (a review of our own: a spectator 85 m away, 20 pixels tall, was a figure of a thousand
// triangles, and one 430 m away, 4 pixels, of four hundred.) From CARD_M on (js/engine/fans.js) a fan is a small painted outline that turns to the camera, in his own colours, his arms down, half up
// or up with the same wave that runs through the figures, narrower the more he is seen from the side.
//
// The sheet is painted here, once: 4 outlines (trousers, shorts, a skirt, stout) × 4 poses, and it holds shares, not colours: red what is skin, green the top, blue the legs' cloth, nothing
// what is hair, hat or shoes. So one sheet dresses everybody.
//
//   const C = fanCards({ cap, tone, pose, uniforms, key })      C.m (the mesh) · C.pool (for fans.js write) · C.done()          null where there is nothing to draw on (no document)
//   cardColumn(kind, cold, h) → the number a card is told of its fan (aE)
import * as THREE from '../../vendor/three.js';
import { lit } from './lit.js';

/** A cell of the sheet in pixels, what it covers in metres (across; from Y0 up), columns and rows. */
export const CARD = { px: [64, 128], m: [1.1, 2.2], y0: -.06, cols: 4, rows: 4 };

/** Which outline a fan has as a card, whether he wears something on his head, whether his sleeves are long: col + 4 × hat + 8 × long.        pure */
export function cardColumn(kind, cold = 0, h = 1) {
  const col = kind === 5 ? 3 : cold || h < .8 ? 0 : kind === 1 ? 2 : kind === 0 || kind === 3 ? 1 : 0, hat = cold === 2 || kind === 0 || kind === 2 || kind >= 8 ? 1 : 0;
  return col + 4 * hat + (cold ? 8 : 0);
}

/** The arms of each pose: elbow and wrist of the right one (metres; the left is its mirror image). */
const ARMS = [[[.255, 1.12], [.240, .86]], [[.290, 1.15], [.115, 1.26]], [[.315, 1.60], [.300, 1.90]], [[.345, 1.14], [.175, .99]]];      // (hanging; together before the chest; up; on the hips)

function sheet() {
  if (typeof document === 'undefined') return null;
  const [w, h] = CARD.px, c = document.createElement('canvas'); c.width = w * CARD.cols; c.height = h * CARD.rows; const x = c.getContext('2d'); if (!x) return null;
  const R = '#f00', G = '#0f0', B = '#00f', K = '#000';
  for (let col = 0; col < CARD.cols; col++) for (let row = 0; row < CARD.rows; row++) {
    const X = (m) => col * w + (m / CARD.m[0] + .5) * w, Y = (m) => c.height - row * h - ((m - CARD.y0) / CARD.m[1]) * h, sx = w / CARD.m[0], sy = h / CARD.m[1], stout = col === 3, woman = col === 2, fat = stout ? 1.2 : woman ? .9 : 1;
    const oval = (cx, cy, rx, ry, f) => { x.fillStyle = f; x.beginPath(); x.ellipse(X(cx), Y(cy), rx * sx, ry * sy, 0, 0, 6.2832); x.fill(); };
    const limb = (pts, wide, f) => { x.strokeStyle = f; x.lineWidth = wide * sx; x.lineCap = 'round'; x.lineJoin = 'round'; x.beginPath(); pts.forEach(([a, b], i) => (i ? x.lineTo(X(a), Y(b)) : x.moveTo(X(a), Y(b)))); x.stroke(); };
    const shape = (pts, f) => { x.fillStyle = f; x.beginPath(); pts.forEach(([a, b], i) => (i ? x.lineTo(X(a), Y(b)) : x.moveTo(X(a), Y(b)))); x.closePath(); x.fill(); };
    x.save(); x.beginPath(); x.rect(col * w + 1, c.height - (row + 1) * h + 1, w - 2, h - 2); x.clip();
    for (const s of [-1, 1]) {      // legs and shoes
      const lx = .098 * s; oval(lx + .012 * s, .035, .055, .040, K);
      if (col === 1) { limb([[lx, .10], [lx, .50]], .085, R); limb([[lx, .56], [lx * .95, .90]], .15 * fat, B); } else if (woman) limb([[lx, .10], [lx, .62]], .080, R); else limb([[lx, .10], [lx * .95, .90]], .100 * fat, B);
    }
    if (woman) shape([[-.225, .57], [.225, .57], [.150, .93], [-.150, .93]], B); else shape([[-.150 * fat, .80], [.150 * fat, .80], [.140 * fat, .95], [-.140 * fat, .95]], B);
    // the trunk, the neck, the head: hair first, the face over it
    const sh = woman ? .176 : stout ? .200 : .190, wa = woman ? .130 : stout ? .200 : .152; shape([[-wa - .01, .88], [wa + .01, .88], [wa, 1.06], [sh, 1.36], [sh * .8, 1.46], [-sh * .8, 1.46], [-sh, 1.36], [-wa, 1.06]], G); if (stout) oval(0, 1.03, .205, .17, G);
    limb([[0, 1.44], [0, 1.56]], .105, R); if (woman) shape([[-.122, 1.70], [.122, 1.70], [.112, 1.44], [-.112, 1.44]], K); oval(0, 1.668, .116, .126, K); x.save(); x.beginPath(); x.rect(X(-.2), Y(1.715), .4 * sx, .3 * sy); x.clip(); oval(0, 1.655, .104, .116, R); x.restore();      // (hair above the brow, and down a woman's neck)
    for (const s of [-1, 1]) { const [el, wr] = ARMS[row], S = [.198 * s, 1.40], E = [el[0] * s, el[1]], W = [wr[0] * s, wr[1]], M = [(S[0] + E[0]) / 2, (S[1] + E[1]) / 2]; limb([M, E, W], .070 * fat, R); limb([S, M], .100 * fat, G); oval(W[0], W[1], .042, .046, R); }
    x.restore();
  }
  const t = new THREE.CanvasTexture(c); t.premultiplyAlpha = true; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 2; t.name = 'fan cards'; return t;
}

/**
 * tone: GLSL that declares `vec3 skin, hair` from s2 and s3 (the figures' own: fans.js); pose: GLSL of `void cardPose(out float e, out float want, out float hop)`; uniforms: the fans' (uFan, uAns, uBeat).
 */
export function fanCards({ cap = 1600, tone, pose, uniforms = {}, key = '' }) {
  const map = sheet(); if (!map) return null;
  const q = new THREE.PlaneGeometry(1, 1).translate(0, .5, 0), g = new THREE.InstancedBufferGeometry(); g.index = q.index; for (const n of ['position', 'normal', 'uv']) g.setAttribute(n, q.attributes[n]);
  const A = [['aP', 4], ['aQ', 4], ['aC', 4], ['aD', 4], ['aE', 1]].map(([n, w]) => { const b = new THREE.InstancedBufferAttribute(new Float32Array(cap * w), w); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, b); return b; }); g.instanceCount = 0;
  const [mw, mh] = CARD.m, M = lit(new THREE.MeshStandardMaterial({ roughness: .8 }), { key: `fan cards ${key}`, vcommon: true, uniforms: { ...uniforms, uCards: { value: map } },
    vpars: /* glsl */`attribute vec4 aP, aQ, aC, aD; attribute float aE; uniform vec4 uFan; uniform vec2 uAns; uniform float uBeat; varying vec2 vU, vCell; varying vec3 vC1, vC2, vN; varying vec4 vF;\n${pose}`,
    vertex: /* glsl */`{ float e, want, hop; cardPose(e, want, hop); float col = mod(aE, 4.), hat = mod(floor(aE / 4.), 2.), lng = floor(aE / 8.), r3 = fract(aQ.z * 61.3), row = e < .3 ? (r3 < .40 ? 0. : r3 < .58 ? 3. : 1.) : e < .8 ? 1. : 2.;
      float face = aQ.x + want * .42; vec2 tc = uCam.xz - aP.xz; tc /= max(length(tc), 1e-3); float fr = sin(face) * tc.x + cos(face) * tc.y, wide = mix(.60, 1., abs(fr)) * mix(1., abs(aQ.w), .8), flip = fract(aQ.z * 91.7) < .5 ? -1. : 1.;
      vec3 rt = vec3(tc.y, 0., -tc.x); transformed = aP.xyz + rt * position.x * ${mw.toFixed(2)} * wide * aP.w + vec3(0., (position.y * ${mh.toFixed(2)} + ${CARD.y0.toFixed(2)}) * aP.w + hop, 0.);
      vCell = vec2(.5 + (uv.x - .5) * flip, uv.y); vU = (vec2(col, row) + vCell) / vec2(${CARD.cols}., ${CARD.rows}.); vC1 = aC.rgb; vC2 = aD.rgb; vF = vec4(aQ.z, hat, lng, step(fr, -.2)); vN = normalize(vec3(tc.x, 0., tc.y) * .75 + uSunDir * .30 + vec3(0., .15, 0.) + rt * position.x * 1.5); }`,
    pars: 'uniform sampler2D uCards; varying vec2 vU, vCell; varying vec3 vC1, vC2, vN; varying vec4 vF;',
    surface: /* glsl */`{ vec4 t = texture2D(uCards, vU); if (t.a < .5) discard; vec3 wg = t.rgb / t.a; float rest = clamp(1. - wg.r - wg.g - wg.b, 0., 1.), s = vF.x, s2 = fract(s * 13.7), s3 = fract(s * 41.3);
      ${tone}
      vec2 m = vec2((vCell.x - .5) * ${mw.toFixed(2)}, vCell.y * ${mh.toFixed(2)} + ${CARD.y0.toFixed(2)}); float head = step(length((m - vec2(0., 1.655)) / vec2(.135, .150)), 1.);
      vec3 bare = head > .5 ? (vF.w > .5 ? hair : skin) : (vF.z > .5 ? vC1 : skin), hatC = mix(mix(vC1, vec3(.80, .74, .60), step(.5, s2)), vec3(.05, .16, .55), step(.86, s3));
      vec3 other = m.y < .12 ? mix(vec3(.75, .74, .71), vec3(.05), step(.6, s3)) : (vF.y > .5 && m.y > 1.675 ? hatC : hair);
      alb = (wg.r * bare + wg.g * vC1 + wg.b * vC2 + rest * other); thru = wg.r * vec3(.10, .02, .012); ao = mix(.45, 1., smoothstep(0., .9, m.y)); rough = .8; nW = normalize(vN); }` });
  const m = new THREE.Mesh(g, M); m.name = 'Spectators far'; m.frustumCulled = false; m.receiveShadow = true; m.castShadow = false; m.visible = false;
  const pool = { g, m, A, cap, n: 0, cast: false };
  return { m, pool, map, done() { g.instanceCount = pool.n; m.visible = pool.n > 0; for (const a of A) { a.clearUpdateRanges(); a.addUpdateRange(0, pool.n * a.itemSize); a.needsUpdate = pool.n > 0; } }, dispose() { g.dispose(); M.dispose(); map.dispose(); } };
}
