# C+++ benchmark specification, v1.1

**v1.1 adds the Networks board (section 7) and machine-readable entries with a generated leaderboard (section 8).** Written 2027-01-01; in force
from the commit that merges it. Sections 1 to 6 are v1.0's, word for word: no rule changes, no table changes and no score changes, so every v1.0
entry stands as it was. v1.0 was frozen 2026-12-25 ([doi:10.5281/zenodo.25642115](https://doi.org/10.5281/zenodo.25642115)). These rules change
only by a new version that states its reason. A fix to the judge's code is a new judge release ([JUDGES.md](JUDGES.md)), not a new rule.

**Why v1.1.** v1.0 ranks agents. A network alone can't enter: it doesn't choose decks, open locks or chase stickers, and the public Balatro networks
are published as networks, not as C+++ agents. Under v1.0 such a network gets a C+++ score only inside someone's agent, as that agent's entry.
SWE-bench met the same gap with a second board on which every model runs through one pinned agent (Bash Only, mini-SWE-agent); v1.1 copies it. The
entry fields are made machine-readable at the same time, because a board of networks is only as good as the record of which files played: a 2026
analysis had to rebuild scaffold and model by hand for SWE-bench's own leaderboard, which lacked such fields (arXiv 2609.17394, sec. 2). The
decisions are Claude's, from the prior-art search chud asked for (2027-01-01), reviewed by chud; the board and its maintainer's role are chud's.

Drafted 2026-12-24, revised and frozen 2026-12-25 as v1.0. The decisions of 2026-12-24 were made in chat (19:33 to 19:46). They are chud's, reviewed
by Claude, unless marked "Claude's, reviewed by chud". Sections 3 to 5 were redesigned on 2026-12-25 around a judge that plays the attempt; that
redesign is Claude's, from the prior-art search chud asked for, reviewed by chud. The 525 boxes and the score are chud's.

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

## 7. The Networks board (added in v1.1)

**Claude's, from the prior-art search chud asked for (2027-01-01), reviewed by chud.** Prior art: SWE-bench's Bash Only board (one pinned agent,
one configuration for every model), HELM (the maintainers ran models nobody submitted), fishtest (every network named by its hash).

- **What it measures.** One public network, or one set of networks, played by the **reference agent**, everything else fixed. The board prints, above
  its rows: **"A score measures a network in this agent, not at its best."** The agent's fitted numbers came from one network's play, and a network
  in code built around another is not at its best (chess engine testers say the same of a new net in an old engine).
- **The reference agent, by version.** A reference version is a balatro-headless tag `cplus3-ref-vN`, its commit and one judge release, listed in
  [REFERENCE.md](REFERENCE.md) and [`references.toml`](references.toml). The agent at that commit is configured by one file, `agents/<name>.toml`,
  which names each slot's network by path and SHA-256 and holds every setting. A Networks-board attempt changes only the networks that file names.
  Its format, `cplus3-agent-1`, is fixed here so that "only the networks" can be checked: `format = "cplus3-agent-1"`, a `[settings]` table holding
  every setting, and one `[[network]]` table per slot with `slot`, `kind` (how the file is loaded), `path` and `sha256`. Two configs differ only in
  their networks when they are equal with their `[[network]]` tables removed.
  - Any other change to the agent (code, settings, the order, its turns, `prices.json`) makes a new version.
  - Rows are compared only within one version. A network is run again on a new version before it is compared there.
  - Another commit counts as the version only if REFERENCE.md lists it as playing the same moves, with the check that shows it.
  - v1 is judged-006's agent (balatro-headless 0fb9266, the order's turns counted in games) with a loader for other networks' checkpoints, the
    config file, the agent's name in the log header and its network files on the command line (below) added, and nothing that chooses
    a move changed; judge release `cplus3-judge-v1.2`.
- **No refit.** The agent's fitted numbers stay as the version fixed them for every row, as SWE-bench uses one configuration for every model. An
  agent refit to a network (its turns or prices measured again on that network's play) is a different agent, so it enters the Agents board
  (sections 2 to 5).
- **Only the reference agent.** Networks enter this board only inside a listed reference version. Anyone's own agent enters sections 2 to 5.
- **An entry is its networks:** one per slot the agent has: `main`, `challenge:<challenge id>` (for example `challenge:c_jokerless_1`), `finish`.
  Each is named by the SHA-256 of the file played, with its source link, its authors and its license.
- **Only openly licensed networks.** A network's license must be an SPDX identifier that the OSI approves or the Open Definition lists as conformant
  (MIT, Apache-2.0, BSD-3-Clause, CC-BY-4.0, CC0-1.0 and the like). A network with no license, or one that forbids use or changes (NC, ND, custom
  terms), isn't listed. Reason: the board publishes a reproducible measurement of a file anyone may run; an unlicensed file can't be rerun openly.
- **Who runs it.** The maintainer, or anyone, through the version's judge release, from a fresh profile, with run limit "none". The entry says who
  ran it, and "not submitted by the network's authors" unless they submitted it. **Every attempt started for the board is filed**, a stopped one
  included; a network's row is its earliest filed attempt on that version that no judge fault voided. Later attempts are listed under it. Reason:
  SUBMIT's rule for reruns, "they don't pick it from several".
- **The agent names itself in the log.** It sends, and the judge writes as sent (no change to the judge): `agent.link`, its code at its commit,
  `https://github.com/bapbapbapbap/balatro-headless/tree/<40-hex commit>`; and `agent.name`, ending in `sha256:<64-hex>` of its config file. The
  entry folder holds that config file as `agent.toml`, and the agent refuses to start if a network file's SHA-256 differs from the config's. So the log
  names the code and the config, the entry holds the config, and the config names every network by hash, as fishtest puts a net's hash in its name.
  The agent also takes each network file on its command line (`--network <file>`), because the judge shows the sandboxed agent only the files its
  command names, and it refuses to start unless those are exactly the files its config names.
  An attempt's config differs from its version's (`references/<version>.toml`) only in its slots' networks (each file's path, SHA-256 and kind).
- **The score** is section 2's: runs to 525 in one attempt.
- **Who may be ordered.** A row is ranked only when its `verify` is valid and **someone other than its networks' authors ran it.** The author of a
  network has the stake in its row, as the entrant does in section 5, and could play many attempts and file one. A row the networks' authors ran is
  listed, marked so, and not ordered; it is ordered once someone else runs it. The maintainer running a network he didn't write is ordered: every
  attempt he starts is filed (below), the log and config are public, and anyone can run it again.
- **What the board orders.** Each version lists the reference network's own finished attempts and the code each ran ([`references.toml`](references.toml),
  `spread`). The board prints that spread beside the rows. One attempt is one draw: rows whose runs fall inside the spread (from its fewest runs to its
  most) aren't ordered against each other or against the reference network. Rows outside it are ordered by runs, and the spread holds one rank of
  its own between them: rows below it rank first, the spread next, rows above it after.
