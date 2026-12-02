"""Streamlit Community Cloud app ko jagaye rakhne ke liye.

Headless browser app kholta hai (jaise koi visitor aaya ho). Agar app so chuki ho to
"Yes, get this app back up!" button dabata hai. Phir intezaar karta hai ke dashboard
ka title nazar aaye. Nazar na aaye to script fail hoti hai, taake GitHub par run laal dikhe.
"""
import sys
import time

from playwright.sync_api import sync_playwright

URL = "https://healthcare-appointments-analysis-ncq6hvzewgdys9yhnryv57.streamlit.app/"
TITLE = "Medical appointment no-shows"
WAKE_BUTTON = "Yes, get this app back up!"


def title_visible(page) -> bool:
    # Streamlit Cloud kabhi page mein, kabhi iframe ke andar app dikhata hai: sab frames dekhein.
    return any(f.get_by_text(TITLE).count() > 0 for f in page.frames)


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(URL, wait_until="domcontentloaded", timeout=60_000)
        page.wait_for_timeout(8_000)

        button = page.get_by_role("button", name=WAKE_BUTTON)
        if button.count() > 0:
            print("App so rahi thi, jaga raha hun...")
            button.first.click()

        deadline = time.time() + 180
        while time.time() < deadline:
            if title_visible(page):
                print("App chal rahi hai.")
                browser.close()
                return 0
            page.wait_for_timeout(5_000)

        print("App 3 minute mein nazar nahi aayi.")
        browser.close()
        return 1


if __name__ == "__main__":
    sys.exit(main())
