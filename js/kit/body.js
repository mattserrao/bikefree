// Who is in the kit: a rider's size, shape and hair. [rider body, 30 Dec 2026] (owner: "allow a profile to set height", "gender", hair "length, style, color"; "keep this simple"; weight changes nothing)
// Yours from your profile, the other riders' from their names; js/world/rider.js setBody wears it (the hair: js/world/rider-hair.js). Rider and bike are sized together, so the fit is always right.

import { KIT_ITEMS } from './catalog.js';

/** The height the rider's model stands for, cm, and how far a rider may be from it. */
export const MODEL_CM = 178, SCALE = [.84, 1.14];
export const HAIR_STYLES = [['', 'Under the helmet'], ['short', 'Short'], ['shoulder', 'Shoulder length'], ['ponytail', 'Ponytail'], ['braid', 'Braid'], ['curls', 'Curls'], ['bun', 'Low bun'], ['long', 'Long']];
// [riders and fans, 1 Jan 2027] (owner: "Visible face", "Build", "Beard and more hair") looks only: weight still changes nothing
export const BUILDS = [['slim', 'Slim'], ['medium', 'Medium'], ['strong', 'Strong']], FACES = 6, BEARDS = [['', 'None'], ['moustache', 'Moustache'], ['short', 'Short beard'], ['full', 'Full beard']];
export const HAIR_COLORS = [['black', 'Black', '#17120f'], ['dark', 'Dark brown', '#3a2417'], ['brown', 'Brown', '#6f4526'], ['red', 'Red', '#9a3f1c'], ['blonde', 'Blonde', '#cfa35c'], ['grey', 'Grey', '#9b9893']];
const cssOf = Object.fromEntries(HAIR_COLORS.map(([k, , c]) => [k, c])), SHAPE = { male: 'man', female: 'woman' };
export const scaleOf = (cm) => (cm > 0 ? Math.max(SCALE[0], Math.min(SCALE[1], cm / MODEL_CM)) : 1);
/** A profile's body: { scale, shape: 'man' | 'woman' | 'neutral', hair: a style or '', color: css }        pure */
export function bodyOf(p) { return { scale: scaleOf(p?.heightCm), shape: SHAPE[p?.gender] || 'neutral', hair: HAIR_STYLES.some(([k]) => k && k === p?.hair) ? p.hair : '', color: cssOf[p?.hairColor] || cssOf.dark,
  build: BUILDS.some(([k]) => k === p?.build) ? p.build : 'medium', face: Number.isInteger(p?.face) && p.face >= 0 && p.face < FACES ? p.face : 0, beard: Math.max(0, BEARDS.findIndex(([k]) => k && k === p?.beard)) }; }

// the women's names among the race's riders (js/race/field.js FIRST)
const WOMEN = new Set(['Anouk', 'Nolwenn', 'Soizic', 'Klervi', 'Rozenn', 'Enora', 'Léa', 'Inès', 'Zoé', 'Élise', 'Bleuenn', 'Tifenn', 'Gwen', 'Katell', 'Armel']), EITHER = /^(Sam|Morgan)\b/;
const hash = (s, k) => { let h = 2166136261 ^ k; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); h ^= h >>> 15; h = Math.imul(h, 2246822507); h ^= h >>> 13; return (h >>> 0) / 4294967296; };
/** Another rider's body, always the same for the same name (or id): a real spread of heights; named: is it a name, or only an id (then either).        pure */
export function bodyFor(who, named = true) {
  const r = (k) => hash(who, k), woman = named && !EITHER.test(who) ? WOMEN.has(String(who).split(' ')[0]) : r(1) < .45, z = (r(2) + r(3) + r(4) - 1.5) * 1.7, cm = woman ? 167 + 6.5 * z : 179 + 7 * z, h = r(5);
  const hair = woman ? (h < .28 ? 'ponytail' : h < .44 ? 'braid' : h < .58 ? 'shoulder' : h < .68 ? 'bun' : h < .78 ? 'long' : h < .86 ? 'curls' : h < .95 ? 'short' : '') : h < .46 ? 'short' : h < .56 ? 'curls' : h < .63 ? 'shoulder' : h < .67 ? 'ponytail' : '', c = r(6);
  const b = r(8), f = r(9), d = r(10);      // ([riders and fans] a build, a face, and for one man in four a beard)
  return { scale: scaleOf(cm), shape: woman ? 'woman' : 'man', hair, color: cssOf[c < .26 ? 'black' : c < .54 ? 'dark' : c < .76 ? 'brown' : c < .83 ? 'red' : c < .95 ? 'blonde' : 'grey'],
    build: b < .3 ? 'slim' : b < .8 ? 'medium' : 'strong', face: Math.floor(f * FACES), beard: woman || d < .74 ? 0 : d < .80 ? 1 : d < .93 ? 2 : 3 };
}
const SKINS = KIT_ITEMS.filter((i) => i.slot === 'skin').map((i) => i.color);
/** Another rider's skin tone where his kit is somebody else's (a team's): always the same for a name.        pure */
export const skinFor = (who) => SKINS[Math.floor(hash(who, 7) * SKINS.length)];
