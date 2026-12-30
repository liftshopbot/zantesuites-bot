import sys
import requests
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor

BOOKING_URL = "https://" + "zantesuites.com" + "/your-booking/"

def elegxos_zantesuites(checkin="12/04/2027", checkout="18/04/2027", adults=4):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        "Referer": BOOKING_URL
    }
    data = {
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

    try:
        r = requests.post(BOOKING_URL, data=data, headers=headers, timeout=15)
        if r.status_code != 200:
            return []
    except Exception as e:
        print(f"Request error ({checkin}-{checkout}): {e}")
        return []

    soup = BeautifulSoup(r.text, "html.parser")
    lines = [line.strip() for line in soup.get_text("\n").split("\n") if line.strip()]

    # Αν γράφει ότι δεν υπάρχουν δωμάτια, επιστρέφουμε κενή λίστα
    full_text = " ".join(lines)
    if "No rooms available" in full_text or "Δεν βρέθηκαν" in full_text:
        return []

    dwmatia = []
    # Σαρώνουμε από το 'Room Selected:' και κάτω για να μη πιάσουμε τίτλους από το μενού
    start_idx = 0
    for idx, line in enumerate(lines):
        if "Room Selected" in line or "Nights" in line:
            start_idx = idx
            break

    i = start_idx
    while i < len(lines):
        line = lines[i]
        # Εντοπίζουμε τίτλο δωματίου (Suite / Villa / Apartment)
        if any(w in line.upper() for w in ["SUITE", "VILLA", "APARTMENT"]) and len(line) < 50 and "Zante Suites" not in line:
            room_name = line
            price_str = ""
            has_select = False
            # Ψάχνουμε στις επόμενες 18 γραμμές για το '€' και το 'Select'
            for j in range(i + 1, min(i + 20, len(lines))):
                if lines[j] == "€" and j + 1 < len(lines):
                    price_str = f"€{lines[j+1]}"
                elif "€" in lines[j] and len(lines[j]) < 15:
                    price_str = lines[j]
                if lines[j] == "Select":
                    has_select = True
                    i = j  # Προχωράμε τον δείκτη μετά το Select
                    break
            if has_select:
                dwmatia.append(f"{room_name} ({price_str})" if price_str else room_name)
        i += 1

    return dwmatia

def elegxos_pollon_imerominion(dates_list, adults=4):
    """Ελέγχει όλες τις ημερομηνίες ταυτόχρονα (παράλληλα) σε 2-3 δευτερόλεπτα!"""
    results = {}
    if not dates_list:
        return results

    with ThreadPoolExecutor(max_workers=6) as executor:
        future_to_dates = {
            executor.submit(elegxos_zantesuites, c_in, c_out, adults): (c_in, c_out)
            for c_in, c_out in dates_list
        }
        for future in future_to_dates:
            pair = future_to_dates[future]
            try:
                results[pair] = future.result()
            except Exception:
                results[pair] = []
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
        print(f"Βρέθηκαν {len(apotelesmata)} διαθέσιμα δωμάτια:")
        for d in apotelesmata:
            print("•", d)
