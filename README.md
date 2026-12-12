# Wellampitiya Rest — Booking Management System

A Windows desktop application for managing guest-house bookings and basic financial records at Wellampitiya Rest, Kataragama, Sri Lanka.

## Features

- Add and manage guest bookings.
- Track room reservations and check-in/check-out dates.
- Check room availability for booking dates.
- Record advance payments and outstanding balances.
- Add optional cooking-supplies charges to a booking.
- Record business expenses.
- View booking and monthly financial reports, including room income, extra charges, expenses, and profit summaries.
- Store application data locally in SQLite.

## Technology

- Python 3
- Tkinter (desktop interface)
- SQLite (local database)

The application uses Python's standard library; no third-party packages are currently listed as required.

## Run on Windows

1. Install Python 3 from the official Python website and ensure Python is available in PATH.
2. Download this repository using **Code → Download ZIP**, then extract it.
3. Open the extracted project folder.
4. Double-click **Start Wellampitiya Rest.bat**, or run:

   ```bash
   python main.py
   ```

The application creates `wellampitiya_rest.db` beside the source files on first run. Keep this local database private and back it up regularly.

## Project files

- `main.py` — desktop interface and application workflows.
- `database.py` — SQLite connection, table creation, and room setup.
- `requirements.txt` — dependency note.
- `Start Wellampitiya Rest.bat` — Windows launcher.
- `docs/` — installation and database documentation.

## Database and privacy

The database is stored locally as `wellampitiya_rest.db`. Database files are excluded by `.gitignore`.

**Do not upload real guest names, phone numbers, booking records, payment information, or the live database to GitHub.** Use anonymised sample data for demonstrations and screenshots.

## Screenshots and releases

Screenshots and a packaged Windows executable can be added after the current build has been tested. Check the repository's **Releases** section for a downloadable application build when one is published.

## Project status

Source code is published. Test the application with non-sensitive sample records before relying on it for live guest-house operations. The repository does not currently include a packaged executable or sample database.

## License

No open-source license has been added. Unless a license is added, all rights are reserved by the repository owner.
