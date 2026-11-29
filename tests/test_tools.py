import database
from tools import AircraftTools


def make_tools(tmp_path):
    """Create aircraft tools with a fresh test database."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return AircraftTools(db_file)


def customer(text):
    """Create a conversation containing one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_finds_matching_aircraft(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "lookup_aircraft",
        {
            "aircraft_type": "light jet",
            "min_seats": 7,
            "min_range_nm": 1800,
        },
        customer("Find a light jet with 7 seats and 1800 nm range."),
    )

    assert "Demo Light 7" in reply
    assert "unverified" in reply
    assert "Demo Light 6" not in reply


def test_lookup_refuses_invented_specifications(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "lookup_aircraft",
        {
            "aircraft_type": "light jet",
            "min_seats": 7,
            "min_range_nm": 5000,
        },
        customer("Find a light jet with 7 seats."),
    )

    assert "has not provided min_range_nm" in reply


def test_status_change_waits_for_staff(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "request_lead_status_change",
        {"lead_id": "L100", "new_status": "reviewing"},
        customer("Please change L100 to reviewing."),
    )

    assert "sent to staff" in reply
    assert database.find_lead(tools.db_file, "L100")["status"] == "new"

    requests = database.waiting_requests(tools.db_file)
    assert len(requests) == 1
    assert requests[0]["status"] == "waiting"


def test_made_up_lead_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "request_lead_status_change",
        {"lead_id": "L101", "new_status": "reviewing"},
        customer("Please change L100 to reviewing."),
    )

    assert "has not given that lead ID" in reply
    assert database.waiting_requests(tools.db_file) == []


def test_missing_status_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "request_lead_status_change",
        {"lead_id": "L100"},
        customer("Change L100."),
    )

    assert "both required" in reply
    assert database.waiting_requests(tools.db_file) == []


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "negotiate_price",
        {"listing_id": "AC100"},
        customer("Negotiate the price of AC100."),
    )

    assert "There is no tool named negotiate_price" in reply


def test_check_request_requires_customer_number(tmp_path):
    tools = make_tools(tmp_path)

    number = database.add_change_request(tools.db_file, "L100", "reviewing")

    refused = tools.run(
        "check_request",
        {"number": str(number)},
        customer("What is the status of my request?"),
    )
    assert "has not given that request number" in refused

    allowed = tools.run(
        "check_request",
        {"number": str(number)},
        customer(f"What is the status of request {number}?"),
    )
    assert "waiting" in allowed

def test_aircraft_category_alias(tmp_path):
    """Verify that 'light' correctly matches the 'light jet' category."""
    tools = make_tools(tmp_path)

    reply = tools.run(
        "lookup_aircraft",
        {
            "aircraft_type": "light",
            "min_seats": 7,
            "min_range_nm": 1800,
        },
        customer(
            "Find a light jet with at least 7 seats and "
            "1800 nautical miles of range."
        ),
    )

    assert "AC100" in reply
    assert "Demo Light 7" in reply
    assert "unverified" in reply
    assert "Demo Light 6" not in reply
