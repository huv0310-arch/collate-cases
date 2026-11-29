# K25 evidence samples

A machine-readable log of a circuit-size search: for one 5x5 bipartite graph, we ran a
solver that tries to refute (or confirm) small Boolean circuits representing it.
This folder contains the raw journal and a tiny script to replay summary stats from it.

## Files

- `samples/k25_journal.jsonl` — 510 JSON lines, one per solver verdict.
  Each line has:
  - `t`: unix timestamp of the entry
  - `key`: what kind of run produced it (`neg` = negative-instance probe,
    `batch`/`sat_run` = aggregate runs)
  - `node.verdict`: `0` = instance refuted at this setting, `1` = survived / positive sample
  - `node.reason`: short ASCII note (mask id, goal bit, seed, timings)

- `replay.py` — prints the summary numbers from the journal in one line.

## One-line replay

```
python3 replay.py samples/k25_journal.jsonl
```

Example output:

```
entries=510 neg=505 sat_runs=4 distinct_masks=505 refuted=505 survived=0
```

## What was actually found (honest read)

- All 505 negative probes carry low-weight masks (1–7 ones out of 25 cells).
  None of them shares its row/column degree profile with the harder dense target
  used in the main search, so this batch does not transfer a bound to that target.
- The four aggregate runs timed out without proof either way; the search stayed open.
In short: a clean, reproducible record of a null result plus the exact inputs that
produced it. Useful as a template for how to publish negative-search evidence.

## Audit methodology

Each file in this repository is an *evidence case*: raw, replayable data plus the
exact inputs that produced it. The companion procedure for turning such evidence
into a public audit verdict — claim scoring, cross-checking independent replays,
and maintaining an append-only correction trail — ships with a separate release.
Until then, treat these cases as open data: run `replay.py`, check the hashes,
and form your own judgment. That is the point.

## License

Public domain (CC0).
