# Races, menu, achievements, kit, fitness — plan (14 Dec 2026)

Branch `races-test`, from main (v0.27.1). Plan only: no code until the owner says go.

## Owner's decisions (14 Dec)

**Races**
- A new **Races** tab: *Routes · Workouts · Races*.
  - **Free ride is hidden for now.** Its tab goes away, but the code stays. The cities' own free roam inside their cards is not affected.
- **Stage races of 1–4 stages:** prebuilt tours *and* a custom builder.
  - **One stage per sitting:** standings are saved, and the next stage can be ridden another day.
- **Prebuilt tours:**
  - **Vuelta al Valle:** KM18 + Pico de Águila.
  - **Alpine tour:** Alpe d'Huez.
  - **West Coast tour:** Big Sur, Hetch Hetchy, Going-to-the-Sun.
  - **Upstate NY tour:** CNY + Skaneateles.
- **Classification jerseys:**
  - Leader (overall time), Points (sprints and finishes), Mountains (climbs), Best team.
  - They're worn during the race, by you or the bot holding them.
  - Winning one at a tour's end makes it kit you keep.
- **Team strategy:** all three layers.
  - A pre-race plan.
  - Your role: leader, or domestique for a bot leader.
  - In-race calls, triggered from the keyboard and the Zwift Ride handlebar buttons. No HUD buttons.
- **Big XP** for tour results and jerseys.

**Menu**
- The Demo button moves from the header into the device pairing panel, under Trainer.
- **Colombia map:** wider, with its neighbours (Panama to Venezuela and Ecuador, the Caribbean and the Pacific), filling its panel.

**Achievements:** add all four cross-map groups: lifetime milestones, places, races, and habits & training.

**Kit**
- Pico de Águila and Colombia jerseys.
- Race and tour kit.
- Rewards for levels 20 to 50.
- New slots: helmet colour, socks, glasses.

**Fitness:** a placeholder only. No real tracking yet.

## Phases

### 1. Menu
- **Ride tabs:** *Routes · Workouts · Races*.
  - Free ride's tab is hidden, but its mode and code are kept.
  - A rider whose saved tab was Free ride opens on Routes.
- **Demo:** the header's Demo button moves into the devices panel (`#devicesSec`), under the Trainer, as "No trainer? Ride the demo (holds 15 mph)". Its keys (`,` `.`) are kept. The header shows a small "Demo" chip only while demo mode is on, so it's never on by surprise.
- **Colombia map:**
  - `tools/build_co_map.mjs` gets a landscape frame, about 640×480, from about 13°N to 5°S and 83°W to 66°W.
  - It shows Panama, Venezuela, Ecuador, the north of Peru and Brazil, the Caribbean and the Pacific, with Colombia highlighted. Neighbours are drawn as land, not focus.
  - The open panel's map fills the panel's width.

### 2. Races tab and single races
- The race setup moves out of Ride options into the Races tab.
  - Its first card is **Single race**: pick a route, then the field size, kind and difficulty, as today.
  - Then the **tours** (phase 3).
- Ride options keeps the pacer only.

### 3. Stage races
- **Data:** a tour is `{ id, name, stages: [{ routeId, kind: 'road' | 'mountain' | 'tt'?, options }] }`.
  - Prebuilt tours go in `js/race/tours.js`.
  - A custom tour is 1–4 routes picked in order, plus a name.
  - Progress is saved per rider through the data layer, like XP: stage results, overall times, jersey holders, and the seed.
- **The same field** rides every stage: the same bots, names and teams. Each bot carries some fatigue from one stage to the next.
- **The overall standings (GC):**
  - Total time across the stages.
  - Finish time bonuses: 10, 6 and 4 seconds.
  - Sprint bonuses at each stage's timed sprint segments: 3, 2 and 1 seconds.
- **Points:** finish 25/20/16/14/12/10/8/6/4/2, and sprint segments 6/4/2.
- **Mountains:**
  - Points at each timed climb, scaled by the climb's category. The category is worked out from its length × gradient: Category 4 up to the hors-catégorie top level.
  - KM18 and Pico are hors catégorie at the finish, with double points.
