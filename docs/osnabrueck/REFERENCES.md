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

Built in `js/world/toolbox/city/osnabrueck/west.js` and the kit `tools/blender/osnabrueck/west.py`; the map's features come from `tools/osnabrueck/west_osm.py` (© OpenStreetMap contributors).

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

## Artworks on the route (package D)
(filled in by package D)
