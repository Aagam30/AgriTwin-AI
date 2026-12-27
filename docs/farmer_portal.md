# Farmer portal

The portal uses Supabase Auth with Google OAuth and PostgreSQL row-level security. The first Google sign-in creates the account. Each farmer can create, view, edit and delete only their own farms.

1. Apply [the migration](../supabase/migrations/202612270001_farms.sql) once in the Supabase SQL editor.
2. Configure [Google OAuth](https://supabase.com/docs/guides/auth/social-sign-in/auth-google) with the Supabase callback URL in Google Cloud. Keep the Google client secret in Supabase.
3. Set the Supabase site URL and redirect allowlist to the portal URL. For development use http://localhost:5173/.
4. Create portal/.env.local with these public settings.

```
VITE_SUPABASE_URL=https://YOUR_PROJECT.supabase.co
VITE_SUPABASE_PUBLISHABLE_KEY=YOUR_PUBLISHABLE_KEY
```

From portal, run npm ci, npm test, npm run build and npm run dev. The local database test uses PGlite with simulated Supabase identities. Verify the live OAuth redirect and farm ownership with two Google accounts before deployment.

