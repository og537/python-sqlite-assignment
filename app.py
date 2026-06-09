import sqlite3
import sys
from tabulate import tabulate

from helpers import prompt, get_destination, get_flight, get_pilot

# Set constants
DB_FILE = "flight_management.db"
SCHEMA_FILE = "create_schema.sql"
INSERT_FILE = "insert_data.sql"
FLIGHT_STATUS = ["scheduled", "delayed", "cancelled", "completed"]
PILOT_ROLES = ["captain", "co-pilot"]

# Database connection
# =============================================================================


def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    # SQLite doesn't enforce foreign key constraints by default PRAGMA foreign_keys = ON enables
    # enforcement for this connection
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with open(SCHEMA_FILE, "r") as f:
        create_sql = f.read()

    with open(INSERT_FILE, "r") as f:
        insert_sql = f.read()

    # Split CREATE TABLE/VIEW from INSERT so seed data only runs once.
    create, insert = [], []
    for statement in create_sql.split(";"):
        stripped = statement.strip()
        if not stripped:
            continue
        (insert if stripped.upper().startswith(
            "INSERT") else create).append(stripped)

    with get_connection() as conn:
        conn.executescript(";".join(create))
        # Confirm tables successfully created
        row = conn.execute("SELECT COUNT(*) FROM destination").fetchone()
        if row[0] == 0:
            conn.executescript(insert_sql)

# Flight operations
# =============================================================================


