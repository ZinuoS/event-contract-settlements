"""Rebuild the API-derived columns of data/contracts.csv from raw/*.json.

Hand-coded columns (HAND below) are never overwritten: they are carried over
from the existing data/contracts.csv by contract_id. Run scripts/fetch.py first.
"""
import csv, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data/contracts.csv"
COLS = ["contract_id", "venue", "venue_ticker_or_slug", "title", "event_topic", "event_date", "url",
        "rules_url", "settlement_clause_quote", "resolution_source", "resolver",
        "fallback_if_source_unavailable", "revision_handling", "time_zone_or_cutoff_stated",
        "threshold_and_rounding", "status", "settlement_outcome", "settlement_date", "disputed",
        "dispute_note", "source_url", "retrieved_on", "ambiguity_tags", "tag_note", "tagged_by", "row_note"]
HAND = ["event_date", "url", "settlement_clause_quote", "resolution_source", "resolver",
        "fallback_if_source_unavailable", "revision_handling", "time_zone_or_cutoff_stated",
        "threshold_and_rounding", "disputed", "dispute_note", "ambiguity_tags", "tag_note",
        "tagged_by", "row_note"]


def api_fields(sel, raw):
    src = raw["sources"]
    urls = list(src)
    row = {k: sel[k] for k in ("contract_id", "venue", "venue_ticker_or_slug", "event_topic")}
    row["source_url"], row["retrieved_on"] = urls[0], raw["retrieved_on"]
    if sel["venue"] == "kalshi":
        m, series = src[urls[0]]["market"], src[urls[2]]["series"]
        settled = m["status"] == "finalized"
        row.update(title=m["title"], rules_url=series["contract_terms_url"],
                   status="settled" if settled else "open",
                   settlement_outcome=f"{m['result']} (expiration value: {m['expiration_value']})" if settled else "",
                   settlement_date=(m.get("settlement_ts") or "")[:10])  # UTC date
    else:
        m = src[urls[0]]
        settled = bool(m["closed"]) and m.get("umaResolutionStatus") == "resolved"
        yes_price = json.loads(m["outcomePrices"])[0]
        page = f"https://polymarket.com/event/{m['events'][0]['slug']}/{m['slug']}"
        row.update(title=m["question"], rules_url=page, status="settled" if settled else "open",
                   settlement_outcome={"1": "yes", "0": "no"}[yes_price] if settled else "",
                   settlement_date=(m.get("closedTime") or "")[:10] if settled else "")  # UTC date
    return row


if __name__ == "__main__":
    old = {r["contract_id"]: r for r in csv.DictReader(open(OUT))} if OUT.exists() else {}
    rows = []
    for sel in csv.DictReader(open(ROOT / "scripts/selection.csv")):
        raw = json.load(open(ROOT / "raw" / f"{sel['contract_id']}.json"))
        row = api_fields(sel, raw)
        for k in HAND:
            row[k] = old.get(sel["contract_id"], {}).get(k, "")
        rows.append(row)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {OUT.relative_to(ROOT)}")
