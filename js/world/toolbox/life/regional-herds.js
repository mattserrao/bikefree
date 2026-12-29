// The regions' own animals along a country route. [route polish 5, 17 Dec 2026 — the owner: "Animals that fit the region"; 37 routes had nothing moving]
// Small groups in the open ground beside the road, out of the villages: grazing, a few walking a slow circle (figures/animals.js: all of it on the GPU).
//   const herds = new RegionalHerds(parent, landscape, route, index, uTime, { country, id, buildings, low }); herds.tick(camera); herds.dispose()
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { roadNear } from '../core/geo.js';
import { Herds } from './figures/animals.js';

/** country → groups: { k: kinds (the first the commonest), n: [least, most], above / below: metres of altitude, w: how often, near: metres from the road } */
const REGION = {
  france: [{ k: ['charolais'], n: [4, 8], below: 1300 }, { k: ['sheep', 'sheepSuffolk'], n: [8, 14] }, { k: ['ponyBay', 'ponyGrey'], n: [2, 4], below: 900, w: .5 }, { k: ['brownSwiss', 'jersey'], n: [5, 9], above: 900 }, { k: ['chamois'], n: [3, 5], above: 1400, w: .7 }],
  italy: [{ k: ['sheep'], n: [8, 14] }, { k: ['charolais'], n: [4, 7], below: 900 }, { k: ['donkey', 'donkeyBrown'], n: [2, 3], w: .5 }, { k: ['goatBrown', 'goatWhite'], n: [4, 8], w: .7 }, { k: ['brownSwiss'], n: [5, 8], above: 1000, w: 2 }, { k: ['chamois'], n: [3, 5], above: 1500 }],
  spain: [{ k: ['sheep', 'sheepSuffolk'], n: [8, 14] }, { k: ['jersey'], n: [4, 8] }, { k: ['goatBrown', 'goatWhite'], n: [5, 9] }, { k: ['ponyBay', 'ponyChestnut'], n: [3, 5], w: .7 }],
  greece: [{ k: ['goatBrown', 'goatWhite'], n: [6, 12], w: 2 }, { k: ['sheep'], n: [8, 14] }, { k: ['donkey', 'donkeyBrown'], n: [2, 3], w: .8 }],
  norway: [{ k: ['sheep', 'sheepSuffolk'], n: [5, 10], w: 1.5 }, { k: ['reindeer'], n: [5, 10], above: 250, w: 1.6 }, { k: ['goatWhite', 'goatBrown'], n: [5, 9] }, { k: ['ponyChestnut'], n: [2, 3], below: 200, w: .5 }],
  switzerland: [{ k: ['brownSwiss'], n: [5, 10], w: 2 }, { k: ['goatWhite', 'goatBrown'], n: [4, 8] }, { k: ['sheepSuffolk', 'sheep'], n: [7, 12] }, { k: ['chamois'], n: [3, 6], above: 1500 }],
  austria: [{ k: ['brownSwiss', 'jersey'], n: [5, 10], w: 2 }, { k: ['ponyChestnut'], n: [2, 4], w: .7 }, { k: ['sheep'], n: [7, 12] }, { k: ['chamois'], n: [3, 6], above: 1500 }],
  japan: [{ k: ['sika'], n: [3, 6], w: 1 }],
  australia: [{ k: ['kangaroo'], n: [4, 8], w: 2 }, { k: ['sheep'], n: [8, 14] }, { k: ['angus'], n: [4, 8], w: .8 }],
  newzealand: [{ k: ['sheep', 'sheepSuffolk'], n: [10, 18], w: 2.4 }, { k: ['redDeerHind', 'redDeer'], n: [5, 9] }, { k: ['holstein'], n: [5, 9], w: .8 }, { k: ['angus'], n: [4, 7], w: .7 }],
  southafrica: [{ k: ['springbok'], n: [5, 9], w: 1.4 }, { k: ['ostrich'], n: [3, 6], w: 1.2 }, { k: ['sheep'], n: [8, 13] }, { k: ['zebra'], n: [3, 5], w: .6 }],
  morocco: [{ k: ['goatBrown', 'goatWhite'], n: [6, 12], w: 1.6 }, { k: ['sheep'], n: [8, 13] }, { k: ['donkey', 'donkeyBrown'], n: [2, 3] }, { k: ['dromedary', 'dromedarySaddle'], n: [3, 5], w: .5 }],
  chile: [{ k: ['vicuna'], n: [5, 10], w: 2 }, { k: ['sheep'], n: [8, 14] }, { k: ['ponyBay', 'ponyChestnut'], n: [3, 5], w: .9 }],   // (the vicuña model stands in for its cousin the guanaco)
  argentina: [{ k: ['vicuna'], n: [5, 10], w: 1.6 }, { k: ['sheep'], n: [8, 14], w: 1.4 }, { k: ['ponyBay', 'ponyChestnut'], n: [3, 5], w: .7 }],
  peru: [{ k: ['llama', 'llamaBrown'], n: [4, 7], w: 1.5 }, { k: ['alpaca'], n: [6, 11], w: 1.5 }, { k: ['sheep'], n: [7, 12] }, { k: ['donkey'], n: [2, 3], w: .5 }],
  bolivia: [{ k: ['llama', 'llamaBrown'], n: [5, 9], w: 1.5 }, { k: ['vicuna'], n: [4, 7], above: 3000, w: 1.4 }, { k: ['donkey'], n: [2, 3], w: .4 }],
  // the new regions (22 Dec 2026)
  kenya: [{ k: ['zebra'], n: [5, 10], w: 2 }, { k: ['gazelle'], n: [6, 12], w: 1.6 }, { k: ['giraffe'], n: [2, 5], w: 1.3, near: 22 }, { k: ['warthog'], n: [2, 5] }, { k: ['buffalo'], n: [4, 8], w: .8, near: 24 }],
  rwanda: [{ k: ['ankole'], n: [3, 6], w: 1.4 }, { k: ['goatBrown', 'goatWhite'], n: [4, 8] }], vietnam: [{ k: ['waterbuffalo'], n: [2, 5], w: 2 }, { k: ['duckPekin'], n: [8, 14], below: 60 }, { k: ['goatBrown'], n: [4, 7], above: 300 }],
  iceland: [{ k: ['sheep', 'sheepSuffolk'], n: [4, 8], w: 1.6 }, { k: ['icehorse', 'ponyBay', 'ponyGrey'], n: [4, 9], w: 1.6 }, { k: ['puffin'], n: [10, 18], below: 60, w: .6, near: 10 }], brazil: [{ k: ['zebu'], n: [5, 9] }, { k: ['ponyBay'], n: [2, 4], w: .6 }],
  britain: [{ k: ['sheep', 'sheepSuffolk'], n: [8, 14], w: 2.4 }, { k: ['highland'], n: [3, 6], w: .7 }, { k: ['holstein'], n: [5, 9], below: 250 }],
  // [new regions 2, 22 Dec 2026]
  pakistan: [{ k: ['goatBrown', 'goatWhite'], n: [6, 12], w: 2 }, { k: ['sheep'], n: [7, 12] }, { k: ['donkey', 'donkeyBrown'], n: [1, 3], w: .5 }, { k: ['jersey'], n: [2, 4], w: .6 }],
  kyrgyzstan: [{ k: ['ponyBay', 'ponyChestnut', 'ponyGrey'], n: [5, 11], w: 2.4 }, { k: ['sheep'], n: [12, 20], w: 2 }, { k: ['goatBrown'], n: [4, 8], w: .7 }, { k: ['brownSwiss'], n: [4, 8], w: .8 }],
  srilanka: [{ k: ['zebu'], n: [2, 4] }, { k: ['goatBrown'], n: [3, 6], w: .7 }], emirates: [{ k: ['goatBrown', 'goatWhite'], n: [5, 10], w: 2 }, { k: ['donkeyBrown', 'donkey'], n: [2, 4] }, { k: ['dromedary'], n: [3, 6], below: 420, w: 1.2 }],
  montenegro: [{ k: ['goatBrown', 'goatWhite'], n: [5, 10], w: 1.6 }, { k: ['sheep'], n: [8, 14], above: 700 }, { k: ['donkey', 'donkeyBrown'], n: [2, 3], w: .6 }],
  colombia: [{ k: ['zebu'], n: [5, 9], w: 1.6 }, { k: ['ponyBay', 'ponyChestnut'], n: [2, 4] }, { k: ['donkeyBrown'], n: [1, 2], w: .5 }],
};
/** …and by route, where the country's list doesn't fit. */
const ROUTE = {
  cartagena: [],      // [cartagena treatment] (a city lap: nothing grazes there)
  merzouga: [{ k: ['dromedary', 'dromedarySaddle'], n: [4, 8], w: 3 }, { k: ['goatBrown'], n: [5, 9] }], silverton: [{ k: ['kangarooRed'], n: [4, 8], w: 2 }, { k: ['emu'], n: [3, 6], w: 1.8 }, { k: ['goatBrown', 'goatWhite'], n: [5, 9] }],
  hellsgate: [{ k: ['plainszebra'], n: [6, 12], w: 2.4 }, { k: ['giraffe'], n: [2, 5], w: 1.8, near: 22 }, { k: ['gazelle'], n: [6, 12], w: 1.6 }, { k: ['warthog'], n: [2, 5], w: 1.2 }, { k: ['buffalo'], n: [4, 9], near: 24 }], timanfaya: [{ k: ['dromedarySaddle'], n: [8, 14], w: 1 }], lemmon: [{ k: ['muleDeer'], n: [2, 5] }],
  iten: [{ k: ['goatPied', 'goatTan', 'goatBelted'], n: [6, 12], w: 3 }, { k: ['ankole'], n: [3, 6], w: 1.4 }, { k: ['donkeyBrown'], n: [2, 4], w: 1 }],      // [iten treatment] farms, no wild herds
  capepoint: [{ k: ['ostrich'], n: [3, 6], w: 1.4 }, { k: ['zebra'], n: [3, 5] }, { k: ['springbok'], n: [4, 7] }, { k: ['penguin'], n: [10, 18], below: 12, w: 1.5, near: 12 }], swartberg: [{ k: ['ostrich'], n: [5, 10], w: 2 }, { k: ['springbok'], n: [5, 9] }, { k: ['sheep'], n: [8, 12] }],
  sacalobra: [{ k: ['goatBrown'], n: [4, 8], w: 2 }, { k: ['sheep'], n: [6, 10] }], santorini: [{ k: ['donkey', 'donkeyBrown'], n: [2, 4], w: 2 }, { k: ['goatWhite'], n: [4, 7] }], lofoten: [{ k: ['sheep', 'sheepSuffolk'], n: [5, 10] }, { k: ['reindeer'], n: [3, 6], w: .6 }],
  roubaix: [{ k: ['charolais', 'holstein'], n: [5, 9], w: 2 }, { k: ['ponyGrey', 'ponyBay'], n: [2, 4] }, { k: ['sheep'], n: [7, 12] }], falls: [{ k: ['kangaroo'], n: [4, 8], w: 2 }, { k: ['angus'], n: [4, 8] }, { k: ['emu'], n: [2, 4], w: .6 }],
  atlantic: [{ k: ['sheep', 'sheepSuffolk'], n: [4, 7] }],      // [atlantic, second round] sheep alone out on the skerries
  hardknott: [{ k: ['herdwick'], n: [7, 13], w: 2 }],      // [hardknott treatment]
  snaefell: [{ k: ['loaghtan'], n: [5, 10], w: 2 }, { k: ['sheep'], n: [6, 11], below: 330 }],      // [snaefell treatment]
  dalsnibba: [{ k: ['sheep'], n: [5, 9], below: 820 }, { k: ['goatWhite', 'goatBrown'], n: [4, 7], below: 820 }, { k: ['reindeer'], n: [5, 9], above: 820, below: 1040, w: 1.4 }],      // [dalsnibba treatment] (nothing grazes on the snow)
  denali: [],      // [denali treatment] (its animals have places of their own: herdSpots, herdCrossing)
  vallesagrado: [],      // [vallesagrado treatment] (chance stood them in the maize: herdSpots)
  lavaux: [], paris: [], madrid: [], tokyo: [], sydney: [], marrakech: [{ k: ['dromedarySaddle'], n: [3, 4] }, { k: ['donkey'], n: [2, 3] }],
};
const SIZE = { giraffe: 3.4, buffalo: 1.9, ankole: 2, waterbuffalo: 1.8, highland: 1.8, puffin: .5, penguin: .7, dromedary: 2.6, dromedarySaddle: 2.6 };
export const herdsFor = (country, id = '') => ROUTE[Object.keys(ROUTE).find((k) => String(id).startsWith(k))] || REGION[country] || [];

