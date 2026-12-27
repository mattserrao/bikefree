// Life inside the two loops: in the east the teams' pits with their bikes, rollers and mechanics under a giant track bike; in the west a round stage, the podium with its cup, the
// medical corner and the guests' tables. Warm-up riders circle on the painted lane of both; the judges stand at the line. Silent. [velodrome treatment, 26 Dec 2026]
import * as THREE from '../../../vendor/three.js';
import { indoor } from '../../engine/indoor.js';
import { Crowd, CLIP, randomLook, clipRate } from '../toolbox/life/figures/people.js';
import { LOOP_X, roofY, LOWER, UPPER } from '../../velodrome/ring.js';
import { TRACK, FINISH_S, trackAt } from '../../velodrome/track.js';
import { Build, buildMaterial, SPONSORS } from './build.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z), rng = (s) => () => { s |= 0; s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
/** The painted warm-up lane's middle: a circle in each loop. */
export const LANE_R = TRACK.R - 8.9;
/** A place's own frame: f forwards (yaw 0: +z), r to its right → world [x, y, z]. */
const frame = (x, z, yaw) => { const s = Math.sin(yaw), c = Math.cos(yaw); return { yaw, at: (r, y, f) => [x - c * r + s * f, y, z + s * r + c * f] }; };

/** Boards that wear a row of the adverts' sheet. */
class Signs {
  constructor() { this.p = []; this.n = []; this.u = []; this.i = []; }
  put(F, r, y, f, w, h, row, turn = 0) { const o = this.p.length / 3, a = turn ? -1 : 1, q = [[-w / 2, 0], [w / 2, 0], [w / 2, h], [-w / 2, h]], n = [Math.sin(F.yaw) * a, 0, Math.cos(F.yaw) * a]; q.forEach(([x, k], i) => { this.p.push(...F.at(r - x * a, y + k, f)); this.n.push(...n); this.u.push(i === 1 || i === 2 ? .998 : .002, 1 - (row + (k > 0 ? .02 : .98)) / 12); }); this.i.push(o, o + 1, o + 2, o, o + 2, o + 3); return this; }
  mesh(ads) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); g.setIndex(this.i); g.computeBoundingSphere();
    const m = new THREE.Mesh(g, indoor(new THREE.MeshStandardMaterial({ roughness: .6, side: THREE.DoubleSide }), { key: 'signs', uniforms: { uAds: ads.uniform }, vpars: 'varying vec2 vU;', vertex: 'vU = uv;', pars: 'varying vec2 vU; uniform sampler2D uAds;', twoSided: true, surface: 'alb = texture2D(uAds, vU).rgb * .85; glow = alb * .12; wash = .5;' })); m.name = 'velodrome-signs'; m.matrixAutoUpdate = false; return m; }
}

