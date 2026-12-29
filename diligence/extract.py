"""One Claude call per deal: pull each checklist fact and the exact sentence it came from.

Claude only reads and quotes. It does no math, compares nothing, and decides nothing;
verify.py and checks.py do all of that in code. At most 2 calls per deal (a second
only if the first reply is unusable), and a reply cut off at max_tokens is a failure.
"""
import json
import os
import re

MODEL = "claude-haiku-5-5"
KEY_VAR = "DILIGENCE_API_KEY"
MAX_TOKENS = 4000
MAX_CALLS = 2

PROMPT = """You are reading the diligence documents for a clean energy tax credit deal.
For each fact requested below, find it in the named document and copy the exact sentence it appears in.

Facts to find (document: facts):
{wanted}

Documents:
{docs}

Reply with JSON only:
{{"facts": [{{"document": "<filename>", "fact": "<fact name>", "value": "<value>", "quote": "<exact sentence copied from that document>"}}]}}

Value formats: money as a plain number (10000000), dates as YYYY-MM-DD, rates as a decimal (0.30), everything else as a few words copied exactly from the quote.
For signed_by, give the signer only if the document is actually signed; if it says draft or not signed, leave the fact out.
If a document is missing or does not contain a fact, leave that fact out. Never guess, infer, calculate, or use outside knowledge."""


class ExtractError(Exception):
    pass


def make_client():
    key = os.environ.get(KEY_VAR)
    if not key:
        return None
    import anthropic
    return anthropic.Anthropic(api_key=key)


def build_prompt(checklist, docs):
    wanted = "\n".join(f"- {i['document']}: {', '.join(i['facts'])}" for i in checklist["items"])
    body = "\n\n".join(f"=== {name} ===\n{text}" for name, text in docs.items())
    return PROMPT.format(wanted=wanted, docs=body)


def call_model(client, prompt):
    resp = client.messages.create(model=MODEL, max_tokens=MAX_TOKENS,
                                  messages=[{"role": "user", "content": prompt}])
    if getattr(resp, "stop_reason", None) == "max_tokens":
        raise ExtractError("reply cut off at max_tokens")
    text = "".join(getattr(b, "text", "") for b in resp.content).strip()
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ExtractError("no JSON in reply")
    try:
        data = json.loads(m.group(0))
    except json.JSONDecodeError as e:
        raise ExtractError(f"bad JSON: {e}") from e
    if not isinstance(data.get("facts"), list):
        raise ExtractError("reply has no facts list")
    return data["facts"]


def extract(checklist, docs, client):
    """Returns (facts, calls_used). Raises ExtractError after MAX_CALLS unusable replies."""
    prompt = build_prompt(checklist, docs)
    last = None
    for n in range(1, MAX_CALLS + 1):
        try:
            return call_model(client, prompt), n
        except ExtractError as e:
            last = e
    raise ExtractError(f"no usable reply after {MAX_CALLS} calls: {last}")
