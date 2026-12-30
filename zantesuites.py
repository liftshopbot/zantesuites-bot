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

        # Στέλνουμε απευθείας POST αίτημα όπως ακριβώς το στέλνει το VikBooking
        response = page.request.post(
            BOOKING_URL,
            form={
                "option": "com_vikbooking",
                "task": "search",
                "checkindate": checkin,
                "checkinh": "14",
                "checkinm": "0",
                "checkoutdate": checkout,
                "checkouth": "11",
                "checkoutm": "0",
                "roomsnum": "1",
                "adults[]": str(adults),
                "children[]": "0",
            }
        )
        html = response.text()
        print("STATUS:", response.status)
        print("ΥΠΑΡΧΕΙ 'No rooms':", "No rooms" in html)
        print("ΥΠΑΡΧΕΙ 'Suite':", "Suite" in html)
        print("ΥΠΑΡΧΕΙ '€':", "€" in html)

        # Τυπώνουμε τα τμήματα του κειμένου γύρω από το σύμβολο €
        page.set_content(html)
        lines = [l.strip() for l in page.locator("body").inner_text().split("\n") if l.strip()]
        for i, l in enumerate(lines):
            if any(k in l for k in ["€", "EUR", "No rooms", "Suite", "Villa", "Nights", "Select"]):
                print(f"[{i}] {l}")

        browser.close()
    return []

if __name__ == "__main__":
    c_in = sys.argv[1] if len(sys.argv) > 1 else "12/04/2027"
    c_out = sys.argv[2] if len(sys.argv) > 2 else "18/04/2027"
    ad = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    elegxos_zantesuites(c_in, c_out, ad)
