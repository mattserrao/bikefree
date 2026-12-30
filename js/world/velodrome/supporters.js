// What the fans hold up beside you, large enough to be read from the boards: cardboard signs in the front rows and great flags waved over them. One drawing. Not on Light. [fidelity budget, second round, 30 Dec 2026]
//
//   new Supporters(group, seats(), U)      seats: crowd.js; U: the crowd's own uniforms, so that a sign goes up when its fan does      .mesh · dispose()
//   planSupporters(P) → [{ x, y, z, yaw, cell, flag, seed }]        pure
// Fans hold a sign at the chest and lift it over their heads as you come by; a flag never rests, and swings wider the nearer you are.
import * as THREE from '../../../vendor/three.js';
import { indoor } from '../../engine/indoor.js';

export const SIGNS = ['GO! GO! GO!', 'FASTER!', 'NEARLY THERE', 'SMILE!', 'BIG LEGS', 'MY HERO', 'ONE MORE LAP', 'FREE HUGS', 'WE LOVE BIKES', 'PEDAL!', 'LOOKING GOOD', 'HELLO MUM', 'WHAT A RIDE', 'DON’T STOP', 'TURBO!', 'BRAVO!'];
const FLAGS = [['v', '#1f56b0', '#f4f1ea', '#d8382e'], ['h', '#ff7a1a', '#f4f1ea', '#1f2a44'], ['x', '#d8382e', '#f4f1ea'], ['v', '#1fa38f', '#f4f1ea', '#f2b024'], ['c', '#16181c', '#f4f1ea'], ['o', '#ff7a1a', '#f4f1ea'], ['h', '#f2cf3a', '#1f56b0', '#f2cf3a'], ['v', '#8a45c9', '#f4f1ea', '#1fa38f']];
const PAPER = ['#f6f0dd', '#ffe27a', '#f6f0dd', '#ffffff', '#ffb9a0', '#d9f0e6'], INK = ['#d8242a', '#14181f', '#1d4fb0', '#0f7a5c', '#c2307a'], COLS = 4, ROWS = 6, hash = (a, b = 0) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };

/** Who holds what: a sign for one in some eleven of the four front rows, a great flag every fourteen metres or so from the rows behind them. No two within arm's reach. */
export function planSupporters(P) {
  const out = []; P.forEach((p, i) => { if (p.zone === 'gate' || p.sector > 200) return; const h = hash(i, 3.1), flag = p.row >= 2 && p.row <= 7 && h > .975, sign = p.row <= 3 && h < .09; if (!flag && !sign) return;
    if (out.some((q) => Math.abs(q.y - p.y) < 3 && Math.hypot(q.x - p.x, q.z - p.z) < (flag && q.flag ? 9 : flag || q.flag ? 1.6 : 1.9))) return;
    out.push({ x: p.x, y: p.y, z: p.z, yaw: p.yaw, cell: flag ? 16 + (out.filter((q) => q.flag).length * 3) % 8 : (out.filter((q) => !q.flag).length * 7) % 16, flag: flag ? 1 : 0, seed: hash(i, 5.3) }); });
  return out;
}

