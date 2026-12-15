// [1.5.0] The velodrome's arena kit (owner's plan, claude/velodrome2-plan-2026-12-14.md): the big screen over the
// infield, the lap board and its bell at the finish line, the track's markings (the 200 m line, the pursuit lines, a
// mark every 50 m), the pacer lights along the barriers, the power trail on the boards, the flags under the roof, your
// team on the banners, the FTP test's spotlight and the crowd's roar. The app says what to show (js/app/velodrome-ui.js
// through world.setArena / setDress); this draws it. Built by js/world/velodrome-world.js.
import * as THREE from '../../vendor/three.js';
import { trackAt, surfaceAt, TRACK, LAP_M, FINISH_S } from '../velodrome/track.js';

export const ARENA_KIT = {
  screen: { w: 18, h: 9, y: 15.5, every: 6 },   // the big screen: its size (m), height, redrawn every 6 frames
  pacer: { blockM: 14, y: .42 },                  // the pacer lights: the lit block's length (m), its height on the barrier
  trail: { lane: .45, width: .16 },                // the power trail: right of the line (m), its width
  marks: { everyM: 50 },
};

const canvas = (w, h) => { const c = (typeof document !== 'undefined' ? document.createElement('canvas') : new OffscreenCanvas(w, h)); c.width = w; c.height = h; return c; };

/** The big screen: four faces round a box (every straight sees one), a canvas drawn from the app's board(). */
export function bigScreen() {
  const S = ARENA_KIT.screen, cv = canvas(1024, 512), tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  const face = new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }), shell = new THREE.MeshStandardMaterial({ color: '#15181f', roughness: .6, metalness: .3 });
  const box = new THREE.Mesh(new THREE.BoxGeometry(S.w, S.h, S.w * .55), [face, face, shell, shell, face, face]);
  box.position.set(0, S.y, 0); box.name = 'velodrome-big-screen';
  const g = new THREE.Group(); g.add(box);
  const cable = new THREE.Mesh(new THREE.BoxGeometry(.1, 24 - S.y - S.h / 2, .1), shell);
  for (const [x, z] of [[-S.w / 3, 0], [S.w / 3, 0]]) { const c = cable.clone(); c.position.set(x, S.y + S.h / 2 + c.geometry.parameters.height / 2, z); g.add(c); }
  return { group: g, draw(d) { drawBoard(cv.getContext('2d'), d); tex.needsUpdate = true; }, dispose() { tex.dispose(); face.dispose(); shell.dispose(); box.geometry.dispose(); cable.geometry.dispose(); } };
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

/** The lap board at the finish line: the laps to go on a post by the track, the bell over it. */
export function lapBoard() {
  const cv = canvas(256, 256), tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  const face = new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }), post = new THREE.MeshStandardMaterial({ color: '#2a2f38', roughness: .5, metalness: .4 });
  const bellMat = new THREE.MeshStandardMaterial({ color: '#d4a72c', roughness: .3, metalness: .9, emissive: '#000000' });
  const g = new THREE.Group(); g.name = 'velodrome-lap-board';
  const t = trackAt(FINISH_S), p = surfaceAt(FINISH_S, TRACK.width / 2 + 1.4);
  const board = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.6), face); board.position.set(0, 3.2, 0);
  const back = new THREE.Mesh(new THREE.BoxGeometry(1.7, 1.7, .08), post); back.position.set(0, 3.2, -.05);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(.06, .06, 3.2, 8), post); pole.position.y = 1.6;
  const bell = new THREE.Mesh(new THREE.SphereGeometry(.22, 14, 10, 0, Math.PI * 2, 0, Math.PI * .62), bellMat); bell.position.set(.55, 4.25, 0); bell.rotation.x = Math.PI;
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
    quad(FINISH_S + s - .05, FINISH_S + s + .05, -W + .55, -W + .55 + long, black);
    quad(FINISH_S + s - .05, FINISH_S + s + .05, W - .55 - long, W - .55, black);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(col), 3));
  g.setIndex(idx); g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }));
  m.name = 'velodrome-markings'; m.receiveShadow = true;
  return m;
}

