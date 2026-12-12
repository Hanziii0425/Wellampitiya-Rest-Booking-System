# Database Documentation

## Overview

The application uses SQLite through Python's built-in `sqlite3` module. The database filename is `wellampitiya_rest.db`.

- When running from source, the database is created beside `database.py`.
- When running as a frozen/packaged executable, the database is created beside the executable.
- Connections enable SQLite foreign-key enforcement and use row-based results.

## Tables

### `rooms`

| Column | Type | Notes |
|---|---|---|
| `id` | INTEGER | Primary key; auto-increment |
| `room_name` | TEXT | Unique and required |
| `room_type` | TEXT | Required |

The application seeds 16 room records across six room categories when the database is initialised.

### `bookings`

| Column | Type | Notes |
|---|---|---|
| `id` | INTEGER | Primary key; auto-increment |
| `customer_name` | TEXT | Required |
| `phone` | TEXT | Optional |
| `booking_date` | TEXT | Required |
| `check_in` | TEXT | Required |
| `check_out` | TEXT | Required |
| `room_name` | TEXT | Required |
| `guests` | INTEGER | Required; defaults to 1 |
| `total_amount` | REAL | Required |
| `advance_paid` | REAL | Defaults to 0 |
| `balance` | REAL | Required |
| `notes` | TEXT | Optional |
| `ac_option` | TEXT | Added by migration; defaults to 'Not specified' |
| `extra_charges` | REAL | Added by migration; defaults to 0 |
| `extras` | TEXT | Added by migration; defaults to an empty string |

### `expenses`

| Column | Type | Notes |
|---|---|---|
| `id` | INTEGER | Primary key; auto-increment |
| `expense_date` | TEXT | Required |
| `description` | TEXT | Required |
| `amount` | REAL | Required |

## Indexes

The application creates indexes for:
- Booking room and date-range lookups.
- Booking check-in dates.
- Expense dates.

## Migrations and initialisation

The `create_tables()` function creates missing tables, adds the newer booking columns when absent, migrates legacy room labels to the current room names, and inserts the configured room records if they do not already exist.

## Data safety

- The live `wellampitiya_rest.db` file is excluded from Git by `.gitignore`.
- Never commit real guest names, phone numbers, booking details, or payment records.
- Back up the database before updating or replacing the application.
- Use anonymised sample records for screenshots and demonstrations.
