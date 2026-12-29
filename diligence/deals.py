"""Load the checklist and a deal folder (deal.yaml plus its documents)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CHECKLIST = DATA / "checklist.yaml"
DEALS = DATA / "deals"


def load_checklist(path=CHECKLIST):
    return yaml.safe_load(Path(path).read_text())


def deal_ids(folder=DEALS):
    return sorted(p.name for p in Path(folder).iterdir() if (p / "deal.yaml").exists())


def load_deal(deal_id, folder=DEALS):
    """Returns the deal's metadata and {filename: text} for every document in its folder."""
    d = Path(folder) / deal_id
    meta = yaml.safe_load((d / "deal.yaml").read_text())
    docs = {p.name: p.read_text() for p in sorted(d.glob("*.md"))}
    return meta, docs
