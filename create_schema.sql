CREATE TABLE IF NOT EXISTS destination (
    destination_id INTEGER PRIMARY KEY AUTOINCREMENT,
    city TEXT NOT NULL,
    country TEXT NOT NULL,
    airport_code TEXT NOT NULL UNIQUE,
    airport_name TEXT NOT NULL,
    timezone TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pilot (
    pilot_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    licence_number TEXT NOT NULL UNIQUE,
    nationality TEXT NOT NULL,
    experience_years INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS flight (
    flight_id INTEGER PRIMARY KEY AUTOINCREMENT,
    flight_number TEXT NOT NULL UNIQUE,
    origin_id INTEGER NOT NULL,
    destination_id INTEGER NOT NULL,
    departure_time TEXT NOT NULL,
    arrival_time TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('scheduled', 'delayed', 'cancelled', 'completed')),
    aircraft_type TEXT NOT NULL,
    FOREIGN KEY (origin_id) REFERENCES destination(destination_id),
    FOREIGN KEY (destination_id) REFERENCES destination(destination_id)
);

CREATE TABLE IF NOT EXISTS flight_pilot (
    assignment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    flight_id INTEGER NOT NULL,
    pilot_id INTEGER NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('captain', 'co-pilot')),
    FOREIGN KEY (flight_id) REFERENCES flight(flight_id),
    FOREIGN KEY (pilot_id) REFERENCES pilot(pilot_id),
    UNIQUE (flight_id, pilot_id)
);

CREATE VIEW IF NOT EXISTS v_flight_details AS
SELECT
    f.flight_id,
    f.flight_number,
    o.city         AS origin_city,
    o.airport_code AS origin_code,
    d.city         AS destination_city,
    d.airport_code AS destination_code,
    f.departure_time,
    f.arrival_time,
    f.status,
    f.aircraft_type
FROM flight f
JOIN destination o ON f.origin_id = o.destination_id
JOIN destination d ON f.destination_id = d.destination_id;

CREATE VIEW IF NOT EXISTS v_pilot_schedule AS
SELECT
    p.pilot_id,
    p.first_name || ' ' || p.last_name AS pilot_name,
    p.licence_number,
    fp.role,
    f.flight_number,
    o.city         AS origin_city,
    d.city         AS destination_city,
    f.departure_time,
    f.arrival_time,
    f.status
FROM flight_pilot fp
JOIN pilot p       ON fp.pilot_id = p.pilot_id
JOIN flight f      ON fp.flight_id = f.flight_id
JOIN destination o ON f.origin_id = o.destination_id
JOIN destination d ON f.destination_id = d.destination_id;
