# C+++ benchmark specification, v1.0

**Frozen 2026-12-25.** These rules change only by a new version that states its reason. A fix to the judge's code is a new judge release
([JUDGES.md](JUDGES.md)), not a new rule.

Drafted 2026-12-24, revised and frozen 2026-12-25. The decisions of 2026-12-24 were made in chat (19:33 to 19:46). They are chud's, reviewed by Claude,
unless marked "Claude's, reviewed by chud". Sections 3 to 5 were redesigned on 2026-12-25 around a judge that plays the attempt; that redesign is
Claude's, from the prior-art search chud asked for, reviewed by chud. The 525 boxes and the score are chud's.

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
- **Resets.** An entrant may reset: start a new attempt from a fresh profile. Only the submitted attempt's runs count. Because of this, an
  attempt the entrant played is never ranked (section 5): the luckiest of many is not a score.
- **Unfinished attempts** rank by the most boxes ticked, then by fewer runs.
- **Ties** share a rank.
- **Every box is stamped** with the run that ticked it, so every entry has a boxes-against-runs curve.
- **Search at play time is allowed**, in copies dealt by the judge (section 4).
- **Also reported, not scored.** Every entry reports:
  - its total sim steps, search copies included;
  - its wall hours;
  - the hardware it ran on;
  - how many attempts shared the machine;
  - for a self-judged attempt, how many attempts the entrant played in all.

  The judge fills in the first four. A field that wasn't recorded is written "not recorded" and never estimated.

## 3. Seeds and the view

**Decided 2026-12-25. Claude's, from the prior-art search chud asked for, reviewed by chud.**

- **Seeds are random, as a human player gets them.** The game holds the seed and the agent sees only what a player sees ("rule B"; Claude's,
  reviewed by chud).
- **The judge draws every seed from its own entropy** (`os.urandom`), with the alphabet, length and odds of the game's `random_string`. The real
  game builds an unseeded seed from the cursor's position and hover time at the click, which a bot driving the cursor could steer, so the
  judge's entropy takes the cursor's place.
- **At Gold Stake** the judge redraws exactly as the game's `generate_starting_seed` does, with the game's own test.
- **The profile counts the judge's runs as unseeded runs.** The judge hands the game its seed where the game would draw one; a seed typed into
  the real game makes the run count toward nothing (no unlocks, no collection, no stakes).
- **The seed is never sent to the agent.** Each run's log line, with its seed, is written only after the run ends, at a path the agent isn't
  given. The log records every seed, so anyone can check that each one passes the game's own test.
- **The seed in the pause menu is not part of the view.** Read literally, rule B would let an agent read it there, and with the game's code the
  seed gives away the run's whole future. So the agent never reads the seed. (This closes the open question of the draft of 2026-12-24.)
- **What the agent sees** is the player view of balatro-headless (`harness/view.lua`):
  - the screen, with face-down cards and jokers carrying no identity;
  - the deck screen's remaining cards as one set;
  - the run's memory of what was shown face up;
  - the legal moves as plain moves;
  - between runs, the profile as the collection and stake screens show it.

## 4. The judge, and proof

- **The judge owns the game.** It starts a fresh profile, draws every seed, counts every run and every sim step (search copies included), times
  the wall hours and writes the attempt's log, header included.
