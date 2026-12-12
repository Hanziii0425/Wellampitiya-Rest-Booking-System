# Installation Guide

## Current status

This guide is a preparation checklist. The exact run command and dependency installation steps must be confirmed from the application's source files before a stable release.

## Requirements

- Windows 10 or Windows 11
- Python 3 (for running from source)
- The project source code
- VS Code or another editor (optional)

Tkinter and SQLite are included with many standard Python installations. Availability should be checked on the machine being used.

## Setup from source

1. Download the repository using **Code → Download ZIP**, or clone it:

   ```bash
   git clone https://github.com/Hanziii0425/Wellampitiya-Rest-Booking-System.git
   ```

2. Extract the ZIP file if you downloaded it.
3. Open the project folder in VS Code.
4. Check the project for a `requirements.txt` file. If one is provided, install its packages:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Run the entry-point Python file specified in the project README. The correct filename will be added here after the source code is reviewed.

## Windows executable

A Windows `.exe` installer or portable build will be published in the repository's **Releases** section after it has been built and tested.

Do not download executable files from unofficial sources. Back up application data before installing or replacing a build.

## Troubleshooting

- **Python is not recognised:** Install Python and enable the option to add Python to PATH, then reopen the terminal.
- **A package is missing:** Install the dependency listed in `requirements.txt`.
- **Database or booking error:** Keep a backup of the local database and report the error with steps to reproduce it. Do not share real guest information in an issue.

## Before the first stable release

- [ ] Confirm the Python entry-point file.
- [ ] Verify dependencies and create `requirements.txt`.
- [ ] Test booking creation and persistence.
- [ ] Test additional-charge calculations.
- [ ] Test monthly income, expense, and profit reports.
- [ ] Test on a clean Windows environment.
- [ ] Publish the tested executable as a GitHub Release.
