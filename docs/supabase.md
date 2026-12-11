# Supabase (later): segments, achievements, riders and stats online

Today everything stays on the device. The app talks to one data layer, `dataStore()` in `js/data/index.js`. By default
that is the local adapter (`js/data/local-adapter.js`, localStorage). A Supabase adapter (`js/data/supabase-adapter.js`)
implements the same contract (`js/data/contract.js`) over Supabase's REST API with plain `fetch`, so no SDK or npm
package is needed. It is written and tested against a mocked fetch, but nothing creates it. It has no keys and makes no
requests until it is configured and called.

## What's where

| Piece | File |
|---|---|
| The contract (method list, record shapes) | `js/data/contract.js` |
| On the device (default) | `js/data/local-adapter.js` |
| Supabase over PostgREST (not wired in) | `js/data/supabase-adapter.js` |
| Tables, row-level security, indexes, views | `supabase/schema.sql` |
| Segment definitions (per map) | `routes/cities/<map>-segments.json` (`tools/longvalley/segments.py`) |
| Achievement definitions (per map) | `routes/cities/<map>-achievements.json` (`tools/longvalley/achievements.py`) |

Tables: `profiles` (one per auth user, made on sign-up by a trigger), `rides` (ride summaries), `segments`,
`segment_efforts`, `achievements`, `user_achievements`. Views: `segment_leaderboard` (each rider's best real effort per
segment, ranked) and `user_stats` (totals per rider, overall as `map = 'all'` and per map). Row-level security: riders
read and write only their own rides and achievements. Real (non-demo) efforts can be read by everyone, because they are
the times on the shared leaderboards. Everyone can read the segments, the achievements and the profiles' display names.
Only the service role writes segments and achievements.

## Switching on

1. **Create the project** and run `supabase/schema.sql` in its SQL editor (it is safe to run again).
2. **Load the definitions** with the service-role key (from a script, never from the app). For segments, POST each
   segment row to `/rest/v1/segments?on_conflict=id` with `Prefer: resolution=merge-duplicates`. `toSegmentRow` in
   `js/data/supabase-adapter.js` turns a definition from `routes/cities/<map>-segments.json` into its row. Do the same for
   `achievements` with the entries of `routes/cities/<map>-achievements.json`: `{ id, map, name, description, icon,
   criteria }`. The landmark sets that the visit criteria point at stay in the map's file.
3. **Sign the rider in.** Use Supabase Auth (email magic link or OAuth) through its REST endpoints (`/auth/v1/...`) or
   the JS SDK, and keep the session's access token. The adapter needs `getAccessToken()` (the current JWT) and the
   user's id.
4. **Hand the adapter to the app**, once, early, for example in `js/app.js` before the ride UI is used:

   ```js
   import { setDataStore, createSupabaseAdapter } from './data/index.js';
   setDataStore(createSupabaseAdapter({
     url: 'https://<project-ref>.supabase.co',
     anonKey: '<the project anon key: public, safe in the page>',
     getAccessToken: async () => session?.access_token ?? null,
     userId: session?.user?.id,   // row-level security checks user_id against the token
   }));
   ```

   The anon key is public by design. Never put the service-role key in the page.
5. **Riders and profiles.** On this device a rider is a local profile (`profiles.active.id`). Online, the rider is the
   auth user. The adapter's `userId` option replaces the profile id that the app passes in. Use `saveProfile` to set
   the display name that the leaderboards show.

## Moving what's on the device up

The local adapter keeps everything under `localStorage` keys `bikefree.data.v1.*` (see the header of
`js/data/local-adapter.js`). To import, read a rider's efforts, achievements and ride summaries with the local adapter
and write them with the Supabase one. Both use the same record shapes, and the device's ids go into `client_id`, so
running the import again doesn't create duplicates (`on_conflict=user_id,client_id`).

## Not done yet

- Sign-in UI, and a setting that switches the store on.
- Offline queueing: writes made while offline should go to the local adapter and sync later. One way is a small
  "write-through" adapter that wraps the two.
- A leaderboard view in the app. `getLeaderboard(segmentId)` already exists in both adapters. The local one ranks the
  device's own profiles.
