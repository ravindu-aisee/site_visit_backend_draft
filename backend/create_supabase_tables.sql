-- Copy and paste this SQL into your Supabase SQL editor
-- to create the required tables for your Route Planner backend

-- Create sites table
CREATE TABLE IF NOT EXISTS public.sites (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT DEFAULT '',
    location TEXT DEFAULT '',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create points table
CREATE TABLE IF NOT EXISTS public.points (
    id BIGSERIAL PRIMARY KEY,
    site_id BIGINT REFERENCES public.sites(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    description TEXT,
    tags JSONB DEFAULT '[]'::jsonb,
    summary TEXT,
    image_url TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create routes table
CREATE TABLE IF NOT EXISTS public.routes (
    id BIGSERIAL PRIMARY KEY,
    site_id BIGINT REFERENCES public.sites(id) ON DELETE CASCADE,
    route_name TEXT NOT NULL,
    stops JSONB DEFAULT '[]'::jsonb,
    description TEXT DEFAULT '',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create questions table
CREATE TABLE IF NOT EXISTS public.questions (
    id BIGSERIAL PRIMARY KEY,
    site_id BIGINT REFERENCES public.sites(id) ON DELETE CASCADE,
    question TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Optional: Add some indexes for better performance
CREATE INDEX IF NOT EXISTS idx_sites_name ON public.sites(name);
CREATE INDEX IF NOT EXISTS idx_points_name ON public.points(name);
CREATE INDEX IF NOT EXISTS idx_points_site_id ON public.points(site_id);
CREATE INDEX IF NOT EXISTS idx_routes_route_name ON public.routes(route_name);
CREATE INDEX IF NOT EXISTS idx_routes_site_id ON public.routes(site_id);
CREATE INDEX IF NOT EXISTS idx_questions_site_id ON public.questions(site_id);

-- Enable Row Level Security (RLS) - optional but recommended
ALTER TABLE public.sites ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.points ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.routes ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.questions ENABLE ROW LEVEL SECURITY;

-- Create policies to allow all operations (you can restrict this later)
CREATE POLICY "Allow all operations on sites" ON public.sites
    FOR ALL USING (true) WITH CHECK (true);

CREATE POLICY "Allow all operations on points" ON public.points
    FOR ALL USING (true) WITH CHECK (true);

CREATE POLICY "Allow all operations on routes" ON public.routes
    FOR ALL USING (true) WITH CHECK (true);

CREATE POLICY "Allow all operations on questions" ON public.questions
    FOR ALL USING (true) WITH CHECK (true);

-- Insert default site
INSERT INTO public.sites (name, description, location) 
VALUES ('Innovation 4', 'Default site for route planning', 'University Campus')
ON CONFLICT DO NOTHING;

-- Verify tables were created
SELECT 'Sites table' AS table_name, count(*) AS record_count FROM public.sites
UNION ALL
SELECT 'Points table' AS table_name, count(*) AS record_count FROM public.points
UNION ALL
SELECT 'Routes table' AS table_name, count(*) AS record_count FROM public.routes
UNION ALL
SELECT 'Questions table' AS table_name, count(*) AS record_count FROM public.questions;