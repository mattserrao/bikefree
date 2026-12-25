// Signs on roofs and house fronts that come on one after another ahead of the rider, block by block, and stay on for the rest of the ride. [madrid treatment, 24 Dec 2026]
// (owner's choice for the Gran Vía: "Lights up the street": invented names only)
//
//   scene "signWave": { "leadM": 120 (how far ahead of the rider they come on), "fromM": 0 (none before the rider is here), "off": .16 (how much of a dark sign shows),
//                       "items": [{ "atM" or "lat", "lon", "side", "lat_" (m from the road's middle, with atM), "y" (its foot, m over the road there; with lat, lon: over the sea), "w", "h" (m), "text", "look": "letters" | "board" | "blade", "color", "color2",
//                                   "face": "back" (looks at a rider who comes) | "road" (looks across the road) | degrees (compass, the way it looks), "onM": its own metre, "both": true (a second face behind it) }] }
//
// letters: open neon letters on a dark frame, as on a roof · board: letters on a dark field inside a border of running bulbs, a theatre's · blade: the same upright, a letter to a line
// All of them in one draw: one canvas for the words, one quad a face. A sign flickers for half a second as it comes on.
//   const W = new SignWave(parent, cfg, { frameAt, toLocal, where: (camera) => metres along the ride | null, dusk: { value } | null, low })      W.tick(dt, camera) · W.dispose()
import * as THREE from '../../../../vendor/three.js';

const PX = 2048;
/** How bright a sign is t seconds after it came on: it catches, fails, catches.        pure */
export function flicker(t) { if (t <= 0) return 0; if (t > .62) return 1; const k = t / .62; return k < .16 ? .8 : k < .3 ? .08 : k < .46 ? .95 : k < .56 ? .25 : .6 + .4 * k; }
/** When each sign comes on: the farthest metre reached so far, less its own place → seconds since; the ride's own order. jump: a rider set down past it finds it on.        pure */
export function lit(on, reached, lead = 120, from = 0) { return reached >= from && reached + lead >= on; }
/** Rows of a sheet: each sign's place in it, as wide as its shape asks → [[x, y, w, h], …] in pixels, and the height used        pure */
export function pack(sizes, width = PX, gap = 8) {
  const order = sizes.map((s, i) => [...s, i]).sort((a, b) => b[1] - a[1]), out = []; let x = gap, y = gap, row = 0; for (const [w, h, i] of order) { if (x + w + gap > width) { x = gap; y += row + gap; row = 0; } out[i] = [x, y, w, h]; x += w + gap; row = Math.max(row, h); } return { at: out, high: y + row + gap };
}
const PXM = 26;      // (pixels to a metre of sign, at the most)
function drawSign(c, q, [x, y, w, h]) {      // red: the letters · green: the second colour · blue: the bulbs · alpha: what is there at all (frame, field)
  c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); c.translate(x, y); const F = '"Arial Black","Helvetica Neue",Impact,Arial,sans-serif', S = '"Georgia","Times New Roman",serif', look = q.look || 'letters', field = look !== 'letters', m = field ? Math.max(5, Math.min(w, h) * .12) : 2;
  if (field) { c.fillStyle = 'rgba(0,0,0,1)'; c.fillRect(0, 0, w, h); }
  else { c.strokeStyle = 'rgba(0,0,0,.92)'; c.lineWidth = Math.max(1.5, h * .022); c.beginPath(); for (const v of [.12, .5, .88]) { c.moveTo(0, h * v); c.lineTo(w, h * v); } const n = Math.max(2, Math.round(w / h * 1.6)); for (let i = 0; i <= n; i++) { c.moveTo(w * i / n, 0); c.lineTo(w * i / n, h); } c.stroke(); }
  c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round'; const font = q.serif ? S : F;
  const word = (t, X, Y, wide, high) => { let z = high; do c.font = `${q.serif ? 'italic 700' : '900'} ${z}px ${font}`; while (c.measureText(t).width > wide && (z -= 1) > 6); if (!field) { c.strokeStyle = 'rgba(0,0,0,1)'; c.lineWidth = z * .16; c.strokeText(t, X, Y); } c.fillStyle = 'rgb(255,0,0)'; c.fillText(t, X, Y); if (q.line) { c.strokeStyle = 'rgb(0,255,0)'; c.lineWidth = z * .05; c.strokeText(t, X, Y); } };
  if (look === 'blade') { const L = [...q.text], n = L.length, st = (h - m * 2.4) / n; L.forEach((ch, i) => word(ch, w / 2, m * 1.2 + st * (i + .54), w - m * 2.6, Math.min(st * .96, w * .8))); }
  else if (q.sub) { word(q.text, w / 2, h * .41, w - m * 3, h * .50); c.font = `700 ${h * .17}px ${F}`; c.fillStyle = 'rgb(0,255,0)'; c.fillText(q.sub, w / 2, h * .78, w - m * 3); }
  else word(q.text, w / 2, h * .53, w - m * (field ? 3 : 1), h * (field ? .66 : .86));
  if (field) { const r = m * .27, P = 2 * (w + h - 2 * m), n = Math.round(P / (m * .95) / 3) * 3; c.fillStyle = 'rgb(0,0,255)'; for (let i = 0; i < n; i++) { let d = P * i / n, X, Y; const a = w - m, b = h - m; if (d < a) [X, Y] = [m / 2 + d, m / 2]; else if ((d -= a) < b) [X, Y] = [w - m / 2, m / 2 + d]; else if ((d -= b) < a) [X, Y] = [w - m / 2 - d, h - m / 2]; else [X, Y] = [m / 2, h - m / 2 - (d - a)]; c.fillStyle = `rgb(0,0,${[255, 215, 175][i % 3]})`; c.beginPath(); c.arc(X, Y, r, 0, 7); c.fill(); } }
  c.restore();
}

