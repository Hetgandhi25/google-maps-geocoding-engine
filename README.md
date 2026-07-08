# 🌍 Google Maps Geocoding Engine

An automated, zero-cost, and state-aware geocoding pipeline designed to extract highly accurate Latitude and Longitude coordinates from Google Maps for bulk address datasets.

---

## 🚀 Overview

Traditionally, geocoding thousands of addresses requires expensive API quotas (e.g., Google Maps Geocoding API costs $5.00 per 1,000 requests). 

This project completely bypasses those costs by utilizing **Playwright** (browser automation) to visually search Google Maps and dynamically extract coordinates directly from the internal routing URL, ensuring **100% Google-level accuracy with a $0 cost footprint**.

## 🛠️ Tech Stack

- **Core Language**: Python 3.10+
- **Automation Engine**: Playwright (Chromium)
- **Data Processing**: Pandas, OpenPyxl, xlrd
- **Architecture**: Headed/Headless state-aware scraping loop

## 📊 System Architecture & Flow

```mermaid
graph TD
    A[Input Data: building.xls] --> B(excel_reader.py)
    B -->|Check State| C{Already Processed?}
    C -->|Yes| D[Skip Row]
    C -->|No| E[Build Search Query]
    E --> F[google_maps_client.py]
    
    subgraph Playwright Automation
    F -->|Launch Chrome| G[Google Maps Search URL]
    G --> H{Wait for Redirection}
    H -->|URL updates to @lat,lon| I[Extract via Regex]
    H -->|CAPTCHA Detected| J[Pause & Wait for User]
    J --> G
    end
    
    I --> K(logger.py)
    K -->|Instant Backup| L[logs/lat_log.csv]
    K -->|Batch Update| M[building_updated.xlsx]
```

## 📂 Project Structure

```text
├── config.py                 # Central configuration (Paths, Delays, Toggles)
├── excel_reader.py           # Handles reading/writing to Excel & resume logic
├── google_maps_client.py     # Core Playwright automation & extraction engine
├── logger.py                 # Instant CSV backup logging
├── main.py                   # Main execution loop
├── test_isolated.py          # Script for testing single addresses
├── validate_3_rows.py        # Objective evidence generator & screenshot script
├── requirements.txt          # Python dependencies
└── .gitignore                # Protects sensitive profiles, logs, and raw data
```

## 🛡️ Key Features

1. **Zero API Costs**: Bypasses the need for paid enterprise API keys.
2. **Anti-Bot Evasion**: 
   - Uses persistent Chromium profiles to retain cookies (appears as a trusted human).
   - Randomized human-like typing and delays between requests.
   - Detects CAPTCHAs, pauses the system, and allows manual solving without crashing.
3. **Resilient "Resume" Capability**: 
   - Uses `lat_log.csv` as an instant transactional backup.
   - If the script crashes or is manually stopped, restarting it will **instantly resume** at the exact row it left off without losing a single coordinate or repeating work.
4. **URL-based Extraction**: Doesn't rely on fragile HTML DOM scraping. It reads the highly reliable viewport coordinates natively pushed to the URL by the Google Maps routing engine.

## ⚙️ Installation & Usage

### 1. Install Dependencies
Ensure you have Python installed, then run:
```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Configure Data
Place your raw excel dataset into the root folder as `building.xls`.

### 3. Run the Engine
```bash
python main.py
```

### 4. Live Monitoring
Since the engine processes the Excel file in batches, do **not** open the Excel file while it is running. Instead, monitor the live CSV backups:
```powershell
Get-Content -Path logs\lat_log.csv -Wait
```

---
*Disclaimer: This tool is built for internal data enrichment. Always respect Google's Terms of Service and apply reasonable delays between requests to avoid IP bans.*
