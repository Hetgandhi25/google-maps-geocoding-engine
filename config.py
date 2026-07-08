import os
from pathlib import Path

# Base directories
BASE_DIR = Path(r"D:\Lat-Log")
LOGS_DIR = BASE_DIR / "logs"

# Files
INPUT_FILE = BASE_DIR / "building.xls"
OUTPUT_FILE = BASE_DIR / "building_updated.xlsx"
PLAYWRIGHT_PROFILE_DIR = BASE_DIR / "playwright_profile"

# Logs
LAT_LOG_CSV = LOGS_DIR / "lat_log.csv"
ERROR_LOG_TXT = LOGS_DIR / "error_log.txt"
SESSION_LOG_TXT = LOGS_DIR / "session_log.txt"
PROMPT_LOG_TXT = LOGS_DIR / "prompt_log.txt"
RAW_RESPONSE_LOG_TXT = LOGS_DIR / "raw_response_log.txt"

# Configuration
ENABLE_MANUAL_REVIEW = True
FORCE_REPROCESS = True

# Google Maps Scraping configuration
MIN_DELAY_SEC = 2.0  # Minimum sleep between requests to avoid bans
MAX_DELAY_SEC = 5.0  # Maximum sleep between requests
TIMEOUT_SEC = 30     # Max time to wait for a page load
