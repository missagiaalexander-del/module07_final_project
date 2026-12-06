# database.py
# Author: Alexander R. Missagia

import sqlite3

def reset_database(db_file):
    """Rebuild the database with the sample data."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS leads")
    conn.execute("DROP TABLE IF EXISTS aircraft")
    conn.commit()
    conn.close()

    create_tables(db_file)

def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_aircraft(db_file, listing_id):
    """Find one aircraft by listing its exact ID"""
    return query_one(
        db_file,
        "SELECT * FROM aircraft WHERE listing_id = ?",
        (listing_id,),
    )


def find_lead(db_file, lead_id):
    """Find one lookup request by its exact ID"""
    return query_one(
        db_file,
        "SELECT * FROM leads WHERE lead_id = ?",
        (lead_id,),
    )


def lookup_aircraft(
    db_file,
    aircraft_type=None,
    min_year=None,
    min_seats=None,
    min_range_nm=None,
    max_price_usd=None,
):
    """Return aircraft matching the supplied specifications."""
    sql = "SELECT * FROM aircraft WHERE 1 = 1"
    values = []

    if aircraft_type is not None:
        sql += " AND aircraft_type = ?"
        values.append(aircraft_type)

    if min_year is not None:
        sql += " AND year >= ?"
        values.append(min_year)

    if min_seats is not None:
        sql += " AND seats >= ?"
        values.append(min_seats)

    if min_range_nm is not None:
        sql += " AND range_nm >= ?"
        values.append(min_range_nm)

    if max_price_usd is not None:
        sql += " AND price_usd <= ?"
        values.append(max_price_usd)

    return query_all(db_file, sql, tuple(values))


def add_change_request(db_file, lead_id, new_status):
    """Create a pending status-change request."""
    if find_lead(db_file, lead_id) is None:
        return None

    return change(
        db_file,
        """INSERT INTO change_requests (lead_id, new_status, status)
        VALUES (?, ?, 'waiting')""",
        (lead_id, new_status),
    )


def waiting_requests(db_file):
    """Return all pending status-change requests."""
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = ?",
        ("waiting",),
    )


def find_request(db_file, number):
    """Return one change request by its number."""
    return query_one(
        db_file,
        "SELECT * FROM change_requests WHERE number = ?",
        (number,),
    )


def approve_request(db_file, number):
    """Approve a waiting request and update its lead once."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row

    try:
        with conn:
            conn.execute("BEGIN IMMEDIATE")

            request = conn.execute(
                "SELECT * FROM change_requests WHERE number = ?",
                (number,),
            ).fetchone()

            if request is None:
                return f"There is no request {number}."

            if request["status"] != "waiting":
                return f"Request {number} is already {request['status']}."

            conn.execute(
                "UPDATE leads SET status = ? WHERE lead_id = ?",
                (request["new_status"], request["lead_id"]),
            )

            conn.execute(
                "UPDATE change_requests SET status = 'approved' WHERE number = ?",
                (number,),
            )

        return f"Request {number} approved."
    finally:
        conn.close()


def reject_request(db_file, number):
    """Reject a waiting request without changing the lead."""
    request = find_request(db_file, number)

    if request is None:
        return f"There is no request {number}."

    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."

    change(
        db_file,
        "UPDATE change_requests SET status = 'rejected' WHERE number = ? AND status = 'waiting'",
        (number,),
    )

    return f"Request {number} rejected."


def all_leads(db_file):
    """Return all staff-entered aircraft search requests."""
    return query_all(db_file, "SELECT * FROM leads ORDER BY lead_id")

def leads_by_status(db_file):
    """Return how many leads have each status."""
    sql = (
        "SELECT status, COUNT(*) AS leads FROM leads "
        "GROUP BY status ORDER BY status"
    )
    return query_all(db_file, sql)


def set_lead_max_price(db_file, lead_id, max_price_usd):
    """Set the maximum budget for one lead."""
    change(
        db_file,
        "UPDATE leads SET max_price_usd = ? WHERE lead_id = ?",
        (max_price_usd, lead_id),
    )

def all_aircraft(db_file):
    """Return aircraft records for the Staff view."""
    return query_all(db_file, "SELECT * FROM aircraft ORDER BY listing_id")