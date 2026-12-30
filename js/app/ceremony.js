// [1.3.1] The podium and the tour's ceremony (owner: "Podium after races … Ceremony at a tour's end … skippable, about
// 8 seconds"). A short scene over the ride screen before the summary: three steps on a stage, a backdrop, confetti, the
// top three on their bikes in their kits (the winner's arms up, the others waving), the camera swinging slowly round;
// a tour's end adds each jersey's winner on the top step in that jersey. Its own small renderer on an overlay canvas,
// made for the scene and gone with it (like the kit preview), so any world — a route's, a city's — shows it the same.
// Skip: the button, a click, Space, Enter or Escape.
//   playCeremony({ title, scenes: [{ caption, sub, riders: [{ name, kit, place, you }], durS }] }) → Promise (done)
// (Part of the app: js/app.js imports every module in js/app/.)
import { bodyFor } from '../kit/body.js';   // [rider body]
import { log } from './core.js';
import { sound } from '../sound.js';

export const CEREMONY = { podiumS: 7.5, gcS: 5, jerseyS: 2.2 };
const STEP = { 1: { x: 0, h: .9 }, 2: { x: -1.75, h: .6 }, 3: { x: 1.75, h: .42 } };
let playing = null;
export const ceremonyPlaying = () => !!playing;

function el() {
  let d = document.getElementById('ceremony');
  if (d) return d;
  d = document.createElement('div');
  d.id = 'ceremony'; d.className = 'ceremony'; d.hidden = true;
  d.innerHTML = '<canvas id="cerCanvas"></canvas><div class="cer-cap"><small id="cerTitle"></small><h2 id="cerCaption"></h2><p id="cerSub"></p></div><button type="button" class="cer-skip" id="cerSkip">Skip ›</button>';
  document.body.append(d);
  return d;
}

function textTexture(THREE, draw, w, h) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

/** Play the scenes; resolves when they're done or skipped. */
export function playCeremony(spec) {
  if (playing) return playing.done;
  const box = el(), canvas = box.querySelector('canvas');
  let finish;
  const done = new Promise((ok) => { finish = ok; });
  const run = playing = { done, dead: false };
  const end = () => { if (run.dead) return; run.dead = true; box.hidden = true; box.classList.remove('on'); cleanup?.(); sound.sceneStop(); playing = null; finish(); };
  let cleanup = null;
  box.hidden = false; requestAnimationFrame(() => box.classList.add('on'));
  box.querySelector('#cerTitle').textContent = spec.title || '';
  const skip = (e) => { if (e) { e.preventDefault(); e.stopImmediatePropagation(); } end(); };
  const onKey = (e) => { if ([' ', 'Enter', 'Escape'].includes(e.key)) skip(e); };
  box.querySelector('#cerSkip').onclick = skip;
  canvas.onclick = skip;
  document.addEventListener('keydown', onKey, true);
  const total = spec.scenes.reduce((t, s) => t + (s.durS || CEREMONY.podiumS), 0);
  build(spec, canvas, run).then((c) => {
    cleanup = () => { document.removeEventListener('keydown', onKey, true); c?.(); };
    if (run.dead) cleanup(); else { sound.sceneStart('podium'); setTimeout(end, total * 1000 + 400); }   // (the scenes' time, from their first frame)
  })
    .catch((err) => { log('app', `Ceremony: ${err?.message || err}`, 'debug'); document.removeEventListener('keydown', onKey, true); end(); });
  setTimeout(end, (total + 15) * 1000);   // (and however long the scene takes to build: never stuck)
  return done;
}

