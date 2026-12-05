# RenewalRadar — SaaS Contract Renewal & Expiry Tracker

> **One-line description:** Extract SaaS contract expiry dates, auto-renewal clauses, notice windows, billing terms and price changes into a source-linked renewal register with an exception queue.

## The problem

Nobody owns the renewal dates. A startup pays for 40 vendor tools, the CRM auto-renews with a price rise, the analytics plan renews monthly with 14 days' notice, and the first anyone hears about it is the invoice. Renewal dates live inside PDFs nobody re-reads, and the notice window closes before the decision is made.

RenewalRadar turns supplied contracts, order forms and amendments into one renewal register sorted by deadline — every date traced to the exact clause it came from, with an exception queue for the contracts that need a human decision.

This is operations support, not legal advice. It never sends a vendor notice, cancels, renews, or pays anything.

## Who it is for

- **Operations managers** who have just discovered the company is paying for dozens of vendor tools with no renewal owner.
- **Procurement and finance teams** managing SaaS vendors, renewals and price changes.
- **Vendor managers and founders** responsible for SaaS subscriptions.

## What you get

Using the RenewalRadar skill on Agensi, you get a renewal operations register for the contracts you supply:

| Deliverable | Format |
|---|---|
| Renewal register — vendor, service, term dates, renewal type, notice period, candidate notice-by date, billing, price change, owner, confidence | CSV-ready table |
| Exception queue — missing owners, ambiguous clauses, conflicting amendments, unreadable scans | Markdown report |
| Clause excerpts with page/section references for every extracted date | Markdown |
| Candidate notice dates, calculated only when the clause and anchor date are explicit | Markdown |

The skill reads only the contracts you attach. A missing contract means a missing renewal date, not a clean calendar. Ambiguous dates go to human verification instead of being calculated.

## Worked example

> **Example only** — the output below is an illustrative worked example, not real contracts or a real customer result.

A renewal register built from three fictional contracts for a fictional company, all 3 renewing inside the 180-day horizon:

| Contract (fictional) | Renewal date | Notice window | Owner | Risk flag |
|---|---|---|---|---|
| CRM — Team plan | 2027-02-15 | 30 days (by 2027-01-16) | Ops lead | High — auto-renews, price rise clause |
| Cloud Storage — Business plan | 2027-04-01 | 60 days (by 2027-01-31) | IT manager | Medium — 60-day notice, decision due 2027-01-31 |
| Analytics — Pro plan | 2027-01-10 | 14 days (by 2026-12-27) | Not assigned | High — no owner on file, auto-renews |

**Counts:** 3 contracts reviewed, 2 flagged High risk, 1 Medium, 0 Low.

**Exception queue:** the analytics contract first (no owner, 14-day window, renews soonest), then the CRM contract (renegotiation decision needed before 16 Jan 2027, price rise figure unconfirmed — the amendment states a rise exists but gives no figure, so the skill does not guess one). The full worked example is in [`examples/sample-output.md`](examples/sample-output.md).

## How to use it

Get the skill on Agensi — **$9**:

👉 **https://agensi.io/skills/renewalradar-saas-contract-renewal-calendar**

1. Open the skill link above and add it to your Agensi agent.
2. Gather the contracts, order forms, and amendments as readable PDFs, DOCX files, or extracted text (scan-based PDFs need OCR first).
3. Attach them and state the review horizon in days (default 180) and, if you have one, an owner map of vendor to person.
4. The agent builds the renewal register sorted by renewal date, with the exception queue on top.
5. Assign an owner to every exception, confirm the ambiguous dates with the contract owner, and diarise the notice-by dates — the skill never contacts a vendor for you.

## Project structure

```text
.
├── README.md
├── LICENSE
├── .gitignore
├── SKILL.md
├── CHANGELOG.md
└── examples/
    └── sample-output.md   # Worked example register (illustrative only)
```

## Links

- GitHub: https://github.com/VIKRAM-1318
- LinkedIn: https://www.linkedin.com/in/vikram1318
- Agensi creator page: https://www.agensi.io/creators/agensi-io-creators-vikram-r
- Agensi skill: https://agensi.io/skills/renewalradar-saas-contract-renewal-calendar

## License

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 Vikram R.
