-- ============================================================================
-- SGB Botanical Gardens — Two additional demo routes
--   Route 2 »Heritage Walk«      South Gate → Heritage Pavilion (5 POIs)
--   Route 3 »Floral Discovery«   Floral Entrance → Meditation Pond (5 POIs)
--
-- Run AFTER seed_garden_data.sql has been applied.
-- Safe to re-run: deletes only the data created by this script.
-- The original «Botanical Garden Main Tour» is NOT touched.
-- ============================================================================

-- ── Clean previous runs (by name — main tour unaffected) ─────────────────────
DELETE FROM public.routes
  WHERE site_id = (SELECT id FROM public.sites WHERE name = 'SGB Botanical Gardens')
    AND route_name IN ('Heritage Walk', 'Floral Discovery');

DELETE FROM public.points
  WHERE site_id = (SELECT id FROM public.sites WHERE name = 'SGB Botanical Gardens')
    AND name IN (
      'South Gate',
      'Giant Bamboo Section',
      'Giant Java Fig Tree',
      'Spice Garden',
      'Heritage Pavilion',
      'Floral Entrance',
      'Rose Garden',
      'Glass House',
      'Japanese Garden',
      'Meditation Pond'
    );

DELETE FROM public.facilities
  WHERE site_id = (SELECT id FROM public.sites WHERE name = 'SGB Botanical Gardens')
    AND label IN (
      'Toilet - Heritage Walk',
      'Rest Area - Bamboo Grove',
      'Toilet - Glass House',
      'Rest Area - Meditation Pond'
    );

DELETE FROM public.questions
  WHERE site_id = (SELECT id FROM public.sites WHERE name = 'SGB Botanical Gardens')
    AND question IN (
      'What is the significance of the South Gate?',
      'How old is the Giant Bamboo clump?',
      'What spices can I smell in the Spice Garden?',
      'Tell me about the Giant Java Fig Tree.',
      'What is inside the Heritage Pavilion?',
      'What types of roses are in the Rose Garden?',
      'What plants are kept in the Glass House?',
      'What is the meaning behind the Japanese Garden design?',
      'Are there water lilies in the Meditation Pond?',
      'How long does the Floral Discovery route take?'
    );

-- ============================================================================
-- Route 2 — Heritage Walk (South Gate → Heritage Pavilion)
-- ============================================================================

-- ── Points ────────────────────────────────────────────────────────────────────
INSERT INTO public.points
    (site_id, name, description, tags, summary, image_url,
     lat, lng, beacon_radius_m, beacon_announcement)
SELECT
    s.id,
    v.name, v.description, v.tags::jsonb, v.summary, v.image_url,
    v.lat, v.lng, v.beacon_radius_m, v.beacon_announcement
