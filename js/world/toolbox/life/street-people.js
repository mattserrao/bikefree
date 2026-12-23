// People on a city's pavements: walking both ways, in ones and twos, some standing. [tokyo marquee, 19 Dec 2026] (owner: "There is a new 'people' model being used
// in this city and again, it's not good at all" — they were pegs built into the pavement's own model, and appeared with it at 80 m)
//
// [second pass, 19 Dec] "Too few people, all walking alike": a zone's `jog` (runners per 100 m: the palace loop), and people where the street's own things ask for them — sitting on its benches and at its
// café tables, waiting at stops and crossings, standing round a bar's crates (spots: plan from tokyo-street.js). In the rain the walkers put up umbrellas (one more draw).
//
// [pittsburgh showcase, second polish, 22 Dec 2026] "smooth": nobody comes, goes or turns about within a frame. Each walks between two points of his own stretch where the way is clear (walls, the carriageway; he steps round
// what stands in it), turns over a second at each end; those off screen take no place in the pool, and its reach eases. With it dogs on leads, prams, strollers and striders; "skate": [from, to], the ring of ice m from the rink's middle.
//
//   "streetPeople": { "zones": [{ fromM, toM, side?: 'left' | 'right', per100: n, walk?: [from, to] (m from the kerb) }], "look": randomLook's options }
//
// The game's own figures, drawn as the race's crowd is at its hand-off (figures/person-light.js): one light at every distance, so nobody brightens as you come near;
// they dissolve in at the reach's edge, 110 m off, where a person is a few pixels tall. One pool, two levels of detail, kept round the camera.
import { Crowd, CLIP, clipRate, randomLook, dogLook } from './figures/people.js';
import { inView } from '../core/in-view.js';
import { randomSequence } from '../core/random.js';
import * as THREE from '../../../../vendor/three.js';