- **Best team:** the sum of each team's three best times (team races only).
- **Jerseys:**
  - Invented names and colours. No real race marks, per the invented-names rule.
  - Proposed: **Líder** (gold), **Puntos** (green), **Montaña** (white with red polka dots), and **Equipo** (team leader's dossard, a yellow number in the HUD).
  - They're worn on the rider model, you or the bot, and shown in the HUD standings and on the minimap dots.
  - The tour's summary card shows the stage result, the overall, the jerseys, and "Next stage" or "Tour won".
- **Resume:** the Races tab shows "Continue: Vuelta al Valle — stage 2 of 2" when a tour is in progress. Abandoning a tour asks for confirmation.

### 4. Team strategy
- **Pre-race plan** (team races):
  - **Protect the leader:** the default.
  - **Sprint:** the team rides for the leader's sprint and leads it out.
  - **Breakaway:** a teammate attacks early and the team doesn't chase.
  - **Climber:** the team sets a hard pace on the last climb for the leader.
- **Your role:**
  - **Leader:** as today.
  - **Domestique:** a bot teammate is the leader. You score XP and the team classification by helping:
    - pulling at the front,
    - closing gaps,
    - your leader's final place.
- **In-race calls:** on the keyboard and the Zwift Ride buttons, never on the HUD.
  - Keys 1–4: **Attack**, **Chase**, **Pull** (the team rides at the front), **Sit in**.
  - Proposed handlebar mapping, during a race only:
    - B = Attack.
    - Z = Sit in.
    - Nav ▲ = Pull.
    - Nav ▼ = Chase. This takes over Nav ▼'s "screenshot" during a race.
  - A short toast confirms each call. The bots on your team answer it: a teammate goes to the front, the team chases, or holds.

### 4b. Bot racing: closing the gaps (owner's answers, 14 Dec)
How bots work today: their power is set from your profile's FTP × the difficulty, spread ±16 % across the field. They ride the same physics as you, and their effort depends on what they're doing (riding in the bunch, pacing, chasing, breaking away, attacking, leading out, sprinting), with a reserve that runs out. Four gaps, and what to do about them:

- **Field strength: profile FTP plus an in-race nudge.**
  - The field is made from your FTP as now.
  - After the start line, the race compares your average power over the first 5 minutes with your FTP.
  - If you're more than 15 % above or below it, the whole field's power moves toward your actual effort. It moves by up to ±10 %, once, eased in over a minute.
  - A line in the race log says so: "The field adjusts to your form".
  - On a stage race it's worked out on stage 1 only, so the field stays the same for the rest of the tour.
- **Even teams.**
  - Teams are picked in a snake draft (1-2-3-3-2-1…), and you count at your FTP × the difficulty.
  - Every team's total strength ends up within a few percent of the others. Your team no longer gets the weakest bots.
- **Bot reactions to you:**
  - **Chasing your attacks.** When you get clear of the bunch by about 20 m or more:
    - In team races, a rival team's domestiques start a chase after 20–40 s. It's sooner late in the race, and sooner when the gap is bigger.
    - In free-for-all, the strongest riders with something left close the gap.
  - **Answering team calls.** Your teammates respond to Attack, Chase, Pull and Sit in (phase 4).
  - **Attacking when you're on your limit.** When you've been well over your FTP for about 30 s, or your power is falling on a climb, a rival leader or climber with reserve left may attack. There's a cooldown, so it's a test rather than a pile-on.
  - Not chosen: rivals marking your wheel.
- **Stage races: what carries over** (phase 3):
  - **The same field and teams** on every stage.
  - **Bot fatigue:** a bot that went deep (a long break, attacks, the sprint) starts the next stage a few percent weaker, scaled by its stamina.
  - **Time gaps:** riders close on the overall standings mark each other. A break with a rider near the top of the overall is chased, and one with no threat is let go. A leader who is behind on time attacks earlier.
  - Your own fatigue isn't modelled, since you're the real rider.

### 5. XP
- **Stage races:**
  - The stage XP as today, × 1.25.
  - Tour finish: 200.
  - Overall 1st/2nd/3rd: 600/400/250.
  - Each jersey kept at the end: 250.
  - Team classification win: 200.
  - Domestique: 50 + 10 per place your leader finishes above 10th.
- The difficulty multiplier is unchanged.

### 6. Achievements: a new cross-map list
New file `routes/global-achievements.json`, with engine criteria for lifetime totals. History counts.
- **Lifetime milestones:**
  - Distance: 100 / 500 / 1,000 / 5,000 / 10,000 km.
  - Climbing: 8,848 m ("Everesting"), 25,000 m, 100,000 m.
  - Rides: 10 / 50 / 100 / 250.
- **Places:**
  - Ride in 2 / all 4 countries (USA, France, Germany, Colombia).
  - Every route in a region: US, Europe, Colombia.
  - Every route.
- **Races:**
  - First race finished, first podium, first win, 10 wins, a 40-rider win.
  - A stage win, a tour finished, a tour won.
  - Each classification jersey won.
  - Helped your leader to a win as a domestique.
  - Won on Hard.
- **Habits & training:**
  - Riding streaks: 3 and 7 days, and 4 weeks in a row.
  - First workout, 10 workouts, the FTP test.
  - Kit collecting: 10 / 25 items.
- They're shown as a "General" group at the top of the achievements fold.

### 7. Kit
- **Route jerseys:**
  - **Águila** (Pico de Águila, by its summit achievement): green and gold with an eagle-wing chevron.
  - **Colombia:** both Colombian climbs, a tricolour band design that's different from Tricolor del 18.
- **Race and tour kit:**
  - The four classification jerseys, kept when you win them at a tour's end.
  - One item for winning each tour: a jersey per tour, e.g. *Vuelta al Valle campeón*. A custom tour won gives a generic "Tour winner" jersey.
- **Levels 20–50:**
  - L20 gold frame. L25 deep-section wheels. L30 retro wool-style jersey. L35 hi-vis kit. L40 chrome frame. L45 carbon wheels. L50 "Legend" jersey.
  - Deep-section and carbon wheels need a rim mesh variant. The others are colours or patterns.
- **New slots:**
  - **Helmet colour:** the helmet part already exists (`PART_IDS.helmet`), so this is shader only.
  - **Socks:** a band on the lower leg above the shoe, shader only (`legR`/`legL`, masked by height).
  - **Glasses:** the model has none, so a Blender pass on `tools/build_rider.py` adds a small glasses mesh with lens tints.
  - Bots get random helmets, socks and glasses too.

### 8. Fitness (placeholder)
- A **Fitness — coming soon** section in the profile panel.
- A sample chart, labelled *Sample data*: estimated FTP over 12 weeks, weekly effort, and fitness vs fatigue.
- A line on what it will do: estimate FTP from your rides, and track your effort over time.
- No calculations, and nothing stored.

### 9. Checks
Targeted only, never the full `npm test`:
- Race unit tests: even teams (strength within a few %), the FTP nudge (cap and timing), rivals chasing a user attack, an attack on the user at their limit, field, stage GC, bonuses, points and mountains, jerseys, resume.
- XP tests, kit catalog tests, and achievements engine tests for the new criteria.
- place-map, the dom-menu tests for the tab, Demo and Colombia changes, and resolution.
- Headless checks: the Races tab, a 2-stage tour with resume, the jersey on the model and HUD, the race calls by key, and the Colombia panel.

## Version
v0.28.0.

## Size
Large. Suggest two PRs on the same branch line:
- **A:** phases 1, 2, 6, 7 (no glasses), 8, and from 4b the FTP nudge, even teams, chasing your attacks and attacks when you're on your limit — menu, Races tab, single race, achievements, kit, fitness placeholder, fairer bots.
- **B:** phases 3–5, the rest of 4b (team calls, stage carry-over) and glasses — stage races, jerseys, team strategy and calls, tour XP.