FROM public.sites s
CROSS JOIN (VALUES
    (
        'South Gate',
        'The southern entrance to the gardens — a grand colonial stone arch flanked by two ancient Cannonball trees whose spectacular blooms grow directly from the trunk.',
        '["entrance","heritage","colonial","beacon"]',
        'Colonial stone arch gateway — starting point of the Heritage Walk.',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Peradeniya_Botanical_Garden_Royal_Botanic_Gardens_Sri_Lanka.jpg/640px-Peradeniya_Botanical_Garden.jpg',
        7.2665, 80.5938, 22.0,
        'Welcome to the South Gate and the beginning of the Heritage Walk. This colonial stone arch has welcomed visitors for over 150 years. Two ancient Cannonball trees stand guard on either side — listen for birdsong in their canopy.'
    ),
    (
        'Giant Bamboo Section',
        'A mature clump of Giant Bamboo, Dendrocalamus giganteus, estimated to be over 100 years old. Individual stems reach 25 to 30 metres in height and the clump spans nearly 20 metres across.',
        '["bamboo","plants","heritage","beacon"]',
        'A century-old Giant Bamboo clump — one of the largest in Asia.',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Peradeniya_Botanical_Garden_Royal_Botanic_Gardens_Sri_Lanka.jpg/640px-Peradeniya_Botanical_Garden.jpg',
        7.2672, 80.5952, 22.0,
        'You have reached the Giant Bamboo Section. The towering stems above you belong to Dendrocalamus giganteus — the world''s largest bamboo species. Listen for the gentle sound of the stems swaying in the breeze. This clump is over 100 years old.'
    ),
    (
        'Giant Java Fig Tree',
        'A magnificent Ficus benjamina estimated to be over 200 years old, its canopy spanning nearly 40 metres. Dense aerial roots have descended from the branches to form a natural colonnade of wooden pillars around the main trunk.',
        '["ancient","tree","heritage","beacon","landmark"]',
        'A 200-year-old Giant Fig with a 40-metre canopy — a living colonial monument.',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Peradeniya_Botanical_Garden_Royal_Botanic_Gardens_Sri_Lanka.jpg/640px-Peradeniya_Botanical_Garden.jpg',
        7.2678, 80.5960, 25.0,
        'You are standing beneath the Giant Java Fig Tree. This Ficus benjamina is estimated to be over 200 years old. Reach out carefully — the aerial roots hanging around you have grown down and formed natural wooden pillars over centuries.'
    ),
    (
        'Spice Garden',
        'A dedicated sensory garden showcasing Sri Lanka''s most famous spice plants: Ceylon cinnamon, nutmeg, cloves, cardamom, and black pepper. The scents, textures, and leaves can all be experienced up close with guide assistance.',
        '["spices","plants","heritage","sensory","beacon"]',
        'Sri Lanka''s historic spice collection — cinnamon, nutmeg, cloves and more.',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Peradeniya_Botanical_Garden_Royal_Botanic_Gardens_Sri_Lanka.jpg/640px-Peradeniya_Botanical_Garden.jpg',
        7.2688, 80.5968, 22.0,
        'You have reached the Spice Garden. The wonderful fragrances around you come from real spice plants — cinnamon, nutmeg, cloves, and cardamom. These plants were at the heart of the colonial spice trade that once made Sri Lanka the most sought-after island in the Indian Ocean.'
    ),
    (
        'Heritage Pavilion',
        'A Victorian-era colonial pavilion built in the 1880s with ornate ironwork columns and a terracotta-tiled roof. It has served as a rest point for botanists, colonial officials, and visitors alike for over 140 years. Carefully restored in 2003.',
        '["pavilion","heritage","colonial","landmark","beacon"]',
        'Historic Victorian pavilion from the 1880s — end point of the Heritage Walk.',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Peradeniya_Botanical_Garden_Royal_Botanic_Gardens_Sri_Lanka.jpg/640px-Peradeniya_Botanical_Garden.jpg',
        7.2695, 80.5975, 22.0,
        'You have reached the Heritage Pavilion and completed the Heritage Walk. This Victorian structure was built in the 1880s. Botanists, colonial officials, and visitors have rested here for over 140 years. You are standing in a piece of living history. Well done on completing the Heritage Walk.'
    )
) AS v(name, description, tags, summary, image_url, lat, lng, beacon_radius_m, beacon_announcement)
WHERE s.name = 'SGB Botanical Gardens';

-- ── Route record ─────────────────────────────────────────────────────────────
INSERT INTO public.routes (site_id, route_name, description, stops, route_order)
SELECT
    s.id,
    'Heritage Walk',
    'A living history journey through the colonial heritage of the Royal Botanic Gardens: '
    'South Gate → Giant Bamboo Section → Giant Java Fig Tree → Spice Garden → Heritage Pavilion. '
    'Estimated walking time 55 minutes.',
    '[]'::jsonb,
    (
        SELECT jsonb_agg(p.id ORDER BY
            array_position(
                ARRAY[
                    'South Gate',
                    'Giant Bamboo Section',
                    'Giant Java Fig Tree',
                    'Spice Garden',
                    'Heritage Pavilion'
                ],
                p.name
            )
        )
        FROM public.points p
        WHERE p.site_id = s.id
          AND p.name IN (
            'South Gate',
            'Giant Bamboo Section',
            'Giant Java Fig Tree',
            'Spice Garden',
            'Heritage Pavilion'
          )
    )
FROM public.sites s
WHERE s.name = 'SGB Botanical Gardens';

-- ============================================================================
-- Route 3 — Floral Discovery (Floral Entrance → Meditation Pond)
-- ============================================================================

-- ── Points ────────────────────────────────────────────────────────────────────
INSERT INTO public.points
    (site_id, name, description, tags, summary, image_url,
     lat, lng, beacon_radius_m, beacon_announcement)
SELECT
    s.id,
    v.name, v.description, v.tags::jsonb, v.summary, v.image_url,
    v.lat, v.lng, v.beacon_radius_m, v.beacon_announcement
