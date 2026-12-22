// People on a city's pavements: walking both ways, in ones and twos, some standing. [tokyo marquee, 19 Dec 2026] (owner: "There is a new 'people' model being used
// in this city and again, it's not good at all" — they were pegs built into the pavement's own model, and appeared with it at 80 m)
//
// [second pass, 19 Dec] "Too few people, all walking alike": a zone's `jog` (runners per 100 m: the palace loop), and people where the street's own things ask for them — sitting on its benches and at its
// café tables, waiting at stops and crossings, standing round a bar's crates (spots: plan from tokyo-street.js). In the rain the walkers put up umbrellas (one more draw).
//
//   "streetPeople": { "zones": [{ fromM, toM, side?: 'left' | 'right', per100: n, walk?: [from, to] (m from the kerb) }], "look": randomLook's options }
//
// The game's own figures, drawn as the race's crowd is at its hand-off (figures/person-light.js): one light at every distance, so nobody brightens as you come near;
// they dissolve in at the reach's edge, 110 m off, where a person is a few pixels tall. One pool, two levels of detail, kept round the camera.
import { Crowd, CLIP, clipRate, randomLook } from './figures/people.js';
import { randomSequence } from '../core/random.js';
import * as THREE from '../../../../vendor/three.js';

export class StreetPeople {
  constructor(parent, landscape, route, uTime, cfg, quality, { avenue = null, crowdAt = null, buildings = [], spots = [], wet = null } = {}) {
    this.group = new THREE.Group(); this.group.name = 'Street people'; parent.add(this.group); this.L = landscape; this.A = avenue; this.end = route.turnS || route.total; this.zones = cfg.zones || []; this.crowdAt = crowdAt;
    const [cap, reach, nearM] = { low: [26, 70, 10], balanced: [84, 115, 16], high: [130, 135, 22], ultra: [170, 150, 28] }[quality] || [84, 115, 16]; this.cap = cap; this.reach = reach;
    this.near = { value: new THREE.Vector4(0, 0, 0, reach - 2) };
    this.crowd = new Crowd(this.group, { uTime, name: 'Street people', capacity: cap, nearM, farM: 45, nearCapacity: Math.ceil(cap * .5), shadows: quality !== 'low', cloth: quality !== 'low', card: { near: this.near, ease: { value: new THREE.Vector2(-2, -1) } } });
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
    this.wet = wet; this.umbrellas = null;
    for (const p of list) p.rate = p.clip === CLIP.jog ? clipRate(CLIP.jog, p.v, p.look) : p.stand ? clipRate(p.clip) * (.8 + p.phase * .4) : clipRate(CLIP.walk, p.v, p.look);
    this.t = 0;
  }
  tick(dt, camera, camS = null) {
    this.t += dt; const cam = camera.position || camera; this.near.value.set(cam.x, cam.y, cam.z, this.reach - 2); this.crowd.begin(cam); let n = 0; const s1 = camS ?? this.A?.road(cam.x, cam.z)?.s; if (s1 == null) { this.crowd.end(); return; }
    const R = this.reach, near = this._near ||= []; near.length = 0;
    for (const p of this.list) {
      let d = Math.abs(p.s0 - s1); d = Math.min(d, this.end - d); if (d > R + 85) continue;
      // to and fro: 80 m out, turn, 80 m back
      let s = p.s0, dir = p.dir; if (!p.stand) { const w = (this.t * p.v + p.phase * 320) % 320; s = p.s0 + p.dir * (w < 160 ? w - 80 : 240 - w); dir = w < 160 ? p.dir : -p.dir; }
      s += (p.ds || 0) - dir * (p.trail || 0);   // (a child a step behind, whichever way they walk)
      if (s < p.z.fromM + 2 || s > p.z.toM - 2 || s < 1 || s > this.end - 1 || this.crowdAt?.(s)) continue;
      const pr = this.A?.profile(s), f = this.L.frameAt(s), lat = p.side * ((p.side < 0 ? pr?.left : pr?.right) ?? 5) + p.side * p.off, y = this.A?.topAt(s, lat) ?? this.L.heightAt(f.x - f.fz * lat, f.z + f.fx * lat), x = f.x - f.fz * lat, z = f.z + f.fx * lat, q = Math.hypot(x - cam.x, z - cam.z); if (q > R) continue;
      near.push([q, p, x, y, z, p.face ? Math.atan2(p.face[0] * f.fx - p.face[1] * p.side * f.fz, p.face[0] * f.fz + p.face[1] * p.side * f.fx) : p.stand ? p.yaw : Math.atan2(f.fx * dir, f.fz * dir)]);   // (a group talking: each turned to its middle)
    }
    for (const p of this.fixed) { if (p.ring) { const a = p.phase * 6.2832 + this.t * p.ring.v / p.ring.r; p.x = p.ring.x + Math.cos(a) * p.ring.r; p.z = p.ring.z + Math.sin(a) * p.ring.r; p.yaw = -a; }   // ([pittsburgh] skaters, round and round the ice)
      const q = Math.hypot(p.x - cam.x, p.z - cam.z); if (q <= R) near.push([q, p, p.x, p.y, p.z, p.yaw]); }
    near.sort((a, b) => a[0] - b[0]); if (near.length > this.cap) this.near.value.w = Math.max(20, near[this.cap - 1][0] - 2);   // (more than the pool holds: they dissolve in nearer, never pop)
    for (const [, p, x, y, z, yaw] of near) { if (n++ >= this.cap) break; this.crowd.add(p.look, x, y, z, yaw, p.clip, p.phase, p.rate); }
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
    if (q.asset === 'rink') for (let i = 0; i < (low ? 8 : 20); i++) out.push({ x: q.x, y: q.y + .1, z: q.z, yaw: 0, clip: i % 5 ? CLIP.look : CLIP.idle, ring: { x: q.x, z: q.z, r: 4.2 + 6.2 * h(i, 3), v: 1.9 + 1.6 * h(i, 7) } });
    if (q.asset === 'signal' && r < .62) for (let i = 0; i < 1 + Math.floor(r * 6); i++) { const a = q.rot * Math.PI / 180; out.push({ x: q.x + Math.cos(a) * (.9 + .5 * h(i, r)) + Math.sin(a) * (1.1 + i * .62), y: q.y, z: q.z - Math.sin(a) * (.9 + .5 * h(i, r)) + Math.cos(a) * (1.1 + i * .62), yaw: a - Math.PI / 2, clip: [CLIP.idle, CLIP.phone, CLIP.idle, CLIP.look][i % 4] }); }
  }
  return out.filter((p) => { const r = A?.road(p.x, p.z); return !r || !(crowdAt?.(r.s) && Math.abs(r.lat) < 11); });
}
