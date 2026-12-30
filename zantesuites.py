import sys
from datetime import datetime
from playwright.sync_api import sync_playwright

BOOKING_URL = "https://" + "zantesuites.com" + "/your-booking/"

def _check_single_page(page, checkin, checkout, adults=4, first_run=False):
    dt_in = datetime.strptime(checkin, "%d/%m/%Y")
    dt_out = datetime.strptime(checkout, "%d/%m/%Y")

    page.goto(BOOKING_URL, wait_until="networkidle", timeout=30000)

    if first_run:
        try:
            accept_btn = page.locator("button.cky-btn-accept, button:has-text('Accept All')").first
            if accept_btn.is_visible(timeout=1500):
                accept_btn.click()
        except Exception:
            pass

    # Βρίσκουμε όλα τα input της τελευταίας φόρμας (της κύριας φόρμας αναζήτησης) και τα γεμίζουμε απευθείας
    page.evaluate("""([checkin, checkout, inY, inM, inD, outY, outM, outD, adults]) => {
        const forms = Array.from(document.querySelectorAll('form'));
        // Προτιμάμε τη φόρμα που έχει κουμπί Search ή Book Now
        const targetForm = forms.reverse().find(f => f.innerText.includes('Search') || f.innerText.includes('Check-in')) || forms[0];
        if (!targetForm) return;

        const $ = window.jQuery;
        const inputs = Array.from(targetForm.querySelectorAll('input'));
        
        // 1. Αν υπάρχει jQuery datepicker στα inputs της φόρμας, το ενημερώνουμε επίσημα
        if ($) {
            $(targetForm).find('input').each(function(idx) {
                const $el = $(this);
                if ($el.hasClass('hasDatepicker')) {
                    const isCheckout = (this.name && this.name.includes('out')) || idx > 0;
                    const dObj = isCheckout ? new Date(outY, outM - 1, outD) : new Date(inY, inM - 1, inD);
                    $el.datepicker('setDate', dObj);
                    const onSel = $el.datepicker('option', 'onSelect');
                    if (typeof onSel === 'function') {
                        onSel.call(this, $el.val(), $el.data('datepicker'));
                    }
                }
            });
        }

        // 2. Επίσης γεμίζουμε απευθείας τις τιμές (values) των πεδίων check-in / check-out
        inputs.forEach(inp => {
            const n = (inp.name || '').toLowerCase();
            if (n.includes('checkindate') || n === 'checkin') {
                inp.removeAttribute('readonly');
                inp.value = checkin;
            } else if (n.includes('checkoutdate') || n === 'checkout') {
                inp.removeAttribute('readonly');
                inp.value = checkout;
            }
        });

        // 3. Επιλογή ενηλίκων
        const adultSel = targetForm.querySelector("select[name='adults[]'], select[name='adults']");
        if (adultSel) adultSel.value = String(adults);

        // 4. Υποβολή της φόρμας
        const btn = targetForm.querySelector("button[type='submit'], input[type='submit']");
        if (btn) {
            btn.click();
        } else {
            targetForm.submit();
        }
    }""", [checkin, checkout, dt_in.year, dt_in.month, dt_in.day, dt_out.year, dt_out.month, dt_out.day, adults])

    page.wait_for_load_state("networkidle", timeout=25000)
    page.wait_for_timeout(1500)

    body_text = page.locator("body").inner_text()
    dwmatia = []
    if "No rooms available" not in body_text and "Δεν βρέθηκαν" not in body_text:
        lines = [l.strip() for l in body_text.split("\n") if l.strip()]
        for i, line in enumerate(lines):
            if any(w in line.upper() for w in ["SUITE", "VILLA"]) and any(c in " ".join(lines[i:i+6]) for c in ["€", "EUR"]):
                dwmatia.append(" | ".join(lines[i:i+5]))
    return dwmatia

def elegxos_zantesuites(checkin="12/06/2027", checkout="18/06/2027", adults=4):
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
    c_in = sys.argv[1] if len(sys.argv) > 1 else "12/06/2027"
    c_out = sys.argv[2] if len(sys.argv) > 2 else "18/06/2027"
    ad = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    print(f"Έλεγχος Zante Suites για {c_in} - {c_out} ({ad} ενήλικες)...")
    apotelesmata = elegxos_zantesuites(c_in, c_out, ad)
    if not apotelesmata:
        print("Δεν βρέθηκαν διαθέσιμα δωμάτια.")
    else:
        for d in apotelesmata:
            print("•", d)