export class SignWave {
  constructor(parent, cfg, { frameAt, toLocal, where, dusk = null, low = false }) {
    this.cfg = cfg; this.where = where; this.far = -1; const items = cfg.items || [], k = low ? .5 : 1, W = PX * k, sizes = items.map((q) => { const s = Math.min(PXM, 900 / q.w, 480 / q.h) * k; return [Math.ceil(q.w * s), Math.ceil(q.h * s)]; }), P = pack(sizes, W); let H = 256; while (H < P.high) H *= 2;
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const c = cv.getContext('2d'); items.forEach((q, i) => drawSign(c, q, P.at[i])); this.tex = new THREE.CanvasTexture(cv); this.tex.premultiplyAlpha = false; this.tex.generateMipmaps = true; this.tex.minFilter = THREE.LinearMipmapLinearFilter; this.tex.anisotropy = 4;
    const p = [], uv = [], c1 = [], c2 = [], id = [], I = [], col = new THREE.Color(); this.on = [];
    items.forEach((q, i) => {
      let x, y, z, a; if (q.lat != null && q.lon != null) { const o = toLocal(q.lat, q.lon); x = o.x; z = o.z; y = q.y; a = (typeof q.face === 'number' ? q.face : 0) * Math.PI / 180; a = Math.atan2(Math.sin(a), Math.cos(a)); this.on.push(q.onM ?? 0); }
      else { const f = frameAt(q.atM), s = q.side === 'left' ? -1 : 1, l = (q.lat_ ?? 10) * s; x = f.x - f.fz * l; z = f.z + f.fx * l; y = f.y + q.y; const n = q.face === 'road' ? [f.fz * s, -f.fx * s] : typeof q.face === 'number' ? [Math.sin(q.face * Math.PI / 180), -Math.cos(q.face * Math.PI / 180)] : [-f.fx, -f.fz]; a = Math.atan2(n[0], -n[1]); this.on.push(q.onM ?? q.atM); }
      const [X, Y, w, h] = P.at[i], n = [Math.sin(a), -Math.cos(a)], r = [-n[1], n[0]]; col.set(q.color || '#ff5a3c'); const A = [col.r, col.g, col.b]; col.set(q.color2 || '#ffd27a'); const B = [col.r, col.g, col.b];
      for (const s of q.both ? [1, -1] : [1]) {      // (r: to the right of one who looks at it is its text's end)
        const b = p.length / 3, off = s * (q.look === 'letters' || !q.look ? .02 : .16); for (const [u, v] of [[-.5, 0], [.5, 0], [.5, 1], [-.5, 1]]) { p.push(x - r[0] * u * s * -q.w + n[0] * off, y + v * q.h, z - r[1] * u * s * -q.w + n[1] * off); uv.push((X + (.5 - u) * w) / W, 1 - (Y + (1 - v) * h) / H); c1.push(...A); c2.push(...B); id.push(i); } I.push(b, b + 2, b + 1, b, b + 3, b + 2); }
    });
    const n = this.n = items.length, g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('aA', new THREE.Float32BufferAttribute(c1, 3)); g.setAttribute('aB', new THREE.Float32BufferAttribute(c2, 3)); g.setAttribute('aOn', this.attr = new THREE.BufferAttribute(new Float32Array(id.length), 1)); this.attr.setUsage(THREE.DynamicDrawUsage); g.setIndex(I); this.id = id; this.since = new Float32Array(n).fill(-1);
    this.u = { uM: { value: this.tex }, uT: { value: 0 }, uOff: { value: cfg.off ?? .16 }, uDusk: dusk || { value: 1 } };
    this.material = new THREE.ShaderMaterial({ uniforms: this.u, side: THREE.DoubleSide, transparent: false, alphaToCoverage: false,
      vertexShader: `#include <common>
        #include <logdepthbuf_pars_vertex>
        attribute vec3 aA, aB; attribute float aOn; varying vec2 vU; varying vec3 vA, vB; varying float vOn;
        void main() { vU = uv; vA = aA; vB = aB; vOn = aOn; gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.);
          #include <logdepthbuf_vertex>
        }`,
      fragmentShader: `#include <common>
        #include <logdepthbuf_pars_fragment>
        uniform sampler2D uM; uniform float uT, uOff, uDusk; varying vec2 vU; varying vec3 vA, vB; varying float vOn;
        void main() {
          #include <logdepthbuf_fragment>
          vec4 t = texture2D(uM, vU); if (t.a < .42) discard;
          float bulb = smoothstep(.45, .6, t.b), ph = floor((1. - clamp(t.b, 0., 1.)) / .157 + .5) / 3., run = .35 + .9 * smoothstep(.2, 0., abs(fract(uT * .9 - ph) - .5) - .22), k = mix(uOff, 1., vOn);
          vec3 c = vec3(.018, .017, .02) * (.4 + uDusk); c += vA * t.r * (mix(.5, 2.1, vOn) * k) + vec3(1.) * t.r * t.r * .30 * vOn; c += vB * t.g * mix(.4, 1.7, vOn) * k; c += vec3(1., .80, .48) * bulb * mix(.28, 1.9 * run, vOn) * mix(.7, 1., vOn);
          gl_FragColor = vec4(gl_FrontFacing ? c : vec3(.02), 1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }` });
    this.mesh = new THREE.Mesh(g, this.material); this.mesh.name = 'Sign wave'; this.mesh.castShadow = this.mesh.receiveShadow = false; this.mesh.userData.bake = false; g.computeBoundingSphere(); parent.add(this.mesh);
  }
  tick(dt, camera) {
    this.u.uT.value = (this.u.uT.value + Math.min(.1, dt || 0)) % 600; const s = camera && this.where ? this.where(camera.position || camera) : null; if (s == null) return; const jump = !(Math.abs(s - (this.was ?? -1e9)) < 60); this.was = s; if (s > this.far) this.far = s;
    let ch = false; for (let i = 0; i < this.n; i++) { if (this.since[i] < 0) { if (!lit(this.on[i], this.far, this.cfg.leadM ?? 120, this.cfg.fromM ?? 0)) continue; this.since[i] = jump ? 9 : 1e-3; ch = true; } else if (this.since[i] < 1) { this.since[i] += Math.min(.1, dt || 0); ch = true; } }
    if (ch) { const a = this.attr.array; for (let v = 0; v < a.length; v++) a[v] = flicker(this.since[this.id[v]]); this.attr.needsUpdate = true; }
  }
  dispose() { this.mesh.removeFromParent(); this.mesh.geometry.dispose(); this.material.dispose(); this.tex.dispose(); }
}
