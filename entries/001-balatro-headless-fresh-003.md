# Entry 001: balatro-headless, add7 (save fresh-003)

**Status: pending: untouched proof and fairness audit.** This entry is drafted, not accepted. It becomes entry #1 only if both of these hold:

- **The untouched proof passes.** The whole log must replay with the game's code untouched, with 0 mismatches and a full bar. That replay is
  running, started 2026-12-24.
- **The fairness audit is clean.** It isn't yet. The audit (balatro-headless, `docs/hypotheses-cplusplus.md`, Results 2026-12-24) found three
  problems that fresh-003's play has:
  - **A1.** add7's play rows read face-down hand cards.
  - **A2.** `priced` reads whether one random stream exists.
  - **A3.** `priced` reads face-down jokers' keys.

  Nothing in play reads the seed's future or the deck's hidden order. chud decides what follows.

| Field | Value |
|---|---|
| Agent | balatro-headless's add7 policy (a student of AnteZero v0.2.0), at temperature 0. `--priced --gold-steer`. v7xs-jokerless plays the Jokerless challenge. |
| Link | [bapbapbapbap/balatro-headless](https://github.com/bapbapbapbap/balatro-headless), commit e5bcd9c (the run list records it for every run) |
| Tier | replayed. The weights are not released yet, so it can't be rerun. |
| Game build | `7d4896cbb715478c823bdaad99dbcfa8e4153f713c92d5407d05bb93a8c463ae` (1.0.1o-FULL) |
| Runs to 525 | 7,365. 1,318 of them were cut short (1,303 given up at the deal, 15 stopped when their lock opened). Every one counts. |
| Boxes | 525 (the game's bar: collection 340/340, deck stakes 120/120, joker stickers 1,200/1,200, challenges 20/20) |
| Sim steps | not recorded. The counter (search copies included) exists from 2026-12-24, after this save. fresh-003 used no search copies. |
| Wall hours | 2.92, taken from the run list's timestamps (first run's start to last run's end). Its 7,365 runs played for 2.88 h in all. |
| Hardware | Intel Core Ultra 9 285H (16 threads), 24 GB (WSL capped at 14 GB); play on the CPU |
| Workers | 1 |
| Attempts on the machine | 9: fresh-003 shared the machine with 8 others |
| Seeds | **not as the SPEC asks.** The seeds were drawn by the harness from the save's name, so every one was computable in advance. At Gold Stake they were steered by the game's own `generate_starting_seed` test. The audit checked that no part of play reads them. |

**Log:** converted from the run list by `tools/cplus3_log.py`. 13.3 MB.
SHA-256 `79b3407a04fec16fc0f790a3af71067e3f714e3d96702ccb82aea950faeed527`. It isn't in this repository yet: the save isn't released.

**Checked so far** (balatro-headless branch `cplus3-verify`, 2026-12-24):

- The first 20 runs of the log verify on the untouched game, with the boxes the run list says. 206 boxes, bar 19.38%.
- Every one of its 796,243 moves converts to a plain move and back.

**Pending:**

- The whole log through `verify`. The untouched replay of the run list started 2026-12-24 is the same replay; cite its result when it ends.
- chud's ruling on the audit.
