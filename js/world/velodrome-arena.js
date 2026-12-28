// [1.5.0] The velodrome's arena kit (owner's plan, claude/velodrome2-plan-2026-12-14.md): the big screen over the
// infield, the lap board and its bell at the finish line, the track's markings (the 200 m line, the pursuit lines, a
// mark every 50 m), the pacer lights along the barriers, the power trail on the boards, the flags under the roof, your
// team on the banners, the FTP test's spotlight and the crowd's roar. The app says what to show (js/app/velodrome-ui.js
// through world.setArena / setDress); this draws it. Built by js/world/velodrome-world.js.
// [velodrome treatment, 26 Dec 2026] In the new engine's light (js/engine/indoor.js): two great screens at the ends of the straights and the clock over the crossing share one
// picture; the pacer lights run along the barriers' top rail; the flags are one drawing; beams of light, phone lights and confetti for the show (js/velodrome/show.js). The hall
// itself: js/world/velodrome/.
import * as THREE from '../../vendor/three.js';
import { indoor } from '../engine/indoor.js';
import { trackAt, surfaceAt, TRACK, LAP_M, FINISH_S } from '../velodrome/track.js';
import { barrierH, ringAt, RING, RING_M, standBase, LOWER, LOOP_X } from '../velodrome/ring.js';
import { SCREENS, SIDE } from './velodrome/hall.js';
import { Build, buildMaterial } from './velodrome/build.js';
import { FLASH } from '../velodrome/show.js';
import { rig, HEADS, AIM } from './velodrome/rig.js';

export const ARENA_KIT = {
  screen: { w: 12, h: 6, y: 23.4, every: 6 },   // the clock over the crossing: its size (m), height, redrawn every 6 frames (the great screens: velodrome/hall.js SCREENS)
  pacer: { blockM: 14, highM: .10 },              // the pacer lights: the lit block's length (m), how high the strip under the barrier's top rail is
  trail: { lane: .45, width: .16 },                // the power trail: right of the line (m), its width
  marks: { everyM: 50 },
};

const canvas = (w, h) => { const c = (typeof document !== 'undefined' ? document.createElement('canvas') : new OffscreenCanvas(w, h)); c.width = w; c.height = h; return c; };

/** The big screens: a great one square to each straight at its end, and four faces over the crossing; one canvas, drawn from the app's board(). */
export function bigScreen({ live = null } = {}) {
  const S = ARENA_KIT.screen, cv = canvas(1024, 512), tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  // (live: the cameras' picture under the figures, made of lamps you can tell apart when near)
  const face = live ? new THREE.ShaderMaterial({ uniforms: { uLive: { value: live }, uText: { value: tex } }, vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'varying vec2 vU; uniform sampler2D uLive, uText; void main(){ vec4 t = texture2D(uText, vU); vec3 c = texture2D(uLive, vU).rgb; c = c * c * (.55 + .6 * c); vec3 k = mix(c * 1.5, t.rgb / max(t.a, 1e-3), t.a); vec2 q = vU * vec2(448., 224.), f = fract(q) - .5; float w = max(fwidth(q.x), fwidth(q.y)); k *= mix(1., 1.35 * smoothstep(.62, .25, length(f)), smoothstep(.55, .18, w)); gl_FragColor = vec4(k * 1.25, 1.); }' }) : new THREE.MeshBasicMaterial({ map: tex }), g = new THREE.Group(), B = new Build(); g.name = 'velodrome-big-screen';
  face.color?.setScalar(1.15);
  const P = [], U = [], I = [], sheet = (x, y, z, nx, nz, w, h) => { const k = P.length / 3, rx = nz, rz = -nx; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { P.push(x + rx * a * w / 2, y + b * h / 2, z + rz * a * w / 2); U.push((a + 1) / 2, (b + 1) / 2); } I.push(k, k + 1, k + 2, k, k + 2, k + 3); };
  for (const q of SCREENS) {
    const yaw = Math.atan2(q.nx, q.nz); sheet(q.x + q.nx * .32, q.y, q.z + q.nz * .32, q.nx, q.nz, q.w, q.h); B.box(q.x, q.y, q.z, q.w + .9, q.h + .9, .5, yaw, '#14171d');
    for (const e of [-1, 1]) { B.box(q.x + q.nx * .3, q.y + e * (q.h / 2 + .3), q.z + q.nz * .3, q.w + .9, .14, .1, yaw, '#ffb066', 1.6); const x = q.x + q.nz * e * q.w * .42, z = q.z - q.nx * e * q.w * .42; B.beam([x, q.y + q.h / 2, z], [x, 30, z], .16, .16, '#3a3f49'); }
  }
  { const y = S.y; for (const [nx, nz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const off = nx ? S.w / 2 : S.w * .275; sheet(nx * (off + .04), y, nz * (off + .04), nx, nz, nx ? S.w * .55 : S.w, S.h); } B.box(0, y, 0, S.w, S.h + .3, S.w * .55, 0, '#14171d'); for (const e of [-1, 1]) { B.box(0, y - S.h / 2 - .2, e * (S.w * .275 + .1), S.w + .3, .12, .12, 0, '#ffb066', 1.6); B.box(e * (S.w / 2 + .1), y - S.h / 2 - .2, 0, .12, .12, S.w * .55 + .3, 0, '#ffb066', 1.6); } for (const x of [-S.w / 3, S.w / 3]) B.beam([x, y + S.h / 2, 0], [x, 30.5, 0], .1, .1, '#3a3f49'); }
  const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); q.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); q.setIndex(I);
  const shown = new THREE.Mesh(q, face), shell = buildMaterial({ rough: .5, key: 'kit', wash: .4 }); shown.name = 'velodrome-screens'; shown.matrixAutoUpdate = false; g.add(shown, B.mesh(shell, 'velodrome-screen-frames'));
  return { group: g, map: live || tex, draw(d, replay = false) { (live ? drawTv : drawBoard)(cv.getContext('2d'), d, replay); tex.needsUpdate = true; }, dispose() { tex.dispose(); face.dispose(); shell.dispose(); q.dispose(); } };
}
function drawBoard(ctx, d = {}) {
  const W = 1024, H = 512;
  ctx.fillStyle = '#05070b'; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = '#0e1520'; ctx.fillRect(16, 16, W - 32, H - 32);
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillStyle = '#ff7a1a'; ctx.font = '700 44px system-ui, sans-serif'; ctx.fillText(d.title || 'BIKEFREE VELODROME', W / 2, 64);
  if (d.count != null) { ctx.fillStyle = '#ffcf3a'; ctx.font = '800 300px system-ui, sans-serif'; ctx.fillText(String(d.count), W / 2, 290); return; }
  ctx.fillStyle = '#ffffff'; ctx.font = '800 170px ui-monospace, Menlo, monospace'; ctx.fillText(d.big || '', W / 2, 205);
  ctx.fillStyle = '#b9c6d8'; ctx.font = '600 44px ui-monospace, Menlo, monospace';
  (d.rows || []).slice(0, 2).forEach((r, i) => ctx.fillText(r, W / 2, 330 + i * 58));
  if (d.call) { ctx.fillStyle = d.accent || '#ffcf3a'; ctx.fillRect(16, H - 86, W - 32, 70); ctx.fillStyle = '#05070b'; ctx.font = '800 46px system-ui, sans-serif'; ctx.fillText(d.call.toUpperCase().slice(0, 34), W / 2, H - 51); }
}

