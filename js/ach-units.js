// [1.28.1] Round milestones in miles (owner, 18 Dec: "Yes" to round targets): "100 km" read "62 mi". With imperial units
// these figures become a round one, the words (js/app/core.js inUnits) and the target (targetsIn) together. Each is a
// little less than its metric one, never more: whatever was nearly or already done stays so. Any other figure is
// converted as it is (Everest's 8,848 m is 29,029 ft). Pure.
export const KM_PER_MI = 1.609344, M_PER_FT = 0.3048;
export const ROUND_MI = { 50: 30, 100: 60, 127: 75, 150: 90, 200: 120, 250: 150, 300: 180, 500: 300, 1000: 600, 5000: 3000, 10000: 6000 };
export const ROUND_FT = { 25000: 80000, 100000: 300000 };

/** An achievements document with its distance and climbing targets in the rider's units (metric: as it is). */
export function targetsIn(doc, imperial) {
  if (!imperial || !doc?.achievements) return doc;
  return { ...doc, achievements: doc.achievements.map((a) => {
    const c = a.criteria || {};
    if (c.type === 'distance' && ROUND_MI[c.km]) return { ...a, criteria: { ...c, km: ROUND_MI[c.km] * KM_PER_MI } };
    if ((c.metric === 'km' || c.metric === 'rideKm') && ROUND_MI[c.value]) return { ...a, criteria: { ...c, value: ROUND_MI[c.value] * KM_PER_MI } };
    if (c.metric === 'climbM' && ROUND_FT[c.value]) return { ...a, criteria: { ...c, value: ROUND_FT[c.value] * M_PER_FT } };
    return a;
  }) };
}
