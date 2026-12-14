// The prebuilt tours ([home, 14 Dec 2026], owner's choice: "Vuelta al Valle, Alpine tour, West Coast tour, Upstate NY: CNY +
// SKAN"; the Alpine tour's second stage a summit finish — "Make short summit finish route" — and other CNY / SKAN routes).
// Each stage: a route item (js/app/routes-menu.js ids) and, optionally, where on it the stage starts (ridden forward to its
// end). Les 21 Virages is the Alpe's own route from Le Bourg-d'Oisans: the same scene, polished as the Tour stage was.
export const TOURS = [
  { id: 'vuelta-al-valle', name: 'Vuelta al Valle', where: 'Colombia', field: { size: 20, mode: 'teams' },
    stages: [{ item: 'builtin-park-km18', name: 'KM18' }, { item: 'builtin-park-picodeaguila', name: 'Pico de Águila' }] },
  { id: 'alpine', name: 'Alpine tour', where: 'France', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-alpedhuez', name: "Gap → Alpe d'Huez" }, { item: 'builtin-park-alpedhuez', name: 'Les 21 Virages', startM: 111020, km: 15.9, climbM: 1120, sub: "Le Bourg-d'Oisans → Alpe d'Huez, a summit finish" }] },
  { id: 'west-coast', name: 'West Coast tour', where: 'California · Montana', field: { size: 25, mode: 'teams' },
    stages: [{ item: 'builtin-park-bigsur', name: 'Big Sur' }, { item: 'builtin-park-hetchhetchy', name: 'Hetch Hetchy' }, { item: 'builtin-park-goingtothesun', name: 'Going-to-the-Sun Road' }] },
  { id: 'upstate-ny', name: 'Upstate NY tour', where: 'Central New York', field: { size: 20, mode: 'ffa' },
    stages: [{ item: 'builtin-graph-cny-canal-tt', name: 'Canal Time Trial', sub: 'A flat prologue on the towpath' }, { item: 'builtin-graph-cny-three-climbs', name: 'Three Little Climbs' },
      { item: 'builtin-graph-skan-bishop-hill', name: 'Bishop Hill Climb', sub: 'Skaneateles · a hilltop finish' }] },
];
export const TOUR_BY_ID = Object.fromEntries(TOURS.map((t) => [t.id, t]));
export const MAX_STAGES = 4;
