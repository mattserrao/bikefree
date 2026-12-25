// Northern-forest placement for "forest-edge" scenes: a continuous canopy that starts a few metres
// past a mown verge, thinned by distance from the camera in nested tiers (near ⊃ mid ⊃ far), so a
// tree never moves when its tile changes tier — trees only appear as you approach.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence, smoothstep } from '../core/random.js';
import { PACK_META } from '../packs/meta.js';

export const TILE_M = 192;
const CELL_M = 7.5;                     // jittered grid → ~178 candidates per hectare
const TIER_KEEP = [1, .62, .4];         // near / mid / far share of the full stand
const SUFFIX = ['', '-lod', '-far'];

// Mountain planting by data ("vegetation.zones"): which pack's species grow in which elevation band, on the shady
// and sunny sides, above the treeline; and which pack models play each part of the forest floor and the open
// ground. Without "zones" the planner keeps Going-to-the-Sun's Glacier planting (these defaults).
const DEFAULT_ROLES = {
  snag: ['snag0', 'snag1'], regrowth: ['lodgepole0', 'lodgepole1'], fireweed: 'fireweed',
  log: ['log0', 'log1'], stump: 'stump1', moss: 'mossmat0', branch: 'branch1', stone: 'stone1',
  creekShrub: 'willow', dryShrub: 'juniper', moistShrub: ['thimbleberry', 'serviceberry'],
  krummholz: ['krummholz0', 'krummholz1'], chute: ['alder0', 'alder1'], talus: ['talus0', 'talus1'],
  openPlant: ['beargrass', 'huckleberry'], dryPlant: 'huckleberry',
  giants: 'cedar|whemlock|espruce|larch', broadCrowns: 'cedar|whemlock',
};
const weighted = (mix) => { const e = Object.entries(mix), t = e.reduce((a, [, w]) => a + w, 0); let c = 0; return e.map(([n, w]) => [n, (c += w / t)]); };
const pickFrom = (table, r) => { for (const [n, c] of table) if (r <= c) return n; return table.at(-1)[0]; };

export class ForestPlanner {
  constructor(config, landscape, index, heightAt, clearings, route = null) {
    const v = config.vegetation || {};
    this.route = route;
    // a scene can keep more of the stand in the outer tiers (Going-to-the-Sun: dense, even cover far off)
    this.keep = v.tierKeep || TIER_KEEP;
    // windows: every so often the trees between the road and a lake open up for a view across the water
    //   { everyM, lengthM, reachM (corridor: shore + road distance), keep (share of trees left standing) }
    this.bareBelowM = v.bareBelowM ?? null; this.offPaving = !!v.offPaving;
    this.maxSlope = v.maxSlope;   // [iconic]
    this.noStones = !!config.rocks && config.rocks.crags !== 0;
    this.windows = v.windows && route ? { everyM: 900, lengthM: 170, reachM: 260, keep: .1, ...v.windows } : null;
    this.species = Object.entries(v.species || { maple: .45, spruce: .2, hemlock: .12, birch: .13, whitepine: .1 });
    this.edge = { mown: v.edge?.mownM ?? 9, shrub: v.edge?.shrubM ?? 13 };
    this.landscape = landscape; this.index = index; this.heightAt = heightAt; this.clearings = clearings;
    this.seed = config.seed || 1;
    this.scale = v.treeScale || [.85, 1.15];
    // mountains (Glacier): species and density come from the landform's vegetation zones
    this.zones = !!landscape.mountain;
    // data-driven zones (Alpe d'Huez and later routes): bands of species mixes from the scene
    const Z = v.zones;
    this.pack = Z?.pack || 'northern-rockies';
    this.roles = { ...DEFAULT_ROLES, ...(Z?.roles || {}) };
    this.giants = new RegExp(this.roles.giants); this.broadCrowns = new RegExp(this.roles.broadCrowns);
    this.zoneData = Z?.bands ? {
      maxSlope: Z.maxSlope, sinkM: Z.sinkM,   // [colombia 2] no tree on ground steeper than maxSlope; sinkM: a trunk set this much deeper per unit of slope (its downhill side hung in the air on a cut bank)
      bands: Z.bands.map((b) => ({ maxM: b.maxM ?? Infinity, mix: weighted(b.mix), shady: b.shady && weighted(b.shady), sunny: b.sunny && weighted(b.sunny), wet: b.wet && weighted(b.wet) })),
      alpine: Z.alpine && weighted(Z.alpine), broadleaf: Z.broadleaf && weighted(Z.broadleaf), conifer: Z.conifer && weighted(Z.conifer), evergreen: Z.evergreen && weighted(Z.evergreen),
      broadleafMaxM: Z.broadleafMaxM,   // [japan] above this height (m) no broadleaf or town trees, whatever the land cover says
      town: Z.town && weighted(Z.town),   // [ascenso polish, 12 Dec] built-up land cover: the yards' and streets' own trees
      // ([km18 feel, 13 Dec] stands: [{ fromM, toM, reachM, share, mix }] — a planted stand beside one stretch of road (KM 18's
      //  Los Pinos: the Pinus patula plantations the place is named for): within reachM of the road between fromM and toM, a
      //  share of the trees come from mix instead of the band)
      stands: (Z.stands || []).map((t) => ({ fromM: t.fromM, toM: t.toM, reachM: t.reachM ?? 120, share: t.share ?? .5, mix: weighted(t.mix) })),
    } : null;
    this.density = v.forestDensity ?? 1;
    this.crowns = Z?.crowns || null; this.roadHalf = (config.road?.widthM ?? 7) / 2;   // [ascenso polish]
    this.rich = !!v.rich;   // age mix, leaning trees, forest floor and shrubs (Going-to-the-Sun)
  }

