# Installation Guide

## Requirements

- Windows 10 or Windows 11
- Python 3
- The project source files

The current application uses Tkinter and SQLite from Python's standard library. No third-party packages are currently required.

## Run from source

1. Download the repository using **Code → Download ZIP**, or clone it:

   ```bash
   git clone https://github.com/Hanziii0425/Wellampitiya-Rest-Booking-System.git
   ```

2. If you downloaded the ZIP, extract it.
3. Open the project folder.
4. Make sure Python is installed and available in PATH.
5. Start the application in either of these ways:
   - Double-click `Start Wellampitiya Rest.bat`.
   - Open a terminal in the project folder and run:

     ```bash
     python main.py
     ```

## Database

On first launch, the application creates `wellampitiya_rest.db` beside the Python source files. The database contains local booking, room, and expense records.

Back up this file regularly. Do not upload it to GitHub or share it if it contains real guest information.

## Troubleshooting

- **Python is not recognised:** Install Python 3, enable the option to add Python to PATH, and reopen the terminal.
- **The window does not open from the batch file:** Try `python main.py` in Command Prompt so any error message remains visible.
- **Tkinter is unavailable:** Install a standard Python distribution that includes Tcl/Tk.
- **Database or booking error:** Keep a backup of the database and report the error with reproduction steps. Remove or anonymise all guest details before sharing logs or screenshots.

## Windows executable

A packaged Windows executable is not currently included in this repository. It should be published under GitHub **Releases** only after it has been rebuilt from the current source and tested on a clean Windows computer.
