// The rider's kit ([rider kit, 13 Dec 2026], owner: "competing KM18 you earn a Colombia national jersey. Completion of
// routes, races, xp should all contribute to earning new kit"). Pure data and rules — no DOM, no three.js:
//   KIT_ITEMS        every item: { id, slot, name, how (the line shown while it's locked), unlock, ...colours }
//   unlockedKit(f)   the ids a rider has earned, from their facts (kitFacts below): routes (by their achievements, so past
//                    rides count), races, segments, XP levels and achievements
//   resolveKit(c, u) the chosen ids → the colours the rider model wears (js/world/rider.js setKit), locked picks dropped
//   botKit(rand)     a random outfit for a bot (any item, locked or not: the road shows what there is to earn)
// Slots (owner's answer): jersey, shorts, frame, wheels. Designs are inspired by each place — no real crests, federation
// kits or sponsors' marks (owner's answer; the invented-names rule).
// Unlock rules: { type: 'default' } | { type: 'free' } (a skin tone) | { type: 'level', level } | { type: 'achievement', ids: [...] } (any of them; '*-x'
// matches an id ending in -x) | { type: 'segmentTop', kind: 'climb' | 'sprint' } | { type: 'race', place, minField }
// (that place or better, in a field of at least minField; [1.3.0] difficulty: at that one) | [1.3.0] { type: 'season', from: [m, d],
// to: [m, d] } (a saved ride between those dates, any year; the window may cross the new year) — a list of rules: any one earns it.

export const KIT_SLOTS = ['jersey', 'shorts', 'frame', 'wheels', 'helmet', 'glasses', 'socks', 'skin', 'bike', 'wheelset', 'tyres', 'tape', 'gloves'];   // ([1.3.0] the bike's shape, wheel depth, tyres, bar tape; gloves)   // ([rider body, 13 Dec] skin tone: every one free; [home, 14 Dec] helmet and socks)

