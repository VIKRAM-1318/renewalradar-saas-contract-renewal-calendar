"""Deterministic SaaS contract renewal calendar & exception queue builder (stdlib only).

Validates reporting horizon (1-730 days), deduplicates contracts by
(vendor, service, agreement_id), computes candidate notice-by dates only when
both end_date and notice_days are explicit, and routes missing clauses,
amendment conflicts, and unreadable pages to an exception queue.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any


class RenewalInputError(ValueError):
    """Raised when input contracts or horizon_days fail validation."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def _parse_iso_date(value: Any) -> date | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        return None


def build_renewal_calendar(payload: dict[str, Any]) -> dict[str, Any]:
    """Process contract metadata into a renewal register and exception queue."""
    horizon_days = payload.get("horizon_days", 180)
    if not isinstance(horizon_days, int) or isinstance(horizon_days, bool) or not (1 <= horizon_days <= 730):
        raise RenewalInputError("INVALID_HORIZON", "horizon_days must be an integer between 1 and 730.")

    as_of_raw = payload.get("as_of_date")
    as_of = _parse_iso_date(as_of_raw) if as_of_raw is not None else date.today()
    if as_of is None:
        raise RenewalInputError("INVALID_DATE", f"Invalid as_of_date: {as_of_raw!r}. Expected YYYY-MM-DD.")

    contracts = payload.get("contracts")
    if not isinstance(contracts, list) or not contracts:
        raise RenewalInputError("EMPTY_CONTRACTS", "contracts must be a non-empty list.")

    register: list[dict[str, Any]] = []
    exceptions: list[dict[str, Any]] = []
    seen_keys: set[tuple[str, str, str]] = set()

    for idx, item in enumerate(contracts, 1):
        if not isinstance(item, dict):
            raise RenewalInputError("INVALID_CONTRACT", f"Contract #{idx} must be an object.")

        vendor = str(item.get("vendor") or "").strip()
        service = str(item.get("service") or "").strip()
        agreement_id = str(item.get("agreement_id") or f"AGR-{idx:03d}").strip()
        if not vendor or not service:
            raise RenewalInputError("INVALID_CONTRACT", f"Contract #{idx} requires non-empty vendor and service.")

        dedup_key = (vendor.lower(), service.lower(), agreement_id.lower())
        if dedup_key in seen_keys:
            exceptions.append(
                {
                    "vendor": vendor,
                    "service": service,
                    "agreement_id": agreement_id,
                    "issue": "POSSIBLE_DUPLICATE",
                    "detail": "Duplicate (vendor, service, agreement_id) entry; review before deduplicating.",
                }
            )
            continue
        seen_keys.add(dedup_key)

        owner = str(item.get("owner") or "Owner to assign").strip()
        end_dt = _parse_iso_date(item.get("end_date"))
        notice_days = item.get("notice_days")

        if end_dt is not None and isinstance(notice_days, int) and not isinstance(notice_days, bool) and notice_days >= 0:
            notice_by_dt = end_dt - timedelta(days=notice_days)
            notice_by_str = notice_by_dt.isoformat()
            days_until_notice = (notice_by_dt - as_of).days
            within_horizon = 0 <= days_until_notice <= horizon_days
            review_status = "HUMAN_VERIFICATION_REQUIRED"
        else:
            notice_by_str = "Not found"
            days_until_notice = None
            within_horizon = False
            review_status = "INCOMPLETE_CLAUSE"
            exceptions.append(
                {
                    "vendor": vendor,
                    "service": service,
                    "agreement_id": agreement_id,
                    "issue": "MISSING_NOTICE_OR_END_DATE",
                    "detail": "End date or notice period absent; deadline not calculated.",
                }
            )

        if owner == "Owner to assign":
            exceptions.append(
                {
                    "vendor": vendor,
                    "service": service,
                    "agreement_id": agreement_id,
                    "issue": "OWNER_MISSING",
                    "detail": "No internal owner mapped.",
                }
            )

        if item.get("amendment_conflict"):
            exceptions.append(
                {
                    "vendor": vendor,
                    "service": service,
                    "agreement_id": agreement_id,
                    "issue": "AMENDMENT_CONFLICT",
                    "detail": str(item.get("conflict_detail") or "Conflicting renewal/price terms in amendment."),
                }
            )

        unreadable = item.get("unreadable_pages")
        if isinstance(unreadable, list) and unreadable:
            exceptions.append(
                {
                    "vendor": vendor,
                    "service": service,
                    "agreement_id": agreement_id,
                    "issue": "OCR_REQUIRED",
                    "detail": f"Unreadable scan pages: {unreadable}",
                }
            )

        register.append(
            {
                "vendor": vendor,
                "service": service,
                "agreement_id": agreement_id,
                "end_date": end_dt.isoformat() if end_dt else "Not found",
                "notice_days": notice_days if isinstance(notice_days, int) else "Not found",
                "candidate_notice_by": notice_by_str,
                "days_until_notice": days_until_notice,
                "within_horizon": within_horizon,
                "renewal_type": str(item.get("renewal_type") or "Not found").strip(),
                "price_change": str(item.get("price_change") or "Not found").strip(),
                "owner": owner,
                "review_status": review_status,
            }
        )

    register.sort(key=lambda r: (r["candidate_notice_by"] == "Not found", r["candidate_notice_by"], r["vendor"]))

    return {
        "ok": True,
        "as_of_date": as_of.isoformat(),
        "horizon_days": horizon_days,
        "register": register,
        "exceptions": exceptions,
        "disclaimer": (
            "Operational renewal register only. Candidate deadlines require human verification. "
            "No legal advice, vendor notices, cancellations, or calendar updates were performed."
        ),
    }


def format_markdown(report: dict[str, Any]) -> str:
    """Render renewal register and exception queue as Markdown."""
    lines = [
        f"# SaaS Contract Renewal Calendar (As of {report['as_of_date']}, Horizon: {report['horizon_days']}d)",
        "",
        "| Vendor | Service | End Date | Notice By | Within Horizon | Owner | Status |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in report["register"]:
        lines.append(
            f"| {row['vendor']} | {row['service']} | {row['end_date']} | "
            f"{row['candidate_notice_by']} | {row['within_horizon']} | {row['owner']} | {row['review_status']} |"
        )
    if report["exceptions"]:
        lines.extend(["", "## Exception Queue", ""])
        for exc in report["exceptions"]:
            lines.append(
                f"- **[{exc['issue']}] {exc['vendor']} — {exc['service']} ({exc['agreement_id']}):** {exc['detail']}"
            )
    lines.extend(["", f"> {report['disclaimer']}"])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for RenewalRadar."""
    parser = argparse.ArgumentParser(description="Build a SaaS contract renewal calendar and exception queue.")
    parser.add_argument("input_file", type=Path, help="Path to JSON contracts payload.")
    parser.add_argument("--format", choices=("json", "markdown"), default="markdown", help="Output format.")
    args = parser.parse_args(argv)

    try:
        payload = json.loads(args.input_file.read_text(encoding="utf-8"))
        report = build_renewal_calendar(payload)
    except FileNotFoundError:
        print(f"ERROR [INPUT_NOT_FOUND]: File not found: {args.input_file}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"ERROR [INVALID_JSON]: {exc}", file=sys.stderr)
        return 2
    except RenewalInputError as exc:
        print(json.dumps({"ok": False, "code": exc.code, "message": exc.message}), file=sys.stderr)
        return 1

    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print(format_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
