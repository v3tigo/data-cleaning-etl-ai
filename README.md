# CSV/CRM Data Normalization, Deduplication & Audit ETL Pipeline

Automated ETL pipeline for cleaning messy CRM/spreadsheet exports, standardizing contacts, removing duplicates, and quarantining invalid rows before import.

## Problem
CRM exports and lead lists accumulate inconsistent casing, unformatted phone numbers, duplicate emails, and missing/invalid fields that break downstream automations.

## Solution
A deterministic Python ETL pipeline + GitHub Actions workflow (`clean-etl.yml`) that normalizes fields, deduplicates records, quarantines anomalies into an audit JSON report, and outputs clean CSVs.

## Architecture
```mermaid
flowchart LR
  A[Raw CSV] --> B[Normalize Name, Email, Phone, Stage]
  B --> C[Deduplicate by Email / Name+Company]
  C --> D{Valid?}
  D -->|Yes| E[output/cleaned_crm.csv]
  D -->|No| F[output/audit_report.json]
```

## Setup & Usage
```bash
PYTHONPATH=src python3 -m data_etl.cli --input samples/dirty_crm.csv
```

## Demo (Sample Run)
**Input (`samples/dirty_crm.csv`):** 5 rows (mixed casing, duplicate `ada@analytical.io`, invalid email `not-an-email`, missing name).

**Captured Output:**
```text
Processed 5 rows -> 2 clean, 1 duplicates removed, 3 quarantined.
```
**`output/cleaned_crm.csv`:**
```csv
name,email,phone,company,stage
Ada Lovelace,ada@analytical.io,+1-415-555-0101,Analytical Engines Inc,qualified_lead
Grace Hopper,grace@navy.mil,+1-212-555-0199,US Navy,new
```

## Test Results
**Command:** `PYTHONPATH=src pytest tests -v`
```text
tests/test_data_etl.py::test_normalize_phone_formats_us_numbers PASSED   [ 50%]
tests/test_data_etl.py::test_run_etl_deduplicates_and_quarantines_bad_rows PASSED [100%]
2 passed in 0.03s
```

## Limitations
- **US/NANP Phone Assumption:** 10-digit and 11-digit (`1-...`) phone numbers are formatted to `+1-XXX-XXX-XXXX`; international formats are preserved as-is.
- **Exact-Key Deduplication:** Deduplicates on normalized lowercase email (or `name::company` if email is missing); fuzzy company-name matching (e.g., `Inc` vs `Inc.`) is not yet included.
- **Fixed Schema:** Expects columns `name, email, phone, company, stage`.