/** The figures over the live picture, as a broadcaster lays them: the lap's clock and the last and best at the foot, a small sign at the top. */
function drawTv(ctx, d = {}, replay = false) {
  const W = 1024, H = 512, F = 'system-ui, sans-serif'; ctx.clearRect(0, 0, W, H); ctx.textBaseline = 'middle'; const box = (x, y, w, h, c) => { ctx.fillStyle = c; ctx.fillRect(x, y, w, h); };
  if (d.count != null) { box(0, 0, W, H, 'rgba(5,8,14,.72)'); ctx.textAlign = 'center'; ctx.fillStyle = '#ffcf3a'; ctx.font = `800 330px ${F}`; ctx.fillText(String(d.count), W / 2, H / 2 + 10); return; }
  ctx.textAlign = 'left'; box(28, 26, replay ? 238 : 150, 56, replay ? '#ff7a1a' : '#c8202a'); ctx.fillStyle = '#fff'; ctx.font = `800 40px ${F}`; ctx.fillText(replay ? 'REPLAY' : 'LIVE', 48, 56); if (replay) return;
  ctx.textAlign = 'right'; ctx.font = `700 34px ${F}`; ctx.fillStyle = 'rgba(8,12,20,.78)'; const w0 = ctx.measureText(d.title || '').width + 44; box(W - 28 - w0, 26, w0, 56, 'rgba(8,12,20,.80)'); ctx.fillStyle = '#ffb066'; ctx.fillText(d.title || 'BIKEFREE VELODROME', W - 50, 56);
  const y = d.call ? 330 : 372; box(28, y, 392, 112, '#ff7a1a'); box(420, y, W - 448, 112, 'rgba(8,12,20,.86)'); ctx.textAlign = 'center'; ctx.fillStyle = '#0b0f16'; ctx.font = '800 94px ui-monospace, Menlo, monospace'; ctx.fillText(d.big || '', 224, y + 60); ctx.fillStyle = '#ffffff'; ctx.font = '600 34px ui-monospace, Menlo, monospace'; (d.rows || []).slice(0, 2).forEach((r, i) => ctx.fillText(r.replace(/ {3}/g, '  '), 420 + (W - 448) / 2, y + 34 + i * 46));
  if (d.call) { box(28, y + 118, W - 56, 48, d.accent || '#ffcf3a'); ctx.fillStyle = '#05070b'; ctx.font = `800 36px ${F}`; ctx.fillText(d.call.toUpperCase().slice(0, 40), W / 2, y + 143); }
}

