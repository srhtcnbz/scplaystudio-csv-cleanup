import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import csv_cleanup as cc  # noqa: E402


def run(rows):
    return cc.clean_rows(rows)


def test_trims_whitespace_on_every_field():
    _, out = run([["order_id", "item"], ["  1 ", "  Lamp  "]])
    assert out[0]["order_id"] == "1" and out[0]["item"] == "Lamp"


def test_header_normalization_bom_and_snake_case():
    assert cc.normalize_header("﻿Order ID") == "order_id"
    assert cc.normalize_header(" Customer  Name ") == "customer_name"
    assert cc.normalize_header("E-mail") == "email"
    assert cc.normalize_header("Qty") == "quantity"
    assert cc.normalize_header("Order-Date!") == "order_date"


def test_drops_completely_empty_rows():
    _, out = run([["order_id", "item"], ["", ""], ["  ", ""], ["1", "Lamp"], []])
    assert len(out) == 1


def test_date_formats_to_iso():
    assert cc.normalize_date("1/2/26") == "2026-01-02"
    assert cc.normalize_date("2026-03-04") == "2026-03-04"
    assert cc.normalize_date("4 Mar 2026") == "2026-03-04"
    assert cc.normalize_date("12/15/2025") == "2025-12-15"
    assert cc.normalize_date(" 4  March 2026 ") == "2026-03-04"
    assert cc.normalize_date("not a date") == "not a date"


def test_email_lowercase_and_trim():
    _, out = run([["email"], ["  ADA@Example.COM "]])
    assert out[0]["email"] == "ada@example.com"


def test_collapse_and_title_case_text_fields():
    _, out = run([["customer_name", "city"], ["  ada    EXAMPLE ", "demo   CITY"]])
    assert out[0]["customer_name"] == "Ada Example"
    assert out[0]["city"] == "Demo City"


def test_drops_exact_duplicates_after_cleanup():
    rows = [
        ["order_id", "customer_name", "email"],
        ["1", "ada  example", "ADA@example.com"],
        ["1", "Ada Example", " ada@example.com "],
    ]
    _, out = run(rows)
    assert len(out) == 1


def test_stable_column_order_and_missing_columns():
    cols, out = run([["amount", "Order ID"], ["5", "1"]])
    assert cols == cc.OUTPUT_COLUMNS
    assert list(out[0].keys()) == cc.OUTPUT_COLUMNS
    assert out[0]["order_id"] == "1" and out[0]["email"] == ""


def test_sample_files_match(tmp_path):
    out_path = tmp_path / "out.csv"
    n = cc.clean_csv(str(ROOT / "samples" / "messy_orders.csv"), str(out_path))
    expected = (ROOT / "samples" / "clean_orders.csv").read_text(encoding="utf-8")
    assert out_path.read_text(encoding="utf-8") == expected
    assert n == len(list(csv.reader(expected.splitlines()))) - 1


def test_cli(tmp_path):
    out_path = tmp_path / "o.csv"
    assert cc.main([str(ROOT / "samples" / "messy_orders.csv"), "-o", str(out_path)]) == 0
    assert out_path.exists()
