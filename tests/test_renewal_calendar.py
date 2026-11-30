"""Unit tests for scripts/renewal_calendar.py."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from renewal_calendar import RenewalInputError, build_renewal_calendar, main  # noqa: E402


def test_sample_contracts_register_and_exceptions() -> None:
    payload = json.loads((ROOT / "examples" / "sample-contracts.json").read_text(encoding="utf-8"))
    report = build_renewal_calendar(payload)

    assert len(report["register"]) == 2
    first = report["register"][0]
    assert first["vendor"] == "ExampleCloud Inc."
    assert first["candidate_notice_by"] == "2027-01-30"
    assert first["within_horizon"] is True

    issues = {e["issue"] for e in report["exceptions"]}
    assert {"MISSING_NOTICE_OR_END_DATE", "OWNER_MISSING", "AMENDMENT_CONFLICT"} <= issues


def test_invalid_horizon_rejected() -> None:
    with pytest.raises(RenewalInputError) as exc_info:
        build_renewal_calendar({"horizon_days": 900, "contracts": [{"vendor": "A", "service": "B"}]})
    assert exc_info.value.code == "INVALID_HORIZON"


def test_duplicate_contract_flagged_without_crashing() -> None:
    payload = {
        "as_of_date": "2026-11-30",
        "contracts": [
            {"vendor": "Acme", "service": "CRM", "agreement_id": "A-1", "end_date": "2027-03-01", "notice_days": 30},
            {"vendor": "Acme", "service": "CRM", "agreement_id": "A-1", "end_date": "2027-03-01", "notice_days": 30},
        ],
    }
    report = build_renewal_calendar(payload)
    assert len(report["register"]) == 1
    assert any(e["issue"] == "POSSIBLE_DUPLICATE" for e in report["exceptions"])


def test_cli_json_and_missing_file() -> None:
    assert main([str(ROOT / "examples" / "sample-contracts.json"), "--format", "json"]) == 0
    assert main([str(ROOT / "examples" / "missing.json")]) == 2
