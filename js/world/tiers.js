// The quality tiers and the resolution they draw at (from render-core.js, 22 Dec 2026): no three.js in here, so the main menu's
// settings can read them without the 3D code (it pulled in three.js and every rider, car and animal model: 1.2 MB of the menu's 1.7).
import { MOBILE } from './graph/device.js';

/** The tier table. pixelRatio caps the device's; samples: MSAA of the offscreen targets; shadowMap: live map px. */
export const TIERS = {
  low: { label: 'Phone', pixelRatio: 1, antialias: false, samples: 0, shadows: false, shadowMap: 1024, frameMs: 1000 / 30 },
  balanced: { label: 'Balanced', pixelRatio: 1.5, antialias: true, samples: 4, shadows: true, shadowMap: 1024, frameMs: 1000 / 60 },
  high: { label: 'High', pixelRatio: 2, antialias: true, samples: 4, shadows: true, shadowMap: 2048, frameMs: 1000 / 60 },
};
export const TIER_KEYS = Object.keys(TIERS);
export const tierOf = (key) => TIERS[key] || TIERS.balanced;
/** Whether a tier is at least another (Ultra counts as High everywhere High gets more): tierAtLeast('ultra', 'high'). */
export const tierAtLeast = (key, min) => TIER_KEYS.indexOf(key) >= TIER_KEYS.indexOf(min);

/** [res, 14 Dec] (user: "ensure max starting resolution is 1920x1080. Allow users to go above 100% if their monitor
 *  supports it") 100 % draws at most 1920 × 1080's pixels (by area, so an ultrawide gets the same count), and never more
 *  than the screen's own pixels or the tier's pixel ratio; above 100 % (Settings → Resolution) up to the screen's own. */
export const MAX_START_PX = 1920 * 1080;
/** [mobile quality, 21 Dec 2026] (owner: "need to achieve higher quality on mobile devices"; "Phones should target 30fps") a
 *  phone's screen is 3× and Light drew it at 1×: a ninth of its pixels, in 3 × 3 blocks. Phones and tablets draw at 2× on
 *  every tier, to PHONE_PX pixels on a phone-sized screen (an iPhone 15 upright: 1.25 M), with a smoothed canvas, and auto
 *  resolution goes no lower than 60 % of that (1.2×). A frame has 1/30 s (the cap: settings.js). */
export const PHONE_PR = 2, PHONE_PX = 1.4e6, PHONE_FLOOR = .6;
const phoneSized = (w, h) => w * h < 6e5;
const cssSize = (w, h) => [w || globalThis.window?.innerWidth || 1920, h || globalThis.window?.innerHeight || 1080];
/** The pixel ratio 100 % means here: the tier's, the screen's, and 1920 × 1080's pixels at the most. */
export function basePixelRatio(key, cssW, cssH) {
  const [w, h] = cssSize(cssW, cssH), dpr = (globalThis.window?.devicePixelRatio) || 1;
  const tier = MOBILE ? Math.max(PHONE_PR, tierOf(key).pixelRatio) : tierOf(key).pixelRatio;
  return Math.min(dpr, tier, Math.sqrt((MOBILE && phoneSized(w, h) ? PHONE_PX : MAX_START_PX) / Math.max(1, w * h)));
}
/** How far above 100 % this screen goes (its own pixels): 1 on a 1080p monitor. */
export function maxResScale(key, cssW, cssH) {
  return Math.max(1, ((globalThis.window?.devicePixelRatio) || 1) / basePixelRatio(key, cssW, cssH));
}
/** The device pixel ratio a tier draws at (× scale: the battery saver, the governor, the chosen resolution — above 1 up to
 *  the screen's own pixels). */
export function pixelRatioFor(key, scale = 1, cssW, cssH) {
  const pr = basePixelRatio(key, cssW, cssH) * scale;
  return scale > 1 ? Math.min((globalThis.window?.devicePixelRatio) || 1, pr) : pr;
}
