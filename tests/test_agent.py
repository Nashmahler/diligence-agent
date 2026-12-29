"""Tests run without an API key: a fake client returns canned replies."""
import json
from datetime import date

import pytest

from diligence.checks import run_checks
from diligence.deals import load_checklist, load_deal
from diligence.extract import MAX_CALLS, ExtractError, extract
from diligence.verify import verify

TODAY = date(2026, 12, 29)


def F(doc, fact, value, quote):
    return {"document": doc, "fact": fact, "value": value, "quote": quote}


# What a correct extraction of each sample deal looks like.
GOOD = {
    "cedar-flats-solar": [
        F("term_sheet.md", "credit_amount", "10000000", "Credit amount to be transferred: $10,000,000."),
        F("term_sheet.md", "price_per_dollar", "0.93", "Purchase price: $0.93 per $1.00 of credit, for a total purchase price of $9,300,000."),
        F("term_sheet.md", "target_close_date", "2027-02-15", "Target close date: February 15, 2027."),
        F("term_sheet.md", "unrelated_parties", "not related parties", "The Seller and the Buyer are not related parties and will comply with the Section 6418 regulations, including recapture notification requirements."),
        F("irs_registration.md", "registration_number", "6418-CF-24071-SOL", "Registration number: 6418-CF-24071-SOL"),
        F("irs_registration.md", "credit_type", "Section 48E", "Credit type: Clean electricity investment credit (Section 48E), elected for transfer under Section 6418."),
        F("placed_in_service.md", "placed_in_service_date", "2026-10-14", "The facility was placed in service on October 14, 2026."),
        F("cost_audit.md", "eligible_basis", "25000000", "Eligible basis: $25,000,000."),
        F("cost_audit.md", "credit_rate", "0.40", "Credit rate applied: 40% (30% base rate with prevailing wage and apprenticeship, plus a 10% energy community bonus)."),
        F("cost_audit.md", "credit_amount", "10000000", "Resulting credit amount: $10,000,000."),
        F("cost_audit.md", "placed_in_service_date", "2026-10-14", "The facility was placed in service on October 14, 2026."),
        F("cost_audit.md", "signed_by", "Whitmore & Lane CPAs", "Signed by: Whitmore & Lane CPAs, December 8, 2026"),
        F("pwa_summary.md", "pwa_status", "paid prevailing wages", "Compliance status: All laborers and mechanics were paid prevailing wages, and apprenticeship labor-hour requirements were met."),
        F("bonus_support.md", "bonus_type", "Energy community bonus", "Bonus claimed: Energy community bonus (10 percentage points)."),
        F("feoc_certification.md", "feoc_status", "not a specified foreign entity", "The Seller certifies that it is not a specified foreign entity or a foreign-influenced entity, and that the facility does not rely on material assistance from a prohibited foreign entity beyond the limits allowed by law."),
        F("insurance_quote.md", "coverage_amount", "10000000", "Coverage amount: $10,000,000, covering loss of credit from recapture or an IRS challenge."),
    ],
}


class Resp:
    def __init__(self, text, stop="end_turn"):
        self.content = [type("B", (), {"text": text})()]
        self.stop_reason = stop


class FakeClient:
    def __init__(self, *replies):
        self.replies = list(replies)
        self.calls = 0
        self.messages = self

    def create(self, **kw):
        self.calls += 1
        return self.replies.pop(0)


def run(deal_id, facts):
    checklist = load_checklist()
    meta, docs = load_deal(deal_id)
    verified, rejected = verify(facts, docs)
    return run_checks(checklist, meta, docs, verified, rejected, today=TODAY)


def test_clean_deal_is_ready():
    r = run("cedar-flats-solar", GOOD["cedar-flats-solar"])
    assert r["status"] == "Ready for risk cover", r["open_items"]
    assert r["days_to_close"] == 48
    assert not r["unverified_facts"]


