import sys
import requests
from bs4 import BeautifulSoup

BOOKING_URL = "https://" + "zantesuites.com" + "/your-booking/"

def elegxos_zantesuites(checkin="12/06/2027", checkout="18/06/2027", adults=4):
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

    r = requests.post(BOOKING_URL, data=data, headers=headers, timeout=20)
    soup = BeautifulSoup(r.text, "html.parser")

    # Τυπώνουμε όλα τα blocks δωματίων που βρήκε η BeautifulSoup στο HTML
    all_lines = [line.strip() for line in soup.get_text("\n").split("\n") if line.strip()]
    for i, line in enumerate(all_lines):
        if any(k in line for k in ["€", "EUR", "No rooms", "Suite", "Villa", "Nights", "Select"]):
            print(f"[{i}] {line}")

    return []

if __name__ == "__main__":
    c_in = sys.argv[1] if len(sys.argv) > 1 else "12/06/2027"
    c_out = sys.argv[2] if len(sys.argv) > 2 else "18/06/2027"
    ad = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    elegxos_zantesuites(c_in, c_out, ad)