  /** 0…1 forest cover at a point (used by the trees and the distant canopy). */
  cover(x, z, roadD = null) {
    const d = roadD ?? (this.index.nearest(x, z, 60)?.d ?? 60);
    const shore = this.landscape.shoreAt ? this.landscape.shoreAt(x, z) : Infinity;
    if (shore < 3 || this.landscape.isWater?.(x, z, this.heightAt(x, z))) return 0;
    if (this.clearings?.at(x, z)) return 0;
    if (this.zones) return this.landscape.vegetationAt(x, z).forest * smoothstep(this.edge.mown - 1, this.edge.shrub + 3, d) * smoothstep(3, 14, shore);
    // lake glimpses: the woods thin out between the road and a nearby shore
    return smoothstep(this.edge.mown - 1, this.edge.shrub + 3, d) * smoothstep(3, 14, shore) * (.35 + .65 * smoothstep(150, 230, shore + d));
  }

  _pick(rand, shore, roadD) {
    // conifers and pines crowd the shores; birch likes the bright edges
    let total = 0;
    const weights = this.species.map(([name, w]) => {
      let k = w;
      if (shore < 150 && ['spruce', 'hemlock', 'whitepine'].includes(name)) k *= 1.9;
      if (roadD < 30 && name === 'birch') k *= 2.2;
      total += k; return [name, k];
    });
    let r = rand() * total;
    for (const [name, k] of weights) { r -= k; if (r <= 0) return name; }
    return weights.at(-1)[0];
  }

  /** Mountain species by zone: west-side cedar–hemlock valleys, spruce–fir–larch slopes, the dry east side. */
  _zoneSpecies(v, y, r) {
    const Z = this.zoneData;
    if (Z) {
      if (v.alpine > .45 && Z.alpine) return pickFrom(Z.alpine, r);
      if (v.lc === 10 && Z.town && !(y > (Z.broadleafMaxM ?? Infinity))) return pickFrom(Z.town, r);   // ([ascenso polish] the flowering trees live in town, not in the wild)
      if (v.lc === 12 && Z.orchard) return pickFrom(Z.orchard, r);   // [new regions 2] (what stands over tea: silver oaks)
      // mapped woods (land cover) say broadleaf or conifer
      if (v.leaf === 1 && Z.broadleaf && !(y > (Z.broadleafMaxM ?? Infinity))) return pickFrom(Z.broadleaf, r);
      if (v.leaf === 2 && Z.conifer && y > 900) return pickFrom(Z.conifer, r);
      if (v.leaf === 2 && Z.evergreen) return pickFrom(Z.evergreen, r);   // [big sur treatment] mapped conifer woods at any height (redwood canyons beside bare slopes), where a scene names them
      const b = Z.bands.find((band) => y < band.maxM) || Z.bands.at(-1);
      if (b.wet && v.valley > .45 && v.moist > .6) return pickFrom(b.wet, r);
      if (b.shady && v.north > .5) return pickFrom(b.shady, r);
      if (b.sunny && (v.south ?? 0) > .45) return pickFrom(b.sunny, r);
      return pickFrom(b.mix, r);
    }
    if (v.alpine > .45) return r < .8 ? 'subfir' : 'espruce';
    if (v.east > .5) return v.valley > .35 && r < .3 ? 'espruce' : r < .45 ? 'aspen' : r < .82 ? 'lodgepole' : r < .92 ? 'subfir' : 'espruce';
    if (y < 1250) return v.valley + v.north > .5 ? (r < .45 ? 'cedar' : r < .8 ? 'whemlock' : r < .9 ? 'larch' : 'espruce') : (r < .25 ? 'cedar' : r < .5 ? 'whemlock' : r < .7 ? 'larch' : r < .85 ? 'lodgepole' : 'espruce');
    if (y < 1650) return r < .35 ? 'espruce' : r < .55 ? 'subfir' : r < .72 ? 'larch' : r < .9 ? 'lodgepole' : 'whemlock';
    return r < .55 ? 'subfir' : r < .88 ? 'espruce' : 'larch';
  }

