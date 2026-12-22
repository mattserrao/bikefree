// How far the ground lies under the road's surface d m from its middle: a gentle bank in the country (the land is raised to
// it, land-worker.js), the old kerb's step in a town, where paving and front steps stand on the route's own ground.
const line = (P) => (d) => { for (let i = 1; i < P.length; i++) if (d < P[i][0]) { const [a, x] = P[i - 1], [b, y] = P[i]; return x + (y - x) * Math.max(0, (d - a) / (b - a)); } return P.at(-1)[1]; };
export const bank = line([[3.45, 0], [3.95, .05], [4.9, .16], [6.3, .30], [8, .42], [10, .56], [11, .65]]);
/** The land itself keeps a little deeper beside the road, under the shoulder that is drawn with it. */
export const under = (d) => { const t = Math.max(0, Math.min(1, (6.4 - d) / 1.8)); return .17 * t * t * (3 - 2 * t); };
export const kerb = line([[3.45, 0], [3.95, .05], [4.9, .36], [6.3, .77], [7, .77]]);
/** The town stretches of a scene: [[from, to] m]. */
export const townStretches = (S) => [...(S.paving || []).filter((q) => (q.reachM || 0) >= 9), ...(S.oldTown?.stretches || []), ...(S.andenes?.zones || [])].map((z) => [z.fromM ?? z[0], z.toM ?? z[1]]);
