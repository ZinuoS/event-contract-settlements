# event-contract-settlements

A small, hand-collected dataset of how event contracts on US inflation prints
and Federal Reserve rate decisions say they will settle, and how they did.

**Version 0.1.** 28 contracts, 13 cross-venue pairs, collected on 2026-12-10.
Prices and order-book data are not included.

## The question

When can an event contract's price be relied on as public information?

A price is only informative about an event if the contract pays on that event.
The gap between the two sits in the settlement terms: which source counts, what
happens if it is late or revised, where a threshold falls, and who decides in a
doubtful case. This dataset records those terms contract by contract so the
gap can be examined before any price is read.

## Scope

| | Kalshi | Polymarket | Total |
|---|---|---|---|
| FOMC rate decisions | 6 | 5 | 11 |
| CPI | 6 | 6 | 12 |
| PCE | 2 | 3 | 5 |
| **Total** | **14** | **14** | **28** |

16 contracts are settled and 12 are open. Events run from the September 2025
FOMC meeting to the March 2027 meeting.

Each venue lists several binary markets per event (one per strike or
bracket). v0.1 takes **one market per event per venue**, because the rules text
is shared across an event's markets:

- FOMC: the "no change" outcome on both venues.
- CPI and PCE, settled: the Polymarket bracket that resolved Yes, and the
  Kalshi "above X" strike directly below it.
- CPI and PCE, open: the lower-middle Polymarket bracket, and the Kalshi strike
  directly below it.

## Files

- `data/contracts.csv`: one row per contract.
- `data/pairs.csv`: contracts on the same event across the two venues, with a
  note on whether the payoffs match and whether settled values agree.
- `taxonomy.md`: the proposed ambiguity tags, each with an example row.
- `scripts/selection.csv`: the contracts to collect.
- `scripts/fetch.py`: downloads the public API responses into `raw/`.
- `scripts/build.py`: fills the API-derived columns of `contracts.csv`.
- `scripts/validate.py`: checks sources, dates, tags and allowed values.

To rerun:

    python3 scripts/fetch.py
    python3 scripts/build.py
    python3 scripts/validate.py

Standard library only. `build.py` never overwrites the hand-coded columns.

## Method

Sources, all public and unauthenticated:

- Kalshi market-data API (`api.elections.kalshi.com/trade-api/v2`): market,
  event and series endpoints, and `/historical/markets` for older contracts.
- Kalshi contract-terms PDFs linked from the series endpoint (`rules_url`).
- Polymarket Gamma API (`gamma-api.polymarket.com/markets/slug/...`).
- Polymarket's resolution documentation
  (`docs.polymarket.com/concepts/resolution`), for the `resolver` column only.

Columns come in two kinds.

*API-derived* (written by `build.py`): `venue_ticker_or_slug`, `title`,
`rules_url`, `status`, `settlement_outcome`, `settlement_date`, `source_url`,
`retrieved_on`. Settlement dates are UTC.

*Hand-coded* from the fetched rules text: `event_date`,
`settlement_clause_quote`, `resolution_source`, `resolver`,
`fallback_if_source_unavailable`, `revision_handling`,
`time_zone_or_cutoff_stated`, `threshold_and_rounding`, `disputed`,
`dispute_note`, `ambiguity_tags`, `tag_note`, `tagged_by`, `row_note`.

Conventions:

- An empty cell means the value was not found; `row_note` says why. Nothing is
  filled in from memory.
- `not stated` means the rules were read and are silent.
- `event_date` is the scheduled decision or release date given in the rules.
- `settlement_clause_quote` is the operative clause only. Read the full rules
  at `rules_url`.
- `tagged_by` is `proposed, not reviewed` until the author has reviewed the
  row, then `ZS`.

## Known limits

- **Small and hand-collected.** 28 contracts chosen by the rule above, not
  sampled. Nothing here supports a frequency claim.
- **Tags are proposals.** No tag has been reviewed yet.
- **One market per event.** Other strikes in the same event are not rows.
- **Kalshi page URLs are empty.** `kalshi.com` returned HTTP 429 during
  collection and was not retried. Kalshi rows are sourced from the API.
- **Contract terms are today's versions.** The Kalshi PDFs were read on
  2026-12-10 and may differ from the terms in force when the 2025 contracts
  traded. The Kalshi Rulebook (Rules 6.3, 7.1, 7.2), which the terms cite, was
  not read.
- **Disputes are thinly observed.** Kalshi's public API has no dispute field,
  so every Kalshi row is `unknown`. Polymarket's value is read from one API
  field whose meaning is not fully documented; see `dispute_note`.
- **Polymarket's resolver is coded from venue documentation**, not checked per
  market. Two rows carry a different resolver address and are left empty.
- **The October 2025 CPI pairs settled on different figures across venues.**
  The dataset records this and does not establish why.
- **Paired payoffs differ** for CPI and PCE (threshold versus bracket). A pair
  is the same event, not the same contract.
- **`raw/` is not committed.** It holds full rules text and incidental price
  fields. `fetch.py` recreates it, but the APIs are live and open contracts
  will change.

## How to cite

Shi, Zinuo (2026). *event-contract-settlements*, version 0.1.
https://github.com/ZinuoS/event-contract-settlements

## Licence

Data (`data/`, `taxonomy.md`): CC BY 4.0. Code (`scripts/`): MIT. See
`LICENSE`. Quoted settlement clauses belong to the venues and are reproduced
in short form for research and comment.
