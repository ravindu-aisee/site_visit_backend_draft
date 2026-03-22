-- ============================================================================
-- SGB Botanical Garden — Demo seed data
-- Run this AFTER create_supabase_tables.sql has been applied.
-- Safe to re-run: deletes and re-inserts all SGB demo data.
-- ============================================================================

-- ── Remove any existing SGB data (clean slate) ────────────────────────
DELETE FROM public.facilities
  WHERE site_id IN (SELECT id FROM public.sites WHERE name = 'SGB Botanical Gardens');

DELETE FROM public.routes
  WHERE site_id IN (SELECT id FROM public.sites WHERE name = 'SGB Botanical Gardens');

DELETE FROM public.questions
  WHERE site_id IN (SELECT id FROM public.sites WHERE name = 'SGB Botanical Gardens');

DELETE FROM public.points
  WHERE site_id IN (SELECT id FROM public.sites WHERE name = 'SGB Botanical Gardens');

DELETE FROM public.sites WHERE name = 'SGB Botanical Gardens';

-- ── Site ─────────────────────────────────────────────────────────────────────
INSERT INTO public.sites (name, description, location)
VALUES (
    'SGB Botanical Gardens',
    'The Royal Botanic Gardens, SGB — one of the largest and most famous botanical gardens in Asia, covering 147 acres along the Mahaweli River.',
    'SGB, Kandy District, Sri Lanka'
);

-- ── Route points (beacons) ────────────────────────────────────────────────────
-- Four points along the main tour path, ordered Start → Orchid House → Palm Avenue → Exit.
INSERT INTO public.points
    (site_id, name, description, tags, summary, image_url, lat, lng, beacon_radius_m, beacon_announcement)
SELECT
    s.id,
    v.name,
    v.description,
    v.tags::jsonb,
    v.summary,
    v.image_url,
    v.lat,
    v.lng,
    v.beacon_radius_m,
    v.beacon_announcement
FROM public.sites s
CROSS JOIN (VALUES
    (
        'Start (Main Gate)',
        'The main entrance to the Royal Botanic Gardens of SGB.',
        '["entrance","beacon","landmark"]',
        'Garden main entrance — starting point of the guided tour.',
        'https://dynamic-media-cdn.tripadvisor.com/media/photo-o/11/7f/e5/ce/beautiful-botanic-gardens.jpg?w=700&h=-1&s=1',
        7.2680, 80.5945, 20.0,
        'Hi, welcome to the Royal Botanic Gardens of SGB. Your guided journey begins now — enjoy the walk!'
    ),
    (
        'Orchid House',
        'The famous Orchid House showcasing over 300 orchid species from Sri Lanka and beyond.',
        '["orchid","plants","museum","beacon"]',
        'Orchid collection spanning over 300 tropical and endemic species.',
        'https://dynamic-media-cdn.tripadvisor.com/media/photo-o/11/7f/e5/ce/beautiful-botanic-gardens.jpg?w=700&h=-1&s=1',
        7.2698, 80.5948, 20.0,
        'You have arrived at the Orchid House. Step inside to explore a stunning collection of over 300 orchid species from across the tropics.'
    ),
    (
        'Palm Avenue',
        'An iconic avenue lined with tall Javan Fishtail Palms planted in the nineteenth century.',
        '["palms","avenue","historic","beacon"]',
        'Historic palm-lined avenue — one of the most photographed spots in the gardens.',
        'https://dynamic-media-cdn.tripadvisor.com/media/photo-o/11/7f/e5/ce/beautiful-botanic-gardens.jpg?w=700&h=-1&s=1',
        7.2702, 80.5963, 20.0,
        'Welcome to Palm Avenue — a breathtaking corridor of tall palms planted in the nineteenth century. Take a moment to look up and appreciate the canopy above you.'
    ),
    (
        'End (Exit Pavilion)',
        'The exit pavilion where the guided tour of SGB concludes.',
        '["exit","pavilion","beacon"]',
        'Tour end point at the exit pavilion.',
        'https://dynamic-media-cdn.tripadvisor.com/media/photo-o/11/7f/e5/ce/beautiful-botanic-gardens.jpg?w=700&h=-1&s=1',
        7.2710, 80.5966, 20.0,
        'You have completed your guided tour of the Royal Botanic Gardens of SGB. Thank you for visiting — we hope to see you again!'
    )
) AS v(name, description, tags, summary, image_url, lat, lng, beacon_radius_m, beacon_announcement)
WHERE s.name = 'SGB Botanical Gardens';

