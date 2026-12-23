// The new engine on a phone, as a test the rider switches on (Settings, Display: "New graphics (test)"; off to begin with), for the routes named here.
// It must never keep anyone from riding: while it runs a mark stands in the browser's store, taken away when the rider leaves in the ordinary way
// (the page hidden or closed, the ride's view shut). A mark still there at the next start means the page died with it: the test switches itself off
// and the usual look is back. The same when it cannot start (js/app/ride-screen.js).
const KEY = 'bikefree.phoneEngine.running', ROUTES = new Set(['pghoakland']);
const store = () => { try { return globalThis.localStorage || null; } catch { return null; } };
const marked = () => { try { return !!store()?.getItem(KEY); } catch { return false; } };
const mark = (on) => { try { on ? store()?.setItem(KEY, String(Date.now())) : store()?.removeItem(KEY); } catch { /* no store: no memory of it */ } };

/** Does this route ride in the new engine on this phone? */
export const phoneTest = (id, settings) => !!settings?.phoneEngine && ROUTES.has(id) && (running || !marked());
let running = false;
/** Did the last one end with the page dying? Asked once at a ride's start; the mark is gone after. */
export function phoneTestDied() { if (running || !marked()) return false; mark(false); return true; }
/** From here until phoneTestEnd() the mark stands whenever the page is on the screen. */
export function phoneTestBegin() { running = true; mark(true); if (!listening && globalThis.document?.addEventListener) { listening = true; document.addEventListener('visibilitychange', () => { if (running) mark(document.visibilityState !== 'hidden'); }); globalThis.addEventListener?.('pagehide', () => { if (running) mark(false); }); } }
let listening = false;
export function phoneTestEnd() { running = false; mark(false); }
