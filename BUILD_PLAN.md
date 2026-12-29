# Diligence Agent: build plan

Source of truth for scope. If something isn't covered here, ask before building it.

## What it is

An agent that helps a deal team get clean energy tax credit transfers through diligence faster. It follows the order in `docs/deal-map.md`: map the work, fix the slowest step, measure the result.

## What it does

1. **Reads a deal folder.** Each fictional deal has a folder of short documents: term sheet, IRS registration confirmation, cost audit letter, wage and apprenticeship summary, bonus credit support, foreign-entity certification, insurance quote.
2. **Pulls the key facts with quotes.** For each checklist item, Claude returns the fact and the exact sentence it came from. Code checks the quote appears word for word in that document. No quote, no fact: the item goes to "needs a person."
3. **Checks the checklist in code.** Missing documents, expired dates, a placed-in-service date that doesn't match across documents, a credit amount that doesn't match the term sheet. Days to target close and what's blocking it are computed in Python.
4. **Drafts a status note and follow-up asks.** Written for the deal team, listing open items by owner.
5. **Writes to HubSpot only after approval.** Approved notes and tasks go onto the HubSpot deal record. The approval check is in code: a write without an approval record is refused.
6. **Measures time in each stage.** A Monday digest of stuck deals (no activity in X days) and average days per stage, so the team can see whether diligence is speeding up.

## Sample data

Three fictional deals, fictional sellers and buyers:

- **Clean deal:** every document present and consistent. Should come out "ready for risk cover."
- **Missing documents:** no wage and apprenticeship records, cost audit not signed. Should produce clear asks.
- **Date problem:** placed-in-service date differs between two documents. Should be flagged, not resolved by the model.

## Rules

- All companies, people and deals are fictional. No real company's data.
- Every fact shown to a person quotes its source word for word, checked in code. Never loosen this to make output look fuller.
- Dates, counts and "overdue" are computed in code, never by the model.
- Nothing is written to HubSpot without a person approving it, enforced in code.
- At most 2 Claude calls per deal. A reply cut off at max_tokens counts as a failure.
- Every run is logged (what happened, what failed).
- Public repo: never mention job searching, applications, resumes, or any specific company the build was aimed at. Never commit secrets (HubSpot key and Anthropic key live in a local .env or GitHub Actions secrets).
- Not tax or legal advice; the README says so.

## Stack

- Python, with sample deals stored as files in the repo
- Claude API for extraction (2 calls per deal max)
- HubSpot free CRM via its API (deals, notes, tasks)
- GitHub Actions for a "run on sample deals" button, matching the other builds

## Known limit

HubSpot doesn't let you backdate a deal's stage history, so time-per-stage for the sample deals comes from a seeded event log in the repo. On a real HubSpot account, the same code reads stage history from HubSpot.

## Sessions (about 7 hours)

| Day | Work |
|---|---|
| Dec 29–30 | Checklist file, 3 fictional deal folders, extraction + quote check, code checks |
| Dec 31–Jan 1 | Status note, approval step, HubSpot write, stuck-deals digest and time per stage |
| Jan 2 | Tests, README with the deal map, 60-second Loom, weekly post |