FROM public.sites s
CROSS JOIN (VALUES
    (
        'Floral Entrance',
        'The flower garden gateway, marked by a fragrant living archway of climbing roses and jasmine trained over a wooden trellis. This sensory threshold introduces visitors to the Floral Discovery route.',
        '["entrance","flowers","floral","sensory","beacon"]',
        'Fragrant rose and jasmine archway — starting point of the Floral Discovery route.',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Peradeniya_Botanical_Garden_Royal_Botanic_Gardens_Sri_Lanka.jpg/640px-Peradeniya_Botanical_Garden.jpg',
        7.2668, 80.5932, 20.0,
        'Welcome to the Floral Entrance. You are beginning the Floral Discovery route. The fragrance around you comes from climbing roses and jasmine growing over a living archway. Let the scents guide you into a journey through the most colourful and fragrant corners of the gardens.'
    ),
    (
        'Rose Garden',
        'A beautifully maintained circular garden featuring over 50 varieties of hybrid tea roses arranged in colour-graduated beds around a central fountain. Ancient cultivars grow beside modern fragranced varieties in a living tapestry of scent and form.',
        '["roses","flowers","floral","sensory","beacon"]',
        'Over 50 rose varieties in circular colour beds around a central fountain.',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Peradeniya_Botanical_Garden_Royal_Botanic_Gardens_Sri_Lanka.jpg/640px-Peradeniya_Botanical_Garden.jpg',
        7.2675, 80.5942, 20.0,
        'You have reached the Rose Garden. Over 50 varieties of fragrant roses surround you, from pale cream and soft lemon to deep crimson and velvety purple. A small fountain at the centre creates a gentle trickling sound. The scent here is strongest in the morning.'
    ),
    (
        'Glass House',
        'An elegant Victorian greenhouse built in 1893, modelled on the Great Palm House at Kew Gardens in London. It houses rare temperate and alpine plants that cannot survive in Sri Lanka''s tropical outdoor climate, maintained in cool, misty conditions.',
        '["greenhouse","plants","heritage","floral","beacon"]',
        'Victorian glass and iron greenhouse from 1893 — rare temperate plants in cool, misty air.',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Peradeniya_Botanical_Garden_Royal_Botanic_Gardens_Sri_Lanka.jpg/640px-Peradeniya_Botanical_Garden.jpg',
        7.2683, 80.5950, 20.0,
        'You have reached the Glass House, a Victorian greenhouse built in 1893. Step inside and notice the change in temperature — it is cool and misty inside, housing rare alpine plants that could never survive tropical heat. The original iron framework from 1893 still supports the building.'
    ),
    (
        'Japanese Garden',
        'A contemplative Japanese-inspired garden created in 1986 as a gift from the Japan-Sri Lanka friendship association. It features raked gravel, stepping stones, a traditional wooden bridge, and carefully pruned bonsai-style shrubs following Karesansui dry landscape principles.',
        '["japanese","garden","peaceful","heritage","beacon"]',
        'Traditional Karesansui Japanese garden from 1986 — raked gravel, bridge, and shaped shrubs.',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Peradeniya_Botanical_Garden_Royal_Botanic_Gardens_Sri_Lanka.jpg/640px-Peradeniya_Botanical_Garden.jpg',
        7.2692, 80.5956, 20.0,
        'You have entered the Japanese Garden. This space was designed in the traditional Karesansui dry landscape style. Notice the sound of gravel underfoot, then the transition to stepping stones, and the wooden bridge. This garden was gifted by the Japan-Sri Lanka friendship association in 1986.'
    ),
    (
        'Meditation Pond',
        'A serene circular pond ringed by weeping willows whose long branches trail across the water surface, and sacred lotus plants that bloom throughout the year. The lotus was introduced by the Buddhist clergy of a nearby temple over a century ago.',
        '["pond","lotus","water","peaceful","floral","beacon"]',
        'Serene circular pond with sacred lotus and weeping willows — end of Floral Discovery.',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Peradeniya_Botanical_Garden_Royal_Botanic_Gardens_Sri_Lanka.jpg/640px-Peradeniya_Botanical_Garden.jpg',
        7.2700, 80.5962, 20.0,
        'You have reached the Meditation Pond and completed the Floral Discovery route. Sacred lotus flowers bloom on the still water. Weeping willow branches trail at the water''s edge. The pond has been here since 1912. Take a quiet breath and enjoy the peace — you have earned it.'
    )
) AS v(name, description, tags, summary, image_url, lat, lng, beacon_radius_m, beacon_announcement)
WHERE s.name = 'SGB Botanical Gardens';

