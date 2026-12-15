# Supabase: accounts and sync across devices (1.5.1), leaderboards later

## Accounts and sync (1.5.1)

Settings › Online account: **Create account** / **Sign in** with an email and a password (at least 8 characters;
`js/data/auth.js` signUp / signIn, `POST /auth/v1/signup` and `/auth/v1/token?grant_type=password`), and **Forgot
password?** (`POST /auth/v1/recover`: the emailed link opens the app signed in, and the box asks for a new password: `PUT
/auth/v1/user`). An account is one rider. Once signed in, the box asks which rider it is on this device: **Import** one of
the device's profiles (its rides, progress, kit and settings go up and merge with what the account has), or **New profile
from my account** (made here from the account's data). Then `js/data/device-sync.js` syncs that profile both ways: at
start (the page reloads once if anything came down), after each saved ride, when the page is put away, coming back
online, and on **Sync now** — never during a ride. Graphics and other device-only settings stay on each device.
Tables: `supabase/sync.sql` (`sync_kv`: one row per synced key; `sync_rides`: each ride's summary and gzipped track, a
tombstone when deleted), each rider's rows private to them. No leaderboards or other shared data yet: the data layer
stays the device's own (the write queue below is off).

To switch it on: create the project, run `supabase/sync.sql` (and `supabase/schema.sql` for later), set the Site URL and
Redirect URLs (step 3 below: the confirmation and reset emails link back to the app), and put the project's URL and
publishable (anon) key in the page (step 4).


Today everything stays on the device. The app talks to one data layer, `dataStore()` in `js/data/index.js`. By default
that is the local adapter (`js/data/local-adapter.js`, localStorage). A Supabase adapter (`js/data/supabase-adapter.js`)
implements the same contract (`js/data/contract.js`) over Supabase's REST API with plain `fetch`, so no SDK or npm
package is needed. The app side is built (sign-in by magic link, an offline write queue, a leaderboard screen) and
switches on only when a project is configured (below). No keys are committed; with no config the app makes no request
to Supabase at all.

## What's where

| Piece | File |
|---|---|
| The contract (method list, record shapes) | `js/data/contract.js` |
| On the device (default) | `js/data/local-adapter.js` |
| Supabase over PostgREST | `js/data/supabase-adapter.js` |
| Which project (URL + anon key; none committed) | `js/data/config.js` |
| Sign-in by email magic link, token refresh | `js/data/auth.js` |
| Offline write queue, the synced store | `js/data/sync-queue.js` |
| A ride's provisional efforts and achievements | `js/data/ride-journal.js` |
| Account box (Settings), switching the store | `js/app/account-ui.js` |
| Leaderboard screen (Achievements › Leaderboards) | `js/app/leaderboard-ui.js` |
| Tables, row-level security, indexes, views | `supabase/schema.sql` |
| Segment definitions (per map) | `routes/cities/<map>-segments.json` (`tools/longvalley/segments.py`) |
| Achievement definitions (per map) | `routes/cities/<map>-achievements.json` (`tools/longvalley/achievements.py`) |

Tables: `profiles` (one per auth user, made on sign-up by a trigger), `rides` (ride summaries), `segments`,
`segment_efforts` (with `splits`, the effort's split times), `achievements`, `user_achievements`, `xp_awards` (one per
saved ride: its XP lines and total, `js/xp.js`; [features, 12 Dec]). Views:
`segment_leaderboard` (each rider's best real effort per segment, ranked), `segment_leaderboard_month` (the same over
efforts started this calendar month, UTC), `user_stats` (totals per rider, overall as `map = 'all'` and per map) and
`user_xp` (each rider's XP total over real rides; the level is worked out from it on the device: `js/xp.js levelFor`).
Function: `achievement_counts(p_map, p_limit)` (who has unlocked the most achievements on a map: `POST
/rest/v1/rpc/achievement_counts`). It is a `security definer` function rather than a view because each rider's
`user_achievements` rows are private to them; it returns only the counts and the public display names. Row-level security: riders
read and write only their own rides and achievements. Real (non-demo) efforts can be read by everyone, because they are
the times on the shared leaderboards. Everyone can read the segments, the achievements and the profiles' display names.
Only the service role writes segments and achievements.

## Switching on

1. **Create the project** and run `supabase/schema.sql` in its SQL editor (it is safe to run again; a project made
   before 11 Dec gets the `splits` column, the monthly view and the counts function the same way).
2. **Load the definitions** with the service-role key (from a script, never from the app). For segments, POST each
   segment row to `/rest/v1/segments?on_conflict=id` with `Prefer: resolution=merge-duplicates`. `toSegmentRow` in
   `js/data/supabase-adapter.js` turns a definition from `routes/cities/<map>-segments.json` into its row. Do the same for
   `achievements` with the entries of `routes/cities/<map>-achievements.json`: `{ id, map, name, description, icon,
   criteria }`. The landmark sets that the visit criteria point at stay in the map's file.
3. **Set up the magic link's redirect.** In the dashboard, Authentication › URL Configuration: set the Site URL to
   where the app is served (e.g. `https://<user>.github.io/bikefree/`) and add the same URL, plus
   `http://localhost:8000/` for `npm start`, to the Redirect URLs. The app asks for a link back to the page it was
   opened on (`redirect_to` = the page's origin and path), and Supabase only sends riders to URLs on that list. The
   email template's default `{{ .ConfirmationURL }}` link is the one the app expects (the implicit flow: the session
   comes back in the URL's hash).
4. **Point the app at the project.** Either, for everyone, define it in the page before `js/app.js`:

   ```html
   <script>window.BIKEFREE_SUPABASE = { url: 'https://<project-ref>.supabase.co', anonKey: '<the anon key>' };</script>
   ```

   or, for one browser, Settings › Advanced › Online account: the project URL and the anon key (kept in localStorage
   `bikefree.supabase.v1`; reload after saving). The anon key is public by design. Never put the service-role key in
   the page. With neither, everything stays inert.
5. **Sign in.** Settings › Online account: an email address and "Email me a sign-in link" (`POST /auth/v1/otp`). The
   link opens the app with `#access_token=…&refresh_token=…&expires_in=…` in the address; `js/data/auth.js` keeps the
   session (localStorage `bikefree.auth.v1`), clears the hash, and refreshes the access token a minute before it expires
   (`POST /auth/v1/token?grant_type=refresh_token`; a refused refresh signs the rider out). The box then shows "Signed in
   as …", what is waiting to sync, and Sign out (`POST /auth/v1/logout`).
6. **Riders and profiles.** On this device a rider is a local profile (`profiles.active.id`). Online, the rider is the
   auth user: the Supabase adapter's `userId` option replaces the profile id the app passes in. The app saves the
   active profile's name with `saveProfile` at the end of each ride: that is the display name the leaderboards show.

## How writes reach Supabase (the queue)

Signed in, `js/app/account-ui.js` hands the app a synced store (`createSyncedStore` in `js/data/sync-queue.js`):

- Reads (bests, last efforts, achievements, ride history, stats) come from the device's store: it stays the source of
  truth for the app, online or not.
- Each write (an effort, achievement progress, an unlock, a ride summary, a profile name) goes to the device's store
  first, then into a queue kept in localStorage (`bikefree.data.v1.queue`). The queue is sent in order when the browser
  is online (and when it comes back online). A failure (offline, a 5xx, 401 while the token refreshes, 408, 429) is
  retried after 2 s, 4 s, 8 s … up to 5 minutes; the rest waits behind it. Any other 4xx (a row the server will never
  take) is dropped and logged.
- Sending twice changes nothing: efforts and rides carry the device's id (`client_id`, unique per rider: the upsert
  ignores or merges a second copy), an unlock is a no-op once unlocked, and progress and the profile name are the
  latest whole value (a newer one waiting replaces the older one in the queue).
- The leaderboards read Supabase directly (with the anon key when signed out); when it can't be reached, the screen
  falls back to your own times on the device.
- Signing out with writes still waiting asks first; they stay on the device but aren't sent.

## A ride's efforts and achievements are provisional

A ride's segment efforts, the achievement progress and unlocks it earns, and its XP award ([features, 12 Dec]) are kept in `js/data/ride-journal.js`
(localStorage `bikefree.data.v1.pending`, tagged with the ride's id) and only written to the data layer (and so queued
for Supabase) when the ride is saved. A discarded ride's are dropped. A ride left neither saved nor discarded goes the way
the app's crash recovery takes it at the next start: saved with the recovered ride, or dropped. So nothing from a
discarded ride ever reaches the leaderboards, and a discarded ride earns no XP (the award is written with `saveXpAward`,
id `xp-<ride id>`, when the ride is saved; the same id again replaces it, so a retried commit counts once).

## Leaderboard screen

Achievements › Leaderboards (`js/app/leaderboard-ui.js`): a map, one of its segments, All time / This month tabs
(`segment_leaderboard`, `segment_leaderboard_month`), and the map's achievement counts (`achievement_counts`), your own
rows marked. Without a project it shows only your own times and achievements on the device, and a note that leaderboards
need an account.

## Moving what's on the device up

The local adapter keeps everything under `localStorage` keys `bikefree.data.v1.*` (see the header of
`js/data/local-adapter.js`). To import, read a rider's efforts, achievements and ride summaries with the local adapter
and write them with the Supabase one. Both use the same record shapes, and the device's ids go into `client_id`, so
running the import again doesn't create duplicates (`on_conflict=user_id,client_id`).

## Not done yet

- Importing what's already on the device when a rider first signs in (above: a one-off copy; the queue only carries
  writes made after signing in).
- Pulling records made on another device down to this one (reads come from the device's store).
- OAuth providers (the magic link is the only sign-in).