export class StreetPeople {
  constructor(parent, landscape, route, uTime, cfg, quality, { avenue = null, crowdAt = null, buildings = [], spots = [], wet = null, solids = [] } = {}) {
    this.group = new THREE.Group(); this.group.name = 'Street people'; parent.add(this.group); this.L = landscape; this.A = avenue; this.end = route.turnS || route.total; this.zones = cfg.zones || []; this.crowdAt = crowdAt;
    const [cap, reach, nearM] = { low: [26, 70, 10], balanced: [84, 115, 16], high: [130, 135, 22], ultra: [170, 150, 28] }[quality] || [84, 115, 16]; this.cap = cap; this.reach = reach;
    const smooth = this.smooth = !!cfg.smooth; this.buildings = buildings; this.solids = solids; this.near = { value: new THREE.Vector4(0, 0, 0, reach - 2) };
    this.crowd = new Crowd(this.group, { uTime, name: 'Street people', capacity: cap, nearM, farM: 45, nearCapacity: Math.ceil(cap * .5), shadows: quality !== 'low', cloth: quality !== 'low', ...(smooth ? { dogs: 8, strollers: 6 } : {}), card: { near: this.near, ease: { value: new THREE.Vector2(-2, -1) } } });
    // who they are: fixed for the whole lap, walking to and fro over 160 m of it
    const rand = randomSequence(cfg.seed ?? 77), list = this.list = [];
    for (const z of this.zones) for (const side of z.side ? [z.side === 'left' ? -1 : 1] : [-1, 1]) { const n = Math.round((z.toM - z.fromM) / 100 * z.per100);
      for (let i = 0; i < n; i++) { const s0 = z.fromM + rand() * (z.toM - z.fromM), stand = rand() < .16, dir = rand() < .5 ? 1 : -1, v = 1.05 + rand() * .5, off = (z.walk?.[0] ?? 1.7) + rand() * ((z.walk?.[1] ?? 4.4) - (z.walk?.[0] ?? 1.7)), pair = !stand && rand() < .3, phase = rand();
        // [vehicles and people plan, step 4] who walks together: a couple, friends, a parent with a child or two (one skin, the children a step behind); who stands together: two or three talking, turned to each other
        const base = { kids: .05, caps: .04, packs: .16, skirts: .24, jackets: .4, hoodies: .05, beanies: 0, ...cfg.look }, chat = stand && rand() < .45, kind = pair ? (rand() < .3 ? 'family' : 'couple') : chat ? 'chat' : 'one';
        const n2 = kind === 'family' ? 2 + (rand() < .4 ? 1 : 0) : kind === 'couple' ? 2 : kind === 'chat' ? 2 + (rand() < .35 ? 1 : 0) : 1, a0 = rand() * 6.28; let first = null;
        for (let k = 0; k < n2; k++) {
          const child = kind === 'family' && k > 0, look = randomLook(rand, kind === 'one' ? base : { ...base, kids: child ? 1 : 0, ...(child ? { skin: ['#' + first.skin.getHexString()], ...(first.hair < 5 ? { hairs: [first.hair] } : {}) } : {}) }); first ||= look;
          let ds = 0, doff = k * .62, face = false;
          if (child) { doff = k * .52; } else if (kind === 'chat') { const a = a0 + k / n2 * 6.2832; ds = Math.cos(a) * .55; doff = .55 + Math.sin(a) * .55; face = true; }
          list.push({ s0, ds, trail: child ? .35 : 0, side, dir, v, off: off + doff, stand, look, phase: (phase + k * .37) % 1, clip: stand ? (kind === 'chat' ? (k === 2 && rand() < .5 ? CLIP.idle : CLIP.chat) : rand() < .5 ? CLIP.look : CLIP.idle) : CLIP.walk, z, yaw: rand() * 6.28, face: face ? [-ds, -(doff - .55)] : null });
        } } }
    for (const z of this.zones) if (z.jog) for (let i = 0; i < Math.round((z.toM - z.fromM) / 100 * z.jog); i++) { const side = z.side === 'left' ? -1 : z.side === 'right' ? 1 : rand() < .5 ? 1 : -1; list.push({ s0: z.fromM + rand() * (z.toM - z.fromM), side, dir: rand() < .8 ? 1 : -1, v: 2.6 + rand() * .9, off: 1.5 + rand() * 1.1, lag: 0, stand: false, look: randomLook(rand, { kids: 0, caps: .3, packs: 0, skirts: 0, jackets: 0, sporty: true, ...cfg.look, shorts: cfg.look?.shorts, shirts: ['#e8532e', '#2f9fd0', '#f4f5f0', '#d8d23a', '#e05a8a', '#23262c'] }), phase: rand(), clip: CLIP.jog, z }); }
    this.fixed = spots.map((q) => ({ ...q, look: randomLook(rand, { kids: .03, caps: .05, packs: .12, skirts: .24, jackets: .45, ...cfg.look }), phase: rand() })); for (const p of this.fixed) p.rate = clipRate(p.clip) * (.8 + p.phase * .4);
    if (smooth) for (const p of list) { if (p.stand || p.clip !== CLIP.walk) continue; const r = (p.phase * 7.77) % 1, one = !p.trail && p.ds === 0; if (r < .2) { p.v = .72 + r; p.clip = CLIP.stroll; } else if (r > .8) p.v += .3;
      if (one && p.z.per100 < 40 && p.look.h > .86) { if (r > .3 && r < .37) { p.look.dog = dogLook(rand); p.clip = CLIP.leash; p.v = 1.15; } else if (r > .4 && r < .45) { p.look.stroller = new THREE.Color(['#33475e', '#7a2f36', '#4a5a48', '#8d9aa5'][Math.floor(p.phase * 3.99)]); p.clip = CLIP.push; p.v = 1.05; } } }
    if (cfg.skate) for (const p of this.fixed) if (p.ring) { const k = (p.ring.r - 4.2) / 6.2; p.ring.r = cfg.skate[0] + (cfg.skate[1] - cfg.skate[0]) * k; p.ring.v = 2.3 + 1.9 * k; p.clip = p.phase < .12 ? CLIP.idle : CLIP.stroll; p.glide = 1; }
    this.wet = wet; this.umbrellas = null;
    if (cfg.skate) for (const p of this.fixed) if (p.glide) p.rate = p.clip === CLIP.idle ? .15 : .28 + .2 * p.phase;      // (a long slow push and a glide)
    for (const p of list) p.rate = p.clip === CLIP.jog ? clipRate(CLIP.jog, p.v, p.look) : p.stand ? clipRate(p.clip) * (.8 + p.phase * .4) : clipRate(smooth ? p.clip : CLIP.walk, p.v, p.look);
    this.t = 0;
  }
  /** (smooth) Where one of them walks: from a to b (m along the route) with nothing solid in the way, and what he steps round: [{ s, w, d }]. */
  _beat(p) {
    if (!this._bg) { const G = 16, put = (g, x, z, r, q) => { for (let i = Math.floor((x - r) / G); i <= Math.floor((x + r) / G); i++) for (let j = Math.floor((z - r) / G); j <= Math.floor((z + r) / G); j++) { const k = `${i},${j}`; (g.get(k) || g.set(k, []).get(k)).push(q); } }; this._bg = new Map(); this._sg = new Map(); for (const b of this.buildings) put(this._bg, b.x, b.z, b.r, b); for (const q of this.solids) put(this._sg, q.x, q.z, 1, q); }
    const cell = (g, x, z) => g.get(`${Math.floor(x / 16)},${Math.floor(z / 16)}`) || [], inside = (x, z, pts) => { let c = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [a, b] = pts[i], [d, e] = pts[j]; if ((b > z) !== (e > z) && x < (d - a) * (z - b) / (e - b) + a) c = !c; } return c; };
    const z = p.z, at = (s, more = 0) => { const pr = this.A?.profile(s), f = this.L.frameAt(s), h = (p.side < 0 ? pr?.left : pr?.right) ?? 5, lat = p.side * (h + p.off + more); return { x: f.x - f.fz * lat, z: f.z + f.fx * lat, h, lat }; };
    const clear = (s) => { if (s < z.fromM + 2 || s > z.toM - 2 || s < 1 || s > this.end - 1 || this.crowdAt?.(s)) return false; for (const m of [-.35, .45]) { const q = at(s, m); if (cell(this._bg, q.x, q.z).some((b) => b.pts && inside(q.x, q.z, b.pts))) return false; if (m < 0) { const r = this.A?.road(q.x, q.z), e = r && this.A.profile(r.s); if (r && Math.abs(r.lat) < (r.lat < 0 ? e.left : e.right) + .3) return false; } } return true; };
    if (!clear(p.s0)) { let k = 0; while (++k < 14 && !clear(p.s0 + k * 3) && !clear(p.s0 - k * 3)); if (k >= 14) return (p.beat = { none: true }); p.s0 += clear(p.s0 + k * 3) ? k * 3 : -k * 3; }
    let a = p.s0, b = p.s0; if (!p.stand) { while (p.s0 - a < 80 && clear(a - 2)) a -= 2; while (b - p.s0 < 80 && clear(b + 2)) b += 2; if (b - a < 6) p.held = true; }
    const dodge = [], seen = new Set(); for (let s = a - 1; s <= b + 1; s += 2) { const q = at(s); for (const o of cell(this._sg, q.x, q.z)) { if (seen.has(o) || Math.hypot(o.x - q.x, o.z - q.z) > o.r + 1.6) continue; seen.add(o); const r = this.A?.road(o.x, o.z); if (!r || Math.abs(r.s - s) > 6) continue; const gap = Math.abs(q.lat) - Math.abs(r.lat), need = o.r + .42 - Math.abs(gap); if (need > 0) dodge.push({ s: r.s, w: o.r + 2.4, d: need * (gap < 0 && p.off - need > .9 ? -1 : 1) }); } }
    return (p.beat = { a, b, dodge });
  }
  tick(dt, camera, camS = null) {
    this.t += dt; const cam = camera.position || camera; this.near.value.set(cam.x, cam.y, cam.z, this.reach - 2); this.crowd.begin(cam); let n = 0; const s1 = camS ?? this.A?.road(cam.x, cam.z)?.s; if (s1 == null) { this.crowd.end(); return; }
    const R = this.reach, near = this._near ||= []; near.length = 0;
    for (const p of this.list) {
      let d = Math.abs(p.s0 - s1); d = Math.min(d, this.end - d); if (d > R + 85) continue;
      if (this.smooth) {
        const B = p.beat || this._beat(p); if (B.none) continue; let s = p.s0, dir = p.dir, turn = 0;
        if (!p.stand && !p.held) { const W = B.b - B.a, T = 1.1, H = W / p.v + T; let t = (this.t + p.phase * 2 * H) % (2 * H); const back = t >= H; if (back) t -= H; s = back ? B.b - Math.min(W, t * p.v) : B.a + Math.min(W, t * p.v); dir = back ? -1 : 1; const k = Math.max(0, Math.min(1, (t - W / p.v) / T)); turn = k * k * (3 - 2 * k) * Math.PI; }
        s += (p.ds || 0) - dir * (p.trail || 0) * Math.cos(turn); let more = 0; for (const o of B.dodge) { const u = Math.abs(s - o.s) / o.w; if (u < 1) { const v = o.d * (1 - u * u * (3 - 2 * u)) * 1.35; if (Math.abs(v) > Math.abs(more)) more = v; } }
        const pr = this.A?.profile(s), f = this.L.frameAt(s), lat = p.side * (((p.side < 0 ? pr?.left : pr?.right) ?? 5) + p.off + more), x = f.x - f.fz * lat, z = f.z + f.fx * lat, q = Math.hypot(x - cam.x, z - cam.z); if (q > R) continue; const y = this.A?.topAt(s, lat) ?? this.L.heightAt(x, z); if (!inView.sees(x, y + .9, z, 1.5)) continue;
        near.push([q, p, x, y, z, p.face ? Math.atan2(p.face[0] * f.fx - p.face[1] * p.side * f.fz, p.face[0] * f.fz + p.face[1] * p.side * f.fx) : p.stand || p.held ? p.yaw : Math.atan2(f.fx * dir, f.fz * dir) + turn]); continue;
      }
      // to and fro: 80 m out, turn, 80 m back
      let s = p.s0, dir = p.dir; if (!p.stand) { const w = (this.t * p.v + p.phase * 320) % 320; s = p.s0 + p.dir * (w < 160 ? w - 80 : 240 - w); dir = w < 160 ? p.dir : -p.dir; }
      s += (p.ds || 0) - dir * (p.trail || 0);   // (a child a step behind, whichever way they walk)
      if (s < p.z.fromM + 2 || s > p.z.toM - 2 || s < 1 || s > this.end - 1 || this.crowdAt?.(s)) continue;
      const pr = this.A?.profile(s), f = this.L.frameAt(s), lat = p.side * ((p.side < 0 ? pr?.left : pr?.right) ?? 5) + p.side * p.off, y = this.A?.topAt(s, lat) ?? this.L.heightAt(f.x - f.fz * lat, f.z + f.fx * lat), x = f.x - f.fz * lat, z = f.z + f.fx * lat, q = Math.hypot(x - cam.x, z - cam.z); if (q > R) continue;
      near.push([q, p, x, y, z, p.face ? Math.atan2(p.face[0] * f.fx - p.face[1] * p.side * f.fz, p.face[0] * f.fz + p.face[1] * p.side * f.fx) : p.stand ? p.yaw : Math.atan2(f.fx * dir, f.fz * dir)]);   // (a group talking: each turned to its middle)
    }
    for (const p of this.fixed) { if (p.ring) { const a = (p.ring.a ?? p.phase * 6.2832) + this.t * (p.ring.w ?? p.ring.v / p.ring.r); p.x = p.ring.x + Math.cos(a) * p.ring.r; p.z = p.ring.z + Math.sin(a) * p.ring.r; p.yaw = -a + (p.ring.turn || 0); }   // ([pittsburgh] skaters, round and round the ice)
      const q = Math.hypot(p.x - cam.x, p.z - cam.z); if (q <= R && (!this.smooth || inView.sees(p.x, p.y + .9, p.z, 1.5))) near.push([q, p, p.x, p.y, p.z, p.yaw]); }
    near.sort((a, b) => a[0] - b[0]);
    if (this.smooth) { const want = near.length > this.cap ? Math.max(20, near[this.cap - 1][0] - 2) : R - 2, w = this._w ?? want; this._w = want < w ? Math.max(want, w - dt * 14) : Math.min(want, w + dt * 7); this.near.value.w = this._w; }   // (the reach draws in and out at a walk)
    else if (near.length > this.cap) this.near.value.w = Math.max(20, near[this.cap - 1][0] - 2);   // (more than the pool holds: they dissolve in nearer, never pop)
    for (const [, p, x, y, z, yaw] of near) { if (n++ >= this.cap) break; this.crowd.add(p.look, x, y, z, yaw, p.held && !p.stand ? CLIP.look : p.clip, p.phase, p.held && !p.stand ? clipRate(CLIP.look) : p.rate, p.glide ? Math.min(.22, p.ring.v * p.ring.v / p.ring.r / 9.8) : 0); }
    this.crowd.end(); this.count = Math.min(n, this.cap); this._umbrellas(near);
  }
  _umbrellas(near) {
    const on = (this.wet?.value ?? 0) > .25; if (!on) { if (this.umbrellas) this.umbrellas.visible = false; return; }
    if (!this.umbrellas) {
      const P = [], N = [], C = [], tri = (a, b, c, k) => { const u = new THREE.Vector3().subVectors(b, a), v = new THREE.Vector3().subVectors(c, a), n = u.cross(v).normalize(); for (const q of [a, b, c]) { P.push(q.x, q.y, q.z); N.push(n.x, n.y, n.z); C.push(k, k, k); } }, V = (r, a, y) => new THREE.Vector3(Math.cos(a) * r, y, Math.sin(a) * r);
      for (let i = 0; i < 8; i++) { const a = i / 8 * 6.2832, b = (i + 1) / 8 * 6.2832; tri(V(0, 0, 2.18), V(.34, b, 2.09), V(.34, a, 2.09), 1); tri(V(.34, a, 2.09), V(.34, b, 2.09), V(.58, b, 1.9), .9); tri(V(.34, a, 2.09), V(.58, b, 1.9), V(.58, a, 1.9), .9); } for (let i = 0; i < 4; i++) { const a = i / 4 * 6.2832, b = (i + 1) / 4 * 6.2832; tri(V(.012, a, 1.05), V(.012, a, 2.2), V(.012, b, 2.2), .25); tri(V(.012, a, 1.05), V(.012, b, 2.2), V(.012, b, 1.05), .25); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); this.umbrellas = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .35, side: THREE.DoubleSide }), this.cap); this.umbrellas.name = 'Umbrellas'; this.umbrellas.frustumCulled = false; this.umbrellas.userData.bake = false; this.group.add(this.umbrellas); this.light?.(this.umbrellas);
    }
    const U = this.umbrellas, M = new THREE.Matrix4(), c = new THREE.Color(), COL = ['#dfe8ec', '#e9eef0', '#dfe8ec', '#1d2230', '#23262c', '#7a2f36', '#2f4f7a', '#d9c24a', '#4f7a6a', '#e3a8b8']; let n = 0; U.visible = true;
    for (const [, p, x, y, z, yaw] of near) { if (n >= this.cap) break; if (p.seat || p.clip === CLIP.jog) continue; U.setMatrixAt(n, M.makeRotationY(yaw + .3).setPosition(x + Math.cos(yaw) * .16, y, z - Math.sin(yaw) * .16)); U.setColorAt(n, c.set(COL[Math.floor(p.phase * 9.99)])); n++; } U.count = n; U.instanceMatrix.needsUpdate = true; if (U.instanceColor) U.instanceColor.needsUpdate = true;
  }
  dispose() { this.umbrellas?.geometry.dispose(); this.crowd.dispose(); this.group.removeFromParent(); }
}

