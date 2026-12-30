import sys
from datetime import datetime
from playwright.sync_api import sync_playwright

BOOKING_URL = "https://" + "zantesuites.com" + "/your-booking/"

def _check_single_page(page, checkin, checkout, adults=4, first_run=False):
    dt_in = datetime.strptime(checkin, "%d/%m/%Y")
    dt_out = datetime.strptime(checkout, "%d/%m/%Y")

    page.goto(BOOKING_URL, wait_until="domcontentloaded", timeout=25000)
    page.wait_for_timeout(1200)

    if first_run:
        try:
            accept_btn = page.locator("button.cky-btn-accept, button:has-text('Accept All')").first
            if accept_btn.is_visible(timeout=1500):
                accept_btn.click()
                page.wait_for_timeout(500)
        except Exception:
            pass

    # Στοχεύουμε ΑΠΟΚΛΕΙΣΤΙΚΑ την κύρια φόρμα του VikBooking (id='checkindate' & id='checkoutdate')
    page.evaluate("""([checkin, checkout, inY, inM, inD, outY, outM, outD, adults]) => {
        const inEl = document.getElementById('checkindate');
        const outEl = document.getElementById('checkoutdate');
        if (!inEl || !outEl) return;

        const form = inEl.closest('form');
        const $ = window.jQuery;

        if ($) {
            const $in = $(inEl);
            const $out = $(outEl);
            if ($in.hasClass('hasDatepicker')) {
                $in.datepicker('setDate', new Date(inY, inM - 1, inD));
                const onSelIn = $in.datepicker('option', 'onSelect');
                if (typeof onSelIn === 'function') onSelIn.call(inEl, $in.val(), $in.data('datepicker'));
            }
            if ($out.hasClass('hasDatepicker')) {
                $out.datepicker('setDate', new Date(outY, outM - 1, outD));
                const onSelOut = $out.datepicker('option', 'onSelect');
                if (typeof onSelOut === 'function') onSelOut.call(outEl, $out.val(), $out.data('datepicker'));
            }
        }

        inEl.removeAttribute('readonly');
        inEl.value = checkin;
        outEl.removeAttribute('readonly');
        outEl.value = checkout;

        if (form) {
            const adultSel = form.querySelector("select[name='adults[]']");
            if (adultSel) adultSel.value = String(adults);

            const submitBtn = form.querySelector("button[type='submit'], input[type='submit']");
            if (submitBtn) {
                submitBtn.click();
            } else {
                form.submit();
            }
        }
    }""", [checkin, checkout, dt_in.year, dt_in.month, dt_in.day, dt_out.year, dt_out.month, dt_out.day, adults])

    page.wait_for_load_state("domcontentloaded", timeout=25000)
    page.wait_for_timeout(2000)

    body_text = page.locator("body").inner_text()
    clean_lines = [l.strip() for l in body_text.split("\n") if l.strip()]

    dwmatia = []
    if "No rooms available" not in body_text and "Δεν βρέθηκαν" not in body_text:
        for i, line in enumerate(clean_lines):
            # Εντοπίζουμε τα δωμάτια (Suite / Villa) μαζί με την τιμή τους (€ / EUR)
            if any(w in line.upper() for w in ["SUITE", "VILLA"]) and not line.upper().startswith("CLICK FOR"):
                window_txt = " ".join(clean_lines[i:i+8])
                if "€" in window_txt or "EUR" in window_txt:
                    # Βρίσκουμε το κομμάτι που περιέχει την τιμή
                    price_part = next((x for x in clean_lines[i+1:i+8] if "€" in x or "EUR" in x), "")
                    dwmatia.append(f"{line} ({price_part})" if price_part else line)

    # Αφαίρεση διπλότυπων διατηρώντας τη σειρά
    seen = set()
    unique_dwmatia = []
    for d in dwmatia:
        if d not in seen:
            seen.add(d)
            unique_dwmatia.append(d)

    return unique_dwmatia

def elegxos_zantesuites(checkin="12/04/2027", checkout="18/04/2027", adults=4):
    res = elegxos_pollon_imerominion([(checkin, checkout)], adults=adults)
    return res.get((checkin, checkout), [])

def elegxos_pollon_imerominion(dates_list, adults=4):
    results = {}
    if not dates_list:
        return results

    blocked_domains = ["google-analytics", "googletagmanager", "facebook", "doubleclick", "hotjar", "youtube"]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--disable-gpu", "--no-sandbox", "--disable-blink-features=AutomationControlled"])
        context = browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
        )
        
        def handle_route(route):
            if route.request.resource_type in ["image", "font", "media"]:
                route.abort()
            elif any(d in route.request.url for d in blocked_domains):
                route.abort()
            else:
                route.continue_()

        context.route("**/*", handle_route)
        page = context.new_page()

        for idx, (c_in, c_out) in enumerate(dates_list):
            try:
                results[(c_in, c_out)] = _check_single_page(page, c_in, c_out, adults, first_run=(idx == 0))
            except Exception as e:
                print(f"Error checking {c_in}-{c_out}: {e}")
                results[(c_in, c_out)] = []

        browser.close()
    return results

if __name__ == "__main__":
    c_in = sys.argv[1] if len(sys.argv) > 1 else "12/04/2027"
    c_out = sys.argv[2] if len(sys.argv) > 2 else "18/04/2027"
    ad = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    print(f"Έλεγχος Zante Suites για {c_in} - {c_out} ({ad} ενήλικες)...")
    apotelesmata = elegxos_zantesuites(c_in, c_out, ad)
    if not apotelesmata:
        print("Δεν βρέθηκαν διαθέσιμα δωμάτια.")
    else:
        for d in apotelesmata:
            print("•", d)