  /**
   * In a window (a gap in the trees for a view)? Between the road and a lake, or with `downhill`, on the low
   * side of the road where the land falls away toward the valley. Road distances cached per 32 m cell.
   */
  _inWindow(x, z, y, shore, roadHit, cache) {
    const W = this.windows;
    if (!W || (shore > W.reachM && !W.downhill && !W.at)) return false;
    let hit = roadHit;
    if (!hit) {
      const key = `${Math.floor(x / 32)},${Math.floor(z / 32)}`;
      if (!cache.has(key)) cache.set(key, this.index.nearest(Math.floor(x / 32) * 32 + 16, Math.floor(z / 32) * 32 + 16, W.reachM));
      hit = cache.get(key);
    }
    if (!hit) return false;
    const sM = this.route.dist[hit.i];
    const lake = shore + hit.d < W.reachM;
    const low = hit.d < (W.downhillM ?? W.reachM * .6) && y < hit.ele - 4;
    // the real viewpoints: always open toward the lake and down the valley
    if (W.at && (lake || low) && W.at.some((a) => Math.abs(sM - a) < (W.atLengthM ?? 160) / 2)) return true;
    if (!lake && !(W.downhill && low)) return false;
    return windowAt(sM, W, this.seed);
  }

  _zoneTile(cx, cz, tier) {
    const windowCache = new Map();
    const rand = randomSequence((cx * 92837111 ^ cz * 689287499) + this.seed * 7 + 31);
    const lists = {};
    const matrix = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
    const e = new THREE.Euler(0, 0, 0, 'YXZ');
    const R0 = this.roles, rocky = new Set([R0.stone, ...(R0.talus || [])]);
    const add = (name, x, y, z, k, rot, ky = k, tilt = 0, tiltDir = 0) => {
      if (this.noStones && name === R0.stone) return;   // [shared rocks] (the crags bring better ones)
      // [iconic] vegetation.maxSlope: no plant on a face steeper than this (rise over run, over 3 m); loose rock may lie there
      if (this.maxSlope && !rocky.has(name) && Math.hypot(this.heightAt(x + 1.5, z) - this.heightAt(x - 1.5, z), this.heightAt(x, z + 1.5) - this.heightAt(x, z - 1.5)) / 3 > this.maxSlope) return;
      if (tilt) { e.set(Math.cos(tiltDir) * tilt, rot, Math.sin(tiltDir) * tilt); q.setFromEuler(e); } else q.setFromAxisAngle(up, rot);
      p.set(x, y, z); s.set(k, ky * (.92 + (rot % 1) * .16), k);
      (lists[name] ||= []).push(matrix.compose(p, q, s).clone());
    };
    const rich = this.rich;   // Glacier: age mix, leaning trees, a forest floor
    const n = Math.round(TILE_M / CELL_M);
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const jx = rand(), jz = rand(), rank = rand(), pick = rand(), size = rand(), rot = rand() * Math.PI * 2, extra = rand();
      if (rank > this.keep[tier]) continue;
      const x = cx * TILE_M + (i + .15 + jx * .7) * CELL_M, z = cz * TILE_M + (j + .15 + jz * .7) * CELL_M;
      const near = this.index.nearest(x, z, 60), roadD = near ? near.d : 60;
      if (roadD < this.edge.mown) continue;
      const shore = this.landscape.shoreAt ? this.landscape.shoreAt(x, z) : Infinity;
      if (shore < 3 || (this.clearings && this.clearings.at(x, z)) || this.landscape.bridgeAt(x, z, 10) || this.landscape.creekAt(x, z)) continue;
      const y = this.heightAt(x, z);
      if (this.bareBelowM != null && y < this.bareBelowM) continue;   // [peru-bolivia] (a salt flat)
      if (this.offPaving && this.landscape.pavedAt?.(x, z)) continue;   // [spain] (no shrub on Madrid's squares)
      if (this.windows && extra > this.windows.keep && this._inWindow(x, z, y, shore, near, windowCache)) continue;
      if (this.landscape.isWater?.(x, z, y)) continue;
      const v = this.landscape.vegetationAt(x, z);
      if (v.slope > (this.zoneData?.maxSlope ?? 1.25)) continue;   // cliffs
      // [colombia 2] (a scene with sinkM) none on the bank cut for the road: the ground drawn there is lower than the trees' own height, and they hung in the air
      if (this.zoneData?.sinkM && near && this.route?.ele && roadD < 34 && Math.abs(y - this.route.ele[near.i]) > (roadD - 3) * .6) continue;
      const edge = smoothstep(this.edge.mown - 1, this.edge.shrub + 3, roadD) * smoothstep(3, 14, shore);
      // an old burn: silver snags, more thinly, over fireweed and young lodgepole
      const burn = this.landscape.burnAt?.(x, z) || 0;
      const R = this.roles;
      if (burn > .5 && pick < v.forest * edge * this.density) {
        if (extra < .36) add(`${R.snag[size < .5 ? 0 : 1]}${SUFFIX[tier]}`, x, y - .2, z, .7 + size * .45, rot);
        else if (extra < .58) add(`${R.regrowth[size < .5 ? 0 : 1]}${SUFFIX[tier]}`, x, y - .1, z, .18 + size * .22, rot);   // young regrowth
        else if (tier === 0 && extra < .75) add(R.fireweed, x, y - .05, z, .9 + size * .4, rot);
        continue;
      }
      if (pick < v.forest * edge * this.density) {
        let species = this._zoneSpecies(v, y, extra);
        // ([km18 feel] a planted stand by this stretch of road)
        const st = this.zoneData?.stands.length && near && this.route ? this.zoneData.stands.find((t) => { const sM = this.route.dist[near.i]; return sM >= t.fromM && sM <= t.toM && roadD < t.reachM; }) : null;
        if (st && v.lc !== 10 && ((extra * 13.7) % 1) < st.share) species = pickFrom(st.mix, (extra * 7.3) % 1);
        // ([italy] a species from the scene's second pack — chestnuts beside the Alps' — has its count there: without it the near trees were not drawn)
        const variants = PACK_META[this.pack].variants[species] ?? Object.values(PACK_META).find((m) => m.variants?.[species])?.variants[species] ?? 1;
        const variant = tier ? 0 : Math.floor(size * variants) % variants;   // one variant beyond the near tier: fewer draw calls
        // trees shrink toward the treeline
        let k = (this.scale[0] + (this.scale[1] - this.scale[0]) * ((size * 7.31) % 1)) * (1 - v.alpine * .45);
        let tilt = 0;
        if (rich) {
          // an age mix: saplings in the gaps, a few old giants in the valleys (cedar, hemlock, spruce, larch)
          const age = ((jx + jz) * 7.13 + size * 3.7) % 1;
          if (age < .12) k *= .3 + age * 1.8;
          else if (age > .955 && v.valley > .25 && roadD > 22 && this.giants.test(species)) k *= 1.32 + (age - .955) * 5;
          // a few lean (snow creep on the slopes)
          if (age > .2 && age < .42) tilt = (.025 + (age - .2) * .25) * (1 + v.slope * .6);
        }
        // broad drooping crowns keep clear of the chase camera above the road
        if (rich && roadD < 14 && this.broadCrowns.test(species)) k = Math.min(k, .85);
        // [ascenso polish, 12 Dec] (owner: "many trees whose branches are in the road") zones.crowns: { species: [crown
        // radius m, crown base m] } — a tree stands its crown's radius + 1.5 m clear of the road's edge, unless its crown
        // starts 5.5 m up or more (it may arch over the road then); and it doesn't lean in toward the road
        const C = this.crowns?.[species];
        if (C) {
          const need = this.roadHalf + 1.5 + (C[1] * k >= 5.5 ? 0 : C[0] * k);
          if (roadD < need) continue;
          if (roadD < need + 6) tilt = 0;
        }
        add(`${species}${variant}${SUFFIX[tier]}`, x, y - .2 - (this.zoneData?.sinkM ? this.zoneData.sinkM * v.slope * k + (near && roadD < 26 ? Math.max(0, Math.min(2.4, (y - this.route.ele[near.i] - .8) * .5)) : 0) : 0), z, k * (1 - v.alpine * .2), rot, k, tilt, rot * 1.7);
        continue;
      }
      // open ground: avalanche-chute alder, treeline krummholz, talus on the steep, meadow flowers by the road
      if (tier === 2) continue;
      if (rich && tier === 0 && this.crowns && roadD < this.roadHalf + 4.5) continue;   // ([ascenso polish] a zones.crowns scene: the open ground's shrubs and agaves stand clear of the rider, 8 m out)
      if (rich && tier === 0) {
        // the forest floor near the road: down logs and stumps, moss, fallen branches, mossy stones;
        // shrubs by kind: willow by the creeks, thimbleberry in the moist valley, juniper on the dry rocks
        const floor = v.forest > .35 || burn > .5;
        const r2 = (extra * 7.77 + size * 3.3) % 1;
        if (floor && r2 < .045 && roadD > 15) { add(R.log[burn > .5 || r2 < .015 ? 1 : 0], x, y - .05, z, .8 + size * .5, rot, undefined, Math.min(.3, v.slope * .5), rot + 1.57); continue; }
        if (floor && r2 < .07) { add(R.stump, x, y - .08, z, .55 + size * .7, rot); continue; }
        if (floor && burn < .5 && r2 < .14 && v.moist > .4) { add(R.moss, x, y - .03, z, .7 + size * .9, rot); continue; }
        if (floor && r2 < .18) { add(R.branch, x, y, z, .6 + size * .7, rot); continue; }
        if (r2 < .22 && v.slope > .15) { add(R.stone, x, y - .06, z, .5 + size * 1.1, rot); continue; }
        if (this.landscape.nearCreek?.(x, z, 10) && r2 < .5) { add(R.creekShrub, x, y - .05, z, .8 + size * .6, rot); continue; }
        if (v.east > .5 && v.slope > .2 && r2 > .9) { add(R.dryShrub, x, y - .05, z, .8 + size * .6, rot); continue; }
        if (v.east < .5 && v.moist > .55 && v.alpine < .3 && r2 > .88) { add(R.moistShrub[r2 > .96 ? 1 : 0], x, y - .05, z, .8 + size * .5, rot); continue; }
      }
      if (v.alpine > .35 && v.alpine < .9 && extra < .12 * v.alpine) add(R.krummholz[size < .5 ? 0 : 1], x, y - .1, z, .8 + size * .6, rot);
      else if (extra < v.scrub * .22 && v.slope > .3) add(R.chute[size < .5 ? 0 : 1], x, y - .1, z, .8 + size * .7, rot);
      else if (tier === 0 && v.slope > .55 && extra > .78) add(R.talus[size < .6 ? 0 : 1], x, y - .15, z, .7 + size * 1.4, rot);
      else if (tier === 0 && extra > .5 && extra < .62) add(v.east > .5 ? R.dryPlant : R.openPlant[size < .55 ? 0 : 1], x, y - .05, z, .8 + size * .5, rot);
    }
    return lists;
  }

  /** Instance lists for one tile at a tier (0 near, 1 mid, 2 far). */
  tile(cx, cz, tier) {
    if (this.zones) return this._zoneTile(cx, cz, tier);
    const rand = randomSequence((cx * 92837111 ^ cz * 689287499) + this.seed * 7 + 31);
    const lists = {};
    const matrix = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
    const add = (name, x, y, z, k, rot) => {
      q.setFromAxisAngle(up, rot); p.set(x, y, z); s.set(k, k * (.92 + (rot % 1) * .16), k);
      (lists[name] ||= []).push(matrix.compose(p, q, s).clone());
    };
    const n = Math.round(TILE_M / CELL_M);
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      // every random draw happens for every point in the same order, whatever the tier
      const jx = rand(), jz = rand(), rank = rand(), pick = rand(), size = rand(), rot = rand() * Math.PI * 2, extra = rand();
      if (rank > this.keep[tier]) continue;
      const x = cx * TILE_M + (i + .15 + jx * .7) * CELL_M, z = cz * TILE_M + (j + .15 + jz * .7) * CELL_M;
      const near = this.index.nearest(x, z, 60), roadD = near ? near.d : 60;
      if (roadD < this.edge.mown) {
        if (tier === 0 && roadD > 6.5 && extra < .05) add('goldenrod', x, this.heightAt(x, z) - .05, z, .8 + size * .5, rot);
        continue;
      }
      const shore = this.landscape.shoreAt ? this.landscape.shoreAt(x, z) : Infinity;
      if (shore < 3 || (this.clearings && this.clearings.at(x, z))) continue;
      const y = this.heightAt(x, z);
      if (this.landscape.isWater?.(x, z, y)) continue;
      if (roadD < this.edge.shrub) {
        // the brushy edge: saplings, birch, goldenrod and the odd boulder
        if (tier === 2) continue;
        if (extra < .45) add(`sapling${extra < .2 ? 1 : 0}`, x, y - .05, z, .7 + size * .7, rot);
        else if (extra < .62) add(`birch${size < .5 ? 0 : 1}${SUFFIX[tier]}`, x, y - .1, z, .55 + size * .3, rot);
        else if (extra < .66 && tier === 0) add(`boulder${size < .6 ? 0 : 1}`, x, y - .2, z, .6 + size * .7, rot);
        else if (tier === 0) add(extra < .85 ? 'goldenrod' : 'blueberry', x, y - .05, z, .8 + size * .5, rot);
        continue;
      }
      if (shore < 8) continue;
      if (shore + roadD < 200 && extra > .3) continue;   // view corridor toward the water
      const species = this._pick(randomSequence(Math.floor(pick * 1e9)), shore, roadD);
      const variant = tier === 2 ? 0 : Math.floor(size * PACK_META.northeast.variants[species]) % PACK_META.northeast.variants[species];
      const k = this.scale[0] + (this.scale[1] - this.scale[0]) * ((size * 7.31) % 1);
      add(`${species}${variant}${SUFFIX[tier]}`, x, y - .2, z, k, rot);
      if (tier === 0 && extra < .06) add(`boulder${extra < .03 ? 0 : 1}`, x + 3, this.heightAt(x + 3, z) - .25, z, .5 + size * .6, rot);
      else if (tier === 0 && extra > .8) add(extra > .9 ? 'blueberry' : 'sapling1', x - 2.5, this.heightAt(x - 2.5, z) - .05, z, .8 + size * .4, rot);
    }
    return lists;
  }
}

