# Home screen, races, achievements, kit, fitness — plan (14 Dec 2026, rev. 3)

Branch `races-test`, from main (v0.27.1). Plan only: no code until the owner says go.
Mock-up: the "bikefree home and races" artifact. It's clickable and not wired.

## 1. A new home screen (one level above today's menu)
- **The landing page becomes a hub.** No headline.
- **Left column ("You"):**
  - **Profile:** avatar, name, level and XP bar, weight and FTP, with Switch rider and Edit profile.
    - It says "Saved on this device · online accounts coming soon" until Supabase is live.
  - **Devices:** Trainer, Handlebars and Heart rate pairing, with "No trainer? Ride the demo (holds 15 mph)" under them. The header's Demo button goes.
  - **Achievements:** count earned, the latest few, and the next milestone's progress. "All" opens today's fold.
  - **Rider kit:** what you're wearing, and Change opens the picker.
  - **Fitness:** "coming soon" (section 9).
  - **Settings.**
- **Main area:**
  - A **Continue** bar when a tour is in progress, e.g. "Continue Vuelta al Valle · Stage 2 of 2 … Ride stage 2".
  - Three big choices: **Routes**, **Workouts**, **Races**, each with an illustration and one line.
- **Routes and Workouts** open today's menus, one level down and otherwise unchanged. The map, regions, cards and route preview all stay.
  - **Free ride's tab is hidden for now.** Its code stays, and the cities' own free roam isn't affected.
- **Header:**
  - The logo returns to home.
  - A breadcrumb shows "/ Routes", "/ Workouts" or "/ Races".
  - The trainer status chip shows **on the home screen only**.
- **Ride options** keeps only the pacer, and **stays on the route preview**.
- **Colombia map:** a wider landscape frame (Panama, Venezuela, Ecuador, the Caribbean and the Pacific) that fills its panel. Colombia is highlighted.

## 2. Races section
Races has a Continue bar (with Abandon tour, which asks for confirmation) and three tabs:
- **Tours:** the prebuilt stage races (section 3).
- **Single race:** pick any route, then the field: riders 5–40, free-for-all or teams, Easy/Medium/Hard, team plan, your role. It shows the XP for a win, then Start.
- **Create a tour:**
  - Name it and pick 1–4 stages, in order, from the route list.
  - A climbing profile per stage and live totals.
  - The same field settings, then Start stage 1 or Save tour.
  - Saved tours are listed under Tours as "Your tours".

## 3. Stage races
- **Pacing:** one stage per sitting. Progress is saved per rider (stage results, overall times, jersey holders, the field).
- **Prebuilt tours:**

| Tour | Stages | Total |
|---|---|---|
| **Vuelta al Valle** (Colombia) | 1 KM18 (16.8 km, 941 m) · 2 Pico de Águila (13.7 km, 673 m) | 30.5 km, 1,614 m |
| **Alpine tour** (France) | 1 Alpe d'Huez Tour stage (126.6 km, 3,367 m) · 2 **Les 21 Virages, a new route to build**: Bourg d'Oisans to the summit, about 13.8 km and 1,070 m | ~140 km, ~4,440 m |
| **West Coast tour** | 1 Big Sur (65.7 km, 707 m) · 2 Hetch Hetchy (28.9 km, 276 m) · 3 Going-to-the-Sun (150.6 km, 1,886 m) | 245.2 km, 2,869 m |
| **Upstate NY tour** | 1 Canal Time Trial, a flat prologue (7.4 km, 21 m) · 2 Three Little Climbs (15.8 km, 267 m) · 3 Bishop Hill Climb, Skaneateles map (11.0 km, 219 m) | 34.2 km, 507 m |

- **Les 21 Virages:** a new one-way route on the Alpe's existing scene and terrain. It starts in Bourg d'Oisans and finishes at the summit, with its own segments and a finish like the Tour stage's. It follows the polish steps used for KM18: spikes smoothed, curves eased.
- **Overall standings:** total time, with time bonuses of 10/6/4 s at the finish and 3/2/1 s at timed sprints.
- **Points:** finish 25/20/16/14/12/10/8/6/4/2; sprints 6/4/2.
- **Mountains:** points at timed climbs, scaled by length × gradient. A summit finish is the hardest category, with double points.
- **Best team:** the sum of each team's 3 best times.
- **Jerseys** (invented names and colours):
  - **Leader** (gold), **Points** (green), **Mountains** (white with red dots), **Best team** (a yellow number in the HUD). (English names from v0.29.0.)
  - They're worn during the race by you or the bot holding them, and shown on the rider, in the HUD and on the minimap.
  - One you hold at a tour's end becomes kit you keep.
- **Tour summary:** the stage result, the overall, the jerseys, and Next stage or Tour won.

