import time
import urllib.parse
import re
from playwright.sync_api import sync_playwright

def test_google_maps():
    print("Launching temporary browser in HEADED mode (so Google doesn't block it)...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        
        queries = [
            "Aagam Crc, Vesu, Surat, Gujarat, 395007",
            "Ajanta Sho, Ring Road, Surat, Gujarat, 395002",
            "Ajit Park, Ghoddod, Surat, Gujarat, 395001"
        ]
        
        for q in queries:
            encoded_query = urllib.parse.quote(q)
            search_url = f"https://www.google.com/maps/search/?api=1&query={encoded_query}"
            print(f"Searching: {q}")
            
            try:
                page.goto(search_url)
                start_time = time.time()
                found = False
                
                while time.time() - start_time < 15:
                    current_url = page.url
                    match = re.search(r"@(-?\d+\.\d+),(-?\d+\.\d+)", current_url)
                    if match:
                        lat = float(match.group(1))
                        lon = float(match.group(2))
                        print(f"FOUND -> Lat: {lat}, Lon: {lon}\n")
                        found = True
                        break
                    time.sleep(0.5)
                    
                if not found:
                    print("NOT FOUND -> Could not find exact coordinates in 15 seconds (Might be a general area or multiple results)\n")
                    
            except Exception as e:
                print(f"Error: {e}")
                
        browser.close()

if __name__ == "__main__":
    test_google_maps()
