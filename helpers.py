import re


def prompt(label, pattern=None, choices=None, required=True):
    while True:
        value = input(f"{label}: ").strip()
        if not value:
            if required:
                print("Required.")
            else:
                return None
        elif value.lower() == "x":
            return None
        elif pattern and not re.match(pattern, value):
            print(f"Invalid format.")
        elif choices and value not in choices:
            print(f"Must be one of: {', '.join(choices)}")
        else:
            return value


def get_destination(conn, prompt_text):
    while True:
        code = prompt(prompt_text, pattern=r"^[A-Z]{3}$", required=False)
        if code is None:
            return None
        row = conn.execute(
            "SELECT * FROM destination WHERE airport_code = ?", (
                code,)
        ).fetchone()
        if row:
            return row
        print(f"No destination found with airport code '{code}'.")


def get_flight(conn, prompt_text):
    while True:
        flight_number = prompt(
            prompt_text, pattern=r"^[A-Z]{2}\d{3}$", required=False)
        if flight_number is None:
            return None
        row = conn.execute(
            "SELECT * FROM flight WHERE flight_number = ?", (
                flight_number,)
        ).fetchone()
        if row:
            return row
        print(f"No flight number found with number '{flight_number}'.")


def get_pilot(conn, prompt_text):
    while True:
        pilot_licence = prompt(
            prompt_text, pattern=r"^ATP-[A-Z]{2}-\d{5}$", required=False)
        if pilot_licence is None:
            return None
        row = conn.execute(
            "SELECT * FROM pilot WHERE licence_number = ?", (
                pilot_licence,)
        ).fetchone()
        if row:
            return row
        print(f"No pilot found with number '{pilot_licence}'.")