export const KIT_ITEMS = [
  // ---------- jerseys: the house kit
  { id: 'jersey-bikefree', slot: 'jersey', name: 'bikefree', how: 'Your first kit', unlock: [{ type: 'default' }], a: '#ff7a1a', b: '#1f2a44', pattern: 'plain' },
  // ---------- jerseys: the owner's two, free from the start ([rider kit, 13 Dec] owner: "add the as jerseys. Unlocked by
  // default" — their logos from the owner's own files, models/logos/)
  { id: 'jersey-smurfit-westrock', slot: 'jersey', name: 'Smurfit WestRock', how: 'Free', unlock: [{ type: 'free' }], a: '#0e2350', b: '#4aa3f0', pattern: 'plain', logo: 'smurfit-westrock' },
  { id: 'jersey-schoeller', slot: 'jersey', name: 'Schoeller', how: 'Free', unlock: [{ type: 'free' }], a: '#f4f4f2', b: '#c8202a', pattern: 'plain', logo: 'schoeller' },
  // ---------- jerseys: the routes (each by its finish or summit achievement, so a ride done before this counts)
  { id: 'jersey-tricolor', slot: 'jersey', name: 'Tricolor del 18', how: 'Climb KM18 to the top', unlock: [{ type: 'achievement', ids: ['km18-km18', 'km18-stage'] }],
    a: '#fcd116', b: '#003893', p: '#003893', q: '#ce1126', pattern: 'bands3' },
  { id: 'jersey-lacets', slot: 'jersey', name: 'Les Lacets', how: "Finish the Alpe d'Huez stage", unlock: [{ type: 'achievement', ids: ['alpedhuez-stage', 'alpedhuez-alpe'] }],
    a: '#f3f3ee', b: '#1f4fa8', p: '#1f4fa8', pattern: 'sash' },
  { id: 'jersey-mariniere', slot: 'jersey', name: 'Marinière des Brumes', how: 'Ride through Kerbrume on the Côte des Brumes', unlock: [{ type: 'achievement', ids: ['lv-kerbrume', 'lv-grand-tour'] }],
    a: '#eef1f4', b: '#1d3f66', p: '#1d5a8c', pattern: 'hoops' },
  { id: 'jersey-canyon', slot: 'jersey', name: 'Kanab Canyon', how: 'Ride past every monument in Butte Valley', unlock: [{ type: 'achievement', ids: ['buttevalley-monuments', 'kanab-redrock', 'outwest-all-sights'] }],
    a: '#e3a24a', b: '#4a2c22', p: '#a8432a', pattern: 'fade' },
  { id: 'jersey-logan', slot: 'jersey', name: 'Logan Pass', how: 'Reach Logan Pass on Going-to-the-Sun Road', unlock: [{ type: 'achievement', ids: ['goingtothesun-logan-pass', 'goingtothesun-crossing'] }],
    a: '#2c6e49', b: '#173d29', p: '#f2b134', pattern: 'fade' },
  { id: 'jersey-bixby', slot: 'jersey', name: 'Bixby Coast', how: 'Cross Bixby Bridge on Big Sur', unlock: [{ type: 'achievement', ids: ['bigsur-bixby'] }],
    a: '#1f6f8b', b: '#123f50', p: '#f2efe6', pattern: 'panel' },
  { id: 'jersey-three-rivers', slot: 'jersey', name: 'Three Rivers', how: 'Cross all four bridges of Pittsburgh in one ride', unlock: [{ type: 'achievement', ids: ['pghoakland-bridges', 'pghchristmas-bridges', 'pgh-three-rivers', 'pgh-three-rivers-ride'] }],
    a: '#111214', b: '#111214', p: '#f5b800', pattern: 'hoops' },
  // ---------- jerseys: Colombia ([home, 14 Dec] owner: "Pico + Colombia jerseys")
  { id: 'jersey-aguila', slot: 'jersey', name: 'Águila', how: 'Reach the top of Pico de Águila', unlock: [{ type: 'achievement', ids: ['picodeaguila-pico'] }],
    a: '#1f6b3a', b: '#123f23', p: '#e0b23a', pattern: 'sash' },
  { id: 'jersey-colombia', slot: 'jersey', name: 'Colombia', how: 'Ride KM18 and Pico de Águila', unlock: [{ type: 'achievement', ids: ['general-region-co'] }],
    a: '#003893', b: '#ce1126', p: '#fcd116', pattern: 'panel' },
  // ---------- jerseys: Italy ([italy, 15 Dec] owner: "Unlocks and kit should expand to incorporate these new routes": a jersey for
  // each route in its place's colours and one for all four; invented designs, no real race's or team's)
  { id: 'jersey-fiori', slot: 'jersey', name: 'Riviera dei Fiori', how: 'Climb from the Amalfi Coast to Ravello', unlock: [{ type: 'achievement', ids: ['amalfi-ravello', 'cipressapoggio-stage'] }],
    a: '#2f8fb5', b: '#14506b', p: '#f7b7c8', pattern: 'sash' },
  { id: 'jersey-polvere', slot: 'jersey', name: 'Polvere', how: 'Finish the white roads into Siena', unlock: [{ type: 'achievement', ids: ['siena-stage'] }],
    a: '#efe6d2', b: '#7d4a30', p: '#a8603c', pattern: 'fade' },
  { id: 'jersey-foglie', slot: 'jersey', name: 'Foglie d’autunno', how: 'Reach the chapel at the top of the Ghisallo', unlock: [{ type: 'achievement', ids: ['ghisallo-stage', 'ghisallo-ghisallo'] }],
    a: '#c9772b', b: '#4a2c22', p: '#1f5f70', pattern: 'hoops' },
  { id: 'jersey-enrosadira', slot: 'jersey', name: 'Enrosadira', how: 'Finish under the Tre Cime', unlock: [{ type: 'achievement', ids: ['trecime-stage', 'trecime-trecime'] }],
    a: '#e9a08a', b: '#5a4a6b', p: '#5a4a6b', pattern: 'fade' },
  { id: 'jersey-italia', slot: 'jersey', name: 'Italia', how: 'Ride Siena, the Ghisallo and the Tre Cime', unlock: [{ type: 'achievement', ids: ['general-region-it'] }],
    a: '#f5f5f1', b: '#1f3f7a', p: '#009246', q: '#ce2b37', pattern: 'bands3' },
  // ---------- jerseys: France ([france, 15 Dec] owner: "Follow the same formula as the Italian branch": one for each new route in its
  // place's colours and one for all four; invented designs)
  { id: 'jersey-paves', slot: 'jersey', name: 'Pavés', how: 'Finish in the Roubaix velodrome', unlock: [{ type: 'achievement', ids: ['roubaix-stage'] }],
    a: '#6f7378', b: '#2b2d31', p: '#e3c62f', pattern: 'hoops' },
  { id: 'jersey-lavande', slot: 'jersey', name: 'Lavande', how: 'Reach the top of Mont Ventoux', unlock: [{ type: 'achievement', ids: ['ventoux-stage', 'ventoux-ventoux'] }],
    a: '#f1ede2', b: '#5d4a8a', p: '#7a63a8', pattern: 'fade' },
  { id: 'jersey-lumieres', slot: 'jersey', name: 'Soir de Paris', how: 'Finish on the Champs-Élysées', unlock: [{ type: 'achievement', ids: ['paris-stage'] }],
    a: '#1d2c4d', b: '#0f1729', p: '#e0b65a', pattern: 'sash' },
  { id: 'jersey-france', slot: 'jersey', name: 'France', how: 'Ride all four French routes', unlock: [{ type: 'achievement', ids: ['general-region-fr'] }],
    a: '#2a4fa0', b: '#16305f', p: '#f4f5f0', q: '#d2323f', pattern: 'bands3' },
  // ---------- jerseys: Peru and Bolivia ([peru-bolivia, 15 Dec] as Italy's and France's: one for each route, one for all four;
  // invented designs)
  { id: 'jersey-aguayo', slot: 'jersey', name: 'Aguayo', how: 'Finish under the terraces of Ollantaytambo', unlock: [{ type: 'achievement', ids: ['vallesagrado-stage'] }],
    a: '#b3204e', b: '#3a1430', p: '#e8a21f', q: '#2a5f8f', pattern: 'aguayo' },
  { id: 'jersey-granito', slot: 'jersey', name: 'Granito Inca', how: 'Reach the gate of Machu Picchu', unlock: [{ type: 'achievement', ids: ['machupicchu-stage', 'machupicchu-machu'] }],
    a: '#dcd8cb', b: '#34503a', p: '#5f8f4a', pattern: 'fade' },
  { id: 'jersey-barro', slot: 'jersey', name: 'Barro y niebla', how: 'Climb the Death Road to Chuspipata', unlock: [{ type: 'achievement', ids: ['deathroad-stage', 'deathroad-yungas'] }],
    a: '#c9d1cd', b: '#2c352c', p: '#7d5636', pattern: 'fade' },
  { id: 'jersey-espejo', slot: 'jersey', name: 'Espejo de sal', how: 'Ride out and back across the Salar de Uyuni', unlock: [{ type: 'achievement', ids: ['uyuni-stage'] }],
    a: '#f7f7f4', b: '#8fb0d6', p: '#f3b48c', pattern: 'fade' },
  { id: 'jersey-altiplano', slot: 'jersey', name: 'Altiplano', how: 'Ride all four routes in Peru and Bolivia', unlock: [{ type: 'achievement', ids: ['general-region-an'] }],
    a: '#c8202c', b: '#1f5f3f', p: '#f2c418', q: '#2f8f5a', pattern: 'bands3' },
  // ---------- jerseys: Spain ([spain, 16 Dec] as the other rows': one for each route, one for all four; invented designs)
  { id: 'jersey-cantabrico', slot: 'jersey', name: 'Cantábrico', how: 'Ride round the knot of Sa Calobra', unlock: [{ type: 'achievement', ids: ['sacalobra-nus', 'jaizkibel-stage'] }],
    a: '#f3f1e6', b: '#1f5f48', p: '#1f5f48', pattern: 'sash' },
  { id: 'jersey-tramuntana', slot: 'jersey', name: 'Tramuntana', how: 'Climb Sa Calobra to the Coll dels Reis', unlock: [{ type: 'achievement', ids: ['sacalobra-stage', 'sacalobra-coll'] }],
    a: '#ece4d0', b: '#146a86', p: '#1b86a6', pattern: 'fade' },
  { id: 'jersey-infierno', slot: 'jersey', name: 'El Infierno', how: 'Reach the top of the Angliru', unlock: [{ type: 'achievement', ids: ['angliru-stage', 'angliru-cima'] }],
    a: '#1c1b1e', b: '#141316', p: '#c2331f', pattern: 'fade' },
  { id: 'jersey-granvia', slot: 'jersey', name: 'Gran Vía', how: 'Ride four laps of the Madrid circuit', unlock: [{ type: 'achievement', ids: ['madrid-stage'] }],
    a: '#f0b648', b: '#5f1c3c', p: '#d8613a', q: '#5f1c3c', pattern: 'bands3' },
  { id: 'jersey-cuatrovientos', slot: 'jersey', name: 'Cuatro Vientos', how: 'Ride all three routes in Spain', unlock: [{ type: 'achievement', ids: ['general-region-es'] }],
    a: '#f4f0e4', b: '#1f4f8a', p: '#1f4f8a', q: '#e0a02e', pattern: 'azulejo' },
  // ---------- jerseys: Japan ([japan, 16 Dec] one for each route, one for all four; invented designs)
  { id: 'jersey-shiokaze', slot: 'jersey', name: 'Shiokaze', how: 'Finish below Imabari Castle', unlock: [{ type: 'achievement', ids: ['shimanami-stage'] }],
    a: '#f3f6f4', b: '#1f5f8a', p: '#3f8fbe', pattern: 'hoops' },
  { id: 'jersey-koto', slot: 'jersey', name: 'Koto', how: 'Finish at Arashiyama', unlock: [{ type: 'achievement', ids: ['kyoto-stage'] }],
    a: '#f4ecdb', b: '#8f2a1c', p: '#cf3f27', pattern: 'panel' },
  { id: 'jersey-goraiko', slot: 'jersey', name: 'Goraikō', how: 'Reach the Fifth Station of Mount Fuji', unlock: [{ type: 'achievement', ids: ['fuji-stage', 'fuji-gogome'] }],
    a: '#f4b08e', b: '#26355f', p: '#31447a', pattern: 'fade' },
  { id: 'jersey-yoi', slot: 'jersey', name: 'Yoi no Ginza', how: 'Ride four laps of the Tokyo circuit', unlock: [{ type: 'achievement', ids: ['tokyo-stage'] }],
    a: '#272a52', b: '#171a38', p: '#e8709a', q: '#f2c86a', pattern: 'bands3' },
  { id: 'jersey-hanafubuki', slot: 'jersey', name: 'Hanafubuki', how: 'Ride all four routes in Japan', unlock: [{ type: 'achievement', ids: ['general-region-jp'] }],
    a: '#f9e4ea', b: '#b03a5a', p: '#e08aa6', q: '#ffffff', pattern: 'seigaiha' },
  // ---------- jerseys: Greece ([greece, 16 Dec] one for each route, one for all four; invented designs)
  { id: 'jersey-caldera', slot: 'jersey', name: 'Caldera', how: 'Finish at Oia at sunset', unlock: [{ type: 'achievement', ids: ['santorini-stage'] }],
    a: '#f7f4ec', b: '#24508c', p: '#2f66b0', pattern: 'hoops' },
  { id: 'jersey-meteoros', slot: 'jersey', name: 'Meteoros', how: 'Ride two laps of Meteora', unlock: [{ type: 'achievement', ids: ['meteora-stage'] }],
    a: '#8f877b', b: '#3a3632', p: '#f0c890', pattern: 'sash' },
  { id: 'jersey-olympios', slot: 'jersey', name: 'Olympios', how: 'Reach Prionia on Mount Olympus', unlock: [{ type: 'achievement', ids: ['olympus-stage', 'olympus-anavasi'] }],
    a: '#f4f7fa', b: '#2c3f78', p: '#7fa4dc', pattern: 'fade' },
  { id: 'jersey-zeus', slot: 'jersey', name: 'Zeus: storm and gold', how: 'Ride to the palace of the gods on Mount Olympus', unlock: [{ type: 'achievement', ids: ['olympus-palace'] }],
    a: '#2b4688', b: '#0a1330', p: '#ffcb45', q: '#fff3c4', pattern: 'storm' },   // [olympus treatment, 26 Dec 2026] the whole set comes at once, with the emote "Thunderbolt"; it glows (js/world/rider.js uZs)
  { id: 'jersey-messenger', slot: 'jersey', name: 'Messenger', how: 'Ride from Marathon to the Panathenaic Stadium', unlock: [{ type: 'achievement', ids: ['athens-stage', 'athens-marathon'] }],
    a: '#f2e8d4', b: '#6a4f26', p: '#c09a3c', pattern: 'panel' },
  { id: 'jersey-meandros', slot: 'jersey', name: 'Meandros', how: 'Ride all four routes in Greece', unlock: [{ type: 'achievement', ids: ['general-region-gr'] }],
    a: '#f7f4ec', b: '#24508c', p: '#2f66b0', q: '#d9ab3c', pattern: 'meandros' },
  // ---------- jerseys: New Zealand ([new zealand, 16 Dec] one for each route, one for all four; invented designs, no Maori patterns: the owner's call)
  { id: 'jersey-lupin', slot: 'jersey', name: 'Lupin', how: 'Reach Mount Cook Village', unlock: [{ type: 'achievement', ids: ['aoraki-stage'] }],
    a: '#f3eefa', b: '#3c2f6e', p: '#7a5cc0', pattern: 'fade' },
  { id: 'jersey-tussock', slot: 'jersey', name: 'Tussock', how: 'Reach the Crown Range summit', unlock: [{ type: 'achievement', ids: ['crownrange-stage', 'crownrange-crown'] }],
    a: '#d9b25c', b: '#4a3520', p: '#a8552c', pattern: 'hoops' },
  { id: 'jersey-fiord', slot: 'jersey', name: 'Fiord', how: 'Ride through Homer Tunnel', unlock: [{ type: 'achievement', ids: ['milford-stage', 'milford-homer'] }],
    a: '#1f4a44', b: '#12302c', p: '#cfe6e2', pattern: 'panel' },
  { id: 'jersey-steamer', slot: 'jersey', name: 'Steamer', how: 'Complete every timed climb on the Crown Range', unlock: [{ type: 'achievement', ids: ['crownrange-all-koms', 'queenstown-stage'] }],
    a: '#f6f2e8', b: '#23282c', p: '#c8372c', pattern: 'sash' },
  { id: 'jersey-silverfern', slot: 'jersey', name: 'Silver Fern', how: 'Ride all three routes in New Zealand', unlock: [{ type: 'achievement', ids: ['general-region-nz'] }],
    a: '#16181a', b: '#0c0d0e', p: '#e9ecee', q: '#aab2b6', pattern: 'fern' },
  // ---------- jerseys: Norway ([norway, 17 Dec] one for each route, one for all four; invented designs)
  { id: 'jersey-tempest', slot: 'jersey', name: 'Tempest', how: 'Finish the Atlantic Road', unlock: [{ type: 'achievement', ids: ['atlantic-stage'] }],
    a: '#3f6072', b: '#22343f', p: '#e6eef0', pattern: 'sash' },
  { id: 'jersey-troll', slot: 'jersey', name: 'Troll', how: 'Reach the top of Trollstigen', unlock: [{ type: 'achievement', ids: ['trollstigen-stage', 'trollstigen-ladder'] }],
    a: '#7f9a58', b: '#3a4434', p: '#4f5a50', pattern: 'hoops' },
  { id: 'jersey-fjord', slot: 'jersey', name: 'Fjord to summit', how: 'Reach the top of Dalsnibba', unlock: [{ type: 'achievement', ids: ['dalsnibba-stage', 'dalsnibba-summit'] }],
    a: '#f2f7fb', b: '#1c4c60', p: '#1f7a90', pattern: 'fade' },
  { id: 'jersey-nordlys', slot: 'jersey', name: 'Northern Lights', how: 'Finish at Reine under the northern lights', unlock: [{ type: 'achievement', ids: ['lofoten-stage'] }],
    a: '#0f1f40', b: '#0a1428', p: '#3fe08a', pattern: 'fade' },
  { id: 'jersey-kofte', slot: 'jersey', name: 'Nordic knit', how: 'Ride all four routes in Norway', unlock: [{ type: 'achievement', ids: ['general-region-no'] }],
    a: '#a5342a', b: '#1f2f5c', p: '#f4f1e8', q: '#1f2f5c', pattern: 'knit' },
  // ---------- jerseys: Switzerland and Austria ([alps, 17 Dec] one for each route, one for all four; invented designs)
  { id: 'jersey-gotthard', slot: 'jersey', name: 'Granite', how: 'Reach the Gotthard Pass by the Tremola', unlock: [{ type: 'achievement', ids: ['tremola-stage', 'tremola-setts'] }],
    a: '#a09e98', b: '#4e4d4a', p: '#6c6a66', pattern: 'hoops' },
  { id: 'jersey-gletscher', slot: 'jersey', name: 'Rhône glacier', how: 'Reach the Furka Pass', unlock: [{ type: 'achievement', ids: ['furka-stage'] }],
    a: '#f4f9fb', b: '#2a5a70', p: '#7cc4dc', pattern: 'fade' },
  { id: 'jersey-glockner', slot: 'jersey', name: 'High Tauern', how: 'Reach the Edelweiss-Spitze', unlock: [{ type: 'achievement', ids: ['glockner-stage', 'glockner-summit'] }],
    a: '#c8102e', b: '#7a0c1e', p: '#f7f6f1', pattern: 'panel' },
  { id: 'jersey-vendange', slot: 'jersey', name: 'Grape harvest', how: 'Finish at Ouchy', unlock: [{ type: 'achievement', ids: ['lavaux-stage'] }],
    a: '#e8c24a', b: '#4a5a24', p: '#6f8a3c', pattern: 'sash' },
  { id: 'jersey-edelweiss', slot: 'jersey', name: 'Edelweiss', how: 'Ride all four routes in Switzerland and Austria', unlock: [{ type: 'achievement', ids: ['general-region-al'] }],
    a: '#2f5f9a', b: '#1f3f6a', p: '#f7f6f1', q: '#f0c84a', pattern: 'edelweiss' },
  // ---------- jerseys: South Africa ([south africa, 17 Dec] one for each route, one for all four; invented designs)
  { id: 'jersey-fynbos', slot: 'jersey', name: 'Fynbos', how: 'Reach Cape Point', unlock: [{ type: 'achievement', ids: ['capepoint-stage'] }],
    a: '#2f5f4a', b: '#1d3d30', p: '#e2849a', pattern: 'sash' },
  { id: 'jersey-oestyd', slot: 'jersey', name: 'Cape harvest', how: 'Complete both timed climbs on Chapman’s Peak', unlock: [{ type: 'achievement', ids: ['chapmans-all-koms', 'franschhoek-stage'] }],
    a: '#6f1f38', b: '#3f1020', p: '#f0e2c0', pattern: 'panel' },
  { id: 'jersey-karoo', slot: 'jersey', name: 'Red dust', how: 'Reach Die Top on the Swartberg Pass', unlock: [{ type: 'achievement', ids: ['swartberg-stage', 'swartberg-climb'] }],
    a: '#e8c08a', b: '#5e2c1c', p: '#b4573a', pattern: 'fade' },
  { id: 'jersey-twee-oseane', slot: 'jersey', name: 'Two oceans', how: 'Finish at Green Point', unlock: [{ type: 'achievement', ids: ['chapmans-stage'] }],
    a: '#f2a05a', b: '#17405c', p: '#2f7a9a', pattern: 'fade' },
  { id: 'jersey-protea', slot: 'jersey', name: 'Protea', how: 'Ride all three routes in South Africa', unlock: [{ type: 'achievement', ids: ['general-region-za'] }],
    a: '#234a39', b: '#17332a', p: '#e8899f', q: '#f6e6da', pattern: 'protea' },
  // ---------- jerseys: New York and the United States ([central park, 19 Dec 2026])
  { id: 'jersey-pghchristmas', slot: 'jersey', name: 'Christmas Jumper', how: 'Ride the whole lap of Pittsburgh: Oakland', unlock: [{ type: 'achievement', ids: ['pghoakland-stage', 'pghchristmas-stage'] }],
    a: '#a81f2b', b: '#1f5a38', p: '#f4f1e8', pattern: 'knit' },   // [pittsburgh, 21 Dec 2026]
  { id: 'jersey-centralpark', slot: 'jersey', name: 'October in the Park', how: 'Ride three laps of Central Park', unlock: [{ type: 'achievement', ids: ['centralpark-stage'] }],
    a: '#24513a', b: '#1a3a2a', p: '#e8762d', q: '#e9c646', pattern: 'sash' },
  { id: 'jersey-usa', slot: 'jersey', name: 'Coast to coast', how: 'Ride every route and city in the United States', unlock: [{ type: 'achievement', ids: ['general-region-us'] }],
    a: '#f4f5f0', b: '#1f2f5c', p: '#b22234', q: '#1f2f5c', pattern: 'hoops' },
  // ---------- jerseys: Australia ([australia, 17 Dec] one for each route, one for all four; the land and its wildlife: wattle, gum, red earth, surf)
  { id: 'jersey-swell', slot: 'jersey', name: 'Southern Ocean', how: 'Finish at Port Campbell', unlock: [{ type: 'achievement', ids: ['apostles-stage'] }],
    a: '#2f86a8', b: '#173c50', p: '#e6c795', pattern: 'fade' },
  { id: 'jersey-red-earth', slot: 'jersey', name: 'Red earth', how: 'Reach the Mundi Mundi lookout', unlock: [{ type: 'achievement', ids: ['silverton-stage'] }],
    a: '#b5502e', b: '#5e2414', p: '#f2b96a', pattern: 'panel' },
  { id: 'jersey-snowgum', slot: 'jersey', name: 'Snow gum', how: 'Reach Falls Creek', unlock: [{ type: 'achievement', ids: ['falls-stage', 'falls-climb'] }],
    a: '#e8e0cc', b: '#56684a', p: '#93a37c', pattern: 'sash' },
  { id: 'jersey-blue-hour', slot: 'jersey', name: 'Blue hour', how: 'Finish at the Sydney Opera House', unlock: [{ type: 'achievement', ids: ['sydney-stage'] }],
    a: '#f2b48a', b: '#14224e', p: '#2f4f9a', pattern: 'fade' },
  { id: 'jersey-wattle', slot: 'jersey', name: 'Golden wattle', how: 'Ride all four routes in Australia', unlock: [{ type: 'achievement', ids: ['general-region-au'] }],
    a: '#1f5a3e', b: '#143e2a', p: '#f6c428', q: '#8fae7c', pattern: 'wattle' },
  // ---------- jerseys: Patagonia ([patagonia, 18 Dec] one for each route, one for all four: granite and ice, sunrise, red lenga, the channel at evening)
  { id: 'jersey-paine', slot: 'jersey', name: 'Cuernos', how: 'Finish above Lago Pehoé', unlock: [{ type: 'achievement', ids: ['paine-stage'] }],
    a: '#d8c8ae', b: '#2c2e36', p: '#3f9fb8', pattern: 'panel' },
  { id: 'jersey-fitzroy', slot: 'jersey', name: 'First light', how: 'Finish in El Chaltén', unlock: [{ type: 'achievement', ids: ['chalten-stage'] }],
    a: '#ee8a4c', b: '#4a4a7a', p: '#f6c89a', pattern: 'fade' },
  { id: 'jersey-lenga', slot: 'jersey', name: 'Red lenga', how: 'Reach the Portezuelo Ibáñez', unlock: [{ type: 'achievement', ids: ['castillo-stage', 'castillo-climb'] }],
    a: '#b8391f', b: '#5a1c14', p: '#e2a33a', pattern: 'sash' },
  { id: 'jersey-faro', slot: 'jersey', name: 'Lighthouse', how: 'Climb the valley to El Chaltén, under Fitz Roy', unlock: [{ type: 'achievement', ids: ['chalten-valley', 'ushuaia-stage'] }],
    a: '#c4281e', b: '#1e2c48', p: '#f6f2e8', pattern: 'bands3' },
  { id: 'jersey-viento', slot: 'jersey', name: 'End of the world', how: 'Ride all three routes in Patagonia', unlock: [{ type: 'achievement', ids: ['general-region-pt'] }],
    a: '#5f9fc8', b: '#1f3a5c', p: '#f6f4ec', pattern: 'hoops' },
  // ---------- [new routes, 20 Dec 2026] five new roads: a jersey for each finish, and one more thing for each route's own achievement
  { id: 'jersey-costiera', slot: 'jersey', name: 'Limoncello', how: 'Finish in Ravello', unlock: [{ type: 'achievement', ids: ['amalfi-stage'] }],
    a: '#f3d23c', b: '#1f6fb0', p: '#f6f2e8', pattern: 'sash' },
  { id: 'glasses-tirreno', slot: 'glasses', name: 'Tyrrhenian', how: 'Ride the Costiera from Positano to Atrani', unlock: [{ type: 'achievement', ids: ['amalfi-costiera'] }], color: '#2a8fc0' },
  { id: 'jersey-geant', slot: 'jersey', name: 'Le Géant', how: 'Reach the Col du Tourmalet', unlock: [{ type: 'achievement', ids: ['tourmalet-stage', 'tourmalet-climb'] }],
    a: '#2a2d33', b: '#f2efe6', p: '#e2a33a', pattern: 'panel' },
  { id: 'helmet-lapize', slot: 'helmet', name: 'Lapize', how: 'Climb the Tourmalet from Barèges', unlock: [{ type: 'achievement', ids: ['tourmalet-bareges'] }], color: '#c8322a' },
  { id: 'jersey-flandrien', slot: 'jersey', name: 'Flandrien', how: 'Ride the Flemish hills back to Oudenaarde', unlock: [{ type: 'achievement', ids: ['flanders-stage'] }],
    a: '#1a1a1a', b: '#fdda24', p: '#ef3340', pattern: 'bands3' },
  { id: 'socks-kasseien', slot: 'socks', name: 'Kasseien', how: 'Ride over the Kwaremont, the Paterberg, the Koppenberg and the Taaienberg', unlock: [{ type: 'achievement', ids: ['flanders-hellingen'] }], color: '#fdda24' },
  { id: 'jersey-carpati', slot: 'jersey', name: 'Carpathians', how: 'Finish at Bâlea Lac', unlock: [{ type: 'achievement', ids: ['transfagarasan-stage'] }],
    a: '#002b7f', b: '#fcd116', p: '#ce1126', pattern: 'fade' },
  { id: 'glasses-balea', slot: 'glasses', name: 'Bâlea', how: 'Climb the hairpins to the glacier lake', unlock: [{ type: 'achievement', ids: ['transfagarasan-hairpins'] }], color: '#3fa0b8' },
  { id: 'jersey-icefield', slot: 'jersey', name: 'Glacier blue', how: 'Finish on Bow Summit', unlock: [{ type: 'achievement', ids: ['icefields-stage'] }],
    a: '#3fb0c8', b: '#f2efe6', p: '#2f4f6a', pattern: 'fade' },
  { id: 'jersey-newroads', slot: 'jersey', name: 'New roads', how: 'Ride all five new roads', unlock: [{ type: 'achievement', ids: ['general-region-nr'] }],
    a: '#f2efe6', b: '#1f3a5c', p: '#e2a33a', pattern: 'hoops' },
  { id: 'socks-peyto', slot: 'socks', name: 'Peyto', how: 'Ride past Hector Lake and the Crowfoot Glacier to Bow Lake', unlock: [{ type: 'achievement', ids: ['icefields-glaciers'] }], color: '#2fb6c4' },
  // ---------- [new regions 2, 22 Dec 2026] six far places: a jersey and one more each, and one for all six (colours of the land; no traditional patterns)
  { id: 'jersey-karakoram', slot: 'jersey', name: "Karakoram", how: 'Finish under the Passu Cones', unlock: [{ type: 'achievement', ids: ['hunza-stage'] }], a: '#1f8f9a', b: '#e8dcc4', p: '#7a5a44', pattern: 'fade' },
  { id: 'glasses-attabad', slot: 'glasses', name: "Attabad", how: 'Ride from the lake through Gulmit and Passu to the cones', unlock: [{ type: 'achievement', ids: ['hunza-valley'] }], color: '#1fb0b8' },
  { id: 'jersey-jailoo', slot: 'jersey', name: "Summer pasture", how: 'Finish by the yurts at Song-Kul', unlock: [{ type: 'achievement', ids: ['songkul-stage'] }], a: '#6f8f3a', b: '#f2ece0', p: '#c23a2a', pattern: 'panel' },
  { id: 'socks-moldo', slot: 'socks', name: "Moldo-Ashuu", how: 'Climb the hairpins of the Moldo-Ashuu', unlock: [{ type: 'achievement', ids: ['songkul-climb'] }], color: '#c23a2a' },
  { id: 'jersey-tea', slot: 'jersey', name: "Two leaves and a bud", how: 'Finish in Nuwara Eliya', unlock: [{ type: 'achievement', ids: ['nuwaraeliya-stage'] }], a: '#2f6b34', b: '#a8c84a', p: '#f2efe0', pattern: 'panel' },
  { id: 'gloves-tea', slot: 'gloves', name: "Tea picker", how: 'Ride past Ramboda and Labookellie to the top', unlock: [{ type: 'achievement', ids: ['nuwaraeliya-tea'] }], color: '#7fae3a' },
  { id: 'jersey-jais', slot: 'jersey', name: "Jebel Jais", how: 'Finish at the top of the Jebel Jais road', unlock: [{ type: 'achievement', ids: ['jebeljais-stage'] }], a: '#c49a72', b: '#4a3a34', p: '#e8623a', pattern: 'hairpins' },
  { id: 'helmet-hajar', slot: 'helmet', name: "Hajar", how: 'Climb Jebel Jais from the first hairpin', unlock: [{ type: 'achievement', ids: ['jebeljais-climb'] }], color: '#e8623a' },
  { id: 'jersey-tundra', slot: 'jersey', name: "Autumn tundra", how: 'Finish at Polychrome Overlook', unlock: [{ type: 'achievement', ids: ['denali-stage'] }], a: '#a8322a', b: '#e0a23a', p: '#5a6f86', pattern: 'bands3' },
  { id: 'gloves-pretty', slot: 'gloves', name: "Pretty Rocks", how: 'Ride over Sable Pass and the Pretty Rocks bridge', unlock: [{ type: 'achievement', ids: ['denali-road'] }], color: '#c98a5a' },
  // [monaco, 27 Dec 2026] the kerbs' red and white, the harbour at night
  { id: 'jersey-riviera', slot: 'jersey', name: 'Principality', how: 'Finish six laps, or any lap, on the harbour in Monaco', unlock: [{ type: 'achievement', ids: ['monaco-stage'] }], a: '#c8202c', b: '#f7f5f0', p: '#e2b85a', pattern: 'sash' },
  { id: 'glasses-riviera', slot: 'glasses', name: 'Harbour night', how: 'Ride past the five sights of Monaco', unlock: [{ type: 'achievement', ids: ['monaco-principaute'] }], color: '#2f5fa8' },
  // [lasvegas, 28 Dec 2026] the sign's pink and the pool's blue, the lantern's amber
  { id: 'jersey-neon', slot: 'jersey', name: 'Neon mile', how: 'Finish three laps, or any lap, in Las Vegas', unlock: [{ type: 'achievement', ids: ['lasvegas-stage'] }], a: '#e8348c', b: '#1f2a5a', p: '#46f0e0', pattern: 'hoops' },
  // [monza, 28 Dec 2026] old concrete, ivy and lamplight
  { id: 'jersey-monza', slot: 'jersey', name: 'Lamps on the wall', how: 'Finish two laps, or any lap, in the park of Monza', unlock: [{ type: 'achievement', ids: ['monza-stage'] }], a: '#2f5a44', b: '#e9e2d2', p: '#e8a040', pattern: 'sash' },
  { id: 'gloves-monza', slot: 'gloves', name: 'Lamplighter', how: 'Ride round Monza’s old banking by night', unlock: [{ type: 'achievement', ids: ['monza-lamps'] }], color: '#e8a040' },
  { id: 'glasses-lantern', slot: 'glasses', name: 'Lantern light', how: 'See the great lantern by sunset, in the rain and under the fireworks', unlock: [{ type: 'achievement', ids: ['lasvegas-lantern'] }], color: '#ff9a3c' },
  // [chicago, 28 Dec 2026] the storm over the lake and the sun at the river's end; the green copper of the bridge keepers' roofs
  { id: 'jersey-lakestorm', slot: 'jersey', name: 'Outrun the storm', how: 'Finish at Buckingham Fountain in Chicago', unlock: [{ type: 'achievement', ids: ['chicago-stage'] }], a: '#24405e', b: '#f0a04a', p: '#c8463a', pattern: 'hoops' },
  { id: 'socks-bridgekeeper', slot: 'socks', name: 'Bridge keeper', how: 'Cross the river in Chicago as the bridge comes down', unlock: [{ type: 'achievement', ids: ['chicago-bridge'] }], color: '#5f9a84' },
  // [venice, 24 Dec 2026] Burano's house fronts, a gondolier's stripes, the masks' gold
  { id: 'jersey-burano', slot: 'jersey', name: 'Burano', how: 'Finish in St Mark’s Square in Venice', unlock: [{ type: 'achievement', ids: ['venice-stage'] }], a: '#e0405a', b: '#1f9fb0', p: '#f4c23a', pattern: 'hoops' },
  { id: 'socks-gondolier', slot: 'socks', name: 'Gondolier', how: 'Ride past the five great sights of Venice', unlock: [{ type: 'achievement', ids: ['venice-canalazzo'] }], color: '#c8282f' },
  { id: 'glasses-carnevale', slot: 'glasses', name: 'Carnival gold', how: 'Ride to Burano’s leaning tower and back over the lagoon', unlock: [{ type: 'achievement', ids: ['venice-laguna'] }], color: '#d9a82f' },
  // [philadelphia, 30 Dec 2026] a cold morning's greys with one line of sunrise, a blue woolly hat; and (owner) a plain grey sweatsuit
  { id: 'jersey-firstlight', slot: 'jersey', name: 'First light', how: 'Reach the top of the museum steps in Philadelphia', unlock: [{ type: 'achievement', ids: ['philadelphia-stage'] }], a: '#8b929a', b: '#3a424c', p: '#f5a04a', pattern: 'sash' },
  { id: 'jersey-sweatshirt', slot: 'jersey', name: 'Grey hooded sweatshirt', how: 'Ride Philadelphia from the first street to the top of the steps without a stop', unlock: [{ type: 'achievement', ids: ['philadelphia-nonstop'] }], a: '#8c8f92', b: '#808386', pattern: 'plain', long: true, hood: true },
  { id: 'shorts-sweatpants', slot: 'shorts', name: 'Grey sweatpants', how: 'Ride Philadelphia from the first street to the top of the steps without a stop', unlock: [{ type: 'achievement', ids: ['philadelphia-nonstop'] }], color: '#8c8f92', long: true },
  { id: 'helmet-woolly', slot: 'helmet', name: 'Blue woolly hat', how: 'Catch the orange in the market of Philadelphia', unlock: [{ type: 'achievement', ids: ['philadelphia-orange'] }], color: '#234f96', woolly: true },
  // [guanajuato, 28 Dec 2026] marigold and night purple, a candle's gold
  { id: 'jersey-cempasuchil', slot: 'jersey', name: 'Marigold night', how: 'Finish a lap in the Plaza de la Paz in Guanajuato', unlock: [{ type: 'achievement', ids: ['guanajuato-stage'] }], a: '#4a2460', b: '#f0901c', p: '#d8327a', pattern: 'sash' },
  { id: 'glasses-ravine', slot: 'glasses', name: 'Lights of the ravine', how: 'Climb the Panorámica to the lookout over Guanajuato', unlock: [{ type: 'achievement', ids: ['guanajuato-lookout'] }], color: '#f0a83a' },
  // [cairo, 25 Dec 2026] sand and night blue, the canyon's red, a mummy's bandages
  { id: 'jersey-giza', slot: 'jersey', name: 'Giza by night', how: 'Finish below the pyramids', unlock: [{ type: 'achievement', ids: ['cairo-stage'] }], a: '#1f2f5a', b: '#e0b45a', p: '#c8522e', pattern: 'sash' },
  { id: 'socks-mummy', slot: 'socks', name: 'Bandages', how: 'Find the fallen king, the rider on the wall and both mummies', unlock: [{ type: 'achievement', ids: ['cairo-secrets'] }], color: '#ece0c4' },
  { id: 'helmet-redcanyon', slot: 'helmet', name: 'Red canyon', how: 'Climb the Red Canyon near the pyramids', unlock: [{ type: 'achievement', ids: ['cairo-canyon'] }], color: '#b8523a' },
  { id: 'jersey-boka', slot: 'jersey', name: "Boka", how: 'Finish in Njeguši', unlock: [{ type: 'achievement', ids: ['kotor-stage'] }], a: '#1f4f7a', b: '#f2e8d4', p: '#b8482e', pattern: 'sash' },
  { id: 'socks-serpentine', slot: 'socks', name: "Serpentine", how: 'Climb the twenty-five hairpins from Kotor', unlock: [{ type: 'achievement', ids: ['kotor-climb'] }], color: '#1f4f7a' },
  // [linncove, 24 Dec 2026]
  { id: 'jersey-peakweek', slot: 'jersey', name: 'Peak week', how: 'Finish past the Linn Cove Viaduct', unlock: [{ type: 'achievement', ids: ['linncove-stage'] }], a: '#c4542a', b: '#e8b23a', p: '#6f7f8f', pattern: 'fade' },
  { id: 'gloves-splitrail', slot: 'gloves', name: 'Split rail', how: 'Ride past the manor, Price Lake and Rough Ridge to the viaduct', unlock: [{ type: 'achievement', ids: ['linncove-parkway'] }], color: '#a8916f' },
  { id: 'glasses-valleyfog', slot: 'glasses', name: 'Valley fog', how: 'Climb from Price Lake to the shoulder of Grandfather Mountain', unlock: [{ type: 'achievement', ids: ['linncove-climb'] }], color: '#f0c890' },
  { id: 'jersey-sailcloth', slot: 'jersey', name: "Sailcloth", how: 'Finish on Bacon Hill', unlock: [{ type: 'achievement', ids: ['skaneateles-stage'] }], a: '#f2efe6', b: '#1f4f8a', p: '#c8322a', pattern: 'sash' },
  { id: 'socks-chicory', slot: 'socks', name: "Chicory", how: 'Climb Nunnery Road on Skaneateles Lake', unlock: [{ type: 'achievement', ids: ['skaneateles-climb'] }], color: '#5f7fd0' },
  { id: 'jersey-towpath', slot: 'jersey', name: "Towpath", how: 'Finish on the hilltop in Camillus Forest', unlock: [{ type: 'achievement', ids: ['eriecanal-stage'] }], a: '#c8642a', b: '#2f4a3a', p: '#e8b84a', pattern: 'sash' },
  // [sleepy hollow, 28 Dec 2026] a moonlit night and a lantern in it
  { id: 'jersey-lantern', slot: 'jersey', name: 'Lantern night', how: 'Finish below the church in Sleepy Hollow', unlock: [{ type: 'achievement', ids: ['sleepyhollow-stage'] }], a: '#16233f', b: '#f08a2c', p: '#e9e2cf', pattern: 'fade' },
  { id: 'gloves-headless', slot: 'gloves', name: 'Hold on to your head', how: 'Reach the church bridge in Sleepy Hollow before the Horseman', unlock: [{ type: 'achievement', ids: ['sleepyhollow-bridge'] }], color: '#e8742a' },
  { id: 'socks-maple', slot: 'socks', name: "Sugar maple", how: 'Climb the forest trail on the Erie Canal route', unlock: [{ type: 'achievement', ids: ['eriecanal-climb'] }], color: '#c8502a' },
  { id: 'jersey-redrock', slot: 'jersey', name: "Red rock", how: 'Complete both sprints in Butte Valley', unlock: [{ type: 'achievement', ids: ['buttevalley-all-sprints', 'kanab-stage'] }], a: '#b8502c', b: '#5a2a1e', p: '#f0c890', pattern: 'sash' },
  { id: 'socks-hoodoo', slot: 'socks', name: "Hoodoo", how: 'Ride Mount Lemmon past the hoodoos to Summerhaven', unlock: [{ type: 'achievement', ids: ['lemmon-islands', 'kanab-climb'] }], color: '#e08a50' },
  { id: 'jersey-sundown', slot: 'jersey', name: "Sundown", how: 'Finish on the movie street on the Butte Valley route', unlock: [{ type: 'achievement', ids: ['buttevalley-stage'] }], a: '#c84a2c', b: '#3a2a5a', p: '#ffb45a', pattern: 'sash' },
  { id: 'socks-mitten', slot: 'socks', name: "Mittens", how: 'Ride past every butte on the Butte Valley route', unlock: [{ type: 'achievement', ids: ['buttevalley-monuments'] }], color: '#a83e28' },
  { id: 'jersey-offmap', slot: 'jersey', name: "Off the map", how: 'Ride all six far places', unlock: [{ type: 'achievement', ids: ['general-region-w2'] }], a: '#22303a', b: '#e0b45a', p: '#1f8f9a', pattern: 'hoops' },
  // ---------- jerseys: Morocco ([morocco, 17 Dec] one for each route, one for all four; the star tiling is invented, in blue, green and saffron)
  { id: 'jersey-erg', slot: 'jersey', name: 'Erg Chebbi', how: 'Finish at Merzouga', unlock: [{ type: 'achievement', ids: ['merzouga-stage'] }],
    a: '#f0b45c', b: '#a8562a', p: '#d9823c', pattern: 'fade' },
  // [new regions, 22 Dec 2026] Arizona, Vietnam, Iceland, East Africa, California, Brazil, Britain
  { id: 'jersey-saguaro', slot: 'jersey', name: 'Sky island', how: 'Finish in Summerhaven', unlock: [{ type: 'achievement', ids: ['lemmon-stage'] }],
    a: '#3f6b4a', b: '#e08a4a', p: '#f0d9a8', pattern: 'fade' },
  { id: 'jersey-windypoint', slot: 'jersey', name: 'Hoodoo', how: 'Climb Mount Lemmon to Windy Point', unlock: [{ type: 'achievement', ids: ['lemmon-windy', 'windypoint-stage'] }],
    a: '#c98a5a', b: '#f0dcc0', p: '#7a4a34', pattern: 'fade' },
  { id: 'jersey-ruong', slot: 'jersey', name: 'Rice field', how: 'Finish the Ninh Bình loop', unlock: [{ type: 'achievement', ids: ['ninhbinh-stage'] }],
    a: '#6f9a3a', b: '#dfe8b0', p: '#3f5f2c', pattern: 'fade' },
  { id: 'jersey-haivan', slot: 'jersey', name: 'Ocean cloud', how: 'Finish at Nam Ô', unlock: [{ type: 'achievement', ids: ['haivan-stage'] }],
    a: '#2f7fa8', b: '#eef2f0', p: '#f0c040', pattern: 'fade' },
  { id: 'jersey-nhoque', slot: 'jersey', name: 'Jade gorge', how: 'Finish in Mèo Vạc', unlock: [{ type: 'achievement', ids: ['mapileng-stage'] }],
    a: '#2f9a8a', b: '#4a4e50', p: '#cfe8e0', pattern: 'fade' },
  { id: 'jersey-dencay', slot: 'jersey', name: 'Lanterns', how: 'Finish the lap of West Lake', unlock: [{ type: 'achievement', ids: ['hanoi-stage'] }],
    a: '#7a1f24', b: '#f0a03a', p: '#f6dc9a', pattern: 'fade' },
  { id: 'jersey-dragon', slot: 'jersey', name: 'Dragon', how: 'Ride all four routes in Vietnam', unlock: [{ type: 'achievement', ids: ['general-region-vn'] }],
    a: '#da251d', b: '#a81a14', p: '#ffcd00', pattern: 'fade' },
  { id: 'jersey-blacksand', slot: 'jersey', name: 'Black sand', how: 'Finish in Vík', unlock: [{ type: 'achievement', ids: ['vik-stage'] }],
    a: '#22242a', b: '#e8ecee', p: '#c8352a', pattern: 'fade' },
  { id: 'jersey-veil', slot: 'jersey', name: 'Bridal veil', how: 'Finish at Dynjandi', unlock: [{ type: 'achievement', ids: ['dynjandi-stage'] }],
    a: '#e6eef0', b: '#6f8a4a', p: '#4a7a94', pattern: 'fade' },
  { id: 'jersey-lagoon', slot: 'jersey', name: 'Ice lagoon', how: 'Finish at Jökulsárlón', unlock: [{ type: 'achievement', ids: ['jokulsarlon-stage'] }],
    a: '#8fd0e0', b: '#f0f6f8', p: '#2f6a8a', pattern: 'fade' },
  { id: 'jersey-fireice', slot: 'jersey', name: 'Fire and ice', how: 'Ride all three routes in Iceland', unlock: [{ type: 'achievement', ids: ['general-region-is'] }],
    a: '#02529c', b: '#dc1e35', p: '#f2f2f0', pattern: 'fade' },
  { id: 'jersey-punda', slot: 'jersey', name: 'Punda milia', how: 'Finish the Hell’s Gate loop', unlock: [{ type: 'achievement', ids: ['hellsgate-stage'] }],
    a: '#f0ece2', b: '#22201e', p: '#b5522e', pattern: 'fade' },
  { id: 'jersey-champions', slot: 'jersey', name: 'Home of champions', how: 'Finish in Iten', unlock: [{ type: 'achievement', ids: ['iten-stage'] }],
    a: '#bb2a20', b: '#1f1f1f', p: '#2f7a3a', pattern: 'fade' },
  { id: 'jersey-kimihurura', slot: 'jersey', name: 'Kimihurura', how: 'Finish the Kigali circuit', unlock: [{ type: 'achievement', ids: ['kigali-stage'] }],
    a: '#00a1de', b: '#20603d', p: '#fad201', pattern: 'fade' },
  { id: 'jersey-rift', slot: 'jersey', name: 'Rift Valley', how: 'Ride all three routes in Kenya and Rwanda', unlock: [{ type: 'achievement', ids: ['general-region-ea'] }],
    a: '#c9862e', b: '#6a3a22', p: '#f0d08a', pattern: 'fade' },
  { id: 'jersey-redwood', slot: 'jersey', name: 'Old growth', how: 'Finish in the lantern grove', unlock: [{ type: 'achievement', ids: ['giants-stage'] }],
    a: '#6a3a28', b: '#2f4a30', p: '#d8c49a', pattern: 'fade' },
  { id: 'jersey-carioca', slot: 'jersey', name: 'Carioca', how: 'Finish at the Vista Chinesa', unlock: [{ type: 'achievement', ids: ['rio-stage'] }],
    a: '#f2f2ee', b: '#1f2022', p: '#2fa0a8', pattern: 'fade' },
  { id: 'jersey-araucaria', slot: 'jersey', name: 'Araucária', how: 'Finish at the Mirante da Serra', unlock: [{ type: 'achievement', ids: ['rastro-stage'] }],
    a: '#2c5232', b: '#c8c4b8', p: '#e0b040', pattern: 'fade' },
  { id: 'jersey-samba', slot: 'jersey', name: 'Samba', how: 'Ride both routes in Brazil', unlock: [{ type: 'achievement', ids: ['general-region-bx'] }],
    a: '#fedd00', b: '#009739', p: '#012169', pattern: 'fade' },
  { id: 'jersey-swaledale', slot: 'jersey', name: 'Swaledale', how: 'Ride over the Wrynose and the Hardknott', unlock: [{ type: 'achievement', ids: ['hardknott-passes', 'buttertubs-stage'] }],
    a: '#8aa84a', b: '#e8e2d2', p: '#5a4a3a', pattern: 'fade' },
  { id: 'jersey-slate', slot: 'jersey', name: 'Herdwick', how: 'Finish in Boot', unlock: [{ type: 'achievement', ids: ['hardknott-stage'] }],
    a: '#5f6a70', b: '#d8d4c8', p: '#b8523a', pattern: 'fade' },
  { id: 'jersey-cattle', slot: 'jersey', name: 'Pass of the cattle', how: 'Finish in Applecross', unlock: [{ type: 'achievement', ids: ['bealach-stage'] }],
    a: '#7a4a3a', b: '#4a6a8a', p: '#e0c890', pattern: 'fade' },
  { id: 'jersey-mall', slot: 'jersey', name: 'The Mall', how: 'Finish in front of the Palace', unlock: [{ type: 'achievement', ids: ['london-stage'] }],
    a: '#a8322a', b: '#1a2a4a', p: '#e8c860', pattern: 'fade' },
  { id: 'jersey-isles', slot: 'jersey', name: 'The Isles', how: 'Ride all three routes in Britain', unlock: [{ type: 'achievement', ids: ['general-region-gb'] }],
    a: '#012169', b: '#c8102e', p: '#f2f2f0', pattern: 'fade' },
  // [new regions, 22 Dec 2026] the Canary Islands
  { id: 'jersey-lava', slot: 'jersey', name: 'Fire Mountains', how: 'Finish the ride on Lanzarote', unlock: [{ type: 'achievement', ids: ['timanfaya-stage'] }],
    a: '#2b2624', b: '#b5522e', p: '#e0a03a', pattern: 'fade' },
  { id: 'jersey-volcan', slot: 'jersey', name: 'El Volcán', how: 'Finish at the Teide cable car', unlock: [{ type: 'achievement', ids: ['teide-stage'] }],
    a: '#c98a4a', b: '#5a4034', p: '#f0d9a8', pattern: 'fade' },
  { id: 'jersey-barranco', slot: 'jersey', name: 'Barranco', how: 'Finish at Buenavista', unlock: [{ type: 'achievement', ids: ['masca-stage'] }],
    a: '#3f6b52', b: '#d8c49a', p: '#8a5a44', pattern: 'fade' },
  { id: 'jersey-canarias', slot: 'jersey', name: 'Canarias', how: 'Ride all three routes in the Canary Islands', unlock: [{ type: 'achievement', ids: ['general-region-ic'] }],
    a: '#f2f2ee', b: '#0768a9', p: '#fcd116', pattern: 'fade' },
  { id: 'jersey-roses', slot: 'jersey', name: 'Valley of roses', how: 'Finish above the Dadès hairpins', unlock: [{ type: 'achievement', ids: ['dades-stage', 'dades-lacets'] }],
    a: '#d8718c', b: '#8f3a50', p: '#f6dcd8', pattern: 'sash' },
  { id: 'jersey-adrar', slot: 'jersey', name: 'High Atlas', how: 'Reach the Tizi n’Tichka', unlock: [{ type: 'achievement', ids: ['tichka-stage', 'tichka-climb'] }],
    a: '#f2f0ea', b: '#5f4636', p: '#a8775a', pattern: 'panel' },
  { id: 'jersey-remparts', slot: 'jersey', name: 'Red walls', how: 'Ride two laps of Marrakech', unlock: [{ type: 'achievement', ids: ['marrakech-stage'] }],
    a: '#c4674a', b: '#7a3424', p: '#f0c08a', pattern: 'fade' },
  { id: 'jersey-zellige', slot: 'jersey', name: 'Zellige', how: 'Ride all four routes in Morocco', unlock: [{ type: 'achievement', ids: ['general-region-ma'] }],
    a: '#f4eee0', b: '#1f4a8f', p: '#2456a8', q: '#eaa62c', pattern: 'zellige' },
  // ---------- jerseys: Colombia's second set ([colombia 2, 17 Dec] owner: "Wax palm and misty green; Canyon red and cactus")
  { id: 'jersey-canon', slot: 'jersey', name: 'Canyon', how: 'Finish in Aratoca', unlock: [{ type: 'achievement', ids: ['chicamocha-stage'] }],
    a: '#c4613a', b: '#6f2e20', p: '#2f5a3c', q: '#e2a066', pattern: 'cardon' },
  { id: 'jersey-cerros', slot: 'jersey', name: 'Los Cerros', how: 'Finish at the Alto de Patios', unlock: [{ type: 'achievement', ids: ['patios-stage'] }],   // [new regions, 22 Dec 2026] Bogotá: brick, eucalyptus, morning
    a: '#a8583c', b: '#f2e8d8', p: '#3f6b52', pattern: 'fade' },
  { id: 'jersey-niebla', slot: 'jersey', name: 'Through the clouds', how: 'Reach the Alto de Letras', unlock: [{ type: 'achievement', ids: ['letras-stage', 'letras-climb'] }],
    a: '#e6ece6', b: '#4f7363', p: '#8fac9c', pattern: 'fade' },
  { id: 'jersey-palma', slot: 'jersey', name: 'Wax palm', how: 'Finish among the wax palms', unlock: [{ type: 'achievement', ids: ['cocora-stage'] }],
    a: '#dce7dc', b: '#3f6b52', p: '#2c5540', q: '#a6c2b0', pattern: 'palma' },
  { id: 'jersey-heroica', slot: 'jersey', name: 'Walls at sunset', how: 'Finish behind the clock tower of Cartagena', unlock: [{ type: 'achievement', ids: ['cartagena-stage'] }],
    a: '#edbd92', b: '#8f3c2a', p: '#cf7048', pattern: 'fade' },
  { id: 'jersey-condores', slot: 'jersey', name: 'Four condors', how: 'Ride Cocora, Chicamocha, Letras and Cartagena', unlock: [{ type: 'achievement', ids: ['general-region-condores'] }],
    a: '#24493b', b: '#162f27', p: '#c4613a', q: '#e2a066', pattern: 'cardon' },
  // ---------- jerseys: the World Classics ([iconic, 17 Dec] one for each road, one for all four; the hairpin pattern is a road folded up a mountain)
  { id: 'jersey-stelvio', slot: 'jersey', name: 'Forty-eight', how: 'Finish on the Passo dello Stelvio', unlock: [{ type: 'achievement', ids: ['stelvio-stage', 'stelvio-climb'] }],
    a: '#f4f6f8', b: '#4f7fae', p: '#c8322a', q: '#3f6a44', pattern: 'hairpins' },
  { id: 'jersey-haleakala', slot: 'jersey', name: 'House of the Sun', how: 'Finish at the summit of Haleakalā', unlock: [{ type: 'achievement', ids: ['haleakala-stage', 'haleakala-climb'] }],
    a: '#f2b45a', b: '#5a2f4a', p: '#c8445a', pattern: 'fade' },
  { id: 'jersey-wuling', slot: 'jersey', name: 'Sea of cloud', how: 'Finish at Wuling', unlock: [{ type: 'achievement', ids: ['wuling-stage', 'wuling-climb'] }],
    a: '#f6f2ea', b: '#2f7a74', p: '#e88fb0', pattern: 'fade' },
  { id: 'jersey-snaefell', slot: 'jersey', name: 'Over the mountain', how: 'Finish in Douglas', unlock: [{ type: 'achievement', ids: ['snaefell-stage'] }],
    a: '#2f5f44', b: '#1c3a2a', p: '#f2c81e', pattern: 'sash' },
  { id: 'jersey-classics', slot: 'jersey', name: 'World classics', how: 'Ride the Stelvio, Haleakalā, Wuling Pass and Snaefell Mountain', unlock: [{ type: 'achievement', ids: ['general-region-wc'] }],
    a: '#1f2f4a', b: '#142036', p: '#e8862c', q: '#f4efe2', pattern: 'hairpins' },
  // ---------- jerseys: racing and segments
  { id: 'jersey-climber', slot: 'jersey', name: 'Climber', how: 'Set the top time on a timed climb, or complete every climb on a map', unlock: [{ type: 'segmentTop', kind: 'climb' }, { type: 'achievement', ids: ['*-all-koms'] }],
    a: '#f6f6f2', b: '#d11f2a', p: '#d11f2a', pattern: 'polka' },
  { id: 'jersey-sprinter', slot: 'jersey', name: 'Sprinter', how: 'Set the top time on a sprint, or complete every sprint on a map', unlock: [{ type: 'segmentTop', kind: 'sprint' }, { type: 'achievement', ids: ['*-all-sprints'] }],
    a: '#2fa84f', b: '#16602b', pattern: 'plain' },
  { id: 'jersey-podium', slot: 'jersey', name: 'Podium', how: 'Finish a race in the top three', unlock: [{ type: 'race', place: 3, minField: 2 }],
    a: '#e6b422', b: '#7a5a0e', p: '#fbf7ea', pattern: 'panel' },
  // ([1.4.0] the velodrome's)
  { id: 'jersey-boards', slot: 'jersey', name: 'Boards', how: 'Ride a lap of the velodrome', unlock: [{ type: 'achievement', ids: ['general-velo-boards'] }],
    a: '#d49a5c', b: '#1f3b73', p: '#60a0d6', pattern: 'hoops' },
  { id: 'jersey-hour', slot: 'jersey', name: 'The Hour', how: 'Ride 35 km in one ride in the velodrome', unlock: [{ type: 'achievement', ids: ['general-velo-hour'] }],
    a: '#141416', b: '#c8202a', p: '#f4f4f2', pattern: 'sash' },
  { id: 'jersey-champion', slot: 'jersey', name: 'Champion', how: 'Win a race of 15 riders or more', unlock: [{ type: 'race', place: 1, minField: 15 }],
    a: '#f8f8f6', b: '#f8f8f6', pattern: 'rainbow' },
  // ---------- jerseys: tours ([home, 14 Dec] owner: "Race & tour kit": a classification's jersey held at a tour's end; a
  // jersey for each tour won — invented designs, no real race's)
  { id: 'jersey-lider', slot: 'jersey', name: 'Leader', how: 'Win a tour overall', unlock: [{ type: 'tour', kind: 'jersey', jersey: 'lider' }], a: '#e6b422', b: '#7a5a0e', p: '#fbf7ea', pattern: 'plain' },
  { id: 'jersey-puntos', slot: 'jersey', name: 'Points', how: 'Win the points jersey at a tour’s end', unlock: [{ type: 'tour', kind: 'jersey', jersey: 'puntos' }], a: '#2fa84f', b: '#16602b', pattern: 'plain' },
  { id: 'jersey-montana', slot: 'jersey', name: 'Mountains', how: 'Win the mountains jersey at a tour’s end', unlock: [{ type: 'tour', kind: 'jersey', jersey: 'montana' }], a: '#f6f6f2', b: '#d11f2a', p: '#d11f2a', pattern: 'polka' },
  { id: 'jersey-equipo', slot: 'jersey', name: 'Best team', how: 'Your team the best at a tour’s end', unlock: [{ type: 'tour', kind: 'jersey', jersey: 'equipo' }], a: '#f6d21a', b: '#1a1a1a', p: '#1a1a1a', pattern: 'panel' },
  { id: 'jersey-tour-valle', slot: 'jersey', name: 'Cali Classic champion', how: 'Win the Cali Classic', unlock: [{ type: 'tour', kind: 'win', tour: 'vuelta-al-valle' }], a: '#fcd116', b: '#003893', p: '#1f6b3a', q: '#ce1126', pattern: 'bands3' },
  { id: 'jersey-tour-terre', slot: 'jersey', name: 'Quattro Terre champion', how: 'Win the Corsa delle Quattro Terre', unlock: [{ type: 'tour', kind: 'win', tour: 'corsa-quattro-terre' }], a: '#1f5a43', b: '#123628', p: '#e8d9b0', q: '#b4552d', pattern: 'bands3' },   // [italy]
  { id: 'jersey-tour-legendes', slot: 'jersey', name: 'Légendes champion', how: 'Win the Tour des Légendes', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-legendes' }], a: '#f2ecdc', b: '#1d2c4d', p: '#1d2c4d', q: '#c9a24a', pattern: 'bands3' },   // [france]
  { id: 'jersey-tour-altiplano', slot: 'jersey', name: 'Altiplano champion', how: 'Win the Vuelta al Altiplano', unlock: [{ type: 'tour', kind: 'win', tour: 'vuelta-altiplano' }], a: '#1b1a22', b: '#1b1a22', p: '#e2552a', q: '#f2c418', pattern: 'aguayo' },   // [peru-bolivia]
  { id: 'jersey-tour-vientos', slot: 'jersey', name: 'Cuatro Vientos champion', how: 'Win the Vuelta de los Cuatro Vientos', unlock: [{ type: 'tour', kind: 'win', tour: 'vuelta-cuatro-vientos' }], a: '#a81e2c', b: '#5a1018', p: '#6a0f1c', q: '#f0b81e', pattern: 'azulejo' },   // [spain]
  { id: 'jersey-tour-kaze', slot: 'jersey', name: 'Kaze champion', how: 'Win the Kaze Tour', unlock: [{ type: 'tour', kind: 'win', tour: 'kaze-tour' }], a: '#1f2c5c', b: '#141a38', p: '#8fb4dc', q: '#f0c8d4', pattern: 'seigaiha' },   // [japan]
  { id: 'jersey-tour-gods', slot: 'jersey', name: 'Champion of the Gods', how: 'Win the Tour of the Gods', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-of-the-gods' }], a: '#24306a', b: '#171f48', p: '#e0b84c', q: '#f4efe0', pattern: 'meandros' },   // [greece]
  { id: 'jersey-tour-cloud', slot: 'jersey', name: 'Champion of the Long White Cloud', how: 'Win the Tour of the Long White Cloud', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-long-white-cloud' }], a: '#2f7a66', b: '#1c4a3e', p: '#f4f7f5', q: '#9fd0c0', pattern: 'fern' },   // [new zealand]
  { id: 'jersey-tour-lights', slot: 'jersey', name: 'Champion of Lights', how: 'Win the Tour of Lights', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-of-lights' }], a: '#1b2a4a', b: '#e0b04a', p: '#f4e6b8', q: '#b3202a', pattern: 'polka' },   // [pittsburgh]
  { id: 'jersey-tour-fjords', slot: 'jersey', name: 'Champion of the Fjords', how: 'Win the Tour of the Fjords', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-of-the-fjords' }], a: '#f4f1e8', b: '#1f2f5c', p: '#1f2f5c', q: '#a5342a', pattern: 'knit' },   // [norway]
  { id: 'jersey-tour-passes', slot: 'jersey', name: 'Champion of the High Passes', how: 'Win the Tour of the High Passes', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-high-passes' }], a: '#d8232a', b: '#8f1218', p: '#f7f6f1', q: '#f0c84a', pattern: 'edelweiss' },   // [alps]
  { id: 'jersey-tour-cape', slot: 'jersey', name: 'Champion of the Cape', how: 'Win the Cape Tour', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-cape' }], a: '#1f5f80', b: '#123c54', p: '#e8899f', q: '#f6e6da', pattern: 'protea' },   // [south africa]
  { id: 'jersey-tour-southern', slot: 'jersey', name: 'Champion of the Southern Cross', how: 'Win the Southern Cross Tour', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-southern-cross' }], a: '#f6c428', b: '#c8921a', p: '#fff0b8', q: '#1f5a3e', pattern: 'wattle' },   // [australia]
  { id: 'jersey-tour-findelmundo', slot: 'jersey', name: 'Champion of the end of the world', how: 'Win the Vuelta al Fin del Mundo', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-fin-del-mundo' }], a: '#f2c12e', b: '#c88a16', p: '#1f3a5c', pattern: 'sash' },   // [patagonia]
  { id: 'jersey-tour-atlas', slot: 'jersey', name: 'Champion of the Atlas', how: 'Win the Tour de l’Atlas', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-atlas' }], a: '#1f7a52', b: '#12492f', p: '#f0c24a', q: '#f4eee0', pattern: 'zellige' },   // [morocco]
  { id: 'jersey-tour-condores', slot: 'jersey', name: 'Champion of the Condors', how: 'Win the Vuelta de los Cóndores', unlock: [{ type: 'tour', kind: 'win', tour: 'vuelta-condores' }], a: '#1f4a3a', b: '#12302a', p: '#d2e2d4', q: '#3c6b56', pattern: 'palma' },   // [colombia 2]
  { id: 'jersey-tour-classics', slot: 'jersey', name: 'Champion of the World Classics', how: 'Win the Tour of the World Classics', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-world-classics' }], a: '#f4efe2', b: '#1f2f4a', p: '#d4a72c', q: '#1f2f4a', pattern: 'hairpins' },   // [iconic]
  { id: 'jersey-tour-circuits', slot: 'jersey', name: 'Closed Circuit champion', how: 'Win the Closed Circuit Tour', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-circuits' }], a: '#f6f4ee', b: '#16171b', p: '#16171b', q: '#e0a92e', pattern: 'chequer' },   // [circuits]
  { id: 'jersey-tour-alpine', slot: 'jersey', name: 'Alpine tour champion', how: 'Win the Alpine tour', unlock: [{ type: 'tour', kind: 'win', tour: 'alpine' }], a: '#f3f3ee', b: '#1f4fa8', p: '#c8202a', pattern: 'hoops' },
  { id: 'jersey-tour-westcoast', slot: 'jersey', name: 'West Coast champion', how: 'Win the West Coast tour', unlock: [{ type: 'tour', kind: 'win', tour: 'west-coast' }], a: '#1f6f8b', b: '#123f50', p: '#f2b134', pattern: 'fade' },
  { id: 'jersey-tour-upstate', slot: 'jersey', name: 'Upstate NY champion', how: 'Win the Upstate NY tour', unlock: [{ type: 'tour', kind: 'win', tour: 'upstate-ny' }], a: '#6b2d8f', b: '#2a1238', p: '#e8c547', pattern: 'sash' },
  // ([brumes tours, 14 Dec] the Côte des Brumes tours: a winner's jersey each in its biome's colours; the grand tour's
  //  jersey, finisher's socks, and a pearl frame for winning it and all four short ones)
  { id: 'jersey-tour-kerbrume', slot: 'jersey', name: 'Tour de Kerbrume champion', how: 'Win the Tour de Kerbrume', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-kerbrume' }], a: '#5d6670', b: '#2c3238', p: '#e8d9a8', pattern: 'hoops' },
  { id: 'jersey-tour-pic', slot: 'jersey', name: 'Tour du Pic champion', how: 'Win the Tour du Pic', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-pic' }], a: '#f4f6f8', b: '#2d5d8c', p: '#9cc6e8', pattern: 'fade' },
  { id: 'jersey-tour-braise', slot: 'jersey', name: "Île de Braise champion", how: "Win the Tour de l'Île de Braise", unlock: [{ type: 'tour', kind: 'win', tour: 'tour-braise' }], a: '#1b1a1c', b: '#1b1a1c', p: '#ff5a1f', pattern: 'fade' },
  { id: 'jersey-tour-dunes', slot: 'jersey', name: 'Tour des Dunes champion', how: 'Win the Tour des Dunes', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-dunes' }], a: '#e3c48a', b: '#8a5a2b', p: '#2f8f8a', pattern: 'sash' },
  { id: 'jersey-tour-grand', slot: 'jersey', name: 'Grand Tour des Brumes champion', how: 'Win the Grand Tour des Brumes', unlock: [{ type: 'tour', kind: 'win', tour: 'grand-tour-brumes' }], a: '#e9edf0', b: '#3a4a5c', p: '#c9a227', q: '#7fa9c9', pattern: 'bands3' },
  { id: 'jersey-tour-winner', slot: 'jersey', name: 'Tour winner', how: 'Win a tour of your own', unlock: [{ type: 'tour', kind: 'win', tour: 'custom' }], a: '#0e0f12', b: '#0e0f12', p: '#e6b422', pattern: 'panel' },
  // ---------- jerseys: winter ([1.3.0] owner: "Winter kit / Christmas kit": a ride in December or early January, kept for good)
  { id: 'jersey-winter', slot: 'jersey', name: 'Winter', how: 'Ride between 1 December and 6 January', unlock: [{ type: 'season', from: [12, 1], to: [1, 6] }], a: '#e9f1f7', b: '#1d3f66', p: '#9cc6e8', pattern: 'hoops' },
  { id: 'jersey-christmas', slot: 'jersey', name: 'Christmas', how: 'Ride between 1 December and 6 January', unlock: [{ type: 'season', from: [12, 1], to: [1, 6] }], a: '#c8202a', b: '#1f6b3a', p: '#f4f4f0', q: '#1f6b3a', pattern: 'bands3' },
  // ---------- jerseys: levels
  { id: 'jersey-club', slot: 'jersey', name: 'Club', how: 'Reach level 3', unlock: [{ type: 'level', level: 3 }], a: '#1f3f7a', b: '#14284f', p: '#7ec8e3', pattern: 'hoops' },
  { id: 'jersey-retro', slot: 'jersey', name: 'Retro wool', how: 'Reach level 30', unlock: [{ type: 'level', level: 30 }], a: '#e9dfc8', b: '#5b2a1e', p: '#7a1f1f', q: '#1f3550', pattern: 'bands3' },
  { id: 'jersey-hivis', slot: 'jersey', name: 'Hi-vis', how: 'Reach level 35', unlock: [{ type: 'level', level: 35 }], a: '#d7ff1e', b: '#16171a', p: '#16171a', pattern: 'panel' },
  { id: 'jersey-legend', slot: 'jersey', name: 'Legend', how: 'Reach level 50', unlock: [{ type: 'level', level: 50 }], a: '#111214', b: '#111214', p: '#d4a72c', pattern: 'hoops' },
  { id: 'jersey-pro', slot: 'jersey', name: 'Pro team', how: 'Reach level 10', unlock: [{ type: 'level', level: 10 }], a: '#101113', b: '#101113', p: '#c7f000', pattern: 'sash' },
  // ---------- shorts
  { id: 'shorts-black', slot: 'shorts', name: 'Black', how: 'Your first kit', unlock: [{ type: 'default' }], color: '#121418' },
  { id: 'shorts-navy', slot: 'shorts', name: 'Navy', how: 'Reach level 4', unlock: [{ type: 'level', level: 4 }], color: '#1c2b4a' },
  { id: 'shorts-white', slot: 'shorts', name: 'White', how: 'Reach level 12', unlock: [{ type: 'level', level: 12 }], color: '#e8e7e2' },
  // ([1.2.1] the levels after 15: something every 2–3 levels)
  { id: 'shorts-burgundy', slot: 'shorts', name: 'Burgundy', how: 'Reach level 22', unlock: [{ type: 'level', level: 22 }], color: '#5b1a24' },
  { id: 'shorts-olive', slot: 'shorts', name: 'Olive', how: 'Reach level 37', unlock: [{ type: 'level', level: 37 }], color: '#4a5232' },
  { id: 'shorts-terre', slot: 'shorts', name: 'Quattro Terre', how: 'Win the Corsa delle Quattro Terre', unlock: [{ type: 'tour', kind: 'win', tour: 'corsa-quattro-terre' }], color: '#1f5a43' },   // [italy] (to go with the winner's jersey)
  { id: 'shorts-legendes', slot: 'shorts', name: 'Légendes', how: 'Win the Tour des Légendes', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-legendes' }], color: '#1d2c4d' },   // [france] (to go with the winner's jersey)
  { id: 'shorts-altiplano', slot: 'shorts', name: 'Altiplano', how: 'Win the Vuelta al Altiplano', unlock: [{ type: 'tour', kind: 'win', tour: 'vuelta-altiplano' }], color: '#3a1b30' },   // [peru-bolivia] (to go with the winner's jersey)
  { id: 'shorts-vientos', slot: 'shorts', name: 'Cuatro Vientos', how: 'Win the Vuelta de los Cuatro Vientos', unlock: [{ type: 'tour', kind: 'win', tour: 'vuelta-cuatro-vientos' }], color: '#5a1018' },   // [spain] (to go with the winner's jersey)
  { id: 'shorts-kaze', slot: 'shorts', name: 'Kaze', how: 'Win the Kaze Tour', unlock: [{ type: 'tour', kind: 'win', tour: 'kaze-tour' }], color: '#1f2c5c' },   // [japan] (to go with the winner's jersey)
  { id: 'shorts-gods', slot: 'shorts', name: 'Gods', how: 'Win the Tour of the Gods', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-of-the-gods' }], color: '#24306a' },   // [greece] (to go with the winner's jersey)
  { id: 'shorts-cloud', slot: 'shorts', name: 'Long White Cloud', how: 'Win the Tour of the Long White Cloud', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-long-white-cloud' }], color: '#1f5547' },   // [new zealand]
  { id: 'shorts-fjords', slot: 'shorts', name: 'Fjords', how: 'Win the Tour of the Fjords', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-of-the-fjords' }], color: '#1f2f5c' },   // [norway]
  { id: 'shorts-passes', slot: 'shorts', name: 'High Passes', how: 'Win the Tour of the High Passes', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-high-passes' }], color: '#8f1218' },   // [alps]
  { id: 'shorts-cape', slot: 'shorts', name: 'Cape', how: 'Win the Cape Tour', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-cape' }], color: '#123c54' },   // [south africa]
  { id: 'shorts-southern', slot: 'shorts', name: 'Southern Cross', how: 'Win the Southern Cross Tour', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-southern-cross' }], color: '#1f5a3e' },   // [australia]
  { id: 'shorts-findelmundo', slot: 'shorts', name: 'Fin del Mundo', how: 'Win the Vuelta al Fin del Mundo', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-fin-del-mundo' }], color: '#1f3a5c' },   // [patagonia]
  { id: 'shorts-atlas', slot: 'shorts', name: 'Atlas', how: 'Win the Tour de l’Atlas', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-atlas' }], color: '#12492f' },   // [morocco]
  { id: 'shorts-condores', slot: 'shorts', name: 'Condor', how: 'Win the Vuelta de los Cóndores', unlock: [{ type: 'tour', kind: 'win', tour: 'vuelta-condores' }], color: '#12302a' },   // [colombia 2]
  { id: 'shorts-classics', slot: 'shorts', name: 'World Classics', how: 'Win the Tour of the World Classics', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-world-classics' }], color: '#1f2f4a' },   // [iconic]
  { id: 'shorts-zeus', slot: 'shorts', name: 'Zeus', how: 'Ride to the palace of the gods on Mount Olympus', unlock: [{ type: 'achievement', ids: ['olympus-palace'] }], color: '#152552', bolts: true },   // [olympus treatment]
  // ---------- frames (main colour, accents)
  { id: 'frame-bikefree', slot: 'frame', name: 'bikefree', how: 'Your first bike', unlock: [{ type: 'default' }], a: '#1f2a44', b: '#ff7a1a' },
  { id: 'frame-rosso', slot: 'frame', name: 'Rosso', how: 'Reach level 5', unlock: [{ type: 'level', level: 5 }], a: '#b3121f', b: '#f4f4f0' },
  { id: 'frame-gold', slot: 'frame', name: 'Gold', how: 'Reach level 20', unlock: [{ type: 'level', level: 20 }], a: '#c9a227', b: '#1a1a1a' },
  { id: 'frame-chrome', slot: 'frame', name: 'Chrome', how: 'Reach level 40', unlock: [{ type: 'level', level: 40 }], a: '#c9ced4', b: '#2b2b2b' },
  { id: 'frame-brumes', slot: 'frame', name: 'Pearl Brumes', design: 'pearl', how: 'Win the Grand Tour des Brumes and all four Côte des Brumes tours', unlock: [{ type: 'tour', kind: 'winAll', tours: ['grand-tour-brumes', 'tour-kerbrume', 'tour-pic', 'tour-braise', 'tour-dunes'] }], a: '#eef0f2', b: '#9fb4c8' },
  { id: 'frame-carbon-gold', slot: 'frame', name: 'Carbon and gold', how: 'Reach level 15', unlock: [{ type: 'level', level: 15 }], a: '#1a1a1c', b: '#d4a72c' },
  // ([1.3.0] paint designs: a fade front to back, splatter, two-tone, a pearl sheen)
  { id: 'frame-fade', slot: 'frame', name: 'Sunset fade', how: 'Reach level 16', unlock: [{ type: 'level', level: 16 }], a: '#3b1f6b', b: '#ff7a1a', design: 'fade' },
  { id: 'frame-splatter', slot: 'frame', name: 'Lava splatter', how: "Win the Tour de l'Île de Braise", unlock: [{ type: 'tour', kind: 'win', tour: 'tour-braise' }], a: '#1b1a1c', b: '#ff5a1f', design: 'splatter' },
  { id: 'frame-twotone', slot: 'frame', name: 'Two-tone', how: 'Reach level 21', unlock: [{ type: 'level', level: 21 }], a: '#f4f4f0', b: '#1f4fa8', design: 'twotone' },
  { id: 'frame-pearl', slot: 'frame', name: 'Pearl white', how: 'Reach level 28', unlock: [{ type: 'level', level: 28 }], a: '#eef0f2', b: '#c9a0d8', design: 'pearl' },
  // ([italy] the old workshops' sky green, and a steel classic's lugs picked out in cream)
  { id: 'frame-celeste', slot: 'frame', name: 'Celeste', how: 'Finish the Corsa delle Quattro Terre', unlock: [{ type: 'tour', kind: 'finish', tour: 'corsa-quattro-terre' }], a: '#8fd3c4', b: '#f4f4f0' },
  { id: 'frame-officina', slot: 'frame', name: 'Officina', how: 'Climb the Ghisallo from Bellagio', unlock: [{ type: 'achievement', ids: ['ghisallo-ghisallo'] }], a: '#8e2430', b: '#ead9b0', design: 'twotone' },
  // ([france] a Paris evening's navy and brass; the Ventoux's white stone under lavender)
  { id: 'frame-belleepoque', slot: 'frame', name: 'Belle Époque', how: 'Finish the Tour des Légendes', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-legendes' }], a: '#1d2c4d', b: '#c9a24a' },
  { id: 'frame-mistral', slot: 'frame', name: 'Mistral', how: 'Climb Mont Ventoux from Bédoin', unlock: [{ type: 'achievement', ids: ['ventoux-ventoux'] }], a: '#f3efe6', b: '#7a63a8', design: 'fade' },
  // ([peru-bolivia] the Yungas road's dust thrown over an earth-brown frame; the salt's white with a sky in it)
  { id: 'frame-polvo', slot: 'frame', name: 'Yungas dust', how: 'Climb the Death Road from Yolosa', unlock: [{ type: 'achievement', ids: ['deathroad-yungas'] }], a: '#6a4a32', b: '#d9c19a', design: 'splatter' },
  { id: 'frame-salar', slot: 'frame', name: 'Salar', how: 'Finish the Vuelta al Altiplano', unlock: [{ type: 'tour', kind: 'finish', tour: 'vuelta-altiplano' }], a: '#f5f5f2', b: '#9cc2e8', design: 'pearl' },
  // ([spain] Sa Calobra's limestone going into the sea; a Madrid evening)
  { id: 'frame-cala', slot: 'frame', name: 'Cala', how: 'Climb Sa Calobra to the Coll dels Reis', unlock: [{ type: 'achievement', ids: ['sacalobra-coll'] }], a: '#efe8d8', b: '#1b8aa6', design: 'fade' },
  { id: 'frame-verbena', slot: 'frame', name: 'Verbena', how: 'Finish the Vuelta de los Cuatro Vientos', unlock: [{ type: 'tour', kind: 'finish', tour: 'vuelta-cuatro-vientos' }], a: '#8c1f2e', b: '#f0b648', design: 'fade' },
  // ([japan] snow over the mountain's blue; black lacquer going to red)
  { id: 'frame-yukige', slot: 'frame', name: 'Snowmelt', how: 'Climb the Fuji Subaru Line to the Fifth Station', unlock: [{ type: 'achievement', ids: ['fuji-gogome'] }], a: '#f4f7fa', b: '#3f568f', design: 'fade' },
  { id: 'frame-urushi', slot: 'frame', name: 'Urushi', how: 'Finish the Kaze Tour', unlock: [{ type: 'tour', kind: 'finish', tour: 'kaze-tour' }], a: '#191314', b: '#a8281e', design: 'fade' },
  // ([greece] Pentelic marble; the Aegean from deep to shallow)
  { id: 'frame-marmaro', slot: 'frame', name: 'Marble', how: 'Finish in the Panathenaic Stadium', unlock: [{ type: 'achievement', ids: ['athens-stage', 'athens-marathon'] }], a: '#f7f2e6', b: '#cbbc9a', design: 'fade' },
  { id: 'frame-aigaio', slot: 'frame', name: 'Aegean', how: 'Finish the Tour of the Gods', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-of-the-gods' }], a: '#1b4a8f', b: '#7fd0dc', design: 'fade' },
  // ([new zealand] polished jade; a glacier from ice to lake)
  { id: 'frame-jade', slot: 'frame', name: 'Jade', how: 'Finish the Tour of the Long White Cloud', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-long-white-cloud' }], a: '#2f7a62', b: '#8fc7a8', design: 'fade' },
  { id: 'frame-glacier', slot: 'frame', name: 'Glacier', how: 'Reach Mount Cook Village', unlock: [{ type: 'achievement', ids: ['aoraki-stage'] }], a: '#f2f8fb', b: '#5fb6c8', design: 'fade' },
  // ([norway] the fishing cabins' red; green running to violet, like the sky over Reine)
  { id: 'frame-rorbu', slot: 'frame', name: 'Cabin red', how: 'Finish the Tour of the Fjords', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-of-the-fjords' }], a: '#a5342a', b: '#f1efe8', design: 'fade' },
  { id: 'frame-nordlys', slot: 'frame', name: 'Aurora', how: 'Finish at Reine under the northern lights', unlock: [{ type: 'achievement', ids: ['lofoten-stage'] }], a: '#3fe08a', b: '#6a4fd0', design: 'fade' },
  // ([alps] a pass road's granite setts; the meadows in June)
  { id: 'frame-setts', slot: 'frame', name: 'Granite setts', how: 'Climb the Tremola’s setts', unlock: [{ type: 'achievement', ids: ['tremola-setts'] }], a: '#8f8d88', b: '#d8d5cc', design: 'fade' },
  { id: 'frame-alpine', slot: 'frame', name: 'Alpine meadow', how: 'Finish the Tour of the High Passes', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-high-passes' }], a: '#4f8a44', b: '#f0c84a', design: 'fade' },
  // ([south africa] the Swartberg's gravel; the Atlantic at sunset)
  { id: 'frame-grond', slot: 'frame', name: 'Karoo gravel', how: 'Climb the Swartberg Pass', unlock: [{ type: 'achievement', ids: ['swartberg-climb'] }], a: '#b4573a', b: '#e8c08a', design: 'fade' },
  { id: 'frame-sonsak', slot: 'frame', name: 'Cape sunset', how: 'Finish the Cape Tour', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-cape' }], a: '#f2845a', b: '#1f5f80', design: 'fade' },
  // ([australia] the road to Silverton; the harbour as the lights come on)
  { id: 'frame-outback', slot: 'frame', name: 'Outback', how: 'Ride past Silverton to the plain', unlock: [{ type: 'achievement', ids: ['silverton-ghost'] }], a: '#c0562e', b: '#f2b96a', design: 'fade' },
  { id: 'frame-harbour', slot: 'frame', name: 'Harbour lights', how: 'Finish the Southern Cross Tour', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-southern-cross' }], a: '#22408a', b: '#f2b48a', design: 'fade' },
  // ([patagonia] granite at sunrise; the deep lakes)
  { id: 'frame-granito', slot: 'frame', name: 'Granite', how: 'Ride from Lago Viedma to the Río Fitz Roy', unlock: [{ type: 'achievement', ids: ['chalten-steppe'] }], a: '#c98a62', b: '#6a5a78', design: 'fade' },
  { id: 'frame-glaciar', slot: 'frame', name: 'Glacier lake', how: 'Finish the Vuelta al Fin del Mundo', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-fin-del-mundo' }], a: '#2f9fb4', b: '#e8f2f4', design: 'fade' },
  // ([morocco] earth walls and a blue door; lanterns at dusk)
  { id: 'frame-kasbah', slot: 'frame', name: 'Kasbah', how: 'Ride past the kasbahs of the Dadès', unlock: [{ type: 'achievement', ids: ['dades-kasbahs'] }], a: '#b4694a', b: '#2456a8', design: 'fade' },
  { id: 'frame-fanous', slot: 'frame', name: 'Lantern', how: 'Finish the Tour de l’Atlas', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-atlas' }], a: '#eaa62c', b: '#1f7a6a', design: 'fade' },
  { id: 'frame-arenisca', slot: 'frame', name: 'Red canyon', how: 'Climb the wall of the Chicamocha', unlock: [{ type: 'achievement', ids: ['chicamocha-climb'] }], a: '#c4613a', b: '#2f5a3c', design: 'fade' },   // [colombia 2]
  { id: 'frame-neblina', slot: 'frame', name: 'Morning mist', how: 'Finish the Vuelta de los Cóndores', unlock: [{ type: 'tour', kind: 'finish', tour: 'vuelta-condores' }], a: '#dce7dc', b: '#3f6b52', design: 'fade' },   // [colombia 2]
  // ([iconic] dawn over the crater; British racing green with a straw-yellow line)
  { id: 'frame-dawn', slot: 'frame', name: 'First light', how: 'Ride past every overlook on Haleakalā', unlock: [{ type: 'achievement', ids: ['haleakala-overlooks'] }], a: '#5a2f5a', b: '#f29a4a', design: 'fade' },
  { id: 'frame-racing-green', slot: 'frame', name: 'Racing green', how: 'Finish the Tour of the World Classics', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-world-classics' }], a: '#1c4a34', b: '#f2d24a', design: 'twotone' },
  { id: 'frame-zeus', slot: 'frame', name: 'Zeus', how: 'Ride to the palace of the gods on Mount Olympus', unlock: [{ type: 'achievement', ids: ['olympus-palace'] }], a: '#1c3170', b: '#ffcb45', design: 'storm' },   // [olympus treatment]
  // ---------- wheels (the rims)
  { id: 'wheels-black', slot: 'wheels', name: 'Black rims', how: 'Your first wheels', unlock: [{ type: 'default' }], color: '#16171a' },
  { id: 'wheels-carbon', slot: 'wheels', name: 'Carbon rims', how: 'Reach level 25', unlock: [{ type: 'level', level: 25 }], color: '#2a2a2c' },
  { id: 'wheels-gold', slot: 'wheels', name: 'Gold rims', how: 'Reach level 45', unlock: [{ type: 'level', level: 45 }], color: '#c9a227' },
  { id: 'wheels-white', slot: 'wheels', name: 'White rims', how: 'Reach level 8', unlock: [{ type: 'level', level: 8 }], color: '#e9e9e6' },
  { id: 'wheels-zeus', slot: 'wheels', name: 'Sparking wheels', how: 'Ride to the palace of the gods on Mount Olympus', unlock: [{ type: 'achievement', ids: ['olympus-palace'] }], color: '#c9982e', sparks: true },   // [olympus treatment]
  // ---------- helmets ([home, 14 Dec] owner: "New slots": the helmet's colour; "Kit colours" follows the jersey, as before)
  { id: 'helmet-kit', slot: 'helmet', name: 'Kit colours', how: 'Your first helmet', unlock: [{ type: 'default' }], color: null },
  { id: 'helmet-white', slot: 'helmet', name: 'White', how: 'Free', unlock: [{ type: 'free' }], color: '#eeeeea' },
  { id: 'helmet-black', slot: 'helmet', name: 'Black', how: 'Free', unlock: [{ type: 'free' }], color: '#151618' },
  { id: 'helmet-red', slot: 'helmet', name: 'Red', how: 'Reach level 6', unlock: [{ type: 'level', level: 6 }], color: '#c8202a' },
  { id: 'helmet-gold', slot: 'helmet', name: 'Gold', how: 'Win a race', unlock: [{ type: 'race', place: 1, minField: 2 }], color: '#d4a72c' },
  { id: 'helmet-blue', slot: 'helmet', name: 'Blue', how: 'Reach level 17', unlock: [{ type: 'level', level: 17 }], color: '#1f5fbf' },   // ([1.2.1])
  { id: 'helmet-green', slot: 'helmet', name: 'Racing green', how: 'Reach level 32', unlock: [{ type: 'level', level: 32 }], color: '#1f4d36' },
  { id: 'helmet-chrome', slot: 'helmet', name: 'Chrome', how: 'Reach level 47', unlock: [{ type: 'level', level: 47 }], color: '#c9ced4' },
  { id: 'helmet-azzurro', slot: 'helmet', name: 'Azzurro', how: 'Ride past the lakes below the Tre Cime', unlock: [{ type: 'achievement', ids: ['trecime-laghi', 'cipressapoggio-capi'] }], color: '#2a76c4' },   // [italy]
  { id: 'helmet-lavande', slot: 'helmet', name: 'Lavender', how: 'Ride from Bédoin to Chalet Reynard', unlock: [{ type: 'achievement', ids: ['ventoux-reynard'] }], color: '#8b76bd' },   // [france]
  { id: 'helmet-nube', slot: 'helmet', name: 'Cloud forest', how: 'Ride from Yolosa to San Juan', unlock: [{ type: 'achievement', ids: ['deathroad-sanjuan'] }], color: '#3f7f5f' },   // [peru-bolivia]
  { id: 'helmet-helecho', slot: 'helmet', name: 'Bracken', how: 'Complete both timed climbs in Sa Calobra', unlock: [{ type: 'achievement', ids: ['sacalobra-all-koms', 'jaizkibel-alto'] }], color: '#2f7a4a' },   // [spain]
  { id: 'helmet-take', slot: 'helmet', name: 'Bamboo', how: 'Ride through the bamboo at Arashiyama', unlock: [{ type: 'achievement', ids: ['kyoto-chikurin'] }], color: '#7fa24c' },   // [japan]
  { id: 'helmet-elia', slot: 'helmet', name: 'Olive', how: 'Ride round the Tomb of Marathon', unlock: [{ type: 'achievement', ids: ['athens-tymvos'] }], color: '#7d8f4a' },   // [greece]
  { id: 'helmet-merino', slot: 'helmet', name: 'Merino', how: 'Ride past the sheep country of the Crown Terrace', unlock: [{ type: 'achievement', ids: ['crownrange-terrace'] }], color: '#efe6d2' },   // [new zealand]
  { id: 'helmet-snow', slot: 'helmet', name: 'Old snow', how: 'Climb the toll road to Dalsnibba', unlock: [{ type: 'achievement', ids: ['dalsnibba-nibbe'] }], color: '#dbe8f2' },   // [norway]
  { id: 'helmet-postkutsche', slot: 'helmet', name: 'Mail coach', how: 'Climb from the valley to the Furka Pass', unlock: [{ type: 'achievement', ids: ['furka-climb'] }], color: '#f2c21e' },   // [alps]
  { id: 'helmet-vuurtoring', slot: 'helmet', name: 'Lighthouse', how: 'Climb Smitswinkel on the Cape Point road', unlock: [{ type: 'achievement', ids: ['capepoint-smits'] }], color: '#e04a36' },   // [south africa]
  { id: 'helmet-galah', slot: 'helmet', name: 'Galah', how: 'Climb Mundi Mundi out of Silverton', unlock: [{ type: 'achievement', ids: ['silverton-mundi'] }], color: '#e88a9a' },   // [australia]
  { id: 'helmet-condor', slot: 'helmet', name: 'Condor', how: 'Climb the Cuesta del Diablo', unlock: [{ type: 'achievement', ids: ['castillo-climb'] }], color: '#24262c' },   // [patagonia]
  { id: 'helmet-saffron', slot: 'helmet', name: 'Saffron', how: 'Climb from Taddert to the Tizi n’Tichka', unlock: [{ type: 'achievement', ids: ['tichka-climb'] }], color: '#f0a81e' },   // [morocco]
  { id: 'helmet-palma', slot: 'helmet', name: 'Palm green', how: 'Climb from the river to the Valle de Cocora', unlock: [{ type: 'achievement', ids: ['cocora-climb'] }], color: '#4f7f64' },   // [colombia 2]
  { id: 'helmet-neve', slot: 'helmet', name: 'June snow', how: 'Climb the Stelvio from Gomagoi', unlock: [{ type: 'achievement', ids: ['stelvio-climb'] }], color: '#e6eef5' },   // [iconic]
  { id: 'helmet-zeus', slot: 'helmet', name: 'Winged helmet', how: 'Ride to the palace of the gods on Mount Olympus', unlock: [{ type: 'achievement', ids: ['olympus-palace'] }], color: '#f0eadc', wings: true },   // [olympus treatment]
  // ---------- glasses ([home, 14 Dec] the aero visor's lens: the eyes are behind it)
  { id: 'glasses-dark', slot: 'glasses', name: 'Dark lens', how: 'Your first visor', unlock: [{ type: 'default' }], color: null },
  { id: 'glasses-none', slot: 'glasses', name: 'No glasses', how: 'Ride with your eyes showing', unlock: [{ type: 'free' }], color: null, bare: true },   // ([riders and fans, 1 Jan 2027] owner: "Visible face")
  { id: 'glasses-smoke', slot: 'glasses', name: 'Smoke', how: 'Free', unlock: [{ type: 'free' }], color: '#4a4d52' },
  { id: 'glasses-gold', slot: 'glasses', name: 'Gold mirror', how: 'Reach level 11', unlock: [{ type: 'level', level: 11 }], color: '#d9a62a' },
  { id: 'glasses-blue', slot: 'glasses', name: 'Blue mirror', how: 'Reach level 13', unlock: [{ type: 'level', level: 13 }], color: '#2a7fd9' },
  { id: 'glasses-red', slot: 'glasses', name: 'Fire mirror', how: 'Finish a tour', unlock: [{ type: 'tour', kind: 'finish' }], color: '#e0482a' },
  { id: 'glasses-green', slot: 'glasses', name: 'Green mirror', how: 'Reach level 42', unlock: [{ type: 'level', level: 42 }], color: '#2fae6a' },   // ([1.2.1])
  { id: 'glasses-rosa', slot: 'glasses', name: 'Alpenglow mirror', how: 'Climb the last ramp to the Tre Cime', unlock: [{ type: 'achievement', ids: ['trecime-rampa'] }], color: '#e88a9a' },   // [italy]
  { id: 'glasses-or', slot: 'glasses', name: 'Champagne mirror', how: 'Climb the Butte Montmartre', unlock: [{ type: 'achievement', ids: ['paris-montmartre'] }], color: '#e8c987' },   // [france]
  { id: 'glasses-sal', slot: 'glasses', name: 'Salt-flat mirror', how: 'Reach the salt monument at Uyuni', unlock: [{ type: 'achievement', ids: ['uyuni-monumento'] }], color: '#a9cdea' },   // [peru-bolivia]
  { id: 'glasses-ocaso', slot: 'glasses', name: 'Evening gold', how: 'Ride past the sights of Madrid', unlock: [{ type: 'achievement', ids: ['madrid-postales'] }], color: '#f2a44a' },   // [spain]
  { id: 'glasses-sakura', slot: 'glasses', name: 'Sakura', how: 'Ride past the sights of Tokyo', unlock: [{ type: 'achievement', ids: ['tokyo-meisho'] }], color: '#f0a2ba' },   // [japan]
  { id: 'glasses-dysi', slot: 'glasses', name: 'Aegean sunset', how: 'Ride past the villages of the caldera rim', unlock: [{ type: 'achievement', ids: ['santorini-rim'] }], color: '#ff9452' },   // [greece]
  { id: 'glasses-alpenglow', slot: 'glasses', name: 'Alpenglow', how: 'Ride from Lake Pukaki to Mount Cook Village', unlock: [{ type: 'achievement', ids: ['aoraki-valley', 'queenstown-lakes'] }], color: '#ff8fa8' },   // [new zealand]
  { id: 'glasses-midnight', slot: 'glasses', name: 'Midnight sun', how: 'Ride the eight named bends of Trollstigen', unlock: [{ type: 'achievement', ids: ['trollstigen-bends'] }], color: '#ff9a3c' },   // [norway]
  { id: 'glasses-firn', slot: 'glasses', name: 'Firn', how: 'Climb from Ferleiten to the Edelweiss-Spitze', unlock: [{ type: 'achievement', ids: ['glockner-summit'] }], color: '#8fd4ee' },   // [alps]
  { id: 'glasses-atlantic-sa', slot: 'glasses', name: 'West Coast glare', how: 'Climb Chapman’s Peak', unlock: [{ type: 'achievement', ids: ['chapmans-chappies'] }], color: '#f29a4a' },   // [south africa]
  { id: 'glasses-swell', slot: 'glasses', name: 'Storm light', how: 'Ride past the Twelve Apostles and Loch Ard Gorge', unlock: [{ type: 'achievement', ids: ['apostles-wrecks'] }], color: '#f2cf7a' },   // [australia]
  { id: 'glasses-hielo', slot: 'glasses', name: 'Ice field', how: 'Ride past the four lakes of Torres del Paine', unlock: [{ type: 'achievement', ids: ['paine-lakes'] }], color: '#7fd0e4' },   // [patagonia]
  { id: 'glasses-chergui', slot: 'glasses', name: 'Desert wind', how: 'Cross the hamada to the dunes', unlock: [{ type: 'achievement', ids: ['merzouga-hamada'] }], color: '#d98a3a' },   // [morocco]
  { id: 'glasses-canon', slot: 'glasses', name: 'Canyon light', how: 'Pass the viewpoints over the Chicamocha', unlock: [{ type: 'achievement', ids: ['chicamocha-miradores'] }], color: '#c8603a' },   // [colombia 2]
  { id: 'glasses-sunrise', slot: 'glasses', name: 'Sunrise', how: 'Finish at the summit of Haleakalā', unlock: [{ type: 'achievement', ids: ['haleakala-stage'] }], color: '#e8663a' },   // [iconic]
  // ---------- socks (a band above the shoe)
  { id: 'socks-none', slot: 'socks', name: 'No socks', how: 'Your first kit', unlock: [{ type: 'default' }], color: null },
  { id: 'socks-white', slot: 'socks', name: 'White', how: 'Free', unlock: [{ type: 'free' }], color: '#f0efe9' },
  { id: 'socks-black', slot: 'socks', name: 'Black', how: 'Free', unlock: [{ type: 'free' }], color: '#151618' },
  { id: 'socks-brumes', slot: 'socks', name: 'Brumes finisher', how: 'Finish the Grand Tour des Brumes', unlock: [{ type: 'tour', kind: 'finish', tour: 'grand-tour-brumes' }], color: '#7fa9c9' },
  { id: 'socks-fluo', slot: 'socks', name: 'Fluo', how: 'Reach level 7', unlock: [{ type: 'level', level: 7 }], color: '#d7ff1e' },
  { id: 'socks-orange', slot: 'socks', name: 'bikefree orange', how: 'Reach level 9', unlock: [{ type: 'level', level: 9 }], color: '#ff7a1a' },
  { id: 'socks-holly', slot: 'socks', name: 'Holly', how: 'Ride between 1 December and 6 January', unlock: [{ type: 'season', from: [12, 1], to: [1, 6] }], color: '#b3121f' },   // ([1.3.0] winter)
  { id: 'socks-red', slot: 'socks', name: 'Red', how: 'Reach level 27', unlock: [{ type: 'level', level: 27 }], color: '#c8202a' },   // ([1.2.1])
  { id: 'socks-terra', slot: 'socks', name: 'Terra di Siena', how: 'Finish the white roads into Siena', unlock: [{ type: 'achievement', ids: ['siena-stage'] }], color: '#b4552d' },   // [italy]
  { id: 'socks-tricolores', slot: 'socks', name: 'Bleu de France', how: 'Finish on the Champs-Élysées', unlock: [{ type: 'achievement', ids: ['paris-stage'] }], color: '#3a66c4' },   // [france]
  { id: 'socks-cochinilla', slot: 'socks', name: 'Cochineal', how: 'Finish under the terraces of Ollantaytambo', unlock: [{ type: 'achievement', ids: ['vallesagrado-stage'] }], color: '#b3204e' },   // [peru-bolivia]
  { id: 'socks-sidra', slot: 'socks', name: 'Cider green', how: 'Ride from La Vega to Viapará', unlock: [{ type: 'achievement', ids: ['angliru-viapara'] }], color: '#8f9a2f' },   // [spain]
  { id: 'socks-mikan', slot: 'socks', name: 'Mikan', how: 'Ride over the Kurushima Kaikyō bridges', unlock: [{ type: 'achievement', ids: ['shimanami-kurushima'] }], color: '#f08a24' },   // [japan]
  { id: 'socks-voukamvilia', slot: 'socks', name: 'Bougainvillea', how: 'Finish at Oia at sunset', unlock: [{ type: 'achievement', ids: ['santorini-stage'] }], color: '#d8468e' },   // [greece]
  { id: 'socks-wool', slot: 'socks', name: 'Wool', how: 'Sprint on the Crown Terrace', unlock: [{ type: 'achievement', ids: ['crownrange-sprint', 'queenstown-stage'] }], color: '#e8dcc0' },   // [new zealand]
  { id: 'socks-ragg', slot: 'socks', name: 'Ragg wool', how: 'Finish the Atlantic Road', unlock: [{ type: 'achievement', ids: ['atlantic-stage'] }], color: '#8a9098' },   // [norway]
  { id: 'socks-trachten', slot: 'socks', name: 'Sunday best', how: 'Finish at Ouchy', unlock: [{ type: 'achievement', ids: ['lavaux-stage'] }], color: '#f3efe4' },   // [alps]
  { id: 'socks-pinotage', slot: 'socks', name: 'Pinotage', how: 'Ride Hout Bay, Camps Bay, Clifton and Sea Point', unlock: [{ type: 'achievement', ids: ['chapmans-bays', 'franschhoek-stage'] }], color: '#6f1f38' },   // [south africa]
  { id: 'socks-snowpole', slot: 'socks', name: 'Snow pole', how: 'Climb from Fainter Creek to Falls Creek', unlock: [{ type: 'achievement', ids: ['falls-climb'] }], color: '#f07a2a' },   // [australia]
  { id: 'socks-notro', slot: 'socks', name: 'Firebush', how: 'Ride the Carretera Austral through the hairpins', unlock: [{ type: 'achievement', ids: ['castillo-austral'] }], color: '#e2482a' },   // [patagonia]
  { id: 'socks-menthe', slot: 'socks', name: 'Mint tea', how: 'Ride through Taddert and Imouzzer', unlock: [{ type: 'achievement', ids: ['tichka-villages'] }], color: '#4f9a5a' },   // [morocco]
  { id: 'socks-cardon', slot: 'socks', name: 'Cactus', how: 'Climb the wall of the Chicamocha', unlock: [{ type: 'achievement', ids: ['chicamocha-climb'] }], color: '#3f6f4a' },   // [colombia 2]
  // [new regions, 22 Dec 2026]
  { id: 'socks-ocotillo', slot: 'socks', name: 'Ocotillo', how: 'Climb Mount Lemmon to Windy Point', unlock: [{ type: 'achievement', ids: ['lemmon-windy'] }], color: '#d8502e' },
  { id: 'gloves-sontowers', slot: 'gloves', name: 'Limestone', how: 'Ride past Tràng An and Hoa Lư', unlock: [{ type: 'achievement', ids: ['ninhbinh-loop'] }], color: '#9a9a8e' },
  { id: 'glasses-lagoon', slot: 'glasses', name: 'Lăng Cô', how: 'Climb the Hải Vân pass', unlock: [{ type: 'achievement', ids: ['haivan-climb'] }], color: '#2f9ab0' },
  { id: 'socks-hmong', slot: 'socks', name: 'Indigo', how: 'Climb to Mã Pí Lèng', unlock: [{ type: 'achievement', ids: ['mapileng-climb'] }], color: '#2f3a7a' },
  { id: 'gloves-kimlien', slot: 'gloves', name: 'Lotus', how: 'Ride round West Lake', unlock: [{ type: 'achievement', ids: ['hanoi-loop'] }], color: '#e07a9a' },
  { id: 'gloves-lupin', slot: 'gloves', name: 'Lupin', how: 'Ride from Skógafoss to Vík', unlock: [{ type: 'achievement', ids: ['vik-road'] }], color: '#6a5ab0' },
  { id: 'socks-lopi', slot: 'socks', name: 'Lopapeysa', how: 'Climb the Dynjandisheiði', unlock: [{ type: 'achievement', ids: ['dynjandi-climb'] }], color: '#b8b0a0' },
  { id: 'glasses-berg', slot: 'glasses', name: 'Iceberg', how: 'Ride along the ice cap to the lagoon', unlock: [{ type: 'achievement', ids: ['jokulsarlon-road'] }], color: '#6fc0d8' },
  { id: 'gloves-reddust', slot: 'gloves', name: 'Red dust', how: 'Climb the Buffalo Circuit', unlock: [{ type: 'achievement', ids: ['hellsgate-climb'] }], color: '#b5522e' },
  { id: 'socks-kerio', slot: 'socks', name: 'Kerio', how: 'Climb out of the Kerio Valley', unlock: [{ type: 'achievement', ids: ['iten-climb'] }], color: '#e0a03a' },
  { id: 'glasses-thousandhills', slot: 'glasses', name: 'Thousand hills', how: 'Climb out of the valley past the golf course', unlock: [{ type: 'achievement', ids: ['kigali-climb'] }], color: '#3f9a5a' },
  { id: 'socks-fern', slot: 'socks', name: 'Sword fern', how: 'Ride through Weott, Founders Grove and the lantern grove', unlock: [{ type: 'achievement', ids: ['giants-road'] }], color: '#4f7a3a' },
  { id: 'gloves-calcadao', slot: 'gloves', name: 'Calçadão', how: 'Climb to the Vista Chinesa', unlock: [{ type: 'achievement', ids: ['rio-climb'] }], color: '#22242a' },
  { id: 'glasses-lamplight', slot: 'glasses', name: 'Lamplight', how: 'Climb the folded wall of the Serra', unlock: [{ type: 'achievement', ids: ['rastro-climb'] }], color: '#f0b040' },
  { id: 'glasses-zeus', slot: 'glasses', name: 'Lightning', how: 'Ride to the palace of the gods on Mount Olympus', unlock: [{ type: 'achievement', ids: ['olympus-palace'] }], color: '#ffc83a' },   // [olympus treatment]
  { id: 'socks-drystone', slot: 'socks', name: 'Drystone', how: 'Complete both timed climbs in Hardknott', unlock: [{ type: 'achievement', ids: ['hardknott-all-koms', 'buttertubs-climb'] }], color: '#a89f88' },
  { id: 'gloves-bracken', slot: 'gloves', name: 'Bracken', how: 'Climb the Hardknott', unlock: [{ type: 'achievement', ids: ['hardknott-climb'] }], color: '#a86a30' },
  { id: 'socks-tartan', slot: 'socks', name: 'Heather', how: 'Climb the Bealach na Bà', unlock: [{ type: 'achievement', ids: ['bealach-climb'] }], color: '#7a4a80' },
  { id: 'gloves-cabbie', slot: 'gloves', name: 'Black cab', how: 'Ride past every landmark in London', unlock: [{ type: 'achievement', ids: ['london-road'] }], color: '#1a1c1e' },
  { id: 'socks-pinar', slot: 'socks', name: 'Canary pine', how: 'Climb from Vilaflor to El Retamar', unlock: [{ type: 'achievement', ids: ['teide-pinar'] }], color: '#4f7a3f' },   // [new regions]
  { id: 'socks-zoco', slot: 'socks', name: 'Wine pit', how: 'Ride through La Geria and El Golfo on Lanzarote', unlock: [{ type: 'achievement', ids: ['timanfaya-vuelta'] }], color: '#5a2436' },   // [new regions]
  { id: 'socks-azalea', slot: 'socks', name: 'Rhododendron', how: 'Ride through Dayuling and Xiaofengkou to the Hehuan lodge', unlock: [{ type: 'achievement', ids: ['wuling-stops'] }], color: '#e07a9e' },   // [iconic]
  { id: 'socks-zeus', slot: 'socks', name: 'Zeus', how: 'Ride to the palace of the gods on Mount Olympus', unlock: [{ type: 'achievement', ids: ['olympus-palace'] }], color: '#e2ad38' },   // [olympus treatment]
  // ---------- [1.3.0] the bike's shape (models/bike: looks only, the same ride)
  { id: 'bike-road', slot: 'bike', name: 'Road', how: 'Your first bike', unlock: [{ type: 'default' }], shape: 'road' },
  { id: 'bike-aero', slot: 'bike', name: 'Aero', how: 'Reach level 14', unlock: [{ type: 'level', level: 14 }], shape: 'aero' },
  { id: 'bike-climb', slot: 'bike', name: 'Climbing', how: 'Complete every climb on a map', unlock: [{ type: 'achievement', ids: ['*-all-koms'] }], shape: 'climb' },
  { id: 'bike-steel', slot: 'bike', name: 'Steel classic', how: 'Reach level 24', unlock: [{ type: 'level', level: 24 }], shape: 'steel' },
  { id: 'bike-tt', slot: 'bike', name: 'Time trial', how: 'Win a race on hard', unlock: [{ type: 'race', place: 1, minField: 5, difficulty: 'hard' }], shape: 'tt' },
  { id: 'bike-track', slot: 'bike', name: 'Track pursuit', how: 'Ride 10 workouts in the velodrome', unlock: [{ type: 'achievement', ids: ['general-velo-sessions'] }], shape: 'tt' },   // [1.4.0]
  // ---------- [1.3.0] wheel depth
  { id: 'wheelset-mid', slot: 'wheelset', name: 'Standard 50', how: 'Your first wheels', unlock: [{ type: 'default' }], depth: 'mid' },
  { id: 'wheelset-shallow', slot: 'wheelset', name: 'Climbing 30', how: 'Reach level 16', unlock: [{ type: 'level', level: 16 }], depth: 'shallow' },
  { id: 'wheelset-deep', slot: 'wheelset', name: 'Deep 80', how: 'Reach level 26', unlock: [{ type: 'level', level: 26 }], depth: 'deep' },
  { id: 'wheelset-disc', slot: 'wheelset', name: 'Disc', how: 'Win a race on hard', unlock: [{ type: 'race', place: 1, minField: 5, difficulty: 'hard' }], depth: 'disc' },
  // ---------- [1.3.0] tyres' sidewalls
  { id: 'tyres-black', slot: 'tyres', name: 'Black', how: 'Your first tyres', unlock: [{ type: 'default' }], color: null },
  { id: 'tyres-tan', slot: 'tyres', name: 'Tan wall', how: 'Reach level 19', unlock: [{ type: 'level', level: 19 }], color: '#c79a5b' },
  { id: 'tyres-red', slot: 'tyres', name: 'Red wall', how: 'Set the top time on a sprint, or complete every sprint on a map', unlock: [{ type: 'segmentTop', kind: 'sprint' }, { type: 'achievement', ids: ['*-all-sprints'] }], color: '#c8202a' },
  { id: 'tyres-white', slot: 'tyres', name: 'White wall', how: 'Set the top time on a timed climb, or complete every climb on a map', unlock: [{ type: 'segmentTop', kind: 'climb' }, { type: 'achievement', ids: ['*-all-koms'] }], color: '#ecebe6' },
  { id: 'tyres-gravel', slot: 'tyres', name: 'Gravel', how: 'Ride both white-road sectors above Siena', unlock: [{ type: 'achievement', ids: ['siena-settori'] }], color: '#a67c4a' },   // [italy]
  { id: 'tyres-paves', slot: 'tyres', name: 'Cobble cream', how: 'Ride all five cobbled sectors to Roubaix', unlock: [{ type: 'achievement', ids: ['roubaix-secteurs'] }], color: '#d9cfae' },   // [france]
  { id: 'tyres-sal', slot: 'tyres', name: 'Salt white', how: 'Ride out and back across the Salar de Uyuni', unlock: [{ type: 'achievement', ids: ['uyuni-stage'] }], color: '#dfe6ea' },   // [peru-bolivia]
  { id: 'tyres-granate', slot: 'tyres', name: 'Garnet', how: 'Ride four laps of the Madrid circuit', unlock: [{ type: 'achievement', ids: ['madrid-stage'] }], color: '#7a1f2e' },   // [spain]
  { id: 'tyres-ai', slot: 'tyres', name: 'Indigo', how: 'Ride four laps of the Tokyo circuit', unlock: [{ type: 'achievement', ids: ['tokyo-stage'] }], color: '#2b3f7a' },   // [japan]
  { id: 'tyres-lava', slot: 'tyres', name: 'Lava', how: 'Climb the caldera wall from Athinios', unlock: [{ type: 'achievement', ids: ['santorini-caldera'] }], color: '#8f3a2a' },   // [greece]
  { id: 'tyres-schist', slot: 'tyres', name: 'Schist', how: 'Climb the Zig Zag', unlock: [{ type: 'achievement', ids: ['crownrange-zigzag'] }], color: '#8a7f70' },   // [new zealand]
  { id: 'tyres-gneiss', slot: 'tyres', name: 'Gneiss', how: 'Climb Trollstigen', unlock: [{ type: 'achievement', ids: ['trollstigen-ladder'] }], color: '#85888a' },   // [norway]
  { id: 'tyres-kehre', slot: 'tyres', name: 'Fourteen bends', how: 'Ride all fourteen bends of the Grossglockner road', unlock: [{ type: 'achievement', ids: ['glockner-bends'] }], color: '#c8102e' },   // [alps]
  { id: 'tyres-bain', slot: 'tyres', name: 'Bain’s road', how: 'Ride past Teeberg and Ou Tol on the Swartberg Pass', unlock: [{ type: 'achievement', ids: ['swartberg-pass'] }], color: '#a8623f' },   // [south africa]
  { id: 'tyres-coathanger', slot: 'tyres', name: 'Bridge grey', how: 'Cross the Sydney Harbour Bridge both ways', unlock: [{ type: 'achievement', ids: ['sydney-coathanger'] }], color: '#7f8c94' },   // [australia]
  { id: 'tyres-turba', slot: 'tyres', name: 'Peat', how: 'Climb the Alto Nordenskjöld in Torres del Paine', unlock: [{ type: 'achievement', ids: ['paine-alto', 'ushuaia-last'] }], color: '#8a4a2a' },   // [patagonia]
  { id: 'tyres-pise', slot: 'tyres', name: 'Red earth walls', how: 'Pass the six gates of Marrakech', unlock: [{ type: 'achievement', ids: ['marrakech-gates'] }], color: '#b4583c' },   // [morocco]
  { id: 'tyres-muralla', slot: 'tyres', name: 'Old walls', how: 'Ride round the walls of Cartagena', unlock: [{ type: 'achievement', ids: ['cartagena-murallas'] }], color: '#a8674a' },   // [colombia 2]
  { id: 'tyres-kerb', slot: 'tyres', name: 'Painted kerb', how: 'Ride every famous corner of the Mountain Road', unlock: [{ type: 'achievement', ids: ['snaefell-corners'] }], color: '#c8322a' },   // [iconic]
  { id: 'tyres-zeus', slot: 'tyres', name: 'Zeus', how: 'Ride to the palace of the gods on Mount Olympus', unlock: [{ type: 'achievement', ids: ['olympus-palace'] }], color: '#d9a63a' },   // [olympus treatment]
  // ---------- [1.3.0] bar tape
  { id: 'tape-black', slot: 'tape', name: 'Black', how: 'Your first tape', unlock: [{ type: 'default' }], color: null },
  { id: 'tape-white', slot: 'tape', name: 'White', how: 'Free', unlock: [{ type: 'free' }], color: '#efeee9' },
  { id: 'tape-red', slot: 'tape', name: 'Red', how: 'Reach level 14', unlock: [{ type: 'level', level: 14 }], color: '#c8202a' },
  { id: 'tape-blue', slot: 'tape', name: 'Blue', how: 'Reach level 18', unlock: [{ type: 'level', level: 18 }], color: '#1f5fbf' },
  { id: 'tape-orange', slot: 'tape', name: 'bikefree orange', how: 'Reach level 23', unlock: [{ type: 'level', level: 23 }], color: '#ff7a1a' },
  { id: 'tape-green', slot: 'tape', name: 'Green', how: 'Reach level 28', unlock: [{ type: 'level', level: 28 }], color: '#2f8f4f' },
  { id: 'tape-gold', slot: 'tape', name: 'Gold', how: 'Reach level 33', unlock: [{ type: 'level', level: 33 }], color: '#d4a72c' },
  { id: 'tape-twotone', slot: 'tape', name: 'Two-tone', how: 'Win a tour', unlock: [{ type: 'tour', kind: 'win' }], color: '#f4f4f0', b: '#1f2a44', pattern: 'twotone' },
  { id: 'tape-camo', slot: 'tape', name: 'Camo', how: 'Ride 1,000 km in all', unlock: [{ type: 'achievement', ids: ['general-km-1000'] }], color: '#4a5232', b: '#8a7f5a', pattern: 'camo' },
  { id: 'tape-cuoio', slot: 'tape', name: 'Stitched leather', how: 'Climb the Ghisallo from Bellagio', unlock: [{ type: 'achievement', ids: ['ghisallo-ghisallo'] }], color: '#8a5a34' },   // [italy]
  { id: 'tape-tricolore', slot: 'tape', name: 'Tricolore', how: 'Ride Siena, the Ghisallo and the Tre Cime', unlock: [{ type: 'achievement', ids: ['general-region-it'] }], color: '#009246', b: '#ce2b37', pattern: 'twotone' },
  { id: 'tape-cocarde', slot: 'tape', name: 'Bleu, blanc, rouge', how: 'Ride all four French routes', unlock: [{ type: 'achievement', ids: ['general-region-fr'] }], color: '#2a4fa0', b: '#d2323f', pattern: 'twotone' },   // [france]
  { id: 'tape-awana', slot: 'tape', name: 'Woven', how: 'Ride all four routes in Peru and Bolivia', unlock: [{ type: 'achievement', ids: ['general-region-an'] }], color: '#b3204e', b: '#e8a21f', pattern: 'twotone' },   // [peru-bolivia]
  { id: 'tape-rojigualda', slot: 'tape', name: 'Red and gold', how: 'Ride all three routes in Spain', unlock: [{ type: 'achievement', ids: ['general-region-es'] }], color: '#b8202c', b: '#f0b81e', pattern: 'twotone' },   // [spain]
  { id: 'tape-kohaku', slot: 'tape', name: 'Kōhaku', how: 'Ride all four routes in Japan', unlock: [{ type: 'achievement', ids: ['general-region-jp'] }], color: '#f4f1ea', b: '#c0282e', pattern: 'twotone' },   // [japan]
  { id: 'tape-keramos', slot: 'tape', name: 'Terracotta', how: 'Ride all four routes in Greece', unlock: [{ type: 'achievement', ids: ['general-region-gr'] }], color: '#b5653f', b: '#231c1a', pattern: 'twotone' },   // [greece]
  { id: 'tape-poplar', slot: 'tape', name: 'Poplar gold', how: 'Ride all three routes in New Zealand', unlock: [{ type: 'achievement', ids: ['general-region-nz'] }], color: '#e0aa34', b: '#1a1c1e', pattern: 'twotone' },   // [new zealand]
  { id: 'tape-flagg', slot: 'tape', name: 'Red, white and blue', how: 'Ride all four routes in Norway', unlock: [{ type: 'achievement', ids: ['general-region-no'] }], color: '#ba0c2f', b: '#00205b', pattern: 'twotone' },   // [norway]
  { id: 'tape-fahne', slot: 'tape', name: 'Red and white', how: 'Ride all four routes in Switzerland and Austria', unlock: [{ type: 'achievement', ids: ['general-region-al'] }], color: '#d8232a', b: '#f7f6f1', pattern: 'twotone' },   // [alps]
  { id: 'tape-protea', slot: 'tape', name: 'Protea', how: 'Ride all three routes in South Africa', unlock: [{ type: 'achievement', ids: ['general-region-za'] }], color: '#e8899f', b: '#234a39', pattern: 'twotone' },   // [south africa]
  { id: 'tape-wattle', slot: 'tape', name: 'Green and gold', how: 'Ride all four routes in Australia', unlock: [{ type: 'achievement', ids: ['general-region-au'] }], color: '#f6c428', b: '#1f5a3e', pattern: 'twotone' },   // [australia]
  { id: 'tape-findelmundo', slot: 'tape', name: 'Sky and snow', how: 'Ride all three routes in Patagonia', unlock: [{ type: 'achievement', ids: ['general-region-pt'] }], color: '#6fb0dc', b: '#f6f4ec', pattern: 'twotone' },   // [patagonia]
  { id: 'tape-zellige', slot: 'tape', name: 'Blue and saffron', how: 'Ride all four routes in Morocco', unlock: [{ type: 'achievement', ids: ['general-region-ma'] }], color: '#2456a8', b: '#eaa62c', pattern: 'twotone' },   // [morocco]
  { id: 'tape-palma', slot: 'tape', name: 'Mist and palm', how: 'Ride Cocora, Chicamocha, Letras and Cartagena', unlock: [{ type: 'achievement', ids: ['general-region-condores'] }], color: '#cfddd0', b: '#3f6b52', pattern: 'twotone' },   // [colombia 2]
  { id: 'tape-classics', slot: 'tape', name: 'Navy and orange', how: 'Ride the Stelvio, Haleakalā, Wuling Pass and Snaefell Mountain', unlock: [{ type: 'achievement', ids: ['general-region-wc'] }], color: '#1f2f4a', b: '#e8862c', pattern: 'twotone' },   // [iconic]
  { id: 'tape-zeus', slot: 'tape', name: 'Zeus', how: 'Ride to the palace of the gods on Mount Olympus', unlock: [{ type: 'achievement', ids: ['olympus-palace'] }], color: '#1c3170', b: '#e2ad38', pattern: 'twotone' },   // [olympus treatment]
  // ---------- [1.3.0] gloves
  { id: 'gloves-kit', slot: 'gloves', name: 'Black', how: 'Your first gloves', unlock: [{ type: 'default' }], color: null },
  { id: 'gloves-white', slot: 'gloves', name: 'White', how: 'Free', unlock: [{ type: 'free' }], color: '#efeee9' },
  { id: 'gloves-winter', slot: 'gloves', name: 'Winter', how: 'Ride between 1 December and 6 January', unlock: [{ type: 'season', from: [12, 1], to: [1, 6] }], color: '#7a1f1f' },
  { id: 'gloves-cuoio', slot: 'gloves', name: 'Crochet and leather', how: 'Ride through Bellagio on Lake Como', unlock: [{ type: 'achievement', ids: ['ghisallo-bellagio', 'cipressapoggio-stage'] }], color: '#b98a58' },   // [italy]
  { id: 'gloves-paves', slot: 'gloves', name: 'Cobble grey', how: 'Finish in the Roubaix velodrome', unlock: [{ type: 'achievement', ids: ['roubaix-stage'] }], color: '#8a8d92' },   // [france]
  { id: 'gloves-alpaca', slot: 'gloves', name: 'Alpaca', how: 'Reach the gate of Machu Picchu', unlock: [{ type: 'achievement', ids: ['machupicchu-stage'] }], color: '#a9825c' },   // [peru-bolivia]
  { id: 'gloves-cabres', slot: 'gloves', name: 'Les Cabres', how: 'Climb the Cueña les Cabres', unlock: [{ type: 'achievement', ids: ['angliru-cabres'] }], color: '#b5371f' },   // [spain]
  { id: 'gloves-akebono', slot: 'gloves', name: 'First light', how: 'Climb the upper half of Mount Fuji', unlock: [{ type: 'achievement', ids: ['fuji-jukaidai'] }], color: '#f0a27c' },   // [japan]
  { id: 'gloves-chioni', slot: 'gloves', name: 'Snow line', how: 'Climb Mount Olympus from Litochoro', unlock: [{ type: 'achievement', ids: ['olympus-anavasi'] }], color: '#dfe9f4' },   // [greece]
  { id: 'gloves-kea', slot: 'gloves', name: 'Kea', how: 'Climb from the rainforest to Homer Tunnel', unlock: [{ type: 'achievement', ids: ['milford-homer'] }], color: '#7a8f3a' },   // [new zealand]
  { id: 'gloves-mitten', slot: 'gloves', name: 'Wool mittens', how: 'Ride the fishing villages of Lofoten', unlock: [{ type: 'achievement', ids: ['lofoten-villages'] }], color: '#b8483a' },   // [norway]
  { id: 'gloves-enzian', slot: 'gloves', name: 'Gentian', how: 'Ride the lakeside towns from Chillon to Cully', unlock: [{ type: 'achievement', ids: ['lavaux-towns'] }], color: '#2a4fb0' },   // [alps]
  { id: 'gloves-pikkewyn', slot: 'gloves', name: 'Penguin', how: 'Ride past Boulders to the reserve at Cape Point', unlock: [{ type: 'achievement', ids: ['capepoint-reserve'] }], color: '#2a2d32' },   // [south africa]
  { id: 'gloves-cockatoo', slot: 'gloves', name: 'Cockatoo', how: 'Ride through Bogong and Howmans Gap', unlock: [{ type: 'achievement', ids: ['falls-valley'] }], color: '#f6f2e4' },   // [australia]
  { id: 'gloves-guanaco', slot: 'gloves', name: 'Guanaco', how: 'Complete both sprints in Torres del Paine', unlock: [{ type: 'achievement', ids: ['paine-all-sprints', 'ushuaia-channel'] }], color: '#b8793f' },   // [patagonia]
  { id: 'gloves-babouche', slot: 'gloves', name: 'Yellow slippers', how: 'Finish at Merzouga', unlock: [{ type: 'achievement', ids: ['merzouga-stage'] }], color: '#f2c84a' },   // [morocco]
  { id: 'gloves-cardonal', slot: 'gloves', name: 'Cardón', how: 'Climb out of Masca', unlock: [{ type: 'achievement', ids: ['masca-climb'] }], color: '#6a8a4c' },   // [new regions]
  { id: 'gloves-lulo', slot: 'gloves', name: 'Lulo juice', how: 'Climb the Alto de Patios from Calle 85', unlock: [{ type: 'achievement', ids: ['patios-climb'] }], color: '#8fae3a' },   // [new regions]
  { id: 'gloves-paramo', slot: 'gloves', name: 'Cold hands', how: 'Climb from Delgaditas to the Alto de Letras', unlock: [{ type: 'achievement', ids: ['letras-climb'] }], color: '#8fac9c' },   // [colombia 2]
  { id: 'gloves-straw', slot: 'gloves', name: 'Straw bale', how: 'Finish in Douglas', unlock: [{ type: 'achievement', ids: ['snaefell-stage'] }], color: '#d0b060' },   // [iconic]
  { id: 'gloves-zeus', slot: 'gloves', name: 'Zeus', how: 'Ride to the palace of the gods on Mount Olympus', unlock: [{ type: 'achievement', ids: ['olympus-palace'] }], color: '#e2ad38' },   // [olympus treatment]
  // ---------- [1.3.1] emotes (not worn: unlocked to play — js/app/emotes-ui.js, keys 1–7; js/world/rider.js EMOTES)
  { id: 'emote-arms-up', slot: 'emote', name: 'Arms up', how: 'Your first salute', unlock: [{ type: 'default' }], emote: 'armsUp', icon: '🙌' },
  { id: 'emote-wave', slot: 'emote', name: 'Wave', how: 'Free', unlock: [{ type: 'free' }], emote: 'wave', icon: '👋' },
  { id: 'emote-fist-pump', slot: 'emote', name: 'Fist pump', how: 'Win a race', unlock: [{ type: 'race', place: 1, minField: 2 }], emote: 'fistPump', icon: '✊' },
  { id: 'emote-point-sky', slot: 'emote', name: 'Point to the sky', how: 'Reach the top of the Pic on the Côte des Brumes', unlock: [{ type: 'achievement', ids: ['lv-pic-summit', 'lv-pic'] }], emote: 'pointSky', icon: '☝️' },
  { id: 'emote-zip', slot: 'emote', name: 'Zip the jersey', how: 'Reach level 18', unlock: [{ type: 'level', level: 18 }], emote: 'zip', icon: '🤐' },
  { id: 'emote-crossed-arms', slot: 'emote', name: 'Crossed arms', how: 'Win a tour', unlock: [{ type: 'tour', kind: 'win' }], emote: 'crossedArms', icon: '😎' },
  { id: 'emote-bow', slot: 'emote', name: 'Bow', how: 'Win the Grand Tour des Brumes', unlock: [{ type: 'tour', kind: 'win', tour: 'grand-tour-brumes' }], emote: 'bow', icon: '🙇' },
  { id: 'emote-bacio', slot: 'emote', name: 'Bacio', how: 'Finish the Corsa delle Quattro Terre', unlock: [{ type: 'tour', kind: 'finish', tour: 'corsa-quattro-terre' }], emote: 'bacio', icon: '🤌' },   // [italy] (a kiss thrown to the crowd)
  { id: 'emote-sante', slot: 'emote', name: 'Santé', how: 'Finish the Tour des Légendes', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-legendes' }], emote: 'sante', icon: '🥂' },   // [france] (a toast to the crowd)
  { id: 'emote-inti', slot: 'emote', name: 'Inti', how: 'Finish the Vuelta al Altiplano', unlock: [{ type: 'tour', kind: 'finish', tour: 'vuelta-altiplano' }], emote: 'inti', icon: '☀️' },   // [peru-bolivia] (a greeting to the sun)
  { id: 'emote-ole', slot: 'emote', name: '¡Olé!', how: 'Finish the Vuelta de los Cuatro Vientos', unlock: [{ type: 'tour', kind: 'finish', tour: 'vuelta-cuatro-vientos' }], emote: 'ole', icon: '💃' },   // [spain]
  { id: 'emote-taiko', slot: 'emote', name: 'Taiko', how: 'Finish the Kaze Tour', unlock: [{ type: 'tour', kind: 'finish', tour: 'kaze-tour' }], emote: 'taiko', icon: '🥁' },   // [japan]
  { id: 'emote-syrtaki', slot: 'emote', name: 'Syrtaki', how: 'Finish the Tour of the Gods', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-of-the-gods' }], emote: 'syrtaki', icon: '🕺' },   // [greece]
  { id: 'emote-whistle', slot: 'emote', name: 'Sheepdog whistle', how: 'Finish the Tour of the Long White Cloud', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-long-white-cloud' }], emote: 'whistle', icon: '🐑' },   // [new zealand]
  { id: 'emote-poling', slot: 'emote', name: 'Double poling', how: 'Finish the Tour of the Fjords', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-of-the-fjords' }], emote: 'poling', icon: '🎿' },   // [norway]
  { id: 'emote-jodel', slot: 'emote', name: 'Yodel', how: 'Finish the Tour of the High Passes', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-high-passes' }], emote: 'jodel', icon: '🏔️' },   // [alps]
  { id: 'emote-penguin', slot: 'emote', name: 'Penguin', how: 'Finish the Cape Tour', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-cape' }], emote: 'penguin', icon: '🐧' },   // [south africa]
  { id: 'emote-roo', slot: 'emote', name: 'Kangaroo', how: 'Finish the Southern Cross Tour', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-southern-cross' }], emote: 'roo', icon: '🦘' },   // [australia]
  { id: 'emote-the', slot: 'emote', name: 'Mint tea', how: 'Finish the Tour de l’Atlas', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-atlas' }], emote: 'the', icon: '🫖' },   // [morocco]
  { id: 'emote-view', slot: 'emote', name: 'The view', how: 'Finish the Tour of the World Classics', unlock: [{ type: 'tour', kind: 'finish', tour: 'tour-world-classics' }], emote: 'view', icon: '🔭' },   // [iconic]
  { id: 'emote-thunder', slot: 'emote', name: 'Thunderbolt', how: 'Ride to the palace of the gods on Mount Olympus', unlock: [{ type: 'achievement', ids: ['olympus-palace'] }], emote: 'thunder', icon: '⚡' },   // [olympus treatment]
  // ---------- skin tones ([rider body, 13 Dec] owner: "skin tone"; all free to choose)
  { id: 'skin-1', slot: 'skin', name: 'Light', how: 'Free', unlock: [{ type: 'free' }], color: '#f1cfb3' },
  { id: 'skin-2', slot: 'skin', name: 'Fair', how: 'Free', unlock: [{ type: 'free' }], color: '#e5b893' },
  { id: 'skin-3', slot: 'skin', name: 'Medium', how: 'Free', unlock: [{ type: 'default' }], color: '#d6a07c' },
  { id: 'skin-4', slot: 'skin', name: 'Olive', how: 'Free', unlock: [{ type: 'free' }], color: '#b98260' },
  { id: 'skin-5', slot: 'skin', name: 'Brown', how: 'Free', unlock: [{ type: 'free' }], color: '#8d5a3c' },
  { id: 'skin-6', slot: 'skin', name: 'Deep', how: 'Free', unlock: [{ type: 'free' }], color: '#5e3a26' },
];

export const KIT_BY_ID = Object.fromEntries(KIT_ITEMS.map((i) => [i.id, i]));
/** [1.3.1] the emotes, in their keys' order (1–7). */
export const EMOTE_ITEMS = KIT_ITEMS.filter((i) => i.slot === 'emote');
export const DEFAULT_KIT = { jersey: 'jersey-bikefree', shorts: 'shorts-black', frame: 'frame-bikefree', wheels: 'wheels-black', helmet: 'helmet-kit', glasses: 'glasses-dark', socks: 'socks-none', skin: 'skin-3',
  bike: 'bike-road', wheelset: 'wheelset-mid', tyres: 'tyres-black', tape: 'tape-black', gloves: 'gloves-kit' };
/** Items to earn (not the defaults, not the free skin tones). */
export const EARNABLE = KIT_ITEMS.filter((i) => !i.unlock.some((r) => r.type === 'default' || r.type === 'free'));

export const ruleMatches = (pat, id) => (pat.startsWith('*') ? id.endsWith(pat.slice(1)) : id === pat);

/**
 * The facts a rider's unlocks come from: { level, achievements: Set of unlocked ids, segmentTop: { climb, sprint },
 * races: [{ place, field }] }. awards: saved XP awards ([{ items: [{ kind, label }] }]); achievements: the data layer's
 * records ([{ achievementId, unlockedAt }]). (Read from the award lines: a ride saved before this counts too.)
 */
export function kitFacts({ level = 1, achievements = [], awards = [] } = {}) {
  const f = { level, achievements: new Set(achievements.filter((a) => a.unlockedAt).map((a) => a.achievementId)), segmentTop: { climb: false, sprint: false }, races: [], tours: [], rideDates: [] };
  for (const a of awards) if (a.rideId != null && a.at) f.rideDates.push(a.at);   // ([1.3.0] the saved rides' dates: the winter kit)
  for (const a of awards) for (const i of a.items || []) {
    if (i.kind === 'segment' && /top time/.test(i.label)) f.segmentTop[/^KOM/.test(i.label) ? 'climb' : 'sprint'] = true;
    if (i.kind === 'race') { const m = /(\d+)\D+of (\d+)/.exec(i.label); if (i.race) f.races.push({ place: i.race.place, field: i.race.field, difficulty: i.race.difficulty || 'medium' }); else if (m) f.races.push({ place: +m[1], field: +m[2] }); }
    if (i.kind === 'tour' && i.tour) f.tours.push(i.tour);   // ([home, 14 Dec] a tour's end)
  }
  return f;
}

/** [1.3.0] Is a time (ms) between two [month, day]s (inclusive, any year; a window may cross the new year)? */
export function inSeason(t, from, to) {
  const d = new Date(t), md = (d.getMonth() + 1) * 100 + d.getDate(), a = from[0] * 100 + from[1], b = to[0] * 100 + to[1];
  return a <= b ? md >= a && md <= b : md >= a || md <= b;
}

/** Does one rule hold for these facts? */
function ruleHolds(r, f) {
  switch (r.type) {
    case 'default': case 'free': return true;
    case 'level': return f.level >= r.level;
    case 'achievement': return r.ids.some((p) => [...f.achievements].some((id) => ruleMatches(p, id)));
    case 'segmentTop': return !!f.segmentTop?.[r.kind];
    case 'race': return (f.races || []).some((x) => x.place <= r.place && x.field >= (r.minField || 1) && (!r.difficulty || x.difficulty === r.difficulty));
    case 'season': return (f.rideDates || []).some((t) => inSeason(t, r.from, r.to));
    case 'tour':
      if (r.kind === 'winAll') return r.tours.every((id) => (f.tours || []).some((t) => t.id === id && t.gcPlace === 1));   // ([brumes tours] each of them won)
      return (f.tours || []).some((t) => (r.kind === 'finish' ? !r.tour || t.id === r.tour : r.kind === 'jersey' ? (t.jerseys || []).includes(r.jersey)
      : r.kind === 'win' ? t.gcPlace === 1 && (!r.tour || (r.tour === 'custom' ? t.custom : t.id === r.tour)) : false));   // ([1.3.0] no tour: any
    default: return false;
  }
}

/** The set of item ids these facts have earned. */
export function unlockedKit(f) {
  return new Set(KIT_ITEMS.filter((i) => i.unlock.some((r) => ruleHolds(r, f))).map((i) => i.id));
}

/** The chosen ids ({ jersey, shorts, frame, wheels }), each kept only if earned (else the default) — the choice cleaned. */
export function cleanChoice(choice = {}, unlocked = null) {
  const out = {};
  for (const slot of KIT_SLOTS) {
    const id = choice?.[slot], it = KIT_BY_ID[id];
    out[slot] = it && it.slot === slot && (!unlocked || unlocked.has(id)) ? id : DEFAULT_KIT[slot];
  }
  return out;
}

/** The colours for js/world/rider.js setKit from a cleaned choice. */
export function resolveKit(choice) {
  const c = cleanChoice(choice), J = KIT_BY_ID[c.jersey], F = KIT_BY_ID[c.frame];
  const T = KIT_BY_ID[c.tape];
  const S = KIT_BY_ID[c.shorts], W = KIT_BY_ID[c.wheels], H = KIT_BY_ID[c.helmet], storm = S.bolts || W.sparks || H?.wings || H?.woolly || J.hood ? { storm: { shorts: !!S.bolts, sparks: !!W.sparks, wings: !!H?.wings, ...(H?.woolly ? { hat: H.color } : {}), ...(J.hood ? { hood: J.a } : {}) } } : {}, long = J.long || S.long ? { long: { arms: J.long ? J.a : null, legs: S.long ? S.color : null } } : {};   // ([olympus treatment] what is more than paint: js/world/rider-storm.js)
  return { ...storm, ...long, jersey: { a: J.a, b: J.b, p: J.p || J.a, q: J.q || J.b, pattern: J.pattern || 'plain', ...(J.logo ? { logo: J.logo } : {}) }, shorts: KIT_BY_ID[c.shorts].color, frame: { a: F.a, b: F.b, design: F.design || 'plain' }, wheels: KIT_BY_ID[c.wheels].color, skin: KIT_BY_ID[c.skin].color,
    helmet: KIT_BY_ID[c.helmet]?.color ?? null, glasses: KIT_BY_ID[c.glasses]?.color ?? null, bare: !!KIT_BY_ID[c.glasses]?.bare, socks: KIT_BY_ID[c.socks]?.color ?? null,
    // ([1.3.0] the bike's shape and wheelset (js/world/rider.js: its variants), the tyres' walls, the tape, the gloves)
    bike: KIT_BY_ID[c.bike]?.shape || 'road', wheelset: KIT_BY_ID[c.wheelset]?.depth || 'mid', tyres: KIT_BY_ID[c.tyres]?.color ?? null,
    tape: T?.color ? { a: T.color, b: T.b || T.color, pattern: T.pattern || 'plain' } : null, gloves: KIT_BY_ID[c.gloves]?.color ?? null };
}

/** A random outfit for a bot: any items (locked ones too). rand: () → [0, 1). */
export function botKit(rand = Math.random) {
  const pick = (slot) => { const l = KIT_ITEMS.filter((i) => i.slot === slot); return l[Math.floor(rand() * l.length)].id; };
  return resolveKit({ jersey: pick('jersey'), shorts: rand() < .7 ? 'shorts-black' : pick('shorts'), frame: pick('frame'), wheels: pick('wheels'), skin: pick('skin'),
    helmet: rand() < .4 ? 'helmet-kit' : pick('helmet'), glasses: rand() < .5 ? 'glasses-dark' : pick('glasses'), socks: rand() < .3 ? 'socks-none' : pick('socks'),
    // ([1.3.0] most on the road bike and its wheels: a variant is a mesh more to draw)
    bike: rand() < .7 ? 'bike-road' : pick('bike'), wheelset: rand() < .7 ? 'wheelset-mid' : pick('wheelset'), tyres: rand() < .75 ? 'tyres-black' : pick('tyres'),
    tape: rand() < .5 ? 'tape-black' : pick('tape'), gloves: rand() < .6 ? 'gloves-kit' : pick('gloves') });   // ([home, 14 Dec] bots get helmets and socks too)
}

/** Items newly earned: in `after` and not in `before` (for the summary's card). */
export function newlyUnlocked(before, after) {
  return EARNABLE.filter((i) => after.has(i.id) && !before.has(i.id));
}
