"""Fetch raw public API responses for every contract in scripts/selection.csv.

Writes raw/<contract_id>.json = {"retrieved_on", "sources": {url: response}}.
Public market-data endpoints only; no auth. Any non-200 aborts the run.
"""
import csv, datetime, json, pathlib, time, urllib.error, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
GAMMA = "https://gamma-api.polymarket.com"


def get(url, ok404=False):
    req = urllib.request.Request(url, headers={"User-Agent": "event-contract-settlements/0.1", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if ok404 and e.code == 404:
            return None
        raise SystemExit(f"STOP: {url} returned HTTP {e.code}. Not working around it.")
    finally:
        time.sleep(0.3)


def kalshi(ticker):
    src = {}
    url = f"{KALSHI}/markets/{ticker}"
    m = get(url, ok404=True)
    if m is None:  # older settled markets live behind the public historical endpoint
        url = f"{KALSHI}/historical/markets/{ticker}"
        m = get(url)
    src[url] = m
    ev = m["market"]["event_ticker"]
    for u in (f"{KALSHI}/events/{ev}", f"{KALSHI}/series/{get(f'{KALSHI}/events/{ev}')['event']['series_ticker']}"):
        src[u] = get(u)
    return src


def polymarket(slug):
    url = f"{GAMMA}/markets/slug/{urllib.parse.quote(slug)}"  # works for open and closed markets
    return {url: get(url)}


if __name__ == "__main__":
    today = datetime.date.today().isoformat()
    (ROOT / "raw").mkdir(exist_ok=True)
    for row in csv.DictReader(open(ROOT / "scripts/selection.csv")):
        fn = kalshi if row["venue"] == "kalshi" else polymarket
        out = {"retrieved_on": today, "sources": fn(row["venue_ticker_or_slug"])}
        (ROOT / "raw" / f"{row['contract_id']}.json").write_text(json.dumps(out, indent=1))
        print("ok", row["contract_id"])
