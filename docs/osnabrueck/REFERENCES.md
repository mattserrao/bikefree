# Osnabrück: reference sources

Every model must cite at least one source here (photo, measured drawing or a description with dimensions). No source means no model.

## Lake and Heger Holz (package A)

- **Route woods, the lake loop and Heger Holz (0–4200 m)** (js/world/toolbox/vegetation/route-woods.js, routes/scenes/osnabrueck-woods.json)
  - Description: where trees stand comes from OSM land use (natural=wood, landuse=forest, natural=scrub dense; leisure=park lighter; never on landuse=meadow / grass, the playground, the minigolf, the grill place, gardens and fields; natural=tree_row as rows). Heger Holz is OSM way 386725270 (landuse=forest, "Heger Holz"); the route is in wood on both sides from ~2700 to ~3190 m, on the right to ~3460 m, then meadows (ways 379485844, 379485834, 379485854) and fields from ~3680 m. Species: oak, beech, ash / lime and, at the water, alder and willow, as the owner rode it (the woods' polygons are tagged leaf_type=broadleaved).
  - Paths: OSM Karl-Kühling-Weg / Im Kuckuck and the tracks (ways 7760002, 7757560, 24725454, 290729003, 7760057, 7758928, 7758938, 7757821, 7759245, 7760965): highway=path / track, surface=compacted / fine_gravel (woodchips 1050–1300 m), lit=no, no width mapped; the café's footway (way 7759199) lit=yes. Width ~3 m from the owner.
  - Sources:
    - https://www.openstreetmap.org/way/386725270
    - https://www.openstreetmap.org/way/7760002
    - https://en.wikipedia.org/wiki/Rubbenbruchsee
- **Eversburg Landwehr** (os_lake_landwehr, ~2384 m)
  - Description: a medieval Landwehr: a ditch with an earth bank behind it ("as a rule, the ramparts were made from the excavation of the ditches"), once planted as a thick hedge. Here the mapped Landwehrgraben (OSM way 836948326, "Landwehrgraben/ Birke") runs 207 m north from the lake path, and the city's information board "Historische Landwehr Eversburg" stands at the path (OSM node 1677384059). No published section of this bank was found: its ~1.4 m height and ~6 m foot are estimates of a worn bank. No photo found.
  - Sources:
    - https://en.wikipedia.org/wiki/Landwehr_(border)
    - https://www.openstreetmap.org/way/836948326
    - https://www.openstreetmap.org/node/1677384059
- **Minigolfanlage Rubbenbruchsee** (os_lake_minigolf, ~2447 m, 33 m off)
  - Description: a "Miniaturgolf-, Minigolf- und Pit-Pat-Anlage" with a clubhouse, directly on the lake (OSM way 180709647). Modelled as 18 lanes of the concrete Minigolf (Bongni) system: "Die 18 Bahnen sind je 12 m lang und 1,25 m breit", concrete pistes with flat-iron or tube edges. The real layout (and its Miniaturgolf / Pit-Pat lanes) was not found in a photo, so the lanes are laid out in plain rows inside the mapped area.
  - Sources:
    - https://www.openstreetmap.org/way/180709647
    - https://minigolf-osnabrueck.de/
    - https://erleben.osnabrueck.de/en/experience-city/worth-seeing/p_100029977
    - https://de.wikipedia.org/wiki/Minigolf
- **Not built (no source found):** the Skulpturenlandschaft pieces "Optischer Verkehr" (OSM node 303810977), "Deutschland ihr Anteil" (node 303810990) and the Trimm-dich-Pfad (node 303810981). Searches of the Kunsthalle Osnabrück's public-art collection (https://sammlung.kunsthalle.osnabrueck.de/en/information) and the web found no photo or description. The Reiterverein Osnabrück's stables (OSM ways 156259209, 156259207, 156259201, ~3500–3600 m, 130–190 m off) are drawn by the city's building kit from their OSM footprints; their riding arena (leisure=pitch, sport=equestrian, way 156259213) is at ~4257 m, outside this package, and no photo was found, so no hero was added.

## Fields, Westerberg and the university (package B)

Built in `js/world/toolbox/landmarks/osnabrueck/west.js` and the kit `tools/blender/osnabrueck/west.py`; the map's features come from `tools/osnabrueck/west_osm.py` (© OpenStreetMap contributors).

- **Fields** (4200–6450 m): the OSM farmland, meadows and the open Westerberg's mapped grass (`landuse=farmland|meadow|grass`), in mid-October crops by the owner's decision of 3 Dec 2026 (stubble, ploughed earth, maize stubble, winter wheat just up, pasture). Hedgerows on the field edges away from the path, the OSM hedges (`barrier=hedge`) and tree rows (`natural=tree_row`).
  - No photo of these particular fields was found; the crops are the owner's choice, the outlines the map's.
- **Kleingärten** (KGV West, KGV Natruper Tor; `landuse=allotments`): the plots' form follows the Bundeskleingartengesetz, which allows an arbour of at most 24 m² (§ 3): https://www.gesetze-im-internet.de/bkleingg/__3.html
  - No photo of these plots was found. The plot grid is an assumption (about 14 × 20 m).
- **Weltacker Osnabrück** (OSM way 223409313, 2000 m²): the beds, the wood-chip yard, the green construction trailer, the boards and the gate.
  - https://www.2000m2.eu/fields/osnabrueck/
  - Photo: https://www.2000m2.eu/wp-content/uploads/WeltackerOsnabrueck-1024x768.jpg
- **Gut Muesenburg and the Hofladen** (farmyard way 367178539, shop node 3721806048): yellow-grey sandstone farm buildings with red pantile roofs, and the shop's sign under a little mossy roof.
  - https://www.komoot.com/highlight/6418487 (two photos: the sign, and the yard with the sandstone buildings)
- **Büdchen am Westerberg and the Biergarten am Büdchen** (nodes 2417844833, 6278371872): a taupe stretch tent on poles with spotlights, beer-tent sets with green legs, striped deckchairs on wood chips, and a small white timber hut.
  - Photo: https://pages.destination.one/en/osnabruecker-land/streaming/detail/Gastro/g_100006591/buedchen-at-the-westerberg
  - The photo shows no parasols or string lights, so none are drawn.
- **Westerberg summit** (node 4351344136, 102.4 m, Q30510658): the open summit of the fields. Nothing else was mapped or photographed there, so nothing extra is built.
- **Caprivi-Kaserne (Hochschule Osnabrück, Caprivicampus)**, CA–CJ and the CG Mehrzweckhalle, on their OSM footprints, levels, roof shapes and colours (yellow walls, black roofs). The photos show yellow-ochre sandstone rubble walls, red sandstone plinths, string courses and quoins, black slate roofs with dormers, and stepped gables with finials.
  - CB: https://commons.wikimedia.org/wiki/File:Osnabrueck-FH-CB.jpg
  - CC: https://commons.wikimedia.org/wiki/File:Osnabrueck-FH-CC.jpg
  - CD: https://commons.wikimedia.org/wiki/File:Osnabrueck-FH-CD.jpg
  - CE: https://commons.wikimedia.org/wiki/File:Osnabrueck-FH-CF.jpg
  - CF: https://commons.wikimedia.org/wiki/File:Caprivikaserne,_Osnabr%C3%BCck_02.jpg
  - CH: https://commons.wikimedia.org/wiki/File:Caprivikaserne,_Osnabr%C3%BCck_01.jpg
  - CG: https://commons.wikimedia.org/wiki/File:Osnabrueck-FH-CG-Mehrzweckhalle.jpg
- **Von-Stein-Kaserne buildings** SB, SD, SE and SG (OSM: sandstone, black roofs).
  - SB: https://commons.wikimedia.org/wiki/File:Ehem._Von-Stein-Kaserne,_Osnabr%C3%BCck_01.jpg
  - SE: https://commons.wikimedia.org/wiki/File:Osnabrueck-FH-SE-lul-Labore.jpg
- **Gebäude 66 "Reithalle"** (way 43315410): a long, low sandstone hall with segmental-arched windows.
  - https://commons.wikimedia.org/wiki/File:Osnabrueck-Uni-66.jpg
- **University buildings 38, 39, 61–64 and 67**: masses from the OSM tags only (levels, flat roofs; 38 `building:material=stone`, `roof:material=grass`). No photos were found, so the colours are neutral.
- **Hochbehälter Westerberg** (way 194291876, 1891, disused 2007): a round, weathered wall grown with ivy, a railing on top and a grassed roof.
  - https://www.swo.de/blog/2019/03/08/osnabruecks-erster-wasserhochbehaelter/
  - Photo: https://www.swo.de/blog/wp-content/uploads/2019/03/wasserhochbehaelter_westerberg_aussenansicht.jpg
- **"Gekippte Flächen"** (Benoit Tremsal, 2007; node 1693855059): a patinated steel wedge and a grassed slab, both tipped up out of the lawn.
  - https://commons.wikimedia.org/wiki/File:Osnabr%C3%BCck_Tremsal-gekippte-flaechen-07-06-04.jpg
- **Botanischer Garten, the quarry and the Regenwaldhaus**: package D's existing models in `ends.js` (`os_ends_botanic`), unchanged.
- **Not built (no photo found):**
  - "Das Rohe und das Gekochte" (Hawoli, 1986; node 1732433779). The Niedersachsen artists' database lists only Hawoli's "aufgetischt" (2006), a different work.
  - The Fledermausstollen portal (node 3683103088).

### v2 package E: the fields from the road

- **Lamps (scene `lamps.unlit` 4750–6050):** OpenStreetMap ways the ride follows (matched every 2 m, as tools/osnabrueck/road_look.py): footways 1414868885 and 7757509, path 7757520 (Carl-Cromme-Weg), footways and path 7757217, 7757221, 7757194, 51772996, 1149949641, 51772997 (Edinghäuser Weg) are `lit=no`; 1149949640 and 7751721 have no `lit` tag. Kept lit: ways 819559069 and 164833462 (3982–4750, `lit=yes`), 7751624, 7751629 and Gutenbergstraße (from 6050, `lit=yes`).
- **The fields from the wood edge (3650 m on):** OSM landuse=meadow ways 272759432 (its note: a wet meadow with *Juncus acutiflorus* and *Dactylorhiza majalis*: drawn rough, not grazed), 379485834, 379485854 and others, and farmland 330496509, 379485839, 379485840, 379485863 (crops by the generator's rule: the owner's mid-October mix). Next to them OSM maps a swamp (natural=wetland, wetland=swamp, way 1352911759): its trees at ~3800 m are the map's, so they stay.
- **Fence posts:** the city's street kit already draws OSM `barrier=fence` lines; no pasture by the ride has one mapped beyond those.
- **Row sizes** (general agronomy, not Osnabrück-specific): mouldboard furrow slices ~0.3–0.4 m, drawn as ~1.1 m ridges so they hold up from 2–300 m; cereal drill rows 12.5 cm; maize rows 75 cm; tramlines at the sprayer's width (18–24 m) with a ~1.8 m track gauge.

## Altstadt and station quarter (package C)

- **Ledenhof** (Am Ledenhof 5)
  - Description: a seven-storey Steinwerk in quarried stone under a saddle roof, plus the plastered palas with two decorative gables and a late-16th-century stair tower; Weser Renaissance, completed 1588.
  - Sources:
    - https://en.wikipedia.org/wiki/Ledenhof
    - https://bundesstiftung-friedensforschung.de/en/stiftungssitz/
    - https://erleben.osnabrueck.de/en/experience-city/worth-seeing/around-the-ledenhof/
- **Landgericht** (Neumarkt 2)
  - Description: built 1874–78 for the Land- and Amtsgericht.
  - Source: https://landgericht-osnabrueck.niedersachsen.de/download/46342/Download_Geschichte_des_Landgerichts.pdf
- **Bürgergehorsam**
  - Description: a defence tower built 1517–19 and raised in 1542, with walls 3.5 m thick; it stands on the green strip of the former Wall.
  - Sources:
    - Kunstdenkmäler der Provinz Hannover, Stadt Osnabrück (1907): https://digital.ub.uni-paderborn.de/download/pdf/8197504.pdf
    - https://aroundus.com/p/6593440-burgergehorsam
- **Steinwerke**, the type: Fink, Kunstdenkmäler (1907), "Steinwerke" chapter: https://digital.ub.uni-paderborn.de/download/pdf/8200618.pdf
- **City walk with the landmarks** (Bürgergehorsam, Katharinen, Ledenhof, Bürgerbrunnen): https://erleben.osnabrueck.de/fileadmin/erleben/Dateien/Osnabrueck_Rundgaenge_SCFE_230214.pdf

- **Osnabrück Hauptbahnhof** (os_town_hbf, os_town_bahnsteig_a / _b; Theodor-Heuss-Platz, ~10.29–10.44 km, the gable 47 m off at 10.36 km)
  - Description: built 1890–94 (partly by Friedrich Schultze), finished 1895; a two-level Turmbahnhof; the 14 × 28 m main hall with its round-arched window front to the south-west. Modelled from OSM way 35818237 and its building:parts (north wing 298306072, its flat strip 305062541, the hall 298306071, south wing 298306070, south end 305062540, the turrets 404136076 / 404136082), the entrance canopy 149429458 (building=roof), the platform roofs 87377155 / 87377173, the clock node 1950099033. Forms and colours from the photographs below: the red sandstone gable with the great arched window and the clock, two pinnacles and the crowning, the round turret with its conical roof south of the gable, yellow brick wings between red sandstone pilasters and bands, round-arched ground-floor openings and paired upper windows, the north wing's dark roof with its long dormer band, the south wing's red tile roof with gabled dormers, the dark flat entrance canopy with its fascia (no logos). No published heights were found: wings' eaves 11.5 m, hall eaves 15 m, gable 24 m, crowning 26.5 m are scaled from the photographs.
  - For scale (package D's pieces): Battle Drums (Dennis Oppenheim, OSM node 8219402546) stands on the forecourt 55 m before the entrance on its axis, ~6 m from the route's line at 10.35 km; Homo mobilis (Stephan Balkenhol) stands 20 m before the south wing, ~25 m east of the route at 10.38 km; the bus stands 1–5 (OSM platforms 174176577, 60229074/75, 174176576, 60229073) lie 25–60 m north-west of the forecourt corner, bus stand 1's shelter (OSM 312236670) 3 m north of the route at 10.34 km.
  - Sources:
    - https://de.wikipedia.org/wiki/Osnabr%C3%BCck_Hauptbahnhof
    - https://www.openstreetmap.org/way/35818237
    - https://commons.wikimedia.org/wiki/File:Panorama-os-hbf.jpg
    - https://commons.wikimedia.org/wiki/File:Osnabr%C3%BCck_Hbf_Exterior.jpg
    - https://commons.wikimedia.org/wiki/File:Osnabr%C3%BCck_Hbf_Exterior_View.jpg
    - https://commons.wikimedia.org/wiki/File:20240727_144126_Eingangsportal_Bahnhof_Osnabr%C3%BCck_01.jpg
    - https://commons.wikimedia.org/wiki/File:Osnabr%C3%BCck_Hauptbahnhof_(18._Aug_2025)-1.jpg
    - https://commons.wikimedia.org/wiki/File:20240107_150058_Hauptbahnhof_Osnabr%C3%BCck.jpg
    - https://commons.wikimedia.org/wiki/File:Osnabr%C3%BCck_-_Hauptbahnhof_01.jpg
    - https://commons.wikimedia.org/wiki/File:20230504_174144_Obere_Ebene_Bahnhof_Osnabr%C3%BCck.jpg (the platform roofs)
- **Haus Tenge** (os_town_tenge, Krahnstraße, 7.53 km, 9 m off)
  - Description: 1813–14, classicist; three storeys under a hipped roof; a sandstone facade painted in oil; the middle of the facade with four pilasters; seven axes, the middle three a risalit under a pediment with an oculus (photo).
  - Sources:
    - https://de.wikipedia.org/wiki/Haus_Tenge
    - https://commons.wikimedia.org/wiki/File:Haus_Tenge,_Osnabr%C3%BCck_2008.jpg
    - https://www.openstreetmap.org/way/464543399
- **Bischöfliche Kanzlei** (os_town_kanzlei, Domhof, 7.74 km, 28 m off)
  - Description: 1782–85; a free-standing two-storey sandstone building on a rectangular plan under a hipped roof; three-axis centre risalits on the east and west sides, single-axis on the north and south; lisenes and cornice bands; a triangular gable with three vases over the risalit to Hasestraße; a double-flight stair to the main door. OSM: red roof, 2.5 levels.
  - Sources:
    - https://de.wikipedia.org/wiki/Bisch%C3%B6fliche_Kanzlei
    - https://www.openstreetmap.org/way/237650159
- **Bürgergehorsam** (os_town_buergergehorsam, ~7.07 km, 98 m off): built as a round tower on its OSM footprint (way 183028249: tower, 3 levels, stone, red pyramidal roof); the steep tiled roof, the large gun loops and the first-floor door from de.wikipedia; the tower's height isn't published (12.5 m walls, 9.6 m roof, from the levels).
  - Source: https://de.wikipedia.org/wiki/B%C3%BCrgergehorsam_(Osnabr%C3%BCck) (with the Kunstdenkmäler entry above)
- **Not built in this package (no time, or no form source found here); Ledenhof, Landgericht, Dominikanerkirche, Steinwerk, Stüvehaus, Stadtwaage, Kleine Kirche and Hellingsturm were built later in package G (below):** Ledenhof (sources above; 61 m off at 9.23 km), Landgericht (only its dates found), Kunsthalle / Dominikanerkirche, Steinwerk, Stüvehaus, Akzisehaus, Stadtwaage, the Bishop's Palace, Kleine Kirche (only its dates and the west gable's Calvary group found), Hellingsturm and Hellingsmauer, Hirsch-Apotheke, Haus Berghoff, Grüner Jäger (no form described), Plümersturm, Ratsgymnasium, Christuskirche, both Hochbunker. Wikimedia's servers rate-limited this package's photo downloads (HTTP 429). The city's building kit still draws these from their OSM footprints.

### Altstadt and station quarter, second kit (Osnabrück v2 package G)

Built in `tools/blender/osnabrueck/town2.py` (footprints cut by `town2_osm.py` into `town2_osm.json`; © OpenStreetMap contributors, ODbL) → `models/osnabrueck/town2.json`, placed by `js/world/toolbox/landmarks/osnabrueck/town2.js`. Lap metres from the outbound leg. Heights with no published figure were scaled from the photographs (people, doors, storeys) and are said below. Wikimedia's API rate-limited this package too (HTTP 429): Commons photos came one at a time through Special:FilePath, the rest from the sources named.

- **Ledenhof** (os_town2_ledenhof, ~9.23 km, 45 m off; seen ahead from ~9.15 km): OSM way 36719352 split into the Steinwerk (its north-west square, 9.6 × 9.3 m on the map; published 9.15 × 9.13 m) and the palas. Steinwerk: limed white rubble, eaves 14 m, saddle roof to 20 m (scaled). Palas: eaves 8.5 m, two Welsch gables (three tiers of quarter-round shoulders and a round top, golden balls) 9 m over them, the yellow-and-white diamond plaster (one pale ochre), grey quoins, shuttered windows, two dormers; the octagonal stair tower (red-and-white plaster, a copper-green welsche Haube to 14 m) against the east wall by the south-east corner.
  - Photos: https://bundesstiftung-friedensforschung.de/wp-content/uploads/2017/08/ledenhof10.jpg, https://bundesstiftung-friedensforschung.de/wp-content/uploads/2017/08/ledenhof20.jpg, https://commons.wikimedia.org/wiki/File:Osnabr%C3%BCckLedenhof.jpg
  - Text: https://de.wikipedia.org/wiki/Ledenhof (sources above)
- **Landgericht** (os_town2_landgericht, Neumarkt 2, ~9.51 km, 16 m off): OSM way 35872886 and its parts (298136935 / 298136937 the end risalits, 298136939 the long block, hipped black roofs; 301460107 flat). A tall ground floor of round-arched windows and three storeys over it (eaves 17.6 m, scaled), ochre-orange brick with sandstone plinth, string course, cornice and window surrounds; the entrance risalit with three round arches and a low gable mid-front. No published heights or architect were found.
  - Photo: https://commons.wikimedia.org/wiki/File:Neumarkt_Osnabr%C3%BCck_2014.jpg
  - Dates: https://landgericht-osnabrueck.niedersachsen.de/download/46342/Download_Geschichte_des_Landgerichts.pdf
- **Stadtwaage** (os_town2_stadtwaage, Markt 28, ~7.59 km, 36 m off): OSM way 35875960; 1531–32, rebuilt 1553. Rubble sandstone with dressed quoins and surrounds; two storeys (eaves 9.5 m), the four-step Staffelgiebel to the Markt with its cornices carried on as bands and the narrow top (12.4 m over the eaves, scaled), the slightly pointed portal with four fanlights, stone cross windows, the city arms in the gable (reduced to its shield).
  - https://de.wikipedia.org/wiki/Stadtwaage_(Osnabr%C3%BCck)
  - Fink 1907, Fig. 226 "Die Stadtwage; Ansicht" and text (pp. 235–236): https://digital.ub.uni-paderborn.de/download/pdf/8178306.pdf (also 8200561.pdf)
  - Photo: the leaflet "Eine Stunde Frieden" (Rathaus / Markt): https://erleben.osnabrueck.de/fileadmin/erleben/Dateien/Osnabrueck_Rundgaenge_SCFE_230214.pdf
- **Dominikanerkirche / Kunsthalle** (os_town2_dominikaner, Hasemauer 1, ~7.09 km, 37 m off): the church only, along the north side of the monastery multipolygon (OSM relation 2436774): a two-naved hall (Fink's plan: one row of piers) 41 m long and 24 m wide, the long choir 15 m × 13 m, white render, sandstone buttresses and pointed windows, steep red roofs with two side gables over the south nave (eaves 12.5 m, ridge 22 m, scaled). The four-wing Baroque monastery is left to the city's own building (no photo found).
  - Fink 1907, Fig. 203 (plan) and text: https://digital.ub.uni-paderborn.de/download/pdf/8178306.pdf
  - https://de.wikipedia.org/wiki/Kunsthalle_Osnabr%C3%BCck; photo in the leaflet above ("Kunsthalle Osnabrück")
- **Steinwerk** (os_town2_steinwerk, OSM way 364465823 by Bierstraße, ~7.13 km, 38 m off): rubble walls, three storeys (eaves 9 m), a steep gable roof, paired round-arched lights in the gable, after Fink's Bierstraße 7 (Figs. 252–253) and the type chapter (8200618.pdf).
- **Stüvehaus** (os_town2_stuevehaus, Bergstraße 8, ~7.32 km, 63 m off): 1862–64 by Wilhelm Richard, Rundbogenstil; OSM way 26515351 and its parts (974094350 centre, gabled; 974094351 the wings, shallow hipped; 974094348 / 349 the glazed links). Yellow sandstone, three storeys over a raised ground floor (eaves 14.5 m, scaled), round-arched windows paired on the long fronts, string courses and cornice.
  - https://de.wikipedia.org/wiki/St%C3%BCvehaus; photo https://commons.wikimedia.org/wiki/File:St%C3%BCvehaus,_Osnabr%C3%BCck.jpg
- **Kleine Kirche** (os_town2_kleinekirche, ~7.77 km, 63 m off; seen ahead from ~7.70 km): 1682–85, rebuilt 1950–59; OSM way 387031485 (height 19, roof 8). Three-naved, rendered white, one saddle roof over all three naves carried on over the altar space; the west gable with raking sides, curved shoulders and a round crown with the clock, the large pointed niche with the Calvary group (c. 1520), round-arched windows in two rows, the hexagonal slate ridge turret over the west end.
  - Fink 1907 (text; Fig. 192 the Dachreiter): https://digital.ub.uni-paderborn.de/download/pdf/8200568.pdf
  - Photo: https://commons.wikimedia.org/wiki/File:Osnabrueck_Kleine_Kirche_07.jpg
- **Ratsgymnasium** (os_town2_ratsgym, ~8.82 km, 33 m off): OSM way 940534575 and its 19 building:parts (levels, roof shapes, white render or sandstone); the sandstone block's Weser-Renaissance gable (scroll-edged steps, obelisks) and the slate ridge lantern from the photo.
  - Photo: https://commons.wikimedia.org/wiki/File:OSRatsgymnasium.JPG
- **Plümersturm** (os_town2_pluemersturm, ~8.83 km, 84 m off): Fink 1907 calls it the square ("viereckige") tower on the Schlosswall before the Ratsgymnasium (Fig. 310); OSM way 403239726: 2 levels, sandstone, red pyramidal roof. Walls 8.5 m, roof to 14.8 m (scaled from Fig. 310).
- **Hellingsturm and Hellingsmauer** (os_town2_hellingsturm, ~7.77 km, 163 m off): OSM ways 554560087 (tower, 2 levels, dome roof) and 554560088 (the wall); a round rubble drum (7 m) with a low grey cap, the wall 3.6 m high.
  - Photo: https://commons.wikimedia.org/wiki/File:Hellingsturm_Osnabr%C3%BCck.jpg; Fink 1907 text (the Hellingsturm "an der Hase", strengthened with gun loops)
- **Not built in package G (no form source found):** Grüner Jäger (only its door, dated 1701: https://aroundus.com/p/165957570-gruner-jager), Hirsch-Apotheke (Commons rate-limited the façade photo; only an interior photo came through), Haus Berghoff (Fink describes a house Große Straße 43 only by its gable's likeness to another), Akzisehaus (c. 1817, classicist, no photo of it found), Christuskirche (no description found), the Bahnhofs-Hochbunker and the Hochbunker Redlingerstraße (OSM tags only). The city's building kit still draws them from their footprints.
- **The Wasserturm (os_ends_watertower) from the road:** it is drawn (the ends kit, OSM way 89712323) and seen ahead-left over the tracks from about 10.70 to 10.78 km (295–228 m off, 30–37° left of the riding direction, its white lantern storey over the platform roofs). At 10.86 km it is 172 m off but 70° left of the riding direction, outside the chase camera's view.

## Artworks on the route (package D)

Built in `js/world/toolbox/landmarks/osnabrueck/art.js` and the kit `tools/blender/osnabrueck/art.py` (one kit, `models/osnabrueck/art.json`); anchored on the OSM nodes (© OpenStreetMap contributors). The city's list of its public art is the Kunsthalle Osnabrück's "Kunst im öffentlichen Raum" collection (https://sammlung.kunsthalle.osnabrueck.de/en/sammlung/); the de.wikipedia list (https://de.wikipedia.org/wiki/Kunst_im_%C3%B6ffentlichen_Raum_in_Osnabr%C3%BCck) gives artist, year and material. Where no size is published the size was read off the photo against people, paving and doors, and that is said below.

- **Die Lügner** (Nicolas Dings, 2005; OSM node 7783235104, ~7051 m, 28 m off): two kneeling bronze men in huge coats, long Pinocchio noses towards each other, on a round terrazzo stele in a flower bed on Rißmüllerplatz. Size from the photo (stele ~1.9 m, figures ~1.3 m).
  - https://sammlung.kunsthalle.osnabrueck.de/en/sammlung/die-luegner (description and photos)
  - https://commons.wikimedia.org/wiki/File:Nicolas_Dings_-_Der_L%C3%BCgner.jpg
- **Großer sitzender weiblicher Torso** (Lothar Fischer, 1978–86; node 11583806589, ~7091 m, 39 m off): "a larger-than-life figure made of iron sits on a plinth"; legs only hinted (one slab). Rust-brown (OSM: weathering steel; the Kunsthalle: cast iron). Size from the photo (plinth ~0.9 m, ~2.8 m overall).
  - https://sammlung.kunsthalle.osnabrueck.de/en/sammlung/grosser-sitzender-weiblicher-torso
  - https://commons.wikimedia.org/wiki/File:OSSitzende.jpg
- **Der Gefesselte** (Gerhard Marcks, 1963/64; node 11013755280, ~7091 m, 45 m off): a thin, bound man in a loincloth on a high pedestal, basalt, inscribed "Den Opfern – Für Wahrheit und Freiheit". Size from the photo (pedestal ~1.8 m, figure ~2 m).
  - https://sammlung.kunsthalle.osnabrueck.de/en/sammlung/der-gefesselte (description and photos)
- **Kriegerdenkmal am Bucksturm** (Hermann Hosaeus, 1922, Infanterie-Regiment 78; node 3469834031, ~7231 m): a soldier in greatcoat and helmet, rifle grounded, in a gabled niche of Anröchter stone. OSM puts it on the tower's west point, so it faces the old Wall, away from the route (the route runs on the tower's east side, 2 m from it): it is built there (0.8 m west of the node, so it stands proud of the game's tower wall) and seen only from the west. Size from the photo (figure larger than life, ~2.4 m).
  - https://commons.wikimedia.org/wiki/File:OSBucksturmHermannHor%C3%A4usKriegerdenkmal.jpg
  - https://de.wikipedia.org/wiki/Kunst_im_%C3%B6ffentlichen_Raum_in_Osnabr%C3%BCck
- **Löwenpudel** (Lukas Memken's replica, 1925; node 266465281, ~7740 m, 7 m off): a seated lion that looks like a poodle, Ibbenbüren sandstone, on an "übermannsgroßen" stele before the Dom. Size from the photo and "over man-high" (stele ~2 m, lion ~1.5 m).
  - https://erleben.osnabrueck.de/en/experience-city/worth-seeing/loewenpudel
  - https://de.wikipedia.org/wiki/L%C3%B6wenpudel
  - https://commons.wikimedia.org/wiki/File:L%C3%B6wenpudel_4.jpg
- **Gleiches Gewicht – Gleichgewicht (Toleranz)** (Joachim Bandau, 1998; node 1733480810, ~7849 m, 37 m off): a semicircle of steel and a long rectangle of copper, 11 t each, balanced on each other on the theatre forecourt. Size from the photo (the half disc ~4.4 m across).
  - https://sammlung.kunsthalle.osnabrueck.de/en/sammlung/toleranz
  - https://erleben.osnabrueck.de/en/experience-city/worth-seeing/sculpture-tolerance-balance-equality/
  - https://upload.wikimedia.org/wikipedia/commons/e/e2/OsnabrueckBandauPlastik.jpg
- **Osnabrücker Rad** (node 1683829472, ~7878 m, 16 m off): the iron wheel that crowned the Dom's south-west tower until it fell on 12/13 September 1944, set up on its mast south of the Dom. Size from the photo (wheel ~2.1 m, ~4 m overall).
  - https://upload.wikimedia.org/wikipedia/commons/1/17/Osnabr%C3%BCcker_Rad.jpg
- **Ludwig Windthorst** (Johann Janikowski, 2008; node 1683829416, ~7888 m, 12 m off): life-size bronze on a sandstone pedestal and step, south of the Dom.
  - https://commons.wikimedia.org/wiki/File:Windthorst-Denkmal,_Osnabr%C3%BCck.jpg
- **Mann im November** (Waldemar Otto, 1974; node 1683829442, ~8045 m, 33 m off): "slightly smaller than a real person", hands in his pockets, bronze, on a stone slab.
  - https://sammlung.kunsthalle.osnabrueck.de/en/sammlung/mann-im-november
  - https://upload.wikimedia.org/wikipedia/commons/1/19/OSWaldemarOttoMannimNovember.jpg
- **Spiralbrunnen** (Raimund Beckmann, 1986, bronze; node 14372970810, ~8205 m): a spiral set in the paving and three bronze spouts on three legs round it. Size from the photo. The node is 2 m from the route's line, inside the game's 7 m road: the fountain is moved 8 m straight off it, onto the open square beside.
  - https://commons.wikimedia.org/wiki/File:Beckmann_Spiralbrunnen.jpg
- **Steckenpferdreiter** (Hans Gerd Ruwe, 1978/79, bronze; node 4983747377, ~8395 m, 12 m off): a child on a hobby horse on a slender stem in a round basin, east of St. Katharinen. Size from the photo.
  - https://erleben.osnabrueck.de/en/experience-city/worth-seeing/steckenpferdreiter-brunnen
  - https://commons.wikimedia.org/wiki/File:Osnabr%C3%BCckSteckenpferdreiter.jpg
- **Solara** (Claire Ochsner, 1998; node 1930559453, ~8595 m, 23 m off): kinetic, solar-powered, painted polyester, "almost 5 metres high" (the Kunsthalle; de.wikipedia says 7 m): a broad blue trunk narrowing upwards, a dish, a yellow horn with a red ball, a yellow calyx, the solar panel.
  - https://sammlung.kunsthalle.osnabrueck.de/en/sammlung/solara
  - https://commons.wikimedia.org/wiki/File:OSClaireOchsenerSolara.JPG
- **Lyra-Denkmal** (Rudolf Wulfertange, 1905; node 2503222096, ~8933 m, 5 m off): a boulder with the bronze portrait relief of Justus Wilhelm Lyra, stones round its foot; in the southern Schlossgarten since 1985. Size from the photo (~2.3 m).
  - https://commons.wikimedia.org/wiki/File:OSRudolfWulfertangeJustusLyraStein.jpg
- **Battle Drums** (Dennis Oppenheim, 2009; node 8219402546, ~10351 m): water-jet-cut Corten drums, each "2.7m H X 2.7m in dia", the installation "2.7m H X 7 m in dia" (two drums, as the photo shows; the cut figures shown as dark slits round the rims). Moved 3.5 m off the road.
  - https://publicartonline.org.uk/whatsnew/projects/article.php/Dennis+Oppenheim+creates+Battle+Drums+on+the+site+of+the+Varus+Battle+of+9+AD.html
  - https://commons.wikimedia.org/wiki/File:Battle_Drums2.jpg
- **Homo mobilis** (Stephan Balkenhol, unveiled October 2025; node 13189670267, ~10368 m, 22 m off): a painted man in a white shirt and black trousers standing on a rail trolley with red wheels, on the Hauptbahnhof forecourt. Size from the photo (~2.9 m overall).
  - https://hasepost.de/wp-content/uploads/image00003-7.jpeg (the photo OSM links)
- **Not built:**
  - *Brunnenstein* (Hans Tönnies, 1973, red sandstone millstone on three columns: https://erleben.osnabrueck.de/en/experience-city/worth-seeing/brunnenstein-brunnen): no photo found, and it is 58 m off.
  - *Identifikationsplastik* (Heinz Mack, 1979, polished stainless steel, Schlossgarten, node 1930559613): no photo or size found (https://www.waymarking.com/waymarks/WMXCM2_Identifikationsplastik_Mack_Osnabrck_NI_Germany has none).
  - *Windspiel* (node 2498462286): no artist, photo or description found.
  - *Rohrbruchbrunnen / Der Spezialist* ("Till Ossenbrügge", Hans Gerd Ruwe, 1984, bronze; nodes 3775372997, 11483248185): no photo or description found.
  - Also passed, not on this package's list and not built: "o.T." (Holger Voigts, 1990, node 4983784456), the Adolf Reichwein bust (node 14348639055), the Mahnmal Peter Hamel (node 11357262490).

## Felix Schoeller and the east loop (package F)

- **The campus detour (~15.10–15.73 km)** (tools/build_osnabrueck.py DETOURS 'east'; tools/city/osnabrueck.json syntheticWays, routeFillets, routeCurves)
  - Description: off Burg Gretesch (K 18) at the works' main gate (OSM way 131923363, gatehouse 131923370), across the gate forecourt, down the lane through the Schoeller lawn (not mapped: traced on Esri World Imagery z19–z20; the lane with granite kerbs and lawn either side is in felix-schoeller.com's 2024 visit photo), through the yard between the old stone block and the mill tower, along the works road on the mill's east front (way 131923375), down the long hall's east side (way 131923379) to its south yard, across the siding onto the path south of the works (way 396480715).
  - Sources:
    - https://www.openstreetmap.org/way/131923363
    - https://www.openstreetmap.org/way/131923375
    - https://www.openstreetmap.org/way/131923379
    - https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer (z18–z21 tiles round 52.2745, 8.1190)
- **The mill** (os_schoeller_store, _silos, _pmhall, _longhall, _mill, _mill1–8, _boiler, _sheds; tools/blender/osnabrueck/schoeller.py)
  - Description: the OSM outlines (ways 131922721, 131922726, 131922725, 131922720, 802399052, 131922722–131922724; no heights or levels mapped) built as blocks square to the mill's own grid (29.5°). Heights and claddings read off the oblique aerial (against the 4-storey office wing, ~16 m): the white high-bay store ~28 m with roof lights, the paper-machine halls ~18 m with raised vent monitors (the steam on the aerial), the long finishing hall to the south ~13 m with its green-grey roof, the older white-rendered blocks along Burg Gretesch with rows of windows, the boiler house under the chimney, a group of 8 silos at the north-west yard. Two paper machines (PM 1 and PM 15) and the site's figures: felix-schoeller.com careers page; the UVP notice. Heights are estimates (no published figures found).
  - Sources:
    - https://commons.wikimedia.org/wiki/File:Felix_Schoeller_Osnabr%C3%BCck_aerial.jpg
    - https://careers.felix-schoeller.com/discover-us/sites/osnabrueck
    - https://www.uvp-verbund.de/documents-ige-ng/igc_ni/6BE56354-EAFA-4DAD-9BBE-8443442E73D5/Feststellung_nach_%C2%A7_5_UVPG.pdf
    - https://aerialphotosearch.com/info/aerial-photos/building-production-halls-premises-felix-schoeller-holding-gmbh-osnabrueck-state-lower-saxony-253213.html (caption only)
  - Round the mill tower (Dec 2026 review): the block north-west of the tower (os_schoeller_mill5) stops at OSM 131922721's line along the park (OSM leisure=park 309936990: (433, 579)–(456, 591)–(466, 574)–(482, 582)–(494, 562) in the kit's metres) and is two storeys of grey rubble stone under a flat roof with a light coping and tall windows in stone surrounds: the stone house that stands right of the tower in the 2024 visit photo APA09516, the 1–2-storey flat-roofed range of the 2012 oblique aerial. 7 m is an estimate. OSM 131922721's own mass is one storey (4.5 m, estimate) round the tower and under that range (the aerial's low flat block where the lane ends, and the low annex at the tower's south-east foot) and two storeys (9 m, estimate) elsewhere. Where the ride runs through OSM 131922721's yard (the works road east of the tower) the outline is cut along the road's edges.
  - The hedge of dark conifers between the lane's end and the stone range: APA09516 (right of the lane, in front of the range). About 3.5 m: an estimate.
  - The house north-east of the tower (in OSM 131922720): cream render, two storeys (eaves ~7 m, estimate) and a dark hipped roof with dormers (the 2012 oblique aerial). The workshop north of it (OSM 131922720's north part) is cut to that outline.
  - The boiler house: the short white flue stack beside the chimney's foot (the 2012 oblique aerial). Its height (~30 m) and place are estimates read off the aerial.
  - The long finishing hall's east wall: a pilaster every 7.5 m, downpipes, and the green-grey roof edge as a fascia. The rhythm is a stylisation of profiled cladding (no photo of that wall). No loading docks: the Esri z19 tile shows a grass bank along it, not docks.
- **The works yard** (os_schoeller_yard)
  - Description: on the spur OSM 291802342 (railway=rail, service=spur, usage=industrial) in the yard west of the works road: two rust-brown covered wagons (the Esri z19 tile shows a ~24 m rust-brown rake on that spur; their type, two-axle vans of 12.5 m, is an estimate) and the works' fireless locomotive coupled to them, "Felix Schoeller jr. Burg Gretesch, Lok Nr 1" (careers.felix-schoeller.com Osnabrück photo: a green tank locomotive with a cab at one end, dark red frame and wheels; its size and its place on the spur are estimates; the lettering is not drawn).
  - Not modelled (no source): buffer stops (no spur end is known to be a dead end), paper reels or pallets in the open yard (the z19 tile shows brown stacks that cannot be identified), the pipe bridge over the works road (its place could not be pinned on the aerial), a steam plume.
  - Sources:
    - https://www.openstreetmap.org/way/291802342
    - https://careers.felix-schoeller.com/discover-us/sites/osnabrueck
    - https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer (z19 tiles round 52.2737, 8.1197)
- **The chimney** (os_schoeller_chimney, OSM node 3152695261)
  - Description: red-brown brick, round, tapering, a gallery ring about two thirds up with a second collar just below it, and a light concrete band and cap at its head (the 2024 visit photo; the Esri z20 tile shows the ring and the head; the 2012 oblique aerial shows two collars). 60 m, scaled on the oblique aerial (no published height found); the collars' heights are estimates.
  - Sources:
    - https://www.openstreetmap.org/node/3152695261
    - https://www.felix-schoeller.com/en/news/press/press-releases/detail/minister-president-stephan-weil-has-visited-felix-schoeller-in-osnabrueck (photo APA09516)
- **The mill tower** (os_schoeller_tower, 52.274923, 8.119460: its round top on the Esri z20 tile)
  - Description: "das Firmenlogo der Felix Schoeller Gruppe … von einem Abbild des Mühlenturms einer ehemaligen Windmühle auf dem Gelände der Papierfabrik geziert" (de.wikipedia). The 2024 visit photo shows it from the lawn lane beside the chimney: a tapering round tower of grey rubble stone, small square windows, a cornice and a dark green lantern with a small dome and rod. No sails and no gallery. Taken as "the Schoeller tower" (the owner confirmed this, 3 Dec 2026; the owner also knows it as a museum: no published source found for that). Height ~17.6 m to the cornice, ~21.6 m to the lantern's top: an estimate from the photo, consistent with the Esri z20 tile (the tower's top leans ~0.3× as far as the 60 m chimney's: ~18 m). Detail from APA09516: stone courses over a darker plinth, the small square windows in light stone surrounds, the rust-brown band at the cornice, the lantern's dark ring. The door at its foot on the court side is an estimate (no photo shows it).
  - Not modelled: a separate "Gretescher Turm" near 52.2693, 8.1215. In OSM that name belongs only to bus stops and the street "Am Gretescher Turm"; the Esri aerial shows houses and a filling station there; de.wikipedia says the Gretescher Turm "ebenfalls heute nicht mehr vorhanden ist". No photo found.
  - Sources:
    - https://de.wikipedia.org/wiki/Darum-Gretesch-L%C3%BCstringen
    - https://commons.wikimedia.org/wiki/File:Tsg_burg_gretesch_logo.jpg (the tower in the arms)
    - https://www.felix-schoeller.com/en/news/press/press-releases/detail/minister-president-stephan-weil-has-visited-felix-schoeller-in-osnabrueck (photo APA09516)
    - https://familienforschung-tecklenburger-land.de/?page_id=416 (the windmill tower of the Gretesch paper mill, built 1812–1814)
  - The postcard view "The Schoeller mill tower from the lawn" (routes/scenes/osnabrueck.json views, 15.2 km): from the lane at the cross path, where APA09516 was taken.
- **The offices, Burg Gretesch 1** (os_schoeller_offices)
  - Description: the curved four-storey wing round the lawn (white panels, ribbon windows, the ground floor glazed and set back on columns), the six-storey tower block at the lawn's south corner (horizontal louvres, entrance canopy), the straight four-storey wing beyond. From the "Verwaltung" photo and the aerials; outlines from OSM 131922721.
  - Sources:
    - https://careers.felix-schoeller.com/fileadmin/_processed_/d/6/csm_Verwaltung_OS_quer_15_4950_20158e4ebd.jpg
- **The gate and the works fire station** (os_schoeller_gate)
  - Description: the gatehouse (OSM 131923370: a hipped tile roof and its flat wing, on the Esri z20 tile) and the Werkfeuerwehr (OSM node 1912121710 "Werkfeuerwehr Schoeller", ref 94-1; building way 184212364): two storeys with three bay doors to the works road. The gate's barriers stand open for the event and are not drawn. The round planter on the gate's wedge lies under the ride's road.
  - Sources:
    - https://www.openstreetmap.org/node/1912121710
    - https://www.openstreetmap.org/way/131923370
- **The Schoeller lawn** (os_schoeller_lawn, OSM leisure=park 309936990)
  - Description: the cross path lined with clipped box balls, the narrow diagonal path, four gravel circles with box balls, about ten broadleaf trees (Esri z20 and z19 tiles of two dates; the "Verwaltung" photo shows the box ball in its gravel ring and the trees).
  - Flags: no flagpoles appear on any photo or aerial found (the Esri z20 tiles at 9 cm and z19; the Wikimedia oblique aerial; the company's site and press photos). Placed from the owner's description (3 Dec 2026): "in the lawn space in front of the Schoeller tower and offices"; the cloths are the owner's list (3 Dec 2026): "German flag, Japanese, American, Osnabrück flag" — four white 9 m poles 9 m in from the lane, a pair either side of the cross path, in that order along the lane. The national flags from their standard designs (Germany black-red-gold 3:5; Japan the red disc 3/5 of the hoist; the United States 13 stripes, the canton 7 stripes deep and 2/5 of the fly, 50 stars in rows of 6 and 5). Osnabrück: FOTW "City of Osnabrück" (https://www.crwflags.com/fotw/flags/de-ni-o.html) — white with a black stripe at top and bottom (1:2:1) and the black six-spoked wheel, spokes at 2, 4, 6, 8, 10 and 12 o'clock. The spacing is a plain reading, not a source.
- **Burg Gretesch** (not modelled)
  - Description: a moated castle (late 13th to late 15th century) on a raised platform 16–18 × 20–23 m, its moat widened to 15 m, a 25 × 30 m outer bailey to the north. It was levelled; at most "einzelne Bodenwellen in der Nähe der Papierfabrik" remain. The ruin of a tower stands on an island in the nearby mill pond (OSM water relation 1490653), with no description or photo. Location 52.275904, 8.122471: in the wood east of Burg Gretesch (K 18), about 160 m east of the lawn.
  - Sources:
    - EBIDAT 5867 (https://www.ms-visucom.de/cgi-bin/ebidat.pl?id=5867)
    - https://de.wikipedia.org/wiki/Darum-Gretesch-L%C3%BCstringen
- **The Gretescher Steine** (os_schoeller_steine, OSM node 56979170, ~15.88 km, ~110 m off)
  - Description: a passage grave, Sprockhoff no. 920, of the Funnel Beaker culture (3500–2800 BC). The chamber is 10 m long and 2.5 m wide, oriented south-west to north-east, on a bend of the Belmer Bach about 4 m above the brook. Its north-east end was probably undercut by the brook and collapsed ("hätte dann sechs Decksteine besessen"). The photos show the south-west capstone still on two uprights, the others slid and tilted along the chamber, and buff sandstone erratics with moss in a beech and oak wood on bare earth and leaf litter.
  - Sources:
    - https://de.wikipedia.org/wiki/Gretescher_Steine
    - https://commons.wikimedia.org/wiki/File:20180717_Gretescher_Steine_1.jpg (also _2, _3, _4, _5, _7, _8)
    - https://commons.wikimedia.org/wiki/File:Gretescher_steine_10.jpg
