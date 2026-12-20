"""Simple price tracker.

Checks product prices on web pages, logs them to a CSV file,
and prints (or emails) an alert when a price drops below your target.

Usage:
    pip install -r requirements.txt
    python price_tracker.py
"""

import csv
import re
import smtplib
import ssl
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

import requests
from bs4 import BeautifulSoup

# ---------------------------------------------------------------
# 1. CONFIGURE YOUR PRODUCTS HERE
#    - url:      product page
#    - selector: CSS selector of the element that holds the price
#                (right-click the price in your browser > Inspect)
#    - target:   alert when price is at or below this number
# ---------------------------------------------------------------
PRODUCTS = [
    {
        "name": "Example Product",
        "url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
        "selector": "p.price_color",
        "target": 60.00,
    },
]

CSV_FILE = Path("prices.csv")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0 Safari/537.36"
    )
}

# ---------------------------------------------------------------
# 2. OPTIONAL: EMAIL ALERTS (leave EMAIL_ENABLED = False to skip)
#    For Gmail, create an "App Password" in your Google account.
# ---------------------------------------------------------------
EMAIL_ENABLED = False
EMAIL_FROM = "you@gmail.com"
EMAIL_PASSWORD = "your-app-password"
EMAIL_TO = "you@gmail.com"


def parse_price(text: str) -> float:
    """Turn text like '£51.77' or '$1,299.00' into a float."""
    cleaned = re.sub(r"[^\d.,]", "", text)
    if "," in cleaned and "." in cleaned:
        if cleaned.rfind(",") > cleaned.rfind("."):
            # European style: 1.299,50
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            # US style: 1,299.50
            cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        # Treat a lone comma as a decimal separator if followed by 2 digits
        if re.search(r",\d{2}$", cleaned):
            cleaned = cleaned.replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    return float(cleaned)


def fetch_price(url: str, selector: str) -> float:
    response = requests.get(url, headers=HEADERS, timeout=15)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    element = soup.select_one(selector)
    if element is None:
        raise ValueError(f"Selector '{selector}' not found on the page")
    return parse_price(element.get_text(strip=True))


def log_price(name: str, price: float) -> None:
    new_file = not CSV_FILE.exists()
    with CSV_FILE.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(["timestamp", "product", "price"])
        writer.writerow([datetime.now().isoformat(timespec="seconds"), name, price])


def send_email(subject: str, body: str) -> None:
    message = EmailMessage()
    message["From"] = EMAIL_FROM
    message["To"] = EMAIL_TO
    message["Subject"] = subject
    message.set_content(body)
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(EMAIL_FROM, EMAIL_PASSWORD)
        server.send_message(message)


def main() -> None:
    for product in PRODUCTS:
        name = product["name"]
        try:
            price = fetch_price(product["url"], product["selector"])
        except Exception as error:  # keep going if one product fails
            print(f"[ERROR] {name}: {error}")
            continue

        log_price(name, price)
        print(f"[OK] {name}: {price:.2f}")

        if price <= product["target"]:
            alert = f"PRICE DROP! {name} is now {price:.2f} (target {product['target']:.2f})\n{product['url']}"
            print(alert)
            if EMAIL_ENABLED:
                send_email(f"Price drop: {name}", alert)


if __name__ == "__main__":
    main()
