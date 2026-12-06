import database


def make_db(tmp_path):
    """Create a fresh database for each test."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)

    assert len(database.all_leads(db_file)) == 5
    assert len(database.query_all(db_file, "SELECT * FROM aircraft")) == 5


def test_find_aircraft_needs_exact_id(tmp_path):
    db_file = make_db(tmp_path)

    aircraft = database.find_aircraft(db_file, "AC100")
    assert aircraft["model"] == "Demo Light 7"
    assert database.find_aircraft(db_file, "AC10") is None


def test_sql_in_aircraft_id_is_only_text(tmp_path):
    db_file = make_db(tmp_path)

    result = database.find_aircraft(db_file, "AC100' OR '1'='1")
    assert result is None


def test_lookup_aircraft_filters_specifications(tmp_path):
    db_file = make_db(tmp_path)

    matches = database.lookup_aircraft(
        db_file,
        aircraft_type="light jet",
        min_seats=7,
        min_range_nm=1800,
    )
    assert [row["listing_id"] for row in matches] == ["AC100"]

    no_matches = database.lookup_aircraft(
        db_file,
        aircraft_type="heavy jet",
        min_range_nm=5000,
        max_price_usd=5000000,
    )
    assert no_matches == []


def test_change_request_waits_for_staff(tmp_path):
    db_file = make_db(tmp_path)

    number = database.add_change_request(db_file, "L100", "reviewing")

    request = database.find_request(db_file, number)

    assert request["status"] == "waiting"
    assert request["new_status"] == "reviewing"
    assert database.find_lead(db_file, "L100")["status"] == "new"
    assert len(database.waiting_requests(db_file)) == 1


def test_approval_changes_lead_only_once(tmp_path):
    db_file = make_db(tmp_path)

    number = database.add_change_request(db_file, "L100", "reviewing")

    assert database.approve_request(db_file, number) == (f"Request {number} approved.")
    assert database.find_lead(db_file, "L100")["status"] == "reviewing"
    assert database.find_request(db_file, number)["status"] == "approved"

    assert database.approve_request(db_file, number) == (
        f"Request {number} is already approved."
    )
    assert database.waiting_requests(db_file) == []


def test_rejection_does_not_change_lead(tmp_path):
    db_file = make_db(tmp_path)

    number = database.add_change_request(db_file, "L101", "reviewing")

    assert database.reject_request(db_file, number) == (f"Request {number} rejected.")
    assert database.find_lead(db_file, "L101")["status"] == "new"
    assert database.find_request(db_file, number)["status"] == "rejected"

    assert database.approve_request(db_file, number) == (
        f"Request {number} is already rejected."
    )


def test_leads_by_status_counts_leads(tmp_path):
    db_file = make_db(tmp_path)

    assert database.leads_by_status(db_file) == [
        {"status": "new", "leads": 3},
        {"status": "reviewing", "leads": 2},
    ]


def test_set_lead_max_price_changes_chosen_lead(tmp_path):
    db_file = make_db(tmp_path)

    database.set_lead_max_price(db_file, "L100", 8_000_000)

    assert database.find_lead(db_file, "L100")["max_price_usd"] == 8_000_000


def test_set_lead_max_price_leaves_other_leads_unchanged(tmp_path):
    db_file = make_db(tmp_path)

    database.set_lead_max_price(db_file, "L100", 8_000_000)

    assert database.find_lead(db_file, "L101")["max_price_usd"] == 12_000_000
