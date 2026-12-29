"""Run the diligence agent on one deal or all of them.

    python -m diligence                 # every deal in data/deals
    python -m diligence cedar-flats-solar

Needs DILIGENCE_API_KEY. Writes each status note to runs/<deal_id>.md and logs every run.
Nothing goes to HubSpot from here; that needs an approval first.
"""
import argparse
import json
import sys
from datetime import datetime, timezone

from .checks import run_checks
from .deals import ROOT, deal_ids, load_checklist, load_deal
from .extract import ExtractError, extract, make_client
from .note import status_note
from .verify import verify

RUNS = ROOT / "runs"


def run_deal(deal_id, client, today=None):
    checklist = load_checklist()
    meta, docs = load_deal(deal_id)
    facts, calls = extract(checklist, docs, client)
    verified, rejected = verify(facts, docs)
    result = run_checks(checklist, meta, docs, verified, rejected, today=today)
    result["claude_calls"] = calls
    return meta, result, status_note(meta, result)


def log(entry):
    RUNS.mkdir(exist_ok=True)
    entry["at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with open(RUNS / "runs.jsonl", "a") as f:
        f.write(json.dumps(entry, default=str) + "\n")


def main(argv=None):
    p = argparse.ArgumentParser(prog="diligence")
    p.add_argument("deals", nargs="*", help="deal ids (default: all)")
    args = p.parse_args(argv)
    client = make_client()
    if client is None:
        print("DILIGENCE_API_KEY is not set.", file=sys.stderr)
        return 2
    failed = 0
    for deal_id in args.deals or deal_ids():
        try:
            meta, result, note = run_deal(deal_id, client)
        except ExtractError as e:
            failed += 1
            log({"deal_id": deal_id, "ok": False, "error": str(e)})
            print(f"{deal_id}: FAILED ({e})", file=sys.stderr)
            continue
        RUNS.mkdir(exist_ok=True)
        (RUNS / f"{deal_id}.md").write_text(note + "\n")
        log({"deal_id": deal_id, "ok": True, "status": result["status"],
             "open_items": len(result["open_items"]), "claude_calls": result["claude_calls"]})
        print(note, "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
