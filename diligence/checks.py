"""Every diligence decision, made in code from verified facts only.

Missing documents, drafts, cross-document mismatches, the credit math, and days to
close are all worked out here. The model never decides whether a deal is ready.
"""
import re
from datetime import date

DRAFT_RE = re.compile(r"\bdraft\b|\bnot signed\b|\bunsigned\b", re.I)


def _facts_by(verified):
    out = {}
    for f in verified:
        out.setdefault((f["document"], f["fact"]), f)
    return out


def run_checks(checklist, meta, docs, verified, rejected=(), today=None):
    today = today or date.today()
    by = _facts_by(verified)
    open_items, passed, waiting = [], [], []
    blocked_docs = set()  # missing or draft: nothing from them counts as cleared

    def add(item, problem, owner, quotes=()):
        open_items.append({"item": item, "problem": problem, "owner": owner, "quotes": list(quotes)})

    for item in checklist["items"]:
        doc = item["document"]
        if item.get("required_if") and not meta.get(item["required_if"]):
            continue
        if doc not in docs:
            add(item["name"], f"{doc} has not been received", "Seller")
            blocked_docs.add(doc)
            continue
        if doc == "cost_audit.md" and DRAFT_RE.search(docs[doc]):
            add(item["name"], "cost audit is a draft and not signed", "Seller")
            blocked_docs.add(doc)
            continue
        missing = [f for f in item["facts"] if (doc, f) not in by]
        if missing:
            add(item["name"], f"couldn't verify {', '.join(missing)} from {doc}", "Deal team")
        else:
            passed.append(item["name"])

    for c in checklist.get("consistency_checks", []):
        needs = set(c.get("documents", ["cost_audit.md"]))
        if needs & blocked_docs:
            waiting.append(f"{c['name']} (waiting on {', '.join(sorted(needs & blocked_docs))})")
            continue
        if "formula" in c:
            basis = by.get(("cost_audit.md", "eligible_basis"))
            rate = by.get(("cost_audit.md", "credit_rate"))
            amount = by.get(("cost_audit.md", "credit_amount"))
            if basis and rate and amount:
                r = rate["value"] / 100 if rate["value"] > 1 else rate["value"]
                if abs(basis["value"] * r - amount["value"]) > 1:
                    add(c["name"], f"${basis['value']:,} x {r:.0%} is ${basis['value'] * r:,.0f}, "
                        f"but the cost audit says ${amount['value']:,}", "Deal team",
                        [basis, rate, amount])
                else:
                    passed.append(c["name"])
            continue
        found = [by[(d, c["fact"])] for d in c["documents"] if (d, c["fact"]) in by]
        if len(found) < len(c["documents"]):
            continue  # a missing or unverified fact is already an open item above
        values = {f["value"] for f in found}
        if len(values) > 1:
            shown = " vs ".join(f"{_fmt(f['value'])} ({f['document']})" for f in found)
            add(c["name"], f"documents disagree: {shown}", "Deal team", found)
        else:
            passed.append(c["name"])

    target = meta.get("target_close")
    days_to_close = (target - today).days if isinstance(target, date) else None
    return {
        "deal_id": meta["deal_id"],
        "status": "Ready for risk cover" if not open_items else f"Blocked: {len(open_items)} open item(s)",
        "open_items": open_items,
        "passed": passed,
        "waiting": waiting,
        "unverified_facts": list(rejected),
        "days_to_close": days_to_close,
        "today": today.isoformat(),
    }


def _fmt(v):
    if isinstance(v, date):
        return v.strftime("%B %-d, %Y")
    if isinstance(v, int):
        return f"${v:,}"
    return str(v)
