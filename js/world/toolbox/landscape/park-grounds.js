// A city park's own grounds round a route: its trees one by one from the map, and its paths over the lawns. [central park, 19 Dec 2026]
//   "parkGrounds": { "file": "routes/scenes/<id>-park.json", "reachM": 420, "path": "#…", "bridle": "#…", "drive": "#…" }      the file: tools/centralpark_park.py
//   const G = await loadGrounds(cfg)      G.treeTiles({ toLocal, heightAt, index, low }) → { key: [tree records] }      new ParkPaths(parent, G, cfg, { toLocal, heightAt, index, low }).dispose()
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

export async function loadGrounds(cfg) {
  const d = await (await fetch(new URL(`../../../../${cfg.file}`, import.meta.url))).json();
  d.treeTiles = ({ toLocal, heightAt, index, low, tileM = 192 }) => {
    const tiles = {}; d.trees.forEach(([la, lo, sp, s], i) => {
      const p = toLocal(la, lo); if (index.nearest(p.x, p.z, 7.5) || low && !index.nearest(p.x, p.z, 260) && i % 2) return;
      const k = s * (cfg.treeScale || 1); (tiles[`park:${Math.floor(p.x / tileM)},${Math.floor(p.z / tileM)}`] ||= []).push({ x: p.x, y: heightAt(p.x, p.z) - .08, z: p.z, sp, v: 0, s: k, sy: k * (.94 + .12 * hash(i)), rot: hash(i * 1.7) * 6.283 });
    }); return tiles;
  };
  return d;
}

const WIDTH = { path: 3.2, bridle: 4, plaza: 7, drive: 8 }, KIND = { path: 0, bridle: 1, plaza: 2, drive: 3 };
export class ParkPaths {
  constructor(parent, data, cfg, { toLocal, heightAt, index, low = false }) {
    this.group = new THREE.Group(); this.group.name = 'Park paths'; parent.add(this.group); const C = 800, chunks = new Map(), reach = (cfg.reachM || 420) * (low ? .5 : 1), step = low ? 5 : 2.6;
    for (const [kind, line] of data.paths) {
      const raw = line.map(([la, lo]) => toLocal(la, lo)), P = []; if (raw.length < 2) continue;
      for (let i = 0; i + 1 < raw.length; i++) { const a = raw[i], b = raw[i + 1], L = Math.hypot(b.x - a.x, b.z - a.z), n = Math.max(1, Math.round(L / step)); for (let k = 0; k < n; k++) P.push({ x: a.x + (b.x - a.x) * k / n, z: a.z + (b.z - a.z) * k / n }); } P.push(raw[raw.length - 1]);
      const half = WIDTH[kind] / 2, across = low ? 1 : 2; let run = 0, last = null;
      for (let i = 0; i < P.length; i++) {
        const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)], L = Math.hypot(b.x - a.x, b.z - a.z) || 1, nx = -(b.z - a.z) / L, nz = (b.x - a.x) / L, q = P[i], hit = index.nearest(q.x, q.z, reach); if (i) run += Math.hypot(q.x - P[i - 1].x, q.z - P[i - 1].z);
        if (!hit || hit.d < 9.6) { last = null; continue; }
        const key = `${Math.floor(q.x / C)},${Math.floor(q.z / C)}`, c = chunks.get(key) || chunks.set(key, { p: [], n: [], k: [], i: [] }).get(key), row = [], lift = .07 + Math.min(.16, hit.d * .0006);
        const put = (o) => { for (let j = 0; j <= across; j++) { const t = -1 + 2 * j / across, x = q.x + nx * half * t, z = q.z + nz * half * t; o.p.push(x, heightAt(x, z) + lift, z); o.n.push(0, 1, 0); o.k.push(t, KIND[kind], run, half); } return o.p.length / 3 - across - 1; };
        row.c = c; row.at = put(c); if (last) { const from = last.c === c ? last.at : (() => { const s = last.vals, at = c.p.length / 3; c.p.push(...s.p); c.n.push(...s.n); c.k.push(...s.k); return at; })(); for (let j = 0; j < across; j++) { const A = from + j, B = from + j + 1, D = row.at + j, E = row.at + j + 1; c.i.push(A, B, E, A, E, D); } }
        const n3 = (across + 1) * 3, n4 = (across + 1) * 4; row.vals = { p: c.p.slice(row.at * 3, row.at * 3 + n3), n: c.n.slice(row.at * 3, row.at * 3 + n3), k: c.k.slice(row.at * 4, row.at * 4 + n4) }; last = row;
      }
    }
    const col = (h) => new THREE.Color(h), m = this.material = new THREE.MeshStandardMaterial({ roughness: .95, metalness: 0, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -6 });
    m.onBeforeCompile = (s) => {
      s.uniforms.uPk = { value: [col(cfg.path || '#8f8b83'), col(cfg.bridle || '#9a8468'), col(cfg.plaza || '#a39b8c'), col(cfg.drive || '#83827e')] };
      s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec4 aP; varying vec4 vP; varying vec3 vPw;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvP = aP; vPw = (modelMatrix * vec4(position, 1.)).xyz;');
      s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nuniform vec3 uPk[4]; varying vec4 vP; varying vec3 vPw;\n${HASH_GLSL}`).replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        { vec2 w = vPw.xz; float fine = 1. - smoothstep(.03, .14, fwidth(w.x) + fwidth(w.y)), e = (1. - abs(vP.x)) * vP.w; vec3 c = vP.y < .5 ? uPk[0] : vP.y < 1.5 ? uPk[1] : vP.y < 2.5 ? uPk[2] : uPk[3]; c *= .9 + .16 * vn2(w * .35) + ((vn2(w * 24.) - .5) * .26) * fine;
          if (vP.y < .5 || vP.y > 1.5) { vec2 g = w * mat2(.8, .6, -.6, .8) / .42, f = abs(fract(g) - .5); c *= 1. - .22 * smoothstep(.45, .49, max(f.x, f.y)) * fine; c = mix(c, vec3(.42, .4, .36), smoothstep(.24, .16, e) * .7); }
          else if (e + (vn2(w * 1.7) - .5) * .7 < .28) discard;
          float leaf = step(.965, hw21(floor(w * 5.))) * fine; c = mix(c, mix(vec3(.45, .16, .03), vec3(.55, .33, .05), hw21(floor(w * 5.) + 7.)), leaf); diffuseColor.rgb = c; }`);
    };
    m.customProgramCacheKey = () => 'bf-park-paths-1';
    for (const [k, c] of chunks) if (c.i.length) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(c.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(c.n, 3)); g.setAttribute('aP', new THREE.Float32BufferAttribute(c.k, 4)); g.setIndex(c.i); g.computeBoundingSphere(); const q = new THREE.Mesh(g, m); q.name = `Park paths ${k}`; q.receiveShadow = true; q.userData.bake = false; this.group.add(q); }
  }
  dispose() { this.group.traverse((o) => o.isMesh && o.geometry.dispose()); this.group.parent?.remove(this.group); this.material.dispose(); }
}
