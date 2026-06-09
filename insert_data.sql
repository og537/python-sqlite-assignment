-- (Anthropic Claude (pers. comm.) 7 Jun 2026).

INSERT INTO destination (city, country, airport_code, airport_name, timezone) VALUES
    ('London',        'United Kingdom', 'LHR', 'Heathrow Airport',              'Europe/London'),
    ('New York',      'United States',  'JFK', 'John F. Kennedy Intl Airport',  'America/New_York'),
    ('Dubai',         'UAE',            'DXB', 'Dubai International Airport',   'Asia/Dubai'),
    ('Tokyo',         'Japan',          'NRT', 'Narita International Airport',  'Asia/Tokyo'),
    ('Sydney',        'Australia',      'SYD', 'Sydney Kingsford Smith Airport','Australia/Sydney'),
    ('Paris',         'France',         'CDG', 'Charles de Gaulle Airport',     'Europe/Paris'),
    ('Singapore',     'Singapore',      'SIN', 'Changi Airport',                'Asia/Singapore'),
    ('Toronto',       'Canada',         'YYZ', 'Toronto Pearson Intl Airport',  'America/Toronto'),
    ('Frankfurt',     'Germany',        'FRA', 'Frankfurt Airport',             'Europe/Berlin'),
    ('Cape Town',     'South Africa',   'CPT', 'Cape Town International Airport','Africa/Johannesburg'),
    ('Los Angeles',   'United States',  'LAX', 'Los Angeles Intl Airport',      'America/Los_Angeles'),
    ('Amsterdam',     'Netherlands',    'AMS', 'Amsterdam Airport Schiphol',    'Europe/Amsterdam'),
    ('Hong Kong',     'China',          'HKG', 'Hong Kong International Airport','Asia/Hong_Kong'),
    ('Nairobi',       'Kenya',          'NBO', 'Jomo Kenyatta Intl Airport',    'Africa/Nairobi'),
    ('São Paulo',     'Brazil',         'GRU', 'Guarulhos International Airport','America/Sao_Paulo');

INSERT INTO pilot (first_name, last_name, licence_number, nationality, experience_years) VALUES
    ('James',    'Carter',    'ATP-UK-10042', 'British',    18),
    ('Sofia',    'Marino',    'ATP-IT-20831', 'Italian',    12),
    ('Ahmed',    'Al-Rashid', 'ATP-AE-30567', 'Emirati',   22),
    ('Yuki',     'Tanaka',    'ATP-JP-40293', 'Japanese',  15),
    ('Claire',   'Dubois',    'ATP-FR-50184', 'French',     9),
    ('Ethan',    'Brooks',    'ATP-US-60749', 'American',  20),
    ('Priya',    'Nair',      'ATP-IN-70362', 'Indian',    14),
    ('Lars',     'Eriksson',  'ATP-SE-80115', 'Swedish',    7),
    ('Fatima',   'Hassan',    'ATP-KE-90428', 'Kenyan',    11),
    ('Marco',    'Ferreira',  'ATP-BR-10573', 'Brazilian', 16),
    ('Hannah',   'Müller',    'ATP-DE-11234', 'German',    10),
    ('Chen',     'Wei',       'ATP-CN-12891', 'Chinese',   19),
    ('Olivia',   'Thompson',  'ATP-AU-13456', 'Australian', 8),
    ('Rafael',   'Ortega',    'ATP-ES-14027', 'Spanish',   13),
    ('Aiko',     'Suzuki',    'ATP-JP-15603', 'Japanese',   6);

