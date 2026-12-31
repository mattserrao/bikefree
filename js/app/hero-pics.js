// [home, 29 Dec 2026] The routes with a big picture for the home screen (routes/places/large/<id>.webp, 1600 x 900): the ones
// Today's ride can suggest (js/app/today.js). Made by tools/home_pictures.py from the menu picture's own spot.
export const BIG_PICS = new Set([
  'centralpark', 'amalfi', 'sydney', 'kyoto', 'paris', 'tokyo', 'aoraki', 'apostles', 'atlantic', 'bealach', 'cairo', 'capepoint',
  'cartagena', 'castillo', 'chalten', 'chapmans', 'chicago', 'cocora', 'crownrange', 'dynjandi', 'flanders', 'ghisallo', 'giants', 'guanajuato',
  'haivan', 'hanoi', 'hardknott', 'hellsgate', 'hetchhetchy', 'hunza', 'icefields', 'jokulsarlon', 'kigali', 'km18', 'kotor', 'lasvegas',
  'lavaux', 'lofoten', 'london', 'machupicchu', 'madrid', 'mapileng', 'marrakech', 'masca', 'merzouga', 'meteora', 'monaco', 'monza',
  'ninhbinh', 'paine', 'pghoakland', 'philadelphia', 'picodeaguila', 'rio', 'roubaix', 'sacalobra', 'santorini', 'shimanami', 'siena', 'silverton', 'sleepyhollow',
  'snaefell', 'stelvio', 'timanfaya', 'tremola', 'trollstigen', 'uyuni', 'vallesagrado', 'venice', 'vik', 'wuling',
]);
/** A route's picture as big as there is (`pic`: its menu picture, routes/places/<id>.webp). */
export const bigPic = (pic) => { const id = /^routes\/places\/([a-z0-9]+)\.webp$/.exec(pic || '')?.[1]; return id && BIG_PICS.has(id) ? `routes/places/large/${id}.webp` : pic; };
