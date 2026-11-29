
CREATE TABLE IF NOT EXISTS leads (
    lead_id TEXT PRIMARY KEY,
    aircraft_type TEXT NOT NULL,
    min_year INTEGER NOT NULL,
    min_seats INTEGER NOT NULL,
    min_range_nm INTEGER NOT NULL,
    max_price_usd INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'new'
);

CREATE TABLE IF NOT EXISTS aircraft (
    listing_id TEXT PRIMARY KEY,
    model TEXT NOT NULL,
    aircraft_type TEXT NOT NULL,
    year INTEGER NOT NULL,
    seats INTEGER NOT NULL,
    range_nm INTEGER NOT NULL,
    price_usd INTEGER NOT NULL,
    availability TEXT NOT NULL DEFAULT 'unverified'
);

CREATE TABLE IF NOT EXISTS change_requests (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    lead_id TEXT NOT NULL,
    new_status TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting',
    FOREIGN KEY (lead_id) REFERENCES leads(lead_id)
);

INSERT OR IGNORE INTO leads
    (lead_id, aircraft_type, min_year, min_seats, min_range_nm, max_price_usd, status)
VALUES
    ('L100', 'light jet', 2015, 7, 1800, 7500000, 'new'),
    ('L101', 'midsize jet', 2012, 8, 2500, 12000000, 'new'),
    ('L102', 'heavy jet', 2010, 10, 4000, 25000000, 'reviewing'),
    ('L103', 'light jet', 2018, 6, 1500, 9000000, 'new'),
    ('L104', 'midsize jet', 2016, 9, 3000, 18000000, 'reviewing');

INSERT OR IGNORE INTO aircraft
    (listing_id, model, aircraft_type, year, seats, range_nm, price_usd, availability)
VALUES
    ('AC100', 'Demo Light 7', 'light jet', 2018, 8, 2050, 6900000, 'unverified'),
    ('AC101', 'Demo Midsize 9', 'midsize jet', 2016, 9, 3200, 14500000, 'unverified'),
    ('AC102', 'Demo Heavy 12', 'heavy jet', 2014, 12, 6100, 32000000, 'unverified'),
    ('AC103', 'Demo Light 6', 'light jet', 2020, 6, 1750, 8200000, 'unverified'),
    ('AC104', 'Demo Midsize 10', 'midsize jet', 2019, 10, 3600, 19500000, 'unverified');