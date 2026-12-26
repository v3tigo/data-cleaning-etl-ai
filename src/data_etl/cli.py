"""CLI entrypoint for data-cleaning-etl-ai."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from data_etl.cleaner import load_csv, run_etl, write_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="Normalize, deduplicate, and audit CSV/CRM data.")
    parser.add_argument("--input", required=True, help="Path to raw CSV file")
    parser.add_argument("--output-csv", default="output/cleaned_crm.csv", help="Cleaned CSV path")
    parser.add_argument("--audit-json", default="output/audit_report.json", help="Audit JSON path")
    args = parser.parse_args()

    rows = load_csv(Path(args.input))
    report = run_etl(rows)
    write_csv(Path(args.output_csv), report["cleaned_rows"])

    audit_path = Path(args.audit_json)
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    audit_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(
        f"Processed {report['total_input_rows']} rows -> "
        f"{report['cleaned_count']} clean, "
        f"{report['duplicates_removed']} duplicates removed, "
        f"{report['quarantined_count']} quarantined."
    )


if __name__ == "__main__":
    main()
