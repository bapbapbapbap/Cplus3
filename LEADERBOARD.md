# Leaderboard: C+++ on Balatro 1.0.1o-FULL

<!-- Written by tools/entries.py build from entries/*/entry.toml and references.toml (SPEC.md, section 8). Don't edit by hand. -->

**Ranking:** fewest runs to all 525 boxes in one attempt from a fresh profile ([SPEC.md](SPEC.md)). Unfinished attempts rank below every
finished one, by most boxes, then by fewer runs. Three tables (SPEC section 5). Only the first is ranked. Then the Networks board (SPEC section 7).

## Ranked: rerun attempts

An attempt of a public agent, run through the newest listed judge release by someone other than its author.

| # | Entry | Ran it | Runs to 525 | Boxes | Sim steps | Wall hours | Hardware, attempts on the machine |
|---|---|---|---|---|---|---|---|

**None yet.** No agent has been rerun by someone other than its author.

## Self-judged attempts (listed, not ranked)

The entrant ran a listed judge release. The judge saw the seeds and the view, but the entrant could have played many attempts and submitted one.

| Entry | Runs to 525 | Boxes | Attempts played | Sim steps | Wall hours | Hardware, attempts on the machine | Status |
|---|---|---|---|---|---|---|---|
| [003: balatro-headless, add7 (judged-005)](entries/003-balatro-headless-judged-005/entry.md) | 4,935 | 525 | 5 when played; 6 since (a clean-room rerun of the same agent, 5,053 runs to 525, 2026-12-30/31, entry not yet filed) | 665,164 | 6.809 | Intel(R) Core(TM) Ultra 9 285H, 16 logical CPUs, 13.6 GB RAM (Linux 6.6.87.2-microsoft-standard-WSL2); 1 attempt | **verified**: `verify` valid on the untouched game |
| [002: balatro-headless, add7 (judged-004)](entries/002-balatro-headless-judged-004/entry.md) | not reached | 378 | 4 | 411,610 | 2.487 | Intel(R) Core(TM) Ultra 9 285H, 16 logical CPUs, 13.6 GB RAM (Linux 6.6.87.2-microsoft-standard-WSL2); 1 attempt | **stopped**: in run 3,326 at 378 boxes: judge v1.1 fault 2 ([JUDGES.md](JUDGES.md)), log not verified |

## Logged attempts (listed, not ranked)

The entrant's own log. `verify` proves the moves were legal and the bar is full, not the run count, the seeds or the view.

| Entry | Runs to 525 | Boxes | Sim steps | Wall hours | Hardware, attempts on the machine | Status |
|---|---|---|---|---|---|---|
| [001: balatro-headless, add7 (fresh-003)](entries/001-balatro-headless-fresh-003/entry.md) | 7,365 | 525 | not recorded | 2.919 | Intel Core Ultra 9 285H (16 threads), 24 GB (WSL capped at 14 GB), no GPU used in play; 9 attempts | **pre-audit**: played before the judge and before the fairness fixes; its run list replayed untouched (0 mismatches, bar 100%), the log not yet through `verify` |

## Networks board

Every network played by one pinned reference agent, everything else fixed ([SPEC.md](SPEC.md), section 7; versions in [REFERENCE.md](REFERENCE.md)).
An entry here is also listed in its table above.

**A score measures a network in this agent, not at its best.**

### cplus3-ref-v1

Not yet listed: its balatro-headless commit is pending ([REFERENCE.md](REFERENCE.md)).
