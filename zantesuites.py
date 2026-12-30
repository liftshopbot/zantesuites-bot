import sys
from datetime import datetime
from playwright.sync_api import sync_playwright

def _select_date_in_calendar(page, dt):
    target_month = dt.strftime("%B")
    target_year = str(dt.year)
    target_day = str(dt.day)

    for _ in range(24):
        groups = page.locator("#ui-datepicker-div .ui-datepicker-group")
        count = groups.count()
        if count > 0:
            for i in range(count):
                grp = groups.nth(i)
                title = grp.locator(".ui-datepicker-title").inner_text()
                if target_month in title and target_year in title:
                    grp.locator(f"td a:text-is('{target_day}')").click()
                    return
        else:
            title = page.locator("#ui-datepicker-div .ui-datepicker-title").first.inner_text()
            if target_month in title and target_year in title:
                page.locator(f"#ui-datepicker-div td a:text-is('{target_day}')").first.click()
                return

        page.locator("#ui-datepicker-div .ui-datepicker-next").first.click()

def _check_single_page(page, checkin, checkout, adults=4, first_run=False):
    dt_in = datetime.strptime(checkin, "%d/%m/%Y")
    dt_out = datetime.strptime(checkout, "%d/%m/%Y")

    # Σωστή σελίδα κρατήσεων όπου υπάρχει η φόρμα με το κουμπί "Search"
    page.goto("https://zantesuites.com", wait_until="domcontentloaded", timeout=25000)
    page.wait_for_timeout(1000)

    if first_run:
        try:
            accept_btn = page.locator("button.cky-btn-accept, button:has-text('Accept All')").first
            if accept_btn.is_visible(timeout=1500):
                accept_btn.click()
        except Exception:
            pass

    # Βρίσκουμε τη φόρμα που περιέχει το κουμπί "Search"
    main_form = page.locator("form:has(button:has-text('Search')), form:has(input[value='Search'])").last
    date_inputs = main_form.locator("input:not([type='hidden']):visible")

    # 1. Πρώτο κουτάκι = Check-in Date
    in_box = date_inputs.nth(0)
    in_box.scroll_into_view_if_needed()
    in_box.click()
    page.locator("#ui-datepicker-div").wait_for(state="visible", timeout=5000)
    _select_date_in_calendar(page, dt_in)
    page.wait_for_timeout(300)

    # 2. Δεύτερο κουτάκι = Check-out Date
    out_box = date_inputs.nth(1)
    out_box.click()
    page.locator("#ui-datepicker-div").wait_for(state="visible", timeout=5000)
    _select_date_in_calendar(page, dt_out)
    page.wait_for_timeout(300)

    # 3. Επιλογή Ενηλίκων & Πάτημα Search μέσα στην ίδια φόρμα
    try:
        main_form.locator("select[name='adults[]']").first.select_option(str(adults))
    except Exception:
        pass

    main_form.locator("button:has-text('Search'), input[value='Search']").first.click()
    page.wait_for_load_state("networkidle", timeout=25000)
    page.wait_for_timeout(1200)

    body_text = page.locator("body").inner_text()
    dwmatia = []
    if "No rooms available" not in body_text and "Δεν βρέθηκαν" not in body_text:
        lines = [l.strip() for l in body_text.split("\n") if l.strip()]
        for i, line in enumerate(lines):
            if any(w in line.upper() for w in ["SUITE", "VILLA"]) and any(c in " ".join(lines[i:i+6]) for c in ["€", "EUR"]):
                dwmatia.append(" | ".join(lines[i:i+5]))
    return dwmatia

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
