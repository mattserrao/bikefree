// Toolbox: the red-rock desert's plant communities (Out West; plants phase 4, 27 Nov 2026 — claude/desert-plant-life-
// plan.md). Which plants grow where, as a table: graph-city.js's land-cover loop asks desertCommunity() at each spot
// and plants from the answer. Every name here must be in the map's kit (upstate-trees.js makeUpstateTrees({ desert })):
// test/desert-plants.test.mjs holds them to it.
//
//   const cm = desertCommunity(city, x, z, landCode, metresFromRoad, LAND)  → { role, trees, shrubs, list, clump, tumble }
//   pickShrub(cm.list, r)  → a shrub's name

// [plants phase 4, 27 Nov] the red-rock desert's plant communities (claude/desert-plant-life-plan.md). Each: trees (the
// chance a cell's spot holds one, by the map's mix role), shrubs (the chance it holds a shrub) and their mix, tumble
// (a tumbleweed fetched up beside one), clump (the mean number more of the same round each shrub), grove (the chance a
// tree has a second beside it: pinyon-juniper canopy runs 15–30% — NRCS R048AY342UT — which one tree per 8 m can't
// reach). desertCommunity picks one from the cover, the height above sea level (the
// world's y), the slope and which way it faces, the creek and the road, and scales it: steep risers bare, benches and
// north faces fuller.
// [ride test 29 Nov] "fewer leafy trees, more cacti, scrubby things": the pinyon-juniper and upper benches' trees
// about half as thick (and fewer groves), their shrubs thicker with more prickly pear, cholla, barrel and yucca; cacti on
// the sage and low flats and the verges too
// [arid, 29 Nov] (user: "Out West should be more desert and arid") trees only along the creek and washes (riparian) and
// in town; the benches and the plateau a scattered juniper at most — sage, bitterbrush, cliffrose, cacti instead
export const DESERT_COMMUNITIES = {
  riparian: { clump: 1.5, grove: .6, role: 'riparian', trees: .4, shrubs: .3, list: [['rabbitbrush', 30], ['saltbush', 25], ['sage2', 20], ['snakeweed', 15], ['tumbleweed', 10]] },
  dune: { clump: 2.5, role: 'woods', trees: .004, shrubs: .22, list: [['sandsage', 50], ['rabbitbrush', 14], ['ephedra', 14], ['snakeweed2', 10], ['yucca', 8], ['pricklyPear', 4]] },
  ponderosa: { clump: 1.5, grove: 0, role: 'ponderosa', trees: 0.02, shrubs: 0.39, list: [['manzanita', 32], ['bitterbrush', 28], ['sage', 18], ['cliffrose', 8], ['snakeweed', 8], ['yucca', 6]] },
  upper: { clump: 1.5, grove: 0, role: 'upper', trees: 0.02, shrubs: 0.51, list: [['bitterbrush', 18], ['cliffrose', 16], ['sage', 14], ['manzanita', 10], ['snakeweed', 10], ['yucca', 12], ['pricklyPear', 12], ['cholla', 4], ['redrock', 6]] },
  pj: { clump: 1.8, grove: 0, role: 'woods', trees: 0.025, shrubs: 0.57, list: [['sage', 16], ['sage2', 10], ['snakeweed', 12], ['cliffrose', 10], ['yucca', 14], ['yuccaStalk', 4], ['pricklyPear', 18], ['pricklyPear2', 6], ['bitterbrush', 5], ['cholla', 8], ['barrel', 4], ['redrock', 7]] },
  sage: { clump: 3, role: 'woods', trees: .015, shrubs: .6, tumble: .07, list: [['sage', 20], ['sage2', 15], ['rabbitbrush', 14], ['snakeweed', 12], ['ephedra', 7], ['saltbush', 5], ['pricklyPear', 11], ['pricklyPear2', 5], ['yucca', 7], ['yuccaStalk', 3], ['cholla', 5], ['barrel', 2], ['redrock', 1]] },
  lowflat: { clump: 3, role: 'woods', trees: .005, shrubs: .55, tumble: .06, list: [['saltbush', 22], ['blackbrush', 18], ['snakeweed', 16], ['sage', 12], ['rabbitbrush', 9], ['ephedra', 8], ['pricklyPear', 9], ['cholla', 5], ['barrel', 3]] },
  slick: { clump: 0.5, role: 'woods', trees: .02, shrubs: .13, list: [['redrock', 26], ['redrock2', 14], ['blackbrush', 16], ['sage', 12], ['barrel', 10], ['pricklyPear', 10], ['ephedra', 12]] },
  verge: { clump: 1, role: 'woods', trees: 0, shrubs: .48, tumble: .03, list: [['snakeweed', 30], ['snakeweed2', 14], ['rabbitbrush', 20], ['tumbleweed', 10], ['saltbush', 8], ['tumbleweed2', 4], ['sage2', 6], ['pricklyPear', 5], ['yucca', 3]] },
};
export const pickShrub = (list, r) => { let tot = 0; for (const [, w] of list) tot += w; let a = 0; for (const [n, w] of list) { a += w / tot; if (r <= a) return n; } return list[list.length - 1][0]; };
/** The community at (x, z) on cover c, de m from the road's edge (the land-cover loop's spot), scaled for its ground. */
export function desertCommunity(city, x, z, c, de, LAND) {
  const W = city.world, h = (px, pz) => W._groundH(px, pz), y = h(x, z);
  const gx = (h(x + 8, z) - h(x - 8, z)) / 16, gz = (h(x, z + 8) - h(x, z - 8)) / 16, slope = Math.hypot(gx, gz);
  let base;
  // (the creek's band: water — the land's own water cells — within ~30 m; the world has no nearWater, so before this
  //  the desert's cottonwoods only grew on the odd wetland cell: the census found no riparian plants at all)
  let wet = c === LAND.wetland;
  for (let k = 0; k < 12 && !wet; k++) { const a = k * .5236, d = k % 2 ? 28 : 14; wet = city.landAt?.(x + Math.cos(a) * d, z + Math.sin(a) * d) === LAND.water || !!city.inWater?.(x + Math.cos(a) * d, z + Math.sin(a) * d); }
  if (wet) base = DESERT_COMMUNITIES.riparian;
  else if (c === LAND.sand) base = DESERT_COMMUNITIES.dune;
  else if (de > 3 && de < 10 && c !== LAND.pj) base = DESERT_COMMUNITIES.verge;   // (the road's disturbed strip)
  else if (c === LAND.slick) base = DESERT_COMMUNITIES.slick;
  else if (y > 1950 && c === LAND.pj) base = DESERT_COMMUNITIES.ponderosa;   // (the Moquith plateau's woods, ~2,000 m and up)
  else if (c === LAND.pj) base = y > 1720 ? DESERT_COMMUNITIES.upper : DESERT_COMMUNITIES.pj;
  else if (c === LAND.sage) base = y < 1560 ? DESERT_COMMUNITIES.lowflat : DESERT_COMMUNITIES.sage;
  else base = DESERT_COMMUNITIES.verge;   // (the town's ground: a weedy lot)
  // steep risers (the terraced cliff bands) bare; a north face (the ground rising to the south: +z is south) fuller
  const steep = 1 - Math.min(1, Math.max(0, (slope - .45) / .5)) * .75, north = gz > .12 ? 1.35 : gz < -.12 ? .85 : 1;
  return { ...base, trees: base.trees * steep * north, shrubs: Math.min(.9, base.shrubs * steep * north) };
}