/** A track bike standing along the frame's f, k times life size. */
function bike(B, F, r, y, f, col, k = 1, { seg = 14, disc = true, glow = 0 } = {}) {
  const at = (a, b) => F.at(r, y + b * k, f + a * k), R = .335, wheel = (a, solid) => { const m = new THREE.Matrix4().makeRotationY(F.yaw + Math.PI / 2).setPosition(...at(a, R)); B.add(new THREE.TorusGeometry(R * k, .014 * k, 5, seg * 2), m, '#15161a'); if (solid) B.add(new THREE.CylinderGeometry(R * .95 * k, R * .95 * k, .02 * k, seg * 2).rotateX(Math.PI / 2), m, col, glow); else { B.add(new THREE.TorusGeometry(R * .9 * k, .035 * k, 4, seg * 2), m, '#22252b'); for (let j = 0; j < 5; j++) { const t = j / 5 * 6.283; B.beam(at(a, R), at(a + Math.cos(t) * R * .88, R + Math.sin(t) * R * .88), .012 * k, .05 * k, '#c9ccd2', glow); } } };
  wheel(-.50, disc); wheel(.50, false); const T = .034 * k, bar = (a, b, c, d, w = T, col2 = col) => B.beam(at(a, b), at(c, d), w, w * 1.6, col2, glow);
  bar(-.10, .28, -.24, .92); bar(-.10, .28, .37, .72); bar(-.22, .80, .36, .80); bar(-.10, .28, -.50, R, T * .7); bar(-.21, .76, -.50, R, T * .6); bar(.38, .84, .50, R, T * .8); B.beam(at(-.36, .95), at(-.10, .97), .13 * k, .04 * k, '#17181c'); bar(.38, .84, .52, .90, T * .8, '#17181c');
  B.beam(F.at(r - .20 * k, y + .90 * k, f + .52 * k), F.at(r + .20 * k, y + .90 * k, f + .52 * k), .03 * k, .03 * k, '#17181c'); for (const e of [-1, 1]) B.beam(F.at(r + e * .19 * k, y + .90 * k, f + .52 * k), F.at(r + e * .19 * k, y + .74 * k, f + .60 * k), .03 * k, .03 * k, '#17181c'); B.beam(at(-.10, .28), at(.03, .14), .02 * k, .03 * k, '#c9ccd2');
}
/** A tent: four posts, a peaked cloth roof with a valance. */
function tent(B, F, w, d, h, col, edge) {
  for (const a of [-1, 1]) for (const b of [-1, 1]) B.beam(F.at(a * w / 2, 0, b * d / 2), F.at(a * w / 2, h, b * d / 2), .06, .06, '#c9ccd2');
  const top = F.at(0, h + 1.05, 0), c = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => F.at(a * w / 2 * 1.04, h, b * d / 2 * 1.04)); for (let i = 0; i < 4; i++) { const a = c[i], b = c[(i + 1) % 4]; B.quad(b, a, top, top, i % 2 ? col : col, .05); B.quad([b[0], h - .28, b[2]], [a[0], h - .28, a[2]], a, b, edge, .05); B.quad([a[0], h - .28, a[2]], [b[0], h - .28, b[2]], b, a, edge, .05); B.quad(a, b, top, top, '#8d8a84'); }
}
const TEAMS = [['#d8382e', '#ffffff'], ['#1f5fbf', '#ffd23f'], ['#1fa38f', '#0c3b36'], ['#f2a81d', '#2b1a08'], ['#6b3fb0', '#ffffff'], ['#2f8f4e', '#f3efe4'], ['#e06a3a', '#1f2a44'], ['#23262d', '#45c4b0'], ['#c2407e', '#ffffff'], ['#3aa0d8', '#0b2540']];

