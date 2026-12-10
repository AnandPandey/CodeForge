-- CodeForge on Supabase: lock down the auto-generated Data API (PostgREST).
--
-- The Next.js server talks to Postgres directly through Prisma (as the table
-- owner) and enforces all authorization in application code (lib/access.ts).
-- Supabase additionally exposes every table in the `public` schema over its
-- REST/GraphQL API to the `anon` and `authenticated` roles. Hidden test cases,
-- other users' submissions and password hashes must never be reachable that
-- way, so we enable Row Level Security on every table and define NO policies:
-- with RLS on and no policy, the anon/authenticated roles can read and write
-- nothing. (The table owner used by Prisma bypasses RLS.)
--
-- Run once after `prisma migrate deploy`, e.g. in the Supabase SQL editor, and
-- again after migrations that add tables.

DO $$
DECLARE t record;
BEGIN
  FOR t IN SELECT tablename FROM pg_tables WHERE schemaname = 'public' LOOP
    EXECUTE format('ALTER TABLE public.%I ENABLE ROW LEVEL SECURITY', t.tablename);
    EXECUTE format('REVOKE ALL ON public.%I FROM anon, authenticated', t.tablename);
  END LOOP;
END $$;

-- Verify: every table should show rowsecurity = true.
SELECT tablename, rowsecurity FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename;
