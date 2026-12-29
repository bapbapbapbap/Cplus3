# Entry 001: balatro-headless, add7 (save fresh-003)

**Table: logged, pre-audit (moved 2026-12-25).** fresh-003 was played by balatro-headless's own save script, before the judge existed
(SPEC section 4). Its seeds came from the save's name and its play had the leaks the fairness audit found below. So it is listed as a logged
attempt, the entrant's own log, and labeled pre-audit. It can't move to another table: an attempt is self-judged or ranked only when the judge
played it. The same bot through the judge is [entry 002](../002-balatro-headless-judged-004/entry.md) and [entry 003](../003-balatro-headless-judged-005/entry.md).

What remains for it as a logged entry:

- **The untouched proof passes.** The whole log must replay with the game's code untouched, with 0 mismatches and a full bar. The run list
  has: its untouched replay passed (below). The log itself hasn't been through `verify` past its first 20 runs.
- **The fairness audit**, for the record. The audit (balatro-headless, `docs/hypotheses-cplusplus.md`, Results 2026-12-24) found three
  problems that fresh-003's play has. balatro-headless fixed them afterwards (the player view, 2026-12-24), so they don't affect entry 002:
  - **A1.** add7's play rows read face-down hand cards.
  - **A2.** `priced` reads whether one random stream exists.
  - **A3.** `priced` reads face-down jokers' keys.

  Nothing in play reads the seed's future or the deck's hidden order.

| Field | Value |
|---|---|
| Agent | balatro-headless's add7 policy (a student of AnteZero v0.2.0), at temperature 0. `--priced --gold-steer`. v7xs-jokerless plays the Jokerless challenge. |
| Link | [bapbapbapbap/balatro-headless](https://github.com/bapbapbapbap/balatro-headless), commit e5bcd9c (the run list records it for every run) |
| Table | logged, pre-audit. Played by the entrant's own script, not by the judge. |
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

- **The run list replays on the untouched game** (balatro-headless `train/verify_games.py --save --full`, started 2026-12-24 19:11 at
  commit e5bcd9c, ended 2026-12-25 01:51): 7,365 runs replayed in order on one new profile, 0 mismatches, the game's profile bar at 100%,
  `SAVE 100% PROVEN` (balatro-headless work folder `overnight/proof-fresh-003.out`; recorded in balatro-headless
  `docs/hypotheses-cplusplus.md`, Results 2026-12-29). The log was converted from this run list, but it is another file, and Cplus3's
  proof is `verify` on the log.

**Correction 2026-12-29.** This entry said, from 2026-12-25 09:49, that the untouched replay started 2026-12-24 "was lost when the WSL VM
powered off on 2026-12-25 (09:11 and 09:18)". No replay was lost. The one started 2026-12-24 was the run list's (above), and it had passed at
01:51. 09:11 is when the replay of the first C+++'s copies c07 and c08, which ran beside it, ended with `DONE`, both `PASS`
(`overnight/replay-c07-c08.out`). No `verify` of this log is on record.

**Pending:**

- The whole log through `verify` (`tools/cplus3_verify.py`, the untouched game). It has never been started: only its first 20 runs have
  been verified (above).
- Nothing else: a logged entry is listed whatever the audit found, and labeled.