/** The pacer lights: a strip along both barriers; a block of it lit where the pace is (uPacerS, the track's metres). */
export function pacerLights() {
  const n = Math.ceil(LAP_M), W = TRACK.width / 2 + .02, pos = [], uv = [], idx = [], p = {};   // (on the barrier's face to the track)
  for (const side of [-1, 1]) for (let i = 0; i <= n; i++) {
    const s = Math.min(LAP_M, i), k = pos.length / 3;
    surfaceAt(s, side * W, p);
    pos.push(p.x, p.y + ARENA_KIT.pacer.y - .04, p.z, p.x, p.y + ARENA_KIT.pacer.y + .04, p.z); uv.push(s, 0, s, 1);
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
        vec3 off = vec3(.06, .07, .09), on = vec3(.2, 2.4, .9);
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

/** Flags under the roof (SVG strings, a 30 × 20 viewBox each) and your team's two banners on the long walls. */
export function dressing(hall) {
  const g = new THREE.Group(); g.name = 'velodrome-dressing';
  const mats = [];
  const svgTexture = (svg, w, h, then) => {
    const cv = canvas(w, h), tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
    if (typeof Image !== 'undefined') {
      const img = new Image();
      img.onload = () => { cv.getContext('2d').drawImage(img, 0, 0, w, h); tex.needsUpdate = true; };
      img.src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 20" width="${w}" height="${h}">${svg}</svg>`)}`;
    }
    then?.(cv); return tex;
  };
  return { group: g,
    set({ flags = [], team = null } = {}) {
      for (const m of mats) { m.map?.dispose(); m.dispose(); }
      mats.length = 0; g.traverse((o) => o.geometry?.dispose()); g.clear();
      // the flags: hung in a row along each long side, under the trusses
      const list = flags.length ? flags : [];
      const n = 14;
      for (let i = 0; i < n && list.length; i++) for (const side of [-1, 1]) {
        const svg = list[(i + (side > 0 ? 3 : 0)) % list.length], tex = svgTexture(svg, 192, 128), mat = new THREE.MeshStandardMaterial({ map: tex, side: THREE.DoubleSide, roughness: .8 });
        mats.push(mat);
        const f = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 2.8), mat);
        f.position.set(-hall.x + 30 + i * ((2 * hall.x - 60) / (n - 1)), hall.h - 6.5, side * (hall.z - 22)); f.rotation.y = side > 0 ? Math.PI : 0;
        g.add(f);
      }
      // your team: a banner on each long wall, its name on its colours
      if (team) {
        const cv = canvas(1024, 160), ctx = cv.getContext('2d');
        ctx.fillStyle = team.a || '#ff7a1a'; ctx.fillRect(0, 0, 1024, 160); ctx.fillStyle = team.b || '#1f2a44'; ctx.fillRect(0, 120, 1024, 40);
        ctx.fillStyle = '#ffffff'; ctx.font = '800 84px system-ui, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText(`${team.name || ''}`.toUpperCase().slice(0, 22), 512, 64);
        const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
        const mat = new THREE.MeshStandardMaterial({ map: tex, roughness: .7, emissive: '#ffffff', emissiveMap: tex, emissiveIntensity: .25 }); mats.push(mat);
        for (const side of [-1, 1]) {
          const b = new THREE.Mesh(new THREE.PlaneGeometry(60, 9.4), mat);
          b.position.set(0, hall.h - 12.5, side * (hall.z - .3)); b.rotation.y = side > 0 ? Math.PI : 0;
          g.add(b);
        }
      }
    },
    dispose() { for (const m of mats) { m.map?.dispose(); m.dispose(); } g.traverse((o) => o.geometry?.dispose()); } };
}

/** The barrier's advertising colours: the sponsors, every third panel your team's colour. */
export function adColors(team) {
  const base = ['#e9e4d8', '#1f3b73', '#e9e4d8', '#c8202a', '#e9e4d8', '#f2a81d', '#e9e4d8', '#1d7a5a'];
  if (team?.a) { base[1] = team.a; base[5] = team.b || team.a; }
  return base.map((c) => new THREE.Color(c));
}