def add_flight(conn):
    """Add a new flight record."""
    print("\n--- Add New Flight (enter x in any input to cancel) ---")

    flight_number = prompt(
        "Enter the flight number (e.g. NX503)",
        pattern=r"^[A-Z]{2}\d{3}$")
    if flight_number is None:
        return
    origin = get_destination(conn, "Enter the origin airport code")
    if origin is None:
        return
    else:
        origin_id = origin["destination_id"]
    destination = get_destination(
        conn, "Enter the destination airport code")
    if destination is None:
        return
    else:
        destination_id = destination["destination_id"]
    departure_time = prompt("Enter the departure time (YYYY-MM-DD HH:MM)",
                            pattern=r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$")
    if departure_time is None:
        return
    arrival_time = prompt("Enter the arrival time (YYYY-MM-DD HH:MM)",
                          pattern=r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$")
    if arrival_time is None:
        return
    status = prompt("Enter the flight status [scheduled,delayed,cancelled,completed]",
                    choices={"scheduled", "delayed", "cancelled",
                             "completed"})
    if status is None:
        return
    aircraft_type = prompt("Enter the aircraft type")
    if aircraft_type is None:
        return

    try:
        conn.execute(
            """
            INSERT INTO flight (flight_number, origin_id, destination_id,
            departure_time, arrival_time, status, aircraft_type)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (flight_number, origin_id, destination_id, departure_time,
             arrival_time, status, aircraft_type)
        )
        conn.commit()
        print(f"--- Flight {flight_number} successfully added ---")
    except sqlite3.IntegrityError:
        print(f"Flight number '{flight_number}' already exists.")
    except sqlite3.Error as e:
        print(f"Database error: {e}")


def view_flights(conn):
    """Retrieve flights filtered by destination, status, or departure date."""
    print("\n--- View Flights ---")
    print("Enter any combination of origin code, destination code, flight status, and/or departure time to filter results. Or leave blank to return all filghts.")

    origin = prompt("Origin airport code:      ",
                    pattern=r"^[A-Z]{3}$", required=False) or None
    destination = prompt("Destination airport code: ",
                         pattern=r"^[A-Z]{3}$", required=False) or None
    status = prompt("Status:                   ",
                    choices=FLIGHT_STATUS, required=False) or None
    date = prompt("Departure date (YYYY-MM-DD): ",
                  pattern=r"^\d{4}-\d{2}-\d{2}", required=False) or None

    conditions, params = [], []
    if origin:
        conditions.append("origin_code = ?")
        params.append(origin)
    if destination:
        conditions.append("destination_code = ?")
        params.append(destination)
    if status:
        conditions.append("status = ?")
        params.append(status)
    if date:
        conditions.append("departure_time LIKE ?")
        params.append(date + "%")

    sql = "SELECT * FROM v_flight_details"
    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    try:
        rows = conn.execute(sql, params).fetchall()
        output_str = ", ".join(params)
        if len(params) > 0:
            print(f"\n--- Flights for {output_str} ---")
        else:
            print("\n--- All flights ---")
        print(
            tabulate(rows, headers=rows[0].keys(), tablefmt="rounded_outline"))
    except sqlite3.Error as e:
        print(f"Database error: {e}")


def update_flight(conn):
    """Update departure time or status for a flight."""
    print("\n--- Update Flight ---")
    flight = get_flight(conn, "Enter the flight number (e.g. NX103)")

    if flight is None:
        return
    else:
        flight_number = flight["flight_number"]

    print("Update:")
    print("  1. Departure time")
    print("  2. Status")
    print("  x. Cancel")
    choice = prompt("Choice", choices=["1", "2", "x"])

    if choice == "1":
        new_time = prompt("Enter new departure time (YYYY-MM-DD HH:MM)",
                          pattern=r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$")
        try:
            conn.execute(
                """
                UPDATE flight SET departure_time = ? WHERE flight_number = ?
                """,
                (new_time, flight_number)
            )
            conn.commit()
            print(
                f"--- Flight {flight_number} departure time successfully updated to {new_time} ---")
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return
    elif choice == "2":
        new_status = prompt("Enter new flight status", choices=FLIGHT_STATUS)
        try:
            conn.execute(
                """
                UPDATE flight SET status = ? WHERE flight_number = ?
                """,
                (new_status, flight_number)
            )
            conn.commit()
            print(
                f"--- Flight {flight_number} status successfully updated to {new_status} ---")
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return
    elif choice is None:
        return
    else:
        print("Invalid choice.")


# Pilot operations
# =============================================================================

def assign_pilot(conn):
    """Assign a pilot to a flight."""
    print("\n--- Assign Pilot to Flight ---")
    flight = get_flight(conn, "Enter the flight number (e.g. NX103)")

    if flight is None:
        return
    else:
        flight_id = flight["flight_id"]
        flight_number = flight["flight_number"]

    pilot = get_pilot(conn, "Enter the pilot licence (e.g. ATP-UK-10042)")

    if pilot is None:
        return
    else:
        pilot_id = pilot["pilot_id"]
        pilot_licence = pilot["licence_number"]
        pilot_name = pilot["first_name"] + " " + pilot["last_name"]

    pilot_role = prompt("Enter the pilot's role", choices=PILOT_ROLES)

    try:
        conn.execute(
            """
            INSERT INTO flight_pilot (flight_id, pilot_id, role) VALUES (?, ?, ?)
            """,
            (flight_id, pilot_id, pilot_role)
        )
        conn.commit()
        print(
            f"--- Pilot {pilot_name} with licence {pilot_licence} successfully assigned to flight {flight_number} ---")
    except sqlite3.IntegrityError:
        print(
            f"Pilot with licence {pilot_licence} is already assigned to this flight.")
    except sqlite3.Error as e:
        print(f"Database error: {e}")


def view_pilot_roster(conn):
    """Display info about all pilots on roster."""
    print(f"\n--- Pilot Roster ---")
    try:
        rows = conn.execute(
            """
            SELECT * FROM pilot
            """
        ).fetchall()
        print(
            tabulate(rows, headers=rows[0].keys(), tablefmt="rounded_outline"))
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return
    if not rows:
        print(f"No pilot records found.")
        return


def view_pilot_schedule(conn):
    """Display all flights assigned to a pilot."""
    print("\n--- View Pilot Schedule ---")
    pilot = get_pilot(
        conn, "Enter the pilot's licence number (e.g. ATP-UK-10042)")

    if pilot is None:
        return
    else:
        pilot_licence = pilot["licence_number"]
        pilot_name = pilot["first_name"] + " " + pilot["last_name"]
    try:
        rows = conn.execute(
            """
            SELECT * FROM v_pilot_schedule WHERE licence_number = ?
            """,
            (pilot_licence,)
        ).fetchall()
        print(
            f"\n--- Schedule for pilot {pilot_name} with licence {pilot_licence} ---")
        print(
            tabulate(rows, headers=rows[0].keys(), tablefmt="rounded_outline"))
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return
    if not rows:
        print(f"No schedule found for pilot with licence {pilot_licence}.")
        return

# Destination operations
# =============================================================================


def view_destinations(conn):
    """List all destinations."""
    print("\n--- Destinations ---")
    try:
        rows = conn.execute(
            """
            SELECT * FROM destination
            """
        ).fetchall()
        print(
            tabulate(rows, headers=rows[0].keys(), tablefmt="rounded_outline"))
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return

    if not rows:
        print(f"No destination information found.")
        return


def update_destination(conn):
    """Update destination information."""
    print("\n--- Update Destination ---")

    destination = get_destination(
        conn, "Enter the destination airport code")

    if destination is None:
        return
    else:
        destination_id = destination["destination_id"]

    print("Update:")
    print("  1. City")
    print("  2. Airport name")
    print("  3. Timezone")
    print("  x. Cancel")
    choice = prompt("Choice", choices=["1", "2", "3", "x"])

    if choice == "1":
        new_city = prompt("Enter the new city name")

        if new_city is None:
            return

        try:
            conn.execute(
                """
                UPDATE destination SET city = ? WHERE destination_id = ?
                """,
                (new_city, destination_id)
            )
            print(f"--- {destination["airport_code"]} city updated to {new_city} ---")
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return

    elif choice == "2":
        new_airport_name = prompt("Enter the new airport name")

        if new_airport_name is None:
            return

        try:
            conn.execute(
                """
                UPDATE destination SET airport_name = ? WHERE destination_id = ?
                """,
                (new_airport_name, destination_id)
            )
            print(f"--- {destination["airport_code"]}  updated to {new_airport_name} ---")
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return

    elif choice == "3":
        new_timezone = prompt("Enter the new timezone")

        if new_timezone is None:
            return

        try:
            conn.execute(
                """
                UPDATE destination SET airport_name = ? WHERE destination_id = ?
                """,
                (new_timezone, destination_id)
            )
            print(f"--- {destination["airport_code"]} timezone updated to {new_timezone} ---")
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return
    elif choice is None:
        return
    else:
        print("Invalid choice.")


# Summary / aggregate queries
# =============================================================================

def flights_per_destination(conn):
    """Show the number of flights arriving at each destination."""
    print("\n--- Flights per Destination ---")
    try:
        rows = conn.execute(
            """
            SELECT d.city, COUNT(*) AS flight_count
            FROM flight f
            JOIN destination d ON f.destination_id = d.destination_id
            GROUP BY d.destination_id
            ORDER BY flight_count DESC
            """
        ).fetchall()
        print(
            tabulate(rows, headers=rows[0].keys(), tablefmt="rounded_outline"))
    except sqlite3.Error as e:
        print(f"Database error: {e}")


def flights_per_pilot(conn):
    """Show the number of flights assigned to each pilot."""
    print("\n--- Flights per Pilot ---")
    try:
        rows = conn.execute(
            """
            SELECT p.first_name || ' ' || p.last_name AS pilot_name, COUNT(*) AS flight_count
            FROM flight_pilot fp
            JOIN pilot p ON fp.pilot_id = p.pilot_id
            GROUP BY fp.pilot_id
            ORDER BY flight_count DESC
            """
        ).fetchall()
        print(
            tabulate(rows, headers=rows[0].keys(), tablefmt="rounded_outline"))
    except sqlite3.Error as e:
        print(f"Database error: {e}")


# Menu
# =============================================================================

MENU = [
    ("Add a new flight",                add_flight),
    ("View flights by criteria",        view_flights),
    ("Update flight information",       update_flight),
    ("Assign pilot to flight",          assign_pilot),
    ("View pilot roster",              view_pilot_roster),
    ("View pilot schedule",             view_pilot_schedule),
    ("View destinations",               view_destinations),
    ("Update destination information",  update_destination),
    ("Flights per destination (summary)", flights_per_destination),
    ("Flights per pilot (summary)",     flights_per_pilot),
    ("Exit",                            None),
]


def print_menu(choices):
    print("\n========= Flight Management System =========")
    for i, (label, _) in enumerate(MENU):
        print(f"  {choices[i]}. {label}")
    print("============================================")

# Main application loop
# ============================================================================


def run():
    init_db()
    with get_connection() as conn:
        while True:
            choices = [
                str(x+1) for x, _ in enumerate(MENU)][:-1]
            choices.append("x")
            print_menu(choices)
            raw_input = prompt("Select option", choices=choices)
            if raw_input is None:
                label, handler = MENU[-1]
            else:
                idx = int(raw_input) - 1
                label, handler = MENU[idx]
            if handler is None:
                print("Goodbye.")
                sys.exit(0)
            try:
                handler(conn)
            except NotImplementedError:
                print(f"[{label}] not yet implemented.")
            except sqlite3.Error as e:
                print(f"Database error: {e}")


if __name__ == "__main__":
    run()