/** The lap board at the finish line: the laps to go on a post by the track, the bell over it. */
export function lapBoard() {
  const cv = canvas(256, 256), tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  const face = new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }), post = indoor(new THREE.MeshStandardMaterial({ color: '#2a2f38', roughness: .5, metalness: .4 }), { key: 'post' });
  const bellMat = indoor(new THREE.MeshStandardMaterial({ color: '#d4a72c', roughness: .3, metalness: .9, emissive: '#000000' }), { key: 'post' });
  const g = new THREE.Group(); g.name = 'velodrome-lap-board';
  const t = trackAt(FINISH_S), p = surfaceAt(FINISH_S, TRACK.width / 2 + 1.4);
  const board = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.6), face); board.position.set(0, 3.2, 0);
  const back = new THREE.Mesh(new THREE.BoxGeometry(1.7, 1.7, .08), post); back.position.set(0, 3.2, -.10);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(.06, .06, 3.2, 8), post); pole.position.set(0, 1.6, -.24);   // (behind the board, clear of its figures)
  const bell = new THREE.Mesh(new THREE.SphereGeometry(.22, 14, 10, 0, Math.PI * 2, 0, Math.PI * .62), bellMat); bell.position.set(.55, 4.25, 0); bell.rotation.x = Math.PI;
  for (const m of [board, back]) { m.scale.setScalar(1.45); m.position.y = 3.5; } bell.position.y = 4.95; pole.scale.y = 1.2; pole.position.y = 1.92;   // ([velodrome treatment] large enough to read from the last bend)
  g.add(board, back, pole, bell);
  g.position.set(p.x, p.y, p.z); g.lookAt(p.x - t.hx, p.y, p.z - t.hz);   // (facing the riders coming to the line)
  let ring = 0, last = '';
  return { group: g,
    draw(d = {}) {
      const key = `${d.big}|${d.sub}|${d.bell}`; if (key === last) return; last = key;
      const ctx = cv.getContext('2d'); ctx.fillStyle = d.bell ? '#ffcf3a' : '#0b0f16'; ctx.fillRect(0, 0, 256, 256);
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = d.bell ? '#0b0f16' : '#ffffff';
      ctx.font = '800 150px system-ui, sans-serif'; ctx.fillText(d.big ?? '', 128, 110); ctx.font = '700 28px system-ui, sans-serif'; ctx.fillText(d.sub ?? '', 128, 215);
      tex.needsUpdate = true;
    },
    ring() { ring = 3; },
    tick(dt) { if (ring <= 0) { bell.rotation.z = 0; bellMat.emissive.setRGB(0, 0, 0); return; } ring -= dt; bell.rotation.z = Math.sin(ring * 18) * .5 * Math.min(1, ring); bellMat.emissive.setRGB(.6, .45, .1).multiplyScalar(Math.min(1, ring)); },
    dispose() { tex.dispose(); face.dispose(); post.dispose(); bellMat.dispose(); g.traverse((o) => o.geometry?.dispose()); } };
}

/** The markings: the 200 m line, the pursuit lines (a red line across each half lap's start), a mark every 50 m along both edges. */
export function markings() {
  const W = TRACK.width / 2, pos = [], col = [], idx = [], p = {};
  const quad = (s0, s1, d0, d1, c) => {
    const k = pos.length / 3;
    for (const [s, d] of [[s0, d0], [s0, d1], [s1, d0], [s1, d1]]) { surfaceAt(s, d, p); pos.push(p.x, p.y + .012, p.z); col.push(c.r, c.g, c.b); }
    idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2);
  };
  const white = new THREE.Color('#f6f6f2'), red = new THREE.Color('#c8202a'), black = new THREE.Color('#151517');
  quad(FINISH_S - 200 - .06, FINISH_S - 200 + .06, -W, W, white);                         // the 200 m line
  for (const s of [FINISH_S, FINISH_S + LAP_M / 2]) quad(s + 2.4, s + 2.55, -W, W, red);  // the pursuit lines (each rider's start, half a lap apart)
  for (let s = 0; s < LAP_M; s += ARENA_KIT.marks.everyM) {                               // every 50 m: a tick on both edges, longer every 250
    const long = s % 250 === 0 ? 1.1 : .55;
    quad(FINISH_S + s - .05, FINISH_S + s + .05, -W + .84, -W + .84 + long, black);
    quad(FINISH_S + s - .05, FINISH_S + s + .05, W - .84 - long, W - .84, black);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(col), 3));
  g.setIndex(idx); g.computeVertexNormals();
  const m = new THREE.Mesh(g, indoor(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }), { key: 'marks' }));
  m.name = 'velodrome-markings'; m.receiveShadow = true;
  return m;
}

