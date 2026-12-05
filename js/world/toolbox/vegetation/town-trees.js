// Toolbox vegetation: town trees as grown models — a city scene's street, park and yard trees handed to the tree
// engine (the lake woods' trees: upstate-trees.js forms, grown models near the ride, cards beyond) in place of the
// city's instanced lollipops (Osnabrück v3, owner 3 Dec 2026: "trees by the See are correct, but trees in Osnabrück
// proper are the old style" — go: "use closest existing model, keep this to Osnabrück").
//
// A scene turns it on with "streetTrees": { "engine": { … } } (city.js _treesJob keeps placing the spots as before —
// clear of carriageways, walls, the kit's furniture — and hands them here instead of drawing them):
//   "engine": {
//     "mix": { "elm": 12, "beech": 7, … },   // grown species (upstate-trees.js; park forms elm and plane too), weights
//     "turn": [.25, .4, .35],                 // the share of green / turning / turned crowns
//     "size": [.5, .72],                      // scale range (× the species' grown height: elm 26 m, beech 21 m …)
//     "nearM": 30,                            // within this of the ride the grown model is drawn (else a card)
//     "scatter": true                         // the scene's scattered trees (vegetation.trees) grown the same way
//   }
// The species stand in for the town's real ones (see the scene's note: the mix follows the OSM trees tagged with a
// genus in the map's box). A tree's crown is held clear of the nearest wall: its scale is capped by the free space.
import { hash } from '../core/mesh-builder.js';

// the crown radius (m) of each grown form at scale 1 (upstate-trees.js SPECIES / PARK_SPECIES: R)
const CROWN_R = { ginkgo: 5, elm: 9, plane: 8.5, beech: 7, redoak: 8, sugarmaple: 6.5, redmaple: 5.2, birch: 3.8, whiteash: 5.5, blackcherry: 4.6, hickory: 4.8, willow: 6.5, pinoak: 6.5 };

export class TownTrees {
  constructor(config) {
    this.C = config;
    const mix = Object.entries(config.mix || { beech: 1 });
    const total = mix.reduce((a, [, w]) => a + w, 0);
    let acc = 0; this.cum = mix.map(([name, w]) => [name, (acc += w) / total]);
    this.species = mix.map(([name]) => name);
    this.turn = config.turn || [.25, .4, .35];
    this.size = config.size || [.5, .72];
    this.nearM = config.nearM ?? 30;
  }
  /** The engine's record for a city tree spot t ({x, z, y?, seed}) at road distance d, or null; `free(x, z, r)`: no
   *  wall within r m. Species `sp` is the grown name; the engine's kit has it as `tt_<sp>` (stylized-terrain.js). */
  record(t, d, y, free) {
    const u = hash(t.x * 12.9898 + t.z * 78.233), sp = this.cum.find(([, c]) => u <= c)?.[0] || this.cum.at(-1)[0];
    const w = hash(t.x * 3.1 + t.z * 7.7 + 11), T = this.turn;
    const v = w < T[0] ? 0 : w < T[0] + T[1] ? 1 : 2;
    let s = this.size[0] + (this.size[1] - this.size[0]) * hash(t.x * 5.3 + t.z * 2.9 + 3) * (t.s || 1);
    // the crown clear of the walls: the free space round the trunk (+1.5 m: a crown brushing a facade is real)
    let room = 1.5;
    for (const r of [8, 6, 4.5, 3, 2]) if (free(t.x, t.z, r)) { room = r; break; }
    s = Math.max(.36, Math.min(s, (room + 1.5) / (CROWN_R[sp] || 7)));
    const rec = { x: t.x, y, z: t.z, sp: `tt_${sp}`, v, s, sy: s * (.92 + hash(t.x + t.z * 1.7) * .16), rot: hash(t.z * 4.1 - t.x) * 6.283, ruled: true };
    if (d < this.nearM) rec.near = true;
    return rec;
  }
}
