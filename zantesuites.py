import sys
from playwright.sync_api import sync_playwright

BOOKING_URL = "https://" + "zantesuites.com" + "/your-booking/"

def elegxos_zantesuites(checkin="12/04/2027", checkout="18/04/2027", adults=4):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--disable-gpu", "--no-sandbox"])
        context = browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        page.goto(BOOKING_URL, wait_until="networkidle", timeout=40000)
        page.wait_for_timeout(3000)

        print("ΣΥΝΟΛΟ FRAMES:", len(page.frames))
        for idx, fr in enumerate(page.frames):
            print(f"--- FRAME {idx}: {fr.url} ---")
            try:
                txt = fr.locator("body").inner_text(timeout=3000)
                lines = [l.strip() for l in txt.split("\n") if l.strip()]
                print("  Δείγμα:", " | ".join(lines[:15]))
            except Exception as e:
                print("  Σφάλμα ανάγνωσης frame:", e)

        browser.close()
    return []

if __name__ == "__main__":
    elegxos_zantesuites()
