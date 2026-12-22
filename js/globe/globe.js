// [globe, 16 Dec 2026] The menu's globe (owner: "an aesthetically appealing way to navigate the routes by using a globe with
// countries and regions"; the mock's "Atlas is my preferred style"). Draws only: the countries you can ride stand up as plates
// in the accent colour, the rest is quiet; labels (buttons) over it; a tour's line from stage to stage; the picked route as a
// ribbon standing on the globe, its height the climbing and its colour the gradient. What's on it and what a tap does is
// js/app/globe-menu.js's. Côte des Brumes is the home island: invented, out in the mid-Atlantic, far larger than life.
// Data: routes/globe/ (tools/globe/). Its own small WebGL context, freed when a ride starts (dispose).
import * as T from '../../vendor/three.js';
import { Line2 } from '../../vendor/addons/lines/Line2.js';
import { LineGeometry } from '../../vendor/addons/lines/LineGeometry.js';
import { LineMaterial } from '../../vendor/addons/lines/LineMaterial.js';
import { RAD, cl, mix, xyz, toLatLon, ISLE, HOME, inRings, lonTo, gradeColour } from './geo.js';

const LOOK = {
  light: { sea: '#bcd3e1', shore: '#dceaf2', land: '#fbfbf8', rim: '#a9c6d8', acc: '#2563eb', home: '#d9982f', border: '#9aa3a8' },
  dark: { sea: '#1f2f37', shore: '#2f4650', land: '#5c5c57', rim: '#5a7078', acc: '#7aa9f5', home: '#e0ad55', border: '#1f1f1e' },
};
// (three's colours are kept as written: its colour management, which the 3D worlds use, would turn them to linear light)
const rgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);
const paint = (c, hex) => c.setRGB(...rgb(hex), T.LinearSRGBColorSpace);
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2);

const COMMON = `precision highp float;uniform sampler2D rel;uniform vec3 sun,sea,shore,landC,rim,acc,home,eye;varying vec3 P;varying vec2 uvw;
float aa(float v,float e){float w=fwidth(v)*.75+.002;return smoothstep(e-w,e+w,v);}
vec3 finish(vec3 c){vec3 n=normalize(P);c*=.82+.2*clamp(dot(n,normalize(sun+normalize(eye)*.6)),0.,1.);
 float f=pow(1.-clamp(dot(n,normalize(eye-P)),0.,1.),3.);return mix(c,rim,f*.45);}`;
const PASS = 'varying vec3 P;varying vec2 uvw;void main(){P=position;uvw=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}';

let shapes = null;   // (kept: coming back from a ride draws at once)
async function loadShapes() {
  if (shapes) return shapes;
  const r = await fetch('routes/globe/shapes.bin.gz');
  if (!r.ok) throw new Error(`the globe's shapes: ${r.status}`);
  let b = new Uint8Array(await r.arrayBuffer());
  if (b[0] === 0x1f && b[1] === 0x8b) b = new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  const n = new DataView(b.buffer).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(b.subarray(4, 4 + n)));
  let o = 4 + n;
  const ll = new Int16Array(b.buffer, o, head.nv * 2); o += head.nv * 4;
  const borders = new Int16Array(b.buffer, o, head.nb * 2); o += head.nb * 4;
  const idx = new Uint32Array(b.buffer.slice(o, o + head.ni * 4));
  const deg = new Float32Array(head.nv * 2);
  for (let i = 0; i < head.nv; i++) { deg[i * 2] = (ll[i * 2] / 32767) * 360; deg[i * 2 + 1] = (ll[i * 2 + 1] / 32767) * 90; }
  return (shapes = { parts: head.parts, deg, borders, idx });
}

/**
 * A globe on `canvas`, its labels in `labels` (an empty, positioned element over it). onRegion(key): a country tapped;
 * onLevel('in' key | 'out'): zoomed by hand into a region, or back out. Throws without WebGL.
 */
