import csv
import logging
from datetime import datetime
from pathlib import Path
from config import (
    LOGS_DIR, LAT_LOG_CSV, ERROR_LOG_TXT, SESSION_LOG_TXT,
    PROMPT_LOG_TXT, RAW_RESPONSE_LOG_TXT
)

def setup_loggers():
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    # Initialize lat_log.csv header if it doesn't exist
    if not LAT_LOG_CSV.exists():
        with open(LAT_LOG_CSV, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'row_number', 'building_name', 'prompt', 'response', 
                'latitude', 'longitude', 'confidence', 'status', 'timestamp'
            ])

def append_to_file(file_path: Path, content: str):
    with open(file_path, mode='a', encoding='utf-8') as f:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"[{timestamp}]\n{content}\n{'-'*40}\n")

def log_session(message: str):
    append_to_file(SESSION_LOG_TXT, message)

def log_error(message: str):
    append_to_file(ERROR_LOG_TXT, message)

def log_prompt(prompt_text: str):
    append_to_file(PROMPT_LOG_TXT, prompt_text)

def log_raw_response(response_text: str):
    append_to_file(RAW_RESPONSE_LOG_TXT, response_text)

def record_lat_log(row_number, building_name, prompt, response, latitude, longitude, confidence, status):
    with open(LAT_LOG_CSV, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        writer.writerow([
            row_number,
            building_name,
            prompt,
            response,
            latitude,
            longitude,
            confidence,
            status,
            timestamp
        ])

def get_processed_rows():
    """Returns a dictionary of row_number -> status of already processed rows."""
    processed = {}
    if not LAT_LOG_CSV.exists():
        return processed
        
    try:
        with open(LAT_LOG_CSV, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    row_num = int(row['row_number'])
                    # If multiple entries exist, keep the latest status
                    processed[row_num] = row['status']
                except (ValueError, KeyError):
                    continue
    except Exception as e:
        log_error(f"Failed to read lat_log.csv: {e}")
        
    return processed
