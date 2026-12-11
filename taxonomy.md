# Ambiguity taxonomy (proposed)

Status: **proposed, not finalised.** Every tag in `data/contracts.csv` is a
proposal until its row's `tagged_by` reads `ZS`.

A tag marks a place where a reader of the contract's title and rules could not
say, in advance, how the contract would settle in some plausible state of the
world. A tag is not a claim that the contract settled wrongly.

Tags are separated by `;` in `ambiguity_tags`. The reason for each tag on each
row is in `tag_note`. Each example below is a row in the data.

## TITLE_RULE_MISMATCH

The title implies something the rules exclude, or the rules allow something the
title does not suggest.

Example: `poly-cpi-yoy-2026-11`. The title asks whether annual inflation will
be 3.7% "in November". The rules add that if BLS has not published by the time
of the next scheduled report, the market resolves on the figures of the most
recent previous month with available data.

## SOURCE_REVISION

The rules are silent on revised, corrected or delayed data.

Example: `poly-cpi-mom-2026-11`. The rules name the BLS release and its
one-decimal precision, and say nothing about a later revision or correction.
(Kalshi's contract terms, by contrast, state that revisions after expiration
are not accounted for, so Kalshi rows do not carry this tag.)

## SOURCE_UNAVAILABLE

The rules give no fallback if the source is not published.

Example: `poly-cpi-yoy-2025-10`. The rules name the BLS report for October
2025 and its scheduled release date, and give no outcome if that report is not
published. The paired Kalshi contract shows a different settled figure; see
`data/pairs.csv`.

## TIMING

A cutoff, a time zone, or "by" versus "on" is unclear.

Example: `poly-fomc-2027-01`. No time or time zone is stated, and the fallback
runs to "the end date of the next scheduled meeting" without saying which
meeting that is.

## THRESHOLD

Rounding, or "above" versus "at or above", is unclear, or some values fall in
no outcome.

Example: `kalshi-fomc-2027-01`. The event lists five buckets (cut more than 25
bps, cut 25, 0, hike 25, hike more than 25). A move between 0 and 25 bps fits
none of them and no rounding rule is stated. (The paired Polymarket rules round
such a move up to the nearest 25 bps.)

## RESOLVER_DISCRETION

The resolver may decide without stated criteria.

Example: `kalshi-cpi-core-yoy-2026-12`. The contract terms let Kalshi start a
Market Outcome Review "at its sole discretion" and designate a new Source
Agency and Underlying after trading starts. The review clause appears in every
Kalshi contract-terms file read for this dataset, so this tag currently
separates venues more than it separates contracts. Whether to keep it at row
level is an open question for review.
