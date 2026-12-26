"""CRM/CSV normalization, deduplication, and anomaly audit engine."""

from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def normalize_phone(raw: str) -> str:
    digits = re.sub(r"\D", "", raw or "")
    if len(digits) == 10:
        return f"+1-{digits[:3]}-{digits[3:6]}-{digits[6:]}"
    if len(digits) == 11 and digits.startswith("1"):
        return f"+1-{digits[1:4]}-{digits[4:7]}-{digits[7:]}"
    return raw.strip()


def normalize_row(row: Dict[str, str]) -> Tuple[Dict[str, str], List[str]]:
    issues: List[str] = []
    name = " ".join((row.get("name") or "").strip().split()).title()
    company = " ".join((row.get("company") or "").strip().split())
    email = (row.get("email") or "").strip().lower()
    phone = normalize_phone(row.get("phone") or "")
    stage = (row.get("stage") or "new").strip().lower().replace(" ", "_")

    if not name:
        issues.append("missing_name")
    if not email:
        issues.append("missing_email")
    elif not EMAIL_RE.match(email):
        issues.append("invalid_email")

    cleaned = {
        "name": name,
        "email": email,
        "phone": phone,
        "company": company,
        "stage": stage,
    }
    return cleaned, issues


def run_etl(rows: List[Dict[str, str]]) -> Dict[str, Any]:
    seen_keys: set[str] = set()
    cleaned_rows: List[Dict[str, str]] = []
    quarantine_rows: List[Dict[str, Any]] = []
    duplicates_removed = 0

    for idx, raw in enumerate(rows, start=1):
        cleaned, issues = normalize_row(raw)
        dedup_key = cleaned["email"] or f"{cleaned['name'].lower()}::{cleaned['company'].lower()}"

        if dedup_key and dedup_key in seen_keys:
            duplicates_removed += 1
            quarantine_rows.append({"row": idx, "reason": "duplicate", "record": cleaned})
            continue
        if dedup_key:
            seen_keys.add(dedup_key)

        if issues:
            quarantine_rows.append({"row": idx, "reason": ",".join(issues), "record": cleaned})
        else:
            cleaned_rows.append(cleaned)

    return {
        "total_input_rows": len(rows),
        "cleaned_count": len(cleaned_rows),
        "duplicates_removed": duplicates_removed,
        "quarantined_count": len(quarantine_rows),
        "cleaned_rows": cleaned_rows,
        "quarantine": quarantine_rows,
    }


def load_csv(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: List[Dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["name", "email", "phone", "company", "stage"]
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