export class Infield {
  constructor(group, ads, { quality = 'high' } = {}) {
    const low = this.low = quality === 'low', r = rng(9), E = new Build(), Wd = new Build(), S = new Signs(); this.people = []; this.bikes = []; this.riders = []; this.T = 0;
    const who = (F, a, y, f, yaw, clip, opts = {}) => { const [x, , z] = F.at(a, 0, f), look = randomLook(r, { kids: 0, ...opts.look }); if (opts.shirt) look.shirt = new THREE.Color(opts.shirt); if (opts.pants) look.pants = new THREE.Color(opts.pants); this.people.push({ x, y, z, yaw: F.yaw + yaw, look, clip: CLIP[clip] ?? CLIP.idle, phase: r() }); };
    const pedal = (F, a, y, f, col) => { const [x, , z] = F.at(a, 0, f), look = randomLook(r, { helmet: true, sporty: true, kids: 0 }); look.shirt = new THREE.Color(col); look.pants = new THREE.Color('#17181c'); this.bikes.push({ x, y, z, yaw: F.yaw, look, phase: r(), rate: 5 + 3 * r() }); };
    // ---- east: the pits, a wheel of ten tents that open towards the track
    for (let k = 0; k < 13; k++) {
      const a = (k + .5) / 13 * Math.PI * 2, R = 41, x = LOOP_X + Math.cos(a) * R, z = Math.sin(a) * R, F = frame(x, z, Math.atan2(Math.cos(a), Math.sin(a))), [c, d] = TEAMS[k % 10], row = (k + 1) % 11;
      E.box(...F.at(0, .012, 1.6), 7.6, .03, 7.6, F.yaw, c, .02); E.box(...F.at(0, .03, 1.6), 7.0, .02, 7.0, F.yaw, '#2a2d34'); tent(E, F, 6.4, 3.6, 2.7, c, d); E.box(...F.at(0, 1.25, -1.72), 6.2, 2.5, .05, F.yaw, '#23262d'); S.put(F, 0, 1.35, -1.66, 6.0, .94, row); S.put(F, 0, 2.86, 1.90, 5.2, .82, row); E.box(...F.at(0, 3.27, 1.86), 5.3, .9, .05, F.yaw, '#23262d');
      // a rail with the team's bikes, a work stand, wheels, chests, a bench
      E.beam(F.at(-2.9, 1.05, .1), F.at(.4, 1.05, .1), .05, .05, '#c9ccd2'); for (const e of [-2.9, .4]) E.beam(F.at(e, 0, .1), F.at(e, 1.05, .1), .05, .05, '#c9ccd2'); if (!low) for (let j = 0; j < 4; j++) bike(E, frame(...(([q, , w]) => [q, w])(F.at(-2.5 + j * .85, 0, .1)), F.yaw + .12), 0, .03, 0, j % 2 ? d : c, 1, { seg: 8 }); else bike(E, F, -1.2, .03, .1, c, 1, { seg: 6 });
      E.box(...F.at(1.7, .45, -1.1), 1.5, .9, .6, F.yaw, '#a02c26'); E.box(...F.at(1.7, .92, -1.1), 1.54, .05, .64, F.yaw, '#c9ccd2'); for (let j = 0; j < 3; j++) E.box(...F.at(1.7, .22 + j * .25, -.79), 1.36, .03, .02, F.yaw, '#e9e4d8'); E.box(...F.at(2.75, .3, -1.2), .55, .6, .55, F.yaw, d); E.box(...F.at(-2.3, .24, -1.3), 1.7, .08, .4, F.yaw, '#b98850'); for (const e of [-.7, .7]) E.box(...F.at(-2.3 + e, .11, -1.3), .08, .22, .36, F.yaw, '#23262d');
      for (let j = 0; j < 3; j++) E.add(new THREE.TorusGeometry(.33, .02, 5, 18), new THREE.Matrix4().makeRotationY(F.yaw + .5).setPosition(...F.at(2.8, .36, .1 + j * .22)), '#15161a');
      // two riders on rollers in front, a mechanic at the stand, a coach with his watch, one more
      for (const e of [-1.5, 1.5]) { for (const q of [-.55, -.35, .5]) { const g = new THREE.CylinderGeometry(.07, .07, .62, 8).rotateZ(Math.PI / 2); E.add(g, new THREE.Matrix4().makeRotationY(F.yaw).setPosition(...F.at(e, .10, 3.6 + q)), '#c9ccd2'); } for (const q of [-.33, .33]) E.beam(F.at(e + q, .06, 2.9), F.at(e + q, .06, 4.25), .05, .06, c); pedal(F, e, .15, 3.6, c); }
      E.beam(F.at(1.0, 0, .9), F.at(1.0, 1.15, .9), .05, .05, '#c9ccd2'); bike(E, F, 1.02, .55, .9, c, 1, { seg: low ? 6 : 8, disc: false }); who(F, 1.6, .03, .9, -Math.PI / 2, 'phone', { shirt: '#23262d' }); who(F, -.1, .03, 4.6, Math.PI + .2, 'crossed', { shirt: c }); who(F, 2.7, .03, 3.2, .3, k % 2 ? 'clap' : 'chat', { shirt: c }); if (k % 2) who(F, -2.6, .03, 2.2, .6, 'hips', { shirt: d });
    }
    // the hub: a round counter with its lit crown; high over it a track bike of twelve metres
    const H = frame(LOOP_X, 0, 0); E.tube(LOOP_X, 0, 0, 5.2, .22, '#1b2230', 0, 28); E.tube(LOOP_X, .2, 0, 3.2, 1.0, '#8a5c33', 0, 24); E.tube(LOOP_X, 1.2, 0, 3.4, .07, '#e9d9bd', 0, 24); E.tube(LOOP_X, 3.4, 0, 4.1, .55, '#0c4f49', .3, 28, 4.4); E.tube(LOOP_X, 3.30, 0, 4.2, .10, '#7ff0d8', 2.2, 28); E.tube(LOOP_X, .2, 0, .5, 3.3, '#c9ccd2', 0, 10); for (let k = 0; k < 9; k++) { const a = k / 9 * 6.283; who(frame(LOOP_X + Math.cos(a) * 4.3, Math.sin(a) * 4.3, Math.atan2(-Math.cos(a), -Math.sin(a))), 0, .22, 0, 0, ['chat', 'idle', 'phone', 'pockets'][k % 4]); }
    const G = frame(LOOP_X, 0, .72); bike(E, G, 0, 10.4, 0, '#35d0b4', 9.5, { seg: 24, glow: .22 }); for (const f of [-4.6, 4.6]) { const p = G.at(0, 17, f); E.beam([p[0], 14.0, p[2]], [p[0], roofY(p[0], p[2]) + .4, p[2]], .05, .05, '#9aa1a8'); }
    // ---- west: the stage in the middle, a ring of light over it
    const X = -LOOP_X; Wd.tube(X, 0, 0, 8.2, 1.15, '#23182f', 0, 36); Wd.tube(X, 1.15, 0, 8.3, .10, '#d58bff', 1.7, 36); Wd.tube(X, 0, 0, 10.2, .4, '#2d2140', 0, 36);
    for (let k = 0; k < 6; k++) { const a = k / 6 * 6.283 + .3, c = Math.cos(a), s = Math.sin(a); Wd.beam([X + c * 9, 0, s * 9], [X + c * 9, 8.4, s * 9], .34, .34, '#8f95a3'); for (let y = .5; y < 8; y += 1.1) Wd.beam([X + c * 9 - .17, y, s * 9], [X + c * 9 + .17, y + 1.0, s * 9], .06, .06, '#c9ccd2'); }
    for (const [R, y, c, g] of [[9, 8.4, '#8f95a3', 0], [9, 8.95, '#8f95a3', 0], [8.4, 8.2, '#e6b8ff', 2.4]]) Wd.add(new THREE.TorusGeometry(R, g ? .07 : .12, 6, 48).rotateX(Math.PI / 2), new THREE.Matrix4().makeTranslation(X, y, 0), c, g);
    { const F = frame(X, 0, 0); for (const [a, f, w, h, d, c] of [[-2.4, .4, 2.2, .95, .7, '#17181c'], [2.4, .2, 1.4, .8, .8, '#8a2f6a'], [0, -1.8, 2.6, .5, 1.6, '#30233f']]) Wd.box(...F.at(a, 1.15 + h / 2, f), w, h, d, F.yaw, c); for (const [a, f] of [[-.5, -1.9], [.45, -1.7], [0, -2.4]]) Wd.tube(...(([q, , w]) => [q, 1.65, w])(F.at(a, 0, f)), .32, .42, '#d8b24a', 0, 14);
      for (const [a, f, clip, c] of [[-2.4, -.3, 'cheer', '#f2b024'], [0, 2.3, 'wave', '#e0559a'], [2.6, 1.4, 'clap', '#4bb0d8'], [.1, -2.9, 'cheer', '#f3efe4'], [-3.6, 2.6, 'clap', '#f2b024']]) who(F, a, 1.15, f, r() * 2 - 1, clip, { shirt: c }); }
    // dancers round it
    for (let k = 0; k < (low ? 24 : 58); k++) { const a = r() * 6.283, R = 12 + r() * 6.5; who(frame(X + Math.cos(a) * R, Math.sin(a) * R, Math.atan2(-Math.cos(a), -Math.sin(a))), 0, 0, 0, (r() - .5) * .8, ['cheer', 'clap', 'cheer', 'wave', 'photo'][k % 5]); }
    const spot = (deg, R) => { const a = deg * Math.PI / 180; return frame(X + Math.cos(a) * R, Math.sin(a) * R, Math.atan2(Math.cos(a), Math.sin(a))); };
    // the podium and its cup, seen as you come into the bend; again on its far side a wall for the pictures
    for (const deg of [-78]) { const F = spot(deg, 36); Wd.box(...F.at(0, .012, .4), 13, .03, 8, F.yaw, '#5a1f7a', .03); for (const [a, h, c] of [[0, 1.15, '#f2c230'], [-2.1, .82, '#d9dce2'], [2.1, .58, '#c98a4a']]) { Wd.box(...F.at(a, h / 2, 0), 2.05, h, 1.8, F.yaw, '#f3efe4', .06); Wd.box(...F.at(a, h * .5, .92), 1.1, h * .5, .03, F.yaw, c, .5); who(F, a, h, 0, 0, a ? 'wave' : 'cheer', { look: { sporty: true }, shirt: a === 0 ? '#ffcf3a' : a < 0 ? '#1f5fbf' : '#d8382e', pants: '#17181c' }); }
      Wd.box(...F.at(0, 2.3, -1.9), 10.4, 4.6, .16, F.yaw, '#2d1547'); for (let j = 0; j < 4; j++) S.put(F, 0, .35 + j * 1.05, -1.80, 6.4, 1.0, [0, 11, 8, 5][j]); Wd.box(...F.at(0, 4.62, -1.85), 10.6, .1, .3, F.yaw, '#ffd079', 2);
      // the cup: four metres of gold on a plinth
      const cup = (F2) => { const [x, , z] = F2.at(0, 0, 0); Wd.tube(x, 0, z, 1.1, .9, '#23182f', 0, 20); let y = .9; for (const [a, b, h] of [[.75, .55, .18], [.2, .16, .85], [.18, .75, .55], [.75, 1.02, .75], [1.02, 1.10, .5]]) { Wd.tube(x, y, z, a, h, '#e8b23a', .20, 22, b); y += h; } for (const e of [-1, 1]) Wd.add(new THREE.TorusGeometry(.52, .08, 6, 18), new THREE.Matrix4().makeRotationY(F2.yaw).setPosition(...F2.at(e * 1.3, 3.0, 0)), '#e8b23a', .2); }; cup(frame(...(([q, , w]) => [q, w])(F.at(6.6, 0, .6)), F.yaw));
      for (let j = 0; j < 9; j++) who(F, -4 + j + r() * .4, .02, 5.2 + r() * .8, Math.PI + (r() - .5) * .4, j % 2 ? 'photo' : 'clap'); }
    // the medical corner: a white tent with its green cross, a couch, two at work
    { const F = spot(-150, 33); tent(Wd, F, 6.4, 4.2, 2.7, '#f3f5f2', '#1d8a57'); Wd.box(...F.at(0, .012, .6), 8, .03, 7, F.yaw, '#1d8a57', .02); Wd.box(...F.at(0, .03, .6), 7.4, .02, 6.4, F.yaw, '#dfe6e2'); Wd.box(...F.at(0, 3.75, 2.05), 1.7, 1.7, .08, F.yaw, '#1d8a57', .35); Wd.box(...F.at(0, 3.75, 2.11), 1.2, .38, .04, F.yaw, '#ffffff', .8); Wd.box(...F.at(0, 3.75, 2.11), .38, 1.2, .04, F.yaw, '#ffffff', .8);
      Wd.box(...F.at(-1.2, .62, 0), 2.0, .14, .75, F.yaw, '#2a6db0'); for (const e of [-.8, .8]) Wd.box(...F.at(-1.2 + e, .28, 0), .08, .55, .6, F.yaw, '#c9ccd2'); Wd.box(...F.at(1.9, .5, -1.2), 1.3, 1, .5, F.yaw, '#e4572e'); Wd.box(...F.at(2.4, .45, 1.2), .5, .9, .5, F.yaw, '#f3f5f2'); who(F, -1.2, .03, .8, Math.PI, 'phone', { shirt: '#1d8a57', pants: '#f3f5f2' }); who(F, .6, .03, .6, .3, 'crossed', { shirt: '#1d8a57', pants: '#f3f5f2' }); who(F, 2.5, .03, 2.2, -.2, 'idle', { shirt: '#1d8a57', pants: '#f3f5f2' }); }
    // the guests: round tables under strings of lights
    for (let k = 0; k < 9; k++) { const F = spot(60 + k * 15.5, 31 + (k % 2) * 5.5), [x, , z] = F.at(0, 0, 0); Wd.tube(x, 0, z, .09, 1.05, '#c9ccd2', 0, 6); Wd.tube(x, 1.04, z, .62, .05, '#f3efe4', 0, 16); Wd.tube(x, 1.09, z, .07, .22, '#ffb84d', 2.2, 8); for (let j = 0; j < 4; j++) { const a = j / 4 * 6.283 + k; who(frame(x + Math.cos(a) * 1.05, z + Math.sin(a) * 1.05, Math.atan2(-Math.cos(a), -Math.sin(a))), 0, 0, 0, 0, ['chat', 'idle', 'pockets', 'clap'][(j + k) % 4]); } }
    if (!low) for (const R of [30, 37.5]) for (let k = 0; k < 26; k++) { const a = (55 + k * 5.4) * Math.PI / 180, b = a + .094, y = (q) => 3.6 - .55 * Math.sin((q % 5.4) / 5.4 * Math.PI), p = [X + Math.cos(a) * R, 4.1, Math.sin(a) * R], q = [X + Math.cos(b) * R, 4.1, Math.sin(b) * R]; if (k % 5 === 0) Wd.beam([p[0], 0, p[2]], [p[0], 4.2, p[2]], .06, .06, '#8f95a3'); Wd.beam(p, q, .02, .02, '#23262d'); void y; for (const f of [.25, .75]) Wd.box(p[0] + (q[0] - p[0]) * f, 4.0, p[2] + (q[2] - p[2]) * f, .13, .16, .13, 0, '#ffd79a', 3); }
    // the start gate with a rider being held
    { const F = spot(28, 35); Wd.box(...F.at(0, .012, 0), 5, .03, 7, F.yaw, '#5a1f7a', .03); Wd.box(...F.at(0, .2, -1.2), 1.2, .4, .9, F.yaw, '#c9ccd2'); for (const e of [-.4, .4]) Wd.beam(F.at(e, .3, -1.1), F.at(e * .3, .75, -.45), .08, .08, '#f2a81d'); pedal(F, 0, .03, 0, '#ffcf3a'); this.bikes.at(-1).rate = 0; who(F, .8, .03, -.2, -1.5, 'hips', { shirt: '#23262d' }); who(F, -1.3, .03, .8, 1.2, 'crossed', { shirt: '#8a45c9' }); }
    // ---- the judges at the finish, inside the line, and two camera cranes in the points of the loops
    { const s = FINISH_S + 1.5, t = trackAt(s), d = TRACK.width / 2 + 4.1, F = frame(t.x - t.hz * d, t.z + t.hx * d, Math.atan2(t.hz, -t.hx)); for (let j = 0; j < 3; j++) E.box(...F.at(0, .25 + j * .28, -.4 - j * .95), 5.4, .5 + j * .56, .95, F.yaw, j % 2 ? '#8a5c33' : '#9a683b'); E.box(...F.at(0, 1.0, .15), 5.4, .95, .08, F.yaw, '#1b2230'); S.put(F, 0, .62, .21, 5.0, .74, 0); for (let j = 0; j < 6; j++) who(F, -2.1 + (j % 3) * 2.1, .5 + (j > 2 ? .28 : 0), j > 2 ? -1.3 : -.4, 0, ['phone', 'idle', 'crossed', 'photo', 'pockets', 'idle'][j], { shirt: '#20355e', pants: '#26282e' }); E.beam(F.at(3.4, 0, -.6), F.at(3.4, 4.6, -.6), .12, .12, '#c9ccd2'); E.box(...F.at(3.4, 4.7, -.4), .4, .35, .8, F.yaw, '#23262d'); }
    for (const [B, x, e] of [[E, 34, 1], [Wd, -34, -1]]) { B.box(x, .5, 0, 1.6, 1, 1.6, .4, '#23262d'); B.tube(x, 1, 0, .12, 1.5, '#8f95a3'); B.beam([x + e * 2.4, 1.7, -.6], [x - e * 7, 6.4, 1.6], .16, .22, '#c9ccd2'); B.box(x + e * 2.6, 1.6, -.65, .7, .7, .5, 0, '#15161a'); B.box(x - e * 7.1, 6.1, 1.65, .5, .4, .8, .5, '#15161a'); who(frame(x + e * 3.4, -.8, e > 0 ? -1.5 : 1.5), 0, 0, 0, 0, 'phone', { shirt: '#23262d' }); }
    const mat = buildMaterial({ rough: .55, wash: .7, key: 'kit' }); group.add(E.mesh(mat, 'velodrome-pits'), Wd.mesh(mat, 'velodrome-party'), S.mesh(ads)); this.mats = [mat];
    // warm-up riders on the painted lane
    const kit = (i) => { const look = randomLook(r, { helmet: true, sporty: true, kids: 0 }); look.shirt = new THREE.Color(TEAMS[i % 10][0]); look.pants = new THREE.Color('#17181c'); return look; }; for (let i = 0; i < (low ? 5 : 9); i++) this.riders.push({ side: 1, a: i < 4 ? i * .055 : i * .62, v: 7.6, look: kit(i < 4 ? 2 : i), phase: r(), off: i < 4 ? (i & 1) * .5 : 0 }); for (let i = 0; i < (low ? 3 : 5); i++) this.riders.push({ side: -1, a: i * 1.1, v: 6.4, look: kit(i + 5), phase: r(), off: 0 });
    this.uT = { value: 0 }; this.crowd = new Crowd(group, { uTime: this.uT, name: 'velodrome-infield people', capacity: low ? 70 : 170, nearM: 26, nearCapacity: low ? 20 : 60, farM: 48, shadows: false }); this.pack = new Crowd(group, { uTime: this.uT, name: 'velodrome-infield riders', kind: 'cyclist', capacity: 44, nearM: low ? 0 : 34, nearCapacity: 20, shadows: false });
    for (const m of new Set([...this.crowd.bands, ...this.pack.bands].map((b) => b.material))) indoor(m, { key: 'infield' });
  }
  /** live: 0–1 how lively (0: everyone still) */
  tick(dt, cam) {
    this.T += dt; this.uT.value = (this.uT.value + dt) % 2000; const c = cam.position, far = this.low ? 60 : 100; this.crowd.begin(c); this.pack.begin(c);
    const L = (this._l ||= []); L.length = 0; for (const p of this.people) { const d = Math.hypot(p.x - c.x, p.z - c.z); if (d < far) L.push([d, p]); } if (L.length > this.crowd.bands[2].instanceMatrix.count) L.sort((a, b) => a[0] - b[0]); for (const [, p] of L) this.crowd.add(p.look, p.x, p.y, p.z, p.yaw, p.clip, p.phase, clipRate(p.clip) * .85);
    for (const p of this.bikes) if (Math.hypot(p.x - c.x, p.z - c.z) < far) this.pack.add(p.look, p.x, p.y, p.z, p.yaw, CLIP.cycle, p.phase, p.rate ? clipRate(CLIP.cycle, p.rate) : 0);
    // (each goes the way the track's riders go: clockwise in the east, the other way round in the west)
    for (const p of this.riders) { p.a = (p.a + (p.side * p.v / LANE_R) * dt) % (Math.PI * 2); const R = LANE_R + p.off * 1.6, x = p.side * LOOP_X + Math.cos(p.a) * R, z = Math.sin(p.a) * R; if (Math.hypot(x - c.x, z - c.z) > far + 40) continue; const hx = -Math.sin(p.a) * p.side, hz = Math.cos(p.a) * p.side; this.pack.add(p.look, x, 0, z, Math.atan2(hx, hz), CLIP.cycle, p.phase, clipRate(CLIP.cycle, p.v), p.side * .12); }
    this.crowd.end(); this.pack.end();
  }
  dispose() { this.crowd.dispose(); this.pack.dispose(); for (const m of this.mats) m.dispose(); }
}
export { V, SPONSORS, LOWER, UPPER };