export async function createGlobe({ canvas, labels, light = false, onRegion = () => {}, onZoomIn = () => {}, onZoomOut = () => {}, calm = false }) {
  const S = await loadShapes();
  const gl = new T.WebGLRenderer({ canvas, antialias: true, alpha: true });
  gl.outputColorSpace = T.LinearSRGBColorSpace;
  const sc = new T.Scene(), cam = new T.PerspectiveCamera(35, 1, 0.01, 20);
  const tex = (u) => new T.TextureLoader().loadAsync(u).then((t) => { t.anisotropy = Math.min(8, gl.capabilities.getMaxAnisotropy()); return t; });
  let rel, isle;
  try { [rel, isle] = await Promise.all(['routes/globe/relief.webp', 'routes/globe/island.webp'].map(tex)); } catch (err) { gl.dispose(); gl.forceContextLoss(); throw err; }
  rel.wrapS = T.RepeatWrapping;
  const v3 = () => ({ value: new T.Vector3() });
  const U = { rel: { value: rel }, sun: v3(), sea: v3(), shore: v3(), landC: v3(), rim: v3(), acc: v3(), home: v3(), eye: v3() };

  // ---------- the sea, the land, the island ----------
  sc.add(new T.Mesh(new T.SphereGeometry(1, 128, 80), new T.ShaderMaterial({ uniforms: U, vertexShader: PASS, fragmentShader: `${COMMON}void main(){
    float s=texture2D(rel,uvw).r;vec3 c=mix(sea,shore,smoothstep(.35,1.,s)*.75);
    float q=(1.-s)*10.,l=abs(fract(q)-.5),b=1.-smoothstep(.05,.05+fwidth(q)*1.2+.02,.5-l);   // (the rings off the shore)
    c=mix(c,shore,b*smoothstep(.3,.8,s)*.55*smoothstep(1.2,.2,fwidth(q)));
    c=mix(c,shore*1.12,aa(s,.982)*.6);gl_FragColor=vec4(finish(c),1.);}` })));
  const plates = {};
  for (const [key, p] of Object.entries(S.parts)) {
    let walls = 0; if (key !== 'land') for (let i = 1; i < p.rings.length; i += 2) walls += p.rings[i];
    const n = p.vn + walls * 4, pos = new Float32Array(n * 3), uv = new Float32Array(n * 2), a = new Float32Array(n * 2), idx = new Uint32Array(p.in + walls * 6);
    for (let i = 0; i < p.vn; i++) {
      const lo = S.deg[(p.v0 + i) * 2], la = S.deg[(p.v0 + i) * 2 + 1];
      pos.set(xyz(la, lo), i * 3); uv[i * 2] = lo / 360 + 0.5; uv[i * 2 + 1] = la / 180 + 0.5; a[i * 2] = 1;
    }
    idx.set(S.idx.subarray(p.i0, p.i0 + p.in));
    for (let r = 0, o = p.vn, q = p.in; walls && r < p.rings.length; r += 2) {   // (a plate's sides: each edge of its outline a quad)
      const s = p.rings[r], c = p.rings[r + 1];
      for (let j = 0; j < c; j++) {
        const A = s + j, B = s + ((j + 1) % c);
        [[A, 1], [B, 1], [A, 0], [B, 0]].forEach(([e, h], m) => { pos.copyWithin((o + m) * 3, e * 3, e * 3 + 3); uv.copyWithin((o + m) * 2, e * 2, e * 2 + 2); a[(o + m) * 2] = h; a[(o + m) * 2 + 1] = 1; });
        idx.set([o, o + 2, o + 1, o + 1, o + 2, o + 3], q); o += 4; q += 6;
      }
    }
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('uv', new T.BufferAttribute(uv, 2)); g.setAttribute('a', new T.BufferAttribute(a, 2)); g.setIndex(new T.BufferAttribute(idx, 1));
    const u = { lift: { value: 0.002 }, feat: { value: 0 }, hot: { value: 0 } };
    const m = new T.Mesh(g, new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { ...U, ...u },
      vertexShader: 'attribute vec2 a;uniform float lift;varying vec3 P;varying vec2 uvw;varying float sd;void main(){uvw=uv;sd=a.y;P=position*(1.+mix(-.004,lift,a.x));gl_Position=projectionMatrix*modelViewMatrix*vec4(P,1.);}',
      fragmentShader: `${COMMON}uniform float feat,hot;varying float sd;void main(){float sh=(texture2D(rel,uvw).g-.5)*1.2;vec3 c=landC*(1.+sh*.35);
        c=mix(c,acc,feat*.5+hot*.25);if(sd>.5)c*=.62;gl_FragColor=vec4(finish(c),1.);}` }));
    m.frustumCulled = false; sc.add(m); plates[key] = { u, lift: 0.002, hot: 0 };
  }
  const borders = (() => {
    const a = new Float32Array(S.borders.length * 1.5);
    for (let i = 0; i < S.borders.length / 2; i++) a.set(xyz((S.borders[i * 2 + 1] / 32767) * 90, (S.borders[i * 2] / 32767) * 360, 1.0026), i * 3);
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(a, 3));
    const l = new T.LineSegments(g, new T.LineBasicMaterial({ transparent: true, opacity: 0.35, depthWrite: false })); l.frustumCulled = false; sc.add(l); return l;
  })();
  {
    const g = new T.PlaneGeometry(1, 1, 16, 16), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) p.setXYZ(i, ...xyz(ISLE.lat + p.getY(i) * ISLE.h, ISLE.lon + p.getX(i) * ISLE.w, 1.0035));
    const m = new T.Mesh(g, new T.ShaderMaterial({ transparent: true, uniforms: { ...U, pic: { value: isle } }, vertexShader: PASS,
      fragmentShader: `${COMMON}uniform sampler2D pic;void main(){vec4 q=texture2D(pic,uvw);float g=dot(q.rgb,vec3(.3,.55,.15));
        vec3 c=mix(mix(landC,home,.62)*(.7+.52*g),q.rgb,.14);c=mix(shore,c,smoothstep(.8,1.,q.a));gl_FragColor=vec4(finish(c),q.a);}` }));
    m.frustumCulled = false; sc.add(m);
  }
  sc.add(new T.Mesh(new T.SphereGeometry(1.16, 64, 40), new T.ShaderMaterial({ side: T.BackSide, transparent: true, depthWrite: false, uniforms: U, vertexShader: PASS,
    fragmentShader: 'uniform vec3 rim,eye;varying vec3 P;void main(){float b=length(cross(eye,normalize(P-eye)));gl_FragColor=vec4(rim,pow(smoothstep(1.14,.99,b),2.4)*.6);}' })));

  // ---------- the camera ----------
  const V = { lat: 30, lon: -30, alt: 3, tilt: 0 }, vel = { x: 0, y: 0 }, off = { y: 0 };
  let W = 1, H = 1, padT = 56, padB = 16, fly = null, dirty = true, idle = 0, level = 'world', featured = new Set(), region = new Set(), faded = new Set(), hover = null, groupOf = (k) => k, stepped = false, baseAlt = 0, held = 0, raf = 0, dead = false, shown = true;
  const focal = () => H / 2 / Math.tan((cam.fov / 2) * RAD);
  const room = () => Math.min(W, H - padT - padB);
  const worldAlt = () => cl(Math.sqrt(1 + (focal() / (room() * 0.47)) ** 2) - 1, 1.2, 7);
  /** How high to fly so a circle of `deg` (radius, at the globe's centre) fits with room for its labels. */
  const fitAlt = (deg) => cl((Math.tan(deg * RAD) * focal()) / Math.max(60, room() / 2 - 44), 0.12, 2.2);
  /** Where to look, and how high, so these spots and their labels fill the view's own shape; at least `minDeg` round the middle. */
  function fitSpots(spots, minDeg) {
    const la = spots.map((s) => s[0]), lo = spots.map((s) => lonTo(spots[0][1], s[1])), [a0, a1, o0, o1] = [Math.min(...la), Math.max(...la), Math.min(...lo), Math.max(...lo)];
    const at = [(a0 + a1) / 2, (o0 + o1) / 2], dy = Math.max(minDeg, (a1 - a0) / 2), dx = Math.max(minDeg, (o1 - o0) / 2) * Math.cos(at[0] * RAD);
    const need = (d, half) => { const r = Math.min(d, 75) * RAD; return (Math.sin(r) * focal()) / Math.max(60, half) - 1 + Math.cos(r); };
    return { at, alt: cl(Math.max(need(dx, W / 2 - 62), need(dy, (H - padT - padB) / 2 - 40)), 0.16, worldAlt() * 0.82) };
  }
  function flyTo(lat, lon, alt, tilt = 0, ms = 1500) {
    const from = { ...V }, to = { lat: cl(lat, -78, 78), lon: lonTo(from.lon, lon), alt, tilt };
    const a = xyz(from.lat, from.lon), b = xyz(lat, lon), ang = Math.acos(cl(a[0] * b[0] + a[1] * b[1] + a[2] * b[2], -1, 1)) / RAD;
    fly = { from, to, t: 0, hump: cl(ang / 55, 0, 1.2) * Math.max(0, Math.log(2.4 / Math.max(from.alt, alt))) * 0.8,
      ms: calm ? 1 : ms * (0.55 + cl(ang / 90, 0, 1) * 0.6 + Math.abs(Math.log(alt / from.alt)) * 0.12) };
    vel.x = vel.y = 0; idle = 0; dirty = true;
  }
  function place() {
    const u = new T.Vector3(...xyz(V.lat, V.lon)), e = new T.Vector3(-Math.sin(V.lon * RAD), 0, -Math.cos(V.lon * RAD)), n = new T.Vector3().crossVectors(u, e), a = V.tilt * RAD;
    cam.position.copy(u).addScaledVector(u, V.alt * Math.cos(a)).addScaledVector(n, -V.alt * Math.sin(a));
    cam.up.copy(n).multiplyScalar(Math.cos(a)).addScaledVector(u, Math.sin(a)); cam.lookAt(u);
    cam.near = Math.max(0.004, V.alt * 0.1); cam.far = V.alt + 4; cam.setViewOffset(W, H, 0, off.y, W, H); cam.updateMatrixWorld();
    U.eye.value.copy(cam.position); U.sun.value.set(...xyz(cl(V.lat + 25, -70, 70), V.lon - 30));
  }

  // ---------- labels: pushed apart, each tied to its spot ----------
  let pins = [], lastP = 0;
  const tmp = new T.Vector3();
  const div = (c) => { const d = document.createElement('div'); d.className = c; return d; };
  /** pins: [{ key, at: [lat, lon], html, cls, label, region, far, flat, onPick }] (flat: sits on its land, no spot and line) */
  function setPins(list) {
    const old = new Map(pins.map((p) => [p.key, p]));
    pins = list.map((n) => {
      const p = { ...n, v: new T.Vector3(...xyz(...n.at, 1.012)) }, o = old.get(n.key);
      if (o) { old.delete(n.key); Object.assign(p, { el: o.el, tk: o.tk, ld: o.ld, x: o.x, y: o.y, ox: o.ox, oy: o.oy, dn: o.dn, was: o.was }); } else {
        p.el = document.createElement('button'); p.el.type = 'button'; p.tk = div('gp-tick'); p.ld = div('gp-lead'); labels.append(p.ld, p.tk, p.el);
      }
      p.el.className = `gp-pin ${p.cls || ''}`; p.tk.className = `gp-tick ${p.cls || ''}`;
      if (p.was !== p.html) { p.el.innerHTML = p.html; p.was = p.html; }
      p.el.onclick = () => p.onPick?.();
      p.el.onpointerenter = () => { hover = p.region || null; dirty = true; }; p.el.onpointerleave = () => { hover = null; dirty = true; };
      return p;
    });
    for (const o of old.values()) { o.el.remove(); o.tk.remove(); o.ld.remove(); }
    for (const p of pins) { p.w = p.el.offsetWidth; p.h = p.el.offsetHeight; }
    dirty = true;
  }
  function placePins() {
    const live = [];
    for (const p of pins) {
      tmp.copy(p.v).project(cam); p.ax = ((tmp.x + 1) / 2) * W; p.ay = ((1 - tmp.y) / 2) * H;
      const ok = p.v.dot(cam.position) > (p.flat ? 0.3 * cam.position.length() : 1.03) && !(p.far && V.alt < 0.75) && p.ax > -20 && p.ax < W + 20 && p.ay > 10 && p.ay < H + 10;
      p.el.style.visibility = ok ? '' : 'hidden'; p.tk.style.visibility = p.ld.style.visibility = ok && !p.flat ? '' : 'hidden';
      if (ok) live.push(p); else p.x = null;
    }
    for (const p of live) {   // (near others: the lower ones hang under their spot, the rest stand over it)
      let n = 0, my = 0, mx = 0;
      for (const q of live) if (Math.hypot(q.ax - p.ax, (q.ay - p.ay) * 1.4) < 150) { n++; my += q.ay; mx += q.ax; }
      p.dn = n > 1 && p.ay > my / n + (p.dn ? -5 : 5);
      p.tx = p.ax - p.w / 2 + (n > 1 ? (p.ax - mx / n) * 0.9 : 0); p.ty = p.dn ? p.ay + 14 : p.ay - p.h - 14;
      if (p.flat) { p.tx = p.ax - p.w / 2; p.ty = p.ay - p.h / 2; }
    }
    const lo = 6, hi = W - 6, tp = padT, bt = H - 6;
    for (let k = 0; k < 60; k++) {
      for (let i = 0; i < live.length; i++) for (let j = i + 1; j < live.length; j++) {
        const a = live[i], b = live[j], ox = Math.min(a.tx + a.w, b.tx + b.w) - Math.max(a.tx, b.tx) + 6, oy = Math.min(a.ty + a.h, b.ty + b.h) - Math.max(a.ty, b.ty) + 6;
        if (ox <= 0 || oy <= 0) continue;
        if (k > 18 || oy < ox * 0.8) { const s = (a.ay <= b.ay ? -1 : 1) * oy * 0.26; a.ty += s; b.ty -= s; } else { const s = (a.ax <= b.ax ? -1 : 1) * ox * 0.26; a.tx += s; b.tx -= s; }
      }
      for (const p of live) { p.tx = cl(p.tx, lo, Math.max(lo, hi - p.w)); p.ty = cl(p.ty, tp, Math.max(tp, bt - p.h));
        const zx = p.tx + p.w - (W - 62), zy = p.ty + p.h - (H - 108);   // (clear of the zoom buttons)
        if (padB < 40 && zx > 0 && zy > 0) { if (zy < zx) p.ty -= zy; else p.tx -= zx; } }
    }
    const now = performance.now(), q = calm ? 1 : 1 - Math.exp(-Math.min(120, now - lastP) * 0.016);
    lastP = now;
    let moving = false;
    for (const p of live) {
      if (p.x == null) { p.x = p.tx; p.y = p.ty; p.ox = p.ax; p.oy = p.ay; }
      p.x += p.ax - p.ox; p.y += p.ay - p.oy; p.ox = p.ax; p.oy = p.ay;
      p.x += (p.tx - p.x) * q; p.y += (p.ty - p.y) * q;
      if (Math.abs(p.tx - p.x) + Math.abs(p.ty - p.y) > 0.4) moving = true;
      p.el.style.transform = `translate(${p.x.toFixed(1)}px,${p.y.toFixed(1)}px)`; p.tk.style.transform = `translate(${p.ax.toFixed(1)}px,${p.ay.toFixed(1)}px)`;
      const cx = cl(p.ax, p.x + 12, p.x + p.w - 12), cy = p.y + p.h / 2 < p.ay ? p.y + p.h : p.y, dx = p.ax - cx, dy = p.ay - cy;
      p.ld.style.width = `${Math.hypot(dx, dy).toFixed(1)}px`; p.ld.style.transform = `translate(${cx.toFixed(1)}px,${cy.toFixed(1)}px) rotate(${Math.atan2(dy, dx).toFixed(3)}rad)`;
    }
    return moving;
  }

  // ---------- a tour's line, a route's ribbon ----------
  const lines = new T.Group(), rib = new T.Group();
  sc.add(lines, rib);
  const empty = (g) => { for (const o of [...g.children]) { o.geometry.dispose(); o.material.dispose(); g.remove(o); } };
  const fat = (pts, hex, width, order, dash = 0) => {
    const g = new LineGeometry(); g.setPositions(pts);
    const m = new LineMaterial({ linewidth: width, transparent: true, depthWrite: false, dashed: !!dash });
    paint(m.color, hex); if (dash) { m.dashSize = dash / 14; m.gapSize = dash / 10; }
    m.resolution.set(W, H);
    const l = new Line2(g, m); l.computeLineDistances(); l.frustumCulled = false; l.renderOrder = order; l.run = dash; return l;
  };
  /** stops: [[lat, lon], …] joined in order by arcs over the globe; null clears it. */
  function setLine(stops) {
    empty(lines); dirty = true;
    const pts = []; let L = 0, last = null;
    (stops || []).forEach((b, i, all) => {
      if (!i) return;
      const A = new T.Vector3(...xyz(...all[i - 1])), B = new T.Vector3(...xyz(...b)), w = A.angleTo(B);
      if (w < 1e-5) return;
      for (let k = 0; k <= 40; k++) {
        const t = k / 40, v = A.clone().multiplyScalar(Math.sin((1 - t) * w)).addScaledVector(B, Math.sin(t * w)).normalize().multiplyScalar(1.012 + Math.sin(t * Math.PI) * w * 0.38);
        if (last) L += v.distanceTo(last); last = v; pts.push(v.x, v.y, v.z);
      }
    });
    if (pts.length < 6) return;
    lines.add(fat(pts, '#ffffff', 6, 5), fat(pts, '#e2483d', 3.5, 6));
    if (!calm) lines.add(fat(pts, '#ffffff', 1.4, 7, L));
  }
  let grow = 1, ribKey = null;
  /** t: [[lat, lon, metres], …] along the route; returns the ribbon's middle [lat, lon], where to look. */
  function setRibbon(t, key = null) {
    if (key && key === ribKey) return null;
    empty(rib); ribKey = key; dirty = true;
    if (!t || t.length < 3) return null;
    const [la, lo] = t[0], k = Math.cos(la * RAD), x = t.map((p) => (p[1] - lo) * k), y = t.map((p) => p[0] - la), z = t.map((p) => p[2]);
    const mm = (a) => [Math.min(...a), Math.max(...a)], [x0, x1] = mm(x), [y0, y1] = mm(y), [z0, z1] = mm(z), s = 0.044 / Math.max(x1 - x0, y1 - y0, 1e-6), hz = (0.019 * cl((z1 - z0) / 700, 0.12, 1)) / Math.max(z1 - z0, 1);
    const O = new T.Vector3(...xyz(la, lo)), E = new T.Vector3(-Math.sin(lo * RAD), 0, -Math.cos(lo * RAD)), N = new T.Vector3().crossVectors(O, E);
    const at = (i, h) => O.clone().addScaledVector(E, x[i] * s).addScaledVector(N, y[i] * s).normalize().multiplyScalar(1.012 + h);
    const pos = [], col = [], a = [], top = [], idx = [], n = t.length - 1;
    for (let i = 0; i <= n; i++) {
      const b = at(i, 0), u = at(i, 0.004 + (z[i] - z0) * hz), c = rgb(gradeColour(t, i));
      pos.push(b.x, b.y, b.z, u.x, u.y, u.z); col.push(...c, ...c); a.push(i / n, 0, i / n, 1); top.push(u.x, u.y, u.z);
      if (i < n) { const j = i * 2; idx.push(j, j + 2, j + 1, j + 1, j + 2, j + 3); }
    }
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('tint', new T.Float32BufferAttribute(col, 3)); g.setAttribute('a', new T.Float32BufferAttribute(a, 2)); g.setIndex(idx);
    const c1 = new T.Mesh(g, new T.ShaderMaterial({ side: T.DoubleSide, transparent: true, uniforms: { g: { value: 1 } },
      vertexShader: 'attribute vec3 tint;attribute vec2 a;varying vec3 c;varying vec2 q;void main(){c=tint;q=a;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader: 'uniform float g;varying vec3 c;varying vec2 q;void main(){if(q.x>g)discard;gl_FragColor=vec4(c,.45+.45*q.y);}' }));
    c1.frustumCulled = false;
    const l = fat(top, '#ffffff', 3.2, 3); l.n = n; rib.add(c1, l); grow = calm ? 1 : 0;
    return [la + (((y0 + y1) / 2) * s) / RAD, lo + (((x0 + x1) / 2) * s) / RAD / k];
  }

  // ---------- the hand: drag, pinch, tap ----------
  const ptr = new Map(), ray = new T.Raycaster(), ball = new T.Sphere(new T.Vector3(), 1.004);
  let moved = 0, pinch = 0, lastT = 0;
  const here = (k) => level === 'region' && region.has(k);
  function hit(x, y) {
    ray.setFromCamera(new T.Vector2((x / W) * 2 - 1, 1 - (y / H) * 2), cam);
    const p = ray.ray.intersectSphere(ball, new T.Vector3());
    if (!p) return null;
    const [la, lo] = toLatLon(p);
    if (featured.has(HOME) && Math.abs(la - ISLE.lat) < ISLE.h / 2 && Math.abs(lo - ISLE.lon) < ISLE.w / 2) return HOME;
    for (const k of featured) { const q = S.parts[k]; if (q && inRings(q, S.deg, la, lo)) return k; }
    return null;
  }
  function zoom(f) {
    if (performance.now() < held) return;   // (just stepped a level: the flight there first)
    const w = worldAlt(); fly = null; idle = 0; dirty = true;
    V.alt = cl(V.alt * f, 0.1, w * 1.1); V.tilt = 42 * cl(1 - V.alt / 0.9, 0, 1);
    // (stepped: world, continent, region, one at a time, from how high the level itself is seen)
    const out = level !== 'world' && V.alt > (stepped ? Math.min(w, baseAlt * 1.5) : w * 0.72), into = level !== 'region' && V.alt < (level === 'continent' ? baseAlt * 0.55 : w * (stepped ? 0.6 : 0.32));
    if ((out || into) && stepped) held = performance.now() + 900;
    if (out) onZoomOut(); else if (into) onZoomIn(V.lat, V.lon);
  }
  const on = (type, fn, o) => canvas.addEventListener(type, fn, o);
  on('pointerdown', (e) => { canvas.setPointerCapture?.(e.pointerId); ptr.set(e.pointerId, [e.offsetX, e.offsetY]); moved = ptr.size > 1 ? 99 : 0; fly = null; vel.x = vel.y = 0; idle = 0; pinch = 0; });
  on('pointermove', (e) => {
    const p = ptr.get(e.pointerId);
    if (!p) { if (e.pointerType === 'mouse') { const h = hit(e.offsetX, e.offsetY), g = h && groupOf(h); if (g !== hover) { hover = g; canvas.style.cursor = h && !here(h) ? 'pointer' : ''; dirty = true; } } return; }
    const dx = e.offsetX - p[0], dy = e.offsetY - p[1];
    ptr.set(e.pointerId, [e.offsetX, e.offsetY]); moved += Math.abs(dx) + Math.abs(dy);
    if (ptr.size === 2) { const [a, b] = [...ptr.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) zoom(pinch / d); pinch = d; return; }
    const k = Math.min(0.6, (V.alt * 33) / H);
    vel.x = (-dx * k) / Math.max(0.3, Math.cos(V.lat * RAD)); vel.y = dy * k; V.lon += vel.x; V.lat = cl(V.lat + vel.y, -80, 80); lastT = performance.now(); dirty = true;
  });
  const up = (e) => {
    if (!ptr.delete(e.pointerId)) return;
    pinch = 0; if (performance.now() - lastT > 60) vel.x = vel.y = 0;
    if (e.type === 'pointerup' && moved < 8) { vel.x = vel.y = 0; const h = hit(e.offsetX, e.offsetY); if (h && !here(h)) onRegion(h); }
  };
  on('pointerup', up); on('pointercancel', up); on('pointerleave', () => { hover = null; dirty = true; });
  on('wheel', (e) => { if (!e.ctrlKey && !e.metaKey) return; e.preventDefault(); zoom(Math.exp(cl(e.deltaY, -40, 40) * 0.008)); }, { passive: false });   // (a plain wheel scrolls the page; a pinch on a trackpad is ctrl + wheel)

  // ---------- the frame ----------
  let pt = performance.now(), odd = false;
  function tick(now) {
    if (dead) return;
    raf = requestAnimationFrame(tick);
    const dt = cl(now - pt, 0, 50); pt = now;
    if (!shown || !W || !H) return;
    idle += dt;
    if (fly) {
      fly.t += dt / fly.ms;
      const t = ease(Math.min(1, fly.t)), a = fly.from, b = fly.to;
      V.lat = mix(a.lat, b.lat, t); V.lon = mix(a.lon, b.lon, t); V.tilt = mix(a.tilt, b.tilt, t); V.alt = Math.exp(mix(Math.log(a.alt), Math.log(b.alt), t) + Math.sin(Math.PI * t) * fly.hump);
      if (fly.t >= 1) { fly = null; V.lon = lonTo(0, V.lon); idle = 0; } dirty = true;
    } else if (!ptr.size && Math.abs(vel.x) + Math.abs(vel.y) > 0.002) { V.lon += vel.x; V.lat = cl(V.lat + vel.y, -80, 80); vel.x *= 0.94; vel.y *= 0.94; idle = 0; dirty = true; } else if (level === 'world' && !ptr.size && !hover && !calm && idle > 4000 && idle < 64000) {   // (turns slowly for a minute, then rests: the menu may stay open)
      V.lon += dt * 0.0024; if ((odd = !odd)) dirty = true;
    }
    const q = 1 - Math.exp(-dt * 0.008), oy = (padB - padT) / 2;
    if (Math.abs(oy - off.y) > 0.5) { off.y += (oy - off.y) * q; dirty = true; }
    for (const [k, p] of Object.entries(plates)) {
      const f = k !== 'land' && featured.has(k) ? (faded.has(k) ? 0.22 : 1) : 0, hot = !f ? 0 : region.has(k) ? 0.2 : hover && (hover === k || hover === groupOf(k)) ? 1 : 0, L = 0.002 + f * 0.011 * (1 + hot * 0.7) * cl(V.alt * 1.1, 0.12, 1);
      if (Math.abs(L - p.lift) > 1e-5 || Math.abs(hot - p.hot) > 0.01) { p.lift += (L - p.lift) * q * 1.4; p.hot += (hot - p.hot) * q * 1.4; dirty = true; }
      p.u.lift.value = p.lift; p.u.hot.value = p.hot;
      p.f ??= f; if (Math.abs(f - p.f) > 0.004) { p.f += (f - p.f) * q * 1.4; dirty = true; } p.u.feat.value = p.f;
    }
    if (rib.children.length) {
      if (grow < 1 && !fly) { grow = Math.min(1, grow + dt / 1300); dirty = true; }
      rib.children[0].material.uniforms.g.value = grow; rib.children[1].geometry.instanceCount = Math.max(1, Math.floor(rib.children[1].n * grow)); rib.visible = grow > 0.01;
    }
    for (const l of lines.children) if (l.run) { l.material.dashOffset -= dt * l.run * 0.00022; dirty = true; }
    if (!dirty) return;
    dirty = false; place(); gl.render(sc, cam); if (placePins()) dirty = true;
  }
  function resize() {
    const w = canvas.parentElement.clientWidth, h = canvas.parentElement.clientHeight;
    if (!w || !h) { W = 0; return; }
    const first = W <= 1; W = w; H = h;
    gl.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); gl.setSize(W, H, false); cam.aspect = W / H;
    for (const g of [lines, rib]) for (const l of g.children) l.material.resolution?.set(W, H);
    if (level === 'world') { if (fly) fly.to.alt = worldAlt(); else V.alt = worldAlt(); }
    if (first) off.y = (padB - padT) / 2;
    for (const p of pins) { p.w = p.el.offsetWidth; p.h = p.el.offsetHeight; }
    dirty = true;
  }
  function theme(isLight) {
    const l = LOOK[isLight ? 'light' : 'dark'];
    for (const [k, c] of [['sea', l.sea], ['shore', l.shore], ['landC', l.land], ['rim', l.rim], ['acc', l.acc], ['home', l.home]]) U[k].value.set(...rgb(c));
    paint(borders.material.color, l.border); dirty = true;
  }
  const ro = new ResizeObserver(resize); ro.observe(canvas.parentElement);
  const io = typeof IntersectionObserver === 'function' ? new IntersectionObserver((es) => { shown = es.at(-1).isIntersecting; if (shown) dirty = true; }) : null; io?.observe(canvas);
  theme(light); resize(); raf = requestAnimationFrame(tick);

  return {
    setPins, setLine, setRibbon, theme, resize, zoom, flyTo,
    /** The countries that can be ridden, those being looked at, those drawn faint, and what lights up together under the mouse. */
    setRegions(keys, at = [], faint = [], group = (k) => k) { featured = new Set(keys); region = new Set(at); faded = new Set(faint); groupOf = group; dirty = true; },
    /** 'world' | 'continent' | 'region': what a drag, a zoom and the idle turn do. `steps`: zooming by hand goes a level at a time (Routes). */
    setLevel(l, steps = false) { level = l; stepped = steps; canvas.style.touchAction = l === 'world' ? 'pan-y' : 'none'; },   // (the whole world: a finger up or down scrolls the page)
    setPad(top, bottom) { padT = top; padB = bottom; dirty = true; },
    /** Back to the whole world, turned to [lat, lon] (or left where it is). */
    world(at = null, ms = 1500) { flyTo(cl((at?.[0] ?? V.lat) * 0.75, -12, 34), at?.[1] ?? V.lon, worldAlt(), 0, ms); },
    /** A circle of `deg` round a spot. */
    frame(at, deg, tilt = 0, ms) { flyTo(at[0], at[1], fitAlt(deg), tilt, ms); },
    /** These spots, framed (the Routes globe's continents and regions). */
    fit(spots, { tilt = 0, minDeg = 3 } = {}) { if (!(W > 1)) resize(); const f = fitSpots(spots, minDeg); baseAlt = f.alt; flyTo(...f.at, f.alt, tilt); },
    route(at) { baseAlt = 0.3; flyTo(at[0], at[1], 0.2, 42, 1200); },
    start(at) { V.lat = cl(at[0] * 0.75, -12, 34); V.lon = at[1] - 40; V.alt = worldAlt() * 1.3; flyTo(V.lat, at[1], worldAlt(), 0, 1500); },
    get drawn() { return gl.info.render; },
    dispose() {
      dead = true; cancelAnimationFrame(raf); ro.disconnect(); io?.disconnect(); labels.replaceChildren();
      sc.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); }); rel.dispose(); isle.dispose(); gl.dispose(); gl.forceContextLoss();
    },
  };
}