- **No removal on request.** A row is a reproducible measurement of a public, licensed file, and a board that deletes on request can be gamed by
  pulling bad scores. A network's authors may add `statement.md` to the row's entry folder (linked from the row), or enter their own agent with their
  network in sections 2 to 5.
- **Where it sits.** The board is a view of [entries/](entries/), as SWE-bench's Bash Only is a view of its Verified board: an entry whose agent is a
  listed reference version appears on it, and also in its table of section 5 (self-judged when the agent's author ran it, ranked when someone else
  did).

## 8. Entries and the leaderboard (added in v1.1)

- **Every entry folder holds `entry.toml`**: the machine-readable fields in the layout of [SUBMIT.md](SUBMIT.md), "entry.toml" (schema
  `cplus3-entry-1`). `entry.md` stays the human account. The log and `verify.json` stay as in section 4.
- **A field the log or `verify.json` states must equal it.** `tools/entries.py check` refuses an entry whose fields disagree with its own log header or
  `verify.json`, whose `verify.json` carries another log's header, or whose judge release isn't listed in [judges.txt](judges.txt). On the Networks board it also refuses one whose agent commit isn't
  its version's (or listed as playing the same moves), whose `agent.toml` isn't the file its log names by hash or differs from the version's config in
  anything but the networks, whose `[[networks]]` aren't the ones `agent.toml` names, or whose network has no open license. It reads only the
  repository, so anyone can run it offline, and it runs on every pull request.
- **[LEADERBOARD.md](LEADERBOARD.md) is built from entries/** by `tools/entries.py build`, never edited by hand: the three tables of section 5, then the
  Networks board by version. The pull request check fails if LEADERBOARD.md differs from what `build` writes. An entry's row changes only when its
  folder does.
