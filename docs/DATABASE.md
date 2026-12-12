# Database Documentation

## Overview

Wellampitiya Rest is designed to use SQLite as its local database. SQLite stores application data in a database file and does not require a separate database server.

## Schema status

The actual database schema has not yet been verified against the current application source. Table names, columns, primary keys, foreign keys, and relationships will be documented here after the database module and schema-creation code are reviewed.

No table definitions are guessed in this document.

## Data areas to document

The application requirements indicate that the database may need to support these business areas. These are functional areas, not confirmed table names:

- Room information and availability
- Guest details
- Booking and reservation records
- Optional services and additional charges
- Expenses and monthly financial summaries

## Data safety

- Never commit the live database if it contains real customer information.
- Add local database files (for example, `.db` and `.sqlite3`) to `.gitignore`.
- Use anonymised sample data for development and screenshots.
- Back up the database before making schema changes.
- Avoid storing passwords or payment-card details in plain text.

## Next documentation update

Once the source code is available, record:

1. The database filename and connection method.
2. Every table and its columns.
3. Primary and foreign keys.
4. Relationships between bookings, rooms, guests, and charges.
5. How the application creates and updates the database.
6. A safe sample database for demonstrations, if appropriate.
