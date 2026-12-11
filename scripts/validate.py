"""Check data/contracts.csv and data/pairs.csv. Exit 1 on any problem."""
import csv, datetime, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
tags = set(re.findall(r"^## ([A-Z_]+)$", (ROOT / "taxonomy.md").read_text(), re.M))
rows = list(csv.DictReader(open(ROOT / "data/contracts.csv")))
ENUMS = {"venue": {"kalshi", "polymarket"}, "event_topic": {"cpi", "pce", "fomc"},
         "status": {"open", "settled"}, "disputed": {"y", "n", "unknown"},
         "time_zone_or_cutoff_stated": {"y", "n"},
         "resolver": {"exchange", "named committee", "token-holder vote", "other", ""}}
errs = []
ids = [r["contract_id"] for r in rows]
if len(ids) != len(set(ids)):
    errs.append("duplicate contract_id")
for r in rows:
    cid = r["contract_id"]
    if not r["source_url"].startswith("https://"):
        errs.append(f"{cid}: missing source_url")
    try:
        datetime.date.fromisoformat(r["retrieved_on"])
    except ValueError:
        errs.append(f"{cid}: bad retrieved_on {r['retrieved_on']!r}")
    for t in filter(None, r["ambiguity_tags"].split(";")):
        if t not in tags:
            errs.append(f"{cid}: tag {t} not in taxonomy.md")
    for col, ok in ENUMS.items():
        if r[col] not in ok:
            errs.append(f"{cid}: {col}={r[col]!r} not allowed")
    if r["status"] == "settled" and not (r["settlement_outcome"] and r["settlement_date"]):
        errs.append(f"{cid}: settled without outcome or date")
for p in csv.DictReader(open(ROOT / "data/pairs.csv")):
    for col in ("kalshi_contract_id", "polymarket_contract_id"):
        if p[col] not in ids:
            errs.append(f"pair {p['pair_id']}: unknown {col} {p[col]}")
print(f"{len(rows)} contracts, {len(tags)} taxonomy tags, {len(errs)} problems")
print("\n".join(errs))
sys.exit(bool(errs))
