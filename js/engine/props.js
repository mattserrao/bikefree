// The engine's own models for what stands along the road (js/engine/prop-models.js draws them): vines, hedges, cacti, coral
// rock, lupins, tussock. Each takes the place of an old kit model, exactly where that stands, and is drawn as many small
// pieces (a stretch of row, a clump, a cactus), so near ones are fine and far ones cost a handful of triangles. Rows and
// clumps lie on the land the engine draws.
import * as THREE from '../../vendor/three.js';
import { G, lit, COMMON, SURF } from './lit.js';
import { TINT } from './ground.js';
import { rng } from './plants.js';
import { RECIPES, HOMES, build } from './prop-models.js';
import { keepParts, facesOf, piecesOf, gather, lie, swapCars } from './kit-parts.js';
import { Herds } from '../world/toolbox/life/figures/animals.js';
import { loadKits } from '../world/toolbox/city/kit-loader.js';

const DRAPE = { row: 'float dy = landLin(wp.xz) - instanceMatrix[3].y;', root: 'float dy = landLin(instanceMatrix[3].xz) - instanceMatrix[3].y;', none: 'float dy = 0.;' };
const SWAY = (k) => (k ? `if (aT.y < 1.5) { float g = texture2D(uNoise, wp.xz / 46. - uTime * vec2(.075, .05)).r; transformed.xz += vec2(sin(uTime * 2.3 + wp.x * 1.7 + wp.y * 2.), cos(uTime * 2.1 + wp.z * 1.9)) * ${k.toFixed(3)} * aT.x * (.3 + g); }` : '');
/** Places a vertex: on the land (see DRAPE), and stirred by the wind. */
const PUT = (o) => `{ vec3 wp = (instanceMatrix * vec4(transformed, 1.)).xyz; ${DRAPE[o.drape || 'none']} transformed.y += (dy + ${(o.sink ? -o.sink : 0).toFixed(3)}) / max(length(instanceMatrix[1].xyz), .01); ${SWAY(o.sway)} }`;

/** One kind of piece at all its places. kids: Float32Array of matrices; tint: 4 a piece; groups: [{ x, z, r, a, b }] pieces a … b stand together. */
class PropSet {
  constructor(o, uniforms, parts) {
    const n = parts.tint.length / 4; Object.assign(this, { o, n, ...parts, dist: o.dist }); this.group = new THREE.Group(); this.group.name = `Engine ${o.title}`;
    const put = PUT(o), mat = this.mat = lit(new THREE.MeshStandardMaterial({ side: o.solid ? THREE.FrontSide : THREE.DoubleSide, roughness: .8 }), { key: `prop-${o.shader}-${o.drape || 'none'}-${o.sway || 0}-${o.sink || 0}`, vcommon: true, uniforms: { ...uniforms, ...o.uniforms }, vpars: 'attribute vec3 aT; attribute vec4 aI; varying vec3 vT, vL; varying vec4 vI;', vertex: `vT = aT; vI = aI; vL = position; ${put}`, pars: `varying vec3 vT, vL; varying vec4 vI; ${SURF}${TINT}${o.pars || ''}`, surface: o.surface });
    this.depth = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide }); this.depth.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, G); sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>\n${COMMON}\nattribute vec3 aT;`).replace('#include <begin_vertex>', `#include <begin_vertex>\n${put}`); }; this.depth.customProgramCacheKey = () => `propd-${o.drape}-${o.sway || 0}-${o.sink || 0}`;
    this.lods = o.lods.map((B, k) => {
      const cap = Math.min(n, o.caps?.[k] ?? (k === o.lods.length - 1 ? n : [900, 3000, 12000][k] ?? n)), g = B.geo(), t = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); t.setUsage(THREE.DynamicDrawUsage); g.setAttribute('aI', t);
      const m = new THREE.InstancedMesh(g, mat, cap); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.name = `${this.group.name} ${k}`; m.frustumCulled = false; m.receiveShadow = true; m.castShadow = k < (o.shadows ?? 2); m.customDepthMaterial = this.depth; m.count = 0; this.group.add(m); return { m, t, cap, v: 0 };
    });
  }
  update(p, fx, fz, tan, k) {
    const { lods, groups, kids, tint, dist } = this, last = lods.length - 1, reach = this.o.reach || 4000; for (const l of lods) l.v = 0;
    const put = (q, i, c) => { while (q < last && lods[q].v >= lods[q].cap) q++; const l = lods[q]; if (l.v + c > l.cap) c = l.cap - l.v; if (c < 1) return; l.m.instanceMatrix.array.set(kids.subarray(i * 16, (i + c) * 16), l.v * 16); l.t.array.set(tint.subarray(i * 4, (i + c) * 4), l.v * 4); l.v += c; };
    for (const g of groups) {
      const dx = g.x - p.x, dz = g.z - p.z, d = Math.hypot(dx, dz) - g.r; if (d > reach) continue; const f = dx * fx + dz * fz; if (f < -g.r - 22 || Math.abs(dx * -fz + dz * fx) > (Math.max(0, f) + g.r) * tan + g.r + 14) continue;
      if (d > dist[last - 1] * k) { put(last, g.a, g.b - g.a); continue; }
      for (let i = g.a; i < g.b; i++) { const e = Math.hypot(kids[i * 16 + 12] - p.x, kids[i * 16 + 13] - p.y, kids[i * 16 + 14] - p.z) - this.o.r; let q = 0; while (q < last && e > dist[q] * k) q++; put(q, i, 1); }
    }
    for (const { m, t, v } of lods) { m.count = v; m.visible = v > 0; if (!v) continue; for (const [a, w] of [[m.instanceMatrix, 16], [t, 4]]) { a.clearUpdateRanges(); a.addUpdateRange(0, v * w); a.needsUpdate = true; } }
  }
  dispose() { for (const { m } of this.lods) { m.geometry.dispose(); m.dispose(); } this.mat.dispose(); this.depth.dispose(); }
}

