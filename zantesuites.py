import sys
from datetime import datetime
from playwright.sync_api import sync_playwright

def elegxos_zantesuites(checkin="01/06/2027", checkout="07/06/2027", adults=4):
    dt_in = datetime.strptime(checkin, "%d/%m/%Y")
    dt_out = datetime.strptime(checkout, "%d/%m/%Y")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.goto("https://zantesuites.com", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1500)

        # 1. Αποδοχή cookies
        try:
            page.locator("button.cky-btn-accept, button:has-text('Accept All')").first.click(timeout=2000)
        except Exception:
            pass

        # 2. Κλικ στο Check-in input
        in_box = page.locator("input[name='checkindate']:visible").first
        in_box.click()
        page.wait_for_timeout(500)

        for _ in range(24):
            title = page.locator("#ui-datepicker-div .ui-datepicker-title").inner_text()
            if dt_in.strftime("%B") in title and str(dt_in.year) in title:
                break
            page.locator("#ui-datepicker-div .ui-datepicker-next").click()
            page.wait_for_timeout(150)

        page.locator(f"#ui-datepicker-div td a:text-is('{dt_in.day}')").click()
        page.wait_for_timeout(800)

        # 3. Κλικ στο Check-out input
        out_box = page.locator("input[name='checkoutdate']:visible").first
        out_box.click()
        page.wait_for_timeout(500)

        for _ in range(24):
            title = page.locator("#ui-datepicker-div .ui-datepicker-title").inner_text()
            if dt_out.strftime("%B") in title and str(dt_out.year) in title:
                break
            page.locator("#ui-datepicker-div .ui-datepicker-next").click()
            page.wait_for_timeout(150)

        page.locator(f"#ui-datepicker-div td a:text-is('{dt_out.day}')").click()
        page.wait_for_timeout(800)

        # 4. Επιλογή Ενηλίκων & Πάτημα Book Now
        try:
            page.locator("select[name='adults[]']:visible").first.select_option(str(adults))
        except Exception:
            pass

        page.locator("input[value='Book Now']:visible, button:has-text('Book Now'):visible").first.click()
        page.wait_for_load_state("networkidle", timeout=30000)
        page.wait_for_timeout(3000)

        print("ΤΕΛΙΚΟ URL:", page.url)
        body_text = page.locator("body").inner_text()
        print("--- ΠΕΡΙΕΧΟΜΕΝΟ ΣΕΛΙΔΑΣ ---")
        print(body_text[:2500])
        browser.close()
        return []

if __name__ == "__main__":
    c_in = sys.argv[1] if len(sys.argv) > 1 else "01/06/2027"
    c_out = sys.argv[2] if len(sys.argv) > 2 else "07/06/2027"
    ad = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    elegxos_zantesuites(c_in, c_out, ad)
