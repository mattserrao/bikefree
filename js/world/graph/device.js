// [review 27 Nov] W15: the phone / tablet test, the one copy (graph-world.js, graph-city.js and endless-world.js each had
// it). MOBILE: a phone or tablet by its user agent, or an iPad that reports itself as a Mac (a touch screen);
// PHONE_UA: the user-agent test alone, for the places that never counted an iPad-as-Mac (kept as they were: the
// golden-hour bake's cell size, the stylized terrain's near trees).
export const PHONE_UA = /iPhone|iPad|iPod|Android|Mobile/;
export const MOBILE = (() => { try { const ua = navigator.userAgent || ''; return PHONE_UA.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1); } catch { return false; } })();
/** [mobile quality, 21 Dec 2026] The looks a phone gets without the post pass, each with its own switch: haze (the distance's
 *  air), glow (the sky round a low sun), cast (the rider's shadow on the road), ground (the turf and rock textures), company
 *  (three riders on the road), grade (the laptop's final colours). `?phone=-haze,-cast` in the address leaves those out, for a side-by-side on the phone. */
export const PHONE_LOOKS = ['haze', 'glow', 'cast', 'ground', 'company', 'grade'];
const OFF = (() => { try { return new Set((new URLSearchParams(globalThis.location?.search || '').get('phone') || '').split(',').filter((k) => k[0] === '-').map((k) => k.slice(1))); } catch { return new Set(); } })();
export const phoneLook = (name) => MOBILE && !OFF.has(name);