const WHEELS = /_(waka(b)?|ute|camper[a-z]?|camioneta|auto|bobil|bil(b)?|car[rnm]|kar(b)?|taxi|bakkie|kuruma|kei|coche(b)?|furgo|fourgon|voiture|amaxi(b)?|agrotiko|utilitaria|ape|quatre|renault(b)?|willys[a-z]?|suv(b)?|van|jeeps|minibus)$/;
/** Old kit herds → the breeds that take their places (figures/animals.js, made smooth by beasts.js). */
const HERD = { nz_hipi: ['sheep'], pt_ovejas: ['sheep'], es_ovejas: ['sheep'], sn_sheep: ['sheep'], za_skaap: ['sheep'], sn_loaghtan: ['sheepSuffolk'], no_sau: ['sheep', 'sheepSuffolk'], co_cabra: ['goatWhite', 'goatBrown'], co_cabras: ['goatWhite', 'goatBrown'], es_cabras: ['goatBrown', 'goatWhite'], ma_goats: ['goatBrown', 'goatWhite'], gr_agriogida: ['goatBrown'], pt_guanacos: ['vicuna'], an_llamas: ['llama', 'llamaBrown'], an_alpacas: ['alpaca'], ma_camels: ['dromedary'], au_camel: ['dromedary'], au_roo: ['kangaroo'], au_emu: ['emu'], za_volstruis: ['ostrich'], za_bontebok: ['springbok'], co_vacas: ['zebu'], es_vacas: ['jersey'], au_cows: ['angus'], es_pottokas: ['ponyBay'], co_caballos: ['ponyBay', 'ponyChestnut'] };