async function build(spec, canvas, run) {
  const [THREE, { loadRider }] = await Promise.all([import('../../vendor/three.js'), import('../world/rider.js')]);
  if (run.dead) return null;
  // (no WebGL here — a test page, a locked-down browser: no scene, straight to the summary)
  let gl = null; try { gl = canvas.getContext('webgl2') || canvas.getContext('webgl'); } catch { gl = null; }
  if (!gl?.getShaderPrecisionFormat?.(gl.VERTEX_SHADER, gl.HIGH_FLOAT)) throw new Error('no WebGL');
  const W = canvas.clientWidth || innerWidth, H = canvas.clientHeight || innerHeight;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(1.5, devicePixelRatio || 1)); renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.shadowMap.enabled = true;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(34, W / H, .1, 200);
  scene.background = textTexture(THREE, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#7fb2e8'); gr.addColorStop(.6, '#cfe3f3'); gr.addColorStop(1, '#eef2f4'); g.fillStyle = gr; g.fillRect(0, 0, w, h); }, 4, 256);
  scene.add(new THREE.HemisphereLight(0xe8f0ff, 0x4a4030, 1.5));
  const sun = new THREE.DirectionalLight(0xfff1dc, 2.6); sun.position.set(4, 9, 7); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024);
  Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 6, bottom: -3 }); scene.add(sun);
  const owned = [];
  const mesh = (geo, mat) => { owned.push(geo, ...[].concat(mat)); const m = new THREE.Mesh(geo, mat); m.castShadow = m.receiveShadow = true; scene.add(m); return m; };
  // the stage and the road it stands on
  mesh(new THREE.CircleGeometry(30, 48), new THREE.MeshStandardMaterial({ color: '#5d6166', roughness: .95 })).rotation.x = -Math.PI / 2;
  mesh(new THREE.BoxGeometry(7.2, .12, 3.4), new THREE.MeshStandardMaterial({ color: '#1f2a44', roughness: .7 })).position.set(0, .06, 0);
  // the backdrop: the house colours, the race's name, bikefree repeated
  const back = textTexture(THREE, (g, w, h) => {
    g.fillStyle = '#1f2a44'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#ff7a1a'; g.fillRect(0, h * .78, w, h * .07);
    g.font = '600 30px sans-serif'; g.fillStyle = 'rgba(255,255,255,.18)'; g.textAlign = 'center';
    for (let y = 60; y < h * .74; y += 70) for (let x = (y / 70) % 2 ? 90 : 0; x < w + 100; x += 180) g.fillText('bikefree', x, y);
    g.font = '700 54px sans-serif'; g.fillStyle = '#ffffff'; g.fillText(spec.title || 'Podium', w / 2, h * .7);
  }, 1024, 512);
  mesh(new THREE.PlaneGeometry(9, 4.5), new THREE.MeshStandardMaterial({ map: back, roughness: .8 })).position.set(0, 2.25, -2.2);
  owned.push(back);
  // the steps, each with its number on the front
  for (const [place, S] of Object.entries(STEP)) {
    const num = textTexture(THREE, (g, w, h) => { g.fillStyle = '#f4f4f0'; g.fillRect(0, 0, w, h); g.fillStyle = '#1f2a44'; g.font = '800 120px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(place, w / 2, h / 2 + 6); }, 256, 160);
    const side = new THREE.MeshStandardMaterial({ color: '#f4f4f0', roughness: .6 }), front = new THREE.MeshStandardMaterial({ map: num, roughness: .6 });
    mesh(new THREE.BoxGeometry(1.6, S.h, 1.9), [side, side, side, side, front, side]).position.set(S.x, .12 + S.h / 2, 0);
    owned.push(num);
  }
  // confetti
  const N = 420, pos = new Float32Array(N * 3), col = new Float32Array(N * 3), vel = new Float32Array(N);
  const palette = ['#ff7a1a', '#ffd21f', '#2fa84f', '#1f5fbf', '#ffffff', '#d11f2a'].map((c) => new THREE.Color(c));
  for (let i = 0; i < N; i++) { pos.set([(Math.random() - .5) * 8, Math.random() * 6, (Math.random() - .5) * 4], i * 3); col.set(palette[i % palette.length].toArray(), i * 3); vel[i] = .6 + Math.random() * .9; }
  const cg = new THREE.BufferGeometry(); cg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); cg.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const cm = new THREE.PointsMaterial({ size: .07, vertexColors: true }); scene.add(new THREE.Points(cg, cm)); owned.push(cg, cm);
  // the riders, per scene
  const riders = [];
  const fwd = new THREE.Vector3(.55, 0, .83).normalize(), p0 = new THREE.Vector3();
  async function stageScene(sc) {
    for (const r of riders.splice(0)) r.dispose();
    for (const who of sc.riders) {
      let r; try { r = await loadRider(); } catch { continue; }
      if (run.dead) { r.dispose(); return; }
      if (who.kit) await r.setKit(who.kit); if (!who.kit?.body) r.setBody?.(bodyFor(who.name || 'rider'));
      const S = STEP[who.place] || STEP[1];
      r.group.position.set(S.x, .12 + S.h, .1);
      r.group.traverse((o) => { if (o.isMesh) { o.castShadow = true; } });
      r.place = who.place; r.update(p0.set(S.x, .12 + S.h, .1), fwd, 0, 0, 0);
      scene.add(r.group); riders.push(r);
      if (who.place === 1) r.emote('armsUp'); else r.emote('wave');
    }
    capEl.textContent = sc.caption || ''; subEl.textContent = sc.sub || '';
  }
  const capEl = document.getElementById('cerCaption'), subEl = document.getElementById('cerSub');
  let k = 0, t0 = performance.now(), sceneT = 0, sceneAt = t0, last = t0, raf = 0;
  await stageScene(spec.scenes[0]);
  t0 = sceneAt = last = performance.now();
  const frame = (now) => {
    if (run.dead) return;
    raf = requestAnimationFrame(frame);
    const dt = Math.min(.1, (now - last) / 1000); last = now; sceneT = (now - sceneAt) / 1000;   // (the wall clock: a slow frame rate doesn't stretch it)
    const sc = spec.scenes[k];
    if (sceneT > (sc.durS || CEREMONY.podiumS) && k < spec.scenes.length - 1) { k++; sceneAt = now; stageScene(spec.scenes[k]); }
    const t = (now - t0) / 1000, a = -.45 + .9 * Math.min(1, t / 12);
    cam.position.set(Math.sin(a) * 8.4, 2.2 + .2 * Math.sin(t * .4), Math.cos(a) * 8.4); cam.lookAt(0, 1.05, 0);
    for (const r of riders) {
      const S = STEP[r.place] || STEP[1];
      r.update(p0.set(S.x, .12 + S.h, .1), fwd, 0, 0, dt);
      if (!r.emoting) r.emote(r.place === 1 ? 'armsUp' : 'wave');
    }
    for (let i = 0; i < N; i++) { pos[i * 3 + 1] -= vel[i] * dt; pos[i * 3] += Math.sin(t * 2 + i) * .004; if (pos[i * 3 + 1] < 0) pos[i * 3 + 1] = 6; }
    cg.attributes.position.needsUpdate = true;
    renderer.render(scene, cam);
  };
  raf = requestAnimationFrame(frame);
  return () => {
    cancelAnimationFrame(raf);
    for (const r of riders) r.dispose();
    for (const o of owned) o.dispose?.();
    scene.background?.dispose?.();
    renderer.dispose();
  };
}
