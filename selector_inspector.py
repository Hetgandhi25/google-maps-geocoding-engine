from playwright.sync_api import sync_playwright
import time
from config import PLAYWRIGHT_PROFILE_DIR, ANTIGRAVITY_URL

def inspect_selectors():
    print(f"Starting Inspector using profile: {PLAYWRIGHT_PROFILE_DIR}")
    
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir=PLAYWRIGHT_PROFILE_DIR,
            headless=False,
            channel="chrome" # use standard chrome for easier login
        )
        page = browser.new_page()
        page.goto(ANTIGRAVITY_URL)
        
        print("Please log in manually if required. Waiting 15 seconds...")
        time.sleep(15)
        
        print("\n--- Analysing Candidate Selectors ---")
        
        # 1. Inspect textareas
        textareas = page.locator("textarea").all()
        print(f"Found {len(textareas)} textareas.")
        for idx, ta in enumerate(textareas):
            try:
                placeholder = ta.get_attribute("placeholder")
                data_testid = ta.get_attribute("data-testid")
                print(f"Textarea {idx}: placeholder='{placeholder}', data-testid='{data_testid}'")
            except Exception as e:
                pass
                
        # 2. Inspect buttons (send candidates)
        buttons = page.locator("button").all()
        send_candidates = []
        for btn in buttons:
            try:
                aria = btn.get_attribute("aria-label")
                if aria and ('send' in aria.lower() or 'submit' in aria.lower()):
                    send_candidates.append(btn)
            except:
                pass
        print(f"\nFound {len(send_candidates)} buttons with 'send' or 'submit' in aria-label.")
        
        # 3. Inspect contenteditables
        editables = page.locator("[contenteditable='true']").all()
        print(f"\nFound {len(editables)} elements with contenteditable='true'.")
        
        print("\nInspector finished. You can use these findings to tune antigravity_client.py if needed.")
        
        browser.close()

if __name__ == "__main__":
    inspect_selectors()