/** The props of a world: they take over from the kit models once those are in. */
export class Props {
  constructor(world) { this.world = world; this.sets = []; this.seen = new Set(); this.group = new THREE.Group(); this.group.name = 'Engine props'; this.last = null; this.share = 1; }
  /** Places for a recipe: spots [{ x, y, z, a (turn), s, seed }] → its pieces. */
  _add(name, spots, geo) {
    const U = this.world.U3, R = RECIPES[name], land = this.world.land, h = (x, z) => (land?.has?.(x, z) ? land.linAt(x, z) : this.world.terrain.heightAt(x, z));
    for (const part of build(name)) {
      const M = [], T = [], groups = [], m = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), P = new THREE.Vector3(), S = new THREE.Vector3();
      for (const q of spots) {
        const c = Math.cos(q.a), s = Math.sin(q.a), at = (x, z) => [q.x + (c * x + s * z) * q.s, q.z + (-s * x + c * z) * q.s], a0 = T.length / 4; let r = 0, sx = 0, sz = 0;
        const list = part.kids({ r: rng(q.seed), slope: (z0, z1) => (h(...at(0, z1)) - h(...at(0, z0))) / Math.abs(z1 - z0), wx: q.x, wz: q.z, geo }); if (!list.length) continue;
        for (const e of list) { const [x, z] = at(e.x, e.z); m.compose(P.set(x, q.y + (e.y || 0) * q.s, z), Q.setFromEuler(E.set(e.tx || 0, q.a + (e.a || 0), e.tz || 0, 'YXZ')), S.set((e.sx ?? 1) * q.s, (e.sy ?? 1) * q.s, (e.sz ?? 1) * q.s)); M.push(...m.elements); T.push(...(e.t || [0, 0, 0, 0])); sx += x; sz += z; }
        sx /= list.length; sz /= list.length; for (let i = a0; i < T.length / 4; i++) r = Math.max(r, Math.hypot(M[i * 16 + 12] - sx, M[i * 16 + 14] - sz)); groups.push({ x: sx, z: sz, r: r + part.r, a: a0, b: T.length / 4 });
      }
      if (!T.length) continue; const set = new PropSet(part, U, { kids: new Float32Array(M), tint: new Float32Array(T), groups }); this.sets.push(set); this.group.add(set.group);
    }
    this.last = null; void R;
  }
  /** Every beast of an old herd model, a live one in its place and turned its way. */
  _herds(sets) {
    const te = this.world.terrain, out = this.herds = new THREE.Group(); out.name = 'Kit herds'; this.hm = new Map();
    for (const s of sets) { const kinds = HERD[s.asset]; if (!kinds) continue; const g = s.meshes.find(Boolean).geometry, small = /sheep|goat/.test(kinds[0]), groups = gather(piecesOf(g), .03), beast = (q) => q.s[1] > .35 && q.s[1] < (small ? 1.5 : 3) && Math.max(q.s[0], q.s[2]) > .45 && Math.max(q.s[0], q.s[2]) < 3.6, all = groups.filter(beast).map((q) => ({ ...lie(g, q.tris), h: q.s[1] })), rest = groups.filter((q) => !beast(q) && (q.s[1] > 1.4 || Math.max(...q.s) > 3.6)); if (!all.length) continue;
      for (const it of s.items) { const e = it.m.elements, a = Math.atan2(e[8], e[10]), k = Math.hypot(e[8], e[9], e[10]), c = Math.cos(a) * k, n = Math.sin(a) * k, H = new Herds(); all.forEach((q, i) => { const x = it.x + c * q.x + n * q.z, z = it.z - n * q.x + c * q.z, turn = a + q.yaw + (Math.sin(x * 3.1 + z) > 0 ? 0 : Math.PI); H.add(kinds[(i * 7 + (it.x | 0)) % 3 ? 0 : kinds.length - 1], x, te.heightAt(x, z) - .02, z, turn); }); for (const m of H.meshes(this.hm, te.uniforms.uTime, 'Kit herd')) out.add(m); } const kept = rest.length && facesOf(g, rest.flatMap((q) => q.tris)); if (kept) s.meshes.forEach((m) => { if (m) m.geometry = kept; }); else s.reach = -1; }
    if (out.children.length) this.world.scene.add(out);
  }
  /** Old models whose new ones are here step back; what of them stays (a gate, a hut) keeps its place. */
  _take() {
    const te = this.world.terrain, kits = te.placed, seed = (q) => Math.abs(Math.round(q.x * 7.3 + q.z * 13.7)) | 0;
    if (kits?.sets && !this.seen.has(kits)) { this.seen.add(kits); for (const s of kits.sets) { const names = [].concat(RECIPES.of[s.asset] || []); if (!names.length) continue; const spots = s.items.map((it) => { const e = it.m.elements, k = Math.hypot(e[8], e[9], e[10]); return { x: it.x, y: it.y, z: it.z, a: Math.atan2(e[8], e[10]), s: k, seed: seed(it) }; }); for (const n of names) this._add(n, spots, s.meshes.find(Boolean).geometry); const keep = RECIPES.keep[s.asset]; if (keep) s.meshes.forEach((m) => { if (m) { m.geometry = keepParts(m.geometry, keep); m.computeBoundingSphere(); } }); else s.reach = -1; } this._herds(kits.sets); swapCars(kits.sets, loadKits).catch(() => {}); kits.tick(this.world.view || this.world.camera, true); }
    for (const T of [te.homes, te.oldTown]) if (T?.items && !this.seen.has(T)) { this.seen.add(T); const by = {}; for (const q of T.items) if (HOMES[q.asset]) { (by[q.asset] ||= []).push(q); q.reach = -1; q.on = false; q.mesh.setVisibleAt(q.i, false); } for (const [a, l] of Object.entries(by)) for (const n of [].concat(HOMES[a])) this._add(n, l.map((q) => ({ x: q.x, y: q.y, z: q.z, a: q.rot, s: q.scale || 1, seed: seed(q) }))); }
  }
  /** Parked vehicles stand on the ground that is drawn, level with it: set once each, when the land under one is in. */
  _park(p) {
    const T = this.world.terrain.placed, land = this.world.land; if (!T?.sets || !land?.has) return; let n = 0; const U = new THREE.Vector3(), F = new THREE.Vector3(), S = new THREE.Vector3(), h = (x, z) => { const r = land.roadDist(x, z); return land.linAt(x, z) + (land.verge && r < 6.4 ? land.verge(r, x, z) : 0); };
    for (const s of T.sets) { if (!WHEELS.test(s.asset)) continue; const b = (s.box ||= (() => { const g = s.meshes.find(Boolean).geometry; g.boundingBox || g.computeBoundingBox(); return g.boundingBox; })());
      for (const it of s.items) { if (it.parked || !it.ground || Math.hypot(it.x - p.x, it.z - p.z) > 320 || !land.has(it.x, it.z)) continue; it.parked = true; const e = it.m.elements, k = Math.hypot(e[8], e[9], e[10]), a = Math.atan2(e[8], e[10]), c = Math.cos(a), q = Math.sin(a), w = (b.max.x - b.min.x) * .4 * k, l = (b.max.z - b.min.z) * .32 * k, at = (x, z) => h(it.x + c * x + q * z, it.z - q * x + c * z), y = [at(w, l), at(-w, l), at(w, -l), at(-w, -l)], m = y.reduce((u, v) => u + v) / 4; if (Math.max(...y) - Math.min(...y) > 1.6 || Math.abs(m - it.y) > 2.5) continue;
        F.set(q * 2 * l, (y[0] + y[1] - y[2] - y[3]) / 2, c * 2 * l).normalize(); S.set(c * 2 * w, (y[0] + y[2] - y[1] - y[3]) / 2, -q * 2 * w).normalize(); U.crossVectors(F, S).normalize(); S.crossVectors(U, F); it.m.makeBasis(S, U, F).scale(new THREE.Vector3(k, k, k)).setPosition(it.x, m + .015, it.z); n++; } }
    if (n) T.tick(this.world.view || this.world.camera, true);
  }
  update(p, d, tan, dens = 1) {
    { const reach = this.world.own?.herdM; if (reach && this.herds) for (const m of this.herds.children) { const s = m.boundingSphere || m.geometry.boundingSphere; if (s) m.visible = Math.hypot(s.center.x - p.x, s.center.z - p.z) < reach + s.radius; } }   // (a flock a kilometre off is a few dots: not drawn, where a route asks)
    this._take(); if ((this.n = (this.n || 0) + 1) % 30 === 1 || this.world._preload) this._park(p); if (!this.sets.length) return; const f = Math.hypot(d.x, d.z) || 1, fx = d.x / f, fz = d.z / f, L = this.last, k = (.55 + .45 * dens) * (this.world.eased ? .7 : 1);
    if (L && L.k === k && Math.hypot(p.x - L.x, p.z - L.z) < 2.5 && Math.abs(p.y - L.y) < 4 && fx * L.fx + fz * L.fz > .9985) return; this.last = { x: p.x, y: p.y, z: p.z, fx, fz, k };
    for (const s of this.sets) s.update(p, fx, fz, tan, k);
  }
  dispose() { for (const s of this.sets) s.dispose(); this.herds?.children.forEach((m) => m.dispose()); for (const m of this.hm?.values() || []) m.dispose(); }
}