- **The agent is another process, sandboxed.** Its only channel to the judge is JSON lines on stdin and stdout: no network, and no read access
  to the judge's files, the profile, the log or the judge's process. The judge is balatro-headless's
  [`tools/cplus3_judge.py`](https://github.com/bapbapbapbap/balatro-headless/blob/main/tools/cplus3_judge.py). The protocol, the sandbox and
  what the sandbox leaves open are in
  [`docs/cplus3-judge.md`](https://github.com/bapbapbapbap/balatro-headless/blob/main/docs/cplus3-judge.md), so an agent in any language can
  speak it.
- **Search copies come from the judge**, dealt from the player view: everything the view lacks is dealt fresh. The agent never holds the game,
  so it can't peek in a copy. This is how the Hearthstone AI competition does it: the visible state plus a forward model.
- **The log** holds every run's seed and every game move, in order, in the format of balatro-headless
  [`docs/cplus3-log.md`](https://github.com/bapbapbapbap/balatro-headless/blob/main/docs/cplus3-log.md). The moves are plain game moves (play
  these hand positions, buy shop slot 2), not harness indices.
- **[`verify`](verify)** replays a log on the reviewer's own untouched copy of the game, from a fresh profile, and reads the game's own bar.
  `verify` and the judge are balatro-headless. Cplus3 calls them and never copies the harness (Claude's, reviewed by chud).
- **Judge releases.** The releases accepted are listed in [JUDGES.md](JUDGES.md), each a balatro-headless tag and its commit. A judged log
  names its judge's commit in its header (`judge.commit`); `verify` replays it with that release and refuses a commit that isn't listed. A log
  with no judge (the logged table) is replayed with the newest listed release. Ranked reruns use the newest listed release.

### When an attempt ends

- **An attempt ends** when all 525 boxes are ticked, when the agent stops, or when it reaches its run limit. The run limit is set before the
  start and written in the header (`judge.runs_limit`). In a rerun it is the limit the entrant states with the agent ("none" if none), not one
  the rerunner picks.
- **A crash or power-off doesn't end it**, the judge's or the agent's. The judge is started again with the same line and goes on from its
  files: the run it stopped in counts, with the moves its journal holds, and the header counts the restarts.
- **The agent's own illegal move**, or a message the protocol doesn't allow, ends the attempt unfinished. It is scored on the boxes it reached.
- **A fault in the judge voids the attempt.** A fault is the judge breaking this SPEC, for example a search copy that shows what a player
  doesn't see or hides what a player does, shown by a check that reproduces it. The void attempt is recorded with its fault, the fault is
  written beside its release in [JUDGES.md](JUDGES.md), and the attempt is played again from a fresh profile on a release that fixes it.

## 5. Three tables

**Decided 2026-12-25. Claude's, from the prior-art search chud asked for, reviewed by chud.**

The judge proves the run count, the seeds and the view **only when someone other than the entrant runs it.** An entrant running it on their own
machine could edit it, or play many attempts and submit the luckiest. The NetHack Challenge and MineRL ran the entrants' agents themselves for
this reason.

| Table | Who plays the attempt | What it proves | Ranked |
|---|---|---|---|
| **Ranked (rerun)** | Someone other than the agent's author (the maintainer or anyone) runs one attempt of the public agent (code, weights, one start command, its run limit) through the newest listed judge release, from a fresh profile, and posts the log. | Legal moves and a full bar (`verify`). Also the run count, the seeds and that the agent saw only the view (the judge, run by someone without a stake in the score). | yes |
| **Self-judged** | The entrant runs a listed judge release. | Legal moves and a full bar. The judge catches an honest entrant's accidental leaks by construction (the fairness audit of entry 001 found three such leaks). It can't show the attempt wasn't edited or picked from many, so the entry states the attempts the entrant played in all ("not recorded" if unknown). | no, listed |
| **Logged** | The entrant plays any way they like, for example a language model on the real game through BalatroBot, and writes the log. | Legal moves and a full bar only. Not the run count, the seeds or the view. | no, listed |

Speedrunning splits Random Seed from Set Seed, and TAS from real time, for the same reason. **Nobody is forced onto the harness to enter**, only to
be ranked.

### What replay can't prove (Claude's, reviewed by chud)

Replay proves two things: every move was legal, and the bar is at 100%. It can't prove the following.

- **That the solver didn't peek.** Replay can't show that the solver saw only what a player sees. An open-loop plan found with the seed still
  replays (Machado et al., JAIR 2018, sec. 5).
- **That the log is complete.** A log with a losing run deleted still replays. So does a log where each run was played on several seeds and only
  the best one was kept. balatro-headless's check documents this: a log with a run taken out of the middle passes.
- **That the seeds weren't chosen.** Chosen seeds replay like any others.

**So the run count, the seeds and the view are verified only in the ranked table**, where the judge plays and someone other than the entrant
runs it.

## 6. Rules for both repositories

There are no game files in either repository. The code is MIT licensed. Nothing public contains usernames, host names or local paths.