/** Where they stand (pure): [{ s, kinds: [...], list: [{ kind, x, y, z, yaw, walk, radius }] }]. */
export function planHerds(L, route, index, { groups = [], buildings = [], everyM = 1150, most = 16, seed = 977, toM = Infinity } = {}) {
  if (!groups.length) return [];
  const rand = randomSequence(seed), end = Math.min(toM, (route.turnS || route.total) - 250), out = [], G = 60, grid = new Map();
  for (const b of buildings || []) { const k = `${Math.floor(b.x / G)},${Math.floor(b.z / G)}`; (grid.get(k) || grid.set(k, []).get(k)).push(b); }
  const built = (x, z) => { const i = Math.floor(x / G), j = Math.floor(z / G); for (let a = -1; a <= 1; a++) for (let c = -1; c <= 1; c++) if ((grid.get(`${i + a},${j + c}`) || []).some((b) => Math.hypot(b.x - x, b.z - z) < (b.r || 8) + 16)) return true; return false; };
  const ok = (x, z, y0) => { if (L.padTopAt?.(x, z) != null) return null; const y = L.heightAt(x, z); if (y0 != null && Math.abs(y - y0) > 9) return null; const sl = Math.hypot(L.heightAt(x + 3, z) - y, L.heightAt(x, z + 3) - y) / 3; return sl > .42 || L.isWater?.(x, z, y) || L.bridgeAt?.(x, z, 10) || L.creekAt?.(x, z) || roadNear(index, x, z, 8.5) ? null : y; };
  const step = Math.max(everyM, end / most);
  for (let s0 = 350; s0 < end; s0 += step) {
    let put = null;
    for (let t = 0; t < 14 && !put; t++) {
      const s = s0 + rand() * step * .8, p = L.frameAt(Math.min(s, end)), alt = p.y, fit = groups.filter((g) => (g.above == null || alt > g.above) && (g.below == null || alt < g.below)); if (!fit.length) break;
      let r = rand() * fit.reduce((a, g) => a + (g.w ?? 1), 0); const g = fit.find((q) => (r -= q.w ?? 1) < 0) || fit[0];
      const side = rand() < .5 ? 1 : -1, off = (g.near ?? 12) + rand() * 13, cx = p.x - p.fz * side * off, cz = p.z + p.fx * side * off, cy = ok(cx, cz, p.y); if (cy == null || built(cx, cz) || t < 10 && cy < p.y - .7) continue;   // (seen from the saddle: level with the road or above it, if there is such a place)
      const n = g.n[0] + Math.floor(rand() * (g.n[1] - g.n[0] + 1)), list = [], big = SIZE[g.k[0]] || 1.5, face = rand() * 6.28;
      for (let k = 0, q = 0; k < n && q < 90; q++) {
        const a = rand() * 6.28, d = Math.sqrt(rand()) * (4 + n * big * .75), x = cx + Math.cos(a) * d, z = cz + Math.sin(a) * d, y = ok(x, z, cy); if (y == null || built(x, z) || list.some((o) => Math.hypot(o.x - x, o.z - z) < big)) continue;
        const kind = g.k[rand() < .68 ? 0 : Math.floor(rand() * g.k.length)], flat = Math.abs(L.heightAt(x + 3, z) - L.heightAt(x - 3, z)) + Math.abs(L.heightAt(x, z + 3) - L.heightAt(x, z - 3)) < .5;
        list.push({ kind, x, y: y - .02, z, yaw: face + (rand() - .5) * 2.4, walk: flat && rand() < .16, radius: 2 + rand() * 1.5 }); k++;
      }
      if (list.length >= Math.min(2, g.n[0])) put = { s, x: cx, z: cz, list };
    }
    if (put) out.push(put);
  }
  return out;
}

