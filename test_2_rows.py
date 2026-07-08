import sys
from google_maps_client import GoogleMapsClient

def run_test():
    client = GoogleMapsClient()
    print("Starting Google Maps Engine...")
    client.start()
    
    # Rows 2, 3, and 4 from the Excel sheet image
    queries = [
        "Aagam Crc, Vesu, Surat, Gujarat, 395007",
        "Ajanta Sho, Ring Road, Surat, Gujarat, 395002",
        "Ajit Park, Ghoddod, Surat, Gujarat, 395001"
    ]

    print("\nValidating 3 rows directly from Google Maps...\n")
    for q in queries:
        print(f"Searching: {q}")
        lat, lon, status, conf = client.search(q)
        print(f"Found -> Lat: {lat}, Lon: {lon} (Status: {status})\n")

    client.close()

if __name__ == "__main__":
    run_test()