## 4. Team strategy (team races)
- **Pre-race plan:** Protect the leader (the default), Sprint (lead-out), Breakaway (a teammate goes early), Climber (a hard pace on the last climb).
- **Your role:** Leader, or Domestique for a bot leader. As a domestique you score by pulling, closing gaps and your leader's result.
- **In-race calls,** on the keyboard and handlebars only:

| Call | Key | Zwift Ride |
|---|---|---|
| Attack | 1 | B |
| Chase | 2 | Nav ▼ (replaces screenshot during a race) |
| Pull | 3 | Nav ▲ |
| Sit in | 4 | Z |

  A toast confirms each call, and your teammates act on it.

## 5. Fairer, reactive bots
- **Field strength:** your FTP × difficulty (Easy 0.65, Medium 0.80, Hard 0.95), spread ±16 %.
  - After the first 5 minutes, if you're more than 15 % above or below your FTP, the field moves up to 10 % toward your actual effort. It happens once, eased in, with a log line.
  - In a stage race this happens on stage 1 only.
- **Even teams:** a snake draft with you counted, so teams are within a few percent of each other.
- **Reactions to you:**
  - They chase your attacks (about 20 m clear: a chase within 20–40 s).
  - They answer your team calls.
  - They test you at your limit: a rival may attack after about 30 s well over your FTP, or when you fade on a climb. A cooldown stops them piling on.
  - Not chosen: rivals marking your wheel.
- **Stage carry-over:**
  - The same field and teams.
  - Bots that went deep start the next stage a few percent weaker.
  - Riders close on time watch each other, and a break holding a threat is chased.
  - Your own fatigue isn't modelled.

## 6. XP

| | XP |
|---|---|
| Single race | 40 finish, +4 per rider beaten, +150/100/70 podium (as today) |
| Each stage | race XP × 1.25 |
| Tour finished | +200 |
| Overall 1st / 2nd / 3rd | +600 / 400 / 250 |
| Each jersey kept | +250 |
| Team classification won | +200 |
| Domestique | +50, +10 per place your leader finishes above 10th |

Difficulty multiplier as today: Easy ×0.75, Hard ×1.5.

## 7. Achievements: a new "General" group
- **Lifetime:**
  - Distance: 100 / 500 / 1,000 / 5,000 / 10,000 km.
  - Climbing: 8,848 m (Everesting), 25,000 m, 100,000 m.
  - Rides: 10 / 50 / 100 / 250.
- **Places:** ride in 2 and in all 4 countries; every route in a region (US, Europe, Colombia); every route.
- **Races:**
  - First race finished, first podium, first win, 10 wins, a 40-rider win.
  - A stage win, a tour finished, a tour won, each classification jersey.
  - Helped your leader win as a domestique; won on Hard.
- **Habits & training:** riding streaks of 3 and 7 days and 4 weeks; first workout, 10 workouts, the FTP test; collected 10 and 25 kit items.
- Past rides count.

## 8. Kit
- **Route jerseys:**
  - **Águila:** reach the top of Pico de Águila.
  - **Colombia:** ride both Colombian climbs.
- **Race and tour kit:**
  - The four classification jerseys.
  - One jersey per prebuilt tour won.
  - A "Tour winner" jersey for a custom tour.
- **Levels 20–50:**
  - L20 gold frame, L25 deep-section wheels (a new rim mesh), L30 retro wool-style jersey.
  - L35 hi-vis kit, L40 chrome frame, L45 carbon wheels, L50 "Legend" jersey.
- **New slots:**
  - **Helmet colour** (shader only).
  - **Socks:** a band above the shoe, shader only.
  - **Glasses:** a Blender pass adds a glasses mesh with lens tints.
  - Bots get random ones too.

## 9. Fitness (placeholder)
The home screen's Fitness card says "coming soon". It has a small sample chart, labelled as sample data, and a line on what it will do: estimate FTP from your rides and track your effort over time. Nothing is calculated or stored.

## 10. Checks
Targeted tests only, never the full `npm test`:
- Unit tests:
  - Races: even teams, the FTP nudge, chasing an attack, an attack on you at your limit, stage GC, bonuses, points, mountains, jerseys, resume.
  - XP, the kit catalog, and the new achievement criteria.
- dom-menu tests for the home screen, breadcrumbs, the demo move, the hidden Free ride tab and the Colombia panel.
- Les 21 Virages, like Pico de Águila: course QC, smooth-turns, segments, tree QC, stills, and the phone memory check.
- Headless checks: the home screen and the three choices, a 2-stage tour with resume, a jersey on the model and HUD, race calls by key.

## Delivery
v0.28.0, in two PRs:

| PR | Contents |
|---|---|
| **A** | The home screen; the Races section with single races; the demo move; Colombia map; fairer bots (FTP nudge, even teams, chasing your attacks, testing you); General achievements; route, level and slot kit (no glasses); fitness placeholder |
| **B** | Stage races and the four tours; Les 21 Virages; jerseys and classifications; team plan, role and calls; stage carry-over; tour XP and tour kit; glasses |
