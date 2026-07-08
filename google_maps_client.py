import time
import random
import urllib.parse
import re
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from config import PLAYWRIGHT_PROFILE_DIR, MIN_DELAY_SEC, MAX_DELAY_SEC, TIMEOUT_SEC
from logger import log_session, log_error

class GoogleMapsClient:
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.page = None
        
    def start(self):
        log_session("Starting Playwright for Google Maps.")
        self.playwright = sync_playwright().start()
        
        # Using a persistent context helps Google Maps remember our session,
        # which reduces the likelihood of constant CAPTCHAs.
        try:
            self.browser = self.playwright.chromium.launch_persistent_context(
                user_data_dir=PLAYWRIGHT_PROFILE_DIR,
                headless=False,
                channel="chrome",
                no_viewport=True
            )
        except Exception as e:
            log_error(f"Failed to launch Chrome: {e}. Falling back to default chromium.")
            self.browser = self.playwright.chromium.launch_persistent_context(
                user_data_dir=PLAYWRIGHT_PROFILE_DIR,
                headless=False,
                no_viewport=True
            )
            
        self.page = self.browser.new_page()
        self.page.set_default_timeout(TIMEOUT_SEC * 1000)

    def close(self):
        try:
            if self.browser:
                self.browser.close()
        except Exception as e:
            log_error(f"Error closing browser: {e}")
            
        try:
            if self.playwright:
                self.playwright.stop()
        except Exception as e:
            log_error(f"Error stopping playwright: {e}")
            
        log_session("Closed Playwright session.")

    def search(self, query):
        """
        Navigates to Google Maps search URL and extracts coordinates.
        Returns (lat, lon, status, confidence)
        """
        encoded_query = urllib.parse.quote(query)
        search_url = f"https://www.google.com/maps/search/?api=1&query={encoded_query}"
        
        # Random human-like delay
        time.sleep(random.uniform(MIN_DELAY_SEC, MAX_DELAY_SEC))
        
        try:
            self.page.goto(search_url)
            
            # Google Maps redirects to a URL containing the coordinates: @lat,lon,zoom
            # We wait for the URL to change to contain an '@' symbol followed by numbers.
            # We will poll the URL for up to TIMEOUT_SEC seconds.
            start_time = time.time()
            current_url = ""
            
            while time.time() - start_time < TIMEOUT_SEC:
                current_url = self.page.url
                
                # Check for CAPTCHA (recaptcha iframe or specific text)
                if "sorry" in current_url.lower() or self.page.locator("iframe[src*='recaptcha']").count() > 0:
                    print("\n[WARNING] Google CAPTCHA or Bot Protection Detected!")
                    print("Please solve the CAPTCHA in the browser window.")
                    print("Waiting for you to solve it... Press ENTER here in the terminal when done.")
                    input() # wait for user to hit enter
                    self.page.goto(search_url) # reload search after solving
                    start_time = time.time() # reset timer
                    continue
                
                # Try to extract coordinates from URL
                match = re.search(r"@(-?\d+\.\d+),(-?\d+\.\d+)", current_url)
                if match:
                    lat = float(match.group(1))
                    lon = float(match.group(2))
                    return lat, lon, "SUCCESS", "High"
                    
                # Sometimes Google Maps shows "We could not find..."
                # Check for elements indicating no results
                if self.page.locator("text='could not find'").count() > 0 or self.page.locator("text='Make sure your search is spelled correctly'").count() > 0:
                    return None, None, "FAILED", "Low"
                    
                time.sleep(0.5)
                
            log_error(f"Timeout waiting for coordinates in URL for query: {query}")
            return None, None, "MANUAL_REVIEW", "Low"
            
        except Exception as e:
            log_error(f"Error searching Google Maps for '{query}': {e}")
            return None, None, "FAILED", "Low"
