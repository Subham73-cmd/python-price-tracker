# Python Price Tracker

A small script that checks product prices on any web page, logs them to a CSV file, and alerts you when a price drops below your target.

## Features
- Track multiple products
- Works on most sites using a CSS selector
- Saves price history to `prices.csv`
- Optional email alerts

## Setup
```bash
pip install -r requirements.txt
python price_tracker.py
```

## Configure
Edit the `PRODUCTS` list in `price_tracker.py`:
```python
{"name": "My Product", "url": "https://...", "selector": "span.price", "target": 49.99}
```
Find the selector by right-clicking the price in your browser and choosing Inspect.

## Run it daily
- **Windows:** Task Scheduler
- **Mac/Linux:** `crontab -e` and add `0 9 * * * python3 /path/to/price_tracker.py`

## Authors

- [Subham Nayak](https://github.com/Subham73-cmd)

## Note
Some sites block scrapers or load prices with JavaScript. Check a site's terms before scraping it.
