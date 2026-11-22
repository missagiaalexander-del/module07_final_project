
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