/** Is route distance sM inside a view window? Each window a little different in length and placement. */
export function windowAt(sM, W, seed = 1) {
  const k = Math.floor(sM / W.everyM);
  const h = Math.sin(k * 12.9898 + seed) * 43758.5453, r = h - Math.floor(h);
  const start = k * W.everyM + r * (W.everyM - W.lengthM * 1.4), len = W.lengthM * (.7 + r * .7);
  return sM > start && sM < start + len;
}

/** Spatial lookup of cleared ground (lawns, camp lots, driveways). */
export function makeClearings(items, cell = 64) {
  const grid = new Map();
  const put = (c, k) => { const key = `${k[0]},${k[1]}`; (grid.get(key) || grid.set(key, []).get(key)).push(c); };
  for (const c of items) {
    const r = c.r + (c.len || 0);
    for (let x = Math.floor((c.x - r) / cell); x <= Math.floor((c.x + r) / cell); x++)
      for (let z = Math.floor((c.z - r) / cell); z <= Math.floor((c.z + r) / cell); z++) put(c, [x, z]);
  }
  return {
    items,
    at(x, z) {
      const list = grid.get(`${Math.floor(x / cell)},${Math.floor(z / cell)}`);
      if (!list) return false;
      for (const c of list) {
        if (c.len) {   // capsule from (x,z) along (dx,dz) for len metres
          const t = Math.max(0, Math.min(c.len, (x - c.x) * c.dx + (z - c.z) * c.dz));
          if (Math.hypot(x - c.x - c.dx * t, z - c.z - c.dz * t) < c.r) return true;
        } else if (Math.hypot(x - c.x, z - c.z) < c.r) return true;
      }
      return false;
    },
  };
}
