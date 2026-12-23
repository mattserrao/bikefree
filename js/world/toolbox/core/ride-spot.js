// Where the ride is, shared by a street's parts and the engine's road: the avenue says how a place lies along the lap, the engine where the eye is. [paris, 23 Dec 2026]
/** road(x, z) → { s, … } (roadside/avenue.js sets it), lap: its length in m, eye: the camera's place (js/engine/one-road.js sets it). */
export const rider = { road: null, lap: 0, eye: null };
/** How far (x, z) is from the eye, m; 0 before there is one. */
export const eyeFrom = (x, z) => { const c = rider.eye?.value; return c && (c.x || c.z) ? Math.hypot(x - c.x, z - c.z) : 0; };
