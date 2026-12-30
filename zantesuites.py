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
        page.wait_for_timeout(2000)

        # Πατάμε Accept All στα cookies και περιμένουμε 3 δευτερόλεπτα
        try:
            page.locator("button:has-text('Accept All')").first.click(timeout=3000)
            print("Πατήθηκε το Accept All!")
            page.wait_for_timeout(3000)
        except Exception as e:
            print("Δεν βρέθηκε Accept All:", e)

        # Ελέγχουμε αν εμφανίστηκε τώρα η φόρμα αναζήτησης!
        txt = page.locator("body").inner_text()
        print("Υπάρχει 'Please select' μετά τα cookies;", "Please select" in txt)
        print("Υπάρχει 'Search' μετά τα cookies;", "Search" in txt)
        
        # Τυπώνουμε όλα τα inputs του HTML
        inputs_info = page.evaluate("""() => {
            return Array.from(document.querySelectorAll('input, select')).map(el => `${el.tagName} name=${el.name} id=${el.id} type=${el.type}`);
        }""")
        print("ΠΕΔΙΑ HTML:", inputs_info)

        browser.close()
    return []

if __name__ == "__main__":
    elegxos_zantesuites()
