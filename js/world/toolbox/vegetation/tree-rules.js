// Toolbox vegetation: the world-wide planting rules (user, 30 Nov 2026 — tree-look-test: "increase the size of trees by
// 25%. Ensure large tree species (such as giant redwoods …) are large and towering. As a rule, reduce the planting of
// trees by 50% world wide").
//
// Every planner keeps deciding where trees stand; these rules are applied once, where the trees reach the tree engine
// (TreeEngine.setTile), so every map and route scene gets them without a planner of its own changing:
//   - half the trees kept: a hash of the tree's position (the same tree every visit, every machine), so stands thin
//     evenly — no planner's pattern (a row, a hedge) is cut on one side only;
//   - the kept trees 25 % bigger (width and height);
//   - the giants (the tall conifers and the old-growth dominants: Big Sur's and Yosemite's canyon "fir" — the redwoods
//     and big firs —, white pine, hemlock, spruce, larch, ponderosa, the Camillus old growth's dominants) taller again
//     and a little wider, so they tower over the rest.
// Small plants (the understory, shrubs, saplings: under SMALL_M at their planted size) are neither thinned nor grown.
// A record already ruled (`ruled: true` — a planner that applied the rules itself, like the old growth whose 3D trunks
// and root flares must match their cards) is left alone; so is a list planted again (the endless map's replant).

export const TREE_RULES = { keep: .5, grow: 1.25, giantUp: 1.3, giantOut: 1.1, smallM: 4.5 };
/** The giant species, by kit key (a scene's names too: fir0, fir1). */
export const GIANT = /^(fir\d*|redwood|sequoia|whitepine|hemlock|spruce|alpspruce|larch|ponderosa|sugarmapleF|beechF|hickory|basswood)$/;

const fr = (v) => v - Math.floor(v);
/** 0–1 from a position (a 10 cm grid; a different hash from the engine's swap jitter, so thinning and swaps don't line up). */
export function plantHash(x, z) {
  const qx = Math.floor(x * 10 + .5), qz = Math.floor(z * 10 + .5);
  return fr(Math.sin(qx * 12.9898 + qz * 78.233 + 4.1) * 43758.5453);
}
/** Is a tree at (x, z) one of the half kept? */
export const keepTree = (x, z) => plantHash(x, z) < TREE_RULES.keep;
/** [width, height] factors for a species. */
export function growOf(sp) {
  const G = TREE_RULES.grow;
  return GIANT.test(sp) ? [G * TREE_RULES.giantOut, G * TREE_RULES.giantUp] : [G, G];
}
/**
 * One record ruled (in place): false when it's thinned out. `heightOf(record)`: its height as planted (m), to tell the
 * small plants (never thinned or grown). Marks it `ruled`.
 */
export function ruleTree(t, heightOf) {
  if (t.ruled) return true;
  const h = heightOf(t);
  if (!(h >= TREE_RULES.smallM)) { t.ruled = true; return true; }
  if (!keepTree(t.x, t.z)) return false;
  const [gw, gh] = growOf(t.sp), sy = t.sy ?? t.s;
  t.s *= gw; t.sy = sy * gh; t.ruled = true;
  if (t.cut > 0) t.cut *= gh;   // (a card's trunk cut, m above the base: on with the height)
  return true;
}
/** A tile's records ruled, the array compacted in place (callers that keep the array — proxies, canopy shade — see the same trees). */
export function ruleTrees(trees, heightOf) {
  if (!trees || trees._ruled) return trees;
  let k = 0;
  for (let i = 0; i < trees.length; i++) { const t = trees[i]; if (ruleTree(t, heightOf)) trees[k++] = t; }
  trees.length = k;
  try { Object.defineProperty(trees, '_ruled', { value: true, enumerable: false, configurable: true }); } catch { /* (a frozen list) */ }
  return trees;
}
