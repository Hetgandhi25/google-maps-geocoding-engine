import time
import sys
from config import ENABLE_MANUAL_REVIEW
from logger import (
    setup_loggers, log_session, log_error, log_prompt, log_raw_response,
    get_processed_rows, record_lat_log
)
from excel_reader import ExcelReader
from google_maps_client import GoogleMapsClient

def build_search_query(row_data):
    # Combine fields to make a highly specific query
    parts = []
    for key in ['building_name', 'address', 'area', 'city', 'district', 'state', 'pincode']:
        val = row_data.get(key, "")
        if val and str(val).lower() != 'nan':
            parts.append(str(val))
    
    return ", ".join(parts)

def main():
    print("Starting Google Maps Geocoding System...")
    setup_loggers()
    log_session("=== New Session Started (Google Maps) ===")
    
    # 1. Load processed state
    processed_status_map = get_processed_rows()
    
    # 2. Load Excel Data
    excel_reader = ExcelReader()
    if not excel_reader.load_data():
        print("Failed to load Excel data. Check error_log.txt.")
        sys.exit(1)
        
    pending_rows = excel_reader.get_pending_rows(processed_status_map)
    total_pending = len(pending_rows)
    log_session(f"Found {total_pending} rows pending processing.")
    print(f"Found {total_pending} rows pending processing.")
    
    if total_pending == 0:
        print("No pending rows to process. Exiting.")
        excel_reader.save_output()
        sys.exit(0)
        
    # 3. Initialize Browser
    client = GoogleMapsClient()
    
    try:
        client.start()
        
        # 4. Process 1-by-1
        for idx, row_data in enumerate(pending_rows):
            row_num = row_data['row_number']
            print(f"Processing row {idx + 1}/{total_pending} (Excel Row: {row_num})...")
            
            query = build_search_query(row_data)
            log_prompt(f"Row {row_num} Query: {query}")
            
            # Send to Google Maps
            lat, lon, status, confidence = client.search(query)
            
            log_raw_response(f"Row {row_num} Result: {lat}, {lon} - {status}")
            
            # Update Data
            if ENABLE_MANUAL_REVIEW and status == 'MANUAL_REVIEW':
                pass # Don't update coordinates
            elif status == 'SUCCESS' and lat is not None and lon is not None:
                excel_reader.update_row(row_num, lat, lon, confidence)
                
            record_lat_log(
                row_number=row_num,
                building_name=row_data['building_name'],
                prompt=query,
                response=f"Lat: {lat}, Lon: {lon}",
                latitude=lat if lat else "",
                longitude=lon if lon else "",
                confidence=confidence,
                status=status
            )
            
            # Save progress every 5 rows to avoid heavy disk IO on large files
            if (idx + 1) % 5 == 0:
                excel_reader.save_output()
            
    except KeyboardInterrupt:
        print("\nProcess interrupted by user. Saving state...")
        log_session("Process interrupted by user.")
    except Exception as e:
        log_error(f"Unexpected error in main loop: {e}")
        print(f"\nUnexpected error: {e}")
    finally:
        client.close()
        excel_reader.save_output() # Always save on exit
        print("Done. Check D:\\Lat-Log\\building_updated.xlsx and logs directory.")
        log_session("=== Session Ended ===")

if __name__ == "__main__":
    main()
