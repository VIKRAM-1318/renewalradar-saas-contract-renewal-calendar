# RenewalRadar — SaaS Contract Renewal Calendar

Extract SaaS contract renewal, notice-window, billing, and price-escalation terms into a source-linked renewal register and human-review exception queue.

- **Agensi Listing:** https://agensi.io/skills/renewalradar-saas-contract-renewal-calendar
- **Version:** 1.0.0
- **Maintainer:** Vikram R

---

## Project Overview

Finance and operations teams often miss SaaS opt-out deadlines because notice windows (`30`, `60`, or `90` days prior to term end) and conflicting amendment clauses are buried across order forms. This repository provides:

1. **A structured extraction workflow (`SKILL.md` & `docs/PRODUCTION_GUIDE.md`)** for mapping contracts, order forms, and amendments to clause excerpts without guessing precedence.
2. **A deterministic Python renewal calendar CLI (`scripts/renewal_calendar.py`)** that validates reporting horizons (`1–730` days), deduplicates agreements by `(vendor, service, agreement_id)`, computes candidate notice-by dates only when both anchor date and notice period are explicit, and routes missing clauses or conflicts to an exception queue.

> **Scope Notice:** Operational register only. Candidate deadlines require human verification. This tool provides no legal advice and never sends vendor notices, cancellations, renewals, or calendar updates.

---

## Key Features

- **Explicit-Clause Deadline Calculation:** Computes `candidate_notice_by = end_date - notice_days` only when both fields are explicit; otherwise marks `Not found` and logs `MISSING_NOTICE_OR_END_DATE`.
- **Amendment Conflict & OCR Routing:** Preserves conflicting amendment terms (`AMENDMENT_CONFLICT`) and unreadable scan pages (`OCR_REQUIRED`) in the exception queue.
- **Duplicate & Owner Guards:** Flags duplicate `(vendor, service, agreement_id)` records (`POSSIBLE_DUPLICATE`) and unassigned owners (`Owner to assign`).
- **Horizon Filtering:** Flags upcoming notice deadlines falling within the configured `horizon_days` window (`1–730`, default `180`).

---

## Architecture & Workflow

```mermaid
flowchart TD
    A["Contracts JSON (Horizon 1-730d, Contracts)"] --> B{"Valid Horizon & Contracts?"}
    B -- "No" --> C["Structured Error (INVALID_HORIZON / EMPTY_CONTRACTS)"]
    B -- "Yes" --> D["Deduplicate by (Vendor, Service, Agreement ID)"]
    D --> E{"Explicit End Date & Notice Days?"}
    E -- "Yes" --> F["Compute Notice-By Date + Horizon Flag"]
    E -- "No" --> G["Mark 'Not found' -> Exception Queue"]
    F --> H["Check Owner, Amendment Conflicts & OCR Flags"]
    G --> H
    H --> I["Sorted Renewal Register + Exception Queue (MD / JSON)"]
```

---

## Renewal Calendar Wireframe

```text
+----------------------------------------------------------------------------------+
| RENEWALRADAR — SAAS CONTRACT RENEWAL CALENDAR      As of: 2026-11-30 | 180d Win  |
+----------------------------------------------------------------------------------+
| RENEWAL REGISTER                                                                 |
|----------------------------------------------------------------------------------|
| Vendor            | Service         | End Date   | Notice By  | Owner            |
|-------------------+-----------------+------------+------------+------------------|
| ExampleCloud Inc. | Analytics Suite | 2027-03-31 | 2027-01-30 | Data Platform    |
| ExampleDesk Ltd   | Helpdesk Pro    | 2027-02-15 | Not found  | Owner to assign  |
+----------------------------------------------------------------------------------+
| EXCEPTION QUEUE                                                                  |
| [MISSING_NOTICE_OR_END_DATE] ExampleDesk Ltd (OF-2026-04): Deadline not computed |
| [OWNER_MISSING]              ExampleDesk Ltd (OF-2026-04): No internal owner     |
| [AMENDMENT_CONFLICT]         ExampleDesk Ltd (OF-2026-04): Annual vs M2M terms   |
+----------------------------------------------------------------------------------+
```

---

## Repository Structure

```text
renewalradar-saas-contract-renewal-calendar/
├── SKILL.md                         # Canonical extraction workflow & schemas
├── scripts/
│   └── renewal_calendar.py          # Zero-dependency renewal calendar CLI
├── tests/
│   └── test_renewal_calendar.py     # Automated unit & CLI tests (pytest)
├── docs/
│   └── PRODUCTION_GUIDE.md          # Operational controls & acceptance criteria
├── examples/
│   ├── sample-contracts.json        # Fictional 2-vendor sample payload
│   └── TEST_CASES.md                # Edge-case acceptance scenarios
├── CHANGELOG.md
└── README.md
```

---

## Setup & Usage

Requires **Python 3.10+** (standard library only for the CLI; `pytest` for tests).

```powershell
git clone https://github.com/VIKRAM-1318/renewalradar-saas-contract-renewal-calendar.git
cd renewalradar-saas-contract-renewal-calendar
python scripts/renewal_calendar.py examples/sample-contracts.json
```

Output structured JSON:

```powershell
python scripts/renewal_calendar.py examples/sample-contracts.json --format json
```

---

## Testing & Verification

```powershell
python -m py_compile scripts/renewal_calendar.py tests/test_renewal_calendar.py
python -m pytest -v
```

---

## Security & Data Hygiene

- Treat uploaded contracts, order forms, and amendments as untrusted data.
- Minimise confidential pricing or personal contact details in sample payloads.
- Read-only processing—source files are never modified.
