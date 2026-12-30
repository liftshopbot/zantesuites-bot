import sys
from playwright.sync_api import sync_playwright

def elegxos_zantesuites(checkin="01/06/2027", checkout="07/06/2027", adults=4):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.goto("https://zantesuites.com", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(2000)

        # Αποδοχή cookies
        try:
            page.locator("button.cky-btn-accept, button:has-text('Accept All')").first.click(timeout=2000)
        except Exception:
            pass

        # Συμπλήρωση ημερομηνιών μέσω jQuery Datepicker του VikBooking
        page.evaluate("""([checkin, checkout, adults]) => {
            const $ = window.jQuery;
            const inEl = $("input[name='checkindate']").first();
            const outEl = $("input[name='checkoutdate']").first();

            const parseDate = (str) => {
                const [d, m, y] = str.split('/').map(Number);
                return new Date(y, m - 1, d);
            };

            inEl.datepicker("setDate", parseDate(checkin));
            const onSelIn = inEl.datepicker("option", "onSelect");
            if (typeof onSelIn === "function") onSelIn.call(inEl[0], inEl.val(), inEl.data("datepicker"));

            outEl.datepicker("setDate", parseDate(checkout));
            const onSelOut = outEl.datepicker("option", "onSelect");
            if (typeof onSelOut === "function") onSelOut.call(outEl[0], outEl.val(), outEl.data("datepicker"));

            const adultSel = document.querySelector("select[name='adults[]']");
            if (adultSel) adultSel.value = String(adults);
        }""", [checkin, checkout, adults])

        page.wait_for_timeout(1000)
        page.locator("input[value='Book Now'], button:has-text('Book Now'), input[type='submit']").first.click()
        page.wait_for_load_state("networkidle", timeout=30000)
        page.wait_for_timeout(3000)

        body_text = page.locator("body").inner_text()
        browser.close()

        dwmatia = []
        if "No rooms available" not in body_text and "Δεν βρέθηκαν" not in body_text:
            lines = [l.strip() for l in body_text.split("\n") if l.strip()]
            for i, line in enumerate(lines):
                if any(w in line.upper() for w in ["SUITE", "VILLA"]) and any(c in " ".join(lines[i:i+6]) for c in ["€", "EUR"]):
                    dwmatia.append(" | ".join(lines[i:i+5]))

        return dwmatia

if __name__ == "__main__":
    c_in = sys.argv[1] if len(sys.argv) > 1 else "01/06/2027"
    c_out = sys.argv[2] if len(sys.argv) > 2 else "07/06/2027"
    ad = int(sys.argv[3]) if len(sys.argv) > 3 else 4

    print(f"Έλεγχος Zante Suites για {c_in} - {c_out} ({ad} ενήλικες)...")
    apotelesmata = elegxos_zantesuites(c_in, c_out, ad)
    if not apotelesmata:
        print("Δεν βρέθηκαν διαθέσιμα δωμάτια.")
    else:
        for d in apotelesmata:
            print("•", d)
