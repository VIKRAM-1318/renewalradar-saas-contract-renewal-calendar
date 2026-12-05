# RenewalRadar — sample output

> **This is an illustrative worked example, not real contracts or a real customer result.** Vendor names, dates and numbers are fictional.

## Sample input (fictional)

Three contracts for a fictional company:

- **CRM — Team plan:** "Initial term 12 months from 15 Feb 2026; renews automatically for successive 12-month terms unless notice is given at least 30 days before renewal; annual fee, 5% increase cap."
- **Cloud Storage — Business plan:** "Term ends 1 Apr 2027; either party may decline renewal with 60 days' written notice."
- **Analytics — Pro plan:** "Monthly term from 10 Jan 2027; auto-renews monthly; cancel with 14 days' notice."

No owner is named on the analytics contract, and the CRM amendment mentions a price rise without a figure.

## Renewal register (fictional)

| Contract | Plan | Renewal date | Notice window | Owner | Risk flag |
|---|---|---|---|---|---|
| CRM — Team plan | Team, annual | 2027-02-15 | 30 days (by 2027-01-16) | Ops lead | High — auto-renews, price rise clause |
| Cloud Storage — Business plan | Business, annual | 2027-04-01 | 60 days (by 2027-01-31) | IT manager | Medium — 60-day notice, decision due 2027-01-31 |
| Analytics — Pro plan | Pro, monthly | 2027-01-10 | 14 days (by 2026-12-27) | Not assigned | High — no owner on file, auto-renews |

**Counts:** 3 contracts reviewed, all 3 renewing inside the 180-day horizon. 2 flagged High risk, 1 Medium, 0 Low.

## Notice-by arithmetic

The notice-by date is simple arithmetic from the clause and the anchor date: 15 Feb 2027 minus 30 days is 16 Jan 2027, and 1 Apr 2027 minus 60 days is 31 Jan 2027.

## Exception queue (fictional)

1. **Analytics — Pro plan (first):** no owner on file, 14-day notice window, renews soonest. Assign an owner before the 27 Dec 2026 notice deadline.
2. **CRM — Team plan:** renegotiation decision needed before 16 Jan 2027; price rise figure unconfirmed — the amendment states a rise exists but gives no figure, so it goes to human review. The skill does not guess one.
3. **Cloud Storage — Business plan:** decision due 31 Jan 2027; no exception beyond the standard notice window.
