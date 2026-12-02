#!/usr/bin/env python3
"""My own demo project: CSV cleanup for messy order exports.

Personal demo by scplaystudio (not client work). Standard library only.

Usage:
    python csv_cleanup.py input.csv -o output.csv
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from datetime import datetime
from typing import Iterable

OUTPUT_COLUMNS = [
    "order_id", "order_date", "customer_name", "email",
    "city", "item", "quantity", "amount",
]

# Common header spellings mapped to canonical names (after snake_case).
HEADER_ALIASES = {
    "e_mail": "email",
    "email_address": "email",
    "qty": "quantity",
    "customer": "customer_name",
    "name": "customer_name",
    "date": "order_date",
    "orderid": "order_id",
    "id": "order_id",
}

# Slash dates are read as month/day (US style): 1/2/26 -> 2026-01-02.
DATE_FORMATS = [
    "%Y-%m-%d", "%m/%d/%y", "%m/%d/%Y", "%d %b %Y", "%d %B %Y",
    "%b %d, %Y", "%B %d, %Y",
]

TEXT_COLUMNS = ("customer_name", "city")


def normalize_header(name: str) -> str:
    """Lowercase snake_case; strips BOM and odd characters."""
    name = name.replace("﻿", "").strip().lower()
    name = re.sub(r"[^a-z0-9]+", "_", name).strip("_")
    return HEADER_ALIASES.get(name, name)


def collapse_spaces(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def title_case(value: str) -> str:
    return value.title()


def normalize_date(value: str) -> str:
    """Return YYYY-MM-DD, or the trimmed input if it cannot be parsed."""
    value = collapse_spaces(value)
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            continue
    return value


def clean_row(row: dict[str, str]) -> dict[str, str]:
    cleaned = {k: (v or "").strip() for k, v in row.items()}
    for col in TEXT_COLUMNS:
        if col in cleaned:
            cleaned[col] = title_case(collapse_spaces(cleaned[col]))
    if "email" in cleaned:
        cleaned["email"] = cleaned["email"].lower()
    if "order_date" in cleaned and cleaned["order_date"]:
        cleaned["order_date"] = normalize_date(cleaned["order_date"])
    return cleaned


def clean_rows(rows: Iterable[list[str]]) -> tuple[list[str], list[dict[str, str]]]:
    """Clean raw CSV rows (first row = header). Returns (columns, cleaned rows)."""
    it = iter(rows)
    try:
        raw_header = next(it)
    except StopIteration:
        return list(OUTPUT_COLUMNS), []
    header = [normalize_header(h) for h in raw_header]
    extras = [h for h in dict.fromkeys(header) if h and h not in OUTPUT_COLUMNS]
    columns = OUTPUT_COLUMNS + extras

    seen: set[tuple[str, ...]] = set()
    out: list[dict[str, str]] = []
    for raw in it:
        if not any(cell.strip() for cell in raw):
            continue  # completely empty row
        row = {}
        for h, cell in zip(header, raw):
            if h and h not in row:
                row[h] = cell
        row = clean_row(row)
        full = {c: row.get(c, "") for c in columns}
        key = tuple(full[c] for c in columns)
        if key in seen:
            continue  # exact duplicate after cleanup
        seen.add(key)
        out.append(full)
    return columns, out


def clean_csv(input_path: str, output_path: str) -> int:
    with open(input_path, newline="", encoding="utf-8-sig") as f:
        columns, rows = clean_rows(csv.reader(f))
    if output_path == "-":
        writer = csv.DictWriter(sys.stdout, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    else:
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    return len(rows)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Clean a messy orders CSV (personal demo project).")
    p.add_argument("input", help="path to messy CSV")
    p.add_argument("-o", "--output", default="-", help="output CSV path (default: stdout)")
    args = p.parse_args(argv)
    n = clean_csv(args.input, args.output)
    if args.output != "-":
        print(f"Wrote {n} cleaned rows to {args.output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
