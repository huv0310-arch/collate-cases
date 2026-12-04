# Evidence cases

This repository collects replayable evidence cases: raw or synthetic data, the exact
inputs, and a one-line script anyone can rerun offline. Each case states the problem,
the conclusion, and how to recompute it. If the numbers reproducible from a case
disagree with its claims, the case is wrong — that is the contract.

## Case collection (index)

| Case | Problem | Conclusion | One-line recompute | anchored | README sha256 (first 16) |
|------|---------|------------|--------------------|----------|--------------------------|
| K25 journal (`samples/`) | Can a solver journal for one 5x5 bipartite graph be replayed to its summary stats? | Clean record of a null result: 505 negative probes refuted, 4 aggregate runs timed out; bounds did not transfer to the dense target | `python3 replay.py samples/k25_journal.jsonl` | 2026-11 | — |
| [`cases/band-046-048/`](cases/band-046-048/README.md) | Where do judge-model-vs-rule divergences sit on the confidence axis? | Unidirectional (rule-pass -> model-tighten) and clustered in a narrow 0.46-0.48 band — a structural form of mid-band model uncertainty, not random noise | `cd cases/band-046-048 && python3 recalc.py` (last line `PASS`) | 2026-12-04 | `c8b5650a5cb8768a` |
| [`cases/antipode-identity/`](cases/antipode-identity/README.md) | Can divergence rows yield negative-sample pairs with no labels and no parameters? | The closed-form dual v <-> 1-v (Decimal-exact) turns each divergence row into a same-key pair; identity violations = 0, orphans = 0 | `cd cases/antipode-identity && python3 recalc.py` (last line `PASS`) | 2026-12-04 | `048d482b7b5bae1f` |

Each case directory holds the full set: `README.md` (claim / readings / recipe /
falsification conditions / anchors) + `recalc.py` + synthetic `data/`. Per-file
sha256 manifests live in [`cases/ANCHORS.sha256`](cases/ANCHORS.sha256); each case
README also pins its own two anchors. Batch dating (formerly dated top-level
directories) now lives in each case's README header and anchor section.

## K25 evidence sample (repository origin)

A machine-readable log of a circuit-size search: for one 5x5 bipartite graph, we ran a
solver that tries to refute (or confirm) small Boolean circuits representing it.
This folder contains the raw journal and a tiny script to replay summary stats from it.

### Files

- `samples/k25_journal.jsonl` — 510 JSON lines, one per solver verdict.
  Each line has:
  - `t`: unix timestamp of the entry
  - `key`: what kind of run produced it (`neg` = negative-instance probe,
    `batch`/`sat_run` = aggregate runs)
  - `node.verdict`: `0` = instance refuted at this setting, `1` = survived / positive sample
  - `node.reason`: short ASCII note (mask id, goal bit, seed, timings)

- `replay.py` — prints the summary numbers from the journal in one line.

### One-line replay

```
python3 replay.py samples/k25_journal.jsonl
```

Example output:

```
entries=510 neg=505 sat_runs=4 distinct_masks=505 refuted=505 survived=0
```

### What was actually found (honest read)

- All 505 negative probes carry low-weight masks (1-7 ones out of 25 cells).
  None of them shares its row/column degree profile with the harder dense target
  used in the main search, so this batch does not transfer a bound to that target.
- The four aggregate runs timed out without proof either way; the search stayed open.
In short: a clean, reproducible record of a null result plus the exact inputs that
produced it. Useful as a template for how to publish negative-search evidence.

## Data policy

All data shipped in `cases/` is **synthetic**: generated on the fly by each
`recalc.py` from aggregate-shape parameters of ledgers kept locally. No real
ledger lines are distributed; the scripts are pure Python stdlib, offline,
zero-dependency, and reruns regenerate byte-identical slices.

## Audit methodology

Each file in this repository is an *evidence case*: raw, replayable data plus the
exact inputs that produced it. The companion procedure for turning such evidence
into a public audit verdict — claim scoring, cross-checking independent replays,
and maintaining an append-only correction trail — ships with a separate release.
Until then, treat these cases as open data: run the scripts, check the hashes,
and form your own judgment. That is the point.

## License

Public domain (CC0).
<!-- 以下自锚行：哈希对象为该行之前的全部正文（含本行前的所有内容与换行） -->
**自锚（根 README 本体）**：本文件在追加本行之前的正文 sha256 = `3c110eb3bb09558591e2bc5c1b1dbcda785e85cbb007ca45057e8352773d4c6d`
