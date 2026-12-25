# C+++ benchmark specification, v1.0-draft

Drafted 2026-12-24. The decisions below were made in chat on 2026-12-24 (19:33 to 19:46). They are chud's, reviewed by Claude, unless marked
"Claude's, reviewed by chud". The open question at the end hasn't been decided.

## 1. The task

Take a **fresh Balatro profile** to **C+++** in as few runs as possible.

**C+++ is the 525 boxes of the game's own profile bar**, the bar on the profile screen:

| Part | Boxes | Ticked when |
|---|---|---|
| collection | 340 | the game's collection counts the card, blind or tag as discovered |
| decks | 15 | a run with that deck is won at Gold Stake |
| jokers | 150 | a run at Gold Stake is won with that joker held (its Gold sticker) |
| challenges | 20 | that challenge is won |

Nothing else counts. The list of boxes is [`boxes.txt`](boxes.txt). It is generated from the game's own source by balatro-headless
(`tools/cplus3_verify.py --boxes`), not typed. The game's bar counts deck and joker progress by stake (a deck at Gold is 8 of its 8 steps, so the
parts read 120 and 1,200). The bar is full exactly when all 525 boxes are ticked.

**The game build is pinned:** Balatro 1.0.1o-FULL. Build hash: `7d4896cbb715478c823bdaad99dbcfa8e4153f713c92d5407d05bb93a8c463ae` (how it is computed:
[SUBMIT.md](SUBMIT.md)). Version 1.1 will get its own board when it is released.

## 2. The score

- **The score is the number of runs in one attempt to reach all 525 boxes.** It is a single attempt, as in tool-assisted speedruns. A mean over
  several saves was considered and rejected.
- **What counts as a run.** A run is every run started on the profile, however it ends: won, lost, abandoned or cut short. A run that continues
  (save and continue, Endless Mode) stays the same run. Copies a solver plays inside its own search are not runs.
- **Resets.** An entrant may reset: start a new attempt from a fresh profile. Only the submitted attempt's runs count.
- **Unfinished attempts** rank by the most boxes ticked, then by fewer runs.
- **Every box is stamped** with the run that ticked it, so every entry has a boxes-against-runs curve.
- **Search at play time is allowed.**
- **Also reported, not scored.** Every entry reports:
  - its total sim steps, search copies included;
  - its wall hours;
  - the hardware it ran on;
  - how many attempts shared the machine.

  A field that wasn't recorded is written "not recorded" and never estimated.

## 3. Seeds

- **Seeds are random, as a human player gets them.** The game holds the seed. The agent sees only what a player sees ("rule B"; Claude's,
  reviewed by chud).
- **Runs are unseeded, as a human plays them.** The game draws each seed itself, and the log records it after the run.
- There is no other seed rule. The real game counts a seeded run toward nothing (no unlocks, no collection, no stakes). Any rule that set the
  seeds would force entrants onto a modified game or onto this harness.

## 4. Proof

- **The proof is the attempt's log:** every run's seed and every game move, in order, in the format of balatro-headless
  [`docs/cplus3-log.md`](https://github.com/bapbapbapbap/balatro-headless/blob/main/docs/cplus3-log.md). The moves are plain game moves (play these
  hand positions, buy shop slot 2), not harness indices. A solver built on another simulator, or a language model playing the real game, can
  write one.
- **[`verify`](verify)** replays the log on the entrant's own untouched copy of the game, from a fresh profile, and then reads the game's own bar.
  The judge inside `verify` is balatro-headless, pinned to a tagged release. Cplus3 calls its replayer and never copies the harness (Claude's,
  reviewed by chud).
- Nobody submits through chud or through the harness. The harness is only the judge inside `verify`.

## 5. Two tiers

- **Replayed.** The entrant runs `verify` on their own copy of the game and submits the log by pull request. No contact with the maintainer and no
  ports are needed.
- **Rerun.** The solver's code and weights are open. Anyone, not only the maintainer, reruns the solver on fresh seeds and posts a log that
  verifies. The rerun interface is the next piece of work. Before inventing an interface it will look at the existing HTTP API of BalatroBot
  ([coder/balatrobot](https://github.com/coder/balatrobot)), starting with whether that API exposes the seed.

### What replay can't prove (Claude's, reviewed by chud)

Replay proves two things: every move was legal, and the bar is at 100%. It can't prove the following.

- **That the solver didn't peek.** Replay can't show that the solver saw only what a player sees.
- **That the log is complete.** A log with a losing run deleted still replays. So does a log where each run was played on several seeds and only
  the best one was kept. balatro-headless's check documents this: a log with a run taken out of the middle passes.

**So the run count is verified only in the rerun tier.** There, someone other than the entrant runs the agent, as the NetHack Challenge and MineRL
did with their entrants' agents.

## 6. Rules for both repositories

There are no game files in either repository. The code is MIT licensed. Nothing public contains usernames, host names or local paths.

## Open question (Claude's, for chud)

The game's pause menu shows the run's seed in every run (`functions/UI_definitions.lua`, the options screen). Read literally, rule B ("what a player
sees") would let an agent read the seed. With the game's code, the seed gives away the run's whole future. Claude recommends that v1.0 say
plainly: **the agent never reads the seed.**
