"""Check every extracted fact in code before anyone sees it.

A fact is kept only if:
  1. its quote appears word for word in the document it names, and
  2. its value actually appears in that quote ($10,000,000 for 10000000,
     "October 14, 2026" for 2026-10-14, "40%" for 0.40).
Anything else is rejected with a reason and goes to a person. Never loosened.
"""
import re
from datetime import date

FACT_TYPES = {
    "credit_amount": "money", "eligible_basis": "money", "coverage_amount": "money",
    "price_per_dollar": "number", "credit_rate": "rate",
    "placed_in_service_date": "date", "target_close_date": "date",
}
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def norm(s):
    return re.sub(r"\s+", " ", str(s).replace("’", "'")).strip().lower()


def quote_ok(quote, doc_text):
    q = norm(quote).strip(" .\"")
    return len(q) >= 8 and q in norm(doc_text)


def numbers(text):
    return {n.replace(",", "").rstrip(".") for n in re.findall(r"\d[\d,]*(?:\.\d+)?", text)}


def parse_value(fact, value):
    """Turn Claude's value into a Python value by fact type. Raises ValueError if it can't."""
    kind = FACT_TYPES.get(fact, "text")
    v = str(value).strip()
    if kind == "money":
        return int(float(v.replace("$", "").replace(",", "")))
    if kind in ("number", "rate"):
        return float(v.replace("$", "").replace("%", ""))
    if kind == "date":
        return date.fromisoformat(v)
    return v


def value_in_quote(fact, value, quote):
    kind = FACT_TYPES.get(fact, "text")
    if kind == "money":
        return str(value) in numbers(quote)
    if kind == "number":
        return any(abs(float(n) - value) < 1e-9 for n in numbers(quote))
    if kind == "rate":
        pct = value * 100 if value <= 1 else value
        return any(abs(float(n) - pct) < 1e-9 for n in numbers(quote))
    if kind == "date":
        written = f"{MONTHS[value.month - 1]} {value.day}, {value.year}"
        return norm(written) in norm(quote) or value.isoformat() in quote
    return norm(value) in norm(quote)


def verify(facts, docs):
    """Split Claude's facts into (verified, rejected). Verified values are parsed Python values."""
    verified, rejected = [], []
    for f in facts:
        doc, fact, quote = f.get("document"), f.get("fact"), f.get("quote") or ""
        reason = None
        if doc not in docs:
            reason = "cites a document that isn't in the deal folder"
        elif not quote_ok(quote, docs[doc]):
            reason = "quote is not word for word in the document"
        else:
            try:
                value = parse_value(fact, f.get("value"))
            except (ValueError, TypeError):
                reason = "value is not in the expected format"
            else:
                if not value_in_quote(fact, value, quote):
                    reason = "value does not appear in the quote"
        if reason:
            rejected.append({**f, "reason": reason})
        else:
            verified.append({"document": doc, "fact": fact, "value": value, "quote": quote.strip()})
    return verified, rejected
