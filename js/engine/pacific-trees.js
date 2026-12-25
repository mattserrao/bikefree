// Trees of the California coast that species.js has only in a tamer form: Monterey cypress, flat dark plates held up by bare pale limbs and combed inland by the wind; the bigger, denser one of a sheltered garden; the low dark coast oak of the hollows. (24 Dec 2026, Big Sur)
// New names only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { mulga0: 'montecypress' }. Joined to the engine by one line in more-trees.js.
/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const PACIFIC_KINDS = {
  montecypress: ['windpine', 10.5, 6.4, [.036, .062, .026]], montecypresstall: ['windpine', 14, 7.0, [.040, .068, .028]],
  coyotebrush: ['round', 2.3, 2.1, [.074, .086, .040]],      // (the grey-green bush of the sea slopes, head high)
  coastoak: ['round', 8.5, 6.6, [.046, .072, .026]],
};
