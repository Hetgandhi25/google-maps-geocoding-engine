# Antigravity Geocoding Automation System

This is a complete Python Playwright automation system that reads building records from an Excel file, uses your logged-in Antigravity session to find their Latitude and Longitude via AI-assisted analysis, and writes the results back to a new Excel file.

## Features

- **Persistent Playwright Context**: Reuse your existing logged-in session, meaning you only need to log in manually the first time.
- **Batch Processing**: Processes multiple rows per prompt to significantly speed up extraction.
- **Robust Parsing**: resilient coordinate extraction supporting different LLM response formats.
- **Validation**: Automatically rejects invalid coordinates (-90 to 90 for Lat, -180 to 180 for Lon).
- **Resume Capability**: Automatically reads `lat_log.csv` to resume from the last completed row if the script is interrupted.
- **Safe Excel Updates**: Non-destructive updates. Always preserves `building.xls` and creates `building_updated.xlsx`.

## Directory Structure

```
D:\Lat-Log\
├── building.xls              # Source file (Input)
├── building_updated.xlsx     # Output file
├── playwright_profile\       # Persistent browser profile
├── logs\
│   ├── lat_log.csv           # Master log of all processed rows
│   ├── error_log.txt
│   ├── session_log.txt
│   ├── prompt_log.txt
│   └── raw_response_log.txt
├── config.py                 # System configuration
├── main.py                   # Entry point
└── ... (other python files)
```

## Setup & Installation

1. Install Python 3.9+
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

## Usage

1. (Optional) Tune configuration in `config.py` (e.g., `BATCH_SIZE`).
2. (Optional) Run `python selector_inspector.py` if you need to debug the Antigravity UI selectors.
3. Run the main script:
   ```bash
   python main.py
   ```
4. **On first run**: The browser will launch. You will have 60 seconds to manually log in to the Antigravity interface if required. Once logged in, the session is saved in `playwright_profile/` for subsequent runs.
