// Two trees that stand in flower along the coast roads of central Vietnam in early summer, for the engine: the flame tree (phượng vĩ), wide and flat and scarlet, and the crape myrtle (bằng lăng), round and violet. [haivan treatment, 25 Dec 2026]
// New names only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { guayacan0: 'phuongvi' }. The forms are the engine's own. Joined to the engine by the line at the foot of more-trees.js. Off unless a route asks.
// Look at them: node tools/showcase/rshoot.mjs haivan --line "t.jpg::phuongvi,banglang::{}"
/** name → [form, height, reach, leaves' colour (linear), 'bloom'], as in species.js */
export const ANNAM_KINDS = {
  phuongvi: ['acacia', 8.6, 7.2, [.46, .045, .016], 'bloom'],
  banglang: ['round', 8.8, 4.2, [.24, .10, .34], 'bloom'],
};