def test_made_up_quote_is_rejected_and_blocks_the_item():
    facts = [f for f in GOOD["cedar-flats-solar"] if f["fact"] != "registration_number"]
    facts.append(F("irs_registration.md", "registration_number", "6418-CF-99999-SOL", "Registration number: 6418-CF-99999-SOL"))
    r = run("cedar-flats-solar", facts)
    bad = [f for f in r["unverified_facts"] if f["fact"] == "registration_number"]
    assert bad[0]["reason"] == "quote is not word for word in the document"
    assert any("registration_number" in o["problem"] for o in r["open_items"])


def test_value_must_appear_in_its_quote():
    facts = [f for f in GOOD["cedar-flats-solar"] if not (f["document"] == "term_sheet.md" and f["fact"] == "credit_amount")]
    facts.append(F("term_sheet.md", "credit_amount", "12000000", "Credit amount to be transferred: $10,000,000."))
    r = run("cedar-flats-solar", facts)
    bad = [f for f in r["unverified_facts"] if f["fact"] == "credit_amount"]
    assert bad[0]["reason"] == "value does not appear in the quote"


def test_missing_and_draft_documents_block_the_storage_deal():
    r = run("granite-point-storage", [])
    problems = " | ".join(o["problem"] for o in r["open_items"])
    assert "pwa_summary.md has not been received" in problems
    assert "cost audit is a draft and not signed" in problems
    assert all(o["owner"] == "Seller" for o in r["open_items"] if "received" in o["problem"] or "draft" in o["problem"])


def test_bonus_document_not_required_when_no_bonus_claimed():
    r = run("granite-point-storage", [])
    assert not any("bonus_support.md" in o["problem"] for o in r["open_items"])


def test_placed_in_service_dates_that_disagree_are_flagged():
    facts = [
        F("placed_in_service.md", "placed_in_service_date", "2026-11-18", "The facility was placed in service on November 18, 2026."),
        F("cost_audit.md", "placed_in_service_date", "2026-12-02", "The facility was placed in service on December 2, 2026."),
    ]
    r = run("sawtooth-ridge-wind", facts)
    flag = [o for o in r["open_items"] if o["item"].startswith("Placed-in-service date matches")]
    assert flag and "November 18, 2026" in flag[0]["problem"] and "December 2, 2026" in flag[0]["problem"]
    assert len(flag[0]["quotes"]) == 2


def test_credit_math_is_checked_in_code():
    facts = [f for f in GOOD["cedar-flats-solar"] if f["fact"] != "credit_rate"]
    facts.append(F("cost_audit.md", "credit_rate", "0.30", "Credit rate applied: 40% (30% base rate with prevailing wage and apprenticeship, plus a 10% energy community bonus)."))
    r = run("cedar-flats-solar", facts)
    assert any(o["item"].startswith("Credit amount equals") for o in r["open_items"])


def test_extract_uses_one_call_when_reply_is_good():
    client = FakeClient(Resp(json.dumps({"facts": GOOD["cedar-flats-solar"]})))
    facts, calls = extract(load_checklist(), load_deal("cedar-flats-solar")[1], client)
    assert calls == 1 and len(facts) == len(GOOD["cedar-flats-solar"])


def test_cut_off_reply_counts_as_failure_and_calls_are_capped():
    client = FakeClient(*[Resp('{"facts": [', stop="max_tokens") for _ in range(MAX_CALLS + 1)])
    with pytest.raises(ExtractError):
        extract(load_checklist(), load_deal("cedar-flats-solar")[1], client)
    assert client.calls == MAX_CALLS


def test_nothing_from_a_draft_cost_audit_counts_as_cleared():
    facts = [
        F("term_sheet.md", "credit_amount", "5400000", "Credit amount to be transferred: $5,400,000."),
        F("cost_audit.md", "credit_amount", "5400000", "Resulting credit amount: $5,400,000."),
        F("cost_audit.md", "eligible_basis", "18000000", "Eligible basis: $18,000,000."),
        F("cost_audit.md", "credit_rate", "0.30", "Credit rate applied: 30% (base rate with prevailing wage and apprenticeship)."),
    ]
    r = run("granite-point-storage", facts)
    assert not any("cost audit" in p.lower() or "Credit amount" in p for p in r["passed"])
    assert len(r["waiting"]) == 3 and all("cost_audit.md" in w for w in r["waiting"])
