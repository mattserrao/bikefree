// [rider kit, 13 Dec 2026] The kit the player's rider wears, shared by the app (which chooses it: js/app/kit-ui.js) and the
// worlds (which dress the rider model in it: js/world/rider.js setKit). Resolved colours, not ids; with them his body (js/kit/body.js), as .body.
const L = new Set();
let current = null;

export const playerKit = () => current;
export function setPlayerKit(kit) { current = kit || null; for (const fn of L) { try { fn(current); } catch { /* a world gone */ } } }
/** Dress `rider` (a loaded model) in the player's kit now and whenever it changes; returns the unsubscribe. */
export function wearPlayerKit(getRider) {
  const fn = (k) => getRider()?.setKit?.(k);
  fn(current); L.add(fn);
  return () => L.delete(fn);
}