/** The pacer lights: a strip along both barriers; a block of it lit where the pace is (uPacerS, the track's metres). */
export function pacerLights() {
  const n = Math.ceil(LAP_M), W = TRACK.width / 2 + .02, pos = [], uv = [], idx = [], p = {};   // (on the barrier's face to the track)
  for (const side of [-1, 1]) for (let i = 0; i <= n; i++) {
    const s = Math.min(LAP_M, i), k = pos.length / 3;
    surfaceAt(s, side * W, p); const h = barrierH(side, s) - .005;   // ([velodrome treatment] right under the top rail, clear of the adverts)
    pos.push(p.x, p.y + h - ARENA_KIT.pacer.highM, p.z, p.x, p.y + h, p.z); uv.push(s, 0, s, 1);
    if (i < n) idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(uv), 2)); g.setIndex(idx);
  const u = { uPacerS: { value: -1e6 }, uOn: { value: 0 }, uLap: { value: LAP_M }, uBlock: { value: ARENA_KIT.pacer.blockM } };
  const mat = new THREE.ShaderMaterial({ uniforms: u, side: THREE.DoubleSide, toneMapped: false,
    vertexShader: 'varying float vS; void main() { vS = uv.x; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `uniform float uPacerS, uOn, uLap, uBlock; varying float vS;
      void main() { float d = mod(uPacerS - vS + uLap * 1.5, uLap) - uLap * .5;   // (metres behind the block's front: + behind)
        float lit = uOn * step(0., d) * (1. - smoothstep(uBlock * .7, uBlock, d)) * (.55 + .45 * step(.5, fract(vS * 1.25)));
        vec3 off = vec3(.012, .014, .02), on = vec3(.25, 3.4, 1.2);
        gl_FragColor = vec4(mix(off, on, lit), 1.); }` });
  const m = new THREE.Mesh(g, mat); m.name = 'velodrome-pacer-lights'; m.frustumCulled = false;
  return { mesh: m, set(s) { u.uOn.value = s == null ? 0 : 1; if (s != null) u.uPacerS.value = s; }, dispose() { g.dispose(); mat.dispose(); } };
}

/** The power trail: a thin line on the boards behind you, each metre in the colour of your power as you rode it; a lap long, fading. */
export function powerTrail() {
  const n = Math.ceil(LAP_M), d = ARENA_KIT.trail.lane, w = ARENA_KIT.trail.width / 2, pos = new Float32Array((n + 1) * 2 * 3), col = new Float32Array((n + 1) * 2 * 4), idx = [], p = {};
  for (let i = 0; i <= n; i++) {
    const s = Math.min(LAP_M, i);
    surfaceAt(s, d - w, p); pos.set([p.x, p.y + .014, p.z], i * 6);
    surfaceAt(s, d + w, p); pos.set([p.x, p.y + .014, p.z], i * 6 + 3);
    if (i < n) { const k = i * 2; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); }
  }
  const g = new THREE.BufferGeometry(), ca = new THREE.BufferAttribute(col, 4);
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', ca); g.setIndex(idx);
  const mat = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
  const m = new THREE.Mesh(g, mat); m.name = 'velodrome-power-trail'; m.frustumCulled = false; m.renderOrder = 2;
  const painted = new Float32Array(n + 1).fill(-1e9), rgb = new Float32Array((n + 1) * 3), c = new THREE.Color();
  let lastS = null, total = 0;
  return { mesh: m,
    /** The rider at track metre s (and how far ridden, for the fade), power colour `hex` (null: not painting). */
    update(s, ridden, hex) {
      const i1 = Math.floor(s);
      if (hex != null && lastS != null) {
        c.set(hex);
        let i = Math.floor(lastS), steps = 0;
        while (i !== i1 && steps++ < 60) { i = (i + 1) % (n + 1); painted[i] = ridden; rgb.set([c.r, c.g, c.b], i * 3); }
      }
      lastS = s; total = ridden;
      for (let i = 0; i <= n; i++) {
        const age = total - painted[i], a = age < 0 || age > LAP_M ? 0 : .85 * (1 - age / LAP_M) * Math.min(1, age / 3);
        for (const k of [i * 2, i * 2 + 1]) { col[k * 4] = rgb[i * 3]; col[k * 4 + 1] = rgb[i * 3 + 1]; col[k * 4 + 2] = rgb[i * 3 + 2]; col[k * 4 + 3] = a; }
      }
      ca.needsUpdate = true;
    },
    dispose() { g.dispose(); mat.dispose(); } };
}

/** Flags under the roof (SVG strings, a 30 × 20 viewBox each) and your team's two banners, all in one drawing: a row down the middle of each straight's roof and one before the finish stand. */
export function dressing() {
  const g = new THREE.Group(); g.name = 'velodrome-dressing';
  const COLS = 4, ROWS = 4, cv = canvas(1024, 1024), tex = new THREE.CanvasTexture(cv), u = { uFlags: { value: tex }, uSway: { value: 0 } }; tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  const mat = indoor(new THREE.MeshStandardMaterial({ roughness: .8, side: THREE.DoubleSide }), { key: 'flags', uniforms: u, twoSided: true, vpars: 'uniform float uSway; attribute vec3 aHang; varying vec2 vU;', vertex: 'vU = uv; { float w = uSway * 1.1 + aHang.z * 6.28, k = 1. - aHang.y; transformed += normal * (sin(w + aHang.x * 2.4) * .16 + sin(w * .53) * .20) * k; }', pars: 'uniform sampler2D uFlags; varying vec2 vU;', surface: 'alb = texture2D(uFlags, vU).rgb; glow = alb * .10; wash = .35; if (!gl_FrontFacing) alb *= .9;' });
  let mesh = null, turn = 0;
  const cell = (k, f) => { const x = (k % COLS) * 256, y = Math.floor(k / COLS) * 192, c = cv.getContext('2d'); f(c, x, y); tex.needsUpdate = true; };
  return { group: g, tick(dt) { u.uSway.value = (u.uSway.value + dt) % 1000; },
    set({ flags = [], team = null } = {}) {
      const now = ++turn, list = flags.slice(0, 16); mesh?.geometry.dispose(); if (mesh) g.remove(mesh); mesh = null; const P = [], N = [], U = [], H = [], I = [];
      cv.getContext('2d').clearRect(0, 0, 1024, 1024);
      list.forEach((svg, k) => { if (typeof Image === 'undefined') return; const img = new Image(); img.onload = () => { if (now === turn) cell(k, (c, x, y) => c.drawImage(img, x, y, 256, 171)); }; img.src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 20" width="256" height="171">${svg}</svg>`)}`; });
      const banner = (c) => { c.fillStyle = team?.a || '#ff7a1a'; c.fillRect(0, 768, 1024, 256); c.fillStyle = team?.b || '#1f2a44'; c.fillRect(0, 976, 1024, 48); c.fillStyle = '#ffffff'; let q = 150; do { c.font = `800 ${q}px system-ui, sans-serif`; q -= 6; } while (c.measureText(`${team?.name || 'BIKEFREE'}`.toUpperCase().slice(0, 22)).width > 950); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(`${team?.name || 'BIKEFREE'}`.toUpperCase().slice(0, 22), 512, 876); }; banner(cv.getContext('2d'));
      const hang = (x, y, z, nx, nz, w, h, u0, v0, u1, v1, seed) => { const o = P.length / 3, S = 6; for (let j = 0; j <= 3; j++) for (let i = 0; i <= S; i++) { const a = i / S - .5, b = j / 3; P.push(x + nz * a * w, y - h * (1 - b), z - nx * a * w); N.push(nx, 0, nz); U.push(u0 + (u1 - u0) * (a + .5), v0 + (v1 - v0) * b); H.push(i / S, b, seed); } for (let j = 0; j < 3; j++) for (let i = 0; i < S; i++) { const k = o + j * (S + 1) + i; I.push(k, k + 1, k + S + 2, k, k + S + 2, k + S + 1); } };
      const flag = (k, x, y, z, nx, nz, w) => { const c = k % Math.max(1, list.length), X = (c % COLS) / COLS, Y = Math.floor(c / COLS) * 192 / 1024; hang(x, y, z, nx, nz, w, w * .667, X + .002, 1 - Y - 170 / 1024, X + .248, 1 - Y - .001, (k * .37) % 1); };
      // across each straight, high up, square to who rides there: to the sides, clear of the great screens
      let k = 0; if (list.length) { for (const A of [LOWER, { x: -LOWER.x, z: LOWER.z, rx: LOWER.rx, rz: -LOWER.rz }]) for (const t of [-104, -78, -52, 52, 78, 104]) for (const d of [-21, -15.6, 15.6, 21]) flag(k++, A.x * t + A.rx * d, 17.4, A.z * t + A.rz * d, -A.x, -A.z, 4.6);
        for (const e of [-1, 1]) for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2 + .13; flag(k++, e * LOOP_X + Math.cos(a) * 44, 17.2, Math.sin(a) * 44, Math.cos(a), Math.sin(a), 4.6); } }
      // your team over the finish stand and across the hall from it
      const q = {}; for (const [u0, d] of [[.052, RING.wall - 1.2], [.448, RING.wall - 1.2], [.948, RING.wall - 1.2], [.552, RING.wall - 1.2]]) { ringAt(u0, d, q); hang(q.x, standBase(q.s) + 15.4, q.z, -q.nx, -q.nz, 17, 4.25, .001, .001, .999, .249, u0); }
      const b = new THREE.BufferGeometry(); for (const [key, v, n] of [['position', P, 3], ['normal', N, 3], ['uv', U, 2], ['aHang', H, 3]]) b.setAttribute(key, new THREE.Float32BufferAttribute(v, n)); b.setIndex(I); mesh = new THREE.Mesh(b, mat); mesh.name = 'velodrome-flags'; mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; g.add(mesh); tex.needsUpdate = true;
    },
    dispose() { turn++; mesh?.geometry.dispose(); mat.dispose(); tex.dispose(); } };
}

/** The show's light: slow beams under the roof, phone lights in the west stand, confetti over the line. tick(dt, show, cheer 0–1): nothing here changes in less than a second. */
export function lightShow({ low = false } = {}) {
  const g = new THREE.Group(); g.name = 'velodrome-light show'; const u = { uT: { value: 0 }, uK: { value: 0 }, uGold: { value: 0 }, uPhones: { value: 0 }, uFall: { value: 0 }, uSw: { value: 0 }, uAmp: { value: .16 } }, r = (() => { let q = 5; return () => ((q = (q * 16807) % 2147483647) - 1) / 2147483646; })();
  // the beams: light in the haze, worked out for every line of sight from how near it passes the beam's middle, so none has an edge or a pane, from inside either; each swings a few degrees
  // in half a minute. The first two (not on Light) are the follow spots: they meet at the rider.
  const n = low ? 16 : 40, seg = 8, P = [], A = [], B = [], C = [], I = [], col = new THREE.Color(), put = (x, z, lean, tint, own, y = 19.4, ph = r()) => { col.set(tint); const o = P.length / 3; for (let j = 0; j <= 1; j++) for (let i = 0; i <= seg; i++) { const q = i / seg * 6.2832; P.push(Math.cos(q), -j, Math.sin(q)); A.push(x, y, z, own ? -own : ph); B.push(...lean); C.push(col.r, col.g, col.b); } for (let i = 0; i < seg; i++) I.push(o + i, o + i + 1, o + seg + 1 + i, o + i + 1, o + seg + 2 + i, o + seg + 1 + i); };
  if (!low) for (const own of [1, 2]) put(0, 0, [0, 0], '#fff1d8', own);
  if (!low) for (const q of HEADS) { if (q.beam) put(q.x, q.z, q.lean, q.tint, 0, q.y - .2, q.phase); }
  else for (let k = 0; k < n; k++) { const e = k % 2 ? 1 : -1, a = (k / n) * Math.PI * 4 + .4, R = {}, out = k % 4 > 1; ringAt((k * .618034) % 1, 3 + (k % 3) * 2, R); const x = out ? R.x : e * LOOP_X * .92 + Math.cos(a) * 46, z = out ? R.z : Math.sin(a) * 44; if (SCREENS.some((q) => { const u = -(x * q.nx + z * q.nz), v = Math.abs(x * q.nz - z * q.nx); return u > 30 && v < 17; })) continue;   // (none before a screen)
    put(x, z, [Math.cos(a + 2.2) * .42, Math.sin(a + 2.2) * .42], [SIDE.finish, SIDE.east, SIDE.back, SIDE.west][Math.abs(x) > 70 ? (x > 0 ? 1 : 3) : z < 0 ? 0 : 2].tint); }
  const b = new THREE.BufferGeometry(); for (const [k, v, w] of [['position', P, 3], ['aLamp', A, 4], ['aLean', B, 2], ['aTint', C, 3]]) b.setAttribute(k, new THREE.Float32BufferAttribute(v, w)); b.setIndex(I);
  Object.assign(u, { uTo: { value: new THREE.Vector3() }, uFrom: { value: [new THREE.Vector3(), new THREE.Vector3()] }, uFollow: { value: 0 } });
  const beam = new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.BackSide,
    vertexShader: `${AIM}\nuniform vec3 uTo, uFrom[2]; attribute vec4 aLamp; attribute vec2 aLean; attribute vec3 aTint; varying vec3 vP; flat varying vec3 vTint, vA, vD; flat varying vec4 vS;
      void main() { bool own = aLamp.w < 0.; vec3 A = aLamp.xyz, D = aimAt(aLean, aLamp.w); D *= A.y / -D.y; if (own) { A = aLamp.w < -1.5 ? uFrom[1] : uFrom[0]; D = uTo - A; } float h = length(D), R0 = .22, R1 = own ? 1.7 : 2.1; D /= h;
        vec3 X = normalize(cross(D, vec3(.31, .2, .93))), Y = cross(X, D); float R = 1.6 * mix(R0, R1, -position.y) + .05; vec3 p = A + D * h * -position.y + X * position.x * R + Y * position.z * R; vP = p; vTint = aTint; vA = A; vD = D; vS = vec4(h, R0, R1, own ? 1. : 0.); gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`,
    fragmentShader: `uniform float uK, uGold, uFollow, uT; uniform mat4 projectionMatrix; varying vec3 vP; flat varying vec3 vTint, vA, vD; flat varying vec4 vS;
      float n1(float x) { float i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(fract(sin(i * 91.7) * 437.5), fract(sin((i + 1.) * 91.7) * 437.5), f); }
      void main() { vec3 v = normalize(vP - cameraPosition), w = cameraPosition - vA; float b = dot(v, vD), c = dot(w, v), e = dot(w, vD), q = max(1. - b * b, .02), s = clamp((e - b * c) / q, 0., vS.x), t = max(b * s - c, 0.); s = clamp(e + b * t, 0., vS.x);
        vec3 m = cameraPosition + v * t; float R = mix(vS.y, vS.z, s / vS.x), d = distance(m, vA + vD * s) / R, k = s / vS.x, own = vS.w;
        float f = max(0., exp(-d * d * 1.6) - .0166) * min(R / sqrt(q), 5.) * vS.y / (R * R + .15) * pow(1. - k, own > .5 ? .22 : .9) * smoothstep(1.5, 9., t); f *= .72 + .56 * n1(s * .55 - uT * .22 + vA.x) * n1(s * 1.3 + uT * .16 + vA.z);
        vec4 z = projectionMatrix * viewMatrix * vec4(m, 1.); gl_FragDepth = clamp(z.z / z.w * .5 + .5, 0., 1.); gl_FragColor = vec4(mix(vTint, vec3(1., .70, .32), uGold * .85 * (1. - own)) * f * (own > .5 ? uFollow : uK) * 1.7, 1.); }` });
  const beams = new THREE.Mesh(b, beam); beams.name = 'velodrome-beams'; beams.frustumCulled = false; beams.matrixAutoUpdate = false; g.add(beams);
  // phone lights: each comes and goes over several seconds, the west stand's most
  const pp = [], ps = [], q = {}; for (let k = 0; k < (low ? 260 : 760); k++) { const west = r() < .72, m = west ? .5 + (r() * .30 + .13) * 1 : r(), row = 1 + Math.floor(r() * (RING.rows - 1)); ringAt(m, RING.front + row * RING.depth + .1, q); if (west && q.zone !== 'west') continue; pp.push(q.x - q.nx * .25, standBase(q.s) + row * RING.rise + 1.75 + r() * .35, q.z - q.nz * .25); ps.push(r()); }
  const pg = new THREE.BufferGeometry(), all = []; for (let k = 0; k < 420; k++) { const row = 1 + Math.floor(r() * (RING.rows - 1)); ringAt(r(), RING.front + row * RING.depth + .1, q); all.push(q.x - q.nx * .25, standBase(q.s) + row * RING.rise + 1.7, q.z - q.nz * .25); } pg.setAttribute('position', new THREE.Float32BufferAttribute(pp, 3)); pg.setAttribute('aSeed', new THREE.Float32BufferAttribute(ps, 1)); const pm = new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'uniform float uT, uPhones; attribute float aSeed; varying float vK; void main() { float t = uT * (.10 + .08 * aSeed) + aSeed * 40.; vK = smoothstep(.15, .75, .5 + .5 * sin(t * 6.2832 * .8)) * step(aSeed, uPhones + .001) * min(1., uPhones * 2.); vec4 p = viewMatrix * vec4(position + vec3(.10 * sin(uT * .9 + aSeed * 30.), 0., .10 * cos(uT * .8 + aSeed * 50.)), 1.); gl_Position = projectionMatrix * p; gl_PointSize = clamp(projectionMatrix[1][1] * 95. / -p.z, 1.6, 15.); }',
    fragmentShader: 'varying float vK; void main() { float d = length(gl_PointCoord - .5) * 2.; float a = smoothstep(1., 0., d); gl_FragColor = vec4(vec3(.92, .96, 1.) * (a * a * .7 + smoothstep(.30, .12, d) * 1.6) * vK, 1.); }' });
  const phones = new THREE.Points(pg, pm); phones.name = 'velodrome-phones'; phones.frustumCulled = false; phones.matrixAutoUpdate = false; g.add(phones);
  // the cameras in the stands: one small light at a time, up and gone in a tenth of a second, never two together (js/velodrome/show.js FLASH)
  const flash = { value: 0 }, fg = new THREE.BufferGeometry(); fg.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0], 3));
  const spark = new THREE.Points(fg, new THREE.ShaderMaterial({ uniforms: { uF: flash }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'void main() { vec4 p = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * p; gl_PointSize = clamp(projectionMatrix[1][1] * 420. / -p.z, 5., 34.); }', fragmentShader: 'uniform float uF; void main() { vec2 p = gl_PointCoord * 2. - 1.; float d = length(p), a = exp(-d * d * 22.) * 1.6 + exp(-d * d * 5.) * .30 + .5 * exp(-abs(p.x) * 26. - p.y * p.y * 7.) + .5 * exp(-abs(p.y) * 26. - p.x * p.x * 7.); gl_FragColor = vec4(vec3(.93, .97, 1.) * a * uF * smoothstep(1., .6, d), 1.); }' })); spark.name = 'velodrome-flash'; spark.frustumCulled = false; spark.visible = false; g.add(spark); let age = 9, wait = 1;
  // confetti: gold and paper, slow, over the finish straight only
  let paper = null; if (!low) { const N = 900, cg = new THREE.InstancedBufferGeometry(); cg.setAttribute('position', new THREE.Float32BufferAttribute([-.5, -.5, 0, .5, -.5, 0, .5, .5, 0, -.5, .5, 0], 3)); cg.setIndex([0, 1, 2, 0, 2, 3]); const S = new Float32Array(N * 4), K = new Float32Array(N * 3), c = new THREE.Color(), t0 = trackAt(FINISH_S); for (let i = 0; i < N; i++) { S.set([r(), r(), r(), r()], i * 4); c.set(['#ffcf6a', '#fff3d6', '#ff9a3a', '#ffe7a8', '#d8382e'][i % 5]); K.set([c.r, c.g, c.b], i * 3); } cg.setAttribute('aS', new THREE.InstancedBufferAttribute(S, 4)); cg.setAttribute('aC', new THREE.InstancedBufferAttribute(K, 3)); cg.instanceCount = N;
    const cm = new THREE.ShaderMaterial({ uniforms: { ...u, uAt: { value: new THREE.Vector4(t0.x, t0.z, t0.hx, t0.hz) } }, side: THREE.DoubleSide, vertexShader: 'uniform float uT, uFall; uniform vec4 uAt; attribute vec4 aS; attribute vec3 aC; varying vec3 vC; void main() { float v = .8 + .5 * aS.w, y = 17. - mod(uT * v + aS.y * 34., 17.), a = uT * (1.2 + 1.6 * aS.w) + aS.w * 40.; vec3 p = position * vec3(.09, .13, 1.); p = vec3(p.x, p.y * cos(a), p.y * sin(a)); p = vec3(p.x * cos(a * .6) + p.z * sin(a * .6), p.y, -p.x * sin(a * .6) + p.z * cos(a * .6)); float s = (aS.x - .42) * 74., d = (aS.z - .5) * 22.; vec3 w = vec3(uAt.x + uAt.z * s - uAt.w * d + .9 * sin(uT * .6 + aS.w * 20.), y + .1, uAt.y + uAt.w * s + uAt.z * d); vC = aC * (.45 + .5 * abs(sin(a))); gl_Position = projectionMatrix * viewMatrix * vec4(w + p * step(aS.w * .98 + .01, uFall), 1.); }', fragmentShader: 'varying vec3 vC; void main() { gl_FragColor = vec4(vC, 1.); }' });
    paper = new THREE.Mesh(cg, cm); paper.name = 'velodrome-confetti'; paper.frustumCulled = false; paper.visible = false; paper.matrixAutoUpdate = false; g.add(paper); }
  const rm = low ? null : buildMaterial({ rough: .45, wash: .5, key: 'rig' }), R3 = low ? null : rig(g, u, rm);
  return { group: g, beams,
    /** The follow spots' lamps (two places under the roof) and where they meet. */
    follow(to, from, k) { u.uTo.value.copy(to); u.uFrom.value[0].copy(from[0]); u.uFrom.value[1].copy(from[1]); u.uFollow.value = k; },
    /** next(): the seconds to the next camera's light, or null for none. eye: whose view it should be in. */
    flash(dt, next, eye) { age += dt; flash.value = age < FLASH.lastS ? Math.sin(Math.PI * Math.min(1, age / FLASH.lastS)) : 0; spark.visible = flash.value > 0; const w = next(); if (w == null) { wait = .5; return; } wait -= dt; if (wait > 0 || age < FLASH.gapS) return; const f = eye.getWorldDirection(new THREE.Vector3()); for (let k = 0; k < 24; k++) { const i = Math.floor(Math.random() * all.length / 3) * 3, x = all[i] - eye.position.x, z = all[i + 2] - eye.position.z; if (x * f.x + z * f.z < .55 * Math.hypot(x, z)) continue; fg.attributes.position.setXYZ(0, all[i], all[i + 1], all[i + 2]); fg.attributes.position.needsUpdate = true; age = 0; wait = w; break; } },
    // (the heads: a slow breath in the calm; on the last lap they sweep, a wave along each truss, at most a third of a turn a second)
    tick(dt, show, fall = 0) { u.uSw.value = (u.uSw.value + dt * (.20 + 1.15 * show.gala)) % 628.3185; u.uAmp.value = .14 + .34 * show.gala; if (R3) R3.pools.visible = u.uK.value > .02; u.uT.value = (u.uT.value + dt) % 5000; u.uK.value = Math.max(0, .55 * show.spot * (1 - show.gala) * .5 + 1.9 * show.gala - .02); beams.visible = u.uK.value > 0 || u.uFollow.value > .004;   // (none in the calm: they cost a millisecond)
      u.uGold.value = show.gala; u.uPhones.value = Math.min(1, .10 + .5 * show.spot + .9 * show.gala); u.uFall.value += Math.max(-dt * .25, Math.min(dt * .5, fall - u.uFall.value)); if (paper) paper.visible = u.uFall.value > .02; },
    dispose() { for (const q2 of [beams, phones, paper, spark]) if (q2) { q2.geometry.dispose(); q2.material.dispose(); } } };
}
