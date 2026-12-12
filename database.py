"""SQLite setup and connection helpers for Wellampitiya Rest."""

from pathlib import Path
import sqlite3
import sys


if getattr(sys, "frozen", False):
    # Keep user data beside the packaged app, not in PyInstaller's temporary files.
    DATABASE_PATH = Path(sys.executable).resolve().with_name("wellampitiya_rest.db")
else:
    DATABASE_PATH = Path(__file__).resolve().with_name("wellampitiya_rest.db")


class ClosingConnection(sqlite3.Connection):
    """Commit or roll back with a context manager, then always close the handle."""

    def __exit__(self, exc_type, exc_value, traceback):
        try:
            return super().__exit__(exc_type, exc_value, traceback)
        finally:
            self.close()


def connect_db():
    """Open the app database beside this file, regardless of the launch folder."""
    connection = sqlite3.connect(DATABASE_PATH, timeout=10, factory=ClosingConnection)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def create_tables():
    """Create app tables, migrate legacy room labels, and add the 16 named rooms."""
    room_groups = {
        "VIP A/C Villa": ("VIP", ("103", "104")),
        "2 ge Villa": ("2ge", ("101", "102")),
        "3 ge Villa": ("3ge", ("201", "202", "203")),
        "Ground Floor A/C Villa": ("GF", ("301", "302", "303")),
        "1st Floor A/C Villa": ("F1", ("304", "305", "306")),
        "2nd Floor Villa": ("F2", ("307", "308", "309")),
    }
    legacy_room_names = {
        "VIP-01": "103", "VIP-02": "104",
        "V2-01": "101", "V2-02": "102",
        "V3-01": "201", "V3-02": "202", "V3-03": "203",
        "GF-01": "301", "GF-02": "302", "GF-03": "303",
        "F1-01": "304", "F1-02": "305", "F1-03": "306",
        "F2-01": "307", "F2-02": "308", "F2-03": "309",
    }

    with connect_db() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS rooms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_name TEXT UNIQUE NOT NULL,
                room_type TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                phone TEXT,
                booking_date TEXT NOT NULL,
                check_in TEXT NOT NULL,
                check_out TEXT NOT NULL,
                room_name TEXT NOT NULL,
                guests INTEGER NOT NULL DEFAULT 1,
                total_amount REAL NOT NULL,
                advance_paid REAL NOT NULL DEFAULT 0,
                balance REAL NOT NULL,
                notes TEXT
            )
        """)
        booking_columns = {row["name"] for row in connection.execute("PRAGMA table_info(bookings)")}
        if "ac_option" not in booking_columns:
            connection.execute("ALTER TABLE bookings ADD COLUMN ac_option TEXT NOT NULL DEFAULT 'Not specified'")
        if "extra_charges" not in booking_columns:
            connection.execute("ALTER TABLE bookings ADD COLUMN extra_charges REAL NOT NULL DEFAULT 0")
        if "extras" not in booking_columns:
            connection.execute("ALTER TABLE bookings ADD COLUMN extras TEXT NOT NULL DEFAULT ''")
        connection.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                expense_date TEXT NOT NULL,
                description TEXT NOT NULL,
                amount REAL NOT NULL
            )
        """)
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_bookings_room_dates
            ON bookings (room_name, check_in, check_out)
        """)
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_bookings_check_in
            ON bookings (check_in)
        """)
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_expenses_date
            ON expenses (expense_date)
        """)

        existing_rooms = {row[0] for row in connection.execute("SELECT room_name FROM rooms")}
        for old_name, new_name in legacy_room_names.items():
            if old_name not in existing_rooms:
                continue
            connection.execute("UPDATE bookings SET room_name=? WHERE room_name=?", (new_name, old_name))
            if new_name in existing_rooms:
                connection.execute("DELETE FROM rooms WHERE room_name=?", (old_name,))
            else:
                connection.execute("UPDATE rooms SET room_name=? WHERE room_name=?", (new_name, old_name))
                existing_rooms.add(new_name)
            existing_rooms.discard(old_name)

        for room_type, (_color_key, room_names) in room_groups.items():
            for room_name in room_names:
                connection.execute(
                    "INSERT OR IGNORE INTO rooms (room_name, room_type) VALUES (?, ?)",
                    (room_name, room_type),
                )
                connection.execute("UPDATE rooms SET room_type=? WHERE room_name=?", (room_type, room_name))


if __name__ == "__main__":
    create_tables()
    print(f"Database ready: {DATABASE_PATH}")
