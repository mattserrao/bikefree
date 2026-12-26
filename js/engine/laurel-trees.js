// The laurel forest of the Canaries and Madeira for the engine: dark, glossy crowns that close over a road, leaning trunks of many stems under moss, and the tree heath that grows among them where the cloud drags. [masca treatment, 25 Dec 2026]
// New names only: trees: { beech0: 'laureltree', beech1: 'laurelyoung', ash0: 'treeheath' } in a route's ENGINE_ROUTES entry. Joined by the lines at the foot of more-trees.js.

/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const LAUREL_KINDS = {
  laureltree: ['laurel', 14.5, 5.8, [.019, .046, .013]],      // til and viñátigo, grown
  laurelyoung: ['laurel', 9.5, 4.0, [.028, .062, .016]],
  treeheath: ['brezo', 7.2, 2.6, [.040, .056, .026]],
};
export const LAUREL_CROWNS = {
  laurel: { bare: .30, env: (t) => (.62 + .50 * Math.sin(Math.PI * (.10 + .80 * t)) ** .7) * (.90 + .14 * Math.sin(t * 17)), clumps: 24, per: 30, spray: 'small', size: .37, bend: .17, trunk: .026, flat: .62, stems: 3 },
  brezo: { bare: .34, env: (t) => (.70 + .42 * Math.sin(Math.PI * t)) * (.80 + .26 * Math.sin(t * 23)), clumps: 15, per: 22, spray: 'fine', size: .36, bend: .26, trunk: .017, flat: .70, stems: 3 },
};
/** Moss from the ground to the first limbs. */
export const LAUREL_BARK = { laurel: ['#66693f', '#3a3a28'], brezo: ['#6e5f48', '#443a2e'] };