-- ── Facilities ────────────────────────────────────────────────────────────────
INSERT INTO public.facilities (site_id, type, label, lat, lng, description)
SELECT
    s.id,
    v.type, v.label, v.lat, v.lng, v.description
FROM public.sites s
CROSS JOIN (VALUES
    ('toilet', 'Toilet 1',     7.2683, 80.5958, 'Public restroom near the Orchid House.'),
    ('toilet', 'Toilet 2',     7.2705, 80.5950, 'Public restroom near Palm Avenue.'),
    ('rest',   'Rest Point 1', 7.2695, 80.5943, 'Shaded seating area with benches.'),
    ('rest',   'Rest Point 2', 7.2708, 80.5963, 'Gazebo rest area near the exit pavilion.')
) AS v(type, label, lat, lng, description)
WHERE s.name = 'SGB Botanical Gardens';

-- ── Route (ordered waypoints via route_order JSON array of point IDs) ─────────
-- route_order stores point IDs in the correct walking sequence.
INSERT INTO public.routes (site_id, route_name, description, stops, route_order)
SELECT
    s.id,
    'Botanical Garden Main Tour',
    'A guided walk through the main highlights of the Royal Botanic Gardens: '
    'main entrance → Orchid House → Palm Avenue → exit pavilion.',
    '[]'::jsonb,
    (
        -- Build a JSON array of point IDs in the correct tour order
        SELECT jsonb_agg(p.id ORDER BY
            array_position(
                ARRAY['Start (Main Gate)', 'Orchid House', 'Palm Avenue', 'End (Exit Pavilion)'],
                p.name
            )
        )
        FROM public.points p
        WHERE p.site_id = s.id
          AND p.name IN ('Start (Main Gate)', 'Orchid House', 'Palm Avenue', 'End (Exit Pavilion)')
    )
FROM public.sites s
WHERE s.name = 'SGB Botanical Gardens';

-- ── Sample visitor questions ──────────────────────────────────────────────────
INSERT INTO public.questions (site_id, question)
SELECT s.id, q.question
FROM public.sites s
CROSS JOIN (VALUES
    ('What is the history of SGB Botanical Gardens?'),
    ('Which orchid species can I find in the Orchid House?'),
    ('How old are the palm trees on Palm Avenue?'),
    ('Are there any endangered plant species in the garden?'),
    ('What are the opening hours and entrance fees?'),
    ('Is there a café or restaurant inside the garden?'),
    ('Where is the nearest toilet?'),
    ('Where can I sit and rest for a while?')
) AS q(question)
WHERE s.name = 'SGB Botanical Gardens';

-- ── Verify inserted data ──────────────────────────────────────────────────────
SELECT tbl AS table_name, count AS records
FROM (
    SELECT 'sites'      AS tbl, COUNT(*)::text AS count
      FROM public.sites WHERE name = 'SGB Botanical Gardens'
    UNION ALL
    SELECT 'points', COUNT(*)::text
      FROM public.points
     WHERE site_id = (SELECT id FROM public.sites WHERE name = 'SGB Botanical Gardens')
    UNION ALL
    SELECT 'routes', COUNT(*)::text
      FROM public.routes
     WHERE site_id = (SELECT id FROM public.sites WHERE name = 'SGB Botanical Gardens')
    UNION ALL
    SELECT 'facilities', COUNT(*)::text
      FROM public.facilities
     WHERE site_id = (SELECT id FROM public.sites WHERE name = 'SGB Botanical Gardens')
    UNION ALL
    SELECT 'questions', COUNT(*)::text
      FROM public.questions
     WHERE site_id = (SELECT id FROM public.sites WHERE name = 'SGB Botanical Gardens')
) t;
