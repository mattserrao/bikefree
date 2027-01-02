# Trying supabase/gpx-routes.sql without the live project

On any local PostgreSQL (16 here), with a stand-in for what Supabase provides (`stub.sql`: the `auth` schema, `auth.uid()`, the roles `anon` and `authenticated`):

    createdb t && psql -q -f tools/compiler/share-sql/stub.sql t
    psql -q -v ON_ERROR_STOP=1 -f supabase/gpx-routes.sql t      # twice: it is safe to run again
    psql -q -f tools/compiler/share-sql/try.sql t                # each step says what to expect

Run 2 Jan 2027: the owner's row is theirs alone; a friend cannot list, change or delete it and opens it only by its link; a revoked or unknown link answers nothing; anon reaches neither the table nor the function.