export class RegionalHerds {
  constructor(parent, landscape, route, index, uTime, { country, id, buildings, low = false } = {}) {
    this.group = new THREE.Group(); this.group.name = 'Animals of the region'; parent.add(this.group);
    this.plan = planHerds(landscape, route, index, { groups: herdsFor(country, id), buildings, ...(country === 'japan' ? { most: low ? 4 : 7 } : {}), ...(/^uyuni/.test(id) ? { toM: 2700, everyM: 600 } : {}), ...(/^athens/.test(id) ? { toM: 24800 } : {}),   /* ([athens treatment] nor in the city's parks) */   /* (nothing grazes on the salt) */ ...(low ? { most: 9, everyM: 1800 } : {}) });
    this.materials = new Map(); this.sets = []; this.t = 0;
    for (const g of this.plan) { const h = new Herds(); for (const a of g.list) h.add(a.kind, a.x, a.y, a.z, a.yaw, a); const meshes = h.meshes(this.materials, uTime, 'Herd'); meshes.forEach((m) => { m.visible = false; this.group.add(m); }); this.sets.push({ x: g.x, z: g.z, meshes }); }
    this.count = this.plan.reduce((a, g) => a + g.list.length, 0);
  }
  /** Only the herds within reach are drawn. */
  tick(camera) { if (this.t++ % 15) return; const c = camera.position || camera; for (const s of this.sets) { const on = Math.hypot(s.x - c.x, s.z - c.z) < 520; if (s.meshes[0]?.visible !== on) s.meshes.forEach((m) => { m.visible = on; }); } }
  dispose() { for (const s of this.sets) s.meshes.forEach((m) => m.dispose()); for (const m of this.materials.values()) { m.userData.depth?.dispose(); m.dispose(); } this.group.removeFromParent(); }
}