/** Who the street's things have round them (the plan's list: { asset, x, y, z, rot }): [{ x, y, z, yaw, clip, seat? }] */
export function peopleSpots(list, A, { low = false, crowdAt = null } = {}) {
  const out = [], h = (a, b = 0) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); }, at = (q, dx, dz, turn, clip, o = {}) => { const a = q.rot * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); out.push({ x: q.x + dx * c + dz * s, y: q.y, z: q.z - dx * s + dz * c, yaw: a + Math.PI + turn, clip, ...o }); };
  for (const q of list) { const r = h(q.x, q.z); if (low && r > .5) continue;   // (a model looks along its −z; a figure along +z)
    if (q.asset === 'hanami') for (const [x, z, t] of [[-.95, .15, -1.5], [.95, -.1, 1.5], [.1, .85, 3.1], [-.5, -.85, .2], [.6, -.8, -.3]]) if (h(q.x + x, q.z) < .84) { at(q, x, z, t + (h(q.x, x) - .5) * .5, CLIP.sit, { seat: 1 }); out[out.length - 1].y -= .4; }   // (kneeling on the sheet)
    if (q.asset === 'demise') { at(q, 0, .55, 0, CLIP.idle); for (const [x, z, t] of [[-.6, -1.7, 3.1], [.5, -1.9, 2.9], [1.1, -2.3, 2.6]]) if (h(q.x, x) < .8) at(q, x, z, t, h(x, q.z) < .5 ? CLIP.phone : CLIP.idle); }
    if (q.asset === 'meihi') { at(q, -.6, -1.9, 0, CLIP.idle); at(q, .1, -2.0, .1, CLIP.wave); at(q, -.2, -5.2, Math.PI, CLIP.photo); }
    if (q.asset === 'kobune' || q.asset === 'kobune2') { at(q, 0, 0, 0, CLIP.sit, { seat: 1 }); out[out.length - 1].y -= .02; if (r < .8) { at(q, 0, 1.1, Math.PI, CLIP.sit, { seat: 1 }); out[out.length - 1].y -= .02; } }
    if (q.asset === 'uplight' && r < .16) at(q, 1.6, -1.8, Math.PI + .3, CLIP.photo);
    if (q.asset === 'bench' && r < .5) { at(q, -.4, -.04, 0, CLIP.sit, { seat: 1 }); if (r < .24) at(q, .35, -.04, -.3, CLIP.sit, { seat: 1 }); }
    if (q.asset === 'cafe') for (const [k, x] of [[0, -.95], [1, .95]]) { if (h(q.x, k) < .75) at(q, x, -.66, Math.PI, CLIP.sit, { seat: 1 }); if (h(q.z, k) < .75) at(q, x, .66, 0, CLIP.sit, { seat: 1 }); }
    if (q.asset === 'busstop') { for (let i = 0; i < 2 + Math.floor(r * 3); i++) at(q, -1.5 + i * .85, -.5 - .3 * h(i, r), (h(q.x, i) - .5) * .9, [CLIP.idle, CLIP.phone, CLIP.look][i % 3]); at(q, -1.1, .32, 0, CLIP.sit, { seat: 1 }); }
    if (q.asset === 'izaka') for (const [x, z, t] of [[-1.5, -.35, -1.3], [-.4, -.75, .4], [.3, .55, 2.6], [1.45, .3, 1.5]]) if (h(q.x + x, q.z) < .8) at(q, x, z, t, h(x, q.x) < .6 ? CLIP.idle : CLIP.look);
    if (q.asset === 'jihans' && r < .55) at(q, -.6 + r, -.95, Math.PI, CLIP.idle); if (q.asset === 'annai' && r < .8) { at(q, -.3, -1.1, Math.PI, CLIP.look); at(q, .45, -1.2, Math.PI + .3, CLIP.phone); } if (q.asset === 'koban') at(q, 1.4, -2.6, 0, CLIP.look);
    // [pittsburgh, 21 Dec 2026] the Christmas market: a seller in each chalet and shoppers at its counter; hands held out to a fire; skaters on the ice
    if (/^chalet/.test(q.asset)) { if (r < .7) at(q, .3, .2, 0, CLIP.idle); for (const [x, z, t] of [[-.8, -1.75, 3.0], [.05, -1.9, 3.3], [.9, -1.7, 2.8]]) if (h(q.x + x, q.z) < .5) at(q, x, z, t, [CLIP.look, CLIP.idle, CLIP.chat][Math.floor(h(x, q.x) * 2.99)]); }
    if (q.asset === 'firepit') for (let i = 0; i < 4; i++) { const a = i * 1.57 + r * 6; if (h(q.x, i) < .8) at(q, Math.cos(a) * 1.15, Math.sin(a) * 1.15, Math.atan2(Math.cos(a), Math.sin(a)), i % 2 ? CLIP.chat : CLIP.idle); }
    if (q.asset === 'nativity') for (const [x, t] of [[-1.2, 3.1], [-.5, 3.2], [1, 2.9]]) at(q, x, -3.4, t, CLIP.look);
    // [paris] a ball in the street: couples face to face, round and round the boards, and who looks on; children before a merry-go-round
    if (q.asset === 'piste') { for (let i = 0; i < (low ? 3 : 7); i++) { const a = i / (low ? 3 : 7) * 6.2832, r0 = i % 2 ? 3.3 : 1.7; for (const k of [0, 1]) out.push({ x: q.x, y: q.y + .1, z: q.z, yaw: 0, clip: [CLIP.stroll, CLIP.chat, CLIP.clap][i % 3], ring: { x: q.x, z: q.z, r: r0 + k * .62, w: .22, a, turn: k ? -1.5708 : 1.5708 } }); } for (const [x, z, t] of [[-5.6, -2, 1.4], [-5.9, .4, 1.6], [5.6, -1.2, -1.5], [5.9, 1.3, -1.6], [-2.6, -4.6, .3], [2.2, -4.8, -.2]]) at(q, x, z, Math.PI + t + Math.PI, h(q.x + x, z) < .5 ? CLIP.clap : CLIP.look); }
    if (q.asset === 'manege') for (const [x, z, t] of [[-3.4, -5.4, .5], [-2.6, -5.7, .4], [.4, -6.3, 0], [1.3, -6.1, -.2], [4.2, -5, -.7], [-5.8, -2.2, 1.2]]) at(q, x, z, Math.PI + t + Math.PI, [CLIP.wave, CLIP.look, CLIP.photo, CLIP.idle][Math.floor(h(q.x + x, z) * 3.99)]);
    if (q.asset === 'rink' || q.asset === 'rink2') for (let i = 0; i < (low ? 8 : 20); i++) out.push({ x: q.x, y: q.y + .1, z: q.z, yaw: 0, clip: i % 5 ? CLIP.look : CLIP.idle, ring: { x: q.x, z: q.z, r: 4.2 + 6.2 * h(i, 3), v: 1.9 + 1.6 * h(i, 7) } });
    if (q.asset === 'signal' && r < .62) for (let i = 0; i < 1 + Math.floor(r * 6); i++) { const a = q.rot * Math.PI / 180; out.push({ x: q.x + Math.cos(a) * (.9 + .5 * h(i, r)) + Math.sin(a) * (1.1 + i * .62), y: q.y, z: q.z - Math.sin(a) * (.9 + .5 * h(i, r)) + Math.cos(a) * (1.1 + i * .62), yaw: a - Math.PI / 2, clip: [CLIP.idle, CLIP.phone, CLIP.idle, CLIP.look][i % 4] }); }
  }
  return out.filter((p) => { const r = A?.road(p.x, p.z); return !r || !(crowdAt?.(r.s) && Math.abs(r.lat) < 11); });
}

/** How wide a street's thing stands at foot height (m from its middle); 0: over the way, underfoot or out of it. */
export function standing(q) { const a = q.asset, k = q.scale || 1; if (/arch|canopy|gate|rail|track|deck|rink|snowheap|chain|lens|panel|^sn-|^cl_|^cv_|^cm_|^hc_|^ch_|^ss_|^bk_|^hill|mural|church/.test(a)) return 0; return (/^baretree|lamp|signal|sig_|meter|hydrant|nutcracker|candycane|starpost/.test(a) ? .3 : /^spruce/.test(a) ? 1.3 : /bench/.test(a) ? .9 : /table/.test(a) ? .7 : /sedan|suv|hatch|wagon|van/.test(a) ? 1.3 : /pretzels|hotdogs|chalet|hut|produce/.test(a) ? 1.5 : .7) * k; }