function sheet() {
  const c = document.createElement('canvas'), W = c.width = 1024, H = c.height = 960, x = c.getContext('2d'), w = W / COLS, h = H / ROWS;
  for (let i = 0; i < COLS * ROWS; i++) {
    x.save(); x.translate((i % COLS) * w, Math.floor(i / COLS) * h); x.beginPath(); x.rect(0, 0, w, h); x.clip();
    if (i < 16) {
      x.fillStyle = PAPER[i % PAPER.length]; x.fillRect(0, 0, w, h); x.globalAlpha = .06; for (let k = 0; k < 9; k++) { x.fillStyle = '#000'; x.fillRect(0, hash(k, i) * h, w, 2 + hash(i, k) * 7); } x.globalAlpha = 1; const ink = INK[Math.floor(hash(i, 2) * INK.length)];
      const L = SIGNS[i].split(' '), rows = L.length > 1 ? [L.slice(0, Math.ceil(L.length / 2)).join(' '), L.slice(Math.ceil(L.length / 2)).join(' ')] : L; x.fillStyle = ink; x.textAlign = 'center'; x.textBaseline = 'middle'; x.translate(w / 2, h / 2 + 4); x.rotate((hash(i, 4) - .5) * .07);
      let px = rows.length > 1 ? 72 : 96; const font = (n) => { x.font = `900 ${n}px "Arial Rounded MT Bold", "Comic Sans MS", system-ui, sans-serif`; }; font(px); while (px > 20 && Math.max(...rows.map((t) => x.measureText(t).width)) > w - 30) font(--px); rows.forEach((t, k) => x.fillText(t, 0, (k - (rows.length - 1) / 2) * px * .98)); x.lineWidth = 6; x.strokeStyle = ink; x.globalAlpha = .8; x.strokeRect(-w / 2 + 9, -h / 2 + 5, w - 18, h - 18);
    } else {
      const [kind, ...K] = FLAGS[i - 16]; K.forEach((k, j) => { x.fillStyle = k; if (kind === 'v') x.fillRect(j * w / K.length, 0, w / K.length + 1, h); else if (kind === 'h') x.fillRect(0, j * h / K.length, w, h / K.length + 1); });
      if (kind === 'x') { x.fillStyle = K[0]; x.fillRect(0, 0, w, h); x.fillStyle = K[1]; x.fillRect(w * .30, 0, w * .13, h); x.fillRect(0, h * .40, w, h * .20); } if (kind === 'c') for (let a = 0; a < 8; a++) for (let b = 0; b < 5; b++) { x.fillStyle = K[(a + b) % 2]; x.fillRect(a * w / 8, b * h / 5, w / 8 + 1, h / 5 + 1); }
      if (kind === 'o') { x.fillStyle = K[0]; x.fillRect(0, 0, w, h); x.strokeStyle = K[1]; x.lineWidth = 15; for (const s of [-1, 1]) { x.beginPath(); x.arc(w / 2 + s * 46, h / 2, 33, 0, 6.3); x.stroke(); } }
    }
    x.restore();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

const MOVE = /* glsl */`uniform float uCrT, uCrReach, uCrWin; uniform vec3 uCrRoar, uCrEye; attribute vec4 aAt; attribute vec3 aWhat; varying vec2 vU; varying vec2 vKind;
  void hold(inout vec3 p, inout vec3 n){ float s = aWhat.z, flag = aWhat.y, pole = step(9., uv.x), d = distance(aAt.xz, uCrEye.xz), D = (36. + 14. * s) * max(uCrReach, .2), up = max(smoothstep(0., .5, clamp((D - d) / min(2.2 * uCrWin, D * .8), 0., 1.)), step(s, mix(uCrRoar.x, uCrRoar.y, smoothstep(0., 2.4, uCrRoar.z)))), t = uCrT * (.85 + .3 * s) + s * 41.;
    if (flag < .5) { if (pole > .5) { p = aAt.xyz; return; } p.xy *= vec2(.98, .60); p.y += mix(1.02, 1.98, up) + .06 * max(0., sin(t * 5.1)) * up; p.z += mix(.50, .36, up); p.x += .05 * sin(t * 2.3) * up; float a = .10 * sin(t * 2.3) * up; p.xy = vec2(p.x - a * (p.y - 1.9), p.y + a * p.x); }
    else { float k = uv.x > 9. ? 0. : uv.x, w = sin(k * 5.6 - t * 5.2) * k * .20 + sin(k * 9. - t * 7.1 + p.y * 2.) * k * .06; if (pole > .5) p = vec3(p.x * .035, (p.y + .5) * 2.75, p.z * .035); else { n = normalize(vec3(-.9 * cos(k * 5.6 - t * 5.2) * k, .12, 1.)); p = vec3(k * 1.95, 1.45 + (p.y + .5) * 1.28 - .10 * k * k, w); }
      float sw = sin(t * 1.55) * mix(.30, .72, up), dip = .16 * sin(t * 3.1); p.xy = vec2(p.x * cos(sw) - p.y * sin(sw), p.x * sin(sw) + p.y * cos(sw)); p.z += dip * p.y * .4; p += vec3(0., mix(.95, 1.45, up), .30); }
    float c = cos(aAt.w), q = sin(aAt.w); p = vec3(p.x * c + p.z * q, p.y, -p.x * q + p.z * c) + aAt.xyz; n = vec3(n.x * c + n.z * q, n.y, -n.x * q + n.z * c); }`;

export class Supporters {
  constructor(group, P, U) {
    const L = this.plan = planSupporters(P), pl = new THREE.PlaneGeometry(1, 1, 12, 3), bx = new THREE.BoxGeometry(1, 1, 1), g = this.geo = new THREE.InstancedBufferGeometry(), n0 = pl.attributes.position.count, cat = (k) => [...pl.attributes[k].array, ...(k === 'uv' ? new Array(bx.attributes.uv.array.length).fill(10) : bx.attributes[k].array)];
    for (const [k, w] of [['position', 3], ['normal', 3], ['uv', 2]]) g.setAttribute(k, new THREE.Float32BufferAttribute(cat(k), w)); g.setIndex([...pl.index.array, ...[...bx.index.array].map((i) => i + n0)]); pl.dispose(); bx.dispose();
    g.setAttribute('aAt', new THREE.InstancedBufferAttribute(new Float32Array(L.flatMap((p) => [p.x, p.y, p.z, p.yaw])), 4)); g.setAttribute('aWhat', new THREE.InstancedBufferAttribute(new Float32Array(L.flatMap((p) => [p.cell, p.flag, p.seed])), 3)); g.instanceCount = L.length;
    this.tex = sheet(); this.mat = indoor(new THREE.MeshStandardMaterial({ roughness: .9, side: THREE.DoubleSide }), { key: 'supporters', uniforms: { ...U, uHeld: { value: this.tex } }, vpars: MOVE, vnormal: 'vec3 hcP = position; hold(hcP, objectNormal);', vertex: `transformed = hcP; vU = uv.x > 9. ? vec2(-1.) : (vec2(mod(aWhat.x, ${COLS}.), ${ROWS - 1}. - floor(aWhat.x / ${COLS}. + .001)) + .012 + .976 * uv) / vec2(${COLS}., ${ROWS}.); vKind = vec2(aWhat.y, uv.x);`,
      pars: 'uniform sampler2D uHeld; varying vec2 vU, vKind;', twoSided: true, surface: 'if (vU.x < 0.) alb = vec3(.46, .36, .22); else { alb = texture2D(uHeld, vU).rgb * .86; if (vKind.x < .5 && !gl_FrontFacing) alb = vec3(.36, .27, .17); } rough = .92; wash = .55; house = .72;' });
    const m = this.mesh = new THREE.Mesh(g, this.mat); m.name = 'velodrome-supporters'; m.frustumCulled = false; m.matrixAutoUpdate = false; group.add(m);
  }
  dispose() { this.geo.dispose(); this.mat.dispose(); this.tex.dispose(); }
}
