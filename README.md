# My own demo project: CSV Cleanup

**My own demo project** by scplaystudio (Serhat Canbaz). This is a personal portfolio demo, not client work. All sample data is fictional.

A small Python script (standard library only) that cleans a messy orders CSV, plus a static demo page.

## What it does
1. Trims whitespace on every field
2. Normalizes headers (lowercase, snake_case, strips BOM/odd characters; `E-mail` → `email`, `Qty` → `quantity`)
3. Drops completely empty rows
4. Normalizes `order_date` to `YYYY-MM-DD` (`1/2/26`, `2026-03-04`, `4 Mar 2026`, …). Slash dates are read as month/day; unparseable values are left as-is
5. Lowercases and trims emails
6. Collapses repeated spaces in `customer_name` and `city`
7. Title-cases `customer_name` and `city`
8. Drops exact duplicate rows after cleanup
9. Output columns: `order_id, order_date, customer_name, email, city, item, quantity, amount` (missing ones are left empty; unknown extra columns are appended)

## Run
```bash
python csv_cleanup.py samples/messy_orders.csv -o output.csv
```
Without `-o` the result is printed to stdout.

## Test
```bash
pip install -r requirements-dev.txt   # pytest
python -m pytest
```

## Demo page
`web/` is a static page (no backend, relative paths only) for GitHub Pages at `/scplaystudio-csv-cleanup/`. It shows the before/after sample and lets you try your own CSV in the browser using a JavaScript port of the same rules. Open `web/index.html` directly or serve it with `python -m http.server -d web`.

Files in `samples/`: `messy_orders.csv` (input) and `clean_orders.csv` (expected output, verified by the tests).
