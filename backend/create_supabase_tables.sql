-- ============================================================================
-- RoutePlanner – Supabase schema (v2)
-- Run this in the Supabase SQL editor to create / update all tables.
-- Safe to run multiple times — all statements use IF NOT EXISTS guards.
-- ============================================================================

-- ── Sites ─────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS public.sites (
    id          BIGSERIAL PRIMARY KEY,
    name        TEXT NOT NULL,
    description TEXT DEFAULT '',
    location    TEXT DEFAULT '',
    created_at  TIMESTAMPTZ DEFAULT NOW(),
    updated_at  TIMESTAMPTZ DEFAULT NOW()
);

-- ── Points ────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS public.points (
    id                   BIGSERIAL PRIMARY KEY,
    site_id              BIGINT REFERENCES public.sites(id) ON DELETE CASCADE,
    name                 TEXT    NOT NULL,
    description          TEXT    DEFAULT '',
    tags                 JSONB   DEFAULT '[]'::jsonb,
    summary              TEXT    DEFAULT '',
    image_url            TEXT    DEFAULT '',
    lat                  FLOAT8,                      -- GPS latitude
    lng                  FLOAT8,                      -- GPS longitude
    beacon_radius_m      FLOAT4  DEFAULT 20.0,         -- geofence radius in metres
    beacon_announcement  TEXT    DEFAULT '',           -- TTS text when zone entered
    created_at           TIMESTAMPTZ DEFAULT NOW(),
    updated_at           TIMESTAMPTZ DEFAULT NOW()
);

-- Add geo/beacon columns if the table existed before v2:
ALTER TABLE public.points ADD COLUMN IF NOT EXISTS lat                 FLOAT8;
ALTER TABLE public.points ADD COLUMN IF NOT EXISTS lng                 FLOAT8;
ALTER TABLE public.points ADD COLUMN IF NOT EXISTS beacon_radius_m    FLOAT4 DEFAULT 20.0;
ALTER TABLE public.points ADD COLUMN IF NOT EXISTS beacon_announcement TEXT   DEFAULT '';

-- ── Routes ────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS public.routes (
    id          BIGSERIAL PRIMARY KEY,
    site_id     BIGINT REFERENCES public.sites(id) ON DELETE CASCADE,
    route_name  TEXT  NOT NULL,
    stops       JSONB DEFAULT '[]'::jsonb,             -- legacy stops format
    route_order JSONB DEFAULT '[]'::jsonb,             -- ordered list of point IDs for demo
    description TEXT  DEFAULT '',
    created_at  TIMESTAMPTZ DEFAULT NOW(),
    updated_at  TIMESTAMPTZ DEFAULT NOW()
);

-- Add route_order if the table existed before v2:
ALTER TABLE public.routes ADD COLUMN IF NOT EXISTS route_order JSONB DEFAULT '[]'::jsonb;

-- ── Questions ─────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS public.questions (
    id         BIGSERIAL PRIMARY KEY,
    site_id    BIGINT REFERENCES public.sites(id) ON DELETE CASCADE,
    question   TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ── Facilities ────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS public.facilities (
    id          BIGSERIAL PRIMARY KEY,
    site_id     BIGINT REFERENCES public.sites(id) ON DELETE CASCADE,
    type        TEXT   NOT NULL,          -- toilet | rest | shop | first-aid
    label       TEXT   NOT NULL,
    lat         FLOAT8 NOT NULL,
    lng         FLOAT8 NOT NULL,
    description TEXT   DEFAULT '',
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

-- ── Indexes ───────────────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_sites_name          ON public.sites(name);
CREATE INDEX IF NOT EXISTS idx_points_site_id      ON public.points(site_id);
CREATE INDEX IF NOT EXISTS idx_points_name         ON public.points(name);
CREATE INDEX IF NOT EXISTS idx_points_lat_lng      ON public.points(lat, lng);
CREATE INDEX IF NOT EXISTS idx_routes_site_id      ON public.routes(site_id);
CREATE INDEX IF NOT EXISTS idx_routes_route_name   ON public.routes(route_name);
CREATE INDEX IF NOT EXISTS idx_questions_site_id   ON public.questions(site_id);
CREATE INDEX IF NOT EXISTS idx_facilities_site_id  ON public.facilities(site_id);

-- ── Row Level Security ────────────────────────────────────────────────────────
ALTER TABLE public.sites       ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.points      ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.routes      ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.questions   ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.facilities  ENABLE ROW LEVEL SECURITY;

-- Policies (allow all — tighten later as needed)
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'sites'      AND policyname = 'Allow all operations on sites') THEN
    EXECUTE 'CREATE POLICY "Allow all operations on sites" ON public.sites FOR ALL USING (true) WITH CHECK (true)';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'points'     AND policyname = 'Allow all operations on points') THEN
    EXECUTE 'CREATE POLICY "Allow all operations on points" ON public.points FOR ALL USING (true) WITH CHECK (true)';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'routes'     AND policyname = 'Allow all operations on routes') THEN
    EXECUTE 'CREATE POLICY "Allow all operations on routes" ON public.routes FOR ALL USING (true) WITH CHECK (true)';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'questions'  AND policyname = 'Allow all operations on questions') THEN
    EXECUTE 'CREATE POLICY "Allow all operations on questions" ON public.questions FOR ALL USING (true) WITH CHECK (true)';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'facilities' AND policyname = 'Allow all operations on facilities') THEN
    EXECUTE 'CREATE POLICY "Allow all operations on facilities" ON public.facilities FOR ALL USING (true) WITH CHECK (true)';
  END IF;
END $$;

-- ── Verify ────────────────────────────────────────────────────────────────────
SELECT tbl AS table_name, count
FROM (
  SELECT 'sites'      AS tbl, COUNT(*)::text AS count FROM public.sites      UNION ALL
  SELECT 'points'     AS tbl, COUNT(*)::text           FROM public.points     UNION ALL
  SELECT 'routes'     AS tbl, COUNT(*)::text           FROM public.routes     UNION ALL
  SELECT 'questions'  AS tbl, COUNT(*)::text           FROM public.questions  UNION ALL
  SELECT 'facilities' AS tbl, COUNT(*)::text           FROM public.facilities
) t;