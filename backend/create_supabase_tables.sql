-- Copy and paste this SQL into your Supabase SQL editor
-- to create the required tables for your Route Planner backend

-- Create points table
CREATE TABLE IF NOT EXISTS public.points (
    id BIGSERIAL PRIMARY KEY,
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
    route_name TEXT NOT NULL,
    stops JSONB DEFAULT '[]'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Optional: Add some indexes for better performance
CREATE INDEX IF NOT EXISTS idx_points_name ON public.points(name);
CREATE INDEX IF NOT EXISTS idx_routes_route_name ON public.routes(route_name);

-- Enable Row Level Security (RLS) - optional but recommended
ALTER TABLE public.points ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.routes ENABLE ROW LEVEL SECURITY;

-- Create policies to allow all operations (you can restrict this later)
CREATE POLICY "Allow all operations on points" ON public.points
    FOR ALL USING (true) WITH CHECK (true);

CREATE POLICY "Allow all operations on routes" ON public.routes
    FOR ALL USING (true) WITH CHECK (true);

-- Verify tables were created
SELECT 'Points table' AS table_name, count(*) AS record_count FROM public.points
UNION ALL
SELECT 'Routes table' AS table_name, count(*) AS record_count FROM public.routes;