"""Unit tests for data-cleaning-etl-ai."""

from pathlib import Path
from data_etl.cleaner import load_csv, normalize_phone, run_etl


def test_normalize_phone_formats_us_numbers() -> None:
    assert normalize_phone("(415) 555-0101") == "+1-415-555-0101"
    assert normalize_phone("1-800-555-1234") == "+1-800-555-1234"


def test_run_etl_deduplicates_and_quarantines_bad_rows() -> None:
    rows = load_csv(Path(__file__).resolve().parents[1] / "samples" / "dirty_crm.csv")
    report = run_etl(rows)
    assert report["total_input_rows"] == 5
    assert report["cleaned_count"] == 2
    assert report["duplicates_removed"] == 1
    assert report["quarantined_count"] == 3
    assert report["cleaned_rows"][0]["name"] == "Ada Lovelace"
    assert report["cleaned_rows"][0]["email"] == "ada@analytical.io"
    assert report["cleaned_rows"][0]["stage"] == "qualified_lead"