-- ── Route record ─────────────────────────────────────────────────────────────
INSERT INTO public.routes (site_id, route_name, description, stops, route_order)
SELECT
    s.id,
    'Floral Discovery',
    'A sensory journey through the most fragrant and colourful corners of the gardens: '
    'Floral Entrance → Rose Garden → Glass House → Japanese Garden → Meditation Pond. '
    'Estimated walking time 50 minutes.',
    '[]'::jsonb,
    (
        SELECT jsonb_agg(p.id ORDER BY
            array_position(
                ARRAY[
                    'Floral Entrance',
                    'Rose Garden',
                    'Glass House',
                    'Japanese Garden',
                    'Meditation Pond'
                ],
                p.name
            )
        )
        FROM public.points p
        WHERE p.site_id = s.id
          AND p.name IN (
            'Floral Entrance',
            'Rose Garden',
            'Glass House',
            'Japanese Garden',
            'Meditation Pond'
          )
    )
FROM public.sites s
WHERE s.name = 'SGB Botanical Gardens';

-- ============================================================================
-- Facilities for new routes
-- ============================================================================
INSERT INTO public.facilities (site_id, type, label, lat, lng, description)
SELECT
    s.id,
    v.type, v.label, v.lat, v.lng, v.description
FROM public.sites s
CROSS JOIN (VALUES
    ('toilet', 'Toilet - Heritage Walk',      7.2685, 80.5970, 'Public restroom situated between the Spice Garden and Heritage Pavilion.'),
    ('rest',   'Rest Area - Bamboo Grove',     7.2673, 80.5955, 'Shaded bench seating area beneath the bamboo canopy, near the Giant Bamboo Section.'),
    ('toilet', 'Toilet - Glass House',         7.2684, 80.5948, 'Public restroom adjacent to the Glass House entrance on the Floral Discovery route.'),
    ('rest',   'Rest Area - Meditation Pond',  7.2701, 80.5960, 'Circular bench seating around the Meditation Pond — a peaceful resting spot at the route end.')
) AS v(type, label, lat, lng, description)
WHERE s.name = 'SGB Botanical Gardens';

-- ============================================================================
-- Sample questions for the two new routes
-- ============================================================================
INSERT INTO public.questions (site_id, question)
SELECT s.id, q.question
FROM public.sites s
CROSS JOIN (VALUES
    -- Heritage Walk
    ('What is the significance of the South Gate?'),
    ('How old is the Giant Bamboo clump?'),
    ('What spices can I smell in the Spice Garden?'),
    ('Tell me about the Giant Java Fig Tree.'),
    ('What is inside the Heritage Pavilion?'),
    -- Floral Discovery
    ('What types of roses are in the Rose Garden?'),
    ('What plants are kept in the Glass House?'),
    ('What is the meaning behind the Japanese Garden design?'),
    ('Are there water lilies in the Meditation Pond?'),
    ('How long does the Floral Discovery route take?')
) AS q(question)
WHERE s.name = 'SGB Botanical Gardens';

-- ============================================================================
-- Verification — expect: 3 routes, 5 Heritage Walk pts, 5 Floral Discovery pts
-- ============================================================================
SELECT tbl AS table_name, count AS records
FROM (
    SELECT 'routes (total)'           AS tbl, COUNT(*)::text AS count
      FROM public.routes
     WHERE site_id = (SELECT id FROM public.sites WHERE name = 'SGB Botanical Gardens')
    UNION ALL
    SELECT 'points - Heritage Walk', COUNT(*)::text
      FROM public.points
     WHERE site_id = (SELECT id FROM public.sites WHERE name = 'SGB Botanical Gardens')
       AND name IN ('South Gate','Giant Bamboo Section','Giant Java Fig Tree','Spice Garden','Heritage Pavilion')
    UNION ALL
    SELECT 'points - Floral Discovery', COUNT(*)::text
      FROM public.points
     WHERE site_id = (SELECT id FROM public.sites WHERE name = 'SGB Botanical Gardens')
       AND name IN ('Floral Entrance','Rose Garden','Glass House','Japanese Garden','Meditation Pond')
    UNION ALL
    SELECT 'facilities (total)', COUNT(*)::text
      FROM public.facilities
     WHERE site_id = (SELECT id FROM public.sites WHERE name = 'SGB Botanical Gardens')
    UNION ALL
    SELECT 'questions (total)', COUNT(*)::text
      FROM public.questions
     WHERE site_id = (SELECT id FROM public.sites WHERE name = 'SGB Botanical Gardens')
) t;