-- Times are UTC, expressed relative to 'now' so they stay relevant on any run date.
-- completed/cancelled flights are in the past; scheduled/delayed are in the future.
INSERT INTO flight (flight_number, origin_id, destination_id, departure_time, arrival_time, status, aircraft_type) VALUES
    -- completed: departed yesterday
    ('NX101',  8,  2,
        datetime('now', 'start of day', '-1 day',  '+16 hours'),
        datetime('now', 'start of day', '-1 day',  '+17 hours', '+30 minutes'),
        'completed', 'Airbus A220'),                                            -- YYZ→JFK  1h30m

    -- completed: departed 3 days ago
    ('NX102',  5,  7,
        datetime('now', 'start of day', '-3 days', '+9 hours',  '+15 minutes'),
        datetime('now', 'start of day', '-3 days', '+17 hours', '+15 minutes'),
        'completed', 'Boeing 787'),                                             -- SYD→SIN  8h00m

    -- cancelled: was due 5 days ago
    ('NX103', 13,  4,
        datetime('now', 'start of day', '-5 days', '+1 hour',   '+10 minutes'),
        datetime('now', 'start of day', '-5 days', '+5 hours',  '+10 minutes'),
        'cancelled', 'Boeing 777'),                                             -- HKG→NRT  4h00m

    -- scheduled: tomorrow
    ('NX104',  1,  2,
        datetime('now', 'start of day', '+1 day',  '+8 hours'),
        datetime('now', 'start of day', '+1 day',  '+15 hours', '+30 minutes'),
        'scheduled', 'Boeing 777'),                                             -- LHR→JFK  7h30m

    -- scheduled: +2 days
    ('NX105',  9,  6,
        datetime('now', 'start of day', '+2 days', '+6 hours'),
        datetime('now', 'start of day', '+2 days', '+7 hours',  '+20 minutes'),
        'scheduled', 'Airbus A320'),                                            -- FRA→CDG  1h20m

    -- delayed: +3 days (status captures the delay, times show planned schedule)
    ('NX106',  7,  3,
        datetime('now', 'start of day', '+3 days', '+22 hours'),
        datetime('now', 'start of day', '+4 days', '+5 hours'),
        'delayed', 'Airbus A350'),                                              -- SIN→DXB  7h00m

    -- scheduled: +4 days
    ('NX107',  3,  4,
        datetime('now', 'start of day', '+4 days', '+14 hours', '+30 minutes'),
        datetime('now', 'start of day', '+5 days'),
        'scheduled', 'Airbus A380'),                                            -- DXB→NRT  9h30m

    -- scheduled: +5 days
    ('NX108',  2, 11,
        datetime('now', 'start of day', '+5 days', '+7 hours',  '+45 minutes'),
        datetime('now', 'start of day', '+5 days', '+13 hours', '+15 minutes'),
        'scheduled', 'Boeing 737'),                                             -- JFK→LAX  5h30m

    -- scheduled: +6 days
    ('NX109',  6,  1,
        datetime('now', 'start of day', '+6 days', '+10 hours', '+20 minutes'),
        datetime('now', 'start of day', '+6 days', '+11 hours', '+35 minutes'),
        'scheduled', 'Airbus A320'),                                            -- CDG→LHR  1h15m

    -- delayed: +7 days
    ('NX110', 15,  8,
        datetime('now', 'start of day', '+7 days', '+18 hours', '+30 minutes'),
        datetime('now', 'start of day', '+8 days', '+4 hours',  '+30 minutes'),
        'delayed', 'Boeing 767'),                                               -- GRU→YYZ  10h00m

    -- scheduled: +8 days (overnight)
    ('NX111', 14,  3,
        datetime('now', 'start of day', '+8 days', '+23 hours', '+55 minutes'),
        datetime('now', 'start of day', '+9 days', '+4 hours',  '+25 minutes'),
        'scheduled', 'Boeing 787'),                                             -- NBO→DXB  4h30m

    -- scheduled: +9 days
    ('NX112', 10,  1,
        datetime('now', 'start of day', '+9 days', '+11 hours'),
        datetime('now', 'start of day', '+9 days', '+22 hours'),
        'scheduled', 'Airbus A340'),                                            -- CPT→LHR  11h00m

    -- scheduled: +10 days
    ('NX113', 12,  9,
        datetime('now', 'start of day', '+10 days', '+7 hours', '+5 minutes'),
        datetime('now', 'start of day', '+10 days', '+8 hours', '+20 minutes'),
        'scheduled', 'Airbus A330'),                                            -- AMS→FRA  1h15m

    -- scheduled: +11 days
    ('NX114',  4, 13,
        datetime('now', 'start of day', '+11 days', '+13 hours'),
        datetime('now', 'start of day', '+11 days', '+17 hours'),
        'scheduled', 'Boeing 787'),                                             -- NRT→HKG  4h00m

    -- scheduled: +12 days (overnight)
    ('NX115', 11,  5,
        datetime('now', 'start of day', '+12 days', '+20 hours'),
        datetime('now', 'start of day', '+13 days', '+11 hours'),
        'scheduled', 'Boeing 777');                                             -- LAX→SYD  15h00m

-- Flight-pilot assignments match the flight insertion order above.
-- flight_id order: NX101=1, NX102=2, NX103=3, NX104=4, NX105=5, NX106=6,
--                  NX107=7, NX108=8, NX109=9, NX110=10, NX111=11, NX112=12,
--                  NX113=13, NX114=14, NX115=15
INSERT INTO flight_pilot (flight_id, pilot_id, role) VALUES
    (1,  8, 'captain'),   (1, 13, 'co-pilot'),  -- NX101
    (2,  5, 'captain'),   (2,  6, 'co-pilot'),  -- NX102
    (3, 12, 'captain'),   (3,  4, 'co-pilot'),  -- NX103
    (4,  1, 'captain'),   (4,  2, 'co-pilot'),  -- NX104
    (5, 11, 'captain'),   (5,  8, 'co-pilot'),  -- NX105
    (6,  7, 'captain'),   (6,  9, 'co-pilot'),  -- NX106
    (7,  3, 'captain'),   (7,  4, 'co-pilot'),  -- NX107
    (8,  6, 'captain'),   (8, 10, 'co-pilot'),  -- NX108
    (9,  2, 'captain'),   (9,  5, 'co-pilot'),  -- NX109
    (10, 10, 'captain'),  (10, 7, 'co-pilot'),  -- NX110
    (11,  9, 'captain'),  (11, 15, 'co-pilot'), -- NX111
    (12, 14, 'captain'),  (12,  1, 'co-pilot'), -- NX112
    (13, 11, 'captain'),  (13,  2, 'co-pilot'), -- NX113
    (14,  4, 'captain'),  (14, 15, 'co-pilot'), -- NX114
    (15,  6, 'captain'),  (15,  3, 'co-pilot'); -- NX115
