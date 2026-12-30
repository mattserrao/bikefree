// Where the ride is, shared by a street's parts and the engine's road: the avenue says how a place lies along the lap, the engine where the eye is. [paris, 23 Dec 2026]
/** road(x, z) → { s, … } (roadside/avenue.js sets it), lap: its length in m, eye: the camera's place (js/engine/one-road.js sets it); ride: the ride's own metre, the way home counted on past the turn (world.js sets it); effort: { speed m/s, power W, ftp }, others: how many ride within 40 m of him (world.js, for life/pursuer.js) [sleepy hollow]; pack: where the riders of the race or the company are drawn, [{ x, y, z }] (life/race-riders.js), emote: { name, win, at } the last one played, for the fans [fans and animation]. */
export const rider = { road: null, lap: 0, eye: null, ride: null, effort: null, others: 0, pack: null, emote: null };
/** How far (x, z) is from the eye, m; 0 before there is one. */
export const eyeFrom = (x, z) => { const c = rider.eye?.value; return c && (c.x || c.z) ? Math.hypot(x - c.x, z - c.z) : 0; };
/** [big sur treatment, 24 Dec 2026] On a road ridden there and back a place lies at two metres of the ride: the one the rider is at now, or null (a lap, a one-way road, nobody riding) */
export const thereAndBack = (route) => (route.turnS && !route.retrace && route.turnS < route.total - 1 && rider.ride != null ? rider.ride : null);
